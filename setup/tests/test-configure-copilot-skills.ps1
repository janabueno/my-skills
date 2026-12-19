<#
.SYNOPSIS
Tests the Windows skill-setup wrapper against isolated fixture directories.
.DESCRIPTION
Validates preview/apply/rollback behavior via setup/configure-copilot-skills.ps1
while using setup/tests/fake_copilot.py for inventory and registration state.
Verifies unfinished-run refusal, additive reruns, and restoration of the original
legacy link type without touching live Copilot configuration.
#>
$ErrorActionPreference = 'Stop'
if (Get-Variable -Name PSNativeCommandUseErrorActionPreference -ErrorAction SilentlyContinue) {
    $PSNativeCommandUseErrorActionPreference = $false
}

function New-SkillFixture {
    param(
        [Parameter(Mandatory)][string]$Root,
        [Parameter(Mandatory)][string[]]$Names
    )
    foreach ($name in $Names) {
        $directory = Join-Path $Root $name
        New-Item -ItemType Directory -Path $directory -Force | Out-Null
        [System.IO.File]::WriteAllText(
            (Join-Path $directory 'SKILL.md'),
            "---`nname: $name`ndescription: Synthetic test skill.`n---`nFixture.`n",
            (New-Object System.Text.UTF8Encoding($false))
        )
    }
}

function Read-Settings {
    param([Parameter(Mandatory)][string]$CopilotHome)
    $path = Join-Path $CopilotHome 'settings.json'
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        return @{}
    }
    $object = Get-Content -LiteralPath $path -Raw | ConvertFrom-Json
    $result = @{}
    foreach ($property in $object.PSObject.Properties) {
        $result[$property.Name] = $property.Value
    }
    return $result
}

function Read-Disabled {
    param([Parameter(Mandatory)][string]$CopilotHome)
    $path = Join-Path $CopilotHome 'disabled-skills.json'
    if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
        return @()
    }
    return @(Get-Content -LiteralPath $path -Raw | ConvertFrom-Json)
}

$testRoot = Join-Path ([System.IO.Path]::GetTempPath()) ('copilot-skill-setup-' + [guid]::NewGuid().ToString('N'))
$repoRoot = Join-Path $testRoot 'repo roots with spaces'
$copilotHome = Join-Path $testRoot 'copilot home'
$legacyRoot = Join-Path $testRoot 'OneDrive skills'
$manifestPath = Join-Path $testRoot 'skills.shared.json'
$personalRoot = Join-Path $repoRoot 'automatic-carnival\skills'
$setupPath = Join-Path $PSScriptRoot '..\configure-copilot-skills.ps1'
$fakeCopilot = Join-Path $PSScriptRoot 'fake_copilot.py'
$originalCopilotHome = $env:COPILOT_HOME
$originalPath = $env:PATH

try {
    New-Item -ItemType Directory -Path $personalRoot -Force | Out-Null
    New-Item -ItemType Directory -Path $legacyRoot -Force | Out-Null
    New-Item -ItemType Directory -Path $copilotHome -Force | Out-Null

    $names = @(
        'eli5-first',
        'email-to-ado',
        'human-facing-document-reviewer',
        'mcp-authentication-troubleshooter',
        'repository-document-reviewer',
        'session-closeout',
        'session-finder'
    )
    New-SkillFixture -Root $personalRoot -Names $names
    New-SkillFixture -Root $legacyRoot -Names ($names + @('connect-goals-review'))

    $linkPath = Join-Path $copilotHome 'skills'
    New-Item -ItemType Junction -Path $linkPath -Target $legacyRoot | Out-Null
    $legacyLinkType = (Get-Item -LiteralPath $linkPath -Force).LinkType

    $bin = Join-Path $testRoot 'bin'
    New-Item -ItemType Directory -Path $bin -Force | Out-Null
    $copilotCmd = Join-Path $bin 'copilot.cmd'
    @"
@echo off
python "$fakeCopilot" %*
"@ | Set-Content -LiteralPath $copilotCmd -Encoding ASCII

    $manifest = [ordered]@{
        schema_version = 1
        collections = @(
            [ordered]@{
                id = 'personal'
                repository = 'automatic-carnival'
                path = 'skills'
                enabled = $true
                're-enable-skills' = @('human-facing-document-reviewer', 'repository-document-reviewer')
            },
            [ordered]@{
                id = 'people'
                repository = 'people-workflow'
                path = '.github/skills'
                enabled = $false
                're-enable-skills' = @()
            },
            [ordered]@{
                id = 'shared'
                repository = 'azure-developer-experience'
                path = '.github/skills'
                enabled = $false
                're-enable-skills' = @()
            }
        )
    }
    $manifest | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $manifestPath -Encoding UTF8

    $env:COPILOT_HOME = $copilotHome
    $env:PATH = "$bin;$env:PATH"

    $previewOutput = & $setupPath -ManifestPath $manifestPath -ReposRoot $repoRoot -LegacySkillsTarget $legacyRoot 6>&1
    if (($previewOutput -join "`n") -notmatch 'pass (?:--apply|-Apply)') {
        throw 'Preview omitted the apply reminder.'
    }
    if (-not (Test-Path -LiteralPath $linkPath -PathType Container)) {
        throw 'Preview changed the legacy link.'
    }
    if ((Read-Settings -CopilotHome $copilotHome).ContainsKey('skillDirectories')) {
        throw 'Preview changed Copilot skillDirectories.'
    }
    if (Test-Path -LiteralPath (Join-Path $copilotHome 'skills-setup-state.json')) {
        throw 'Preview unexpectedly wrote recovery metadata.'
    }

    [System.IO.File]::WriteAllText(
        (Join-Path $copilotHome 'disabled-skills.json'),
        (@('human-facing-document-reviewer', 'repository-document-reviewer') | ConvertTo-Json),
        (New-Object System.Text.UTF8Encoding($false))
    )
    $applyOutput = & $setupPath -ManifestPath $manifestPath -ReposRoot $repoRoot -LegacySkillsTarget $legacyRoot -Apply 6>&1
    if (($applyOutput -join "`n") -match 'pass (?:--apply|-Apply)') {
        throw 'Apply incorrectly showed the preview reminder.'
    }
    if (Test-Path -LiteralPath $linkPath) {
        throw 'Apply did not detach the legacy link.'
    }
    if (-not (Test-Path -LiteralPath (Join-Path $legacyRoot 'connect-goals-review\SKILL.md') -PathType Leaf)) {
        throw 'Apply changed the legacy target content.'
    }
    $settingsAfterApply = Read-Settings -CopilotHome $copilotHome
    $registered = @($settingsAfterApply['skillDirectories'])
    if ($registered.Count -ne 1 -or [System.IO.Path]::GetFullPath($registered[0]) -ine [System.IO.Path]::GetFullPath($personalRoot)) {
        throw "Apply registered unexpected directories: $($registered -join '|')"
    }
    if ((Read-Disabled -CopilotHome $copilotHome).Count -ne 0) {
        throw 'Apply did not enable the requested personal skills.'
    }

    $unrelated = Join-Path $testRoot 'unrelated skills'
    New-SkillFixture -Root $unrelated -Names @('unrelated-skill')
    $settingsAfterApply['skillDirectories'] = @($settingsAfterApply['skillDirectories']) + @($unrelated)
    [System.IO.File]::WriteAllText(
        (Join-Path $copilotHome 'settings.json'),
        ($settingsAfterApply | ConvertTo-Json -Depth 8),
        (New-Object System.Text.UTF8Encoding($false))
    )

    & $setupPath -ManifestPath $manifestPath -ReposRoot $repoRoot -LegacySkillsTarget $legacyRoot -Apply | Out-Null
    $settingsAfterRerun = Read-Settings -CopilotHome $copilotHome
    if (@($settingsAfterRerun['skillDirectories'] | Where-Object { $_ -ieq $personalRoot }).Count -ne 1) {
        throw 'Rerun duplicated the personal skill directory.'
    }

    & $setupPath -ManifestPath $manifestPath -ReposRoot $repoRoot -LegacySkillsTarget $legacyRoot -Rollback | Out-Null
    if (-not (Test-Path -LiteralPath $linkPath -PathType Container)) {
        throw 'Rollback did not restore the legacy link.'
    }
    $restoredType = (Get-Item -LiteralPath $linkPath -Force).LinkType
    if ($restoredType -ne $legacyLinkType) {
        throw "Rollback restored the wrong legacy link type: $restoredType (expected $legacyLinkType)"
    }
    $remaining = @((Read-Settings -CopilotHome $copilotHome)['skillDirectories'])
    if ($remaining.Count -ne 1 -or [System.IO.Path]::GetFullPath($remaining[0]) -ine [System.IO.Path]::GetFullPath($unrelated)) {
        throw "Rollback removed unrelated registrations or left managed ones: $($remaining -join '|')"
    }
    $disabledAfterRollback = (Read-Disabled -CopilotHome $copilotHome | Sort-Object) -join '|'
    if ($disabledAfterRollback -ne 'human-facing-document-reviewer|repository-document-reviewer') {
        throw "Rollback restored unexpected enablement: $disabledAfterRollback"
    }

    $recoveryPath = Join-Path $copilotHome 'skills-setup-state.json'
    foreach ($status in @('applying', 'rollback_incomplete')) {
        @{
            status = $status
            copilotHome = $copilotHome
            legacy = @{ path = $linkPath; target = $legacyRoot; type = 'Junction' }
            added_directories = @($personalRoot)
            previous_enablement = @{ 'human-facing-document-reviewer' = $false }
        } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $recoveryPath -Encoding UTF8
        $before = Get-Content -LiteralPath $recoveryPath -Raw
        $rejectionOutput = & $setupPath -ManifestPath $manifestPath -ReposRoot $repoRoot -LegacySkillsTarget $legacyRoot -Apply 2>&1
        $rejected = ($LASTEXITCODE -ne 0) -and (($rejectionOutput -join "`n") -match 'Run --rollback')
        if (-not $rejected -or (Get-Content -LiteralPath $recoveryPath -Raw) -cne $before) {
            throw "Apply did not preserve unfinished recovery state for status '$status'."
        }
    }

    Write-Host 'PowerShell skill setup tests passed.'
}
finally {
    $env:COPILOT_HOME = $originalCopilotHome
    $env:PATH = $originalPath
    if (Test-Path -LiteralPath $testRoot) {
        Remove-Item -LiteralPath $testRoot -Recurse -Force
    }
}
