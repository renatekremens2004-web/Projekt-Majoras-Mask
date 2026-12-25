"""Static GoldenEye character study. Run with blender -b -t 4 -P tools/p-t/modelle.py"""
from pathlib import Path
import bpy
import json
import shutil
import sys
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = ROOT / 'assets/Joko-Klaas-Modellprobe'
BOND = REFERENCE / 'Quellen/Bond'
OUT = ROOT / 'assets/P-T-Modellprobe'
MEDIA = ROOT / 'media/P-T-Modellprobe'
for path in [OUT, MEDIA]:
    path.mkdir(parents=True, exist_ok=True)
joints = json.loads((ROOT / 'tools/joko-klaas/vertex-joints.json').read_text())
vertices, uv, faces = [], [], []
for line in next(BOND.glob('*.obj')).read_text().splitlines():
    p = line.split()
    if not p:
        continue
    if p[0] == 'v':
        vertices.append(tuple(map(float, p[1:4])))
    elif p[0] == 'vt':
        uv.append(tuple(map(float, p[1:3])))
    elif p[0] == 'usemtl':
        part = int(p[1].split('-')[-1])
    elif p[0] == 'f':
        corners = [tuple(int(k)-1 for k in s.split('/')[:2]) for s in p[1:]]
        for k in range(1, len(corners)-1):
            faces.append((part, [corners[0], corners[k], corners[k+1]]))
assert len(joints) == len(vertices) == 377 and len(faces) == 712
body = {}
for line in next(BOND.glob('*.mtl')).read_text().splitlines():
    if line.startswith('newmtl '):
        part = int(line.split('-')[-1])
    elif line.startswith('map_Kd ') and part in (0,1,2,3,4,10):
        f = line.split()[1]
        shutil.copyfile(BOND/f, OUT/f)
        body[part] = Path(f).stem

def curve(x, keys):
    if x <= keys[0][0]:
        return keys[0][1]
    for (l, a), (r, b) in zip(keys, keys[1:]):
        if x <= r:
            return a + (b-a)*(x-l)/(r-l)
    return keys[-1][1]

def shape(i, name):
    """Keep the collar seam and arm clearance in the bind pose."""
    x, y, z = vertices[i]
    x += .045
    z += .122
    if i in (57,118,238,239,252,262):
        x = 0.0
    j = joints[i]
    if j == 0:
        # Keep a readable head on P. Broaden T's jaw and round the crown.
        if name == 'P':
            x *= 1.35
            z *= 1.30
            y = 1.628 + (y-1.628)*1.31
        else:
            x *= 1.07*curve(y, [(1.63,1.33), (1.69,1.34), (1.76,1.19), (1.844,1.08)])
            z *= 1.15
            if y > 1.81:
                y += .012*(y-1.81)/.035 - .008*(x/.09)**2
            y = 1.628 + (y-1.628)*1.115
    elif name == 'P':
        x *= 1.045
        z *= 1.06
    elif j in (2,3,14,15,16,17,18,19):
        # Move the elbows and wrists out together with the wider jacket.
        sign = 1 if x > 0 else -1
        dx = curve(y, [(1.05,.194),(1.24,.197),(1.40,.131),(1.56,.076)])
        x += sign*(dx + .60*(abs(x)-.242))
        z = 1.53*z + .023
    elif j in (6,7,8,9,10,11,12,13):
        axis = -.13 if j < 10 else .13
        x = (x-axis)*curve(y,[(0,1.19),(.59,1.59),(.93,1.74)]) + axis*1.54
        z *= curve(y,[(0,1.15),(.59,1.52),(.93,1.69)])
    else:
        x *= curve(y,[(.9,1.52),(1.04,1.61),(1.20,2.09),(1.29,1.97),
                      (1.42,1.52),(1.56,1.37),(1.622,1.19)])
        # Extra depth is concentrated at the front of the stomach.
        belly = curve(y,[(.9,.08),(1.03,.60),(1.18,1),(1.22,1),
                         (1.29,.87),(1.42,.51),(1.56,.18),(1.62,0)])
        z = z*(1.31 + (1.61 if z>0 else .28)*belly) + .046*belly
    # Shorten the legs more than the upper body, keeping boots and neck in place.
    shorten = .174 if name == 'P' else .168
    y -= shorten * max(0,min(1,(y-.105)/.865))
    return Vector((x,-z,y+.004316))

def face_uv(name, pos):
    # Source pixels of each feature on the straightened portrait.
    x, h, z = pos
    center = curve(h, [(1.63,-.045),(1.695,-.048),(1.744,-.046),(1.84,-.044)])
    if name == 'P':
        py = curve(h, [(1.63,255),(1.674,198),(1.697,159),(1.738,114),(1.8,37),(1.838,17)])
        width = curve(py,[(16,36),(42,54),(82,72),(114,75),(185,73),(240,51),(260,33)])
        px = 91 + max(-1,min(1,(x-center)/.071))*width
        return (px-15)/158, 1-(py-14)/246
    py = curve(h, [(1.63,279),(1.672,220),(1.697,173),(1.737,127),(1.793,65),(1.838,27)])
    mid = curve(py, [(23,126),(89,133),(153,135),(194,129),(240,123),(280,122)])
    width = curve(py,[(25,27),(44,55),(85,79),(120,84),(170,84),(208,87),(260,65),(280,45)])
    px = mid + max(-1,min(1,(x-center)/.069))*min(width, 202-mid if x > center else mid-32)
    return (px-30)/192, 1-(py-23)/264

bpy.ops.wm.read_factory_settings(use_empty=True)
mats = {}
def material(stem):
    if stem in mats:
        return mats[stem]
    m = bpy.data.materials.new(stem)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Roughness'].default_value = 1
    b.inputs['Specular IOR Level'].default_value = 0
    tex = m.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(str(OUT/(stem+'.png')))
    tex.image.pack()
    tex.interpolation = 'Closest'
    tex.extension = 'EXTEND' if '-' in stem else 'REPEAT'
    m.node_tree.links.new(tex.outputs['Color'], b.inputs['Base Color'])
    mats[stem] = m
    return m

def make(name, height, offset):
    points = [shape(i,name) for i in range(len(vertices))]
    minimum = min(v.z for v in points)
    factor = height/(max(v.z for v in points)-minimum)
    mesh = bpy.data.meshes.new(name+'-Trainingsanzug')
    mesh.from_pydata([(v-Vector((0,0,minimum)))*factor for v in points],[],
                     [[vi for vi,ti in face] for part,face in faces])
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.location.x = offset
    obj['model_height'] = height
    obj['source'] = 'P & T Das Comedy Duo / TikTok 7704408315979255072'
    obj['geometry'] = 'Projekt-Majoras-Mask / Joko-Klaas-Modellprobe'
    uvs = mesh.uv_layers.new(name='UVMap')
    slots = {}
    for poly,(part,face) in zip(mesh.polygons,faces):
        cy,cz = [sum(vertices[vi][d] for vi,ti in face)/3 for d in (1,2)]
        if part in body:
            stem = body[part]
        elif part in (5,6,7):
            stem = name+('-hose' if cy < 1.047 else '-stoff')
        elif part in (8,9):
            stem = name+('-skin' if cy >= 1.636 else '-rippe')
        elif part == 11:
            stem = name+'-bund'
        elif part == 12:
            stem = name+'-rippe'
        elif part == 13:
            is_arm = any(joints[v] in (2,3,14,16,17,19) for v,_ in face)
            stem = name+('-arm' if is_arm else '-stoff')
        elif part == 14:
            stem = name+'-jacke'
        elif cz >= -.128:
            stem = name+'-face'
        elif cy >= (1.720 if name == 'P' else 1.705):
            stem = 'P-hair' if name == 'P' else 'T-scalp'
        else:
            stem = name+'-skin'
        if stem not in slots:
            slots[stem] = len(mesh.materials)
            mesh.materials.append(material(stem))
        poly.material_index = slots[stem]
        poly.use_smooth = part>=15
        for li,(vi,ti) in zip(poly.loop_indices, face):
            x, y, z = vertices[vi]
            if part == 14:
                s = .5 if vi in (57,118,238,239,252,262) else (x+.221)/.354
                st = (s, (y-1.024)/.598)
            elif stem.endswith('-arm'):
                st = (uv[ti][0], 1-(y-1.1)/.50)
            elif part < 15:
                st = uv[ti]
            elif stem.endswith('-face'):
                st = face_uv(name, vertices[vi])
            else:
                st = ((x+.13)/.17,(y-1.63)/.214)
            uvs.data[li].uv = st
    # Keep vertex IDs and limb membership of the reference. No animation.
    for bone in sorted(set(joints)):
        group = obj.vertex_groups.new(name='Joint-%02d'%bone)
        group.add([i for i,j in enumerate(joints) if j==bone],1.,'REPLACE')
    return obj

P = make('P',1.08,-.61)
T = make('T',2.06,.40)
for obj in (P,T):
    obj.select_set(True)
bpy.context.view_layer.objects.active = P
bpy.context.view_layer.update()
for obj in (P,T):
    print(obj.name, list(obj.dimensions))
    assert abs(obj.dimensions.z-obj['model_height'])<.00001
    assert len(obj.data.polygons)==712
stem = str(OUT/'P-und-T')
bpy.ops.wm.obj_export(filepath=stem+'.obj',export_selected_objects=True,export_materials=True,path_mode='STRIP')
bpy.ops.export_scene.gltf(filepath=stem+'.glb', export_format='GLB', use_selection=True, export_animations=False)

scene = bpy.context.scene
scene.world = bpy.data.worlds.new('Studio')
scene.world.use_nodes = True
background = scene.world.node_tree.nodes.get('Background')
background.inputs[0].default_value = (.24,.305,.435,1)
background.inputs[1].default_value = .52
scene.render.engine = 'CYCLES'
scene.cycles.samples = 6 if 'test' in sys.argv else 56
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 2
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = .03
scene.cycles.adaptive_min_samples = 12
scene.cycles.sample_clamp_indirect = 1.6
scene.world.cycles.sampling_method = 'NONE'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.exposure = -.42
scene.render.resolution_percentage = 52 if 'test' in sys.argv else 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGB'
scene.render.film_transparent = False
scene.render.use_file_extension = True
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.name = 'Modellansicht'
cam.data.type = 'ORTHO'
scene.camera = cam

def frame(point, offset, scale, w, h):
    cam.location = Vector(point) + Vector(offset)
    cam.rotation_euler = (-Vector(offset)).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale = scale
    scene.render.resolution_x = w
    scene.render.resolution_y = h

def render(label):
    scene.render.filepath = str(MEDIA / (label+'.png'))
    bpy.ops.render.render(write_still=True)

for loc, power, size, color in [
        ((-3.1,-4.5,4.7),380,4.6,(1,.95,.89)),
        ((3,-3.6,2.4),165,3,(.87,.93,1)),
        ((2,2,3.8),460,2.5,(.63,.8,1)),
        ((-2,1.8,2.3),240,2.1,(1,.77,.50))]:
    bpy.ops.object.light_add(type='AREA',location=loc)
    ob = bpy.context.object
    ob.data.energy = power
    ob.data.color = color
    ob.data.shape = 'DISK'
    ob.data.size = size
    ob.rotation_euler = (Vector((0,0,1.15))-ob.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.001))
floor = bpy.context.object
floor.name = 'Studio'
fmat = bpy.data.materials.new('Schiefer')
fmat.use_nodes=True
bs = fmat.node_tree.nodes.get('Principled BSDF')
bs.inputs['Base Color'].default_value=(.085,.124,.172,1)
bs.inputs['Roughness'].default_value=.86
floor.data.materials.append(fmat)
bpy.ops.object.select_all(action='DESELECT')
for ob in (P,T):
    ob.select_set(True)
bpy.context.view_layer.objects.active = P
frame((.10,0,1.04), (0,-6,.24), 2.38, 1320,1320)
for area in bpy.context.screen.areas:
    if area.type == 'VIEW_3D':
        area.spaces.active.region_3d.view_perspective='CAMERA'
        area.spaces.active.shading.type='SOLID'
        area.spaces.active.shading.color_type='TEXTURE'
        area.spaces.active.overlay.show_overlays=False
for img in bpy.data.images:
    if img.packed_file:
        img.filepath = '//' + Path(img.filepath).name
        for packed in img.packed_files:
            packed.filepath = img.filepath
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=stem+'.blend', compress=True, relative_remap=False)
floor.hide_render = True
for ob in (P,T):
    center = ob.matrix_world @ (sum((v.co for v in ob.data.vertices[265:]),Vector())/112)
    center.z = ob.dimensions.z - (.087 if ob==P else .149)
    frame(center,(0,-4,.04),.30 if ob==P else .46,840,840)
    render(ob.name+'-Detail')
floor.hide_render = False
frame((.10,0,1.043),(0,-7,.16),2.34,1400,1400)
render('P-und-T')
frame((.10,0,1.04),(3,-6,.97),2.42,1240,1240)
render('Dreiviertel')
# Klaas belongs only to the reference still and is never part of a P & T export.
with bpy.data.libraries.load(str(REFERENCE/'Joko-und-Klaas-Bond.blend'), link=False) as (src, dest):
    dest.objects = ['Klaas']
K = dest.objects[0]
scene.collection.objects.link(K)
K.location = (K.scale.x*.045,-K.scale.y*.122,0)
P.location.x = -.74
T.location.x = 1.16
bpy.context.view_layer.update()
print('Reference',K.name, list(K.dimensions))
assert abs(K.dimensions.z-1.73)<.001
frame((.39,0,1.03),(0,-7,.16),3.4,1800,1320)
render('Groessenvergleich')
