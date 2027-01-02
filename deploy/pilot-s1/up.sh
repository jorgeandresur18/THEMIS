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
#   THEMIS_PILOT_REHEARSAL      optional, `local` (040): rehearsal on the owner's machine, see below
#   THEMIS_PILOT_PROFILE        optional (041, ADR-0033 Proposed): `synthetic_test` (default) or
#                               `real_r1`. The real profile has its own projects, cluster
#                               (themis_research_real), secrets and backups, and it refuses to start
#                               until the frozen real versions exist (B-6), THEMIS_R1_ACT names the
#                               owner's R1 act and THEMIS_R1_INSTRUMENT the frozen THM- version.
#                               `up` never opens it: `open-r1` does, after an explicit confirmation
#                               (docs/R1-OPENING.md). 053: `real_check` exists only in the local
#                               rehearsal, to run open-r1 and close-r1 end to end with the
#                               THM-CHECK- twin, fabricated answers and a disposable cluster.
# Usage: sh deploy/pilot-s1/up.sh up | update | start | down | check | status | withdraw | backup | restore-check <file>
#        | restore <dump.gpg> <journal.jsonl.gpg> | admin-account <n> | admin-password <n> | open-r1 [step] | close-r1
#
# 053 (ADR-0035, Proposed): private research panel (compose.admin.yaml) on 127.0.0.1:13270 of the
# server only, through an SSH tunnel; `admin-account <n>` creates its research_admin account.
# `open-r1` runs the five steps of the real opening (operator and approver roles, both held by the
# owner, and the R1 act); `close-r1` publishes the withdrawal deadline once the campaign is closed.
#
# 042-A (C-08): withdrawals are applied with `withdraw` (research-withdraw, ADR-0026), which writes the
# withdrawal journal of the project in its own volume (<research project>-lifecycle). `backup` copies
# the journal, encrypted, after the dump. `restore` needs both files, reapplies every withdrawal of
# the journal before anything serves, and leaves a marker in the secrets folder until that
# reconciliation succeeds: while the marker exists, up, update and withdraw refuse to run.
set -eu
cd "$(dirname "$0")/../.."
SELECTOR=H11-UED-SEL-1.0.0
INSTRUMENT=SYN-INSTR-S1-v0.4
SECRETS=deploy/pilot-s1/.secrets
BACKUPS=deploy/pilot-s1/backups
# 056: public follow-up of R1 that the panel writes and the web reads (rounded counts only).
PUBLIC=deploy/pilot-s1/public
# 057: encrypted microdata exports of this profile (up.sh microdata-export); never in Git.
MICRODATA=deploy/pilot-s1/microdata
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

USAGE="uso: up.sh up | update | admin-update | start | down | check | status | withdraw | backup | restore-check <archivo> | restore <volcado.gpg> <diario.gpg> | admin-account <n> | admin-password <n> | open-r1 [paso] | close-r1 | microdata-export | microdata-status"
case "${1:-}" in up|update|admin-update|start|down|check|status|withdraw|backup|restore-check|restore|admin-account|admin-password|open-r1|close-r1|microdata-export|microdata-status) ;; *) echo "$USAGE" >&2; exit 2;; esac
[ "${THEMIS_PILOT_ENABLE:-}" = yes ] || { echo "Perfil de Internet deshabilitado (THEMIS_PILOT_ENABLE=yes para activarlo, con autorizaciÃ³n)" >&2; exit 2; }
: "${THEMIS_DEMO_DOMAIN:?}" "${THEMIS_H11_SERVE_DIR:?}" "${THEMIS_H11_ACT:?}"
: "${THEMIS_H11_PUBLICATION_ACT:?Publishing the H11 catalogue is not authorised: stop}"
# 040: local rehearsal of this same procedure on the owner's machine (THEMIS_PILOT_REHEARSAL=local).
# Own projects, image tag, secrets and backups (deploy/pilot-s1/.rehearsal/, git-ignored), domain
# `localhost` only, Caddy with its internal certificate on 127.0.0.1:80/443 (never reachable from
# the Internet) and no journald requirement (Docker Desktop). It never replaces the server checks
# of README Â§8, and it never touches the pilot's projects, volumes or secrets.
REHEARSAL="${THEMIS_PILOT_REHEARSAL:-}"
EXTRA=""
CURL="curl"
CAMPAIGN_PREFIX=SYN-CAMP-pilot
case "$REHEARSAL" in
"") ;;
local)
  [ "$THEMIS_DEMO_DOMAIN" = localhost ] || { echo "El ensayo local solo admite THEMIS_DEMO_DOMAIN=localhost" >&2; exit 2; }
  SECRETS=deploy/pilot-s1/.rehearsal/secrets
  BACKUPS=deploy/pilot-s1/.rehearsal/backups
  PUBLIC=deploy/pilot-s1/.rehearsal/public
  MICRODATA=deploy/pilot-s1/.rehearsal/microdata
  RESEARCH=themis-research-rehearsal
  DOMAIN_A=themis-rehearsal-a
  PORT=13253
  TAG=rehearsal
  EXTRA="-f deploy/pilot-s1/compose.rehearsal.yaml"
  CURL="curl -k"
  CAMPAIGN_PREFIX=SYN-CAMP-rehearsal;;
*) echo "THEMIS_PILOT_REHEARSAL solo admite 'local'" >&2; exit 2;;
esac
# 041 (ADR-0033, Proposed): dataset profile. Synthetic and real never share a project, cluster,
# volume, secret or backup, and never run at the same time on one server.
PROFILE="${THEMIS_PILOT_PROFILE:-synthetic_test}"
DBNAME=themis_research_test
REAL_R=""
REAL_A=""
OTHER_A=themis-r1-a
ANCHORS="$(pwd)/docs/HERMES-RESEARCH-ANCHORS-REAL.json"
case "$PROFILE" in
synthetic_test) ;;
real_check)
  # 053: rehearsal of the real procedure, never on the server and never with real answers.
  [ "$REHEARSAL" = local ] || { echo "real_check solo existe en el ensayo local (THEMIS_PILOT_REHEARSAL=local)" >&2; exit 2; }
  : "${THEMIS_R1_ACT:?Falta el codigo de acta del ensayo}"
  case "${THEMIS_R1_INSTRUMENT:-}" in THM-CHECK-INSTR-*) ;; *) echo "El ensayo usa solo el gemelo THM-CHECK-INSTR-*" >&2; exit 2;; esac
  echo "$THEMIS_R1_ACT" | grep -Eq '^[A-Z0-9][A-Z0-9.-]{2,63}$' || { echo "Codigo de acta no valido" >&2; exit 2; }
  ANCHORS="$(pwd)/docs/HERMES-RESEARCH-ANCHORS-REAL-CHECK.json"
  SECRETS=deploy/pilot-s1/.rehearsal/secrets-check
  BACKUPS=deploy/pilot-s1/.rehearsal/backups-check
  PUBLIC=deploy/pilot-s1/.rehearsal/public-check
  MICRODATA=deploy/pilot-s1/.rehearsal/microdata-check
  RESEARCH=themis-research-rehearsal-check
  DOMAIN_A=themis-rehearsal-check-a
  OTHER_A=themis-rehearsal-a
  PORT=13254
  CAMPAIGN_PREFIX=THM-CHECK-CAMP-r1
  INSTRUMENT="$THEMIS_R1_INSTRUMENT"
  DBNAME=themis_research_realcheck
  REAL_R="-f scripts/research/compose.real.yaml"
  REAL_A="-f scripts/research/compose.form-real.yaml";;
real_r1)
  [ -z "$REHEARSAL" ] || { echo "El perfil real no se ensaya aqui: use THEMIS_PILOT_PROFILE=real_check en el ensayo local" >&2; exit 2; }
  : "${THEMIS_R1_ACT:?Falta el acta de autorizacion de R1 del responsable (CP-09)}"
  : "${THEMIS_R1_INSTRUMENT:?Falta la version real congelada del instrumento (B-6)}"
  echo "$THEMIS_R1_ACT" | grep -Eq '^[A-Z0-9][A-Z0-9.-]{2,63}$' || { echo "Codigo de acta R1 no valido" >&2; exit 2; }
  case "$THEMIS_R1_INSTRUMENT" in THM-CHECK-*|SYN-*) echo "La version real no puede ser de prueba ni sintetica" >&2; exit 2;; THM-INSTR-*) ;; *) echo "Version real no valida" >&2; exit 2;; esac
  # Closed by construction until B-6: no frozen real version, no real anchors, nothing starts.
  [ "$(tr -d ' \r\n\t' < "$ANCHORS")" != "{}" ] || { echo "No hay versiones reales congeladas (B-6): la recopilacion real sigue cerrada" >&2; exit 1; }
  SECRETS=deploy/pilot-s1/.secrets-r1
  BACKUPS=deploy/pilot-s1/backups-r1
  PUBLIC=deploy/pilot-s1/public-r1
  MICRODATA=deploy/pilot-s1/microdata-r1
  RESEARCH=themis-research-r1
  DOMAIN_A=themis-r1-a
  OTHER_A=themis-pilot-a
  TAG=r1
  CAMPAIGN_PREFIX=THM-CAMP-r1
  INSTRUMENT="$THEMIS_R1_INSTRUMENT"
  DBNAME=themis_research_real
  REAL_R="-f scripts/research/compose.real.yaml"
  REAL_A="-f scripts/research/compose.form-real.yaml";;
*) echo "THEMIS_PILOT_PROFILE solo admite synthetic_test o real_r1 (y real_check en el ensayo local)" >&2; exit 2;;
esac
export RESEARCH_DB_NAME="$DBNAME"
# 053: the private panel reads the cluster with research_monitor (r0011), lists the backups of
# this profile and keeps its state next to the secrets (never in Git).
export RESEARCH_ADMIN_MODE="$PROFILE" THEMIS_ADMIN_USER="$(id -u):$(id -g)"
export THEMIS_ADMIN_BACKUPS_DIR="$(pwd)/$BACKUPS" THEMIS_ADMIN_STATE_DIR="$(pwd)/$SECRETS/admin-state"
# 056: created here, before any compose command mounts it (Docker would create it as root).
export THEMIS_R1_PUBLIC_DIR="$(pwd)/$PUBLIC"
mkdir -p "$PUBLIC" && chmod 755 "$PUBLIC"
admin_secret() {
  RESEARCH_DB_MONITOR_PASSWORD=$(grep -s '^RESEARCH_DB_MONITOR_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2 || true)
  export RESEARCH_DB_MONITOR_PASSWORD="${RESEARCH_DB_MONITOR_PASSWORD:-none}"
  # 057: research_microdata (r0013) for the responsable's view of each response (ADR-0036).
  RESEARCH_DB_MICRODATA_PASSWORD=$(grep -s '^RESEARCH_DB_MICRODATA_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2 || true)
  export RESEARCH_DB_MICRODATA_PASSWORD="${RESEARCH_DB_MICRODATA_PASSWORD:-none}"
}
# 058: the commit the panel image was built from (written by update and admin-update, so a
# `git pull` without a rebuild never makes the panel claim a version it does not run), and the
# DPA 2026 pixel map of the custody folder for the territory page (/dev/null when it is missing:
# a bind mount of a missing file would make Docker create a root-owned folder there).
THEMIS_ADMIN_REVISION=$(cat "$SECRETS/admin-state/revision" 2>/dev/null | grep -E '^[0-9a-f]{7,40}$' || true)
export THEMIS_ADMIN_REVISION
THEMIS_ADMIN_MAP_FILE=/dev/null
[ -f "$THEMIS_H11_SERVE_DIR/SYN-MAP-DPA2026.json" ] && THEMIS_ADMIN_MAP_FILE="$THEMIS_H11_SERVE_DIR/SYN-MAP-DPA2026.json"
export THEMIS_ADMIN_MAP_FILE
built_revision() {
  (umask 077; mkdir -p "$SECRETS/admin-state")
  git rev-parse --short=12 HEAD > "$SECRETS/admin-state/revision"
  THEMIS_ADMIN_REVISION=$(cat "$SECRETS/admin-state/revision"); export THEMIS_ADMIN_REVISION
}
# 057: panel accounts that may see each response (P-v1.0: only the responsable), for example
# research_admin-001; empty keeps the microdata view closed.
export THEMIS_ADMIN_MICRODATA_ACCOUNTS="${THEMIS_ADMIN_MICRODATA_ACCOUNTS:-}"
# 053 (r0011, RR-053-1): research_monitor executes only the aggregate functions of the panel. A
# cluster created before 053 lacks it (init-research.sh runs only on a new volume): create it, or
# set its password, as the bootstrap superuser before the migration grants it the functions.
monitor_role() {
  docker exec -i -e PGPASSWORD="$(grep '^RESEARCH_DB_ADMIN_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2)" \
    -e MONITOR_PASSWORD="$RESEARCH_DB_MONITOR_PASSWORD" "$DB" \
    psql -XAtq -v ON_ERROR_STOP=1 -h 127.0.0.1 -U research_admin -d "$DBNAME" -v database="$DBNAME" -f - >/dev/null <<'SQL'
\getenv monitor_password MONITOR_PASSWORD
SELECT NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'research_monitor') AS missing \gset
\if :missing
CREATE ROLE research_monitor NOINHERIT;
ALTER ROLE research_monitor SET default_transaction_read_only = on;
ALTER ROLE research_monitor SET statement_timeout = '10s';
ALTER ROLE research_monitor SET idle_in_transaction_session_timeout = '10s';
GRANT CONNECT ON DATABASE :"database" TO research_monitor;
\endif
ALTER ROLE research_monitor LOGIN PASSWORD :'monitor_password';
SQL
}
# 057 (r0013, ADR-0036): the same for research_microdata, before r0013 grants it its functions.
microdata_role() {
  docker exec -i -e PGPASSWORD="$(grep '^RESEARCH_DB_ADMIN_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2)" \
    -e MICRODATA_PASSWORD="$RESEARCH_DB_MICRODATA_PASSWORD" "$DB" \
    psql -XAtq -v ON_ERROR_STOP=1 -h 127.0.0.1 -U research_admin -d "$DBNAME" -v database="$DBNAME" -f - \
    >/dev/null < infra/postgres/microdata-role.sql
}
admin_secret
R="docker compose -p $RESEARCH --env-file $SECRETS/research.env -f scripts/research/compose.yaml -f scripts/research/compose.integration.yaml -f scripts/research/compose.h11-campaign.yaml $REAL_R"
A="docker compose -p $DOMAIN_A --env-file $SECRETS/domain-a.env -f compose.yaml -f scripts/research/compose.form.yaml -f scripts/research/compose.h11-web.yaml $REAL_A -f deploy/pilot-s1/compose.caddy.yaml -f deploy/pilot-s1/compose.admin.yaml $EXTRA"
DB="$RESEARCH-research-db-1"
JOURNALD_CONF=/etc/systemd/journald.conf.d/themis-30d.conf
# 042-A (C-08): withdrawal journal of this project, and the marker of an unreconciled recovery.
LIFECYCLE="$RESEARCH-lifecycle"
RECONCILE="$SECRETS/.reconcile-pending"
export RESEARCH_LIFECYCLE_VOLUME="$LIFECYCLE" RESEARCH_BACKUP_VOLUME="$RESEARCH-unused"
W="$R -f scripts/research/compose.archive.yaml"
unreconciled() {
  [ ! -e "$RECONCILE" ] || { echo "Recuperacion sin reconciliar con el diario de retiro: repita 'up.sh restore' (no se reabre el servicio)" >&2; exit 1; }
}
journal_volume() {
  # A new, empty journal for a project that has none yet (first deployment). Never overwritten.
  docker volume inspect "$LIFECYCLE" >/dev/null 2>&1 && return 0
  docker volume create --label themis.domain=research --label themis.purpose=journal "$LIFECYCLE" >/dev/null
  docker run --rm --network none -v "$LIFECYCLE:/var/lib/research-lifecycle" --entrypoint sh "$PG" -ec \
    'set -C; : > /var/lib/research-lifecycle/journal.jsonl; sync'
}

custody() {
  case "$THEMIS_H11_SERVE_DIR" in "$(pwd)"*) echo "La carpeta de custodia no puede estar en el repositorio" >&2; exit 1;; esac
  echo "$CUSTODY" | while read -r file sum; do
    [ -n "$file" ] || continue
    if [ ! -f "$THEMIS_H11_SERVE_DIR/$file" ]; then
      [ "$file" = SYN-MAP-DPA2026.json ] && { echo "Aviso: falta $file; el formulario usarÃ¡ solo la bÃºsqueda por nombre" >&2; continue; }
      echo "Falta $file en la carpeta de custodia" >&2; exit 1
    fi
    [ "$(sha256sum "$THEMIS_H11_SERVE_DIR/$file" | cut -d' ' -f1)" = "$sum" ] || { echo "Huella distinta: $file" >&2; exit 1; }
  done
}

# 051: public observatory build, outside the repository. Without it the observatory and the
# directory answer "no disponible"; a build that is not public stops the deployment.
export THEMIS_OBSERVATORY_DIR="${THEMIS_OBSERVATORY_DIR:-/srv/observatory}"
observatory() {
  case "$THEMIS_OBSERVATORY_DIR" in "$(pwd)"*) echo "Los datos del observatorio no pueden estar en el repositorio" >&2; exit 1;; esac
  current="$THEMIS_OBSERVATORY_DIR/current.json"
  [ -f "$current" ] || { echo "Aviso: no hay construccion publica del observatorio en $THEMIS_OBSERVATORY_DIR" >&2; return 0; }
  build=$(grep -o '"build": *"[0-9TZ]*"' "$current" | grep -o '[0-9]\{8\}T[0-9]\{6\}Z')
  manifest="$THEMIS_OBSERVATORY_DIR/$build/build-manifest.json"
  grep -q '"profile": *"public"' "$manifest" 2>/dev/null || { echo "La construccion del observatorio no es publica: no se despliega" >&2; exit 1; }
  expected=$(grep -o '"manifest_sha256": *"[0-9a-f]*"' "$current" | grep -o '[0-9a-f]\{64\}')
  [ "$(sha256sum "$manifest" | cut -d' ' -f1)" = "$expected" ] || { echo "Huella distinta: manifiesto del observatorio" >&2; exit 1; }
}

case "${1:-}" in
start)
  # 053-B: boot of the server (deploy/pilot-s1/themis-pilot.service). Starts the containers that the
  # last `update` left, with its images, secrets and schema: never builds, pulls, migrates, provisions
  # or opens a campaign. Anything missing stops it and asks for `update`.
  unreconciled
  [ -d "$SECRETS" ] || { echo "No hay piloto: use 'up'" >&2; exit 1; }
  for image in "themis-api:$TAG" "themis-web:$TAG"; do
    docker image inspect "$image" >/dev/null 2>&1 || { echo "Falta la imagen $image: use 'update'" >&2; exit 1; }
  done
  if [ -n "$(docker ps -q --filter "label=com.docker.compose.project=$OTHER_A")" ]; then
    echo "El otro perfil ($OTHER_A) esta en ejecucion" >&2; exit 1
  fi
  custody
  observatory
  $R up -d --no-build --wait --wait-timeout 180 research-db
  $A up -d --no-build --wait --wait-timeout 300
  # 058: when the boot service last started THEMIS, for the infrastructure page of the panel.
  date -u +%Y-%m-%dT%H:%M:%SZ > "$SECRETS/admin-state/last-start" 2>/dev/null || true
  echo "Arrancado sin cambios de codigo, imagenes ni esquema"
  exit 0;;
admin-update)
  # 058: new code of the private panel only. Rebuilds the API image and recreates the admin
  # container (and its gate), leaving the public web, the API, Caddy and both databases running.
  # Refuses when the new code needs a migration of either domain: then `update` is the way. The
  # public API keeps its running container; it picks up the rebuilt image at its next recreation.
  unreconciled
  [ -d "$SECRETS" ] || { echo "No hay piloto: use 'up'" >&2; exit 1; }
  docker build -q -t themis-api:test -t "themis-api:$TAG" apps/api >/dev/null
  HEAD=$(docker run --rm --network none "themis-api:$TAG" alembic heads | cut -d' ' -f1)
  DECLARED=$(grep '^THEMIS_SCHEMA_REVISION=' "$SECRETS/domain-a.env" | cut -d= -f2)
  [ "$DECLARED" = "$HEAD" ] || { echo "El dominio A cambia ($DECLARED -> $HEAD): use 'up.sh update'" >&2; exit 1; }
  RHEAD=$(docker run --rm --network none -v "$(pwd)/apps/api:/r:ro" -w /r "themis-api:$TAG" \
    alembic -c research-alembic.ini heads | cut -d' ' -f1)
  RCURRENT=$(docker exec -e PGPASSWORD="$(grep '^RESEARCH_DB_BACKUP_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2)" "$DB" \
    psql -XAtq -h 127.0.0.1 -U research_backup -d "$DBNAME" -c 'SELECT version_num FROM ops.alembic_version')
  [ -n "$RHEAD" ] && [ "$RCURRENT" = "$RHEAD" ] || { echo "El esquema cientifico cambia (${RCURRENT:-?} -> ${RHEAD:-?}): use 'up.sh update'" >&2; exit 1; }
  built_revision
  $A up -d --no-build --no-deps --wait --wait-timeout 180 admin admin-gate
  echo "Panel actualizado a $THEMIS_ADMIN_REVISION (esquemas $HEAD y $RHEAD sin cambios)"
  exit 0;;
down)
  $A down --remove-orphans
  $R --profile form down --remove-orphans
  echo "Detenido. Los volÃºmenes se conservan: 'down -v' y borrar $SECRETS solo al destruir el piloto (D-24)."
  exit 0;;
check)
  # Health: every container healthy or running, the public routes that must answer and the ones
  # that must not, and no access log in Caddy. Prints status codes and counts only.
  $R ps --format '{{.Service}} {{.State}} {{.Health}}'
  $A ps --format '{{.Service}} {{.State}} {{.Health}}'
  D="https://$THEMIS_DEMO_DOMAIN"
  for path in / /fuentes /research /research/retiro /research-catalog/SYN-CAT-CIUO08.json /research-catalog/SYN-MAP-DPA2026.json \
      "/research-selector-h11/$SELECTOR.json" /workspace /workspace/cases /access /directory /directory/SYN-ORG-0001 \
      /research-prototype /api/v1/health /api/v1/auth/login /docs /openapi.json /research-catalog/x.json \
      /observatorio /directorio /observatory/data/panorama.json "/observatory/companies?q=banco" /observatory/territory/SYN-MAP-DPA2026.json \
      /observatory /ranking-prototype /observatory/data/x.json /admin /admin/acceso /admin/estilo.css; do
    echo "$path $($CURL -so /dev/null -w '%{http_code}' "$D$path")"
  done
  echo "http redirect: $($CURL -so /dev/null -w '%{http_code}' "http://$THEMIS_DEMO_DOMAIN/")"
  echo "caddy access log lines: $(docker logs "$DOMAIN_A-caddy-1" 2>&1 | grep -c 'http.log.access' || true)"
  # 040: Caddy's warnings keep the request without who made it or what was asked (Caddyfile).
  echo "caddy log lines with client IP, path or headers: $(docker logs "$DOMAIN_A-caddy-1" 2>&1 | grep -c -e '"remote_ip"' -e '"client_ip"' -e '"uri"' -e '"headers"' || true)"
  # 040: no secret reaches the browser. The web container receives no RESEARCH_* or DB_* variable
  # (AC-17), and no secret value of domain-a.env appears in the built client files. Counts only.
  echo "web RESEARCH_/DB_ variables: $(docker exec "$DOMAIN_A-web-1" env | grep -c -e '^RESEARCH_' -e '^DB_' || true)"
  leaks=0
  for value in $(grep -e '_SECRET=' -e '_KEY=' -e '_PASSWORD=' "$SECRETS/domain-a.env" | cut -d= -f2); do
    if docker exec "$DOMAIN_A-web-1" grep -rqF "$value" /app/.next/static /app/public; then leaks=$((leaks + 1)); fi
  done
  echo "secret values in web client files: $leaks"
  # 037 (P10-10, PIL-09): technical logs kept 30 days in journald, with no size-based copy.
  echo "log driver: $(docker info --format '{{.LoggingDriver}}')"
  echo "containers not on journald: $(docker ps -q | xargs -r docker inspect -f '{{.HostConfig.LogConfig.Type}}' | grep -vc '^journald$' || true)"
  echo "journald retention: $(grep -hs '^MaxRetentionSec=' $JOURNALD_CONF || echo missing)"
  echo "journald to syslog: $(grep -hs '^ForwardToSyslog=' $JOURNALD_CONF || echo missing)"
  exit 0;;
status)
  # 040 (Â§14): private status for the owner, only through SSH on the server (no web route). Reads
  # aggregate counters and the campaign state with the read-only backup role: never answers,
  # codes, organisation references or keys. Partial answers are never stored: the form sends
  # everything at the end, so Â«started without sendingÂ» is approximated from the counters.
  $R ps --format '{{.Service}} {{.State}} {{.Health}}'
  $A ps --format '{{.Service}} {{.State}} {{.Health}}'
  if docker exec "$DB" pg_isready -q -h 127.0.0.1; then echo "base cientÃ­fica: disponible"; else echo "base cientÃ­fica: NO disponible"; fi
  echo "portada: $($CURL -so /dev/null -w '%{http_code}' "https://$THEMIS_DEMO_DOMAIN/")"
  PASS=$(grep '^RESEARCH_DB_BACKUP_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2)
  docker exec -e PGPASSWORD="$PASS" "$DB" psql -XAtq -h 127.0.0.1 -U research_backup -d "$DBNAME" -c "
    SELECT 'campaÃ±a ' || code || ': ' || status || coalesce(' (' || pause_reason || ')', '') || coalesce(' (' || close_reason || ')', '')
      || ', plazo ' || to_char(deadline AT TIME ZONE 'America/Guayaquil', 'YYYY-MM-DD') FROM admission.campaigns ORDER BY opens_at;
    SELECT label || '=' || coalesce(sum(c.value), 0) FROM (VALUES
      (1, 'CNT-01', 'hojas_de_informaciÃ³n_abiertas'), (2, 'CNT-02', 'consentimientos'),
      (3, 'CNT-03', 'rechazos_del_consentimiento'), (4, 'CNT-04', 'terminadas_por_F1'),
      (5, 'CNT-05', 'terminadas_por_F2'), (6, 'CNT-06', 'respuestas_guardadas'),
      (7, 'CNT-07', 'duplicados_rechazados'), (8, 'CNT-09', 'envÃ­os_rechazados_RL'),
      (9, 'CNT-10', 'retiros_aplicados'), (10, 'CNT-11', 'rechazadas_tras_el_lÃ­mite'),
      (11, 'CNT-12', 'rechazadas_tras_el_plazo')) AS k(o, code, label)
      LEFT JOIN admission.counters c ON c.code = k.code GROUP BY k.o, label ORDER BY k.o;
    SELECT 'respuestas_en_la_base=' || count(*) FROM corpus.responses;
    SELECT 'retiros_solicitados_pendientes=' || count(*) FILTER (WHERE requested) FROM withdrawal.codes;"
  echo "parciales: no se guardan (iniciadas sin enviar â‰ˆ consentimientos âˆ’ terminadas por F1/F2 âˆ’ respuestas guardadas)"
  # Free-tier consumption: disk, memory, containers and outbound traffic since the last boot.
  df -h . 2>/dev/null | tail -1 | awk '{print "disco: usado " $3 " de " $2 " (" $5 ")"}'
  if command -v free >/dev/null 2>&1; then free -m | awk 'NR==2 {print "memoria: " $3 " MB usados de " $2 " MB"}'; fi
  docker stats --no-stream --format '{{.Name}} cpu={{.CPUPerc}} mem={{.MemUsage}}' | grep -e "$RESEARCH" -e "$DOMAIN_A" || true
  echo "respaldos locales: $(ls "$BACKUPS"/*.gpg 2>/dev/null | wc -l) archivo(s)"
  # 042-A: entries of the withdrawal journal (counts only) and an unreconciled recovery, if any.
  # (docker run would create a missing named volume, so it is inspected first)
  if docker volume inspect "$LIFECYCLE" >/dev/null 2>&1; then
    echo "diario de retiro: $(docker run --rm --network none -v "$LIFECYCLE:/j:ro" --entrypoint sh "$PG" -c 'wc -l < /j/journal.jsonl') entradas"
  else
    echo "diario de retiro: ausente"
  fi
  if [ -e "$RECONCILE" ]; then echo "AVISO: recuperacion sin reconciliar; el servicio no debe reabrirse"; fi
  if [ -r /proc/net/dev ]; then
    awk 'NR > 2 && $1 !~ /^(lo|docker|veth|br-)/ {sub(":", "", $1); printf "salida desde el arranque %s: %.2f GB\n", $1, $10 / 1e9}' /proc/net/dev
  fi
  echo "crÃ©dito y salida mensual: compruÃ©belos en el portal del proveedor (README Â§8, paso 10)"
  exit 0;;
backup)
  # 037 (MNE-12): encrypted logical backup of the scientific cluster with its own backup role
  # (pg_read_all_data); the plain dump never touches the disk (backup.sh). The domain A holds
  # nothing of the pilot. Secrets are NOT included: keep RESEARCH_FORM_CODE_SECRET and the backup
  # passphrase offline apart; RESEARCH_FORM_ORG_KEY never goes to backups.
  sh deploy/pilot-s1/backup.sh backup "$DB" "$SECRETS/research.env" "$BACKUPS" "$SECRETS/backup.pass"
  # 042-A: the journal after the dump, so the copy is never older than the dump it goes with.
  sh deploy/pilot-s1/backup.sh journal-backup "$LIFECYCLE" "$BACKUPS" "$SECRETS/backup.pass" "$PG"
  exit 0;;
withdraw)
  # 042-A (ADR-0026): the operator applies the requested withdrawals: intent in the journal, deletion
  # in one transaction, `applied` in the journal. Prints counts only. Then an encrypted copy of the
  # journal goes to the backups folder, to be copied off the server with the latest dump.
  unreconciled
  docker volume inspect "$LIFECYCLE" >/dev/null 2>&1 || { echo "Falta el diario de retiro ($LIFECYCLE): ejecute 'up.sh update'" >&2; exit 1; }
  $W --profile withdraw run --rm research-withdraw --environment "$RESEARCH"
  sh deploy/pilot-s1/backup.sh journal-backup "$LIFECYCLE" "$BACKUPS" "$SECRETS/backup.pass" "$PG"
  exit 0;;
restore-check)
  # Decrypts and restores into a throwaway PostgreSQL 17 with no network, never into the pilot.
  # Prints table and row counts only. Full recovery: see README Â§5.
  sh deploy/pilot-s1/backup.sh restore-check "${2:?uso: up.sh restore-check <archivo.dump.gpg>}" "$SECRETS/backup.pass" "$PG"
  exit 0;;
restore)
  # 040 (README Â§5): full recovery after losing the scientific volume or the server. Needs the
  # original secrets back in $SECRETS (kept offline apart) and refuses if the cluster volume
  # exists, so it never overwrites data. Then `update` applies migrations and starts everything.
  # 042-A (C-08): the journal copy is mandatory; the marker blocks up, update and withdraw until the
  # journal has been verified and every withdrawal in it reapplied to the restored cluster.
  FILE="${2:?uso: up.sh restore <volcado.dump.gpg> <diario.jsonl.gpg>}"
  JFILE="${3:?uso: up.sh restore <volcado.dump.gpg> <diario.jsonl.gpg> (sin el diario no se restaura)}"
  [ -s "$SECRETS/research.env" ] && [ -s "$SECRETS/backup.pass" ] || { echo "Restaure primero los secretos originales en $SECRETS" >&2; exit 1; }
  if docker volume inspect "${RESEARCH}_research-db-data" >/dev/null 2>&1; then
    echo "El volumen ${RESEARCH}_research-db-data existe: no se sobrescribe (restaure solo en un clÃºster nuevo)" >&2; exit 1
  fi
  docker pull -q "$PG" >/dev/null
  $R up -d --wait --wait-timeout 180 research-db
  : > "$RECONCILE"
  docker image inspect themis-api:test >/dev/null 2>&1 || docker build -q -t themis-api:test -t "themis-api:$TAG" apps/api >/dev/null
  sh deploy/pilot-s1/backup.sh restore "$FILE" "$JFILE" "$SECRETS/backup.pass" "$DB" "$SECRETS/research.env" "$PG" \
    themis-api:test "$LIFECYCLE" "$RESEARCH"
  rm -f "$RECONCILE"
  echo "Restaurado y reconciliado con el diario de retiro. Ejecute ahora: up.sh update"
  exit 0;;
admin-account)
  # 053: research_admin account of the private panel, created and activated in one step. Prints
  # the account and its generated password once: keep them in a password manager.
  NUMBER="${2:?uso: up.sh admin-account <numero 1-999>}"
  echo "$NUMBER" | grep -Eq '^[1-9][0-9]{0,2}$' || { echo "Numero de cuenta no valido" >&2; exit 2; }
  $A run --rm --no-deps migrate python -m themis.admin.cli account --number "$NUMBER"
  echo "Panel: ssh -L 13270:127.0.0.1:13270 <servidor> y abra http://127.0.0.1:13270/admin"
  exit 0;;
admin-password)
  # 053-A: new password of a panel account, shown once to whoever runs this on the server; every
  # open session of the account is closed (domain A `reissue`, argon2id, audited).
  NUMBER="${2:?uso: up.sh admin-password <numero 1-999>}"
  echo "$NUMBER" | grep -Eq '^[1-9][0-9]{0,2}$' || { echo "Numero de cuenta no valido" >&2; exit 2; }
  $A run --rm --no-deps migrate python -m themis.dike.identity.cli reissue "$(printf 'research_admin-%03d@example.test' "$NUMBER")"
  exit 0;;
open-r1)
  # 053 (ADR-0035, Proposed): opening of the REAL campaign. The owner holds both roles of the
  # cluster; each step still connects with its own role, the database refuses the opening without
  # the R1 act, and the approver role must differ from the operator role. Resumable from a step.
  case "$PROFILE" in real_r1|real_check) ;; *) echo "open-r1 solo con THEMIS_PILOT_PROFILE=real_r1" >&2; exit 2;; esac
  unreconciled
  [ -s "$SECRETS/research.env" ] || { echo "No hay perfil real desplegado: ejecute primero 'up'" >&2; exit 1; }
  CAMPAIGN=$(grep '^RESEARCH_FORM_CAMPAIGN=' "$SECRETS/research.env" | cut -d= -f2)
  FROM="${2:-configure}"
  case "$FROM" in configure|authorize|request-opening|approve-opening|apply-opening) ;; *) echo "Paso no valido: $FROM" >&2; exit 2;; esac
  echo "Va a ABRIR la recopilacion REAL: campana $CAMPAIGN, version $INSTRUMENT, acta $THEMIS_R1_ACT."
  echo "Desde ese momento el cuestionario publico guarda respuestas reales (docs/R1-OPENING.md)."
  printf 'Escriba ABRIR R1 para continuar: '
  read -r ANSWER
  [ "$ANSWER" = "ABRIR R1" ] || { echo "Cancelado: no se abrio nada" >&2; exit 1; }
  started=""
  for step in configure authorize request-opening approve-opening apply-opening; do
    [ "$step" = "$FROM" ] && started=1
    [ -n "$started" ] || continue
    case "$step" in authorize|approve-opening) role=APPROVER;; *) role=OPERATOR;; esac
    case "$step" in
      configure) args="--instrument $INSTRUMENT --selector $SELECTOR";;
      authorize) args="--act $THEMIS_R1_ACT";;
      *) args="";;
    esac
    RESEARCH_CAMPAIGN_PASSWORD=$(grep "^RESEARCH_DB_${role}_PASSWORD=" "$SECRETS/research.env" | cut -d= -f2)
    export RESEARCH_CAMPAIGN_PASSWORD
    # shellcheck disable=SC2086
    $R --profile campaign run --rm research-real-campaign "$step" --campaign "$CAMPAIGN" $args \
      || { echo "Fallo el paso $step: corrija y repita 'up.sh open-r1 $step'" >&2; exit 1; }
  done
  unset RESEARCH_CAMPAIGN_PASSWORD
  echo "Recopilacion real abierta. Compruebe https://$THEMIS_DEMO_DOMAIN/research y el panel privado."
  exit 0;;
close-r1)
  # 053: once the campaign is closed (limit, deadline or early termination), the public notices
  # show the withdrawal deadline: 30 days after the close (consent P-v1.0, D-4 provisional).
  case "$PROFILE" in real_r1|real_check) ;; *) echo "close-r1 solo con THEMIS_PILOT_PROFILE=real_r1" >&2; exit 2;; esac
  CAMPAIGN=$(grep '^RESEARCH_FORM_CAMPAIGN=' "$SECRETS/research.env" | cut -d= -f2)
  # psql only expands :'c' in statements read from its input, never in -c.
  UNTIL=$(printf '%s\n' "
    SELECT to_char((least(c.deadline, coalesce((SELECT min(t.occurred_at) FROM admission.campaign_transitions t
             WHERE t.campaign = c.code AND t.to_status = 'closed'), c.deadline))
           AT TIME ZONE 'America/Guayaquil')::date + 30, 'YYYY-MM-DD')
      FROM admission.campaigns c
     WHERE c.code = :'c' AND (c.status = 'closed' OR c.deadline < now());" |
    docker exec -i -e PGPASSWORD="$(grep '^RESEARCH_DB_BACKUP_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2)" "$DB" psql -XAtq -h 127.0.0.1 -U research_backup -d "$DBNAME" -v c="$CAMPAIGN" -f -)
  echo "$UNTIL" | grep -Eq '^[0-9]{4}-[0-9]{2}-[0-9]{2}$' || { echo "La campana no esta cerrada: no se publica plazo de retiro" >&2; exit 1; }
  if grep -q '^THEMIS_R1_WITHDRAWAL_UNTIL=' "$SECRETS/domain-a.env"; then
    sed -i "s/^THEMIS_R1_WITHDRAWAL_UNTIL=.*/THEMIS_R1_WITHDRAWAL_UNTIL=$UNTIL/" "$SECRETS/domain-a.env"
  else
    echo "THEMIS_R1_WITHDRAWAL_UNTIL=$UNTIL" >> "$SECRETS/domain-a.env"
  fi
  $A up -d --no-build --no-deps --wait --wait-timeout 180 web
  echo "Plazo de retiro publicado: hasta el $UNTIL"
  exit 0;;
microdata-export)
  # 057 (ADR-0036): encrypted export of every response for the responsable (consent P-v1.0),
  # through the panel process and research_microdata. The plain CSV goes straight into gpg
  # (AES-256) and never touches the disk; the cluster records the export with the SHA-256 of the
  # plain CSV and the withdrawal watermark. A withdrawal applied afterwards makes it obsolete:
  # destroy every copy then (microdata-status). The passphrase is asked here and never stored.
  unreconciled
  ADMIN_C="$DOMAIN_A-admin-1"
  [ "$(docker inspect -f '{{.State.Running}}' "$ADMIN_C" 2>/dev/null)" = true ] || { echo "El panel no esta en marcha: ejecute 'up.sh update'" >&2; exit 1; }
  KEYDIR=/dev/shm; { [ -d "$KEYDIR" ] && [ -w "$KEYDIR" ]; } || KEYDIR="$SECRETS"
  KEY=$(umask 077; mktemp "$KEYDIR/.themis-microdata.XXXXXX")
  trap 'rm -f "$KEY"; stty echo 2>/dev/null || true' EXIT INT TERM
  stty -echo 2>/dev/null || true
  printf 'Frase de cifrado (16 caracteres o mas; no se guarda): '; read -r P1; echo
  printf 'Repitala: '; read -r P2; echo
  stty echo 2>/dev/null || true
  [ "$P1" = "$P2" ] || { echo "Las frases no coinciden: no se exporto nada" >&2; exit 1; }
  [ "${#P1}" -ge 16 ] || { echo "La frase debe tener al menos 16 caracteres: no se exporto nada" >&2; exit 1; }
  printf '%s' "$P1" > "$KEY"; P1=""; P2=""
  (umask 077; mkdir -p "$MICRODATA")
  sh deploy/pilot-s1/microdata.sh export "$ADMIN_C" "$MICRODATA" "$KEY"
  exit 0;;
microdata-status)
  # 057: sealed exports (time, account, rows, digest) and which ones a later withdrawal made
  # obsolete, next to the files on this server. No answer is printed.
  sh deploy/pilot-s1/microdata.sh status "$DOMAIN_A-admin-1" "$MICRODATA"
  exit 0;;
up|update) unreconciled;;
*) echo "$USAGE" >&2; exit 2;;
esac

# up / update: idempotent. The first run creates the secrets and opens the campaign; later runs
# (update, after `git pull` of the reviewed branch) rebuild the images, apply pending migrations
# and restart the containers, keeping volumes, secrets and the campaign.
# 037 (P10-10, PIL-09): refuse to start unless technical logs go to journald with 30-day retention
# and no size-based cache (README Â§8, step 5), so no log outlives 30 days.
if [ -z "$REHEARSAL" ]; then
  [ "$(docker info --format '{{.LoggingDriver}}')" = journald ] || { echo "Registros: el demonio Docker debe usar journald (README Â§8, paso 5)" >&2; exit 1; }
  grep -qs '^MaxRetentionSec=30day$' "$JOURNALD_CONF" || { echo "Registros: falta la retenciÃ³n de 30 dÃ­as en $JOURNALD_CONF (README Â§8, paso 5)" >&2; exit 1; }
  # 048: without this, rsyslog keeps a second copy of the container logs beyond 30 days.
  grep -qs '^ForwardToSyslog=no$' "$JOURNALD_CONF" || { echo "Registros: falta ForwardToSyslog=no en $JOURNALD_CONF (README Â§8, paso 5)" >&2; exit 1; }
else
  echo "Ensayo local: sin el requisito de journald (solo se comprueba en el servidor)" >&2
fi
# 041: never two profiles at once on one server (they would also compete for ports 80 and 443).
if [ -n "$(docker ps -q --filter "label=com.docker.compose.project=$OTHER_A")" ]; then
  echo "El otro perfil ($OTHER_A) esta en ejecucion: detengalo antes (up.sh down con su perfil)" >&2; exit 1
fi
custody
observatory
journal_volume
secret() { od -An -N16 -tx1 /dev/urandom | tr -d ' \n'; }
if [ ! -d "$SECRETS" ]; then
  [ "$1" = up ] || { echo "No hay piloto que actualizar: use 'up'" >&2; exit 1; }
  umask 077; mkdir -p "$SECRETS"
  CAMPAIGN="$CAMPAIGN_PREFIX-$(secret | cut -c1-8)"
  APP=$(secret)
  {
    for role in ADMIN MIGRATOR OPERATOR APPROVER ANALYST BACKUP IMPORTER MONITOR; do echo "RESEARCH_DB_${role}_PASSWORD=$(secret)"; done
    echo "RESEARCH_DB_APP_PASSWORD=$APP"
    echo "RESEARCH_FORM_CAMPAIGN=$CAMPAIGN"
    echo "RESEARCH_FORM_INSTRUMENT=$INSTRUMENT"
    echo "RESEARCH_FORM_SELECTOR=$SELECTOR"
    echo "THEMIS_H11_ACT=$THEMIS_H11_ACT"
    echo "THEMIS_H11_SERVE_DIR=$THEMIS_H11_SERVE_DIR"
    if [ "$PROFILE" != synthetic_test ]; then
      echo "RESEARCH_DB_NAME=$DBNAME"; echo "RESEARCH_PROFILE_MODE=$PROFILE"; echo "RESEARCH_ANCHORS_FILE=$ANCHORS"
    fi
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
    if [ "$PROFILE" != synthetic_test ]; then echo "RESEARCH_PROFILE_MODE=$PROFILE"; echo "RESEARCH_ANCHORS_FILE=$ANCHORS"; fi
  } > "$SECRETS/domain-a.env"
  FIRST=1
fi
# 053: secret of research_monitor for a pilot created before it existed.
grep -q '^RESEARCH_DB_MONITOR_PASSWORD=' "$SECRETS/research.env" || echo "RESEARCH_DB_MONITOR_PASSWORD=$(secret)" >> "$SECRETS/research.env"
# 057: and of research_microdata.
grep -q '^RESEARCH_DB_MICRODATA_PASSWORD=' "$SECRETS/research.env" || echo "RESEARCH_DB_MICRODATA_PASSWORD=$(secret)" >> "$SECRETS/research.env"
admin_secret
# 053: state folder of the private panel (daily totals, list of exports), owned by this user.
# 054: and the backups folder, before the panel mounts it (Docker would create it as root).
(umask 077; mkdir -p "$SECRETS/admin-state" "$BACKUPS")
# 037: passphrase of the encrypted backups (also for pilots created before it existed).
[ -s "$SECRETS/backup.pass" ] || (umask 077; printf '%s%s' "$(secret)" "$(secret)" > "$SECRETS/backup.pass")
# The campaign fixes its instrument when it opens: an earlier pilot keeps its version (no silent
# change); serving another version there needs a new campaign (destroy and redeploy, D-24).
grep -q "^RESEARCH_FORM_INSTRUMENT=$INSTRUMENT$" "$SECRETS/domain-a.env" || echo "Aviso: el piloto existente conserva su instrumento; $INSTRUMENT requiere una campaÃ±a nueva" >&2

docker pull -q "$PG" >/dev/null
docker build -q -t themis-api:test -t "themis-api:$TAG" apps/api >/dev/null
docker build -q -t "themis-web:$TAG" apps/web >/dev/null
built_revision
HEAD=$(docker run --rm --network none "themis-api:$TAG" alembic heads | cut -d' ' -f1)
grep -q '^THEMIS_SCHEMA_REVISION=' "$SECRETS/domain-a.env" || echo "THEMIS_SCHEMA_REVISION=$HEAD" >> "$SECRETS/domain-a.env"

$R up -d --wait --wait-timeout 180 research-db
monitor_role
microdata_role
$R --profile migration run --rm research-migrate
$R --profile provision run --rm research-provision
# 041: the synthetic pilot opens its campaign here; a real campaign is NEVER opened by this script
# (docs/R1-PUERTA-B-041.md section 4: operator and approver, each with their own role, and the act).
if [ "${FIRST:-0}" = 1 ] && [ "$PROFILE" = synthetic_test ]; then $R --profile form run --rm research-form-campaign; fi

$A up -d --wait --wait-timeout 180 db
if [ "${FIRST:-0}" = 1 ]; then
  $A run --rm --no-deps migrate alembic upgrade head
  $A run --rm --no-deps migrate python -m themis.dike.lifecycle.operator initialize
else
  # 053: a new domain A revision (0013_research_admin) after `git pull`. The pilot's domain A holds
  # only the panel accounts and their audit; the upgrade is authorised for this exact revision.
  DECLARED=$(grep '^THEMIS_SCHEMA_REVISION=' "$SECRETS/domain-a.env" | cut -d= -f2)
  if [ "$DECLARED" != "$HEAD" ]; then
    $A run --rm --no-deps -e "THEMIS_AUTHORIZED_MIGRATION=upgrade:$HEAD" migrate alembic upgrade "$HEAD"
    sed -i "s/^THEMIS_SCHEMA_REVISION=.*/THEMIS_SCHEMA_REVISION=$HEAD/" "$SECRETS/domain-a.env"
    echo "Dominio A: $DECLARED -> $HEAD"
  fi
fi
$A up -d --no-build --wait --wait-timeout 300
# 051: the Caddyfile is a single-file bind mount; after a git pull Caddy keeps the old inode, so
# restart it whenever the configuration it sees differs from the repository's.
caddy_id=$($A ps -q caddy)
if [ -n "$caddy_id" ] && [ "$(docker exec "$caddy_id" cat /etc/caddy/Caddyfile | sha256sum)" != "$(sha256sum < deploy/pilot-s1/Caddyfile)" ]; then
  docker restart "$caddy_id" >/dev/null && echo "Caddy reiniciado con la configuracion nueva"
fi
if [ "$PROFILE" != synthetic_test ]; then
  echo "Perfil real en marcha. Si la campana no esta abierta, la apertura es 'up.sh open-r1' (docs/R1-OPENING.md)"
else
  echo "Piloto S1 sintÃ©tico en https://$THEMIS_DEMO_DOMAIN/research"
fi
