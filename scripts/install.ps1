<#
.SYNOPSIS
  Install cb-skills into Antigravity (plugin or global skills), Claude Code, or a project workspace.

.PARAMETER Target
  Installation target:
    antigravity-plugin  (default) Installs the full plugin bundle to ~/.gemini/config/plugins/cb-skills
    antigravity-skills            Copies each skill in skills/* to ~/.gemini/config/skills/
    claude                        Copies each skill in skills/* to ~/.claude/skills/
    workspace                     Copies each skill in skills/* to <WorkspacePath>/.agents/skills/

.PARAMETER WorkspacePath
  Target repository directory when -Target workspace is used (defaults to current directory).

.PARAMETER SkipNpm
  Skip running `npm install` for skill renderer dependencies (@resvg/resvg-js).

.EXAMPLE
  .\scripts\install.ps1
  .\scripts\install.ps1 -Target claude
  .\scripts\install.ps1 -Target workspace -WorkspacePath C:\path\to\my-paper
#>
[CmdletBinding()]
param(
  [ValidateSet("antigravity-plugin", "antigravity-skills", "claude", "workspace")]
  [string]$Target = "antigravity-plugin",
  [string]$WorkspacePath = (Get-Location).Path,
  [switch]$SkipNpm
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $PSScriptRoot
$SkillsSrc = Join-Path $RepoRoot "skills"

function Install-SkillNodeDeps {
  param([string]$SkillDir)
  $scriptsDir = Join-Path $SkillDir "scripts"
  $pkgJson = Join-Path $scriptsDir "package.json"
  if ($SkipNpm -or -not (Test-Path $pkgJson)) { return }
  if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Warning "npm not found on PATH; skipping @resvg/resvg-js install in $scriptsDir (Inkscape fallback still works)."
    return
  }
  Write-Host "Installing Node renderer dependencies in $scriptsDir ..."
  Push-Location $scriptsDir
  try {
    npm install --no-audit --no-fund
    if ($LASTEXITCODE -ne 0) { throw "npm install failed in $scriptsDir" }
  } finally {
    Pop-Location
  }
}

function Copy-CleanSkill {
  param([string]$Src, [string]$Dst)
  if (Test-Path $Dst) { Remove-Item -Recurse -Force $Dst }
  New-Item -ItemType Directory -Force -Path $Dst | Out-Null
  Get-ChildItem -Path $Src -Force | Where-Object { $_.Name -notin @("node_modules", "__pycache__") } | ForEach-Object {
    $targetItem = Join-Path $Dst $_.Name
    if ($_.PSIsContainer) {
      Copy-CleanSkill -Src $_.FullName -Dst $targetItem
    } else {
      Copy-Item -Path $_.FullName -Destination $targetItem -Force
    }
  }
}

switch ($Target) {
  "antigravity-plugin" {
    $dest = Join-Path $env:USERPROFILE ".gemini\config\plugins\cb-skills"
    Write-Host "Installing cb-skills Antigravity plugin -> $dest"
    if (Test-Path $dest) { Remove-Item -Recurse -Force $dest }
    New-Item -ItemType Directory -Force -Path $dest | Out-Null
    foreach ($rel in @("plugin.json", "README.md", "LICENSE", "assets", "resources", "skills")) {
      $srcPath = Join-Path $RepoRoot $rel
      $dstPath = Join-Path $dest $rel
      if (Test-Path $srcPath) {
        if ((Get-Item $srcPath).PSIsContainer) {
          Copy-CleanSkill -Src $srcPath -Dst $dstPath
        } else {
          Copy-Item -Path $srcPath -Destination $dstPath -Force
        }
      }
    }
    Get-ChildItem (Join-Path $dest "skills") -Directory | ForEach-Object {
      Install-SkillNodeDeps -SkillDir $_.FullName
    }
  }
  "antigravity-skills" {
    $base = Join-Path $env:USERPROFILE ".gemini\config\skills"
    New-Item -ItemType Directory -Force -Path $base | Out-Null
    Get-ChildItem $SkillsSrc -Directory | ForEach-Object {
      $dst = Join-Path $base $_.Name
      Write-Host "Installing skill '$($_.Name)' -> $dst"
      Copy-CleanSkill -Src $_.FullName -Dst $dst
      Install-SkillNodeDeps -SkillDir $dst
    }
  }
  "claude" {
    $base = Join-Path $env:USERPROFILE ".claude\skills"
    New-Item -ItemType Directory -Force -Path $base | Out-Null
    Get-ChildItem $SkillsSrc -Directory | ForEach-Object {
      $dst = Join-Path $base $_.Name
      Write-Host "Installing skill '$($_.Name)' -> $dst"
      Copy-CleanSkill -Src $_.FullName -Dst $dst
      Install-SkillNodeDeps -SkillDir $dst
    }
  }
  "workspace" {
    $base = Join-Path $WorkspacePath ".agents\skills"
    New-Item -ItemType Directory -Force -Path $base | Out-Null
    Get-ChildItem $SkillsSrc -Directory | ForEach-Object {
      $dst = Join-Path $base $_.Name
      Write-Host "Installing skill '$($_.Name)' -> $dst"
      Copy-CleanSkill -Src $_.FullName -Dst $dst
      Install-SkillNodeDeps -SkillDir $dst
    }
  }
}

Write-Host "Done! Restart or refresh your agent session to pick up newly installed skills."
