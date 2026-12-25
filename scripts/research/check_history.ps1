# Historical recovery test PRH-1 to PRH-7 for HER-05 (ADR-0023 §11, AC23-18, N23-08).
# Stage E1 (the r0001-compatible environment, given by -E1Commit) and stage E2 (this tree).
# E1 is exported with `git archive` into a new temporary directory; the working tree is not
# touched. Every resource is named under -Prefix and must not exist beforehand. HER-04 evidence
# is only read (PRH-7). Disposable secrets are generated here and never written to disk.
# Requires Docker, the pinned PostgreSQL image and the themis-api:test runner image (HER-05
# does not change dependencies, so the same image serves E1 and E2). Synthetic data only;
# never touches DEV, DEMO or any domain A resource.
# MNE-09 (ADR-0024): -E1Revision r0002_batch_intake runs the same stages for r0002 -> r0003
# (E1 = an r0002 commit such as 8e8b4b2); the default keeps the HER-05 path r0001 -> head.
# MNE-11 (ADR-0026): -E1Revision r0003_snapshots runs r0003 -> r0004 (E1 = 5580b50).
# 024-F.1 E2 (ADR-0027, Proposed): -E1Revision r0004_withdrawal runs r0004 -> r0005 (E1 = 004b7bf);
# the exercise after the migration is the withdrawal battery and the parity marker is 'robust'.
# 024-F.28 (reconciliation): -E1Revision r0005_robust_submission runs r0005 -> r0006 (E1 = the E2
# closure d9462f1); the exercise registers the selector snapshot of a synthetic S1 campaign while
# it is a draft and opens it (research-form-campaign), after provisioning the S1 inventory entries
# that r0006 code pins; the parity marker is 'selector'.
param(
    [Parameter(Mandatory = $true)][string]$E1Commit,
    [ValidateSet('r0001_scientific_storage', 'r0002_batch_intake', 'r0003_snapshots', 'r0004_withdrawal', 'r0005_robust_submission')][string]$E1Revision = 'r0001_scientific_storage',
    [string]$Prefix = 'themis-research-prh',
    [string]$Environment = 'SYN-CASA-PRH'
)
$ErrorActionPreference = 'Continue'
$repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$py = if (Test-Path "$repo/apps/api/.venv/Scripts/python.exe") { "$repo/apps/api/.venv/Scripts/python.exe" } else { 'python' }
$pg = 'postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'
$run = [guid]::NewGuid().ToString('N').Substring(0, 10)
$work = Join-Path ([IO.Path]::GetTempPath()) "themis-prh-$run"
$e1 = Join-Path $work 'e1'
$src = "$Prefix-src"
$journal = "$Prefix-journal"
$backup = "$Prefix-backup"
$targets = @{ t1 = "$Prefix-t1"; t2 = "$Prefix-t2"; t3 = "$Prefix-t3"; t4 = "$Prefix-t4" }
$base = @('-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.integration.yaml')
$restoreFiles = @('-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.restore.yaml')
$script:failures = 0

function Check([string]$Name, [bool]$Ok, [string]$Detail = '') {
    if (-not $Ok) { $script:failures++ }
    '{0}: {1} {2}' -f $Name, $(if ($Ok) { 'OK' } else { 'FAIL' }), $Detail
}
function Compose([string]$Dir, [string]$Project, [string[]]$Files, [string[]]$Arguments) {
    Push-Location $Dir
    docker compose -p $Project @Files @Arguments 2>&1 | Out-Null
    $code = $LASTEXITCODE
    Pop-Location
    return $code
}
function Archive([string]$Dir, [string[]]$Arguments) {
    Push-Location $Dir
    $env:PYTHONPATH = Join-Path $Dir 'apps/api/src'
    $out = & $py -B scripts/research/archive.py --environment $Environment --source-project $src `
        --lifecycle-volume $journal --backup-volume $backup @Arguments 2>&1 | ForEach-Object { "$_" }
    $code = $LASTEXITCODE
    Pop-Location
    return @{ code = $code; out = $out }
}
function Target([string]$Dir, [string]$Project) {
    Push-Location $Dir
    $env:COMPOSE_PROJECT_NAME = $Project
    docker compose @restoreFiles --profile restore up -d --wait research-restore-db 2>&1 | Out-Null
    Remove-Item Env:COMPOSE_PROJECT_NAME
    Pop-Location
    return "$Project-research-restore-db-1"
}
$parity = @'
SELECT 'responses', count(*)::text FROM corpus.responses
UNION ALL SELECT 'C_g', coalesce(sum(value), 0)::text FROM admission.counters WHERE code = 'CNT-06'
UNION ALL SELECT 'counters', md5(string_agg(campaign || coalesce(instrument_version, '~') || code || coalesce(channel, '~') || value, '|' ORDER BY campaign, instrument_version, code, channel)) FROM admission.counters
UNION ALL SELECT 'keys', count(*)::text FROM admission.submission_keys
UNION ALL SELECT 'revision', version_num FROM ops.alembic_version
UNION ALL SELECT 'batches', CASE WHEN to_regclass('admission.batches') IS NULL THEN 'absent' ELSE 'present' END
UNION ALL SELECT 'snapshots', CASE WHEN to_regclass('snapshot.rows') IS NULL THEN 'absent' ELSE (xpath('/row/c/text()', query_to_xml('SELECT count(*) || ''/'' || coalesce(md5(string_agg(encode(sort_key, ''hex'') || answers::text, ''|'' ORDER BY snapshot, sort_key)), ''none'') AS c FROM snapshot.rows', false, true, '')))[1]::text END
UNION ALL SELECT 'withdrawal', CASE WHEN to_regclass('withdrawal.codes') IS NULL THEN 'absent' ELSE (xpath('/row/c/text()', query_to_xml('SELECT (SELECT count(*) FROM withdrawal.codes) || ''/'' || (SELECT count(*) FROM withdrawal.applied_entries) || ''/'' || (SELECT count(*) FROM snapshot.publications) AS c', false, true, '')))[1]::text END
UNION ALL SELECT 'robust', CASE WHEN to_regprocedure('admission.submission_status(text, bytea, bytea)') IS NULL THEN 'absent' ELSE 'present' END
UNION ALL SELECT 'selector', CASE WHEN to_regclass('admission.campaign_selectors') IS NULL THEN 'absent' ELSE (xpath('/row/c/text()', query_to_xml('SELECT count(*) AS c FROM admission.campaign_selectors', false, true, '')))[1]::text END;
'@
$next = @{ 'r0001_scientific_storage' = 'r0002_batch_intake'; 'r0002_batch_intake' = 'r0003_snapshots'; 'r0003_snapshots' = 'r0004_withdrawal'; 'r0004_withdrawal' = 'r0005_robust_submission'; 'r0005_robust_submission' = 'r0006_campaign_selector' }[$E1Revision]
$feature = @{ 'r0001_scientific_storage' = 'batches'; 'r0002_batch_intake' = 'snapshots'; 'r0003_snapshots' = 'withdrawal'; 'r0004_withdrawal' = 'robust'; 'r0005_robust_submission' = 'selector' }[$E1Revision]
$exercise = if ($feature -eq 'robust') { 'withdrawal' } else { $feature }
$e2Head = ((Get-Content (Join-Path $repo 'apps/api/src/themis/research/domain/schema.py') -Raw) -replace '(?s).*SCHEMA_REVISION = "([^"]+)".*', '$1')
function Parity([string]$Container, [string]$Database) {
    $parity | docker exec -i $Container psql -XAtq -U research_admin -d $Database
}

# --- Preflight -------------------------------------------------------------------------
$names = @($src, $journal, $backup) + $targets.Values
if ($names | Where-Object { $_ -notmatch '^themis-research-[a-z0-9-]{1,40}$' }) { 'PREFLIGHT: invalid name'; exit 1 }
if ($E1Commit -notmatch '^[0-9a-f]{7,40}$' -or $Environment -notmatch '^SYN-[A-Za-z0-9-]{1,40}$') { 'PREFLIGHT: invalid commit or environment'; exit 1 }
$taken = @()
foreach ($v in $journal, $backup) { docker volume inspect $v 2>&1 | Out-Null; if ($LASTEXITCODE -eq 0) { $taken += $v } }
foreach ($p in @($src) + $targets.Values) {
    if (docker ps -a -q --filter "label=com.docker.compose.project=$p") { $taken += $p }
    if (docker volume ls -q --filter "label=com.docker.compose.project=$p") { $taken += "$p (volumes)" }
}
if ($taken.Count) { "PREFLIGHT: refusing to touch existing resources: $($taken -join ', ')"; exit 1 }

# Disposable secrets for this run only (process environment, never on disk).
foreach ($role in 'ADMIN', 'MIGRATOR', 'APP', 'OPERATOR', 'APPROVER', 'ANALYST', 'BACKUP', 'IMPORTER') {
    [Environment]::SetEnvironmentVariable("RESEARCH_DB_${role}_PASSWORD", [guid]::NewGuid().ToString('N'), 'Process')
    [Environment]::SetEnvironmentVariable("RESEARCH_RESTORE_${role}_PASSWORD", [guid]::NewGuid().ToString('N'), 'Process')
}
$env:RESEARCH_ARCHIVE_MODE = 'synthetic_test'

try {
    New-Item -ItemType Directory -Path $e1 | Out-Null
    git -C $repo archive --format=tar -o (Join-Path $work 'e1.tar') $E1Commit
    tar -xf (Join-Path $work 'e1.tar') -C $e1
    $e1Schema = Get-Content (Join-Path $e1 'apps/api/src/themis/research/domain/schema.py') -Raw
    Check "PRH-0 E1 export is the $E1Revision environment" ($e1Schema -match $E1Revision -and -not (Test-Path (Join-Path $e1 "apps/api/research_migrations/versions/$next.py")))

    # --- PRH-1 (E1): r0001 source with synthetic data and backup B0 ---------------------
    $ok = (Compose $e1 $src $base @('up', '-d', '--wait', 'research-db')) -eq 0
    $ok = $ok -and (Compose $e1 $src $base @('--profile', 'migration', 'run', '--rm', '--no-deps', 'research-migrate')) -eq 0
    $ok = $ok -and (Compose $e1 $src $base @('--profile', 'provision', 'run', '--rm', '--no-deps', 'research-provision')) -eq 0
    $ok = $ok -and (Compose $e1 $src $base @('--profile', 'integration', 'run', '--rm', 'research-integration')) -eq 0
    $r = Archive $e1 @('init', '--run-label', "prh-$run")
    $ok = $ok -and $r.code -eq 0
    $r = Archive $e1 @('backup')
    $b0 = ($r.out | Select-Object -Last 1)
    Check "PRH-1 $E1Revision source exercised and backup B0 written by E1" ($ok -and $r.code -eq 0 -and $b0 -match '^SYN-BACKUP-[0-9a-f]{32}$') $b0
    $before = Parity "$src-research-db-1" 'themis_research_test'
    $head = '0' * 64  # no journal entries in this run

    # --- PRH-2 (E1): B0 restores with its own environment -------------------------------
    $t1 = Target $e1 $targets.t1
    $r = Archive $e1 @('restore', '--backup', $b0, '--journal-head', $head, '--target-project', $targets.t1)
    Check 'PRH-2 E1 restores B0' ($r.code -eq 0 -and ((Parity $t1 'themis_research_restore') -join '|') -eq ($before -join '|')) "exit=$($r.code)"
    docker stop $t1 | Out-Null

    # --- PRH-3 (E2): B0 is refused before touching the target (N23-08) ------------------
    $t2 = Target $repo $targets.t2
    $r = Archive $repo @('restore', '--backup', $b0, '--journal-head', $head, '--target-project', $targets.t2)
    $empty = ("SELECT to_regnamespace('ops') IS NULL" | docker exec -i $t2 psql -XAtq -U research_admin -d themis_research_restore) -eq 't'
    Check 'PRH-3 E2 refuses B0 and the target stays empty' ($r.code -ne 0 -and $empty) "exit=$($r.code) empty=$empty"
    docker stop $t2 | Out-Null

    # --- PRH-4 (E2): importer role, migration to r0002, HER-05 exercise, backup B1 -------
    $ok = $true
    if ($E1Revision -eq 'r0001_scientific_storage') {
        $role = Get-Content (Join-Path $repo 'scripts/research/add_importer_role.sql') -Raw
        $role | docker exec -i "$src-research-db-1" psql -XAtq -v ON_ERROR_STOP=1 -v "importer_password=$env:RESEARCH_DB_IMPORTER_PASSWORD" -U research_admin -d themis_research_test 2>&1 | Out-Null
        $ok = $LASTEXITCODE -eq 0
    }
    # MNE-09: analyst session defaults for a cluster created before them (operational step).
    # A cluster created at r0003 (MNE-11 path) already has them and the script refuses it.
    if ($E1Revision -notin 'r0003_snapshots', 'r0004_withdrawal', 'r0005_robust_submission') {
        $defaults = Get-Content (Join-Path $repo 'scripts/research/add_analyst_defaults.sql') -Raw
        $defaults | docker exec -i "$src-research-db-1" psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d themis_research_test 2>&1 | Out-Null
        $ok = $ok -and $LASTEXITCODE -eq 0
    }
    $ok = $ok -and (Compose $repo $src $base @('--profile', 'migration', 'run', '--rm', '--no-deps', 'research-migrate')) -eq 0
    if ($feature -eq 'selector') {
        # 024-F.28: r0006 code pins the S1 dictionary and instrument, so the migrated cluster
        # provisions the missing inventory entries (resumable) before the gate admits it (REC-02).
        $ok = $ok -and (Compose $repo $src $base @('--profile', 'provision', 'run', '--rm', '--no-deps', 'research-provision')) -eq 0
        # Then a synthetic S1 campaign registers its snapshot as a draft and opens.
        $env:RESEARCH_FORM_CAMPAIGN = "SYN-CAMP-prh-s1-$run"
        $env:RESEARCH_FORM_INSTRUMENT = 'SYN-INSTR-S1-v0.1'
        $env:RESEARCH_FORM_SELECTOR = 'SYN-UED-SEL-1.0.0'
        $ok = $ok -and (Compose $repo $src $base @('--profile', 'form', 'run', '--rm', 'research-form-campaign')) -eq 0
        Remove-Item Env:RESEARCH_FORM_CAMPAIGN, Env:RESEARCH_FORM_INSTRUMENT, Env:RESEARCH_FORM_SELECTOR
    }
    else {
        $suite = "research-integration-$exercise"
        $ok = $ok -and (Compose $repo $src $base @('--profile', "integration-$exercise", 'run', '--rm', $suite)) -eq 0
    }
    $r = Archive $repo @('backup')
    $b1 = ($r.out | Select-Object -Last 1)
    $after = Parity "$src-research-db-1" 'themis_research_test'
    Check "PRH-4 $E1Revision source migrated to $e2Head, exercised, backup B1 by E2" ($ok -and $r.code -eq 0 -and ($after -join '|') -match "revision\|$e2Head") $b1

    # --- PRH-5 (E2): B1 restores with E2 ----------------------------------------------
    $t3 = Target $repo $targets.t3
    $r = Archive $repo @('restore', '--backup', $b1, '--journal-head', $head, '--target-project', $targets.t3)
    Check "PRH-5 E2 restores B1 (with $feature)" ($r.code -eq 0 -and ((Parity $t3 'themis_research_restore') -join '|') -eq ($after -join '|')) "exit=$($r.code)"
    docker stop $t3 | Out-Null

    # --- PRH-6 (E1): reversal, B0 restores the pre-migration state ----------------------
    $t4 = Target $e1 $targets.t4
    $r = Archive $e1 @('restore', '--backup', $b0, '--journal-head', $head, '--target-project', $targets.t4)
    $reverted = Parity $t4 'themis_research_restore'
    Check "PRH-6 reversal: E1 restores B0 without $feature" ($r.code -eq 0 -and ($reverted -join '|') -eq ($before -join '|') -and ($reverted -join '|') -match "$feature\|absent") "exit=$($r.code)"
    docker stop $t4 | Out-Null

    # --- PRH-7: HER-04 backups verified read-only, never restored -----------------------
    docker volume inspect themis-research-backup 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) {
        # No double quotes inside the sh script: Windows PowerShell 5.1 drops them when it
        # passes arguments to native commands (HER-05 CASA, defect D-01). Names are SYN-BACKUP-*.
        $verify = 'cd /v && for m in *.manifest.json; do n=${m%.manifest.json}; d=$(sha256sum $n.dump | cut -c1-64); [ ${#d} -eq 64 ] && grep -Eq dump_digest.:[[:space:]]*.$d. $m && echo ok || echo bad; done'
        $res = docker run --rm --network none -v themis-research-backup:/v:ro --entrypoint sh $pg -c $verify
        Check 'PRH-7 HER-04 dumps match their manifests (read-only)' ($res -and -not ($res -contains 'bad')) ($res -join ',')
    } else {
        'PRH-7: no HER-04 backup volume on this host; skipped'
    }
    Compose $repo $src $base @('stop') | Out-Null
}
catch {
    $script:failures++
    "ERROR: $($_.Exception.Message)"
}
finally {
    if (Test-Path $work) { Remove-Item -Recurse -Force $work }
}
"run=$run failures=$script:failures (resources kept stopped under $Prefix-*)"
if ($script:failures) { exit 1 }
