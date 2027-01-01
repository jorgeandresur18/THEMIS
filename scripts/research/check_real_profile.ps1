# 041 (ADR-0033, Proposed): end-to-end check of the REAL dataset profile with fabricated answers.
# Never real data, never DEV or DEMO, never the production cluster (themis_research_real is only
# created empty, to prove that it refuses a dump of another profile).
#   1. A disposable verification cluster (themis_research_realcheck, mode real_check): migrate
#      to r0010, provision the THM-CHECK- twin of S1 v0.4, gate and storage-ready.
#   2. Database rules of the real profile: SYN- codes refused, THM-CHECK- accepted, every
#      dataset_kind is 'real', batches/snapshots/publications refused, opening refused without
#      the R1 authorisation and accepted after it (one role per step, real_campaign.py).
#   3. Channel A over HTTP through the web proxy (domain A disposable project): the existing
#      battery check_form_http.py on the twin (main and s1), plus the real-only refusals.
#   4. A dump of the verification cluster restored into an empty themis_research_test cluster
#      and into an empty themis_research_real cluster: the identity check refuses both.
#   5. AC-17 names only and the log scan (AC-18). Then everything created is removed.
#   053: the frozen twin THM-CHECK-*-S1-v1.0 of the production versions, and the private panel
#      (deploy/pilot-s1/compose.admin.yaml) on 127.0.0.1:13270: account, sign-in, aggregates,
#      audited export and 404 on the public web (scripts/research/check_admin_http.py).
# Secrets live only in .verify/ (git-ignored) during the run. -Keep leaves the stacks running.
param([int]$Port = 13261, [ValidatePattern('^test[a-z0-9]+$')][string]$Tag = 'test041',
      [string]$H11Dir = 'D:\H11-CUSTODIA\servir', [switch]$Keep, [switch]$SkipBuild)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$script:failures = 0
function Check([string]$Name, [bool]$Ok, [string]$Detail = '') {
    if (-not $Ok) { $script:failures++ }
    '{0}: {1} {2}' -f $Name, $(if ($Ok) { 'OK' } else { 'FAIL' }), $Detail
}
function Secret { [Guid]::NewGuid().ToString('N') }
function Need([string]$What) { if ($LASTEXITCODE) { throw "Falló: $What" } }

$hex = (Secret).Substring(0, 8)
$research = "themis-research-r041-$hex"; $domainA = "themis-r041-a-$hex"
$restoreTest = "themis-research-r041t-$hex"; $restoreReal = "themis-research-r041r-$hex"
$campaign = "THM-CHECK-CAMP-r041-$hex"
$instrument = 'THM-CHECK-INSTR-S1-v1.0'; $selector = 'H11-UED-SEL-1.0.0'; $act = 'H11-CAMP-045'
$anchors = (Resolve-Path 'docs/HERMES-RESEARCH-ANCHORS-REAL-CHECK.json').Path
$emptyAnchors = (Resolve-Path 'docs/HERMES-RESEARCH-ANCHORS-REAL.json').Path
foreach ($p in $research, $domainA, $restoreTest, $restoreReal) {
    if (docker ps -a -q --filter "label=com.docker.compose.project=$p") { throw "El proyecto $p ya existe" }
}
if (-not (Test-Path -LiteralPath (Join-Path $H11Dir "$selector.json"))) { throw 'Falta la instantánea H11' }
if ((Resolve-Path -LiteralPath $H11Dir).Path.StartsWith($root)) { throw 'La carpeta H11 no puede estar en el repositorio' }
New-Item -ItemType Directory -Force .verify | Out-Null
$rEnv = ".verify/$research.env"; $aEnv = ".verify/$domainA.env"; $tEnv = ".verify/$restoreTest.env"; $xEnv = ".verify/$restoreReal.env"
$dump = ".verify/$research.dump"
$roles = 'ADMIN', 'MIGRATOR', 'APP', 'OPERATOR', 'APPROVER', 'ANALYST', 'BACKUP', 'IMPORTER', 'MONITOR', 'MICRODATA'
$pw = @{}; foreach ($role in $roles) { $pw[$role] = Secret }
$common = @("THEMIS_H11_ACT=$act", "THEMIS_H11_SERVE_DIR=$H11Dir")
($roles | ForEach-Object { "RESEARCH_DB_${_}_PASSWORD=$($pw[$_])" }) + @(
    'RESEARCH_DB_NAME=themis_research_realcheck', 'RESEARCH_PROFILE_MODE=real_check',
    "RESEARCH_ANCHORS_FILE=$anchors") + $common | Out-File -LiteralPath $rEnv -Encoding ascii -NoClobber
$R = @('compose', '-p', $research, '--env-file', $rEnv, '-f', 'scripts/research/compose.yaml',
       '-f', 'scripts/research/compose.integration.yaml', '-f', 'scripts/research/compose.real.yaml')
$A = @('compose', '-p', $domainA, '--env-file', $aEnv, '-f', 'compose.yaml', '-f', 'scripts/research/compose.form.yaml',
       '-f', 'scripts/research/compose.h11-web.yaml', '-f', 'scripts/research/compose.form-real.yaml')
$db = "$research-research-db-1"
# 053: the panel's journal volume, backups folder and state folder of this run only.
$journal = "$research-lifecycle"
$adminBackups = Join-Path $root ".verify/$research-backups"; $adminState = Join-Path $root ".verify/$research-admin"; $adminPublic = Join-Path $root ".verify/$research-public"
$A += @('-f', 'deploy/pilot-s1/compose.admin.yaml')
function Admin([string]$Sql, [string]$Container = $db, [string]$Database = 'themis_research_realcheck') {
    (docker exec $Container psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d $Database -c $Sql 2>&1 | ForEach-Object { "$_" }) -join "`n"
}
function Step([string]$Name, [string]$Role, [string[]]$Arguments) {
    $out = docker @R --profile campaign run --rm -e "RESEARCH_CAMPAIGN_PASSWORD=$($pw[$Role])" research-real-campaign @Arguments 2>&1 |
        ForEach-Object { "$_" } | Where-Object { $_ -notmatch ' Container |Network|Creating|Created' }
    @{ code = $LASTEXITCODE; out = ($out -join ' ') }
}

try {
    if (-not $SkipBuild) {
        "FROM themis-api:test`nUSER root`nCOPY --chown=themis:themis src /app/src`nCOPY --chown=themis:themis tests /app/tests`nCOPY --chown=themis:themis migrations /app/migrations`nCOPY --chown=themis:themis alembic.ini /app/alembic.ini`nUSER themis" |
            docker build -q -t "themis-api:$Tag" -f - apps/api; Need 'imagen API derivada'
        "FROM themis-web:test`nCOPY --chown=node:node . .`nRUN --network=none npm run build" |
            docker build -q -t "themis-web:$Tag" -f - apps/web; Need 'imagen web derivada (sin red)'
    }
    $head = (docker run --rm --network none "themis-api:$Tag" alembic heads) -split '\s+' | Select-Object -First 1

    # 1. Verification cluster.
    docker @R up -d --wait --wait-timeout 180 research-db; Need 'research-db'
    docker @R --profile migration run --rm research-migrate; Need 'migración r0010 (real_check)'
    docker @R --profile provision run --rm research-provision; Need 'aprovisionamiento del gemelo'
    docker @R --profile form run --rm --no-deps research-gate; Check 'gate real_check' ($LASTEXITCODE -eq 0)
    docker @R --profile form run --rm --no-deps research-storage-ready; Check 'storage-ready real_check' ($LASTEXITCODE -eq 0)

    # 2. Database rules.
    Check 'recorded profile' ((Admin 'SELECT kind || ''/'' || purpose || ''/'' || code_prefix FROM ops.dataset_profile') -eq 'real/verification/THM-CHECK-')
    Check 'SYN- code refused by the domain' ((Admin "SELECT 'SYN-CAMP-x'::instrument.synthetic_code") -match 'violates check constraint')
    Check 'THM- production code refused in verification' ((Admin "SELECT 'THM-CAMP-x'::instrument.synthetic_code") -match 'violates check constraint')
    Check 'THM-CHECK- code accepted' ((Admin "SELECT 'THM-CHECK-CAMP-x'::instrument.synthetic_code") -eq 'THM-CHECK-CAMP-x')
    Check 'every dataset_kind column holds real only' ((Admin "SELECT count(*) FILTER (WHERE column_default IS DISTINCT FROM '''real''::text' OR NOT EXISTS (SELECT 1 FROM pg_constraint k WHERE k.conrelid = (quote_ident(table_schema) || '.' || quote_ident(table_name))::regclass AND pg_get_constraintdef(k.oid) = 'CHECK ((dataset_kind = ''real''::text))')) || '/' || count(*) FROM information_schema.columns WHERE column_name = 'dataset_kind' AND (table_schema, table_name) IN (SELECT table_schema, table_name FROM information_schema.tables WHERE table_type = 'BASE TABLE')") -match '^0/[1-9][0-9]*$')
    Check 'no synthetic approval scope' ((Admin "SELECT count(*) FROM instrument.versions WHERE approval_scope <> 'real_verification'") -eq '0')
    foreach ($table in 'admission.batches', 'snapshot.snapshots', 'snapshot.publications') {
        Check "$table refused in a real profile" ((Admin "INSERT INTO $table DEFAULT VALUES") -match 'ADR-0033')
    }
    $s = Step 'configure SYN' 'OPERATOR' @('configure', '--campaign', 'SYN-CAMP-r041', '--instrument', $instrument, '--selector', $selector)
    Check 'synthetic campaign refused by the tool' ($s.code -eq 2)
    $s = Step 'configure' 'OPERATOR' @('configure', '--campaign', $campaign, '--instrument', 'SYN-INSTR-S1-v0.4', '--selector', $selector)
    Check 'synthetic version refused by the tool' ($s.code -eq 2)
    $s = Step 'configure' 'OPERATOR' @('configure', '--campaign', $campaign, '--instrument', $instrument, '--selector', $selector)
    Check 'campaign configured as draft' ($s.code -eq 0) $s.out
    $s = Step 'authorize as operator' 'OPERATOR' @('authorize', '--campaign', $campaign, '--act', 'R1-TEST-041')
    Check 'operator cannot record the R1 authorisation' ($s.code -eq 1)
    foreach ($pair in @('request-opening', 'OPERATOR'), @('approve-opening', 'APPROVER')) {
        $s = Step $pair[0] $pair[1] @($pair[0], '--campaign', $campaign); Check $pair[0] ($s.code -eq 0) $s.out
    }
    $s = Step 'apply without authorisation' 'OPERATOR' @('apply-opening', '--campaign', $campaign)
    Check 'opening refused without the R1 authorisation' ($s.code -eq 1 -and $s.out -match 'autorizaci') $s.out
    Check 'campaign still draft' ((Admin "SELECT status FROM admission.campaigns WHERE code = '$campaign'") -eq 'draft')
    $s = Step 'authorize' 'APPROVER' @('authorize', '--campaign', $campaign, '--act', 'R1-TEST-041')
    Check 'approver records the R1 authorisation' ($s.code -eq 0) $s.out
    $s = Step 'authorize twice' 'APPROVER' @('authorize', '--campaign', $campaign, '--act', 'R1-TEST-041')
    Check 'authorisation recorded once' ($s.code -eq 1)
    $s = Step 'apply' 'OPERATOR' @('apply-opening', '--campaign', $campaign)
    Check 'campaign opened after the authorisation' ($s.code -eq 0) $s.out
    Check 'authorisation is immutable' ((Admin "DELETE FROM admission.real_authorizations") -match 'ERROR')
    Check 'audit event recorded' ((Admin "SELECT count(*) FROM audit.events WHERE action = 'authorize_real_campaign'") -eq '1')

    # 3. Channel A over HTTP.
    @("THEMIS_MODE=dev", "THEMIS_WEB_PORT=$Port", "THEMIS_IMAGE_TAG=$Tag", "THEMIS_SCHEMA_REVISION=$head",
      "DB_ADMIN_PASSWORD=$(Secret)", "DB_APP_PASSWORD=$(Secret)", "DB_MIGRATION_PASSWORD=$(Secret)",
      "RESEARCH_DB_APP_PASSWORD=$($pw['APP'])", "RESEARCH_FORM_CAMPAIGN=$campaign",
      "RESEARCH_FORM_CODE_SECRET=$(Secret)$(Secret)", "RESEARCH_FORM_INSTRUMENT=$instrument",
      'RESEARCH_PROFILE_MODE=real_check', "RESEARCH_ANCHORS_FILE=$anchors",
      "RESEARCH_FORM_ORG_KEY=$(Secret)$(Secret)", 'RESEARCH_FORM_CATALOG_DIR=/h11',
      "RESEARCH_NETWORK=${research}_research-backend",
      'RESEARCH_ADMIN_MODE=real_check', "RESEARCH_DB_MONITOR_PASSWORD=$($pw['MONITOR'])", 'THEMIS_ADMIN_USER=1000:1000',
      "RESEARCH_DB_MICRODATA_PASSWORD=$($pw['MICRODATA'])", 'THEMIS_ADMIN_MICRODATA_ACCOUNTS=research_admin-001',
      "THEMIS_ADMIN_BACKUPS_DIR=$adminBackups", "THEMIS_ADMIN_STATE_DIR=$adminState", "THEMIS_R1_PUBLIC_DIR=$adminPublic",
      "RESEARCH_LIFECYCLE_VOLUME=$journal") + $common | Out-File -LiteralPath $aEnv -Encoding ascii -NoClobber
    New-Item -ItemType Directory -Force $adminBackups, $adminState, $adminPublic | Out-Null
    docker volume create --label themis.purpose=journal $journal | Out-Null; Need 'volumen del diario'
    docker @A up -d --wait --wait-timeout 180 db; Need 'base del dominio A'
    docker @A run --rm --no-deps migrate alembic upgrade head; Need 'migración del dominio A desechable'
    docker @A run --rm --no-deps migrate python -m themis.dike.lifecycle.operator initialize; Need 'diario del dominio A'
    docker @A up -d --no-build --wait --wait-timeout 240; Need 'pila del dominio A con el formulario real_check'
    python -B scripts/research/check_form_http.py main --port $Port --instrument $instrument
    Check 'HTTP main (real_check)' ($LASTEXITCODE -eq 0)
    python -B scripts/research/check_form_http.py s1 --port $Port --instrument $instrument --selector $selector --selector-dir $H11Dir
    Check 'HTTP S1 selector (real_check)' ($LASTEXITCODE -eq 0)
    Check 'responses carry real identifiers only' ((Admin "SELECT count(*) FILTER (WHERE response_id !~ '^THM-CHECK-' OR dataset_kind <> 'real') || '/' || count(*) FROM corpus.responses") -match '^0/[1-9][0-9]*$')
    $apiEnv = docker inspect "$domainA-api-1" --format '{{range .Config.Env}}{{println .}}{{end}}' | Where-Object { $_ } | ForEach-Object { ($_ -split '=', 2)[0] }
    $apiResearch = @($apiEnv | Where-Object { $_ -like 'RESEARCH_*' } | Sort-Object) -join ','
    Check 'AC-17 api holds only the form variables' ($apiResearch -eq 'RESEARCH_DB_APP_PASSWORD,RESEARCH_FORM_CAMPAIGN,RESEARCH_FORM_CATALOG_DIR,RESEARCH_FORM_CODE_SECRET,RESEARCH_FORM_INSTRUMENT,RESEARCH_FORM_MODE,RESEARCH_FORM_ORG_KEY') $apiResearch
    # 053: private panel. The account is created in the server's way and read from stdin only.
    $adminEnv = docker inspect "$domainA-admin-1" --format '{{range .Config.Env}}{{println .}}{{end}}' | Where-Object { $_ } | ForEach-Object { ($_ -split '=', 2)[0] }
    $adminResearch = @($adminEnv | Where-Object { $_ -like 'RESEARCH_*' } | Sort-Object) -join ','
    Check 'panel holds only the monitor and microdata roles' ($adminResearch -eq 'RESEARCH_ADMIN_MODE,RESEARCH_DB_MICRODATA_PASSWORD,RESEARCH_DB_MONITOR_PASSWORD') $adminResearch
    # 053 (r0011, RR-053-1): research_monitor executes the aggregate functions and nothing else.
    function Monitor([string]$Sql) {
        (docker exec -e "PGPASSWORD=$($pw['MONITOR'])" $db psql -XAtq -h 127.0.0.1 -U research_monitor -d themis_research_realcheck -c $Sql 2>&1 | ForEach-Object { "$_" }) -join ' '
    }
    Check 'monitor reads the aggregate totals' ((Monitor 'SELECT stored FROM monitor.totals()') -match '^[1-9][0-9]*$')
    foreach ($table in 'corpus.responses', 'withdrawal.codes', 'admission.campaigns', 'ops.dataset_profile') {
        Check "monitor cannot read $table" ((Monitor "SELECT count(*) FROM $table") -match 'permission denied')
    }
    Check 'monitor refuses a variable outside the panel list' ((Monitor "SELECT * FROM monitor.marginal('V16')") -match 'no agregable')
    # 056 (r0012): every closed question and the classes of CD-3 to CD-5, aggregates only.
    Check 'monitor reads a closed question (V09)' ((Monitor "SELECT coalesce(sum(n), 0) FROM monitor.marginal('V09')") -match '^[1-9][0-9]*$')
    Check 'monitor reads the classes of CD-4' ((Monitor "SELECT coalesce(sum(n), 0) FROM monitor.indicator('CD-4')") -eq (Admin 'SELECT count(*) FROM corpus.responses'))
    Check 'monitor cannot classify one answer' ((Monitor "SELECT monitor.cd_class('CD-3', '{}'::jsonb)") -match 'permission denied')
    Check 'monitor cannot write' ((Monitor "CREATE TABLE monitor.x (a int)") -match 'read-only|permission denied')
    # 053 (RR-053-2): the panel has no route out and the public web cannot reach it.
    $probe = "import socket,sys`ntry:`n    socket.create_connection((sys.argv[1], int(sys.argv[2])), 3).close(); print('OPEN')`nexcept OSError: print('CLOSED')"
    Check 'panel has no route to the Internet' ((docker exec "$domainA-admin-1" python -c $probe 1.1.1.1 443) -eq 'CLOSED')
    Check 'panel cannot resolve outside names' ((docker exec "$domainA-admin-1" python -c $probe github.com 443) -eq 'CLOSED')
    Check 'panel reaches its databases' ((docker exec "$domainA-admin-1" python -c $probe db 5432) -eq 'OPEN' -and (docker exec "$domainA-admin-1" python -c $probe research-db 5432) -eq 'OPEN')
    Check 'public web cannot reach the panel' ((docker exec "$domainA-web-1" node -e "require('net').connect({host:'admin',port:13270,timeout:3000}).on('connect',()=>{console.log('OPEN');process.exit(0)}).on('error',()=>{console.log('CLOSED');process.exit(0)}).on('timeout',()=>{console.log('CLOSED');process.exit(0)})") -eq 'CLOSED')
    Check 'gate reaches only the panel' ((docker exec "$domainA-admin-gate-1" sh -c 'wget -q -T 3 -O /dev/null http://api:8000/v1/health && echo OPEN || echo CLOSED') -eq 'CLOSED')
    $published = docker port "$domainA-admin-gate-1"
    Check 'panel published on the loopback only' (($published -join ' ') -eq '13270/tcp -> 127.0.0.1:13270') ($published -join ' ')
    Check 'panel itself publishes no port' (-not (docker port "$domainA-admin-1"))
    $account = docker @A run --rm --no-deps -T migrate python -m themis.admin.cli account --number 1 2>$null |
        Where-Object { $_ -match '^\{' } | Select-Object -Last 1
    Check 'panel account created' ($LASTEXITCODE -eq 0 -and $account -match '"email": "research_admin-001@example.test"')
    $stored = Admin 'SELECT count(*) FROM corpus.responses'
    $account | python -B scripts/research/check_admin_http.py --port 13270 --stored $stored --public-port $Port
    Check 'HTTP private panel' ($LASTEXITCODE -eq 0)
    # 057 (r0013, ADR-0036): research_microdata executes the microdata functions and nothing else;
    # every read is in microdata.access_log; the export is sealed with the SHA-256 of its CSV.
    function Micro([string]$Sql) {
        (docker exec -e "PGPASSWORD=$($pw['MICRODATA'])" $db psql -XAtq -h 127.0.0.1 -U research_microdata -d themis_research_realcheck -c $Sql 2>&1 | ForEach-Object { "$_" }) -join ' '
    }
    foreach ($table in 'corpus.responses', 'withdrawal.codes', 'admission.campaigns', 'microdata.access_log') {
        Check "microdata cannot read $table" ((Micro "SELECT count(*) FROM $table") -match 'permission denied')
    }
    Check 'microdata cannot call the unaudited reader' ((Micro 'SELECT count(*) FROM microdata.rows()') -match 'permission denied')
    Check 'microdata cannot write the access log' ((Micro "INSERT INTO microdata.access_log DEFAULT VALUES") -match 'permission denied')
    Check 'panel reads recorded for the listed account' ((Admin "SELECT string_agg(DISTINCT purpose, ',' ORDER BY purpose) FROM microdata.access_log WHERE account = 'research_admin-001'") -eq 'list,view')
    $exported = (docker exec "$domainA-admin-1" sh -c '{ python -m themis.admin.microdata export | sha256sum; } 2>&1' | ForEach-Object { "$_" })
    $meta = ($exported | Where-Object { $_ -like 'THEMIS-MICRODATA-META *' } | Select-Object -First 1) -replace '^THEMIS-MICRODATA-META ', '' | ConvertFrom-Json -ErrorAction SilentlyContinue
    $plain = ($exported | Where-Object { $_ -match '^[0-9a-f]{64}\s' } | Select-Object -First 1) -replace '\s.*$', ''
    Check 'export sealed with the SHA-256 of its CSV' ($null -ne $meta -and $meta.sha256_csv -eq $plain -and $meta.rows -eq [int]$stored) ($exported -join ' | ')
    Check 'seal stored once per export' ((Admin "SELECT count(*) FILTER (WHERE purpose = 'seal') || '/' || count(*) FILTER (WHERE purpose = 'export') FROM microdata.access_log WHERE account = 'operator'") -eq '1/1')
    Check 'export not obsolete before any withdrawal' ((Micro 'SELECT count(*) FILTER (WHERE obsolete) || ''/'' || count(*) FROM microdata.exports()') -eq '0/1')
    $dictionary = (docker exec "$domainA-admin-1" python -m themis.admin.microdata dictionary | ForEach-Object { "$_" }) -join "`n"
    Check 'dictionary names the variables and no identifier' ($dictionary -match '(?m)^V14_04,' -and $dictionary -notmatch 'THM-CHECK-CAMP|ORG-')
    $status = (docker exec "$domainA-admin-1" python -m themis.admin.microdata exports | ForEach-Object { "$_" }) -join "`n"
    Check 'exports command lists the seal' ($status -match 'vigente' -and $status -match '(?m)^obsoletas:$')
    # 056: the panel leaves the public follow-up, rounded down to tens and without results.
    $progress = Get-Content -Raw -LiteralPath (Join-Path $adminPublic 'r1-progress.json') -ErrorAction SilentlyContinue | ConvertFrom-Json -ErrorAction SilentlyContinue
    Check 'public follow-up written and rounded' ($null -ne $progress -and $progress.format -eq 'THEMIS-R1-PROGRESS v1' -and ($progress.participation.at_least % 10) -eq 0 -and $progress.participation.at_least -le [int]$stored -and $progress.results.status -eq 'not_published') ($progress | ConvertTo-Json -Compress -Depth 3)
    $account = $null
    $audit = (docker @A exec -T db psql -XAtq -U postgres -d themis_dev -c "SELECT string_agg(action || ':' || outcome, ',' ORDER BY id) FROM atlas.audit_events WHERE action LIKE 'research.%' AND outcome = 'success'" 2>&1 | ForEach-Object { "$_" }) -join ''
    Check 'panel reads and export audited' ($audit -match 'research\.panel_read:success' -and $audit -match 'research\.export:success') $audit
    foreach ($container in "$domainA-api-1", "$domainA-web-1", "$domainA-admin-1", $db) {
        $out = docker logs $container 2>&1 | ForEach-Object { "$_" } | python -B scripts/research/scan_logs.py
        Check "AC-18 $container" ($LASTEXITCODE -eq 0) (($out | Select-Object -First 3) -join '; ')
    }

    # 4. A dump of this profile restored under another database name is refused.
    docker exec $db pg_dump -U research_admin -d themis_research_realcheck --format=custom -f /tmp/realcheck.dump; Need 'volcado'
    docker cp "${db}:/tmp/realcheck.dump" $dump | Out-Null; Need 'copia del volcado'
    foreach ($target in @(@{ p = $restoreTest; env = $tEnv; name = 'themis_research_test'; mode = 'synthetic_test'; overlay = @() },
                          @{ p = $restoreReal; env = $xEnv; name = 'themis_research_real'; mode = 'real_r1'; overlay = @('-f', 'scripts/research/compose.real.yaml') })) {
        $tp = @{}; foreach ($role in $roles) { $tp[$role] = Secret }
        ($roles | ForEach-Object { "RESEARCH_DB_${_}_PASSWORD=$($tp[$_])" }) + @("RESEARCH_DB_NAME=$($target.name)",
            "RESEARCH_PROFILE_MODE=$($target.mode)", "RESEARCH_ANCHORS_FILE=$emptyAnchors") + $common |
            Out-File -LiteralPath $target.env -Encoding ascii -NoClobber
        $T = @('compose', '-p', $target.p, '--env-file', $target.env, '-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.integration.yaml') + $target.overlay
        docker @T up -d --wait --wait-timeout 180 research-db; Need "research-db $($target.name)"
        $tdb = "$($target.p)-research-db-1"
        docker cp $dump "${tdb}:/tmp/realcheck.dump" | Out-Null
        docker exec $tdb pg_restore -U research_admin -d $target.name /tmp/realcheck.dump 2>&1 | Out-Null
        Check "restored rows carry the realcheck profile ($($target.name))" ((Admin 'SELECT database FROM ops.dataset_profile' $tdb $target.name) -eq 'themis_research_realcheck')
        $probe = "import os`nfrom sqlalchemy import create_engine, URL`nfrom themis.research.domain.profile import profile_for_mode`nfrom themis.research.storage.version_gate import verify_database_identity`np = profile_for_mode(os.environ['MODE'])`ne = create_engine(URL.create('postgresql+psycopg', username='research_migrator', password=os.environ['PW'], host='research-db', database=p.database))`ntry:`n    with e.begin() as c: verify_database_identity(c, 'research_migrator', p)`n    print('ACCEPTED')`nexcept ValueError as x: print('REFUSED', x)"
        $verdict = docker run --rm --network "$($target.p)_research-backend" -e "MODE=$($target.mode)" -e "PW=$($tp['MIGRATOR'])" "themis-api:$Tag" python -c $probe 2>&1 | ForEach-Object { "$_" }
        Check "identity refuses a realcheck dump in $($target.name)" (($verdict -join ' ') -match '^REFUSED Perfil de datos') ($verdict -join ' ')
        $tp = $null
    }
}
catch { Check 'run' $false $_.Exception.Message }
finally {
    if (-not $Keep) {
        if (Test-Path $aEnv) { docker @A down --volumes --remove-orphans 2>&1 | Out-Null }
        foreach ($pair in @(@($restoreTest, $tEnv, @()), @($restoreReal, $xEnv, @('-f', 'scripts/research/compose.real.yaml')))) {
            if (Test-Path $pair[1]) { docker compose -p $pair[0] --env-file $pair[1] -f scripts/research/compose.yaml -f scripts/research/compose.integration.yaml @($pair[2]) down --volumes --remove-orphans 2>&1 | Out-Null }
        }
        docker @R --profile migration --profile provision --profile form --profile campaign down --volumes --remove-orphans 2>&1 | Out-Null
        docker volume rm $journal 2>&1 | Out-Null
        Remove-Item -LiteralPath $rEnv, $aEnv, $tEnv, $xEnv, $dump -ErrorAction SilentlyContinue
        Remove-Item -LiteralPath $adminBackups, $adminState, $adminPublic -Recurse -Force -ErrorAction SilentlyContinue
        "Proyectos $research, $domainA, $restoreTest y $restoreReal retirados."
    }
    $pw = $null
}
"failures=$script:failures"
if ($script:failures) { exit 1 }
