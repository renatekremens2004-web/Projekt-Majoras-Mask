"""Export the supplied burger; banana.py handles the COLLADA peel."""
import bpy,sys,json,shutil
from pathlib import Path
from mathutils import Vector,Matrix
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True);C=Matrix(((1,0,0),(0,0,1),(0,-1,0)))
for name,source,height in [('Burger','/tmp/patrick/burger/Krabby Patty/obj_0001_krabbypattie.obj',10)]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 if source.endswith('.obj'):bpy.ops.wm.obj_import(filepath=source)
 else:bpy.ops.wm.collada_import(filepath=source)
 obs=[o for o in bpy.data.objects if o.type=='MESH'];vs=[o.matrix_world@v.co for o in obs for v in o.data.vertices];low=Vector([min(v[i]for v in vs)for i in range(3)]);high=Vector([max(v[i]for v in vs)for i in range(3)]);factor=height/(high.z-low.z);center=Vector(((low.x+high.x)/2,(low.y+high.y)/2,low.z));parts=[]
 for o in obs:
  o.data.calc_loop_triangles();uv=o.data.uv_layers.active;group={}
  for tri in o.data.loop_triangles:
   m=o.data.materials[tri.material_index];im=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE'and n.image);texture=name+'-'+Path(im.filepath).name
   if texture not in group:
    group[texture]=[];shutil.copy2(next(Path(source).parent.glob('*.png')),out/texture)
   corners=[]
   for li in tri.loops:
    v=o.data.vertices[o.data.loops[li].vertex_index];p=C@((o.matrix_world@v.co-center)*factor);n=C@(o.matrix_world.to_3x3()@o.data.loops[li].normal);st=uv.data[li].uv;corners.append([st.x,1-st.y,p.x*16,p.y*16,p.z*16,n.x,n.y,n.z])
   group[texture].append(corners)
  parts +=[{'texture':t,'triangles':tr}for t,tr in group.items()]
 (out/(name+'.json')).write_text(json.dumps({'parts':parts,'heightWorld':height,'source':source}))
