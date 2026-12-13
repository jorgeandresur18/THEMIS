$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot

foreach ($mode in @('dev', 'demo')) {
    $file = Join-Path $root ".env.$mode"
    if (Test-Path -LiteralPath $file) {
        Write-Output "Se conserva .env.$mode"
        continue
    }

    $example = "$file.example"
    $lines = Get-Content -LiteralPath $example | ForEach-Object {
        if ($_ -match '^DB_[A-Z_]+PASSWORD=$') {
            $_ + [Guid]::NewGuid().ToString('N')
        } else {
            $_
        }
    }
    $lines | Out-File -LiteralPath $file -Encoding ascii -NoClobber
    Write-Output "Creado .env.$mode"
}
