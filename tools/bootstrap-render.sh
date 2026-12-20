#!/usr/bin/env bash
# Restores the PDF render environment in a fresh VM session.
# Usage:  source data/tools/bootstrap-render.sh   (exports LD_LIBRARY_PATH)   or   bash data/tools/bootstrap-render.sh  (check only)
# Override target dir for testing: XLIBS=/tmp/xlibs_test bash data/tools/bootstrap-render.sh
XLIBS="${XLIBS:-/tmp/xlibs}"
LIBDIR="$XLIBS/usr/lib/x86_64-linux-gnu"
mkdir -p "$XLIBS"

fetch_lib() {
  # fetch_lib <marker-file> <deb-url>
  local marker="$1" url="$2" f
  if [ ! -e "$LIBDIR/$marker" ]; then
    echo "[bootstrap] $marker missing, restoring into $XLIBS"
    f="$XLIBS/$(basename "$url")"
    curl -fsSL "$url" -o "$f" || { echo "[bootstrap] FAIL: download blocked or failed for $url; tell the user the PDF render environment cannot be restored"; return 1; }
    dpkg -x "$f" "$XLIBS" || { echo "[bootstrap] FAIL: dpkg -x $f"; return 1; }
  fi
}

# libXdamage (jammy)
fetch_lib "libXdamage.so.1" "http://archive.ubuntu.com/ubuntu/pool/main/libx/libxdamage/libxdamage1_1.1.5-2build2_amd64.deb" || exit 1
# libatk-1.0 (jammy; container glibc < 2.38, so NOT the noble t64 package)
fetch_lib "libatk-1.0.so.0" "http://archive.ubuntu.com/ubuntu/pool/main/a/atk1.0/libatk1.0-0_2.36.0-3build1_amd64.deb" || exit 1
# libatk-bridge-2.0 (jammy)
fetch_lib "libatk-bridge-2.0.so.0" "http://archive.ubuntu.com/ubuntu/pool/main/a/at-spi2-atk/libatk-bridge2.0-0_2.38.0-3_amd64.deb" || exit 1
# libatspi (needed by the above two; version used here predates the t64 rename)
fetch_lib "libatspi.so.0" "http://archive.ubuntu.com/ubuntu/pool/main/a/at-spi2-core/libatspi2.0-0_2.44.0-3_amd64.deb" || exit 1

export LD_LIBRARY_PATH="$LIBDIR${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
ok=1
for m in libXdamage.so.1 libatk-1.0.so.0 libatk-bridge-2.0.so.0 libatspi.so.0; do
  [ -e "$LIBDIR/$m" ] || { echo "[bootstrap] FAIL: $m still missing"; ok=0; }
done
[ "$ok" = "1" ] && echo "[bootstrap] OK LD_LIBRARY_PATH=$LIBDIR" || exit 1
