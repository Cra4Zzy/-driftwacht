#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p assets/orion
blender -b -t 8 --python-exit-code 1 -P art/station.py -- "$tmp/haven.png"
for size in 768 2304; do
 convert "$tmp/haven.png" -filter Lanczos -resize "$size" -quality 94 "assets/orion/station-$size.webp"
done
