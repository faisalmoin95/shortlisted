#!/usr/bin/env bash
# Shortlisted installer (macOS / Linux / WSL / Git Bash).
# Usage: bash install.sh [path-to-career-ops]     default: ~/career-ops
# Safe to re-run for updates: your config, CV, house rules, voice notes and logs are never overwritten.
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
CO="${1:-$HOME/career-ops}"
[ -f "$CO/generate-pdf.mjs" ] || { echo "career-ops not found at $CO. Install it first: https://github.com/santifer/career-ops"; exit 1; }

copy_new() { [ -e "$2" ] && echo "  kept   $2" || { cp -R "$1" "$2"; echo "  added  $2"; }; }
copy_over() { cp -R "$1" "$2"; echo "  update $2"; }

mkdir -p "$CO/data/shortlisted/portals" "$CO/data/tools" "$CO/config" "$CO/data/linkedin-posts"
echo "Playbook:"
copy_over "$SRC/playbook/RUNBOOK.md"    "$CO/data/shortlisted/RUNBOOK.md"
copy_over "$SRC/playbook/NETWORKING.md" "$CO/data/shortlisted/NETWORKING.md"
for f in "$SRC"/playbook/portals/*.md; do n="$(basename "$f")"; case "$n" in README.md|_template.md|linkedin.md|indeed.md|ats-forms.md|email-apply.md|agencies.md) copy_over "$f" "$CO/data/shortlisted/portals/$n";; *) copy_new "$f" "$CO/data/shortlisted/portals/$n";; esac; done
mkdir -p "$CO/data/shortlisted/portals/library"; cp -R "$SRC/playbook/portals/library/." "$CO/data/shortlisted/portals/library/"; echo "  update $CO/data/shortlisted/portals/library"
copy_new "$SRC/playbook/OUTREACH.md"    "$CO/data/shortlisted/OUTREACH.md"
copy_new "$SRC/playbook/WRITING.md"     "$CO/data/shortlisted/WRITING.md"
copy_new "$SRC/playbook/house-rules.md" "$CO/data/shortlisted/house-rules.md"
copy_new "$SRC/config/cv-jobs.example.json" "$CO/data/shortlisted/cv-jobs.json"
echo "Tools:"
for f in "$SRC"/tools/*; do copy_over "$f" "$CO/data/tools/$(basename "$f")"; done
echo "Config templates:"
copy_over "$SRC/config/shortlisted.example.yml" "$CO/config/shortlisted.example.yml"
copy_over "$SRC/config/cv-bullets.example.json" "$CO/config/cv-bullets.example.json"
echo "Tracking files:"
for f in "$SRC"/templates/data/*.tsv "$SRC"/templates/data/*.md; do copy_new "$f" "$CO/data/$(basename "$f")"; done
copy_new "$SRC/templates/data/linkedin-posts/post-log.tsv" "$CO/data/linkedin-posts/post-log.tsv"

SK="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
echo "Skills (Claude Code) -> $SK:"
mkdir -p "$SK"
for d in "$SRC"/skills/*/; do n="$(basename "$d")"; mkdir -p "$SK/$n"; cp "$d"SKILL.md "$SK/$n/SKILL.md"; echo "  update $SK/$n"; done

python3 -c "import pypdf" 2>/dev/null || echo "Note: run  pip install pypdf  (needed to clean PDF metadata)."
command -v pdfinfo >/dev/null || echo "Note: install poppler-utils (pdfinfo, pdftotext) for the PDF checks."
echo
echo "Done. Next: open Claude in your career-ops folder and say:  set up shortlisted"
