param([switch]$OpenEditor)
$ErrorActionPreference = 'Continue'
$repo = Split-Path -Parent $PSScriptRoot
Set-Location -LiteralPath $repo
$env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')
Write-Host 'Kyowon HRD x AI - Windows environment check'
Write-Host ('Repository: ' + $repo)
Write-Host ('Architecture: ' + $env:PROCESSOR_ARCHITECTURE)
Write-Host ('PowerShell: ' + $PSVersionTable.PSVersion)

$fileExit = 1
$checker = Get-ChildItem -LiteralPath $PSScriptRoot -Filter '14_*.py' -File | Select-Object -First 1
$pythonCommand = $null
$pythonArgs = @()
if (Get-Command py.exe -ErrorAction SilentlyContinue) {
    foreach ($version in @('-3.11','-3')) {
        & py.exe $version -c 'import sys; assert sys.version_info >= (3,9)' 2>$null
        if ($LASTEXITCODE -eq 0) {
            $pythonCommand = 'py.exe'
            $pythonArgs = @($version)
            break
        }
    }
}
if (-not $pythonCommand) {
    $localPython = Join-Path $env:LOCALAPPDATA 'Programs\Python\Python311\python.exe'
    if (Test-Path -LiteralPath $localPython) { $pythonCommand = $localPython }
}
if ($checker -and $pythonCommand) {
    & $pythonCommand @pythonArgs $checker.FullName
    $fileExit = $LASTEXITCODE
} elseif (-not $checker) {
    Write-Host 'MISSING practice checker. Download the complete workshop.' -ForegroundColor Yellow
} else {
    Write-Host 'MISSING Python 3.11 or 3.12 - https://www.python.org/downloads/windows/' -ForegroundColor Yellow
}

Write-Host ''
Write-Host 'Program and account checks - separate from the file result above:'
foreach ($name in @('git.exe','py.exe','node.exe','npm.cmd','code.cmd','codex.cmd')) {
    $tool = Get-Command $name -ErrorAction SilentlyContinue
    if ($tool) { Write-Host ('READY   ' + $name + '  ' + $tool.Source) }
    else { Write-Host ('MISSING ' + $name) -ForegroundColor Yellow }
}
if (Get-Command py.exe -ErrorAction SilentlyContinue) { & py.exe -0p }
if (Get-Command git.exe -ErrorAction SilentlyContinue) { & git.exe rev-parse --short HEAD }
if (Get-Command codex.cmd -ErrorAction SilentlyContinue) { & codex.cmd login status }
$chatgpt = Get-StartApps | Where-Object { $_.Name -eq 'ChatGPT' }
if ($chatgpt) { Write-Host 'READY   ChatGPT desktop app' }
else { Write-Host 'MISSING ChatGPT desktop app - https://chatgpt.com/download/' -ForegroundColor Yellow }
$office = Join-Path $env:ProgramFiles 'Microsoft Office\root\Office16'
foreach ($name in @('EXCEL.EXE','OUTLOOK.EXE','POWERPNT.EXE','WINWORD.EXE')) {
    Write-Host ($name + ': ' + (Test-Path (Join-Path $office $name)))
}
Write-Host ('File verification exit code: ' + $fileExit)
Write-Host 'Account sign-in and any required API permissions must be checked separately.'
Write-Host 'Open the workshop: .\00_Start_Windows.cmd'
Write-Host 'Stop the local server with Ctrl+C after the workshop.'
if ($OpenEditor -and $fileExit -eq 0) {
    $editor = Get-Command code.cmd -ErrorAction SilentlyContinue
    if ($editor) { & $editor.Source --new-window $repo }
}
exit $fileExit
