# Shortlisted installer for Windows PowerShell. Run it from the Shortlisted folder:
#   powershell -ExecutionPolicy Bypass -File install.ps1
# Safe to re-run after updating: your CV, config, rules, voice notes and logs are never overwritten.
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $MyInvocation.MyCommand.Path)
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) { Write-Error "Python 3 is required: https://www.python.org/downloads/ (tick 'Add python.exe to PATH')" }
$py = $py.Source

"Python packages:"
& $py -m pip install --user -q -r requirements.txt
"PDF browser (Chromium for Playwright):"
& $py -m playwright install chromium

"Your files (created once, never overwritten):"
New-Item -ItemType Directory -Force data, output, data\linkedin-posts | Out-Null
Get-ChildItem templates\data -File | ForEach-Object {
  $t = "data\$($_.Name)"; if (Test-Path $t) { "  kept   $t" } else { Copy-Item $_.FullName $t; "  added  $t" } }
if (-not (Test-Path data\linkedin-posts\post-log.tsv)) { Copy-Item templates\data\linkedin-posts\post-log.tsv data\linkedin-posts\ }
if (-not (Test-Path config\shortlisted.yml)) { Copy-Item config\shortlisted.example.yml config\shortlisted.yml; "  added  config\shortlisted.yml" }
if (-not (Test-Path config\cv-bullets.json)) { Copy-Item config\cv-bullets.example.json config\cv-bullets.json; "  added  config\cv-bullets.json" }

$Skills = if ($env:CLAUDE_SKILLS_DIR) { $env:CLAUDE_SKILLS_DIR } else { "$HOME\.claude\skills" }
"Skills for Claude Code -> $Skills"
Get-ChildItem skills -Directory | ForEach-Object {
  New-Item -ItemType Directory -Force "$Skills\$($_.Name)" | Out-Null
  Copy-Item "$($_.FullName)\SKILL.md" "$Skills\$($_.Name)\SKILL.md" -Force; "  $($_.Name)" }

& $py tools\cvkit.py selftest
if ($LASTEXITCODE -ne 0) { "(cv.md and your fact bank are filled in during setup; the rest above must be OK.)" }
""
"Done. Open Claude with this folder connected and say:  set up shortlisted"
