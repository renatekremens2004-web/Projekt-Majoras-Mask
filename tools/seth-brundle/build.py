"""Adapt supplied GoldenEye mesh and supplied Brundle photograph, without generated art."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance
from scipy.ndimage import distance_transform_edt

ROOT = Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser()
ap.add_argument('portrait', type=Path)
ap.add_argument('--rig', type=Path, default=ROOT / 'assets/Seth-Brundle/Modell')
ap.add_argument('--output', type=Path, default=ROOT / 'assets/Seth-Brundle/Modell')
args = ap.parse_args()
out = args.output
out.mkdir(parents=True, exist_ok=True)
src = ROOT / 'assets/Joko-Klaas-Modellprobe/Quellen/Bond'
digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
portrait = Image.open(args.portrait).convert('RGBA')
if args.portrait.resolve() != (out/'Brundle-Fotovorlage.png').resolve():
    shutil.copyfile(args.portrait, out / 'Brundle-Fotovorlage.png')

# Pad transparency with nearest real source texels to avoid edge halos.
pixels = np.array(portrait)
# A hand-traced crop mask selects existing head pixels, excluding the photo's
# shirt and jacket. Padding copies these pixels; it does not invent artwork.
head_mask = Image.new('L', portrait.size)
ImageDraw.Draw(head_mask).polygon([
    (377,0),(455,10),(516,50),(551,120),(565,200),(571,292),
    (550,356),(516,402),(475,411),(455,390),(433,410),(398,438),
    (360,452),(326,435),(294,415),(280,387),(252,380),(226,375),
    (203,369),(185,348),(183,317),(195,299),(179,274),(166,227),
    (163,180),(170,130),(185,77),(217,46),(282,20)
], fill=255)
empty = (pixels[:, :, 3] < 128) | (np.array(head_mask) == 0)
nearest = distance_transform_edt(empty, return_distances=False, return_indices=True)
pixels[empty, :3] = pixels[nearest[0][empty], nearest[1][empty], :3]
pixels[:, :, 3] = 255
photo = Image.fromarray(pixels).convert('RGB')
head_box = (157, 0, 575, 490)
photo = ImageEnhance.Brightness(photo).enhance(1.13)
photo.crop(head_box).resize((64, 128), Image.Resampling.LANCZOS).save(out / 'Brundle-Kopf.png')
# Rear and sides use the actual hair visible in the supplied photograph.
ImageEnhance.Brightness(photo.crop((495, 165, 539, 285))).enhance(.72).resize((32, 64), Image.Resampling.LANCZOS).save(out / 'Brundle-Haar.png')
photo.crop((353, 389, 391, 421)).resize((16, 16), Image.Resampling.LANCZOS).save(out / 'Brundle-Haut.png')

material_textures = {}
current = None
for line in (src / 'N64-GoldenEye007-Bond-Tuxedo.mtl').read_text().splitlines():
    if line.startswith('newmtl '):
        current = line.split()[1]
    elif line.startswith('map_Kd '):
        material_textures[current] = line.split()[1]
for path in src.glob('*.png'):
    shutil.copyfile(path, out / path.name)
for name in ('img_0063B.png', 'img_0065B.png', 'img_00810.png'):
    rgba = np.array(Image.open(src / name).convert('RGBA'))
    rgb = rgba[:, :, :3].astype(float)
    mask = ((rgb.max(2) - rgb.min(2)) < 32) & (rgb.max(2) < 145)
    gray = np.clip(48 + rgb.mean(2) * 1.45, 0, 205).astype(np.uint8)
    rgba[:, :, :3][mask] = np.repeat(gray[:, :, None], 3, 2)[mask]
    Image.fromarray(rgba).save(out / name)

verts, uv, faces = [], [], []
material = None
for line in (src / 'N64-GoldenEye007-Bond-Tuxedo.obj').read_text().splitlines():
    p = line.split()
    if not p:
        continue
    if p[0] == 'v':
        verts.append(list(map(float, p[1:4])))
    elif p[0] == 'vt':
        uv.append(list(map(float, p[1:3])))
    elif p[0] == 'usemtl':
        material = p[1]
    elif p[0] == 'f':
        entries = [tuple(int(t) - 1 for t in s.split('/')) for s in p[1:]]
        for i in range(1, len(entries) - 1):
            faces.append((material, [entries[0], entries[i], entries[i+1]]))
head_ids = {entry[0] for m, f in faces if int(m.split('-')[-1]) >= 15 for entry in f}
adapted = np.array(verts)
for i in head_ids:
    x, y, z = verts[i]
    # Retain original head topology. Broaden and lower its existing rear hair.
    back = np.clip((-.080-z)/.08, 0, 1)
    top = np.clip((y-1.77)/.06, 0, 1)
    adapted[i, 0] = -.047 + (x+.047) * (1 + .14*back + .12*top)
    adapted[i, 1] = y - .035*back*np.clip((1.83-y)/.16, 0, 1) + .008*top
    adapted[i, 2] = z - .012*back

def face_uv(v):
    x, y, z = v
    # Match chin, mouth, nose, eyes and hairline to the existing head landmarks.
    # Do not project the photograph's shirt onto the chin or neck.
    py = np.interp(y, [1.630,1.650,1.675,1.700,1.735,1.800,1.845], [428,425,344,292,214,105,1])
    cx = np.interp(y, [1.630,1.675,1.735,1.800,1.845], [348,331,330,358,383])
    px = cx + (x+.047)*2300
    return [float((px-head_box[0])/(head_box[2]-head_box[0])), float(1-py/490)]

result_faces = []
for mat, face in faces:
    is_head = int(mat.split('-')[-1]) >= 15
    xyz = np.array([verts[e[0]] for e in face])
    if is_head:
        if xyz[:,1].mean() < 1.652:
            mat = 'Brundle-Haut'
            coords = [[.5,.5] for e in face]
        elif xyz[:, 2].mean() > -.116:
            mat = 'Brundle-Foto'
            coords = [face_uv(verts[e[0]]) for e in face]
        else:
            mat = 'Brundle-Haar' if xyz[:,1].mean() > 1.645 else 'Brundle-Haut'
            coords = [[float((verts[e[0]][0]+.14)/.19),float((verts[e[0]][1]-1.62)/.23)] for e in face]
    else:
        coords = [uv[e[1]] for e in face]
    result_faces.append({'material': mat, 'vertices': [e[0] for e in face], 'uv': coords})

material_textures.update({'Brundle-Foto':'Brundle-Kopf.png','Brundle-Haar':'Brundle-Haar.png','Brundle-Haut':'Brundle-Haut.png'})
mesh = {'vertices':adapted.tolist(),'source_vertices':verts,'faces':result_faces,'materials':material_textures}
(out / 'mesh.json').write_text(json.dumps(mesh, separators=(',',':')))
for name in ('bind.json','rig-matrices.bin','vertex-joints.json','rig-report.json'):
    if (args.rig / name).resolve() != (out / name).resolve():
        shutil.copyfile(args.rig / name, out / name)
report = {
    'status':'PHOTO_ADAPTED_MODEL_READY_FOR_BLENDER',
    'portrait_sha256':digest(args.portrait),
    'mesh_source':str(src.relative_to(ROOT)),
    'source_obj_sha256':digest(src/'N64-GoldenEye007-Bond-Tuxedo.obj'),
    'vertices':len(verts),'triangles':len(faces),'head_vertices_adapted':len(head_ids),
    'body_geometry_unchanged':bool(np.array_equal(adapted[[i for i in range(len(verts)) if i not in head_ids]],np.array(verts)[[i for i in range(len(verts)) if i not in head_ids]])),
    'replacement_art_generated':False,
    'motion_source':'Original uploaded GoldenEye 007 USA; existing idle/walk extraction',
    'rom_integrated':False,
}
(out/'provenance.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
