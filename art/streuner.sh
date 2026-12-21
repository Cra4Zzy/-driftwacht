#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p assets/npc
blender -b -t 8 --python-exit-code 1 -P art/streuner.py -- "$tmp"
for group in 0 1 2 3; do sh art/streuner-pack.sh "$tmp" "$group"; done
sh art/streuner-preview.sh "$tmp"
