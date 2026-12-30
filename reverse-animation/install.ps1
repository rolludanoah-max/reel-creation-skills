# Adds /reverseanimation and /readyanimation to Claude Code, or takes them out with -Remove.
param([switch]$Remove)
$ErrorActionPreference = 'Stop'
$target = Join-Path $HOME '.claude\skills'
foreach ($name in 'reverseanimation', 'readyanimation') {
    $to = Join-Path $target $name
    if (Test-Path $to) {
        # root.txt is only written by this script: without it the folder is somebody else's
        if (-not (Test-Path (Join-Path $to 'root.txt'))) { throw "$to exists and was not installed from here. Nothing changed for it." }
        Remove-Item $to -Recurse -Force
    }
    if ($Remove) { Write-Host "removed /$name"; continue }
    New-Item -ItemType Directory -Force $target | Out-Null
    Copy-Item (Join-Path $PSScriptRoot "skills\$name") $to -Recurse
    [IO.File]::WriteAllText((Join-Path $to 'root.txt'), $PSScriptRoot)
    Write-Host "added /$name"
}
if (-not $Remove) { Write-Host 'Start a new Claude Code session to use them.' }
