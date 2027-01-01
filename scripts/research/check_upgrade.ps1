# 057: upgrade of an existing scientific cluster, r0011 -> r0012 -> r0013, with synthetic data.
#   1. Old code: a temporary Git worktree of -OldCommit (r0011_panel_monitor, the code deployed
#      before 056) creates a new disposable project, migrates it to its head, provisions it and
#      seeds it with `check_withdrawal.py prepare-service` (two synthetic responses, one with a
#      requested withdrawal still pending).
#   2. New code, same project and volume: migration to r0012_panel_distributions, then the role
#      research_microdata as on the server (infra/postgres/microdata-role.sql), then r0013. The
#      fingerprint (md5 of every row) of every table that existed before must not change, at
#      each step and after the new provision.
#   3. New code works on the upgraded data: gate and storage-ready, a microdata read and a
#      sealed export, the pending withdrawal applied by the one-shot research-withdraw service,
#      the export flagged obsolete afterwards and verify-service.
# Every resource is named under -Prefix plus a random suffix and must not exist beforehand; only
# what this run created is removed (the worktree too). Never touches DEV, DEMO, the domain A,
# the pilot or earlier evidence (O-1). Synthetic data only.
param(
    [string]$Prefix = 'themis-research-up57',
    [string]$Environment = 'SYN-CASA-UP57',
    [string]$OldCommit = 'c0fe5e1',
    [switch]$Keep
)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$run = [guid]::NewGuid().ToString('N').Substring(0, 8)
$project = "$Prefix-$run"
$lifecycle = "$Prefix-lc-$run"
$backup = "$Prefix-bk-$run"
$base = Join-Path $env:LOCALAPPDATA 'Temp\opencode\themis057'
$tree = Join-Path $base "upgrade-$run"
$script:failures = 0

if ($project -notmatch '^themis-research-[a-z0-9-]{1,60}$') { 'PREFLIGHT: invalid resource name'; exit 1 }
if ($Environment -notmatch '^SYN-[A-Za-z0-9-]{1,40}$') { 'PREFLIGHT: invalid environment'; exit 1 }
if (docker ps -a -q --filter "label=com.docker.compose.project=$project") { "PREFLIGHT: project $project exists"; exit 1 }
foreach ($v in $lifecycle, $backup) {
    docker volume inspect $v 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { "PREFLIGHT: volume $v exists"; exit 1 }
}
if (Test-Path -LiteralPath $tree) { "PREFLIGHT: $tree exists"; exit 1 }
"PREFLIGHT: OK run=$run"

foreach ($role in 'ADMIN', 'MIGRATOR', 'APP', 'OPERATOR', 'APPROVER', 'ANALYST', 'BACKUP', 'IMPORTER', 'MICRODATA') {
    [Environment]::SetEnvironmentVariable("RESEARCH_DB_${role}_PASSWORD", [guid]::NewGuid().ToString('N'), 'Process')
}
$env:RESEARCH_WITHDRAWAL_HEAVY = '0'
$env:RESEARCH_LIFECYCLE_VOLUME = $lifecycle
$env:RESEARCH_BACKUP_VOLUME = $backup
$database = 'themis_research_test'

function Check([string]$Name, [bool]$Ok, [string]$Detail = '') {
    if (-not $Ok) { $script:failures++ }
    '{0}: {1} {2}' -f $Name, $(if ($Ok) { 'OK' } else { 'FAIL' }), $Detail
}
function Files([string]$Root, [string]$Overlay = 'compose.integration.yaml') {
    @('compose', '-p', $project, '-f', (Join-Path $Root 'scripts/research/compose.yaml'), '-f', (Join-Path $Root "scripts/research/$Overlay"))
}
function Run([string]$Name, [string[]]$Arguments) {
    $out = docker @Arguments 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -notmatch ' Container |Network|Creating|Created|Volume' }
    Check $Name ($LASTEXITCODE -eq 0) (($out | Select-Object -Last 2) -join ' ')
}
$db = "$project-research-db-1"
function Admin([string]$Sql) {
    (docker exec $db psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d $database -c $Sql 2>&1 | ForEach-Object { "$_" }) -join "`n"
}
function Micro([string]$Sql) {
    (docker exec -e "PGPASSWORD=$env:RESEARCH_DB_MICRODATA_PASSWORD" $db psql -XAtq -v ON_ERROR_STOP=1 -h 127.0.0.1 -U research_microdata -d $database -c $Sql 2>&1 | ForEach-Object { "$_" }) -join ' '
}
# md5 of every row of every table (schema microdata and the Alembic version excluded).
$fingerprintSql = @'
SELECT format('SELECT %L, md5(coalesce(string_agg(x::text, chr(10) ORDER BY x::text), '''')) FROM %I.%I x',
              n.nspname || '.' || c.relname, n.nspname, c.relname)
  FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
 WHERE c.relkind IN ('r', 'p')
   AND n.nspname NOT IN ('pg_catalog', 'information_schema', 'pg_toast', 'microdata')
   AND NOT (n.nspname = 'ops' AND c.relname = 'alembic_version')
 ORDER BY 1 \gexec
'@
function Fingerprint {
    $out = $fingerprintSql | docker exec -i $db psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d $database 2>&1 | ForEach-Object { "$_" }
    $map = @{}
    foreach ($line in $out) { $k, $v = $line -split '\|', 2; if ($v) { $map[$k] = $v } }
    $map
}
function Same([string]$Name, [hashtable]$Before, [hashtable]$After) {
    $changed = @($Before.Keys | Where-Object { $After[$_] -ne $Before[$_] } | Sort-Object)
    Check $Name ($Before.Count -gt 0 -and $changed.Count -eq 0) ("tablas={0} cambiadas={1}" -f $Before.Count, ($changed -join ','))
}

try {
    # --- 1. Old code (r0011) ----------------------------------------------------------------
    New-Item -ItemType Directory -Force $base | Out-Null
    git worktree add --detach $tree $OldCommit 2>&1 | Out-Null
    Check "worktree $OldCommit" ($LASTEXITCODE -eq 0 -and (Test-Path (Join-Path $tree 'scripts/research/compose.yaml')))
    $old = Files $tree
    Run 'old research-db' ($old + @('up', '-d', '--wait', '--wait-timeout', '180', 'research-db'))
    Run 'old migration to its head' ($old + @('--profile', 'migration', 'run', '--rm', '--no-deps', 'research-migrate'))
    Check 'old head is r0011' ((Admin 'SELECT version_num FROM ops.alembic_version') -eq 'r0011_panel_monitor')
    Run 'old provision' ($old + @('--profile', 'provision', 'run', '--rm', '--no-deps', 'research-provision'))
    Run 'old prepare-service (synthetic responses, one withdrawal pending)' ($old + @('--profile', 'integration-withdrawal', 'run', '--rm', 'research-integration-withdrawal', 'python', '-B', '/research/check_withdrawal.py', 'prepare-service'))
    Check 'seeded: two responses, one pending' ((Admin "SELECT (SELECT count(*) FROM corpus.responses) || '/' || (SELECT count(*) FROM withdrawal.pending())") -match '^2/1$')
    Check 'no microdata role before the upgrade' ((Admin "SELECT count(*) FROM pg_roles WHERE rolname = 'research_microdata'") -eq '0')
    $before = Fingerprint

    # --- 2. New code, same project and volume -----------------------------------------------
    $new = Files $root
    Run 'new research-db on the same volume' ($new + @('up', '-d', '--wait', '--wait-timeout', '180', 'research-db'))
    Same 'data unchanged by the new container' $before (Fingerprint)
    Run 'migration to r0012_panel_distributions' ($new + @('--profile', 'migration', 'run', '--rm', '--no-deps', 'research-migrate', 'alembic', '-c', '/research/research-alembic.ini', 'upgrade', 'r0012_panel_distributions'))
    Same 'data unchanged by r0012' $before (Fingerprint)
    $refused = docker @new --profile migration run --rm --no-deps research-migrate 2>&1 | ForEach-Object { "$_" }
    Check 'r0013 refused without research_microdata' ($LASTEXITCODE -ne 0 -and ($refused -join ' ') -match 'rol de microdatos') (($refused | Select-Object -Last 1) -join ' ')
    Check 'still at r0012 after the refusal' ((Admin 'SELECT version_num FROM ops.alembic_version') -eq 'r0012_panel_distributions')
    $role = Get-Content -Raw -LiteralPath infra/postgres/microdata-role.sql | docker exec -i -e "MICRODATA_PASSWORD=$env:RESEARCH_DB_MICRODATA_PASSWORD" $db psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d $database -v "database=$database" 2>&1 | ForEach-Object { "$_" }
    Check 'research_microdata created on the existing cluster' ($LASTEXITCODE -eq 0) ($role -join ' ')
    $again = Get-Content -Raw -LiteralPath infra/postgres/microdata-role.sql | docker exec -i -e "MICRODATA_PASSWORD=$env:RESEARCH_DB_MICRODATA_PASSWORD" $db psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d $database -v "database=$database" 2>&1 | ForEach-Object { "$_" }
    Check 'role script is idempotent' ($LASTEXITCODE -eq 0) ($again -join ' ')
    Run 'migration to r0013_microdata (head)' ($new + @('--profile', 'migration', 'run', '--rm', '--no-deps', 'research-migrate'))
    Check 'head is r0013' ((Admin 'SELECT version_num FROM ops.alembic_version') -eq 'r0013_microdata')
    Same 'data unchanged by r0013' $before (Fingerprint)
    Run 'new provision' ($new + @('--profile', 'provision', 'run', '--rm', '--no-deps', 'research-provision'))
    Same 'data unchanged by the new provision' $before (Fingerprint)

    # --- 3. New code on the upgraded data ----------------------------------------------------
    Run 'gate (r0013)' ($new + @('--profile', 'integration-withdrawal', 'run', '--rm', '--no-deps', 'research-gate'))
    Run 'storage-ready (r0013)' ($new + @('--profile', 'integration-withdrawal', 'run', '--rm', '--no-deps', 'research-storage-ready'))
    Check 'monitor still reads the totals' ((Admin "SET ROLE research_monitor; SELECT stored FROM monitor.totals()") -match '(^|\n)2$')
    Check 'microdata serves the two responses, without keys' ((Micro "SELECT count(*) FILTER (WHERE NOT answers ?| ARRAY['K01','K02','M02','organisation_ref']) || '/' || count(*) FROM microdata.responses('research_admin-001', 'list')") -eq '2/2')
    Check 'microdata cannot read corpus.responses' ((Micro 'SELECT count(*) FROM corpus.responses') -match 'permission denied')
    $sealed = Micro "BEGIN; SELECT count(*) FROM microdata.responses('operator', 'export'); SELECT microdata.seal('operator', repeat('ab', 32)); COMMIT;"
    Check 'export read and sealed in one transaction' ($sealed -match '^BEGIN 2 [0-9]+ COMMIT$|^2 [0-9]+$') $sealed
    Check 'export current before the withdrawal' ((Micro "SELECT count(*) FILTER (WHERE obsolete) || '/' || count(*) FROM microdata.exports()") -eq '0/1')
    $env:PYTHONPATH = 'apps/api/src'
    $env:RESEARCH_ARCHIVE_MODE = 'synthetic_test'
    $init = python -B scripts/research/archive.py --environment $Environment --source-project $project `
        --lifecycle-volume $lifecycle --backup-volume $backup init --run-label "up57-$run" 2>&1 | ForEach-Object { "$_" }
    Check 'archive.py init (new evidence volumes)' ($LASTEXITCODE -eq 0) (($init | Select-Object -Last 1) -join ' ')
    $a = Files $root 'compose.archive.yaml'
    $applied = docker @a --profile withdraw run --rm research-withdraw --environment $Environment 2>&1 | ForEach-Object { "$_" }
    Check 'pending withdrawal (seeded by r0011 code) applied by the new code' ($LASTEXITCODE -eq 0 -and ($applied -join ' ') -match 'aplicados=1') (($applied | Select-Object -Last 1) -join ' ')
    Check 'export obsolete after the withdrawal' ((Micro "SELECT count(*) FILTER (WHERE obsolete) || '/' || count(*) FROM microdata.exports()") -eq '1/1')
    Check 'microdata serves only the remaining response' ((Micro "SELECT count(*) FROM microdata.responses('research_admin-001', 'list')") -eq '1')
    Run 'verify-service (r0013)' ($new + @('--profile', 'integration-withdrawal', 'run', '--rm', 'research-integration-withdrawal', 'python', '-B', '/research/check_withdrawal.py', 'verify-service'))
    Check 'access log is append-only' ((Admin 'DELETE FROM microdata.access_log') -match 'ERROR')
}
finally {
    if (-not $Keep) {
        foreach ($r in $root, $tree) {
            if (Test-Path -LiteralPath (Join-Path $r 'scripts/research/compose.yaml')) {
                $f = Files $r
                docker @f --profile '*' down -v --remove-orphans 2>&1 | Out-Null
            }
        }
        docker volume ls -q --filter "label=com.docker.compose.project=$project" | ForEach-Object { docker volume rm $_ 2>&1 | Out-Null }
        foreach ($v in $lifecycle, $backup) {
            $labels = docker volume inspect $v --format '{{json .Labels}}' 2>$null | ConvertFrom-Json
            if ($labels -and $labels.'themis.evidence.run' -eq "up57-$run") { docker volume rm $v 2>&1 | Out-Null }
        }
        if (Test-Path -LiteralPath $tree) { git worktree remove --force $tree 2>&1 | Out-Null }
        git worktree prune 2>&1 | Out-Null
        "cleanup: removed $project, its worktree and the volumes labelled up57-$run"
    }
}
"upgrade_failures=$script:failures"
if ($script:failures) { exit 1 }
