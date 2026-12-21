#!/bin/sh
set -eu
src=$1
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
for frame in "$src"/*.png; do
 convert "$frame" -filter Lanczos -resize 160x160 -channel RGB -unsharp 0x0.72+0.65+0.02 +channel "$tmp/$(basename "$frame")"
done
test "$(ls "$tmp"/*.png | wc -l)" -eq 128
montage "$tmp"/*.png -background none -tile 16x8 -geometry +0+0 -quality 94 assets/npc/streuner.webp
montage "$src/078.png" "$src/090.png" "$src/014.png" -background '#05080c' -tile 3x1 -geometry 500x500+0+0 art/streuner.png
