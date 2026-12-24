#!/bin/sh
# sh art/buehne.sh <work folder>   Large turntables of all own ships for the shipyard.
set -eu
for id in phoenix liberator nostromo bigboy; do
 BUEHNE=1 SAMPLES=${SAMPLES:-22} python3 art/flotte.py $id "$1/b_$id"
 montage "$1/b_$id"/*.png -background none -tile 6x4 -geometry +0+0 -quality 90 "assets/ships/buehne-$id.webp"
done
