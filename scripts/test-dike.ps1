param([switch]$Http)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$project = 'themis-dike-test-' + [Guid]::NewGuid().ToString('N').Substring(0,8)
$demo = "$project-demo"
$previousPort = $env:THEMIS_WEB_PORT
$previousPassword = $env:DIKE_TEST_APP_PASSWORD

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
    Compose run --rm --no-deps -e DIKE_TEST_APP_PASSWORD migrate pytest -q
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
    if ($Http) {
        $env:THEMIS_WEB_PORT = '13241'
        docker compose --project-name $demo --env-file .env.demo down --volumes
        $env:THEMIS_WEB_PORT = '13240'
    }
    docker compose --project-name $project --env-file .env.dev down --volumes
    $env:THEMIS_WEB_PORT = $previousPort
    Pop-Location
}
