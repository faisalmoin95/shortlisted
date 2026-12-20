# Shortlisted installer for Windows PowerShell.
# Usage: powershell -ExecutionPolicy Bypass -File install.ps1 [-CareerOps C:\Users\you\career-ops]
# Safe to re-run for updates: your config, CV, house rules, voice notes and logs are never overwritten.
param([string]$CareerOps = "$HOME\career-ops")
$ErrorActionPreference = "Stop"
$Src = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not (Test-Path "$CareerOps\generate-pdf.mjs")) { Write-Error "career-ops not found at $CareerOps. Install it first: https://github.com/santifer/career-ops" }

function Copy-New($from, $to)  { if (Test-Path $to) { "  kept   $to" } else { Copy-Item $from $to -Recurse; "  added  $to" } }
function Copy-Over($from, $to) { Copy-Item $from $to -Recurse -Force; "  update $to" }

foreach ($d in "data\shortlisted\portals","data\tools","config","data\linkedin-posts") { New-Item -ItemType Directory -Force "$CareerOps\$d" | Out-Null }
"Playbook:"
Copy-Over "$Src\playbook\RUNBOOK.md"    "$CareerOps\data\shortlisted\RUNBOOK.md"
Copy-Over "$Src\playbook\NETWORKING.md" "$CareerOps\data\shortlisted\NETWORKING.md"
Get-ChildItem "$Src\playbook\portals\*.md" | ForEach-Object { Copy-Over $_.FullName "$CareerOps\data\shortlisted\portals\$($_.Name)" }
New-Item -ItemType Directory -Force "$CareerOps\data\shortlisted\portals\library" | Out-Null
Copy-Item "$Src\playbook\portals\library\*" "$CareerOps\data\shortlisted\portals\library\" -Recurse -Force; "  update portals\library"
Copy-New "$Src\playbook\OUTREACH.md"    "$CareerOps\data\shortlisted\OUTREACH.md"
Copy-New "$Src\playbook\WRITING.md"     "$CareerOps\data\shortlisted\WRITING.md"
Copy-New "$Src\playbook\house-rules.md" "$CareerOps\data\shortlisted\house-rules.md"
Copy-New "$Src\config\cv-jobs.example.json" "$CareerOps\data\shortlisted\cv-jobs.json"
"Tools:"
Get-ChildItem "$Src\tools\*" | ForEach-Object { Copy-Over $_.FullName "$CareerOps\data\tools\$($_.Name)" }
"Config templates:"
Copy-Over "$Src\config\shortlisted.example.yml" "$CareerOps\config\shortlisted.example.yml"
Copy-Over "$Src\config\cv-bullets.example.json" "$CareerOps\config\cv-bullets.example.json"
"Tracking files:"
Get-ChildItem "$Src\templates\data\*" -File | ForEach-Object { Copy-New $_.FullName "$CareerOps\data\$($_.Name)" }
Copy-New "$Src\templates\data\linkedin-posts\post-log.tsv" "$CareerOps\data\linkedin-posts\post-log.tsv"

$Skills = if ($env:CLAUDE_SKILLS_DIR) { $env:CLAUDE_SKILLS_DIR } else { "$HOME\.claude\skills" }
"Skills (Claude Code) -> $Skills"
Get-ChildItem "$Src\skills" -Directory | ForEach-Object {
  New-Item -ItemType Directory -Force "$Skills\$($_.Name)" | Out-Null
  Copy-Item "$($_.FullName)\SKILL.md" "$Skills\$($_.Name)\SKILL.md" -Force; "  update $Skills\$($_.Name)"
}
""
"Done. Next: open Claude in your career-ops folder and say:  set up shortlisted"
