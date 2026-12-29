# 039 (HERMES): inicia el observatorio laboral experimental solo en 127.0.0.1, en un puerto propio
# (13252), separado del piloto RC1: sin Docker, sin la API científica, sin la base de RC1 y sin sus
# secretos. Lee la construcción vigente de <custodia>\procesados (fuera del repositorio).
#   & .\scripts\observatory\start-observatory.ps1 [-Port 13252] [-Rebuild]
# Detener: & .\scripts\observatory\stop-observatory.ps1
param(
  [int]$Port = 13252,
  [string]$Custody = "D:\H11-CUSTODIA\fuentes-abiertas",
  # Carpeta con SYN-MAP-DPA2026.json y SYN-CAT-DPA2026.json (solo lectura, huella anclada).
  [string]$TerritoryDir = "D:\H11-CUSTODIA\servir",
  [switch]$Rebuild
)
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$web = Join-Path $repo "apps\web"
$out = Join-Path $repo "research\observatory\out"
$pidFile = Join-Path $out "server.pid"
$data = Join-Path $Custody "procesados"
New-Item -ItemType Directory -Force $out | Out-Null

if (-not (Test-Path (Join-Path $data "current.json"))) {
  throw "No hay construcción de datos. Ejecute antes scripts\observatory\update-data.ps1."
}
if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) {
  throw "El puerto $Port ya está en uso. Use -Port o detenga el proceso anterior."
}

$env:NEXT_TELEMETRY_DISABLED = "1"
if ($Rebuild -or -not (Test-Path (Join-Path $web ".next\BUILD_ID"))) {
  Push-Location $web
  try { & npx next build; if ($LASTEXITCODE) { throw "Falló la compilación." } }
  finally { Pop-Location }
}

# Solo las variables del observatorio: ninguna del piloto (perfil público, API, actas H11).
$env:THEMIS_WEB_PORT = "$Port"  # el proxy de la web solo acepta 127.0.0.1 o localhost con este puerto
$env:THEMIS_OBSERVATORY_DATA_DIR = $data
$env:THEMIS_OBSERVATORY_TERRITORY_DIR = $TerritoryDir
$next = Join-Path $web "node_modules\next\dist\bin\next"
$proc = Start-Process -FilePath "node" -ArgumentList @("--max-old-space-size=4096", "`"$next`"", "start", "--hostname", "127.0.0.1", "--port", "$Port") `
  -WorkingDirectory $web -WindowStyle Hidden -PassThru `
  -RedirectStandardOutput (Join-Path $out "server.log") -RedirectStandardError (Join-Path $out "server.err.log")
Set-Content -Path $pidFile -Value $proc.Id -Encoding ascii

$url = "http://127.0.0.1:$Port/observatory"
for ($i = 0; $i -lt 60; $i++) {
  Start-Sleep -Milliseconds 500
  try { if ((Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 5).StatusCode -eq 200) { break } } catch { }
}
# Precarga del índice de organizaciones en la memoria del servidor (la primera búsqueda tarda).
try { Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$Port/observatory/companies" -TimeoutSec 180 | Out-Null } catch { }
Write-Host "Observatorio laboral: $url (PID $($proc.Id))"
