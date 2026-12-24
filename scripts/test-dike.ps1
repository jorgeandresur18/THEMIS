# Disposable DIKE verification: own project, image tag, credentials and volumes (docs/ATLAS-ENVIRONMENTS.md).
param([switch]$Http, [switch]$Build, [string]$ImageTag = 'test')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$project = 'themis-dike-test-' + [Guid]::NewGuid().ToString('N').Substring(0,8)
$demo = "$project-demo"
$envFile = ".verify/$project.env"
$demoEnvFile = ".verify/$demo.env"
$previousPort = $env:THEMIS_WEB_PORT
$previousPassword = $env:DIKE_TEST_APP_PASSWORD
$previousEvidence = $env:DIKE_TEST_EVIDENCE_PASSWORD
$previousRules = $env:DIKE_TEST_RULES_PASSWORD

Push-Location $root
try {
    if ($ImageTag -cnotmatch '^test[a-z0-9._-]{0,59}$') { throw 'La etiqueta de prueba debe empezar por "test"' }
    foreach ($habitual in '.env.dev', '.env.demo') {
        if ((Test-Path -LiteralPath $habitual) -and
            (Select-String -LiteralPath $habitual -SimpleMatch "THEMIS_IMAGE_TAG=$ImageTag" -Quiet)) {
            throw "La etiqueta $ImageTag pertenece a un entorno habitual"
        }
    }
    if ($Build) {
        docker build -t "themis-api:$ImageTag" apps/api
        if ($LASTEXITCODE) { throw 'Falló la construcción de la imagen API de prueba' }
        docker build -t "themis-web:$ImageTag" apps/web
        if ($LASTEXITCODE) { throw 'Falló la construcción de la imagen web de prueba' }
    }
    foreach ($image in "themis-api:$ImageTag", "themis-web:$ImageTag") {
        docker image inspect $image *> $null
        if ($LASTEXITCODE) { throw "Falta $image; ejecuta con -Build" }
    }
    $head = (docker run --rm --network none "themis-api:$ImageTag" alembic heads) -split '\s+' | Select-Object -First 1
    if ($head -cnotmatch '^[0-9]{4}_[a-z0-9_]+$') { throw 'No se pudo leer la cabeza Alembic de la imagen' }
    New-Item -ItemType Directory -Force .verify | Out-Null
    function Secret { [Guid]::NewGuid().ToString('N') }
    $password = Secret
    @("THEMIS_MODE=dev", "THEMIS_WEB_PORT=13240", "THEMIS_IMAGE_TAG=$ImageTag",
      "THEMIS_SCHEMA_REVISION=$head", "DB_ADMIN_PASSWORD=$(Secret)",
      "DB_APP_PASSWORD=$password", "DB_MIGRATION_PASSWORD=$(Secret)") |
        Out-File -LiteralPath $envFile -Encoding ascii -NoClobber
    @("THEMIS_MODE=demo", "THEMIS_WEB_PORT=13241", "THEMIS_IMAGE_TAG=$ImageTag",
      "THEMIS_SCHEMA_REVISION=$head", "DB_ADMIN_PASSWORD=$(Secret)",
      "DB_APP_PASSWORD=$(Secret)", "DB_MIGRATION_PASSWORD=$(Secret)") |
        Out-File -LiteralPath $demoEnvFile -Encoding ascii -NoClobber
    function Compose {
        docker compose --project-name $project --env-file $envFile @args
        if ($LASTEXITCODE) { throw 'Falló la comprobación local de DIKE' }
    }
    function Migrate([string]$Command, [string]$Revision) {
        Compose run --rm --no-deps -e "THEMIS_AUTHORIZED_MIGRATION=${Command}:$Revision" migrate alembic $Command $Revision
    }

    function Psql([string]$Sql, [string]$Target = $script:project, [string]$Settings = $script:envFile, [string]$Database = 'themis_dev') {
        if ($Target -notmatch '^themis-dike-test-[0-9a-f]{8}(-demo)?$') { throw 'Proyecto no desechable' }
        $Sql | docker compose --project-name $Target --env-file $Settings exec -T db `
            psql -U postgres -d $Database -v ON_ERROR_STOP=1 -qAt
        if ($LASTEXITCODE) { throw 'Falló una consulta de verificación' }
    }
    function Revision { Psql 'SELECT version_num FROM atlas.alembic_version' }
    function PeriodFingerprint {
        $result = Psql "SELECT count(*) || ':' || md5(string_agg(row_to_json(p)::text, ',' ORDER BY case_id,id,revision)) FROM atlas.casework_work_periods p"
        if ($result -notmatch '^[1-9][0-9]*:[0-9a-f]{32}$') { throw 'Faltan períodos sintéticos de regresión' }
        return $result
    }
    function EvidenceFingerprint {
        $result = Psql "SELECT count(*) || ':' || md5(string_agg(row_to_json(a)::text, ',' ORDER BY case_id,scope,id,revision)) FROM atlas.evidence_assertions a"
        if ($result -notmatch '^[1-9][0-9]*:[0-9a-f]{32}$') { throw 'Faltan afirmaciones probatorias sintéticas de regresión' }
        return $result
    }

    # Empty-database cycle, then synthetic legacy data recorded under 0010.
    Compose up -d --wait --wait-timeout 180 db
    Compose run --rm --no-deps migrate alembic upgrade 0010_versioned_rules
    Migrate downgrade 0001_atlas
    Migrate upgrade 0010_versioned_rules
    Compose run --rm --no-deps migrate python -m themis.dike.lifecycle.operator initialize
    Psql (Get-Content -Raw apps/api/tests/fixtures/legacy-0010.sql) | Out-Null
    $evidenceBefore = EvidenceFingerprint
    $periodsBefore = PeriodFingerprint

    # 0011 backfill keeps uncertainty explicit; its rollback restores 0010 byte for byte.
    Migrate upgrade $head
    if ((Psql (Get-Content -Raw apps/api/tests/fixtures/legacy-0011-check.sql)) -ne 't') {
        throw 'El backfill de 0011 no conserva los estados de incertidumbre'
    }
    Migrate downgrade 0010_versioned_rules
    if ((EvidenceFingerprint) -ne $evidenceBefore) { throw 'El rollback de 0011 alteró la evidencia' }
    if ((PeriodFingerprint) -ne $periodsBefore) { throw 'El rollback de 0011 alteró los períodos' }
    Migrate downgrade 0009_affiliation_evidence
    if ((EvidenceFingerprint) -ne $evidenceBefore) { throw 'El rollback de 0010 alteró la evidencia' }
    Migrate downgrade 0008_case_periods
    if ((PeriodFingerprint) -ne $periodsBefore) { throw 'El rollback de 0009 alteró los períodos' }
    Migrate upgrade head
    if ((PeriodFingerprint) -ne $periodsBefore) { throw 'La actualización alteró los períodos' }
    if ((Revision) -ne $head) { throw 'La base de prueba no quedó en la cabeza del código' }
    Write-Output "Migraciones: backfill 0011 verificado y ciclo 0011>0010>0009>0008>$head sin pérdida."

    $env:DIKE_TEST_APP_PASSWORD = $password
    $env:DIKE_TEST_EVIDENCE_PASSWORD = Secret
    $env:DIKE_TEST_RULES_PASSWORD = Secret
    function ProvisionRoles([string]$Target, [string]$Settings, [string]$Database) {
        @"
CREATE ROLE themis_evidence_operator LOGIN PASSWORD '$($env:DIKE_TEST_EVIDENCE_PASSWORD)-operator';
CREATE ROLE themis_evidence_approver LOGIN PASSWORD '$($env:DIKE_TEST_EVIDENCE_PASSWORD)-approver';
CREATE ROLE themis_rules LOGIN PASSWORD '$($env:DIKE_TEST_RULES_PASSWORD)';
"@ | docker compose --project-name $Target --env-file $Settings exec -T db psql -U postgres -d $Database -v ON_ERROR_STOP=1 -q
        if ($LASTEXITCODE) { throw 'Falló la creación de roles desechables' }
        foreach ($grants in 'infra/postgres/evidence-role-grants.sql', 'infra/postgres/rules-role-grants.sql') {
            Get-Content -Raw $grants | docker compose --project-name $Target --env-file $Settings exec -T db `
                psql -U postgres -d $Database -v ON_ERROR_STOP=1 -q
            if ($LASTEXITCODE) { throw "Falló la asignación de $grants" }
        }
    }
    ProvisionRoles $project $envFile 'themis_dev'
    # The whole suite runs from the repository mounted read-only (D-01): several domain B tests
    # read docs/ and packages/contracts/, which the image does not contain. The image provides
    # Python and the locked dependencies; nothing is written into the working tree.
    Compose run --rm --no-deps -e DIKE_TEST_APP_PASSWORD -e DIKE_TEST_EVIDENCE_PASSWORD `
        -e DIKE_TEST_RULES_PASSWORD -e PYTHONPATH=/src/apps/api/src:/src/apps/api/tests `
        -e PYTHONDONTWRITEBYTECODE=1 -v "${root}:/src:ro" -w /src/apps/api migrate `
        pytest -q -p _coverage -p no:cacheprovider

    # With daily-domain data present, rolling back to 0010 must refuse and change nothing.
    $evidenceNow = EvidenceFingerprint
    $ErrorActionPreference = 'Continue'  # this command is expected to fail
    docker compose --project-name $project --env-file $envFile run --rm --no-deps `
        -e "THEMIS_AUTHORIZED_MIGRATION=downgrade:0010_versioned_rules" migrate `
        alembic downgrade 0010_versioned_rules *> $null
    $refused = $LASTEXITCODE -ne 0
    $ErrorActionPreference = 'Stop'
    if (-not $refused -or (Revision) -ne $head -or (EvidenceFingerprint) -ne $evidenceNow) {
        throw 'El rollback con datos diarios no se rechazó de forma conservadora'
    }
    Write-Output 'Rollback a 0010 rechazado con datos del dominio diario; base intacta.'
    if ($Http) {
        $env:THEMIS_WEB_PORT = '13240'
        Compose up --no-build --wait --wait-timeout 180
        $env:THEMIS_WEB_PORT = '13241'
        docker compose --project-name $demo --env-file $demoEnvFile up --no-build --wait --wait-timeout 180
        if ($LASTEXITCODE) { throw 'Falló el perfil demo de pruebas' }
        $ruleSession = docker compose --project-name $project --env-file $envFile exec -T db `
            psql -U postgres -d themis_dev -Atc "SELECT encode(s.token_hash,'hex') FROM atlas.identity_sessions s JOIN atlas.identity_users u ON u.id=s.user_id WHERE u.email LIKE 'rules_admin-%' AND s.revoked_at IS NULL ORDER BY s.created_at DESC LIMIT 1"
        if ($LASTEXITCODE -or $ruleSession -cnotmatch '^[0-9a-f]{64}$') {
            throw 'Falta la sesión sintética de administración de reglas'
        }
        $registerRule = @"
SELECT atlas.rule_register(decode('$ruleSession','hex'),
    convert_to(replace(convert_from(manifest,'UTF8'),'"version":"1.0.0"','"version":"9.0.0"'),'UTF8'))
    IS NOT NULL FROM atlas.evidence_policy_versions WHERE version='1.0.0';
"@
        ProvisionRoles $demo $demoEnvFile 'themis_demo'
        # session_user must be the dedicated login; the application role can no longer call it.
        $accepted = $registerRule | docker compose --project-name $project --env-file $envFile exec -T db `
            psql -U themis_rules -d themis_dev -qAt -v ON_ERROR_STOP=1
        if ($LASTEXITCODE -or $accepted -ne 't') { throw 'Dev no aceptó su sesión de reglas' }
        $rejected = $registerRule | docker compose --project-name $demo --env-file $demoEnvFile exec -T db `
            psql -U themis_rules -d themis_demo -qAt -v ON_ERROR_STOP=1
        if ($LASTEXITCODE -or $rejected -ne 'f') { throw 'Demo aceptó una sesión de reglas ajena' }
        $registerRule = $null
        $ruleSession = $null
        Write-Output 'DIK-08: sesión administrativa y registro aislados entre dev y demo.'
        python -B scripts/check-identity-http.py --dev-project $project --dev-port 13240 `
            --demo-project $demo --demo-port 13241 --dev-env-file $envFile --demo-env-file $demoEnvFile
        if ($LASTEXITCODE) { throw 'Falló el flujo de identidad HTTP' }
    }
}
finally {
    # Cleanup must not stop on Docker warnings written to stderr.
    $ErrorActionPreference = 'Continue'
    $env:DIKE_TEST_APP_PASSWORD = $previousPassword
    $env:DIKE_TEST_EVIDENCE_PASSWORD = $previousEvidence
    $env:DIKE_TEST_RULES_PASSWORD = $previousRules
    if ($Http) {
        $env:THEMIS_WEB_PORT = '13241'
        docker compose --project-name $demo --env-file $demoEnvFile down --volumes
        $env:THEMIS_WEB_PORT = '13240'
    }
    docker compose --project-name $project --env-file $envFile down --volumes
    Remove-Item -LiteralPath $envFile, $demoEnvFile -ErrorAction SilentlyContinue
    $env:THEMIS_WEB_PORT = $previousPort
    Pop-Location
}
