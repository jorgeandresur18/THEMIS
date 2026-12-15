$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot

# Repository Alembic head: the only revision that no other migration names as down_revision.
$revisions = @{}
$parents = @{}
Get-ChildItem -LiteralPath (Join-Path $root 'apps/api/migrations/versions') -Filter '*.py' | ForEach-Object {
    $text = Get-Content -Raw -LiteralPath $_.FullName
    if ($text -match '(?m)^revision = "([^"]+)"') { $revisions[$Matches[1]] = $true }
    if ($text -match '(?m)^down_revision = "([^"]+)"') { $parents[$Matches[1]] = $true }
}
$heads = @($revisions.Keys | Where-Object { -not $parents.ContainsKey($_) })
if ($heads.Count -ne 1) { throw 'No se pudo determinar una única cabeza Alembic' }
$head = $heads[0]

foreach ($mode in @('dev', 'demo')) {
    $file = Join-Path $root ".env.$mode"
    if (Test-Path -LiteralPath $file) {
        # Never rewrite an existing environment: its secrets and declared state are the owner's.
        $keys = Get-Content -LiteralPath $file | ForEach-Object { ($_ -split '=', 2)[0] }
        foreach ($required in 'THEMIS_IMAGE_TAG', 'THEMIS_SCHEMA_REVISION') {
            if ($keys -notcontains $required) {
                Write-Warning ".env.$mode no declara $required; el entorno no arrancará hasta declararlo (docs/ATLAS-ENVIRONMENTS.md)."
            }
        }
        Write-Output "Se conserva .env.$mode"
        continue
    }

    $example = "$file.example"
    $lines = Get-Content -LiteralPath $example | ForEach-Object {
        if ($_ -match '^DB_[A-Z_]+PASSWORD=$') {
            $_ + [Guid]::NewGuid().ToString('N')
        } elseif ($_ -eq 'THEMIS_SCHEMA_REVISION=') {
            $_ + $head
        } else {
            $_
        }
    }
    $lines | Out-File -LiteralPath $file -Encoding ascii -NoClobber
    Write-Output "Creado .env.$mode (revisión declarada $head)"
}
