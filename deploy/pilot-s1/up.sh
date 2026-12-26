#!/bin/sh
# S1 pilot on one VPS (ADR-0030, 028; RC1, 030): the same stacks as scripts/research/check_form.ps1
# -Variant H11, plus Caddy. Synthetic campaign, synthetic profile (RESEARCH_FORM_MODE=synthetic_test,
# SYN codes, themis_research_test): it cannot collect real responses. DISABLED BY DEFAULT and NOT
# DEPLOYED: running it needs THEMIS_PILOT_ENABLE=yes, the owner's authorisation (B-1) and the act
# that publishes the H11 catalogue. Separate from DEV, DEMO and the disposable test profiles: own
# projects (themis-*-pilot*), image tag `pilot`, secrets in deploy/pilot-s1/.secrets/.
#
# Required environment:
#   THEMIS_PILOT_ENABLE         must be `yes`; anything else stops (disabled by default)
#   THEMIS_DEMO_DOMAIN          approved domain, with its A/AAAA record pointing here
#   THEMIS_H11_SERVE_DIR        absolute custody folder outside the repository with the files of
#                               CUSTODY below (H11 snapshot, DPA 2026, CIUO 08 and the pixel map)
#   THEMIS_H11_ACT              act that authorises H11 in the campaign (ADR-0030)
#   THEMIS_H11_PUBLICATION_ACT  act that authorises publishing the catalogue; without it, stop
# Usage: sh deploy/pilot-s1/up.sh up | update | down | check | backup | restore-check <file>
set -eu
cd "$(dirname "$0")/../.."
SELECTOR=H11-UED-SEL-1.0.0
INSTRUMENT=SYN-INSTR-S1-v0.4
SECRETS=deploy/pilot-s1/.secrets
BACKUPS=deploy/pilot-s1/backups
RESEARCH=themis-research-pilot
DOMAIN_A=themis-pilot-a
PORT=13250
TAG=pilot
PG=postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67
# Custody files and their anchored SHA-256 (never in Git, Drive or OneDrive). The map is optional:
# without it the form keeps the search by name (030).
CUSTODY="
$SELECTOR.json a28c224d489c0a2f89fd213f03c44f447f528f245a578cf3232bf735d581e4ee
SYN-CAT-DPA2026.json 64f4b6af317e7c13c62b4970a19ee739e58748e3a7b69da0e6b433192d358a9c
SYN-CAT-CIUO08.json 240b3709aae36fca08689058f3ac2a241a26f6b61be23db7e501fc7073731eb1
SYN-MAP-DPA2026.json c8aa50b6406c54f6f2e618e3136a00ff842bf950e45d08d01aa29e1675d753c0
"

case "${1:-}" in up|update|down|check|backup|restore-check) ;; *) echo "uso: up.sh up | update | down | check | backup | restore-check <archivo>" >&2; exit 2;; esac
[ "${THEMIS_PILOT_ENABLE:-}" = yes ] || { echo "Perfil de Internet deshabilitado (THEMIS_PILOT_ENABLE=yes para activarlo, con autorización)" >&2; exit 2; }
: "${THEMIS_DEMO_DOMAIN:?}" "${THEMIS_H11_SERVE_DIR:?}" "${THEMIS_H11_ACT:?}"
: "${THEMIS_H11_PUBLICATION_ACT:?Publishing the H11 catalogue is not authorised: stop}"
R="docker compose -p $RESEARCH --env-file $SECRETS/research.env -f scripts/research/compose.yaml -f scripts/research/compose.integration.yaml -f scripts/research/compose.h11-campaign.yaml"
A="docker compose -p $DOMAIN_A --env-file $SECRETS/domain-a.env -f compose.yaml -f scripts/research/compose.form.yaml -f scripts/research/compose.h11-web.yaml -f deploy/pilot-s1/compose.caddy.yaml"
DB="$RESEARCH-research-db-1"
JOURNALD_CONF=/etc/systemd/journald.conf.d/themis-30d.conf

custody() {
  case "$THEMIS_H11_SERVE_DIR" in "$(pwd)"*) echo "La carpeta de custodia no puede estar en el repositorio" >&2; exit 1;; esac
  echo "$CUSTODY" | while read -r file sum; do
    [ -n "$file" ] || continue
    if [ ! -f "$THEMIS_H11_SERVE_DIR/$file" ]; then
      [ "$file" = SYN-MAP-DPA2026.json ] && { echo "Aviso: falta $file; el formulario usará solo la búsqueda por nombre" >&2; continue; }
      echo "Falta $file en la carpeta de custodia" >&2; exit 1
    fi
    [ "$(sha256sum "$THEMIS_H11_SERVE_DIR/$file" | cut -d' ' -f1)" = "$sum" ] || { echo "Huella distinta: $file" >&2; exit 1; }
  done
}

case "${1:-}" in
down)
  $A down --remove-orphans
  $R --profile form down --remove-orphans
  echo "Detenido. Los volúmenes se conservan: 'down -v' y borrar $SECRETS solo al destruir el piloto (D-24)."
  exit 0;;
check)
  # Health: every container healthy or running, the public routes that must answer and the ones
  # that must not, and no access log in Caddy. Prints status codes and counts only.
  $R ps --format '{{.Service}} {{.State}} {{.Health}}'
  $A ps --format '{{.Service}} {{.State}} {{.Health}}'
  D="https://$THEMIS_DEMO_DOMAIN"
  for path in / /research /research/retiro /research-catalog/SYN-CAT-CIUO08.json /research-catalog/SYN-MAP-DPA2026.json \
      "/research-selector-h11/$SELECTOR.json" /workspace /access /directory /research-prototype /api/v1/health /research-catalog/x.json; do
    echo "$path $(curl -so /dev/null -w '%{http_code}' "$D$path")"
  done
  echo "caddy access log lines: $(docker logs "$DOMAIN_A-caddy-1" 2>&1 | grep -c '"request"' || true)"
  # 037 (P10-10, PIL-09): technical logs kept 30 days in journald, with no size-based copy.
  echo "log driver: $(docker info --format '{{.LoggingDriver}}')"
  echo "containers not on journald: $(docker ps -q | xargs -r docker inspect -f '{{.HostConfig.LogConfig.Type}}' | grep -vc '^journald$' || true)"
  echo "journald retention: $(grep -hs '^MaxRetentionSec=' $JOURNALD_CONF || echo missing)"
  exit 0;;
backup)
  # 037 (MNE-12): encrypted logical backup of the scientific cluster with its own backup role
  # (pg_read_all_data); the plain dump never touches the disk (backup.sh). The domain A holds
  # nothing of the pilot. Secrets are NOT included: keep RESEARCH_FORM_CODE_SECRET and the backup
  # passphrase offline apart; RESEARCH_FORM_ORG_KEY never goes to backups.
  sh deploy/pilot-s1/backup.sh backup "$DB" "$SECRETS/research.env" "$BACKUPS" "$SECRETS/backup.pass"
  exit 0;;
restore-check)
  # Decrypts and restores into a throwaway PostgreSQL 17 with no network, never into the pilot.
  # Prints table and row counts only. Full recovery: see README §5.
  sh deploy/pilot-s1/backup.sh restore-check "${2:?uso: up.sh restore-check <archivo.dump.gpg>}" "$SECRETS/backup.pass" "$PG"
  exit 0;;
up|update) ;;
*) echo "uso: up.sh up | update | down | check | backup | restore-check <archivo>" >&2; exit 2;;
esac

# up / update: idempotent. The first run creates the secrets and opens the campaign; later runs
# (update, after `git pull` of the reviewed branch) rebuild the images, apply pending migrations
# and restart the containers, keeping volumes, secrets and the campaign.
# 037 (P10-10, PIL-09): refuse to start unless technical logs go to journald with 30-day retention
# and no size-based cache (README §8, step 5), so no log outlives 30 days.
[ "$(docker info --format '{{.LoggingDriver}}')" = journald ] || { echo "Registros: el demonio Docker debe usar journald (README §8, paso 5)" >&2; exit 1; }
grep -qs '^MaxRetentionSec=30day$' "$JOURNALD_CONF" || { echo "Registros: falta la retención de 30 días en $JOURNALD_CONF (README §8, paso 5)" >&2; exit 1; }
custody
secret() { od -An -N16 -tx1 /dev/urandom | tr -d ' \n'; }
if [ ! -d "$SECRETS" ]; then
  [ "$1" = up ] || { echo "No hay piloto que actualizar: use 'up'" >&2; exit 1; }
  umask 077; mkdir -p "$SECRETS"
  CAMPAIGN="SYN-CAMP-pilot-$(secret | cut -c1-8)"
  APP=$(secret)
  {
    for role in ADMIN MIGRATOR OPERATOR APPROVER ANALYST BACKUP IMPORTER; do echo "RESEARCH_DB_${role}_PASSWORD=$(secret)"; done
    echo "RESEARCH_DB_APP_PASSWORD=$APP"
    echo "RESEARCH_FORM_CAMPAIGN=$CAMPAIGN"
    echo "RESEARCH_FORM_INSTRUMENT=$INSTRUMENT"
    echo "RESEARCH_FORM_SELECTOR=$SELECTOR"
    echo "THEMIS_H11_ACT=$THEMIS_H11_ACT"
    echo "THEMIS_H11_SERVE_DIR=$THEMIS_H11_SERVE_DIR"
  } > "$SECRETS/research.env"
  {
    echo "THEMIS_MODE=dev"; echo "THEMIS_WEB_PORT=$PORT"; echo "THEMIS_IMAGE_TAG=$TAG"
    echo "DB_ADMIN_PASSWORD=$(secret)"; echo "DB_APP_PASSWORD=$(secret)"; echo "DB_MIGRATION_PASSWORD=$(secret)"
    echo "RESEARCH_DB_APP_PASSWORD=$APP"; echo "RESEARCH_FORM_CAMPAIGN=$CAMPAIGN"
    echo "RESEARCH_FORM_CODE_SECRET=$(secret)$(secret)"
    echo "RESEARCH_FORM_INSTRUMENT=$INSTRUMENT"
    # ADR-0031: independent key of the organisation reference; never for the web or backups.
    echo "RESEARCH_FORM_ORG_KEY=$(secret)$(secret)"; echo "RESEARCH_FORM_CATALOG_DIR=/h11"
    echo "RESEARCH_NETWORK=${RESEARCH}_research-backend"
    echo "THEMIS_H11_ACT=$THEMIS_H11_ACT"; echo "THEMIS_H11_SERVE_DIR=$THEMIS_H11_SERVE_DIR"
    echo "THEMIS_DEMO_DOMAIN=$THEMIS_DEMO_DOMAIN"
    echo "THEMIS_H11_PUBLICATION_ACT=$THEMIS_H11_PUBLICATION_ACT"
  } > "$SECRETS/domain-a.env"
  FIRST=1
fi
# 037: passphrase of the encrypted backups (also for pilots created before it existed).
[ -s "$SECRETS/backup.pass" ] || (umask 077; printf '%s%s' "$(secret)" "$(secret)" > "$SECRETS/backup.pass")
# The campaign fixes its instrument when it opens: an earlier pilot keeps its version (no silent
# change); serving another version there needs a new campaign (destroy and redeploy, D-24).
grep -q "^RESEARCH_FORM_INSTRUMENT=$INSTRUMENT$" "$SECRETS/domain-a.env" || echo "Aviso: el piloto existente conserva su instrumento; $INSTRUMENT requiere una campaña nueva" >&2

docker pull -q "$PG" >/dev/null
docker build -q -t themis-api:test -t "themis-api:$TAG" apps/api >/dev/null
docker build -q -t "themis-web:$TAG" apps/web >/dev/null
HEAD=$(docker run --rm --network none "themis-api:$TAG" alembic heads | cut -d' ' -f1)
grep -q '^THEMIS_SCHEMA_REVISION=' "$SECRETS/domain-a.env" || echo "THEMIS_SCHEMA_REVISION=$HEAD" >> "$SECRETS/domain-a.env"

$R up -d --wait --wait-timeout 180 research-db
$R --profile migration run --rm research-migrate
$R --profile provision run --rm research-provision
if [ "${FIRST:-0}" = 1 ]; then $R --profile form run --rm research-form-campaign; fi

$A up -d --wait --wait-timeout 180 db
if [ "${FIRST:-0}" = 1 ]; then
  $A run --rm --no-deps migrate alembic upgrade head
  $A run --rm --no-deps migrate python -m themis.dike.lifecycle.operator initialize
fi
$A up -d --no-build --wait --wait-timeout 300
echo "Piloto S1 sintético en https://$THEMIS_DEMO_DOMAIN/research"
