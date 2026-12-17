<#
.SYNOPSIS
Delegates Copilot skill registration and rollback to the shared Python setup engine.
.DESCRIPTION
Preserves the existing Windows command surface while using setup/configure_copilot_skills.py
as the single manifest-validation, registration, verification, and recovery implementation.
Accepts preview by default, plus -Apply and -Rollback actions.
#>
[CmdletBinding()]
param(
    [string]$ManifestPath = (Join-Path (Split-Path -Parent $PSScriptRoot) 'config\skills.shared.json'),
    [string]$ReposRoot = (Join-Path $HOME 'repos'),
    [string]$LegacySkillsTarget,
    [switch]$Apply,
    [switch]$Rollback
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if (Get-Variable -Name PSNativeCommandUseErrorActionPreference -ErrorAction SilentlyContinue) {
    $PSNativeCommandUseErrorActionPreference = $false
}

if ($Apply -and $Rollback) {
    throw 'Choose either -Apply or -Rollback, not both.'
}

$python = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $python) {
    throw 'python was not found on PATH.'
}

$scriptPath = Join-Path $PSScriptRoot 'configure_copilot_skills.py'
$arguments = @(
    $scriptPath,
    '--manifest', $ManifestPath,
    '--repos-root', $ReposRoot
)
if (-not [string]::IsNullOrWhiteSpace($LegacySkillsTarget)) {
    $arguments += @('--legacy-skills-target', $LegacySkillsTarget)
}
if ($Apply) {
    $arguments += '--apply'
}
if ($Rollback) {
    $arguments += '--rollback'
}

$previousErrorAction = $ErrorActionPreference
$ErrorActionPreference = 'Continue'
$output = & $python.Source @arguments 2>&1
$ErrorActionPreference = $previousErrorAction
$exitCode = $LASTEXITCODE
foreach ($line in @($output)) {
    Write-Output $line
}
exit $exitCode
