#!/usr/bin/env bash
# Zips each skill folder so it can be uploaded as a skill in the Claude app.
set -euo pipefail
cd "$(dirname "$0")/../skills"
mkdir -p ../dist
for d in */; do n="${d%/}"; rm -f "../dist/$n.zip"; zip -qr "../dist/$n.zip" "$n"; echo "dist/$n.zip"; done
