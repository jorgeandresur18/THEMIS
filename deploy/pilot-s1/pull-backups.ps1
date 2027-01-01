# 054: copies the encrypted backups of the pilot (backups/ and backups-r1/) to the owner's computer
# and checks each SHA-256. Only new files are downloaded; nothing is deleted on either side. The
# passphrase never travels with them. Run by a daily Windows task (README section 5) or by hand:
#   powershell -File deploy\pilot-s1\pull-backups.ps1 -Server <user>@<host> -Key <key.pem> -Dest D:\THEMIS-RESPALDOS
param(
    [Parameter(Mandatory)][string]$Server,
    [Parameter(Mandatory)][string]$Key,
    [Parameter(Mandatory)][string]$Dest
)
$ErrorActionPreference = 'Stop'
$log = Join-Path $Dest 'copias.log'
# 056: a failed run exits 1, so the Windows task retries every 30 minutes (the server is off from
# 23:00 to 08:00 Ecuador time; a run missed while the computer was off catches up after 08:00).
$failed = $false
foreach ($folder in 'backups', 'backups-r1') {
    $local = Join-Path $Dest $folder
    New-Item -ItemType Directory -Force $local | Out-Null
    $names = ssh -i $Key -o BatchMode=yes -o ConnectTimeout=20 $Server "ls -1 themis/deploy/pilot-s1/$folder 2>/dev/null"
    if ($LASTEXITCODE -ne 0) { Add-Content $log "$(Get-Date -Format s) $folder servidor no disponible"; $failed = $true; continue }
    foreach ($name in $names | Where-Object { $_ -match '^[A-Za-z0-9.-]+\.gpg$' }) {
        $target = Join-Path $local $name
        if (Test-Path $target) { continue }
        scp -q -i $Key -o BatchMode=yes "${Server}:themis/deploy/pilot-s1/$folder/$name" "${Server}:themis/deploy/pilot-s1/$folder/$name.sha256" "$local\"
        $expected = ((Get-Content "$target.sha256" -Raw).Trim() -split '\s+')[0].ToLower()
        $actual = (Get-FileHash $target -Algorithm SHA256).Hash.ToLower()
        if ($expected -ne $actual) {
            Remove-Item $target, "$target.sha256"
            Add-Content $log "$(Get-Date -Format s) $folder/$name HUELLA DISTINTA: descartado"
            $failed = $true
        } else {
            Add-Content $log "$(Get-Date -Format s) $folder/$name copiado, SHA-256 correcto"
        }
    }
}
if ($failed) { exit 1 }
