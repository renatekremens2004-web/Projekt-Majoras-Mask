#!/usr/bin/env bash
# ImageMagick 7. Input is the duo's 540 x 960 event photo (see README).
set -euo pipefail
source_photo="$(realpath "$1")"
scratch="$(realpath "$2")"
model="$(realpath "$(dirname "$0")/../../assets/P-T-Modellprobe")"
cd "$scratch"
test "$(identify -format '%wx%h' "$source_photo")" = 540x960
# Undo the horizontal compression of the event graphic and straighten the glasses.
magick "$source_photo" -resize '864x960!' -crop 230x300+412+438 +repage -background none -rotate -16 +repage -crop 186x270+66+41 +repage P.png
magick "$source_photo" -resize '864x960!' -crop 228x307+636+262 +repage -background none -rotate 37 +repage -crop 236x300+82+58 +repage T.png
# Only trace pixels actually present. Keep the missing edge of T transparent.
magick P.png \( +clone -alpha opaque -fill black -colorize 100 -fill white -draw "path 'M 14,164 C 13,141 1,121 8,95 C 10,80 25,59 36,40 C 51,12 62,7 91,4 C 116,5 137,13 153,44 C 178,79 182,91 179,145 Q 185,196 178,197 L 172,199 Q 167,224 149,241 L 116,260 Q 95,269 80,266 Q 45,249 33,234 L 18,201 Q 9,199 14,164 Z'" \) -alpha off -compose CopyOpacity -composite -strip P-frei.png
magick T.png \( +clone -alpha opaque -fill black -colorize 100 -fill white -draw "path 'M 23,130 L 24,103 Q 29,77 56,48 L 95,29 Q 134,1 176,31 Q 212,50 212,104 L 225,109 L 208,136 L 209,169 L 115,294 L 95,297 L 64,282 Q 20,236 21,197 L 15,188 L 16,166 Q 9,141 21,130 Z'" \) -alpha off -compose CopyOpacity -composite -strip T-frei.png
# Mirror only the missing outer jaw for the game texture. Reflections, teeth and eyes stay in the photo.
magick T.png -flop -background none -extent 236x300-10+0 +repage mirror.png
magick T.png mirror.png -alpha off \( -size 236x300 xc:black -fill white -draw 'polygon 219,147 235,147 235,299 106,299 117,277 142,249 158,230 171,213 186,201' -blur 0x2 -alpha off \) -composite T-uv.png
# The rectangular sampling area is larger than the silhouette. Blender UVs follow the face inside it.
quantize() {
  magick "$1" +repage -crop "$2" +repage -alpha off -filter Lanczos -resize "$3!" -channel RGB -fx '(b>r*1.12&&b>0.45)||r<.015 ? u.p{w/2,j} : u' +channel +dither -posterize 32 -depth 8 -strip "PNG24:$model/$4.png"
}
quantize P.png 158x246+15+14 64x64 P-face
quantize T-uv.png 192x264+30+23 64x64 T-face
quantize P.png 65x25+64+11 32x32 P-hair
quantize P.png 32x23+78+42 16x16 P-skin
quantize T.png 41x28+108+28 32x32 T-scalp
quantize T.png 29x17+68+139 16x16 T-skin
# Keep separate, unmirrored transparent cutouts at a useful reference size.
mkdir -p "$model/Freisteller"
for id in P T; do
  magick "$id-frei.png" -background black -alpha background -resize x192 -depth 8 -strip "PNG32:$model/Freisteller/$id.png"
done
