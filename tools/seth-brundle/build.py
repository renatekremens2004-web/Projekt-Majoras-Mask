"""Adapt supplied GoldenEye mesh and supplied Brundle photograph, without generated art."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter
from scipy.ndimage import binary_erosion, distance_transform_edt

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
# Exclude the cut-out's thin bright rim before extending real interior texels.
empty = ~binary_erosion(~empty,iterations=4)
nearest = distance_transform_edt(empty, return_distances=False, return_indices=True)
pixels[empty, :3] = pixels[nearest[0][empty], nearest[1][empty], :3]
pixels[:, :, 3] = 255
photo = Image.fromarray(pixels).convert('RGB')
head_box = (157, 0, 575, 490)
photo = ImageEnhance.Brightness(photo).enhance(1.13)
# The source photograph contains strongly lit hair at the outer crown. Soften
# that baked highlight using a feathered selection, retaining actual hair pixels.
face_mask = Image.new('L',portrait.size)
ImageDraw.Draw(face_mask).polygon([
    (264,126),(309,112),(373,126),(423,148),(450,204),(455,292),
    (438,359),(411,401),(356,446),(316,420),(282,388),(257,343),
    (235,282),(225,215),(237,160)
],fill=255)
face_mask = np.array(face_mask.filter(ImageFilter.GaussianBlur(10)))/255
tone = .76+.24*face_mask
photo = Image.fromarray(np.uint8(np.clip(np.array(photo).astype(float)*tone[:,:,None],0,255)))
photo.crop(head_box).resize((128, 128), Image.Resampling.LANCZOS).save(out / 'Brundle-Kopf.png')
# Rear and sides use the actual hair visible in the supplied photograph.
photo.crop((205, 125, 225, 230)).resize((32, 64), Image.Resampling.LANCZOS).save(out / 'Brundle-Haar.png')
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
source_vertex_count = len(verts)
source_triangle_count = len(faces)
original_vertices = np.array(verts)
original_head_ids = set(head_ids)

# Refine only the supplied head surface, never replace it with a new primitive.
# One Loop subdivision pass adds points on the existing edges. Feature vertices
# on the face move less than scalp vertices, retaining the supplied facial mesh.
from collections import defaultdict
head_faces = [(m,f) for m,f in faces if int(m.split('-')[-1]) >= 15]
body_faces = [(m,f) for m,f in faces if int(m.split('-')[-1]) < 15]
edge_faces = defaultdict(list)
neighbors = defaultdict(set)
for _, face in head_faces:
    ids = [e[0] for e in face]
    for k in range(3):
        a,b,c = ids[k],ids[(k+1)%3],ids[(k+2)%3]
        edge_faces[tuple(sorted((a,b)))].append(c)
        neighbors[a].add(b)
        neighbors[b].add(a)
boundary = defaultdict(set)
for (a,b), opposite in edge_faces.items():
    if len(opposite) == 1:
        boundary[a].add(b)
        boundary[b].add(a)
reference = original_vertices.copy()
for i in head_ids:
    v = original_vertices[i]
    hair = v[1] > 1.775 or v[2] < -.105
    strength = 1.0 if hair else .22
    if len(boundary[i]) == 2:
        smooth = .75*v + .125*sum((original_vertices[j] for j in boundary[i]),np.zeros(3))
    elif not boundary[i]:
        n = len(neighbors[i])
        beta = 3/16 if n == 3 else 3/(8*n)
        smooth = (1-n*beta)*v + beta*sum((original_vertices[j] for j in neighbors[i]),np.zeros(3))
    else:
        smooth = v
    reference[i] = v + strength*(smooth-v)
verts = reference.tolist()
new_edges = {}
for (a,b), opposite in sorted(edge_faces.items()):
    midpoint = (original_vertices[a]+original_vertices[b])*.5
    if len(opposite) == 2:
        loop = .375*(original_vertices[a]+original_vertices[b]) + .125*(original_vertices[opposite[0]]+original_vertices[opposite[1]])
        hair = midpoint[1] > 1.775 or midpoint[2] < -.105
        midpoint += (1.0 if hair else .22)*(loop-midpoint)
    new_edges[a,b] = len(verts)
    verts.append(midpoint.tolist())
refined = []
for m, face in head_faces:
    a,b,c = [e[0] for e in face]
    ab,bc,ca = [new_edges[tuple(sorted(e))] for e in [(a,b),(b,c),(c,a)]]
    for tri in [(a,ab,ca),(b,bc,ab),(c,ca,bc),(ab,bc,ca)]:
        refined.append((m,[(v,0,0) for v in tri]))
faces = body_faces+refined
head_ids |= set(range(source_vertex_count,len(verts)))
head_triangles = np.array([[verts[e[0]] for e in f] for _,f in refined])
portrait_head_pixels = (np.array(head_mask)>0)&(np.array(portrait)[:,:,3]>=128)

def portrait_projection(v):
    x,y,z = v
    py = np.interp(y,[1.630,1.650,1.675,1.700,1.735,1.800,1.845],[428,425,344,292,214,105,1])
    cx = np.interp(y,[1.630,1.675,1.735,1.800,1.845],[348,331,330,358,383])
    return cx+(x+.047)*2300,py,cx

adapted = np.array(verts)
for i in head_ids:
    x, y, z = verts[i]
    # Reshape this refined original head: a round crown, fuller hair beside the
    # ears and a tapered jaw, rather than enlarging the skull's upper corners.
    back = np.clip((-.080-z)/.08, 0, 1)
    top = np.clip((y-1.78)/.055, 0, 1)
    side = np.clip((abs(x+.047)-.035)/.04, 0, 1)
    ear_level = max(0,1-abs(y-1.725)/.095)
    width = 1 + .06*back + .035*top + .16*side*ear_level
    jaw = np.clip((1.735-y)/.085,0,1)*(1-back)
    adapted[i, 0] = -.047 + (x+.047)*width*(1-.09*jaw)
    adapted[i, 1] = y-.035*back*np.clip((1.83-y)/.16,0,1)+.012*top
    adapted[i, 2] = z-.012*back
    if y > 1.790:
        # Match the rounded crown to the visible outline of the supplied photo.
        # The horizontal section is measured on the refined original mesh.
        _,py,cx = portrait_projection(verts[i])
        row = np.where(portrait_head_pixels[int(round(py))])[0]
        cross = []
        for a,b in [(0,1),(1,2),(2,0)]:
            p,q = head_triangles[:,a],head_triangles[:,b]
            valid = ((p[:,1]-y)*(q[:,1]-y)<=0)&(abs(q[:,1]-p[:,1])>1e-8)
            t = (y-p[valid,1])/(q[valid,1]-p[valid,1])
            cross.extend((p[valid,0]+t*(q[valid,0]-p[valid,0])).tolist())
        if len(row)>1 and len(cross)>1:
            left,right = min(cross),max(cross)
            extent = (right+.047) if x>=-.047 else (-.047-left)
            if extent > .001:
                photo_center = (row[0]+row[-1])*.5
                photo_radius = (row[-1]-row[0])*.5/2300
                fitted = -.047+(photo_center-cx)/2300+(x+.047)/extent*photo_radius
                # Keep the rounded subdivided surface; a partial fit avoids
                # turning the photographed curl outline into coarse corners.
                blend = .30*np.clip((y-1.790)/.038,0,1)
                adapted[i,0] = (1-blend)*adapted[i,0]+blend*fitted
    # Goldblum's nose is more prominent than the original Bond head's nose.
    nose = max(0,1-abs(x+.047)/.025)*max(0,1-abs(y-1.700)/.028)*np.clip((z+.045)/.027,0,1)
    adapted[i, 2] += .008*nose

def face_uv(v):
    # Match chin, mouth, nose, eyes and hairline to the existing head landmarks.
    # Do not project the photograph's shirt onto the chin or neck.
    px,py,_ = portrait_projection(v)
    return [float((px-head_box[0])/(head_box[2]-head_box[0])), float(1-py/490)]

def scalp_uv(v):
    x,y,z = v
    return [.5+np.arctan2(x+.047,z+.12)/(2*np.pi),(y-1.61)/.25]

result_faces = []
for mat, face in faces:
    is_head = int(mat.split('-')[-1]) >= 15
    xyz = np.array([verts[e[0]] for e in face])
    if is_head:
        mat = 'Brundle-Atlas'
        coords = [scalp_uv(verts[e[0]]) for e in face]
        if max(c[0] for c in coords)-min(c[0] for c in coords) > .5:
            coords = [[u+1 if u<.5 else u,v] for u,v in coords]
    else:
        coords = [uv[e[1]] for e in face]
    result_faces.append({'material': mat, 'vertices': [e[0] for e in face], 'uv': coords})

# Bake the supplied photo and supplied photo's hair onto ONE continuous head
# atlas. Feathering the projection removes the former face/hair material seam.
# Every output color samples or blends supplied photograph pixels only.
size = 256
atlas = np.zeros((size,size,3),float)
covered = np.zeros((size,size),bool)
photo_pixels = np.array(photo).astype(float)
skin_color = photo_pixels[390:420,355:390].mean(axis=(0,1))
def sample_photo(px,py):
    px = np.clip(px,0,photo.width-1.001)
    py = np.clip(py,0,photo.height-1.001)
    ix,iy = px.astype(int),py.astype(int)
    fx,fy = (px-ix)[:,None],(py-iy)[:,None]
    return (photo_pixels[iy,ix]*(1-fx)+photo_pixels[iy,ix+1]*fx)*(1-fy)+(photo_pixels[iy+1,ix]*(1-fx)+photo_pixels[iy+1,ix+1]*fx)*fy
def smoothstep(t):
    t = np.clip(t,0,1)
    return t*t*(3-2*t)
for face in result_faces:
    if face['material'] != 'Brundle-Atlas':
        continue
    points = np.array(face['uv'])*size
    lo,hi = np.floor(points.min(0)).astype(int),np.ceil(points.max(0)).astype(int)
    if hi[1]<0 or lo[1]>=size:
        continue
    xx,yy = np.meshgrid(np.arange(lo[0],hi[0]+1),np.arange(max(0,lo[1]),min(size-1,hi[1])+1))
    grid = np.column_stack((xx.ravel()+.5,yy.ravel()+.5))
    matrix = np.column_stack((points[1]-points[0],points[2]-points[0]))
    if abs(np.linalg.det(matrix))<1e-8:
        continue
    bary = (grid-points[0])@np.linalg.inv(matrix).T
    good = (bary[:,0]>=-1e-6)&(bary[:,1]>=-1e-6)&(bary.sum(1)<=1.000001)
    if not good.any():
        continue
    b = bary[good]
    weights_uv = np.column_stack((1-b.sum(1),b))
    ref = weights_uv@np.array([verts[i] for i in face['vertices']])
    pxpy = np.array([face_uv(v) for v in ref])
    face_colors = sample_photo(head_box[0]+pxpy[:,0]*(head_box[2]-head_box[0]),(1-pxpy[:,1])*490)
    theta = np.arctan2(ref[:,0]+.047,ref[:,2]+.12)
    # Sample the interior hair, excluding the photograph's bright blue rim light.
    hair_colors = sample_photo(215+8*np.cos(theta),125+105*np.clip(1-(ref[:,1]-1.61)/.25,0,1))
    front = smoothstep((ref[:,2]+.17)/.075)[:,None]
    colors = front*face_colors+(1-front)*hair_colors
    neck = (1-smoothstep((ref[:,1]-1.645)/.023))*smoothstep((ref[:,2]+.145)/.06)
    colors = colors*(1-neck[:,None])+skin_color*neck[:,None]
    gx = np.floor(grid[good,0]).astype(int)%size
    gy = size-1-np.floor(grid[good,1]).astype(int)
    atlas[gy,gx] = colors
    covered[gy,gx] = True
# Padding copies baked source texels into unused UV space for stable filtering.
near = distance_transform_edt(~covered,return_distances=False,return_indices=True)
atlas[~covered] = atlas[near[0][~covered],near[1][~covered]]
Image.fromarray(np.uint8(np.clip(atlas,0,255))).save(out/'Brundle-Atlas.png')
material_textures['Brundle-Atlas'] = 'Brundle-Atlas.png'
mesh = {'vertices':adapted.tolist(),'source_vertices':verts,'faces':result_faces,'materials':material_textures,'source_vertex_count':source_vertex_count,'head_refinement':'One Loop pass on original head faces; original body untouched','vertex_edge_origins':{str(i):list(edge) for edge,i in new_edges.items()}}
(out / 'mesh.json').write_text(json.dumps(mesh, separators=(',',':')))
for name in ('bind.json','rig-matrices.bin','rig-report.json'):
    if (args.rig / name).resolve() != (out / name).resolve():
        shutil.copyfile(args.rig / name, out / name)
weights = json.loads((ROOT/'tools/joko-klaas/vertex-joints.json').read_text())
assert len(weights) == source_vertex_count
weights.extend([0]*(len(verts)-source_vertex_count))
(out/'vertex-joints.json').write_text(json.dumps(weights)+'\n')
report = {
    'status':'PHOTO_ADAPTED_MODEL_READY_FOR_BLENDER',
    'portrait_sha256':digest(args.portrait),
    'mesh_source':str(src.relative_to(ROOT)),
    'source_obj_sha256':digest(src/'N64-GoldenEye007-Bond-Tuxedo.obj'),
    'revision':2,'source_vertices':source_vertex_count,'source_triangles':source_triangle_count,
    'vertices':len(verts),'triangles':len(faces),'head_vertices_adapted':len(head_ids),
    'head_subdivision_passes':1,'new_vertices_derived_from_original_head_edges':True,
    'head_atlas_size':[size,size],'head_atlas_source':'Only sampling and blending the supplied photograph',
    'crown_shape_reference':'Measured silhouette of the supplied photograph',
    'body_geometry_unchanged':bool(np.array_equal(adapted[[i for i in range(source_vertex_count) if i not in original_head_ids]],original_vertices[[i for i in range(source_vertex_count) if i not in original_head_ids]])),
    'replacement_art_generated':False,
    'motion_source':'Original uploaded GoldenEye 007 USA; existing idle/walk extraction',
    'rom_integrated':False,
}
(out/'provenance.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
