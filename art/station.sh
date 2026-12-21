#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p assets/orion
blender -b -t 8 --python-exit-code 1 -P art/station.py -- "$tmp/haven.png"
for size in 1536 4096; do
 quality=91
 if [ "$size" = 4096 ]; then quality=93; fi
 convert "$tmp/haven.png" -filter Lanczos -resize "$size" -define webp:method=5 -quality "$quality" "assets/orion/station-$size.webp"
done
