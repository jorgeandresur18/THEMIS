#!/bin/sh
# S1 pilot on one VPS (ADR-0030, 028): the same stacks as scripts/research/check_form.ps1
# -Variant H11, plus Caddy. Synthetic campaign, synthetic profile (RESEARCH_FORM_MODE=synthetic_test,
# SYN codes, themis_research_test): it cannot collect real responses. NOT DEPLOYED: running it
# needs the owner's authorisation (B-1) and the act that publishes the H11 catalogue.
#
# Required environment:
#   THEMIS_DEMO_DOMAIN          approved domain, with its A/AAAA record pointing here
#   THEMIS_H11_SERVE_DIR        absolute folder holding H11-UED-SEL-1.0.0.json and the DPA 2026
#                               catalogue SYN-CAT-DPA2026.json (outside the repo; 029, ADR-0031)
#   THEMIS_H11_ACT              act that authorises H11 in the campaign (ADR-0030)
#   THEMIS_H11_PUBLICATION_ACT  act that authorises publishing the catalogue; without it, stop
# Usage: sh deploy/pilot-s1/up.sh up | down
set -eu
cd "$(dirname "$0")/../.."
: "${THEMIS_DEMO_DOMAIN:?}" "${THEMIS_H11_SERVE_DIR:?}" "${THEMIS_H11_ACT:?}"
: "${THEMIS_H11_PUBLICATION_ACT:?Publishing the H11 catalogue is not authorised: stop}"
SELECTOR=H11-UED-SEL-1.0.0
INSTRUMENT=SYN-INSTR-S1-v0.2
SECRETS=deploy/pilot-s1/.secrets
RESEARCH=themis-research-pilot
DOMAIN_A=themis-pilot-a
PORT=13250
TAG=pilot
R="docker compose -p $RESEARCH --env-file $SECRETS/research.env -f scripts/research/compose.yaml -f scripts/research/compose.integration.yaml -f scripts/research/compose.h11-campaign.yaml"
A="docker compose -p $DOMAIN_A --env-file $SECRETS/domain-a.env -f compose.yaml -f scripts/research/compose.form.yaml -f scripts/research/compose.h11-web.yaml -f deploy/pilot-s1/compose.caddy.yaml"

if [ "${1:-}" = down ]; then
  $A down --remove-orphans
  $R --profile form down --remove-orphans
  echo "Detenido. Los volúmenes se conservan: 'down -v' y borrar $SECRETS solo al destruir el piloto (D-24)."
  exit 0
fi
[ "${1:-}" = up ] || { echo "uso: up.sh up | down" >&2; exit 2; }
case "$THEMIS_H11_SERVE_DIR" in "$(pwd)"*) echo "La carpeta H11 no puede estar en el repositorio" >&2; exit 1;; esac
[ -f "$THEMIS_H11_SERVE_DIR/$SELECTOR.json" ] || { echo "Falta $SELECTOR.json" >&2; exit 1; }
[ -f "$THEMIS_H11_SERVE_DIR/SYN-CAT-DPA2026.json" ] || { echo "Falta SYN-CAT-DPA2026.json" >&2; exit 1; }

secret() { od -An -N16 -tx1 /dev/urandom | tr -d ' \n'; }
if [ ! -d "$SECRETS" ]; then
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

docker pull -q postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67 >/dev/null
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
