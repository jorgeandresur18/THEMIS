# Disposable UED verification (HER-09): internal Docker network, own PostgreSQL 17, own
# credentials, no DEV or DEMO, no external network. Source code is mounted from -Source
# (a working copy Docker can mount); the image only provides Python and the dependencies.
param([Parameter(Mandatory)][string]$Source, [string]$ImageTag = 'test')
$ErrorActionPreference = 'Stop'
if ($ImageTag -cnotmatch '^test[a-z0-9._-]{0,59}$') { throw 'La etiqueta de prueba debe empezar por "test"' }
$api = Join-Path (Resolve-Path $Source) 'apps/api'
$roles = Join-Path (Resolve-Path $Source) 'infra/postgres'
if (-not (Test-Path (Join-Path $api 'migrations/versions/0012_ued_directory.py'))) { throw 'Falta 0012 en -Source' }
$project = 'themis-ued-test-' + [Guid]::NewGuid().ToString('N').Substring(0, 8)
$postgres = 'postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'
function Secret { [Guid]::NewGuid().ToString('N') }
$admin = Secret; $app = Secret; $migrator = Secret; $importer = Secret

function Api([string[]]$Env, [string[]]$Command) {
    $flags = @('--rm', '--network', $project, '-v', "${api}:/repo", '-w', '/repo',
        '-e', 'THEMIS_MODE=dev', '-e', 'DB_HOST=db', '-e', 'PYTHONPATH=/repo/src:/repo/tests')
    foreach ($item in $Env) { $flags += @('-e', $item) }
    docker run @flags "themis-api:$ImageTag" @Command | Out-Host
    return $LASTEXITCODE
}
function Psql([string]$Sql) {
    $out = $Sql | docker exec -i "$project-db" psql -U postgres -d themis_dev -v ON_ERROR_STOP=1 -qAt
    if ($LASTEXITCODE) { throw 'Falló una consulta de verificación' }
    return $out
}
function Migrate([string]$Command, [string]$Revision) {
    $code = Api @("DB_PASSWORD=$migrator", "THEMIS_AUTHORIZED_MIGRATION=${Command}:$Revision") @('alembic', $Command, $Revision)
    if ($code) { throw "Falló alembic $Command $Revision" }
}

try {
    docker network create --internal $project | Out-Null
    docker run -d --name "$project-db" --network $project --network-alias db `
        -e "POSTGRES_PASSWORD=$admin" -e POSTGRES_DB=themis_dev -e POSTGRES_USER=postgres `
        -e "THEMIS_APP_PASSWORD=$app" -e "THEMIS_MIGRATION_PASSWORD=$migrator" `
        -v "${roles}/init-roles.sh:/docker-entrypoint-initdb.d/10-themis.sh:ro" $postgres | Out-Null
    $ready = $false
    for ($i = 0; $i -lt 60 -and -not $ready; $i++) {
        docker exec "$project-db" pg_isready -h 127.0.0.1 -U postgres -d themis_dev *> $null
        $ready = $LASTEXITCODE -eq 0
        if (-not $ready) { Start-Sleep -Seconds 2 }
    }
    if (-not $ready) { throw 'La base desechable no arrancó' }
    Start-Sleep -Seconds 2

    # Empty database: install to head, then the 0012 rollback cycle on an empty directory.
    if (Api @("DB_PASSWORD=$migrator") @('alembic', 'upgrade', 'head')) { throw 'Falló la instalación' }
    Migrate 'downgrade' '0011_temporal_attribution'
    if ((Psql "SELECT to_regclass('atlas.ued_claims') IS NULL") -ne 't') { throw '0012 no se deshizo' }
    Migrate 'upgrade' 'head'
    if ((Psql 'SELECT version_num FROM atlas.alembic_version') -ne '0012_ued_directory') { throw 'Cabeza inesperada' }
    Write-Output 'Migraciones: 0011 > 0012 > 0011 > 0012 sobre una base vacía.'

    Psql "CREATE ROLE themis_ued_importer LOGIN PASSWORD '$importer';" | Out-Null
    Get-Content -Raw (Join-Path $roles 'ued-role-grants.sql') |
        docker exec -i "$project-db" psql -U postgres -d themis_dev -v ON_ERROR_STOP=1 -q
    if ($LASTEXITCODE) { throw 'Falló la asignación de privilegios del importador' }

    $code = Api @("UED_TEST_PASSWORD=$importer", "UED_TEST_APP_PASSWORD=$app") `
        @('python', '-B', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', 'tests/test_hermes_ued_store.py')
    if ($code) { throw 'Fallaron las pruebas del almacén UED' }

    # With directory data, the rollback must refuse and change nothing.
    $before = Psql 'SELECT count(*) FROM atlas.ued_claims'
    $ErrorActionPreference = 'Continue'
    $refused = (Api @("DB_PASSWORD=$migrator", 'THEMIS_AUTHORIZED_MIGRATION=downgrade:0011_temporal_attribution') `
        @('alembic', 'downgrade', '0011_temporal_attribution') 2>$null) -ne 0
    $ErrorActionPreference = 'Stop'
    if (-not $refused -or (Psql 'SELECT version_num FROM atlas.alembic_version') -ne '0012_ued_directory' -or
        (Psql 'SELECT count(*) FROM atlas.ued_claims') -ne $before) {
        throw 'La degradación con datos no se rechazó de forma conservadora'
    }
    Write-Output "Degradación con datos rechazada; $before afirmaciones intactas."
}
finally {
    $ErrorActionPreference = 'Continue'
    docker rm -f "$project-db" *> $null
    docker network rm $project *> $null
}
