# HER-06 end-to-end check of the channel A form on PostgreSQL 17.12 (R0/S0, synthetic only).
#   -Phase Up      build derived test images offline, start a disposable scientific project
#                  (themis-research-her06-<hex>) and a disposable domain A project
#                  (themis-her06-a-<hex>) on port 13250, open a synthetic campaign and run the
#                  HTTP checks through the web proxy, including a database outage and a retry
#                  with the same K02. Leaves both stacks running for the browser walkthrough.
#   -Phase Finish  pause the campaign and check refusal, AC-17/test 9, counters and AC-18.
#   -Phase Down    remove only the two projects created by Up, with their volumes.
# Never touches DEV, DEMO or earlier evidence (O-1). Secrets live in .verify/ (git-ignored).
# HER-10b: -Variant S1 serves SYN-INSTR-S1-v0.1 with the selector snapshot SYN-UED-SEL-1.0.0
# and adds the s1 HTTP checks. -Tag names the derived images, so earlier evidence tags are kept
# (E2-H03, HER-10b); Finish and Down read the tag of the Up run from its environment file.
param([ValidateSet('Up', 'Finish', 'Down')][string]$Phase = 'Up', [int]$Port = 13250,
      [ValidateSet('S0', 'S1', 'H11')][string]$Variant = 'S0', [ValidatePattern('^test[a-z0-9]+$')][string]$Tag = 'testher06',
      # ADR-0030 (028): -Variant H11 pins the H11 snapshot of real organisations (custody folder
      # outside the repository, read-only) in the S1 campaign. Responses stay synthetic.
      [string]$H11Dir = 'D:\H11-CUSTODIA\servir', [ValidatePattern('^[A-Z0-9][A-Z0-9.-]{1,31}$')][string]$H11Act = 'H11-CAMP-045')
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$state = Join-Path $root '.verify/her06-state.json'
$tag = $Tag
$script:failures = 0

function Check([string]$Name, [bool]$Ok, [string]$Detail = '') {
    if (-not $Ok) { $script:failures++ }
    '{0}: {1} {2}' -f $Name, $(if ($Ok) { 'OK' } else { 'FAIL' }), $Detail
}
function Secret { [Guid]::NewGuid().ToString('N') }
function Need([string]$What) { if ($LASTEXITCODE) { throw "Falló: $What" } }

Push-Location $root
try {
    if ($Phase -eq 'Up') {
        if (Test-Path $state) { throw 'Ya hay una ejecución HER-06 activa; usa -Phase Down primero' }
        foreach ($habitual in '.env.dev', '.env.demo') {
            if ((Test-Path $habitual) -and (Select-String -LiteralPath $habitual -SimpleMatch "THEMIS_IMAGE_TAG=$tag" -Quiet)) {
                throw "La etiqueta $tag pertenece a un entorno habitual"
            }
        }
        $hex = (Secret).Substring(0, 8)
        $s = [ordered]@{
            research = "themis-research-her06-$hex"; domainA = "themis-her06-a-$hex"
            campaign = "SYN-CAMP-her06-$hex"; port = $Port; variant = $Variant
        }
        # 029 (ADR-0031): -Variant H11 serves S1 v0.2 (DPA 2026 catalogue and organisation reference).
        # 030: S1 v0.3 (RC1), which keeps both and adds occupation, V06a provenance and benefits.
        $instrument = switch ($Variant) { 'S1' { 'SYN-INSTR-S1-v0.1' } 'H11' { 'SYN-INSTR-S1-v0.4' } default { 'SYN-INSTR-S0-v0.2' } }
        $selector = switch ($Variant) { 'S1' { 'SYN-UED-SEL-1.0.0' } 'H11' { 'H11-UED-SEL-1.0.0' } default { '' } }
        $h11Env = @()
        if ($Variant -eq 'H11') {
            if (-not (Test-Path -LiteralPath (Join-Path $H11Dir "$selector.json"))) { throw 'Falta la instantánea H11 en la carpeta de custodia' }
            if ((Resolve-Path -LiteralPath $H11Dir).Path.StartsWith($root)) { throw 'La carpeta H11 no puede estar en el repositorio' }
            if (-not (Test-Path -LiteralPath (Join-Path $H11Dir 'SYN-CAT-DPA2026.json'))) { throw 'Falta el catálogo DPA 2026 en la carpeta de custodia' }
            # 030: S1 v0.3 also needs the CIUO 08 catalogue and the pixel map (the map may be missing).
            if (-not (Test-Path -LiteralPath (Join-Path $H11Dir 'SYN-CAT-CIUO08.json'))) { throw 'Falta el catálogo CIUO 08 en la carpeta de custodia' }
            $h11Env = @("THEMIS_H11_ACT=$H11Act", "THEMIS_H11_SERVE_DIR=$H11Dir")
        }
        # 029: independent key of the organisation reference and the api's custody folder (H11 only).
        $orgEnv = if ($Variant -eq 'H11') { @("RESEARCH_FORM_ORG_KEY=$(Secret)$(Secret)", 'RESEARCH_FORM_CATALOG_DIR=/h11') } else { @() }
        New-Item -ItemType Directory -Force .verify | Out-Null
        $s | ConvertTo-Json | Set-Content -LiteralPath $state -Encoding ascii
        $rEnv = ".verify/$($s.research).env"; $aEnv = ".verify/$($s.domainA).env"

        # Derived images: dependencies come from the existing test images (same lockfiles);
        # only the source is copied and the web build runs without network.
        "FROM themis-api:test`nUSER root`nCOPY --chown=themis:themis src /app/src`nCOPY --chown=themis:themis tests /app/tests`nCOPY --chown=themis:themis migrations /app/migrations`nCOPY --chown=themis:themis alembic.ini /app/alembic.ini`nUSER themis" |
            docker build -q -t "themis-api:$tag" -f - apps/api; Need 'imagen API derivada'
        "FROM themis-web:test`nCOPY --chown=node:node . .`nRUN --network=none npm run build" |
            docker build -q -t "themis-web:$tag" -f - apps/web; Need 'imagen web derivada (sin red)'
        $head = (docker run --rm --network none "themis-api:$tag" alembic heads) -split '\s+' | Select-Object -First 1
        if ($head -cnotmatch '^[0-9]{4}_[a-z0-9_]+$') { throw 'No se pudo leer la cabeza Alembic' }

        $roles = 'ADMIN', 'MIGRATOR', 'APP', 'OPERATOR', 'APPROVER', 'ANALYST', 'BACKUP', 'IMPORTER'
        $r = @{}; foreach ($role in $roles) { $r[$role] = Secret }
        ($roles | ForEach-Object { "RESEARCH_DB_${_}_PASSWORD=$($r[$_])" }) + "RESEARCH_FORM_CAMPAIGN=$($s.campaign)" +
            "RESEARCH_FORM_INSTRUMENT=$instrument" + "RESEARCH_FORM_SELECTOR=$selector" + $h11Env |
            Out-File -LiteralPath $rEnv -Encoding ascii -NoClobber
        @("THEMIS_MODE=dev", "THEMIS_WEB_PORT=$Port", "THEMIS_IMAGE_TAG=$tag", "THEMIS_SCHEMA_REVISION=$head",
          "DB_ADMIN_PASSWORD=$(Secret)", "DB_APP_PASSWORD=$(Secret)", "DB_MIGRATION_PASSWORD=$(Secret)",
          "RESEARCH_DB_APP_PASSWORD=$($r['APP'])", "RESEARCH_FORM_CAMPAIGN=$($s.campaign)",
          # ADR-0027 D27-03: disposable derivation secret, 64 hexadecimal digits.
          "RESEARCH_FORM_CODE_SECRET=$(Secret)$(Secret)",
          "RESEARCH_FORM_INSTRUMENT=$instrument",
          "RESEARCH_NETWORK=$($s.research)_research-backend") + $h11Env + $orgEnv |
            Out-File -LiteralPath $aEnv -Encoding ascii -NoClobber
        $r = $null

        $R = @('compose', '-p', $s.research, '--env-file', $rEnv, '-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.integration.yaml')
        docker @R up -d --wait --wait-timeout 180 research-db; Need 'research-db'
        docker @R --profile migration run --rm research-migrate; Need 'migración científica'
        docker @R --profile provision run --rm research-provision; Need 'aprovisionamiento'
        $RC = if ($Variant -eq 'H11') { $R + @('-f', 'scripts/research/compose.h11-campaign.yaml') } else { $R }
        docker @RC --profile form run --rm research-form-campaign; Need 'apertura de la campaña sintética'

        $A = @('compose', '-p', $s.domainA, '--env-file', $aEnv, '-f', 'compose.yaml', '-f', 'scripts/research/compose.form.yaml')
        if ($Variant -eq 'H11') { $A += @('-f', 'scripts/research/compose.h11-web.yaml') }
        docker @A up -d --wait --wait-timeout 180 db; Need 'base del dominio A'
        docker @A run --rm --no-deps migrate alembic upgrade head; Need 'migración del dominio A desechable'
        docker @A run --rm --no-deps migrate python -m themis.dike.lifecycle.operator initialize; Need 'diario del dominio A'
        docker @A up -d --no-build --wait --wait-timeout 240; Need 'pila del dominio A con el formulario'

        $I = @('--instrument', $instrument)
        python -B scripts/research/check_form_http.py main --port $Port @I
        Check 'HTTP main' ($LASTEXITCODE -eq 0)
        if ($Variant -eq 'H11') { $I += @('--selector', $selector, '--selector-dir', $H11Dir) }
        if ($Variant -ne 'S0') {
            python -B scripts/research/check_form_http.py s1 --port $Port @I
            Check 'HTTP S1 selector' ($LASTEXITCODE -eq 0)
        }
        $keyFile = ".verify/$($s.research).k02"
        docker stop "$($s.research)-research-db-1" | Out-Null
        python -B scripts/research/check_form_http.py outage --port $Port --key-file $keyFile @I
        Check 'HTTP outage' ($LASTEXITCODE -eq 0)
        docker start "$($s.research)-research-db-1" | Out-Null
        docker @R up -d --wait --wait-timeout 120 research-db | Out-Null
        python -B scripts/research/check_form_http.py retry --port $Port --key-file $keyFile @I
        Check 'HTTP retry after outage' ($LASTEXITCODE -eq 0)
        Remove-Item -LiteralPath $keyFile -ErrorAction SilentlyContinue
        "Formulario: http://127.0.0.1:$Port/research (pilas en ejecución para el recorrido)"
    }
    else {
        if (-not (Test-Path $state)) { throw 'No hay ejecución HER-06 activa' }
        $s = Get-Content -Raw $state | ConvertFrom-Json
        if ($s.research -notmatch '^themis-research-her06-[0-9a-f]{8}$' -or $s.domainA -notmatch '^themis-her06-a-[0-9a-f]{8}$') {
            throw 'Estado no desechable'
        }
        $rEnv = ".verify/$($s.research).env"; $aEnv = ".verify/$($s.domainA).env"
        $R = @('compose', '-p', $s.research, '--env-file', $rEnv, '-f', 'scripts/research/compose.yaml', '-f', 'scripts/research/compose.integration.yaml')
        $A = @('compose', '-p', $s.domainA, '--env-file', $aEnv, '-f', 'compose.yaml', '-f', 'scripts/research/compose.form.yaml')
        if ($s.variant -eq 'H11') { $A += @('-f', 'scripts/research/compose.h11-web.yaml') }
        $db = "$($s.research)-research-db-1"
        function Admin([string]$Sql) {
            docker exec $db psql -XAtq -v ON_ERROR_STOP=1 -U research_admin -d themis_research_test -c $Sql
        }
    }

    if ($Phase -eq 'Finish') {
        # Counters and corpus before pausing (read with the bootstrap role, fixture only).
        $where = "campaign = '$($s.campaign)'"
        'Contadores:'; Admin "SELECT code || coalesce('/' || channel, '') || '=' || value FROM admission.counters WHERE $where ORDER BY code, channel"
        $rows = Admin "SELECT count(*) FROM corpus.responses WHERE $where"
        $keys = Admin "SELECT count(*) FROM admission.submission_keys WHERE $where"
        "Filas admitidas: $rows; claves K02 (solo sha256): $keys"
        Check 'K02 stored only as 32-byte digests' ((Admin "SELECT bool_and(octet_length(digest) = 32) FROM admission.submission_keys WHERE $where") -eq 't')
        if ($s.variant -eq 'H11') {
            # 029 (ADR-0031): counts only; the reference never appears in this output.
            $refs = Admin "SELECT count(organisation_ref) FROM corpus.responses WHERE $where"
            "Referencias empresariales: $refs"
            Check 'organisation references only with the selected route, keyed shape' ([int]$refs -gt 0 -and (Admin "SELECT count(*) FROM corpus.responses WHERE $where AND organisation_ref IS NOT NULL AND (organisation_ref !~ '^ORG-[0-9a-f]{32}$' OR answers->>'P18' <> 'derived')") -eq '0')
            Check 'no RUC-like value in answers or references' ((Admin "SELECT count(*) FROM corpus.responses WHERE $where AND (answers::text ~ '[0-9]{13}' OR organisation_ref ~ '[0-9]{13}')") -eq '0')
            # Only the roles that already read the whole corpus (bootstrap superuser, the owner and its migrator member, research_backup via pg_read_all_data) reach it; no application or analysis role does.
            Check 'no application or analysis role may read the reference' ((Admin "SELECT count(*) FROM pg_roles r WHERE r.rolname IN ('research_app', 'research_analyst', 'research_operator', 'research_approver', 'research_importer') AND has_column_privilege(r.oid, 'corpus.responses', 'organisation_ref', 'SELECT')") -eq '0')
            Check 'snapshots copy answers only (no reference column)' ((Admin "SELECT count(*) FROM information_schema.columns WHERE table_schema = 'snapshot' AND column_name = 'organisation_ref'") -eq '0')
        }

        $operator = (Select-String -LiteralPath $rEnv -Pattern '^RESEARCH_DB_OPERATOR_PASSWORD=(.+)$').Matches[0].Groups[1].Value
        docker exec -e "PGPASSWORD=$operator" $db psql -XAtq -v ON_ERROR_STOP=1 -h 127.0.0.1 -U research_operator `
            -d themis_research_test -c "SELECT admission.pause_campaign('$($s.campaign)', 'pause')" | Out-Null
        $operator = $null
        Check 'campaign paused by research_operator' ($LASTEXITCODE -eq 0)
        $instrument = switch ($s.variant) { 'S1' { 'SYN-INSTR-S1-v0.1' } 'H11' { 'SYN-INSTR-S1-v0.4' } default { 'SYN-INSTR-S0-v0.2' } }
        python -B scripts/research/check_form_http.py closed --port $s.port --instrument $instrument
        Check 'HTTP paused campaign' ($LASTEXITCODE -eq 0)

        # AC-17 and negative test 9: names only, never values.
        $apiEnv = docker inspect "$($s.domainA)-api-1" --format '{{range .Config.Env}}{{println .}}{{end}}' |
            Where-Object { $_ } | ForEach-Object { ($_ -split '=', 2)[0] }
        $webEnv = docker inspect "$($s.domainA)-web-1" --format '{{range .Config.Env}}{{println .}}{{end}}' |
            Where-Object { $_ } | ForEach-Object { ($_ -split '=', 2)[0] }
        $apiResearch = @($apiEnv | Where-Object { $_ -like 'RESEARCH_*' } | Sort-Object)
        # SC-06 (024-F.28): research_app, the campaign, the code secret (AC27-09), the variant and the mode.
        # 029 (ADR-0031): with H11 also the organisation key and the read-only custody folder.
        $expected = if ($s.variant -eq 'H11') { 'RESEARCH_DB_APP_PASSWORD,RESEARCH_FORM_CAMPAIGN,RESEARCH_FORM_CATALOG_DIR,RESEARCH_FORM_CODE_SECRET,RESEARCH_FORM_INSTRUMENT,RESEARCH_FORM_MODE,RESEARCH_FORM_ORG_KEY' } else { 'RESEARCH_DB_APP_PASSWORD,RESEARCH_FORM_CAMPAIGN,RESEARCH_FORM_CODE_SECRET,RESEARCH_FORM_INSTRUMENT,RESEARCH_FORM_MODE' }
        Check 'AC-17 api holds only research_app, the code secret and the variant (AC27-09)' (($apiResearch -join ',') -eq $expected) ($apiResearch -join ',')
        Check 'AC-17 web holds no RESEARCH_*' (@($webEnv | Where-Object { $_ -like 'RESEARCH_*' }).Count -eq 0)
        $webNets = docker inspect "$($s.domainA)-web-1" --format '{{range $k, $v := .NetworkSettings.Networks}}{{println $k}}{{end}}' | Where-Object { $_ }
        Check 'web is not on the scientific network' (-not ($webNets -contains "$($s.research)_research-backend"))
        foreach ($extra in 'RESEARCH_DB_MIGRATOR_PASSWORD', 'RESEARCH_DB_OPERATOR_PASSWORD', 'RESEARCH_DB_ADMIN_PASSWORD') {
            docker @A run --rm --no-deps -e "$extra=x" api python -c 'import os;from themis.research.admission.settings import FormSettings as F;F.load(os.environ)' 2>&1 | Out-Null
            Check "test 9: api refuses the form with $extra" ($LASTEXITCODE -ne 0)
        }

        # AC-18: application, proxy and cluster logs carry no keys, codes, answers or values.
        foreach ($container in "$($s.domainA)-api-1", "$($s.domainA)-web-1", $db) {
            $out = docker logs $container 2>&1 | ForEach-Object { "$_" } | python -B scripts/research/scan_logs.py
            Check "AC-18 $container" ($LASTEXITCODE -eq 0) (($out | Select-Object -First 3) -join '; ')
        }
        # AC27-01: no line per scientific request in the API log (aggregated windows only).
        $perRequest = @(docker logs "$($s.domainA)-api-1" 2>&1 | ForEach-Object { "$_" } | Where-Object { $_ -match '/v1/research' })
        Check 'AC27-01 no per-request research line in the api log' ($perRequest.Count -eq 0) "lines=$($perRequest.Count)"
    }

    if ($Phase -eq 'Down') {
        docker @A down --volumes --remove-orphans
        docker @R --profile migration --profile provision --profile form down --volumes --remove-orphans
        Remove-Item -LiteralPath $rEnv, $aEnv, $state -ErrorAction SilentlyContinue
        "Proyectos $($s.research) y $($s.domainA) retirados."
    }
}
finally {
    Pop-Location
}
"failures=$script:failures"
if ($script:failures) { exit 1 }
