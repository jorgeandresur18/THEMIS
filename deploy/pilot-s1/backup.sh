#!/bin/sh
# Encrypted backup of the scientific cluster and its restore check (MNE-12, 037). Called by up.sh;
# kept apart so it can be tested on a disposable stack. The plain dump never touches the disk: it
# goes from pg_dump straight into gpg (AES-256, symmetric, with integrity check). gpg is already on
# the server: the official Docker installation for Ubuntu needs it. No new dependency.
#
#   backup        <db-container> <research.env> <out-dir> <passphrase-file>
#   restore-check <file.dump.gpg> <passphrase-file> <postgres-image>
#   journal-backup <journal-volume> <out-dir> <passphrase-file> <postgres-image>                     (042-A)
#   restore       <file.dump.gpg> <journal.jsonl.gpg> <passphrase-file> <db-container> <research.env>
#                 <postgres-image> <api-image> <journal-volume> <environment>                   (040, 041, 042-A)
#
# 042-A (C-08): a dump older than a withdrawal would bring the withdrawn response back. The
# withdrawal journal (ADR-0021 section 8.2, ADR-0026) lives in its own volume and holds only the
# sequence, the chain digest, the environment and sha256(K01) of each withdrawn response: no answer,
# code, key or personal data. `journal-backup` keeps an encrypted copy of it next to the dumps
# (always taken AFTER the dump, so it is never older). `restore` verifies the journal chain and
# then, before anything can serve, deletes again every response the journal withdrew (one
# transaction, CNT-10 counted again) and checks that none remains. It fails closed on a broken or
# foreign journal, or on a journal that is not a prefix of the one already on the server.
#
# Prints file names, sizes and counts only: never answers, keys or the passphrase.
#
# 041 (ADR-0033, Proposed): RESEARCH_DB_NAME names the database of the dataset profile
# (themis_research_test by default; themis_research_real for R1). Before a full restore, the
# profile recorded in the dump (r0010, ops.dataset_profile) must name that same database, so a
# synthetic dump never lands in the real cluster, nor a real one in a synthetic cluster.
set -eu
umask 077
DBNAME="${RESEARCH_DB_NAME:-themis_research_test}"
case "$DBNAME" in themis_research_test|themis_research_real) ;; *) echo "Base cientifica no admitida: $DBNAME" >&2; exit 2;; esac
need_key() {
  [ -s "$1" ] || { echo "Falta la frase de cifrado de los respaldos: $1" >&2; exit 1; }
  command -v gpg >/dev/null 2>&1 || { echo "Falta gpg en el servidor" >&2; exit 1; }
}
# 048: every throwaway container whose stdout carries data runs with `--log-driver none`. With the
# journald driver of the server (P10-10), Docker also copies the stdout of `docker run` to the
# journal, even when it is read through a pipe, so the journal, the profile row or the withdrawn
# digests would stay in clear for 30 days beside their encrypted copy. `docker exec` (pg_dump,
# pg_restore, psql) is not copied by the logging driver. The pipe still carries the output.
NOLOG="--log-driver none"
# 042-A: the withdrawal journal, read-only, in a throwaway container with no network.
read_journal() {
  docker run --rm $NOLOG --network none -v "$1:/var/lib/research-lifecycle:ro" --entrypoint cat "$2" \
    /var/lib/research-lifecycle/journal.jsonl
}
# 040: --no-symkey-cache keeps the passphrase out of gpg-agent: otherwise the agent remembers it
# after a backup, and a restore with a wrong passphrase file would still succeed.
GPG="gpg --batch --quiet --no-tty --pinentry-mode loopback --no-symkey-cache"
# 040: before any restore, the whole file is decrypted once to nowhere, so a wrong passphrase or
# an altered file stops here, before a database is touched (gpg reports tampering only at the end).
verify() {
  # Compares the digest only, so the check still works after copying the pair to another folder.
  if [ -f "$1.sha256" ] && [ "$(cut -c1-64 "$1.sha256")" != "$(sha256sum "$1" | cut -c1-64)" ]; then echo "Huella del respaldo distinta" >&2; exit 1; fi
  $GPG --passphrase-file "$2" --decrypt "$1" >/dev/null || { echo "No se puede descifrar: frase incorrecta o archivo alterado" >&2; exit 1; }
}
# 041: the database named by the profile row of the dump (empty for a dump older than r0010). Only
# that one row is extracted (pg_restore --data-only), in a throwaway container with no network.
dump_profile() {
  $GPG --passphrase-file "$2" --decrypt "$1" |
    docker run --rm -i $NOLOG --network none --entrypoint sh "$3" -c \
      "pg_restore --data-only --schema=ops --table=dataset_profile -f - 2>/dev/null || true" |
    awk -F '\t' '/^COPY ops.dataset_profile /{d=1; next} d && /^\\\./{d=0} d {print $4}'
}
same_profile() {
  found=$(dump_profile "$1" "$2" "$3")
  # A synthetic dump older than r0010 has no profile row; a real cluster never accepts it.
  if [ -z "$found" ] && [ "$DBNAME" = themis_research_test ]; then return 0; fi
  [ "$found" = "$DBNAME" ] || { echo "El respaldo pertenece a otro perfil de datos (${found:-sin perfil}); no se restaura en $DBNAME" >&2; exit 1; }
}

case "${1:-}" in
backup)
  DB="${2:?}"; ENV="${3:?}"; OUT="${4:?}"; KEY="${5:?}"
  need_key "$KEY"
  mkdir -p "$OUT"
  STAMP=$(date -u +%Y%m%dT%H%M%SZ)
  FILE="$OUT/research-$STAMP.dump.gpg"
  FAIL="$OUT/.research-$STAMP.failed"
  PASS=$(grep '^RESEARCH_DB_BACKUP_PASSWORD=' "$ENV" | cut -d= -f2)
  # sh has no pipefail: a failing pg_dump leaves a marker, and the file is then discarded.
  { docker exec -e PGPASSWORD="$PASS" "$DB" pg_dump -h 127.0.0.1 -U research_backup \
      -d "$DBNAME" --format=custom || : > "$FAIL"; } |
    $GPG --yes --passphrase-file "$KEY" --symmetric --cipher-algo AES256 \
      --s2k-mode 3 --s2k-digest-algo SHA512 --s2k-count 65011712 --output "$FILE"
  if [ -e "$FAIL" ]; then rm -f "$FILE" "$FAIL"; echo "pg_dump falló: no hay respaldo" >&2; exit 1; fi
  (cd "$(dirname "$FILE")" && sha256sum "$(basename "$FILE")" > "$(basename "$FILE").sha256")
  echo "Respaldo cifrado: $FILE ($(wc -c < "$FILE") bytes). Puede copiarse fuera del servidor;"
  echo "la frase de cifrado se guarda aparte y sin conexión (sin ella no se puede restaurar)."
  ;;
restore-check)
  # Decrypts into a throwaway PostgreSQL 17 with no network, never into the pilot.
  FILE="${2:?}"; KEY="${3:?}"; PG="${4:?}"
  need_key "$KEY"
  verify "$FILE" "$KEY"
  NAME="themis-restore-check-$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')"
  docker run -d --rm --name "$NAME" --network none -e POSTGRES_PASSWORD=restore-check "$PG" >/dev/null
  trap 'docker rm -f "$NAME" >/dev/null 2>&1' EXIT
  for _ in $(seq 60); do docker exec "$NAME" pg_isready -q -U postgres && break; sleep 1; done
  docker exec "$NAME" createdb -U postgres restored
  # gpg verifies the integrity code and fails on a wrong passphrase or an altered file.
  $GPG --passphrase-file "$KEY" --decrypt "$FILE" |
    docker exec -i "$NAME" pg_restore -U postgres -d restored --no-owner --no-privileges --exit-on-error
  echo "perfil del respaldo: $(dump_profile "$FILE" "$KEY" "$PG" | sed 's/^$/anterior a r0010/')"
  COUNTS=$(docker exec "$NAME" psql -XAtq -U postgres -d restored -c \
    "SELECT 'tables=' || count(*) FROM pg_tables WHERE schemaname IN ('corpus','admission','ops');
     SELECT 'responses=' || count(*) FROM corpus.responses;")
  echo "$COUNTS"
  # 058: proof of the check next to the backup (time and counts only, never content), so the panel
  # can tell «restauración comprobada» apart from «generado». It goes away with the backup (cron).
  TABLES=$(echo "$COUNTS" | sed -n 's/^tables=//p'); RESPONSES=$(echo "$COUNTS" | sed -n 's/^responses=//p')
  printf '{"checked_at":"%s","tables":%s,"responses":%s}\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    "${TABLES:-0}" "${RESPONSES:-0}" > "$FILE.restore-check" 2>/dev/null ||
    echo "Aviso: no se pudo dejar la constancia $FILE.restore-check" >&2
  ;;
restore)
  # 040 (full recovery, README §5): the complete dump (schema, data, owners and grants) into the
  # freshly initialised scientific cluster of the pilot, which has its roles and an empty database
  # (infra/postgres/init-research.sh). One transaction: on any error nothing stays. up.sh calls it
  # only when the cluster volume did not exist, so it never overwrites data.
  # 042-A: the journal is verified and reconciled before the cluster can serve (C-08).
  FILE="${2:?}"; JFILE="${3:?}"; KEY="${4:?}"; DB="${5:?}"; ENV="${6:?}"; PG="${7:?}"; API="${8:?}"
  VOL="${9:?}"; ENVIRONMENT="${10:?}"
  need_key "$KEY"
  verify "$FILE" "$KEY"
  verify "$JFILE" "$KEY"
  same_profile "$FILE" "$KEY" "$PG"
  WORK=$(mktemp -d); trap 'rm -rf "$WORK"' EXIT
  $GPG --passphrase-file "$KEY" --decrypt "$JFILE" > "$WORK/copy"
  # The journal on the server, if its volume survived, is at least as recent as any copy: the copy
  # must be a byte prefix of it, and the server's one is then the one reconciled. Otherwise the
  # copy is written into a new journal volume, so later withdrawals continue the same chain.
  if docker volume inspect "$VOL" >/dev/null 2>&1; then
    read_journal "$VOL" "$PG" > "$WORK/journal"
    SIZE=$(wc -c < "$WORK/copy")
    [ "$(head -c "$SIZE" "$WORK/journal" | sha256sum | cut -c1-64)" = "$(sha256sum < "$WORK/copy" | cut -c1-64)" ] ||
      { echo "El diario de retiro del servidor no continua la copia: no se restaura" >&2; exit 1; }
  else
    cp "$WORK/copy" "$WORK/journal"
  fi
  # Chain, canonical form and environment checked by the same code as the withdrawal service;
  # prints the sha256(K01) of every withdrawn response (never shown to the operator).
  # The code is the repository's (mounted read-only, as every scientific one-shot service does).
  SRCDIR="$(pwd -W 2>/dev/null || pwd)/apps/api/src"
  docker run --rm -i $NOLOG --network none -v "$SRCDIR:/research/src:ro" -e PYTHONPATH=/research/src \
    --entrypoint python "$API" -B -c \
    'import sys
from themis.research.lifecycle.journal import verify_journal
for e in verify_journal(sys.stdin.buffer, environment=sys.argv[1]):
    if e.state == "intent":
        print(e.response_digest)' "$ENVIRONMENT" < "$WORK/journal" > "$WORK/withdrawn" ||
    { echo "Diario de retiro ilegible, alterado o de otro entorno: no se restaura" >&2; exit 1; }
  if ! docker volume inspect "$VOL" >/dev/null 2>&1; then
    docker volume create --label themis.domain=research --label themis.purpose=journal "$VOL" >/dev/null
    docker run --rm -i --network none -v "$VOL:/var/lib/research-lifecycle" --entrypoint sh "$PG" -ec \
      'set -C; cat > /var/lib/research-lifecycle/journal.jsonl; sync' < "$WORK/journal"
  fi
  ADMIN=$(grep '^RESEARCH_DB_ADMIN_PASSWORD=' "$ENV" | cut -d= -f2)
  $GPG --passphrase-file "$KEY" --decrypt "$FILE" |
    docker exec -i -e PGPASSWORD="$ADMIN" "$DB" pg_restore -h 127.0.0.1 -U research_admin \
      -d "$DBNAME" --single-transaction --exit-on-error
  # One transaction: delete again every withdrawn response still in the dump (its code goes with
  # it, ON DELETE CASCADE), count CNT-10 again, and abort if any withdrawn response remains.
  {
    echo "BEGIN; CREATE TEMP TABLE withdrawn (digest text PRIMARY KEY) ON COMMIT DROP;"
    while read -r digest; do
      case "$digest" in *[!0-9a-f]*|"") echo "Huella de retiro no valida" >&2; exit 1;; esac
      echo "INSERT INTO withdrawn VALUES ('$digest');"
    done < "$WORK/withdrawn"
    cat <<'SQL'
DO $$
DECLARE r record; n integer := 0;
BEGIN
  FOR r IN DELETE FROM corpus.responses AS c USING withdrawn AS w
           WHERE encode(sha256(convert_to(c.response_id, 'UTF8')), 'hex') = w.digest
           RETURNING c.campaign, c.instrument_version LOOP
    PERFORM admission.increment(r.campaign, r.instrument_version, 'CNT-10');
    n := n + 1;
  END LOOP;
  IF EXISTS (SELECT 1 FROM corpus.responses AS c JOIN withdrawn AS w
             ON encode(sha256(convert_to(c.response_id, 'UTF8')), 'hex') = w.digest) THEN
    RAISE EXCEPTION 'Queda una respuesta retirada';
  END IF;
  RAISE NOTICE 'reapplied=%', n;
END $$;
COMMIT;
SQL
  } | docker exec -i -e PGPASSWORD="$ADMIN" "$DB" psql -XAtq -v ON_ERROR_STOP=1 -h 127.0.0.1 \
      -U research_admin -d "$DBNAME" 2>&1 | sed -n 's/.*reapplied=\([0-9]*\).*/retiros reaplicados=\1/p'
  # The pipe hides psql's status: the final state is checked on its own.
  LEFT=$( { echo "CREATE TEMP TABLE withdrawn (digest text);"
            sed "s/.*/INSERT INTO withdrawn VALUES ('&');/" "$WORK/withdrawn"
            echo "SELECT count(*) FROM corpus.responses AS c JOIN withdrawn AS w ON encode(sha256(convert_to(c.response_id, 'UTF8')), 'hex') = w.digest;"
          } | docker exec -i -e PGPASSWORD="$ADMIN" "$DB" psql -XAtq -v ON_ERROR_STOP=1 -h 127.0.0.1 -U research_admin -d "$DBNAME" | tail -1)
  [ "$LEFT" = 0 ] || { echo "Reconciliacion incompleta: quedan respuestas retiradas; el servicio no debe reabrirse" >&2; exit 1; }
  echo "retiros en el diario=$(wc -l < "$WORK/withdrawn" | tr -d ' ') pendientes de reaplicar=0"
  docker exec -e PGPASSWORD="$ADMIN" "$DB" psql -XAtq -h 127.0.0.1 -U research_admin -d "$DBNAME" -c \
    "SELECT 'responses=' || count(*) FROM corpus.responses;"
  ;;
journal-backup)
  # 042-A: encrypted copy of the withdrawal journal, taken after the dump (never older than it).
  VOL="${2:?}"; OUT="${3:?}"; KEY="${4:?}"; PG="${5:?}"
  need_key "$KEY"
  docker volume inspect "$VOL" >/dev/null 2>&1 || { echo "Falta el diario de retiro ($VOL)" >&2; exit 1; }
  mkdir -p "$OUT"
  FILE="$OUT/journal-$(date -u +%Y%m%dT%H%M%SZ).jsonl.gpg"
  FAIL="$FILE.failed"
  { read_journal "$VOL" "$PG" || : > "$FAIL"; } |
    $GPG --yes --passphrase-file "$KEY" --symmetric --cipher-algo AES256 \
      --s2k-mode 3 --s2k-digest-algo SHA512 --s2k-count 65011712 --output "$FILE"
  if [ -e "$FAIL" ]; then rm -f "$FILE" "$FAIL"; echo "No se pudo leer el diario: no hay copia" >&2; exit 1; fi
  (cd "$(dirname "$FILE")" && sha256sum "$(basename "$FILE")" > "$(basename "$FILE").sha256")
  echo "Diario de retiro cifrado: $FILE. Copielo fuera del servidor junto con el ultimo respaldo."
  ;;
*) echo "uso: backup.sh backup <db> <research.env> <dir> <frase> | journal-backup <volumen> <dir> <frase> <imagen> | restore-check <archivo.gpg> <frase> <imagen> | restore <volcado.gpg> <diario.gpg> <frase> <db> <research.env> <imagen-pg> <imagen-api> <volumen> <entorno>" >&2; exit 2;;
esac
