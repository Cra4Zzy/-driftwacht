#!/usr/bin/env bash
# Run from repository root with GOLIATH_STL set. Only build changed states.
set -euo pipefail
out=assets/ships
mkdir -p "$out"
render() {
  local state=$1 size=$2 samples=$3
  mkdir -p "$state"
  K2_STATE=$state SIZE=$size SAMPLES=$samples blender -b -P art/goliath.py -- "$state"
}
page() {
  local i=$1
  local files=()
  for ((n=i*16;n<i*16+16;n++)); do files+=("$(printf 'bare/%02d.png' "$n")"); done
  montage "${files[@]}" -tile 4x4 -geometry +0+0 -background none -quality 92 "$out/k2-bare-$i.webp"
}
case ${1:-all} in
  all) render bare 768 12; render front 256 24; render rear 256 24;;
  page) page "$2";exit;;
  pack) ;;
  *) exit 1;;
esac
for i in 0 1 2 3; do page "$i"; done
montage bare/??.png -tile 8x8 -geometry 256x256+0+0 -background none -quality 90 "$out/k2-bare.webp"
montage front/??.png rear/??.png -tile 8x16 -geometry +0+0 -background none -quality 99 "$out/k2-barrels.webp"
