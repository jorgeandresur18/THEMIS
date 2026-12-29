# 039 (HERMES): actualización manual del observatorio: descarga (opcional), validación, importación
# incremental y agregados. Conserva la última versión válida de cada fuente si una falla.
#   & .\scripts\observatory\update-data.ps1 [-SkipDownload] [-Force SCVS,SRI]
param(
  [string]$Custody = "D:\H11-CUSTODIA\fuentes-abiertas",
  [string]$TerritoryDir = "D:\H11-CUSTODIA\servir",
  # Versión del RUC anclada al piloto RC1: solo se lee para registrar diferencias.
  [string]$Release = "D:\H11-CUSTODIA\release-nacional",
  [switch]$SkipDownload,
  [string[]]$Force = @()
)
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
if (-not $SkipDownload) { & (Join-Path $PSScriptRoot "download-sources.ps1") -Custody $Custody }
$pyArgs = @("-B", "-m", "hermes_obs.build", "--custody", $Custody, "--dpa", (Join-Path $TerritoryDir "SYN-CAT-DPA2026.json"))
if ($Release -and (Test-Path (Join-Path $Release "manifest.json"))) { $pyArgs += @("--release", $Release) }
foreach ($s in $Force) { $pyArgs += @("--force", $s) }
Push-Location (Join-Path $repo "research\observatory")
try { & python @pyArgs; if ($LASTEXITCODE) { throw "Alguna fuente no tiene ninguna versión válida." } }
finally { Pop-Location }
Write-Host "Construcción vigente: $(Get-Content (Join-Path $Custody 'procesados\current.json'))"
