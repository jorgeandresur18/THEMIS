# 039 (HERMES): descarga manual de las fuentes oficiales abiertas del observatorio a la custodia.
# Excepción limitada a AGENTS.md §4.6 autorizada en el PROMPT 039: solo los portales oficiales del
# catálogo (research/observatory/hermes_obs/catalog.py). Sin tareas programadas ni servicios de pago.
# Si una fuente falla, continúa con las demás y lo registra en manifests/acquisition-log.jsonl.
#   & .\scripts\observatory\download-sources.ps1 [-Custody D:\H11-CUSTODIA\fuentes-abiertas] [-Source SRI,IESS]
param(
  [string]$Custody = "D:\H11-CUSTODIA\fuentes-abiertas",
  [string[]]$Source = @()
)
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
if (-not [IO.Path]::IsPathRooted($Custody)) { throw "La custodia debe ser una ruta absoluta fuera del repositorio." }
if ((Resolve-Path -LiteralPath (Split-Path $Custody -Parent)).Path.StartsWith($repo.Path)) {
  throw "La custodia no puede estar dentro del repositorio."
}
$pyArgs = @("-B", "-m", "hermes_obs.acquire", "--custody", $Custody)
foreach ($s in $Source) { $pyArgs += @("--source", $s) }
Push-Location (Join-Path $repo "research\observatory")
try { & python @pyArgs; $code = $LASTEXITCODE }
finally { Pop-Location }
if ($code) { Write-Warning "Alguna descarga falló; el resto se conservó. Revise el registro de adquisición." }
