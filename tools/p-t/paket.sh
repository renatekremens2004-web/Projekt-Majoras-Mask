#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
d=media/P-T-Modellprobe
magick "$d/Groessenvergleich.png" -resize '1200x880!' \
    \( "$d/P-Detail.png" "$d/T-Detail.png" -resize '440x440!' -append \) \
    -background '#121922' -gravity center +append -strip -sampling-factor 4:4:4 -quality 94 "$d/Vorschau.jpg"
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
assets=Path('assets/P-T-Modellprobe')
media=Path('media/P-T-Modellprobe')
archive=media/'P-und-T-Modellprobe.zip'
with ZipFile(archive,'w',compression=ZIP_DEFLATED,compresslevel=8) as z:
    for f in sorted(assets.rglob('*')):
        if f.is_file() and f.suffix in ('.png','.blend','.obj','.mtl','.glb','.bin','.json','.md'):
            z.write(f,f.relative_to(assets))
    for f in sorted(media.iterdir()):
        if f.suffix in ('.jpg','.png'):
            z.write(f,'Vorschau/'+f.name)
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert all(f in z.namelist() for f in ('P-und-T.glb','P-und-T.blend','N64/P.bin','N64/T.bin','Freisteller/P.png','Freisteller/T.png','Vorschau/Vorschau.jpg'))
    print(archive,len(z.namelist()),archive.stat().st_size)
PY
