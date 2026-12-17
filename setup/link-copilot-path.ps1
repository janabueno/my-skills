<#
.SYNOPSIS
Creates a Copilot directory junction or file link on Windows.
.DESCRIPTION
The caller owns backup and recovery. Requires an unoccupied destination; uses
a same-volume hard link only when Windows denies file symbolic-link privilege.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Path,
    [Parameter(Mandatory)][string]$Target
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue) {
    throw "Link destination is occupied: $Path"
}
if (Test-Path -LiteralPath $Target -PathType Container) {
    New-Item -ItemType Junction -Path $Path -Target $Target | Out-Null
    return
}
if (-not (Test-Path -LiteralPath $Target -PathType Leaf)) {
    throw "Link source is missing: $Target"
}
try {
    New-Item -ItemType SymbolicLink -Path $Path -Target $Target -ErrorAction Stop | Out-Null
}
catch {
    if ($_.FullyQualifiedErrorId -notlike 'NewItemSymbolicLinkElevationRequired*') {
        throw
    }
    Write-Warning "Symbolic-link privilege is unavailable: $Path -> $Target. Trying a hard link."
    if ([System.IO.Path]::GetPathRoot($Path) -ine [System.IO.Path]::GetPathRoot($Target)) {
        throw 'Cross-volume file links require Developer Mode or an elevated terminal.'
    }
    try {
        New-Item -ItemType HardLink -Path $Path -Target $Target -ErrorAction Stop | Out-Null
    }
    catch {
        $source = Get-Item -LiteralPath $Target -Force
        Write-Warning "Hard-link creation failed: $Path -> $Target; source attributes: $($source.Attributes); error ID: $($_.FullyQualifiedErrorId)"
        Write-Warning 'Check OneDrive hydration if applicable, or enable symbolic-link privilege. No file copy fallback is used.'
        throw
    }
}
