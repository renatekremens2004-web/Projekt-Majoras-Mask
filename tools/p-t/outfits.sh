#!/usr/bin/env bash
# Colour-map the existing woven material. Draw low resolution seams and letters.
set -euo pipefail
cd "$(dirname "$0")/../../assets/P-T-Modellprobe"
source_tex=../Joko-Klaas-Modellprobe/Quellen/Bond/img_0065B.png
for id in P T; do
  if [[ $id = P ]]; then
    dark='#6c111d'; mid='#d3212a'; light='#ff5540'; rib='#791828'
    leg='#a31d30'; hem='#5b1928'
    letter='rectangle 43,13 45,21 rectangle 43,13 49,14 rectangle 48,14 50,17 rectangle 44,17 49,18 rectangle 42,20 46,21'
  else
    dark='#082961'; mid='#1550b6'; light='#469afa'; rib='#102f69'
    leg='#16428d'; hem='#112554'
    letter='rectangle 42,13 50,14 rectangle 42,13 43,16 rectangle 49,13 50,16 rectangle 45,14 47,20 rectangle 44,20 48,21'
  fi
  function map_cloth_tone() {
    magick "$source_tex" -colorspace gray -level 0%,21% -colorspace sRGB \
      \( -size 1x128 gradient:"$1-$2" -size 1x128 gradient:"$2-$3" -append \) -clut \
      -strip -depth 8 "PNG24:$4.png"
  }
  map_cloth_tone "$dark" "$mid" "$light" "$id-stoff"
  map_cloth_tone "$hem" "$leg" "$mid" "$id-hose"
  magick "$id-stoff.png" -resize '64x64!' -fill "$rib" -draw 'rectangle 0,58 63,63' \
   -fill "$light" -draw 'rectangle 0,59 63,59' \
   -fill "$dark" -draw 'polygon 20,0 43,0 38,5 32,10 25,6' \
   -fill '#161f31' -draw 'polygon 24,0 40,0 32,7' \
   -fill "$hem" -draw 'rectangle 30,7 33,63 line 8,52 16,42 line 47,42 55,52' \
   -fill "$light" -draw 'line 31,8 31,62' -fill '#d5d4cb' -draw 'rectangle 31,8 32,11' \
   +antialias -fill "$dark" -draw "translate 1,1 $letter" -fill '#fff2d6' -draw "$letter" \
   +dither -posterize 32 -strip -depth 8 "PNG24:$id-jacke.png"
  magick "$id-stoff.png" -fill "$rib" -draw 'rectangle 0,0 31,4 rectangle 0,28 31,34' \
    -fill '#efe9dc' -draw 'rectangle 0,29 31,31 rectangle 0,33 31,33' \
    -strip -depth 8 "PNG24:$id-arm.png"
  magick "$id-stoff.png" -fill "$rib" -draw 'rectangle 0,0 31,6' -fill '#efe9dc' -draw 'rectangle 0,4 31,4' -strip -depth 8 "PNG24:$id-bund.png"
  magick -size 8x8 xc:"$rib" -strip -depth 8 "PNG24:$id-rippe.png"
done
