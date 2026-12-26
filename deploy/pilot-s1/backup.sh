#!/bin/sh
# Encrypted backup of the scientific cluster and its restore check (MNE-12, 037). Called by up.sh;
# kept apart so it can be tested on a disposable stack. The plain dump never touches the disk: it
# goes from pg_dump straight into gpg (AES-256, symmetric, with integrity check). gpg is already on
# the server: the official Docker installation for Ubuntu needs it. No new dependency.
#
#   backup        <db-container> <research.env> <out-dir> <passphrase-file>
#   restore-check <file.dump.gpg> <passphrase-file> <postgres-image>
#   restore       <file.dump.gpg> <passphrase-file> <db-container> <research.env> <postgres-image>   (040, 041)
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
    docker run --rm -i --network none --entrypoint sh "$3" -c \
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
  docker exec "$NAME" psql -XAtq -U postgres -d restored -c \
    "SELECT 'tables=' || count(*) FROM pg_tables WHERE schemaname IN ('corpus','admission','ops');
     SELECT 'responses=' || count(*) FROM corpus.responses;"
  ;;
restore)
  # 040 (full recovery, README §5): the complete dump (schema, data, owners and grants) into the
  # freshly initialised scientific cluster of the pilot, which has its roles and an empty database
  # (infra/postgres/init-research.sh). One transaction: on any error nothing stays. up.sh calls it
  # only when the cluster volume did not exist, so it never overwrites data.
  FILE="${2:?}"; KEY="${3:?}"; DB="${4:?}"; ENV="${5:?}"; PG="${6:?}"
  need_key "$KEY"
  verify "$FILE" "$KEY"
  same_profile "$FILE" "$KEY" "$PG"
  ADMIN=$(grep '^RESEARCH_DB_ADMIN_PASSWORD=' "$ENV" | cut -d= -f2)
  $GPG --passphrase-file "$KEY" --decrypt "$FILE" |
    docker exec -i -e PGPASSWORD="$ADMIN" "$DB" pg_restore -h 127.0.0.1 -U research_admin \
      -d "$DBNAME" --single-transaction --exit-on-error
  docker exec -e PGPASSWORD="$ADMIN" "$DB" psql -XAtq -h 127.0.0.1 -U research_admin -d "$DBNAME" -c \
    "SELECT 'responses=' || count(*) FROM corpus.responses;"
  ;;
*) echo "uso: backup.sh backup <db> <research.env> <dir> <frase> | restore-check <archivo.gpg> <frase> <imagen> | restore <archivo.gpg> <frase> <db> <research.env> <imagen>" >&2; exit 2;;
esac
