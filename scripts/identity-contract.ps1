param([switch]$Check)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$previous = $env:PYTHONPATH
Push-Location $root
try {
    $env:PYTHONPATH = "$root/apps/api/src"
    $lines = & "$root/apps/api/.venv/Scripts/python.exe" -B -m themis.core.export_openapi
    if ($LASTEXITCODE) { throw 'No se pudo exportar OpenAPI' }
    $schema = ($lines -join "`n") + "`n"
    $file = "$root/packages/contracts/openapi.json"
    if ($Check) {
        $stored = [IO.File]::ReadAllText($file).Replace("`r`n", "`n")
        if ($schema -cne $stored) { throw 'OpenAPI versionado desactualizado' }
    } else {
        [IO.Directory]::CreateDirectory((Split-Path -Parent $file)) | Out-Null
        [IO.File]::WriteAllText($file, $schema)
    }
    $flags = if ($Check) { @('--check') } else { @() }
    & "$root/apps/web/node_modules/.bin/openapi-typescript.cmd" `
        $file --output "$root/apps/web/lib/api-types.ts" @flags
    if ($LASTEXITCODE) { throw 'Error verificando tipos TypeScript de OpenAPI' }
}
finally {
    $env:PYTHONPATH = $previous
    Pop-Location
}
