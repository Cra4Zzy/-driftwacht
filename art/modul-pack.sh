#!/bin/sh
# sh art/modul-pack.sh <folder with i_<id> views>   24 views per item, six columns.
set -eu
mkdir -p assets/module
for d in "$1"/i_*; do
 [ "$(ls "$d" | wc -l)" = 24 ] || continue
 id=${d##*/i_}
 montage "$d"/*.png -background none -tile 6x4 -geometry +0+0 -quality 90 "assets/module/$id.webp"
done
