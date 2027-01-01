# MNE-11 runner (ADR-0026): synthetic withdrawal with a code on PostgreSQL 17 (R0/S0).
#   1. Battery: a new disposable scientific project migrated to head (r0012_panel_distributions) and
#      provisioned runs check_withdrawal.py (profile integration-withdrawal). -Heavy adds the
#      joint audit of a second publication after withdrawals (minutes).
#   2. Real service: a second new project, prepared by `check_withdrawal.py prepare-service`,
#      new evidence volumes created by `archive.py init`, then the one-shot research-withdraw
#      command twice (the second run applies nothing) and `verify-service`; since 027, the one-shot
#      research-operate command (review, purge-failures, close-withdrawals refused when open).
#   3. -Regression: the earlier batteries adapted to r0004, on two more new projects:
#      check_postgres.py, check_postgres_extended.py, check_batches.py, check_gate.ps1 and
#      check_archive.ps1 (which removes that source project) on one; check_snapshots.py on
#      the other. check_history.ps1 and check_form.ps1 have their own runners.
# Every resource is named under -Prefix plus a random suffix and must not exist beforehand.
# Disposable secrets live only in this process. -Keep leaves the projects and volumes for
# inspection; otherwise only what this run created is removed. Never touches DEV, DEMO, the
# domain A or earlier evidence (O-1). Synthetic data only.
param(
    [string]$Prefix = 'themis-research-m11',
    [string]$Environment = 'SYN-CASA-M11',
    [switch]$Heavy,
    [switch]$Keep,
    [switch]$Regression,
    [int]$TimeoutSeconds = 900
)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$run = [guid]::NewGuid().ToString('N').Substring(0, 8)
$battery = "$Prefix-bat-$run"
$service = "$Prefix-svc-$run"
$lifecycle = "$Prefix-lc-$run"
$backup = "$Prefix-bk-$run"
$regA = "$Prefix-rega-$run"
$regB = "$Prefix-regb-$run"
$script:failures = 0

$names = @($battery, $service, $lifecycle, $backup, $regA, $regB, "$regA-lc", "$regA-bk")
if ($names | Where-Object { $_ -notmatch '^themis-research-[a-z0-9-]{1,60}$' }) { 'PREFLIGHT: invalid resource name'; exit 1 }
if ($Environment -notmatch '^SYN-[A-Za-z0-9-]{1,40}$') { 'PREFLIGHT: invalid environment'; exit 1 }
foreach ($p in $battery, $service, $regA, $regB) {
    if (docker ps -a -q --filter "label=com.docker.compose.project=$p") { "PREFLIGHT: project $p exists"; exit 1 }
}
foreach ($v in $lifecycle, $backup, "$regA-lc", "$regA-bk") {
    docker volume inspect $v 2>&1 | Out-Null
    if ($LASTEXITCODE -eq 0) { "PREFLIGHT: volume $v exists"; exit 1 }
}
"PREFLIGHT: OK run=$run"

foreach ($role in 'ADMIN', 'MIGRATOR', 'APP', 'OPERATOR', 'APPROVER', 'ANALYST', 'BACKUP', 'IMPORTER') {
    [Environment]::SetEnvironmentVariable("RESEARCH_DB_${role}_PASSWORD", [guid]::NewGuid().ToString('N'), 'Process')
    [Environment]::SetEnvironmentVariable("RESEARCH_RESTORE_${role}_PASSWORD", [guid]::NewGuid().ToString('N'), 'Process')
}
$env:RESEARCH_WITHDRAWAL_HEAVY = if ($Heavy) { '1' } else { '0' }
$env:RESEARCH_LIFECYCLE_VOLUME = $lifecycle
$env:RESEARCH_BACKUP_VOLUME = $backup

function Check([string]$Name, [bool]$Ok, [string]$Detail = '') {
    if (-not $Ok) { $script:failures++ }
    '{0}: {1} {2}' -f $Name, $(if ($Ok) { 'OK' } else { 'FAIL' }), $Detail
}
function Files([string]$Project, [string]$Overlay = 'scripts/research/compose.integration.yaml') {
    @('compose', '-p', $Project, '-f', 'scripts/research/compose.yaml', '-f', $Overlay)
}
function Timed([string]$Name, [scriptblock]$Body) {
    $watch = [Diagnostics.Stopwatch]::StartNew()
    "[$(Get-Date -Format HH:mm:ss)] $Name"
    $out = & $Body 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -notmatch ' Container ' }
    $code = $LASTEXITCODE
    $out
    Check $Name ($code -eq 0) ('({0:N0} s)' -f $watch.Elapsed.TotalSeconds)
}
function Prepare([string]$Project) {
    $f = Files $Project
    docker @f up -d --wait --wait-timeout 180 research-db 2>&1 | Out-Null
    Check "$Project research-db" ($LASTEXITCODE -eq 0)
    docker @f --profile migration run --rm --no-deps research-migrate 2>&1 | ForEach-Object { "$_" } | Select-String -NotMatch ' Container ' | Select-Object -Last 2
    Check "$Project migration to head" ($LASTEXITCODE -eq 0)
    docker @f --profile provision run --rm --no-deps research-provision 2>&1 | ForEach-Object { "$_" } | Select-String -NotMatch ' Container ' | Select-Object -Last 2
    Check "$Project provision" ($LASTEXITCODE -eq 0)
}

try {
    # --- 1. Battery ------------------------------------------------------------------------
    Prepare $battery
    $f = Files $battery
    Timed 'check_withdrawal.py battery' {
        docker @f --profile integration-withdrawal run --rm research-integration-withdrawal `
            timeout $TimeoutSeconds python -B /research/check_withdrawal.py
    }

    # --- 2. Real one-shot withdrawal service -------------------------------------------------
    Prepare $service
    $f = Files $service
    $a = Files $service 'scripts/research/compose.archive.yaml'
    Timed 'prepare-service' {
        docker @f --profile integration-withdrawal run --rm research-integration-withdrawal `
            python -B /research/check_withdrawal.py prepare-service
    }
    $env:PYTHONPATH = 'apps/api/src'
    $env:RESEARCH_ARCHIVE_MODE = 'synthetic_test'
    Timed 'archive.py init (new evidence volumes)' {
        python -B scripts/research/archive.py --environment $Environment --source-project $service `
            --lifecycle-volume $lifecycle --backup-volume $backup init --run-label "m11-$run"
    }
    $first = docker @a --profile withdraw run --rm research-withdraw --environment $Environment 2>&1 | ForEach-Object { "$_" }
    Check 'research-withdraw applies the pending request' ($LASTEXITCODE -eq 0 -and ($first -join ' ') -match 'reconciliados=0 aplicados=1 ausentes=0') ($first -join ' ')
    $second = docker @a --profile withdraw run --rm research-withdraw --environment $Environment 2>&1 | ForEach-Object { "$_" }
    Check 'second run applies nothing' ($LASTEXITCODE -eq 0 -and ($second -join ' ') -match 'reconciliados=0 aplicados=0 ausentes=0') ($second -join ' ')
    $other = docker @a --profile withdraw run --rm research-withdraw --environment "$Environment-X" 2>&1 | ForEach-Object { "$_" }
    Check 'journal of another environment refused' ($LASTEXITCODE -ne 0) ($other -join ' ')
    Timed 'verify-service' {
        docker @f --profile integration-withdrawal run --rm research-integration-withdrawal `
            python -B /research/check_withdrawal.py verify-service
    }
    # 027: the real one-shot operator command (R-E2-1, R-E2-2). Synthetic window lines only.
    $lines = @(
        '{"event":"research_window","window":"day","date":"2026-12-20","counts":{"requests":10,"submission_admitted":200,"consent_accepted":200}}',
        'INFO {"event":"research_window","window":"hour","start":"2026-12-20T10:00Z","counts":{"http_422":60}}',
        'unrelated line'
    ) -join "`n"
    $review = $lines | docker @a --profile operate run --rm -T research-operate review 2>&1 | ForEach-Object { "$_" }
    Check 'research-operate review prints the PP-10 record' ($LASTEXITCODE -eq 0 -and ($review -join ' ') -match 'horas=1 d\S{1,3}as=1' -and ($review -join ' ') -match 'U3 pause_proposed 2026-12-20 valor=200' -and ($review -join ' ') -match 'U7 review 2026-12-20T10:00Z valor=60') ($review -join ' ')
    $purge = docker @a --profile operate run --rm research-operate purge-failures 2>&1 | ForEach-Object { "$_" }
    Check 'research-operate purge-failures' ($LASTEXITCODE -eq 0 -and ($purge -join ' ') -match 'ventanas_purgadas=\d+') ($purge -join ' ')
    $open = docker @a --profile operate run --rm research-operate close-withdrawals --campaign SYN-CAMP-m11-service --confirm-term-expired 2>&1 | ForEach-Object { "$_" }
    Check 'close-withdrawals refused on an open campaign' ($LASTEXITCODE -ne 0) ($open -join ' ')

    # --- 3. Regression of the earlier batteries on r0004 -------------------------------------
    if ($Regression) {
        Prepare $regA
        $f = Files $regA
        foreach ($suite in @(
                @('integration', 'research-integration'),
                @('integration-extended', 'research-integration-extended'),
                @('integration-batches', 'research-integration-batches'))) {
            $suiteProfile, $serviceName = $suite
            Timed "$serviceName" { docker @f --profile $suiteProfile run --rm $serviceName }
        }
        Timed 'check_gate.ps1' { & "$PSScriptRoot/check_gate.ps1" -Project $regA }
        Timed 'check_archive.ps1' {
            & "$PSScriptRoot/check_archive.ps1" -Environment "$Environment-ARC" -Source $regA `
                -LifecycleVolume "$regA-lc" -BackupVolume "$regA-bk" -TargetPrefix "$regA-rst" `
                -RunLabel "m11-$run"
        }
        Prepare $regB
        $f = Files $regB
        Timed 'research-integration-snapshots' {
            docker @f --profile integration-snapshots run --rm research-integration-snapshots `
                timeout $TimeoutSeconds python -B /research/check_snapshots.py
        }
    }
}
finally {
    if (-not $Keep) {
        foreach ($p in $battery, $service, $regA, $regB, "$regA-rst-a2-neg", "$regA-rst-a2") {
            $f = Files $p
            docker @f --profile '*' down -v --remove-orphans 2>&1 | Out-Null
            # Volumes of other overlays of this run's projects (restore targets).
            docker volume ls -q --filter "label=com.docker.compose.project=$p" | ForEach-Object { docker volume rm $_ 2>&1 | Out-Null }
        }
        foreach ($v in $lifecycle, $backup, "$regA-lc", "$regA-bk", "$regA-lc-hold") {
            $labels = docker volume inspect $v --format '{{json .Labels}}' 2>$null | ConvertFrom-Json
            if ($labels -and $labels.'themis.evidence.run' -eq "m11-$run") { docker volume rm $v 2>&1 | Out-Null }
        }
        "cleanup: removed $battery, $service and the volumes labelled m11-$run"
    }
    else { "kept: $battery $service $lifecycle $backup" }
}
"failures: $script:failures"
exit $(if ($script:failures) { 1 } else { 0 })
