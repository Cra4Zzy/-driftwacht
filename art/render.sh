#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
blender -b -t 8 --python-exit-code 1 -P art/goliath.py -- "$tmp"
test "$(ls "$tmp"/*.png | wc -l)" -eq 64
montage "$tmp"/*.png -background none -tile 8x8 -geometry 256x256+0+0 -quality 94 assets/ships/goliath.webp
for group in 0 1 2 3; do sh art/pack.sh "$tmp" "$group"; done
