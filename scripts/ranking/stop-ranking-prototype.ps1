# 038: detiene el Ranking Explorer iniciado con start-ranking-prototype.ps1.
$ErrorActionPreference = "Stop"
$repo = Resolve-Path (Join-Path $PSScriptRoot "..\..")
$pidFile = Join-Path $repo "research\ranking\out\server.pid"
if (-not (Test-Path $pidFile)) { Write-Host "No hay ningún Ranking Explorer registrado."; return }
$id = [int](Get-Content $pidFile)
if (Get-Process -Id $id -ErrorAction SilentlyContinue) {
  & taskkill /PID $id /T /F | Out-Null
  Write-Host "Ranking Explorer detenido (PID $id)."
} else {
  Write-Host "El proceso $id ya no estaba en ejecución."
}
Remove-Item $pidFile
