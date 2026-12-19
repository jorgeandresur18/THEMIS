# A-2 evidence layout checks for HER-04 (ADR-0021 §8.2, §8.4, §9; AC-11, AC-26 [A-2]).
# Requires the disposable profile `themis-research-test` running, migrated, provisioned and
# exercised by check_postgres_extended.py (it withdraws one response of SYN-CAMP-x-flags),
# with the RESEARCH_DB_* and RESEARCH_RESTORE_* variables of that profile in the environment.
# DESTRUCTIVE FOR THE DISPOSABLE SOURCE PROFILE ONLY: it removes the source project with its
# volumes (`down -v`) to prove that the journal and the backups survive the loss of the
# PostgreSQL storage. Never touches DEV, DEMO or any domain A volume. Synthetic data only.
# O-1 (HER-05 stage E1): every resource name is a parameter whose default is the HER-04 name.
# Before acting, the script aborts if any evidence volume, hold volume or restore project it
# would create already exists, so it never reinitializes, starts, stops or removes evidence
# of another run. -ResetEvidence no longer exists. The volumes it creates carry the label
# themis.evidence.run=<RunLabel>.
param(
    [string]$Environment = 'SYN-CASA-HER04',
    [string]$Source = 'themis-research-test',
    [string]$LifecycleVolume = 'themis-research-lifecycle-data',
    [string]$BackupVolume = 'themis-research-backup',
    [string]$TargetPrefix = 'themis-research-restore',
    [string]$RunLabel = ('run-' + [guid]::NewGuid().ToString('N').Substring(0, 12))
)
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $root
$env:PYTHONPATH = 'apps/api/src'
$env:RESEARCH_ARCHIVE_MODE = 'synthetic_test'
$py = if (Test-Path 'apps/api/.venv/Scripts/python.exe') { 'apps/api/.venv/Scripts/python.exe' } else { 'python' }
$pg = 'postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'
$envName = $Environment
$otherEnv = "$Environment-X"
$lifecycle = $LifecycleVolume
$backupVolume = $BackupVolume
$hold = "$LifecycleVolume-hold"
$source = $Source
$sourceDb = "$source-research-db-1"
$targetNeg = "$TargetPrefix-a2-neg"
$targetOk = "$TargetPrefix-a2"
$restoreFiles = @('-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.restore.yaml')
$sourceFiles = @('-p', $source, '-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.integration.yaml')
$script:failures = 0

# --- Preflight: names are valid and nothing this run would create already exists -------
$names = @($lifecycle, $backupVolume, $hold, $source, $targetNeg, $targetOk)
if ($names | Where-Object { $_ -notmatch '^themis-research-[a-z0-9-]{1,60}$' }) { 'PREFLIGHT: invalid resource name'; exit 1 }
if ($RunLabel -notmatch '^[a-z0-9][a-z0-9-]{0,39}$' -or $Environment -notmatch '^SYN-[A-Za-z0-9-]{1,40}$') { 'PREFLIGHT: invalid label or environment'; exit 1 }
$taken = @()
foreach ($v in $lifecycle, $backupVolume, $hold) { docker volume inspect $v 2>&1 | Out-Null; if ($LASTEXITCODE -eq 0) { $taken += $v } }
foreach ($p in $targetNeg, $targetOk) {
    if (docker ps -a -q --filter "label=com.docker.compose.project=$p") { $taken += $p }
    if (docker volume ls -q --filter "label=com.docker.compose.project=$p") { $taken += "$p (volumes)" }
}
if ($taken.Count) { "PREFLIGHT: refusing to touch existing resources: $($taken -join ', ')"; exit 1 }
if (-not (docker ps -q --filter "name=^$sourceDb$")) { "PREFLIGHT: source $sourceDb is not running"; exit 1 }
"PREFLIGHT: OK run=$RunLabel environment=$envName source=$source"

function Check([string]$Name, [bool]$Ok, [string]$Detail = '') {
    if (-not $Ok) { $script:failures++ }
    '{0}: {1} {2}' -f $Name, $(if ($Ok) { 'OK' } else { 'FAIL' }), $Detail
}
function Archive([string[]]$Arguments) {
    $out = & $py -B scripts/research/archive.py --environment $script:envOverride --source-project $source `
        --lifecycle-volume $lifecycle --backup-volume $backupVolume @Arguments 2>&1 | ForEach-Object { "$_" }
    return @{ code = $LASTEXITCODE; out = $out }
}
$script:envOverride = $envName
# Test fixture access to a volume (no network, nothing else mounted).
function Vol([string]$Volume, [string]$Script) {
    docker run --rm --network none -v "${Volume}:/v" --entrypoint sh $pg -c $Script 2>$null
}
function Target([string]$Name) {
    $env:COMPOSE_PROJECT_NAME = "$TargetPrefix-$Name"
    docker compose @restoreFiles --profile restore up -d --wait research-restore-db 2>&1 | Out-Null
    Remove-Item Env:COMPOSE_PROJECT_NAME
    return "$TargetPrefix-$Name-research-restore-db-1"
}
function TargetSql([string]$Container, [string]$Sql) {
    $Sql | docker exec -i $Container psql -XAtq -U research_admin -d themis_research_restore
}
function Restore([string]$Name, [string]$Backup, [string]$Head) {
    return Archive @('restore', '--backup', $Backup, '--journal-head', $Head, '--target-project', "$TargetPrefix-$Name")
}
$parity = @'
SELECT 'responses', count(*)::text FROM corpus.responses
UNION ALL SELECT 'C_g', coalesce(sum(value), 0)::text FROM admission.counters WHERE code = 'CNT-06'
UNION ALL SELECT 'counters', md5(string_agg(campaign || coalesce(instrument_version, '~') || code || coalesce(channel, '~') || value, '|' ORDER BY campaign, instrument_version, code, channel)) FROM admission.counters WHERE code <> 'CNT-10'
UNION ALL SELECT 'versions', md5(string_agg(code || fingerprint || lifecycle, '|' ORDER BY code)) FROM instrument.versions
UNION ALL SELECT 'anchors', md5(string_agg(version_code || fingerprint, '|' ORDER BY version_code)) FROM ops.version_anchors
UNION ALL SELECT 'keys', count(*)::text FROM admission.submission_keys
UNION ALL SELECT 'campaigns', md5(string_agg(code || status || coalesce(close_reason, '~'), '|' ORDER BY code)) FROM admission.campaigns
UNION ALL SELECT 'audit', md5(string_agg(action || ':' || n, '|' ORDER BY action)) FROM (SELECT action, count(*) AS n FROM audit.events GROUP BY action) AS a
UNION ALL SELECT 'batches', coalesce(md5(string_agg(campaign || batch_code || encode(file_digest, 'hex') || admitted_rows || '/' || duplicate_rows, '|' ORDER BY campaign, batch_code)), 'none') FROM admission.batches;
'@

try {
    # --- Initialization ---------------------------------------------------------------
    $r = Archive @('init', '--run-label', $RunLabel)
    Check 'E01 evidence volumes and empty journal created' ($r.code -eq 0)
    $r = Archive @('init', '--run-label', $RunLabel)
    Check 'E01 existing evidence is never reinitialized' ($r.code -ne 0)
    $labels = (docker volume inspect $lifecycle $backupVolume --format '{{.Name}}={{json .Labels}}') -join ' '
    Check 'E02 labelled external volumes' ($labels -match "$lifecycle=\{[^}]*themis.purpose.:.journal" -and $labels -match "$backupVolume=\{[^}]*themis.purpose.:.backup") $labels
    Check 'E02 journal present and empty' ((Vol $lifecycle 'wc -c < /v/journal.jsonl') -eq '0')

    # --- Separation from PostgreSQL storage and from domain A -------------------------
    $dbMounts = docker inspect $sourceDb --format '{{range .Mounts}}{{.Name}} {{end}}'
    Check 'E03 research-db mounts neither evidence volume' ($dbMounts -notmatch $lifecycle -and $dbMounts -notmatch $backupVolume) "research-db=$dbMounts"
    $users = @(docker ps -a --filter "volume=$lifecycle" --format '{{.Names}}') + @(docker ps -a --filter "volume=$backupVolume" --format '{{.Names}}')
    Check 'E03 no container keeps an evidence volume mounted' (($users | Where-Object { $_ }).Count -eq 0) ($users -join ',')
    $aVolumes = @(docker volume ls --format '{{.Name}}' | Where-Object { $_ -match '^themis-(dev|demo|dike-test-[0-9a-f]+)_' })
    Check 'E03 evidence volumes are not domain A volumes' (-not ($aVolumes -contains $lifecycle) -and -not ($aVolumes -contains $backupVolume) -and $lifecycle -ne "${source}_research-db-data") "domainA=$($aVolumes -join ',')"

    # --- Backup into research-backup --------------------------------------------------
    $r = Archive @('backup')
    $backup = ($r.out | Select-Object -Last 1)
    Check 'E04 backup written to research-backup' ($r.code -eq 0 -and $backup -match '^SYN-BACKUP-[0-9a-f]{32}$') $backup
    $files = Vol $backupVolume 'ls /v'
    Check 'E04 dump and manifest only in the backup volume' ((($files | Sort-Object) -join ',') -eq "$backup.dump,$backup.manifest.json") ($files -join ',')
    $manifest = (Vol $backupVolume "cat /v/$backup.manifest.json") | ConvertFrom-Json
    Check 'E04 manifest bound to environment and journal boundary' ($manifest.environment -eq $envName -and $manifest.journal_sequence -eq 0 -and $manifest.journal_digest -eq ('0' * 64))
    $digest = (Vol $backupVolume "sha256sum /v/$backup.dump").Split(' ')[0]
    Check 'E04 manifest digest matches the stored dump' ($digest -eq $manifest.dump_digest) $digest

    # --- Synthetic intent after the backup; its head goes to independent custody -------
    $response = (docker exec $sourceDb psql -XAtq -U research_admin -d themis_research_test -c "SELECT encode(sha256(convert_to(response_id,'UTF8')),'hex') FROM corpus.responses WHERE campaign = 'SYN-CAMP-x-flags'").Trim()
    $r = Archive @('inject-test-intent', '--response-digest', $response)
    $head = ($r.out | Select-Object -Last 1).Split(' ')[1]
    Check 'E05 synthetic intent recorded after the backup' ($r.code -eq 0 -and $head -match '^[0-9a-f]{64}$') "custody_head=$head"
    Check 'E05 the journal is not part of the dump' ((Vol $backupVolume "grep -c $head /v/$backup.dump || true") -eq '0')
    $origin = $parity | docker exec -i $sourceDb psql -XAtq -U research_admin -d themis_research_test

    # --- Independent persistence: destroy the PostgreSQL storage ----------------------
    $before = (Vol $lifecycle 'sha256sum /v/journal.jsonl') + ' ' + (Vol $backupVolume 'cat /v/*.manifest.json /v/*.dump | sha256sum')
    docker compose @sourceFiles down -v --remove-orphans 2>&1 | Out-Null
    $gone = -not (docker volume ls --format '{{.Name}}' | Where-Object { $_ -eq "${source}_research-db-data" })
    $after = (Vol $lifecycle 'sha256sum /v/journal.jsonl') + ' ' + (Vol $backupVolume 'cat /v/*.manifest.json /v/*.dump | sha256sum')
    Check 'E06 research-db and its volume removed (down -v)' ($gone -and -not (docker ps -a --format '{{.Names}}' | Where-Object { $_ -eq $sourceDb }))
    Check 'E06 journal and backup survive unchanged' ($before -eq $after -and $before -match '[0-9a-f]{64}')

    # --- Fail closed on loss or inconsistency (target must stay empty) ----------------
    $neg = Target 'a2-neg'
    function Empty { (TargetSql $neg "SELECT to_regnamespace('ops') IS NULL AND NOT EXISTS (SELECT FROM pg_namespace WHERE nspname IN ('instrument','admission','corpus'))") -eq 't' }
    $size = [int](Vol $lifecycle 'wc -c < /v/journal.jsonl')
    $cases = @(
        @{ n = 'F01 custody head mismatch'; head = ('0' * 64) },
        @{ n = 'F02 unknown backup'; backup = ('SYN-BACKUP-' + ('0' * 32)) },
        @{ n = 'F03 malformed backup name'; backup = '../escape' },
        @{ n = 'F04 environment mismatch'; env = 'SYN-OTHER' },
        @{ n = 'F05 corrupted dump'; v = $backupVolume; t = "cp /v/$backup.dump /v/hold && printf X | dd of=/v/$backup.dump bs=1 seek=4096 conv=notrunc"; u = "mv /v/hold /v/$backup.dump" },
        @{ n = 'F06 dump lost'; v = $backupVolume; t = "mv /v/$backup.dump /v/hold"; u = "mv /v/hold /v/$backup.dump" },
        @{ n = 'F07 manifest lost'; v = $backupVolume; t = "mv /v/$backup.manifest.json /v/hold"; u = "mv /v/hold /v/$backup.manifest.json" },
        @{ n = 'F08 manifest altered'; v = $backupVolume; t = "cp /v/$backup.manifest.json /v/hold && sed -i s/$envName/$otherEnv/ /v/$backup.manifest.json"; u = "mv /v/hold /v/$backup.manifest.json" },
        @{ n = 'F09 journal lost'; v = $lifecycle; t = 'mv /v/journal.jsonl /v/hold'; u = 'mv /v/hold /v/journal.jsonl' },
        @{ n = 'F10 journal truncated'; v = $lifecycle; t = "cp /v/journal.jsonl /v/hold && dd if=/v/hold of=/v/journal.jsonl bs=1 count=$($size - 1)"; u = 'mv /v/hold /v/journal.jsonl' },
        @{ n = 'F11 journal altered'; v = $lifecycle; t = 'cp /v/journal.jsonl /v/hold && sed -i s/intent/applied/ /v/journal.jsonl'; u = 'mv /v/hold /v/journal.jsonl' },
        @{ n = 'F12 journal rolled back'; v = $lifecycle; t = 'cp /v/journal.jsonl /v/hold && : > /v/journal.jsonl'; u = 'mv /v/hold /v/journal.jsonl' }
    )
    foreach ($c in $cases) {
        if ($c.v) { Vol $c.v $c.t | Out-Null }
        $script:envOverride = if ($c.env) { $c.env } else { $envName }
        $b = if ($c.backup) { $c.backup } else { $backup }
        $h = if ($c.head) { $c.head } else { $head }
        $r = Restore 'a2-neg' $b $h
        $script:envOverride = $envName
        if ($c.v) { Vol $c.v $c.u | Out-Null }
        $empty = Empty
        Check $c.n ($r.code -ne 0 -and $empty) "exit=$($r.code) target_empty=$empty"
    }
    # F13: loss of the whole journal volume (compose refuses the missing external volume).
    # Only volumes labelled with this run are removed or recreated.
    docker volume create --label "themis.evidence.run=$RunLabel" $hold 2>&1 | Out-Null
    docker run --rm --network none -v "${lifecycle}:/l" -v "${hold}:/h" --entrypoint sh $pg -c 'cp -a /l/. /h/' 2>$null
    # Labels read as JSON: Windows PowerShell 5.1 drops the double quotes of an inline
    # `index .Labels "..."` template when it calls docker (HER-05 CASA, defect D-02).
    $owned = (docker volume inspect $lifecycle --format '{{json .Labels}}' | ConvertFrom-Json).'themis.evidence.run'
    if ($owned -ne $RunLabel) { throw "journal volume not owned by run $RunLabel" }
    docker volume rm $lifecycle 2>&1 | Out-Null
    $r = Restore 'a2-neg' $backup $head
    $empty = Empty
    docker volume create --label themis.domain=research --label themis.purpose=journal --label "themis.evidence.run=$RunLabel" $lifecycle 2>&1 | Out-Null
    docker run --rm --network none -v "${lifecycle}:/l" -v "${hold}:/h" --entrypoint sh $pg -c 'cp -a /h/. /l/' 2>$null
    docker volume rm $hold 2>&1 | Out-Null
    Check 'F13 journal volume lost' ($r.code -ne 0 -and $empty) "exit=$($r.code) target_empty=$empty"
    Check 'F14 intact evidence after the fault cases' ($after -eq ((Vol $lifecycle 'sha256sum /v/journal.jsonl') + ' ' + (Vol $backupVolume 'cat /v/*.manifest.json /v/*.dump | sha256sum')))
    docker stop $neg | Out-Null

    # --- Isolated restore from the approved layout, origin no longer exists -----------
    $tgt = Target 'a2'
    $r = Restore 'a2' $backup $head
    Check 'E07 restore from research-backup with research-lifecycle-data' ($r.code -eq 0) "exit=$($r.code)"
    $restored = $parity | docker exec -i $tgt psql -XAtq -U research_admin -d themis_research_restore
    $withdrawn = TargetSql $tgt "SELECT count(*) FROM corpus.responses WHERE encode(sha256(convert_to(response_id,'UTF8')),'hex') = '$response'"
    $cnt10 = TargetSql $tgt "SELECT coalesce(sum(value),0) FROM admission.counters WHERE code = 'CNT-10'"
    Check 'E08 withdrawn response does not reappear' ($withdrawn -eq '0' -and $cnt10 -eq '1') "present=$withdrawn CNT-10=$cnt10"
    $o = @{}; foreach ($l in $origin) { $k, $v = $l -split '\|', 2; $o[$k] = $v }
    $t = @{}; foreach ($l in $restored) { $k, $v = $l -split '\|', 2; $t[$k] = $v }
    $same = @('C_g', 'counters', 'versions', 'anchors', 'keys', 'campaigns', 'audit', 'batches') | Where-Object { $o[$_] -ne $t[$_] }
    Check 'E08 parity with the destroyed origin' ($same.Count -eq 0 -and [int]$t['responses'] -eq [int]$o['responses'] - 1) "responses $($o['responses'])->$($t['responses']) C_g=$($t['C_g']) differing=$($same -join ',')"
    $ver = TargetSql $tgt "SELECT dump_digest || ' ' || journal_head FROM ops.restore_verification"
    Check 'E08 verification bound to dump and custody head' ($ver -eq "$($manifest.dump_digest) $head") $ver
    $closed = TargetSql $tgt "SELECT count(*) FROM pg_roles r WHERE rolname IN ('research_app','research_operator','research_approver','research_analyst','research_importer') AND has_database_privilege(r.rolname, current_database(), 'CONNECT')"
    $tMounts = docker inspect $tgt --format '{{.HostConfig.NetworkMode}} {{range .Mounts}}{{.Name}} {{end}}'
    Check 'E09 target offline, closed to the application, no evidence mounted' ($closed -eq '0' -and $tMounts -match '^none ' -and $tMounts -notmatch [regex]::Escape($lifecycle) -and $tMounts -notmatch [regex]::Escape($backupVolume)) $tMounts
    $r = Restore 'a2' $backup $head
    Check 'E09 a restored target is never restored again' ($r.code -ne 0 -and (TargetSql $tgt 'SELECT count(*) FROM ops.restore_verification') -eq '1')
    $scan = docker logs $tgt 2>&1 | ForEach-Object { "$_" } | & $py -B scripts/research/scan_logs.py
    Check 'E10 restore target log without forbidden patterns' ($LASTEXITCODE -eq 0) ($scan -join ' ')
    docker stop $tgt | Out-Null
}
catch {
    $script:failures++
    "ERROR: $($_.Exception.Message)"
}
"failures=$script:failures"
if ($script:failures) { exit 1 }
