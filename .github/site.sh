#!/bin/sh
# Puts together what goes online: site.sh <released app> <new version to try> <folder to write>
# The released app is the site itself. The new version goes to /test/ with invented data (tests/data/house.json) and touches nothing of the released app.
set -e
F="index.html get.html privacy.html sw.js localai.js manifest.webmanifest opening.mp4 opening-logo.png icon-180.png icon-192.png icon-512.png icon-maskable-512.png"
mkdir -p "$3/lib" "$3/test/lib"
for f in $F; do cp "$1/$f" "$3/"; cp "$2/$f" "$3/test/"; done
[ -d "$1/lib" ] && cp "$1"/lib/* "$3/lib/"
cp "$2"/lib/* "$3/test/lib/"; cp "$2/tests/data/house.json" "$3/test/house.json"
grep -q 'window.__PRACT' "$3/test/index.html" || { echo "this version cannot run as a test version"; exit 1; }
