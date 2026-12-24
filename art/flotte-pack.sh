#!/bin/sh
# sh art/flotte-pack.sh <model> <rendered views>   Packs one model of art/flotte.py.
set -eu
model=$1;src=$2
case $model in
 tor) convert "$src/000.png" -quality 93 assets/orion/tor.webp;;
 lordakia)
  for g in 0 1 2 3; do
   files=$(seq -f "$src/%03g.png" $((32*g)) $((32*g+31)))
   montage $files -background none -tile 8x4 -geometry +0+0 -quality 92 "assets/npc/$model-hd-$g.webp"
  done
  montage $(seq -f "$src/%03g.png" 0 127) -background none -tile 16x8 -geometry 160x160+0+0 -quality 88 "assets/npc/$model.webp";;
 *) montage $(seq -f "$src/%03g.png" 0 63) -background none -tile 8x8 -geometry +0+0 -quality 92 "assets/ships/$model.webp";;
esac
