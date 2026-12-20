#!/usr/bin/env bash
# Shortlisted installer (macOS / Linux / WSL / Git Bash). Run it from the Shortlisted folder:
#   bash install.sh
# Safe to re-run after `git pull`: your CV, config, rules, voice notes and logs are never overwritten.
set -euo pipefail
cd "$(dirname "$0")"
PY="$(command -v python3 || command -v python)" || { echo "Python 3 is required: https://www.python.org/downloads/"; exit 1; }

echo "Python packages:"
"$PY" -m pip install --user -q -r requirements.txt 2>/dev/null || "$PY" -m pip install -q -r requirements.txt --break-system-packages
echo "PDF browser (Chromium for Playwright):"
"$PY" -m playwright install chromium

echo "Your files (created once, never overwritten):"
mkdir -p data output data/linkedin-posts
for f in templates/data/*; do [ -f "$f" ] || continue; t="data/$(basename "$f")"; [ -e "$t" ] && echo "  kept   $t" || { cp "$f" "$t"; echo "  added  $t"; }; done
[ -e data/linkedin-posts/post-log.tsv ] || cp templates/data/linkedin-posts/post-log.tsv data/linkedin-posts/
[ -e config/shortlisted.yml ] || { cp config/shortlisted.example.yml config/shortlisted.yml; echo "  added  config/shortlisted.yml"; }
[ -e config/cv-bullets.json ] || { cp config/cv-bullets.example.json config/cv-bullets.json; echo "  added  config/cv-bullets.json"; }

SK="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
echo "Skills for Claude Code -> $SK:"
for d in skills/*/; do n="$(basename "$d")"; mkdir -p "$SK/$n"; cp "$d"SKILL.md "$SK/$n/SKILL.md"; echo "  $n"; done

"$PY" tools/cvkit.py selftest || echo "(cv.md and your fact bank are filled in during setup; the rest above must be OK.)"
echo
echo "Done. Open Claude with this folder connected and say:  set up shortlisted"
