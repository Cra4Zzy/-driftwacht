#!/bin/sh
# sh art/buehne.sh <work folder> [ship ...]   Renders and packs both sheets of the own ships:
# 24 large views for the hangar (b_) and 64 flight views (f_).
set -eu
dir=$1;shift
for id in ${*:-phoenix liberator nostromo bigboy}; do
 [ -f "$dir/b_$id/023.png" ] || BUEHNE=1 SAMPLES=${SAMPLES:-20} python3 art/flotte.py $id "$dir/b_$id"
 [ -f "$dir/f_$id/063.png" ] || SAMPLES=${SAMPLES:-18} python3 art/flotte.py $id "$dir/f_$id"
 montage "$dir/b_$id"/*.png -background none -tile 6x4 -geometry +0+0 -quality 91 "assets/ships/buehne-$id.webp"
 sh art/flotte-pack.sh $id "$dir/f_$id"
done
