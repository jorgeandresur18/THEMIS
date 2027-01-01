#!/bin/sh
# 057 (ADR-0036): encrypted microdata export of the private panel, for the responsable only
# (consent P-v1.0: «Solo el investigador responsable puede ver las respuestas individuales»).
# Called by up.sh; never reachable from the web.
#   export <admin-container> <out-dir> <passphrase-file>
#   status <admin-container> <out-dir>
# export: the panel process reads every response through research_microdata (no organisation
# reference, key, campaign, time or order) and writes the plain CSV to stdout, which goes straight
# into gpg (AES-256, symmetric, with integrity check, as the backups): it never touches the disk.
# The cluster records the export and seals it with the SHA-256 of the plain CSV and the withdrawal
# watermark, in one transaction. Next to the encrypted CSV: its encrypted dictionary of variables,
# a JSON manifest (counts, digests and versions, no answer) and the SHA-256 of both files.
# status: the sealed exports and which ones a withdrawal applied afterwards made obsolete.
# Prints file names, counts and digests only: never answers or the passphrase.
set -eu
umask 077

GPG="gpg --batch --quiet --no-tty --pinentry-mode loopback --no-symkey-cache"
PREFIX="THEMIS-MICRODATA-META "

case "${1:-}" in
export)
  C="${2:?}"; OUT="${3:?}"; KEY="${4:?}"
  command -v gpg >/dev/null 2>&1 || { echo "Falta gpg en el servidor" >&2; exit 1; }
  [ -s "$KEY" ] || { echo "Falta la frase de cifrado" >&2; exit 1; }
  mkdir -p "$OUT"
  STAMP=$(date -u +%Y%m%dT%H%M%SZ)
  BASE="microdatos-$STAMP"
  FAIL="$OUT/.$BASE.failed"; ERR="$OUT/.$BASE.err"
  encrypt() {
    $GPG --yes --passphrase-file "$KEY" --symmetric --cipher-algo AES256 \
      --s2k-mode 3 --s2k-digest-algo SHA512 --s2k-count 65011712 --output "$1"
  }
  discard() {
    rm -f "$OUT/$BASE.csv.gpg" "$OUT/$BASE.diccionario.csv.gpg" "$FAIL"
    grep -v "^$PREFIX" "$ERR" >&2 || true
    rm -f "$ERR"
    echo "Exportacion no realizada: no queda ningun archivo" >&2
    exit 1
  }
  # sh has no pipefail: a failing reader leaves a marker, and the files are then discarded.
  { docker exec "$C" python -m themis.admin.microdata export 2>"$ERR" || : > "$FAIL"; } |
    encrypt "$OUT/$BASE.csv.gpg"
  [ ! -e "$FAIL" ] || discard
  META=$(grep "^$PREFIX" "$ERR" | tail -1 | cut -c"$((${#PREFIX} + 1))"-)
  [ -n "$META" ] || discard
  { docker exec "$C" python -m themis.admin.microdata dictionary 2>>"$ERR" || : > "$FAIL"; } |
    encrypt "$OUT/$BASE.diccionario.csv.gpg"
  [ ! -e "$FAIL" ] || discard
  rm -f "$ERR"
  (cd "$OUT" && sha256sum "$BASE.csv.gpg" "$BASE.diccionario.csv.gpg" > "$BASE.sha256")
  printf '%s\n' "$META" > "$OUT/$BASE.json"
  echo "Microdatos cifrados: $OUT/$BASE.csv.gpg y $BASE.diccionario.csv.gpg ($BASE.sha256, $BASE.json)."
  echo "Registro de la exportacion: $META"
  echo "Descifrar en su equipo: gpg --decrypt $BASE.csv.gpg > $BASE.csv (y compare el SHA-256 del CSV con el registro)."
  echo "Si despues se aplica un retiro, la exportacion queda obsoleta: destruya todas sus copias (up.sh microdata-status)."
  ;;
status)
  C="${2:?}"; OUT="${3:?}"
  LIST=$(docker exec "$C" python -m themis.admin.microdata exports)
  printf '%s\n' "$LIST" | grep -v '^obsoletas:'
  OBSOLETE=" $(printf '%s\n' "$LIST" | sed -n 's/^obsoletas://p') "
  [ -d "$OUT" ] || exit 0
  echo "Archivos en este servidor ($OUT):"
  found=""
  for manifest in "$OUT"/microdatos-*.json; do
    [ -e "$manifest" ] || continue
    found=1
    id=$(sed -n 's/.*"export": *\([0-9][0-9]*\).*/\1/p' "$manifest")
    name=$(basename "$manifest" .json)
    case "$OBSOLETE" in
      *" $id "*) echo "  $name: OBSOLETA (exportacion $id): destruya $name.* aqui y todas sus copias";;
      *) echo "  $name: vigente (exportacion $id)";;
    esac
  done
  [ -n "$found" ] || echo "  ninguno"
  ;;
*)
  echo "uso: microdata.sh export <contenedor> <carpeta> <frase> | status <contenedor> <carpeta>" >&2
  exit 2;;
esac
