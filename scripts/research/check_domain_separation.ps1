# Domain A/B separation checks for HER-04 (ADR-0021 AC-01, AC-02 and the backup part of AC-11).
# Requires the disposable scientific profile `themis-research-test` running, migrated and
# provisioned, with the RESEARCH_DB_*_PASSWORD variables of that profile in the environment.
# Creates its own disposable domain A project (themis-dike-test-<hex>, as scripts/test-dike.ps1)
# and removes it with its volumes at the end. Never touches DEV or DEMO. Synthetic data only.
# O-1: -ResearchProject selects the disposable scientific project (default: the HER-04 name).
param([string]$ImageTag = 'test', [string]$ResearchProject = 'themis-research-test')
$ErrorActionPreference = 'Continue'
if ($ResearchProject -notmatch '^themis-research-[a-z0-9-]{1,40}$') { 'invalid project name'; exit 1 }
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$project = 'themis-dike-test-' + [Guid]::NewGuid().ToString('N').Substring(0, 8)
$envFile = ".verify/$project.env"
$research = $ResearchProject
$researchDb = "$research-research-db-1"
$researchNet = "${research}_research-backend"
$pg = 'postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'
$script:failures = 0

function Check([string]$Name, [bool]$Ok, [string]$Detail = '') {
    if (-not $Ok) { $script:failures++ }
    '{0}: {1} {2}' -f $Name, $(if ($Ok) { 'OK' } else { 'FAIL' }), $Detail
}

# Connection attempt from a throwaway client on a given network; returns a classification only.
function Probe([string]$Network, [string]$HostName, [string]$User, [string]$Password, [string]$Database) {
    $out = docker run --rm --network $Network -e "PGPASSWORD=$Password" -e PGCONNECT_TIMEOUT=5 `
        --entrypoint psql $pg -XAtq -h $HostName -U $User -d $Database -c 'SELECT 1' 2>&1 |
        ForEach-Object { "$_" }
    $text = $out -join ' '
    if ($LASTEXITCODE -eq 0) { return 'connected' }
    if ($text -match 'password authentication failed') { return 'auth_failed' }
    if ($text -match 'translate host name|Name or service not known|Temporary failure') { return 'unreachable' }
    return 'other_error'
}

function ProjectPsql([string]$Sql) {
    $Sql | docker compose --project-name $project --env-file $envFile exec -T db `
        psql -U postgres -d themis_dev -v ON_ERROR_STOP=1 -XqAt
}
function ResearchPsql([string]$Sql) {
    docker exec $researchDb psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d themis_research_test -c $Sql
}

Push-Location $root
try {
    foreach ($name in 'RESEARCH_DB_APP_PASSWORD', 'RESEARCH_DB_MIGRATOR_PASSWORD', 'RESEARCH_DB_BACKUP_PASSWORD', 'RESEARCH_DB_IMPORTER_PASSWORD') {
        if (-not [Environment]::GetEnvironmentVariable($name)) { throw "Falta $name del perfil científico" }
    }
    if ((docker inspect $researchDb --format '{{.State.Running}}') -ne 'true') {
        throw 'El clúster científico desechable no está en ejecución'
    }
    $head = (docker run --rm --network none "themis-api:$ImageTag" alembic heads) -split '\s+' | Select-Object -First 1
    if ($head -cnotmatch '^[0-9]{4}_[a-z0-9_]+$') { throw 'No se pudo leer la cabeza Alembic del dominio A' }
    New-Item -ItemType Directory -Force .verify | Out-Null
    function Secret { [Guid]::NewGuid().ToString('N') }
    $appPassword = Secret; $migrationPassword = Secret
    @('THEMIS_MODE=dev', 'THEMIS_WEB_PORT=13240', "THEMIS_IMAGE_TAG=$ImageTag",
      "THEMIS_SCHEMA_REVISION=$head", "DB_ADMIN_PASSWORD=$(Secret)",
      "DB_APP_PASSWORD=$appPassword", "DB_MIGRATION_PASSWORD=$migrationPassword") |
        Out-File -LiteralPath $envFile -Encoding ascii -NoClobber
    docker compose --project-name $project --env-file $envFile up -d --wait --wait-timeout 180 db 2>&1 | Out-Null
    if ($LASTEXITCODE) { throw 'No arrancó el clúster desechable del dominio A' }
    docker compose --project-name $project --env-file $envFile run --rm --no-deps migrate alembic upgrade $head 2>&1 | Out-Null
    if ($LASTEXITCODE) { throw 'Falló la migración desechable del dominio A' }
    $aDb = "$project-db-1"
    $aNet = "${project}_backend"
    "domain A disposable project: $project at $head"

    # --- AC-01: own cluster, volume, network and roles -----------------------------------
    $researchSchemas = "'instrument','admission','corpus','audit','ops','withdrawal','snapshot','aggregate'"
    $aRoles = ProjectPsql "SELECT count(*) FROM pg_roles WHERE rolname LIKE 'research%'"
    $aSchemas = ProjectPsql "SELECT count(*) FROM pg_namespace WHERE nspname IN ($researchSchemas)"
    Check 'AC-01 domain A has no research_* roles' ($aRoles -eq '0') "count=$aRoles"
    Check 'AC-01 domain A has no scientific schemas' ($aSchemas -eq '0') "count=$aSchemas"
    $bRoles = ResearchPsql "SELECT count(*) FROM pg_roles WHERE rolname LIKE 'themis%' OR rolname = 'postgres'"
    $bSchemas = ResearchPsql "SELECT count(*) FROM pg_namespace WHERE nspname = 'atlas'"
    Check 'AC-01 research cluster has no themis_*/postgres roles' ($bRoles -eq '0') "count=$bRoles"
    Check 'AC-01 research cluster has no atlas schema' ($bSchemas -eq '0') "count=$bSchemas"
    $aMounts = docker inspect $aDb --format '{{range .Mounts}}{{.Name}} {{end}}'
    $bMounts = docker inspect $researchDb --format '{{range .Mounts}}{{.Name}} {{end}}'
    $sharedVolumes = @(($aMounts -split ' ') | Where-Object { $_ -and (($bMounts -split ' ') -contains $_) })
    Check 'AC-01 no shared volume' ($sharedVolumes.Count -eq 0) "shared=$($sharedVolumes.Count)"
    $aNets = (docker inspect $aDb --format '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}').Trim()
    $bNets = (docker inspect $researchDb --format '{{range $k, $v := .NetworkSettings.Networks}}{{$k}} {{end}}').Trim()
    Check 'AC-01 no shared network' ($aNets -ne $bNets -and $aNets -notmatch 'research' -and $bNets -notmatch [regex]::Escape($project)) "A=$aNets B=$bNets"
    $aSuper = docker inspect $aDb --format '{{range .Config.Env}}{{println .}}{{end}}' | Select-String '^POSTGRES_USER='
    $bSuper = docker inspect $researchDb --format '{{range .Config.Env}}{{println .}}{{end}}' | Select-String '^POSTGRES_USER='
    Check 'AC-01 distinct bootstrap superusers' ("$aSuper" -ne "$bSuper") "A=$aSuper B=$bSuper"

    # --- AC-02: authentication in both directions ----------------------------------------
    Check 'AC-02 control: themis_app authenticates on A' ((Probe $aNet 'db' 'themis_app' $appPassword 'themis_dev') -eq 'connected')
    Check 'AC-02 control: research_app authenticates on B' ((Probe $researchNet 'research-db' 'research_app' $env:RESEARCH_DB_APP_PASSWORD 'themis_research_test') -eq 'connected')
    foreach ($case in @(
        @('themis_app', $appPassword), @('themis_migrator', $migrationPassword))) {
        $r = Probe $researchNet 'research-db' $case[0] $case[1] 'themis_research_test'
        Check "AC-02 $($case[0]) with its real password on research-db" ($r -eq 'auth_failed') "result=$r"
    }
    Check 'AC-02 control: research_importer authenticates on B' ((Probe $researchNet 'research-db' 'research_importer' $env:RESEARCH_DB_IMPORTER_PASSWORD 'themis_research_test') -eq 'connected')
    foreach ($case in @(
        @('research_app', $env:RESEARCH_DB_APP_PASSWORD), @('research_migrator', $env:RESEARCH_DB_MIGRATOR_PASSWORD),
        @('research_backup', $env:RESEARCH_DB_BACKUP_PASSWORD), @('research_importer', $env:RESEARCH_DB_IMPORTER_PASSWORD))) {
        $r = Probe $aNet 'db' $case[0] $case[1] 'themis_dev'
        Check "AC-02 $($case[0]) with its real password on domain A db" ($r -eq 'auth_failed') "result=$r"
    }
    $r = Probe $researchNet 'db' 'themis_app' $appPassword 'themis_dev'
    Check 'AC-02 domain A db unreachable from the research network' ($r -eq 'unreachable') "result=$r"
    $r = Probe $aNet 'research-db' 'research_app' $env:RESEARCH_DB_APP_PASSWORD 'themis_research_test'
    Check 'AC-02 research-db unreachable from the domain A network' ($r -eq 'unreachable') "result=$r"

    # --- AC-11: backups of each domain contain nothing from the other ---------------------
    # Domain A uses `pg_dump --format=custom` as postgres (scripts/lifecycle.py); the research
    # backup uses research_backup (lifecycle/pg_archive.py). Scans run inside each container.
    $scanA = 'pg_dump -U postgres -d themis_dev --format=custom > /tmp/syn-a.dump && ' +
        'pg_restore -f - /tmp/syn-a.dump > /tmp/syn-a.sql && ' +
        'grep -cE ''research_|SYN-CAMP|SYN-INSTR|SYN-K02|SYN-CONSENT|SCHEMA (instrument|admission|corpus|withdrawal|snapshot|aggregate)'' /tmp/syn-a.sql || true; ' +
        'wc -c < /tmp/syn-a.sql; rm -f /tmp/syn-a.dump /tmp/syn-a.sql'
    $a = docker exec $aDb sh -ec $scanA
    Check 'AC-11 domain A backup without scientific objects or data' ($a[0] -eq '0' -and [int]$a[1] -gt 0) "matches=$($a[0]) bytes=$($a[1])"
    $scanB = 'pg_dump -h 127.0.0.1 -U research_backup -d themis_research_test --format=custom > /tmp/syn-b.dump && ' +
        'pg_restore -f - /tmp/syn-b.dump > /tmp/syn-b.sql && ' +
        'grep -cE ''themis_app|themis_migrator|SCHEMA atlas|atlas[.]|casework|evidence_assertions'' /tmp/syn-b.sql || true; ' +
        'grep -c SYN-CAMP /tmp/syn-b.sql || true; wc -c < /tmp/syn-b.sql; rm -f /tmp/syn-b.dump /tmp/syn-b.sql'
    $b = docker exec -e "PGPASSWORD=$env:RESEARCH_DB_BACKUP_PASSWORD" $researchDb sh -ec $scanB
    Check 'AC-11 research backup without domain A objects' ($b[0] -eq '0' -and [int]$b[1] -gt 0) "matches=$($b[0]) scientific_rows_present=$($b[1]) bytes=$($b[2])"
}
catch {
    $script:failures++
    "ERROR: $($_.Exception.Message)"
}
finally {
    docker compose --project-name $project --env-file $envFile down --volumes 2>&1 | Out-Null
    Remove-Item -LiteralPath $envFile -ErrorAction SilentlyContinue
    $left = docker ps -a --filter "name=$project" --format '{{.Names}}'
    "cleanup: domain A disposable project removed=$(-not $left)"
    Pop-Location
}
"failures=$script:failures"
if ($script:failures) { exit 1 }
