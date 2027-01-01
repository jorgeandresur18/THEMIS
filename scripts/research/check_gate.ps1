# Startup-gate tamper suite for HER-04 (ADR-0021 AC-21, test 17; AC-10 precision for R0/S0).
# Requires the disposable profile `themis-research-test` running, migrated and provisioned, with
# the RESEARCH_DB_*_PASSWORD variables of that profile in the environment. Each alteration is made
# by the bootstrap superuser as a test fixture (triggers disabled), checked against the gate and
# reverted; the gate must refuse while altered and open again once reverted. Synthetic data only.
# O-1: -Project selects the disposable scientific project (default: the HER-04 name).
param([string]$Project = 'themis-research-test')
$ErrorActionPreference = 'Continue'
if ($Project -notmatch '^themis-research-[a-z0-9-]{1,40}$') { 'invalid project name'; exit 1 }
$Repo = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Repo
$files = @('-p', $Project, '-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.integration.yaml')
$db = "$Project-research-db-1"

function Invoke-Admin([string]$sql) {
    $full = "BEGIN; SET LOCAL session_replication_role = replica; $sql COMMIT;"
    $out = docker exec $db psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d themis_research_test -c $full 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { throw "admin SQL failed: $out" }
}
function Invoke-Gate([string[]]$extra = @()) {
    docker compose @files --profile integration run --rm --no-deps @extra research-gate 2>&1 | Out-Null
    return $LASTEXITCODE
}

$cases = @(
    @{ n = 'T01 anchor fingerprint'; t = "UPDATE ops.version_anchors SET fingerprint = repeat('0',64) WHERE version_code = 'SYN-CAT-v1';"
       r = "UPDATE ops.version_anchors a SET fingerprint = v.fingerprint FROM instrument.versions v WHERE v.code = a.version_code AND a.version_code = 'SYN-CAT-v1';" },
    @{ n = 'T02 coherent payload change'; t = "UPDATE instrument.versions SET canonical_payload = canonical_payload || '\x20'::bytea, fingerprint = encode(sha256(canonical_payload || '\x20'::bytea), 'hex') WHERE code = 'SYN-CONSENT-S0-v0.1'; UPDATE ops.version_anchors a SET fingerprint = v.fingerprint FROM instrument.versions v WHERE v.code = a.version_code AND a.version_code = 'SYN-CONSENT-S0-v0.1';"
       r = "UPDATE instrument.versions SET canonical_payload = substring(canonical_payload FROM 1 FOR octet_length(canonical_payload) - 1), fingerprint = encode(sha256(substring(canonical_payload FROM 1 FOR octet_length(canonical_payload) - 1)), 'hex') WHERE code = 'SYN-CONSENT-S0-v0.1'; UPDATE ops.version_anchors a SET fingerprint = v.fingerprint FROM instrument.versions v WHERE v.code = a.version_code AND a.version_code = 'SYN-CONSENT-S0-v0.1';" },
    @{ n = 'T03 retired v0.1 reactivated'; t = "CREATE TEMP TABLE keep AS SELECT retired_by, retired_at FROM instrument.versions WHERE code = 'SYN-INSTR-S0-v0.1'; UPDATE instrument.versions SET lifecycle = 'approved', retired_by = NULL, retired_at = NULL WHERE code = 'SYN-INSTR-S0-v0.1'; CREATE TABLE ops.tamper_keep AS SELECT * FROM keep;"
       r = "UPDATE instrument.versions v SET lifecycle = 'retired', retired_by = k.retired_by, retired_at = k.retired_at FROM ops.tamper_keep k WHERE v.code = 'SYN-INSTR-S0-v0.1'; DROP TABLE ops.tamper_keep;" },
    @{ n = 'T04 current v0.2 retired'; t = "UPDATE instrument.versions SET lifecycle = 'retired', retired_by = 'research_approver', retired_at = clock_timestamp() WHERE code = 'SYN-INSTR-S0-v0.2';"
       r = "UPDATE instrument.versions SET lifecycle = 'approved', retired_by = NULL, retired_at = NULL WHERE code = 'SYN-INSTR-S0-v0.2';" },
    @{ n = 'T05 consent link removed'; t = "DELETE FROM instrument.version_consents WHERE version_code = 'SYN-INSTR-S0-v0.2';"
       r = "INSERT INTO instrument.version_consents (version_code, consent_code) VALUES ('SYN-INSTR-S0-v0.2', 'SYN-CONSENT-S0-v0.1');" },
    @{ n = 'T06 retired code removed'; t = "DELETE FROM instrument.retired_codes WHERE code = 'receives';"
       r = "INSERT INTO instrument.retired_codes (variable, code, retired_in_version) VALUES ('V14_01', 'receives', 'SYN-INSTR-S0-v0.2');" },
    @{ n = 'T07 extra retired code'; t = "INSERT INTO instrument.retired_codes (variable, code, retired_in_version) VALUES ('V14_01', 'syn_extra', 'SYN-INSTR-S0-v0.2');"
       r = "DELETE FROM instrument.retired_codes WHERE code = 'syn_extra';" },
    @{ n = 'T08 unknown approved version'; t = "INSERT INTO instrument.versions (code, kind, algorithm, canonical_payload, fingerprint, lifecycle, proposed_by, approved_by, approved_at) VALUES ('SYN-DICT-v9.9', 'dictionary', 'SYN-FP-2', '\x7b7d'::bytea, encode(sha256('\x7b7d'::bytea), 'hex'), 'approved', 'research_operator', 'research_approver', clock_timestamp()); INSERT INTO ops.version_anchors (version_code, algorithm, fingerprint) SELECT code, algorithm, fingerprint FROM instrument.versions WHERE code = 'SYN-DICT-v9.9';"
       r = "DELETE FROM ops.version_anchors WHERE version_code = 'SYN-DICT-v9.9'; DELETE FROM instrument.versions WHERE code = 'SYN-DICT-v9.9';" },
    @{ n = 'T09 anchor row missing'; t = "CREATE TABLE ops.tamper_keep AS SELECT * FROM ops.version_anchors WHERE version_code = 'SYN-DICT-v0.2'; DELETE FROM ops.version_anchors WHERE version_code = 'SYN-DICT-v0.2';"
       r = "INSERT INTO ops.version_anchors SELECT * FROM ops.tamper_keep; DROP TABLE ops.tamper_keep;" },
    # 057: r0013_microdata is now the expected head; the previous heads are refused.
    @{ n = 'T10 schema revision'; t = "UPDATE ops.alembic_version SET version_num = 'r9999_unexpected';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10b previous head r0002'; t = "UPDATE ops.alembic_version SET version_num = 'r0002_batch_intake';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10c previous head r0003'; t = "UPDATE ops.alembic_version SET version_num = 'r0003_snapshots';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10d previous head r0004'; t = "UPDATE ops.alembic_version SET version_num = 'r0004_withdrawal';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10e previous head r0005'; t = "UPDATE ops.alembic_version SET version_num = 'r0005_robust_submission';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10f previous head r0006'; t = "UPDATE ops.alembic_version SET version_num = 'r0006_campaign_selector';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10g previous head r0007'; t = "UPDATE ops.alembic_version SET version_num = 'r0007_operator_purge';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10h previous head r0008'; t = "UPDATE ops.alembic_version SET version_num = 'r0008_h11_selector';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10i previous head r0009'; t = "UPDATE ops.alembic_version SET version_num = 'r0009_organisation_ref';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10j previous head r0010'; t = "UPDATE ops.alembic_version SET version_num = 'r0010_dataset_profile';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10k previous head r0011'; t = "UPDATE ops.alembic_version SET version_num = 'r0011_panel_monitor';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T10l previous head r0012'; t = "UPDATE ops.alembic_version SET version_num = 'r0012_panel_distributions';"
       r = "UPDATE ops.alembic_version SET version_num = 'r0013_microdata';" },
    @{ n = 'T13 AC-10 trusted extension (pgcrypto)'; t = "CREATE EXTENSION pgcrypto SCHEMA instrument;"
       r = "DROP EXTENSION pgcrypto;" },
    @{ n = 'T14 AC-10 link extension (dblink)'; t = "CREATE EXTENSION dblink SCHEMA ops;"
       r = "DROP EXTENSION dblink;" }
)

$failures = 0
foreach ($c in $cases) {
    Invoke-Admin $c.t
    $tampered = Invoke-Gate
    Invoke-Admin $c.r
    $restored = Invoke-Gate
    $ok = ($tampered -ne 0) -and ($restored -eq 0)
    if (-not $ok) { $failures++ }
    "{0}: tampered_exit={1} restored_exit={2} {3}" -f $c.n, $tampered, $restored, $(if ($ok) { 'OK' } else { 'FAIL' })
}

# T11 external pinned manifest altered (temporary copy outside the repository)
$alt = Join-Path ([IO.Path]::GetTempPath()) "syn-anchors-altered-$PID.json"
$json = Get-Content -Raw "$Repo\docs\HERMES-RESEARCH-ANCHORS.json"
$json.Replace('5963f3be1bd44149', '5963f3be1bd44148') | Set-Content -NoNewline -Encoding ascii $alt
$tampered = Invoke-Gate @('-v', "${alt}:/research/anchors.json:ro")
Remove-Item -LiteralPath $alt
$restored = Invoke-Gate
$ok = ($tampered -ne 0) -and ($restored -eq 0)
if (-not $ok) { $failures++ }
"T11 external manifest altered: tampered_exit={0} restored_exit={1} {2}" -f $tampered, $restored, $(if ($ok) { 'OK' } else { 'FAIL' })

# T12 dependency chain: with an altered anchor, storage-ready (with deps) must not run
Invoke-Admin $cases[0].t
docker compose @files --profile integration run --rm research-storage-ready 2>&1 | Out-Null
$chain = $LASTEXITCODE
Invoke-Admin $cases[0].r
$ok = $chain -ne 0
if (-not $ok) { $failures++ }
"T12 chain gate->storage-ready with altered anchor: exit={0} {1}" -f $chain, $(if ($ok) { 'OK' } else { 'FAIL' })

# T15 AC-10 residual risk: research_owner (through research_migrator) can create a trusted
# extension; the gate must detect it at the next startup.
$owner = docker exec -e "PGPASSWORD=$env:RESEARCH_DB_MIGRATOR_PASSWORD" $db psql -XAtq -v ON_ERROR_STOP=1 -h 127.0.0.1 -U research_migrator -d themis_research_test -c "SET ROLE research_owner; CREATE EXTENSION pgcrypto SCHEMA instrument;" 2>&1
$created = $LASTEXITCODE -eq 0
$tampered = Invoke-Gate
Invoke-Admin "DROP EXTENSION IF EXISTS pgcrypto;"
$restored = Invoke-Gate
$ok = $created -and ($tampered -ne 0) -and ($restored -eq 0)
if (-not $ok) { $failures++ }
"T15 AC-10 extension created by research_owner: created={0} tampered_exit={1} restored_exit={2} {3}" -f $created, $tampered, $restored, $(if ($ok) { 'OK' } else { 'FAIL' })

$final = Invoke-Gate
if ($final -ne 0) { $failures++ }
"final gate: $final"
"failures=$failures"
if ($failures) { exit 1 }
