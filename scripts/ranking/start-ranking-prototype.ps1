# 038: inicia el Ranking Explorer experimental (datos SIMULADOS) solo en 127.0.0.1, en un puerto
# distinto del piloto. No usa Docker, la API científica ni la base de RC1.
#   & .\scripts\ranking\start-ranking-prototype.ps1 [-Port 13251] [-TerritoryDir D:\H11-CUSTODIA\servir] [-Rebuild]
# Detener: & .\scripts\ranking\stop-ranking-prototype.ps1
param(
  [int]$Port = 13251,
  # Carpeta de custodia con SYN-MAP-DPA2026.json y SYN-CAT-DPA2026.json (fuera del repositorio).
  [string]$TerritoryDir = "D:\H11-CUSTODIA\servir",
  [switch]$Rebuild
)
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$web = Join-Path $repo "apps\web"
$out = Join-Path $repo "research\ranking\out"
$pidFile = Join-Path $out "server.pid"
New-Item -ItemType Directory -Force $out | Out-Null

if (Get-NetTCPConnection -State Listen -LocalPort $Port -ErrorAction SilentlyContinue) {
  throw "El puerto $Port ya está en uso. Use -Port o detenga el proceso anterior."
}

# 1. Conjunto ficticio con el motor de research/ranking (biblioteca estándar).
$dpa = Join-Path $TerritoryDir "SYN-CAT-DPA2026.json"
$exportArgs = @("-B", "-m", "ranking_proto.export", "--out", (Join-Path $out "SYN-RANK-0.1.json"))
if ($TerritoryDir -and (Test-Path $dpa)) { $exportArgs += @("--dpa", $dpa) } else { $TerritoryDir = "" }
Push-Location (Join-Path $repo "research\ranking")
try { & python @exportArgs; if ($LASTEXITCODE) { throw "Falló la generación del conjunto simulado." } }
finally { Pop-Location }

# 2. Compilación de la web (solo si falta o se pide).
$env:NEXT_TELEMETRY_DISABLED = "1"
if ($Rebuild -or -not (Test-Path (Join-Path $web ".next\BUILD_ID"))) {
  Push-Location $web
  try { & npx next build; if ($LASTEXITCODE) { throw "Falló la compilación." } }
  finally { Pop-Location }
}

# 3. Servidor local en segundo plano.
$env:THEMIS_WEB_PORT = "$Port"
$env:THEMIS_RANKING_TERRITORY_DIR = $TerritoryDir
$next = Join-Path $web "node_modules\next\dist\bin\next"
$proc = Start-Process -FilePath "node" -ArgumentList @("`"$next`"", "start", "--hostname", "127.0.0.1", "--port", "$Port") `
  -WorkingDirectory $web -WindowStyle Hidden -PassThru `
  -RedirectStandardOutput (Join-Path $out "server.log") -RedirectStandardError (Join-Path $out "server.err.log")
Set-Content -Path $pidFile -Value $proc.Id -Encoding ascii

$url = "http://127.0.0.1:$Port/ranking-prototype"
for ($i = 0; $i -lt 60; $i++) {
  Start-Sleep -Milliseconds 500
  try { if ((Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 5).StatusCode -eq 200) { break } } catch { }
}
Write-Host "Ranking Explorer: $url (PID $($proc.Id))"
if (-not $TerritoryDir) { Write-Host "Sin carpeta de custodia: el mapa no se mostrará." }
