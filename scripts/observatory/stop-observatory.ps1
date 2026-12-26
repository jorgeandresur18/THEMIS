# 039: detiene el observatorio iniciado con start-observatory.ps1.
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$pidFile = Join-Path $repo "research\observatory\out\server.pid"
if (-not (Test-Path $pidFile)) { Write-Host "No hay ningún observatorio registrado."; return }
$id = [int](Get-Content $pidFile)
if (Get-Process -Id $id -ErrorAction SilentlyContinue) {
  & taskkill /PID $id /T /F | Out-Null
  Write-Host "Observatorio detenido (PID $id)."
} else {
  Write-Host "El proceso $id ya no estaba en ejecución."
}
Remove-Item $pidFile
