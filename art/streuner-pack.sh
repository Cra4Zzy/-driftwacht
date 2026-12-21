#!/bin/sh
# Pack one quadrant at a time to keep both image decoding and offline memory bounded.
set -eu
src=$1
group=$2
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
start=$((32*group))
i=$start
while [ "$i" -lt "$((start+32))" ]; do
 name=$(printf '%03d.png' "$i")
 convert "$src/$name" -filter Lanczos -resize 512x512 -channel RGB -unsharp 0x1+0.65+0.025 +channel "$tmp/$name"
 i=$((i+1))
done
montage "$tmp"/*.png -background none -tile 8x4 -geometry +0+0 -quality 93 "assets/npc/streuner-hd-$group.webp"
