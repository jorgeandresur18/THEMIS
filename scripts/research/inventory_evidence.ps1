# Read-only inventory of existing scientific evidence (HER-05, O-1, criterion H5-17).
# Lists every Docker volume and container whose name starts with `themis-research-`, except
# those under -ExcludePrefix (the resources of the run being verified). For each volume it
# records its labels and a digest of its content, computed from a throwaway container that
# mounts the volume read-only without network. It never starts, stops, creates or removes
# evidence. Run it before and after a reproduction and compare the two outputs (-Compare).
# Synthetic data only; never touches DEV, DEMO or domain A volumes.
param(
    [Parameter(Mandatory = $true)][string]$Output,
    [string[]]$ExcludePrefix = @(),
    [string]$Compare
)
$ErrorActionPreference = 'Stop'
$pg = 'postgres:17-alpine@sha256:69bacad2d537e24ac7f3e54cf875c3f0c2e8a985a40db3f63d27ab777748cd67'
foreach ($p in $ExcludePrefix) {
    if ($p -notmatch '^themis-research-[a-z0-9-]{1,60}$') { throw "invalid prefix $p" }
}
if (Test-Path -LiteralPath $Output) { throw "refusing to overwrite $Output" }
function Excluded([string]$Name) { foreach ($p in $ExcludePrefix) { if ($Name.StartsWith($p)) { return $true } }; return $false }

$lines = New-Object System.Collections.Generic.List[string]
$volumes = docker volume ls --format '{{.Name}}' | Where-Object { $_ -like 'themis-research-*' -and -not (Excluded $_) } | Sort-Object
foreach ($v in $volumes) {
    $labels = docker volume inspect $v --format '{{json .Labels}}'
    $digest = docker run --rm --network none -v "${v}:/v:ro" --entrypoint sh $pg -c `
        'cd /v && find . -type f | LC_ALL=C sort | while read -r f; do sha256sum "$f"; done | sha256sum | cut -d" " -f1'
    $lines.Add("volume|$v|$labels|$digest")
}
$containers = docker ps -a --format '{{.Names}}|{{.State}}|{{.Image}}' | Where-Object { $_ -like 'themis-research-*' -and -not (Excluded ($_ -split '\|')[0]) } | Sort-Object
foreach ($c in $containers) { $lines.Add("container|$c") }
[IO.File]::WriteAllLines($Output, $lines, (New-Object Text.UTF8Encoding($false)))
"inventory: $($volumes.Count) volumes, $($containers.Count) containers -> $Output"
if ($Compare) {
    $before = Get-Content -LiteralPath $Compare
    $diff = Compare-Object -ReferenceObject $before -DifferenceObject $lines
    if ($diff) { $diff | ForEach-Object { "DIFF $($_.SideIndicator) $($_.InputObject)" }; 'H5-17: FAIL'; exit 1 }
    'H5-17: existing evidence unchanged: OK'
}
