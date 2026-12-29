#!/bin/sh
# 053-A: end-to-end rehearsal of up.sh open-r1 / close-r1 and the private panel on the real_check
# profile, local and disposable; no answer is sent. Git Bash, from the repository root:
#   H11_DIR=<custody folder> OBS_DIR=<empty folder> sh scripts/research/check_r1_opening.sh
# Only in this disposable cluster, the campaign window is moved to the past as its superuser, to
# close it by deadline. Remove the projects themis-*-rehearsal-check* and their volumes afterwards.
set -u
export MSYS_NO_PATHCONV=1
export THEMIS_PILOT_ENABLE=yes THEMIS_DEMO_DOMAIN=localhost THEMIS_PILOT_REHEARSAL=local
export THEMIS_PILOT_PROFILE=real_check THEMIS_R1_ACT=R1-ENSAYO-053A THEMIS_R1_INSTRUMENT=THM-CHECK-INSTR-S1-v1.0
export THEMIS_H11_SERVE_DIR="${H11_DIR:?}" THEMIS_H11_ACT=H11-CAMP-045 THEMIS_H11_PUBLICATION_ACT=H11-PUB-042
export THEMIS_OBSERVATORY_DIR="${OBS_DIR:?}"
UP="sh deploy/pilot-s1/up.sh"
SECRETS=deploy/pilot-s1/.rehearsal/secrets-check
DB=themis-research-rehearsal-check-research-db-1
PORT=13254
failures=0
check() { if [ "$2" = 0 ]; then echo "$1: OK"; else echo "$1: FAIL ${3:-}"; failures=$((failures + 1)); fi; }
opening() {
  curl -s -X POST -H "Origin: http://127.0.0.1:$PORT" -H 'Content-Type: application/json' -d '{}' \
    "http://127.0.0.1:$PORT/api/v1/research/s0/opening"
}
admin_sql() {
  docker exec -e PGPASSWORD="$(grep '^RESEARCH_DB_ADMIN_PASSWORD=' "$SECRETS/research.env" | cut -d= -f2)" "$DB" \
    psql -XAtq -h 127.0.0.1 -U research_admin -d themis_research_realcheck -c "$1"
}

[ ! -e "$SECRETS" ] || { echo "El ensayo real_check ya existe: limpie primero"; exit 1; }
$UP up > /tmp/r1-up.log 2>&1; check "up (real_check) sin abrir" $? "$(tail -3 /tmp/r1-up.log)"
CAMPAIGN=$(grep '^RESEARCH_FORM_CAMPAIGN=' "$SECRETS/research.env" | cut -d= -f2)
check "campana borrador o inexistente antes de open-r1" "$(admin_sql "SELECT count(*) FROM admission.campaigns WHERE status = 'open'" | grep -qx 0; echo $?)"
check "formulario cerrado antes de open-r1" "$(opening | grep -q '"status": *"open"'; [ $? -ne 0 ]; echo $?)" "$(opening)"
echo "no" | $UP open-r1 > /tmp/r1-open0.log 2>&1
check "open-r1 sin la confirmacion exacta no abre" "$([ $? -ne 0 ] && grep -q Cancelado /tmp/r1-open0.log; echo $?)"
check "nada configurado tras cancelar" "$(admin_sql "SELECT count(*) FROM admission.campaigns" | grep -qx 0; echo $?)"
echo "ABRIR R1" | $UP open-r1 > /tmp/r1-open.log 2>&1; check "open-r1" $? "$(tail -5 /tmp/r1-open.log)"
check "campana abierta" "$(admin_sql "SELECT status FROM admission.campaigns WHERE code = '$CAMPAIGN'" | grep -qx open; echo $?)"
check "acta R1 registrada por el aprobador" "$(admin_sql "SELECT act || '/' || authorized_by FROM admission.real_authorizations" | grep -qx 'R1-ENSAYO-053A/research_approver'; echo $?)"
check "transicion con roles distintos" "$(admin_sql "SELECT actor || '/' || approved_by FROM admission.campaign_transitions WHERE reason = 'opening'" | grep -qx 'research_operator/research_approver'; echo $?)"
check "formulario abierto con la version congelada" "$(opening | grep -q 'THM-CHECK-INSTR-S1-v1.0'; echo $?)" "$(opening | head -c 300)"
ACCOUNT=$($UP admin-account 1 2>/dev/null | grep '^{')
check "admin-account" "$(echo "$ACCOUNT" | grep -q research_admin-001; echo $?)"
NEW=$($UP admin-password 1 2>/dev/null | grep '^{')
check "admin-password renueva la contrasena" "$([ -n "$NEW" ] && [ "$NEW" != "$ACCOUNT" ]; echo $?)"
echo "$ACCOUNT" | python -B scripts/research/check_admin_http.py --stored 0 --public-port $PORT > /tmp/r1-admin-old.log 2>&1
check "la contrasena anterior ya no entra" "$(grep -q 'sign-in: FAIL' /tmp/r1-admin-old.log; echo $?)"
echo "$NEW" | python -B scripts/research/check_admin_http.py --stored 0 --public-port $PORT > /tmp/r1-admin.log 2>&1
check "panel por up.sh (admin-gate)" $? "$(grep FAIL /tmp/r1-admin.log)"
ACCOUNT=""; NEW=""
echo "ABRIR R1" | $UP open-r1 > /tmp/r1-open2.log 2>&1
check "repetir open-r1 se rechaza (ya configurada)" "$([ $? -ne 0 ]; echo $?)"
$UP close-r1 > /tmp/r1-close0.log 2>&1
check "close-r1 se niega con la campana abierta" "$([ $? -ne 0 ] && grep -q 'no esta cerrada' /tmp/r1-close0.log; echo $?)"
# Disposable only: move the campaign to a past window, as if its 56 days had passed.
admin_sql "SET session_replication_role = replica; UPDATE admission.campaigns SET opens_at = now() - interval '60 days', deadline = now() - interval '4 days' WHERE code = '$CAMPAIGN'" >/dev/null
EXPECTED=$(admin_sql "SELECT to_char((deadline AT TIME ZONE 'America/Guayaquil')::date + 30, 'YYYY-MM-DD') FROM admission.campaigns WHERE code = '$CAMPAIGN'")
$UP close-r1 > /tmp/r1-close.log 2>&1; check "close-r1" $? "$(tail -3 /tmp/r1-close.log)"
check "plazo de retiro = cierre + 30 dias" "$(grep -qx "THEMIS_R1_WITHDRAWAL_UNTIL=$EXPECTED" "$SECRETS/domain-a.env"; echo $?)" "$EXPECTED"
check "la web recibe el plazo" "$(docker exec themis-rehearsal-check-a-web-1 env | grep -qx "THEMIS_R1_WITHDRAWAL_UNTIL=$EXPECTED"; echo $?)"
Y=${EXPECTED%%-*}; D=${EXPECTED##*-}; D=${D#0}
check "la pagina de retiro publica la fecha" "$(curl -s -H "Host: 127.0.0.1:$PORT" "http://127.0.0.1:$PORT/research/retiro" | grep -q "hasta el $D de [a-z]* de $Y"; echo $?)"
check "formulario cerrado tras el plazo" "$(opening | grep -q '"status": *"open"'; [ $? -ne 0 ]; echo $?)" "$(opening | head -c 200)"
$UP close-r1 > /tmp/r1-close2.log 2>&1; check "close-r1 es idempotente" $?
check "una sola linea de plazo" "$(grep -c '^THEMIS_R1_WITHDRAWAL_UNTIL=' "$SECRETS/domain-a.env" | grep -qx 1; echo $?)"
echo "failures=$failures"
