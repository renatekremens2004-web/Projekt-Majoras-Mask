"""Adapt ONLY the supplied telepod6.blend. No replacement geometry.
Merge duplicates, dissolve nearly planar edges, remove fully occluded faces.
Keep all original mechanical objects/material assignments and world animation.
"""
import bpy,bmesh,json,math,sys,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
source=Path(sys.argv[-2]);out=Path(sys.argv[-1]);out.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False);scene=bpy.context.scene
objs=[bpy.data.objects[n]for n in ['01','02','03','04','05','06','Sphere']]
records=[];source_geometry=[]
for o in objs:
 o.data.calc_loop_triangles();source_geometry.append(([list(v.co)for v in o.data.vertices],[list(t.vertices)for t in o.data.loop_triangles]))
 original=len(o.data.loop_triangles);bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001)
 bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.000001)
 bmesh.ops.dissolve_limit(bm,angle_limit=math.radians(24),verts=list(bm.verts),edges=list(bm.edges),use_dissolve_boundaries=False,delimit={'MATERIAL'})
 bm.to_mesh(o.data);bm.free();o.data.update();o.data.calc_loop_triangles()
 records.append({'object':o.name,'sourceTriangles':original,'planarTriangles':len(o.data.loop_triangles)})
 print('CLEAN',records[-1],flush=True)
# A face is removed only if centre and all three near-corner samples are hidden
# from every sampled exterior/inside view, in both closed and fully-open poses.
visible=[set()for o in objs];directions=[]
for elev in[-.25,.25,.7,1.3]:
 for angle in range(0,360,30):directions.append(Vector((math.sin(math.radians(angle))*16,math.cos(math.radians(angle))*16,elev*12+2.7)))
directions += [Vector((0,-.8,z))for z in[1,2.5,4]]
for frame in[1,60]:
 scene.frame_set(frame);bpy.context.view_layer.update();verts=[];faces=[];owners=[]
 for bi,o in enumerate(objs):
  at=len(verts);verts += [o.matrix_world@v.co for v in o.data.vertices]
  for ti,t in enumerate(o.data.loop_triangles):faces.append(tuple(at+j for j in t.vertices));owners.append((bi,ti))
 tree=BVHTree.FromPolygons(verts,faces,all_triangles=True,epsilon=1e-6)
 for idx,ids in enumerate(faces):
  bi,ti=owners[idx]
  if ti in visible[bi]:continue
  vs=[verts[j]for j in ids];c=sum(vs,Vector())/3;samples=[c]+[v*.98+c*.02 for v in vs]
  found=False
  for cam in directions:
   for target in samples:
    ray=target-cam;distance=ray.length
    if distance<1e-6:continue
    hit,normal,which,dd=tree.ray_cast(cam,ray/distance,distance+1e-4)
    if hit is not None and (which==idx or(hit-target).length<.0002):found=True;break
   if found:visible[bi].add(ti);break
 print('VISIBILITY frame',frame,'kept',sum(map(len,visible)),flush=True)
# Export original vertices directly; no new model parts or surface construction.
scene.frame_set(1);bpy.context.view_layer.update();rest=[o.matrix_world.copy()for o in objs]
scale=80/5.9503378868;B=Matrix(((scale*16,0,0,0),(0,0,scale*16,0),(0,-scale*16,0,0),(0,0,0,1)))
def srgb(x):return max(0,min(255,round((12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055)*255)))
tri=[];palette={};material_info={}
for bi,o in enumerate(objs):
 o.data.calc_loop_triangles();norm=(B@rest[bi]).to_3x3().inverted().transposed()
 for ti,t in enumerate(o.data.loop_triangles):
  if ti not in visible[bi]:continue
  m=o.data.materials[t.material_index];name=m.name;node=next(n for n in m.node_tree.nodes if n.type in['BSDF_PRINCIPLED','BSDF_GLASS','EMISSION']);color=node.inputs['Base Color'if node.type=='BSDF_PRINCIPLED'else'Color'].default_value[:3]
  palette[name]=[srgb(x)for x in color];material_info[name]={'node':node.type,'linearColor':list(color),'roughness':float(node.inputs['Roughness'].default_value)if 'Roughness'in node.inputs else 1.,'metallic':float(node.inputs['Metallic'].default_value)if 'Metallic'in node.inputs else 0.}
  corners=[]
  for vi,li in zip(t.vertices,t.loops):
   v=B@rest[bi]@o.data.vertices[vi].co;n=(norm@o.data.corner_normals[li].vector).normalized();corners.append([.25,.25,*v,*n,bi])
  tri.append([name,corners])
 records[bi]['visibleTriangles']=len(visible[bi])
poses=[]
for j in range(49):
 scene.frame_set(round(1+59*j/48));bpy.context.view_layer.update();poses.append([[list(row)for row in B@o.matrix_world@rest[bi].inverted()@B.inverted()]for bi,o in enumerate(objs)])
provenance={'file':source.name,'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'operations':['merge coincident vertices','dissolve nearly planar edges (24 degrees), preserve material borders and mesh boundaries','conservative visibility culling in original closed/open poses'],'parts':records,'materials':material_info,'newGeometry':False}
(out/'pod.json').write_text(json.dumps({'triangles':tri,'palette':palette,'poses':poses,'construction':'adapted user-supplied original telepod6.blend','provenance':provenance}))
(out/'original-provenance.json').write_text(json.dumps(provenance,indent=2))
# Preserve an editable copy of the ORIGINAL parts, with planar simplification.
scene.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(out/'telepod-original-n64.blend'),compress=True)
# Store silhouette-comparison input (original and simplified, both from source).
checks={}
for frame in[1,60]:
 scene.frame_set(frame);bpy.context.view_layer.update();views={}
 for version in['original','adapted']:
  vv=[];ff=[]
  for bi,o in enumerate(objs):
   v,f=source_geometry[bi]if version=='original'else([list(v.co)for v in o.data.vertices],[list(t.vertices)for ti,t in enumerate(o.data.loop_triangles)if ti in visible[bi]])
   at=len(vv);vv += [list(o.matrix_world@Vector(p))for p in v];ff += [[at+j for j in t]for t in f]
  views[version]={'vertices':vv,'triangles':ff}
 checks[str(frame)]=views
(out/'comparison-input.json').write_text(json.dumps(checks))
print('FINAL ORIGINAL MODEL',len(tri),'triangles',flush=True)
