param([switch]$Http)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$project = 'themis-dike-test-' + [Guid]::NewGuid().ToString('N').Substring(0,8)
$demo = "$project-demo"
$previousPort = $env:THEMIS_WEB_PORT
$previousPassword = $env:DIKE_TEST_APP_PASSWORD
$previousEvidence = $env:DIKE_TEST_EVIDENCE_PASSWORD

Push-Location $root
try {
    $password = Get-Content -LiteralPath .env.dev |
        Where-Object { $_ -like 'DB_APP_PASSWORD=*' } |
        ForEach-Object { $_.Substring('DB_APP_PASSWORD='.Length) }
    if (-not $password) { throw 'Inicializa .env.dev con scripts/init-local.ps1 primero' }
    function Compose {
        docker compose --project-name $project --env-file .env.dev @args
        if ($LASTEXITCODE) { throw 'Falló la comprobación local de DIKE' }
    }

    Compose up -d --wait --wait-timeout 180 db
    Compose run --rm --no-deps migrate alembic upgrade head
    Compose run --rm --no-deps migrate alembic downgrade 0001_atlas
    Compose run --rm --no-deps migrate alembic upgrade head
    Compose run --rm --no-deps migrate alembic current
    Compose run --rm --no-deps migrate python -m themis.dike.lifecycle.operator initialize
    $env:DIKE_TEST_APP_PASSWORD = $password
    $env:DIKE_TEST_EVIDENCE_PASSWORD = [Guid]::NewGuid().ToString('N')
    $operatorPassword = "$($env:DIKE_TEST_EVIDENCE_PASSWORD)-operator"
    $approverPassword = "$($env:DIKE_TEST_EVIDENCE_PASSWORD)-approver"
    @"
CREATE ROLE themis_evidence_operator LOGIN PASSWORD '$operatorPassword';
CREATE ROLE themis_evidence_approver LOGIN PASSWORD '$approverPassword';
"@ | docker compose --project-name $project --env-file .env.dev exec -T db `
        psql -U postgres -d themis_dev -v ON_ERROR_STOP=1
    if ($LASTEXITCODE) { throw 'Falló la creación de roles desechables de evidencia' }
    function GrantEvidence {
        Get-Content -Raw infra/postgres/evidence-role-grants.sql |
            docker compose --project-name $project --env-file .env.dev exec -T db `
                psql -U postgres -d themis_dev -v ON_ERROR_STOP=1
        if ($LASTEXITCODE) { throw 'Falló la asignación de permisos de evidencia' }
    }
    function PeriodFingerprint {
        $result = docker compose --project-name $project --env-file .env.dev exec -T db `
            psql -U postgres -d themis_dev -Atc "SELECT count(*) || ':' || md5(string_agg(row_to_json(p)::text, ',' ORDER BY case_id,id,revision)) FROM atlas.casework_work_periods p"
        if ($LASTEXITCODE -or $result -notmatch '^[1-9][0-9]*:[0-9a-f]{32}$') {
            throw 'Faltan períodos sintéticos de regresión'
        }
        return $result
    }
    GrantEvidence
    Compose run --rm --no-deps -e DIKE_TEST_APP_PASSWORD -e DIKE_TEST_EVIDENCE_PASSWORD migrate pytest -q
    function EvidenceFingerprint {
        $result = docker compose --project-name $project --env-file .env.dev exec -T db `
            psql -U postgres -d themis_dev -Atc "SELECT count(*) || ':' || md5(string_agg(row_to_json(a)::text, ',' ORDER BY case_id,scope,id,revision)) FROM atlas.evidence_assertions a"
        if ($LASTEXITCODE -or $result -notmatch '^[1-9][0-9]*:[0-9a-f]{32}$') {
            throw 'Faltan afirmaciones probatorias sintéticas de regresión'
        }
        return $result
    }
    $evidenceBefore = EvidenceFingerprint
    Compose run --rm --no-deps migrate alembic downgrade 0009_affiliation_evidence
    if ((EvidenceFingerprint) -ne $evidenceBefore) { throw 'El rollback alteró la evidencia previa' }
    Compose run --rm --no-deps migrate alembic upgrade head
    if ((EvidenceFingerprint) -ne $evidenceBefore) { throw 'La actualización alteró la evidencia previa' }
    $before = PeriodFingerprint
    Compose run --rm --no-deps migrate alembic downgrade 0008_case_periods
    if ((PeriodFingerprint) -ne $before) { throw 'El rollback alteró períodos anteriores' }
    Compose run --rm --no-deps migrate alembic upgrade head
    if ((PeriodFingerprint) -ne $before) { throw 'La actualización alteró períodos anteriores' }
    GrantEvidence
    if ($Http) {
        $env:THEMIS_WEB_PORT = '13240'
        Compose up --no-build --wait --wait-timeout 180
        $env:THEMIS_WEB_PORT = '13241'
        docker compose --project-name $demo --env-file .env.demo up --no-build --wait --wait-timeout 180
        if ($LASTEXITCODE) { throw 'Falló el perfil demo de pruebas' }
        $ruleSession = docker compose --project-name $project --env-file .env.dev exec -T db `
            psql -U postgres -d themis_dev -Atc "SELECT encode(s.token_hash,'hex') FROM atlas.identity_sessions s JOIN atlas.identity_users u ON u.id=s.user_id WHERE u.email='rules_admin-861@example.test' AND s.revoked_at IS NULL"
        if ($LASTEXITCODE -or $ruleSession -cnotmatch '^[0-9a-f]{64}$') {
            throw 'Falta la sesión sintética de administración de reglas'
        }
        $registerRule = @"
SET ROLE themis_app;
SELECT atlas.rule_register(decode('$ruleSession','hex'),
    convert_to(replace(convert_from(manifest,'UTF8'),'"version":"1.0.0"','"version":"9.0.0"'),'UTF8'))
    IS NOT NULL FROM atlas.evidence_policy_versions WHERE version='1.0.0';
"@
        $accepted = $registerRule | docker compose --project-name $project --env-file .env.dev exec -T db `
            psql -U postgres -d themis_dev -qAt -v ON_ERROR_STOP=1
        if ($LASTEXITCODE -or $accepted -ne 't') { throw 'Dev no aceptó su sesión de reglas' }
        $rejected = $registerRule | docker compose --project-name $demo --env-file .env.demo exec -T db `
            psql -U postgres -d themis_demo -qAt -v ON_ERROR_STOP=1
        if ($LASTEXITCODE -or $rejected -ne 'f') { throw 'Demo aceptó una sesión de reglas ajena' }
        $registerRule = $null
        $ruleSession = $null
        Write-Output 'DIK-08: sesión administrativa y registro aislados entre dev y demo.'
        python -B scripts/check-identity-http.py --dev-project $project --dev-port 13240 `
            --demo-project $demo --demo-port 13241
        if ($LASTEXITCODE) { throw 'Falló el flujo de identidad HTTP' }
    }
}
finally {
    $env:DIKE_TEST_APP_PASSWORD = $previousPassword
    $env:DIKE_TEST_EVIDENCE_PASSWORD = $previousEvidence
    if ($Http) {
        $env:THEMIS_WEB_PORT = '13241'
        docker compose --project-name $demo --env-file .env.demo down --volumes
        $env:THEMIS_WEB_PORT = '13240'
    }
    docker compose --project-name $project --env-file .env.dev down --volumes
    $env:THEMIS_WEB_PORT = $previousPort
    Pop-Location
}
