#!/bin/sh
set -eu
: "${GOLIATH_STL:?Set GOLIATH_STL to the absolute path of Goliath_Detailed_Merged.stl}"
export GOLIATH_STL
echo "12469bc03972129dce9e6e02ca755e82896cfafe87eed5a02c4932c837af4ccc  $GOLIATH_STL" | sha256sum -c -
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
blender -b -t 8 --python-exit-code 1 -P art/goliath.py -- "$tmp"
test "$(ls "$tmp"/*.png | wc -l)" -eq 64
sh art/preview.sh "$tmp"
for group in 0 1 2 3; do sh art/pack.sh "$tmp" "$group"; done
