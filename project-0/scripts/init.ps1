# Project 0 — Init script (PowerShell)
# Creates a new project from the Project 0 blueprint templates.
# Usage: .\scripts\init.ps1 <project-name> [-Interactive]

param(
    [Parameter(Mandatory=$true)]
    [string]$ProjectName,

    [switch]$Interactive
)

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RootDir = Split-Path -Parent $ScriptDir
$TemplateDir = Join-Path $RootDir "templates"
$TargetDir = Join-Path (Get-Location) $ProjectName

Write-Host "==> Project 0 — Initializing '$ProjectName' in $TargetDir"

# Find Python
$Python = (Get-Command python3 -ErrorAction SilentlyContinue).Source
if (-not $Python) {
    $Python = (Get-Command python -ErrorAction SilentlyContinue).Source
}
if (-not $Python) {
    Write-Error "Python is required but not found."
    exit 1
}

# Build extra arguments
$ExtraArgs = @()
if ($Interactive) {
    $ExtraArgs += "--interactive"
}

& $Python (Join-Path $ScriptDir "render.py") `
    $TemplateDir `
    $TargetDir `
    "--var" "project_name=$ProjectName" `
    $ExtraArgs

# Git init in the new project
Push-Location $TargetDir
git init
git add -A
Pop-Location

Write-Host ""
Write-Host "==> Project '$ProjectName' created at $TargetDir"
Write-Host "    Review the files, then: cd $ProjectName && git commit -m 'initial scaffold'"
