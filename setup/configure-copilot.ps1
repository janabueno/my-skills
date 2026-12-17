<#
.SYNOPSIS
Previews or applies the Git-backed personal Copilot setup on Windows.
.DESCRIPTION
Delegates to Python using repository defaults. Apply updates clean stable clones;
preview and verification do not change configuration.
#>
[CmdletBinding()]
param(
    [string]$ReposRoot = (Join-Path $HOME 'repos'),
    [string]$KnowledgeRoot,
    [switch]$SkillsOnly,
    [switch]$Apply,
    [switch]$Verify,
    [switch]$Rollback
)
$ErrorActionPreference = 'Stop'
$arguments = @((Join-Path $PSScriptRoot 'configure_copilot.py'), '--repos-root', $ReposRoot)
if ($KnowledgeRoot) { $arguments += @('--knowledge-root', $KnowledgeRoot) }
if ($SkillsOnly) { $arguments += '--skills-only' }
if ($Apply) { $arguments += '--apply' }
if ($Verify) { $arguments += '--verify' }
if ($Rollback) { $arguments += '--rollback' }
& python -B @arguments
if ($LASTEXITCODE -ne 0) { throw "Copilot setup failed (exit code $LASTEXITCODE)." }
