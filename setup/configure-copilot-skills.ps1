<#
.SYNOPSIS
Delegates personal Copilot skill linking and rollback to the shared Python setup engine.
.DESCRIPTION
Preserves the existing Windows command surface while using setup/configure_copilot_skills.py
as the single manifest-validation, linking, verification, and recovery implementation.
Accepts preview by default, plus -Apply, -Verify, and -Rollback actions.
#>
[CmdletBinding()]
param(
    [string]$ManifestPath,
    [string]$ReposRoot,
    [string]$LegacySkillsTarget,
    [switch]$Apply,
    [switch]$Verify,
    [switch]$Rollback
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if (Get-Variable -Name PSNativeCommandUseErrorActionPreference -ErrorAction SilentlyContinue) {
    $PSNativeCommandUseErrorActionPreference = $false
}

if (([int]$Apply.IsPresent + [int]$Verify.IsPresent + [int]$Rollback.IsPresent) -gt 1) {
    throw 'Choose one action: -Apply, -Verify, or -Rollback.'
}

$python = Get-Command python -ErrorAction SilentlyContinue
if ($null -eq $python) {
    throw 'python was not found on PATH.'
}

$scriptPath = Join-Path $PSScriptRoot 'configure_copilot_skills.py'
$arguments = @('-B', $scriptPath)
if ($ManifestPath) { $arguments += @('--manifest', $ManifestPath) }
if ($ReposRoot) { $arguments += @('--repos-root', $ReposRoot) }
if (-not [string]::IsNullOrWhiteSpace($LegacySkillsTarget)) {
    $arguments += @('--legacy-skills-target', $LegacySkillsTarget)
}
if ($Apply) {
    $arguments += '--apply'
}
if ($Verify) {
    $arguments += '--verify'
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
