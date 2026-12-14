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
