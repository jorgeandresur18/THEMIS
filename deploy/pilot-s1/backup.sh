#!/bin/sh
# Encrypted backup of the scientific cluster and its restore check (MNE-12, 037). Called by up.sh;
# kept apart so it can be tested on a disposable stack. The plain dump never touches the disk: it
# goes from pg_dump straight into gpg (AES-256, symmetric, with integrity check). gpg is already on
# the server: the official Docker installation for Ubuntu needs it. No new dependency.
#
#   backup        <db-container> <research.env> <out-dir> <passphrase-file>
#   restore-check <file.dump.gpg> <passphrase-file> <postgres-image>
#
# Prints file names, sizes and counts only: never answers, keys or the passphrase.
set -eu
umask 077
need_key() {
  [ -s "$1" ] || { echo "Falta la frase de cifrado de los respaldos: $1" >&2; exit 1; }
  command -v gpg >/dev/null 2>&1 || { echo "Falta gpg en el servidor" >&2; exit 1; }
}
GPG="gpg --batch --quiet --no-tty --pinentry-mode loopback"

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
      -d themis_research_test --format=custom || : > "$FAIL"; } |
    $GPG --yes --passphrase-file "$KEY" --symmetric --cipher-algo AES256 \
      --s2k-mode 3 --s2k-digest-algo SHA512 --s2k-count 65011712 --output "$FILE"
  if [ -e "$FAIL" ]; then rm -f "$FILE" "$FAIL"; echo "pg_dump falló: no hay respaldo" >&2; exit 1; fi
  sha256sum "$FILE" > "$FILE.sha256"
  echo "Respaldo cifrado: $FILE ($(wc -c < "$FILE") bytes). Puede copiarse fuera del servidor;"
  echo "la frase de cifrado se guarda aparte y sin conexión (sin ella no se puede restaurar)."
  ;;
restore-check)
  # Decrypts into a throwaway PostgreSQL 17 with no network, never into the pilot.
  FILE="${2:?}"; KEY="${3:?}"; PG="${4:?}"
  need_key "$KEY"
  if [ -f "$FILE.sha256" ]; then sha256sum -c "$FILE.sha256" >/dev/null || { echo "Huella del respaldo distinta" >&2; exit 1; }; fi
  NAME="themis-restore-check-$(od -An -N4 -tx1 /dev/urandom | tr -d ' \n')"
  docker run -d --rm --name "$NAME" --network none -e POSTGRES_PASSWORD=restore-check "$PG" >/dev/null
  trap 'docker rm -f "$NAME" >/dev/null 2>&1' EXIT
  for _ in $(seq 60); do docker exec "$NAME" pg_isready -q -U postgres && break; sleep 1; done
  docker exec "$NAME" createdb -U postgres restored
  # gpg verifies the integrity code and fails on a wrong passphrase or an altered file.
  $GPG --passphrase-file "$KEY" --decrypt "$FILE" |
    docker exec -i "$NAME" pg_restore -U postgres -d restored --no-owner --no-privileges --exit-on-error
  docker exec "$NAME" psql -XAtq -U postgres -d restored -c \
    "SELECT 'tables=' || count(*) FROM pg_tables WHERE schemaname IN ('corpus','admission','ops');
     SELECT 'responses=' || count(*) FROM corpus.responses;"
  ;;
*) echo "uso: backup.sh backup <db> <research.env> <dir> <frase> | restore-check <archivo.gpg> <frase> <imagen>" >&2; exit 2;;
esac
