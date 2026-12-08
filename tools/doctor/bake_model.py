import bpy,math,json,struct,os,zipfile,io
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
ROOT=Path(os.environ.get('DOCTOR_WORK','/tmp/majoras-merz-doctor-bake'));ROOT.mkdir(parents=True,exist_ok=True)
ASSETS=Path(__file__).resolve().parents[2]/'assets/Doctor-in-Termina'
if (ROOT/'original.blend').exists():bpy.ops.wm.open_mainfile(filepath=str(ROOT/'original.blend'))
else:
 model=ROOT/'eleventh-doctor/model';model.mkdir(parents=True,exist_ok=True)
 with zipfile.ZipFile(ASSETS/'Quellen/eleventh-doctor.zip')as outer:
  with zipfile.ZipFile(io.BytesIO(outer.read('source/11th.zip')))as inner:
   for name in inner.namelist():
    target=(model/name).resolve();assert target.is_relative_to(model.resolve())
   inner.extractall(model)
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 bpy.ops.import_scene.fbx(filepath=str(model/'11th.fbx'))
 bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'original.blend'))
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.animation_data_clear();arm.data.pose_position='REST'
active=['Hips','Spine','Spine1','Spine2','Neck','Head','LeftShoulder','LeftArm','LeftForeArm','LeftHand','RightShoulder','RightArm','RightForeArm','RightHand','LeftUpLeg','LeftLeg','LeftFoot','RightUpLeg','RightLeg','RightFoot']
names=['mixamorig:'+s for s in active];bn={n:i for i,n in enumerate(names)}
triangles=[];allpoints=[];source_count=0;report={};images={}
for o in list(bpy.data.objects):
 if o.type!='MESH':continue
 key=next((k for k in['Bowtie','Eye_Reflection','Eye','Hands','Head','Jacket','Pants','Shirt','Shoes','Teeth','Tongue']if 'Doctor_'+k+'_D' in o.name),None)
 if key in['Eye_Reflection','Teeth','Tongue']or key is None:bpy.data.objects.remove(o,do_unlink=True);continue
 target={'Bowtie':48,'Eye':48,'Hands':140,'Head':650,'Jacket':350,'Pants':220,'Shirt':110,'Shoes':120}[key]
 count=sum(len(p.vertices)-2 for p in o.data.polygons);source_count+=count
 bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('N64 silhouette reduction','DECIMATE');mod.ratio=min(1,target/max(1,count));mod.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier=mod.name)
 im=bpy.data.images.load(str(ROOT/'eleventh-doctor/model'/('Doctor_'+key+'_D.jpg')),check_existing=True);images[key]=str(ROOT/'eleventh-doctor/model'/('Doctor_'+key+'_D.jpg'))
 mat=bpy.data.materials.new('Doctor_'+key);mat.use_nodes=True;bs=mat.node_tree.nodes.get('Principled BSDF');tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im;mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.9;o.data.materials.clear();o.data.materials.append(mat)
 o.data.calc_loop_triangles();uv=o.data.uv_layers.active;transform=arm.matrix_world.inverted()@o.matrix_world;normal=transform.to_3x3().inverted().transposed();points=[]
 for v in o.data.vertices:
  weights={}
  for g in v.groups:
   name=o.vertex_groups[g.group].name;b=arm.data.bones.get(name)
   while b and b.name not in bn:b=b.parent
   if b:weights[bn[b.name]]=weights.get(bn[b.name],0)+g.weight
  joint=max(weights,key=weights.get)if weights else bn['mixamorig:Head'];pos=transform@v.co;allpoints.append((pos.copy(),joint));points.append((list(pos),joint))
 for t in o.data.loop_triangles:
  corners=[]
  for li in t.loops:
   loop=o.data.loops[li];v=o.data.vertices[loop.vertex_index];pos,j=points[loop.vertex_index];n=(normal@v.normal).normalized();u=uv.data[li].uv;corners.append([u.x,1-u.y,*pos,*n,j])
  triangles.append([key,corners])
 report[key]=len(o.data.loop_triangles)
arm.data.pose_position='POSE';bpy.context.view_layer.update();lo=min(p.y for p,j in allpoints);hi=max(p.y for p,j in allpoints);scale=68/(hi-lo)*16;S=Matrix.Diagonal((scale,scale,scale,1));S[1][3]=-lo*scale;Si=S.inverted();raw=bytearray()
def rotate(name,axis,angle):
 b=arm.pose.bones['mixamorig:'+name];v=arm.data.bones[b.name].matrix_local.to_3x3().inverted()@Vector(axis);b.rotation_mode='QUATERNION';b.rotation_quaternion=Quaternion(v,angle)
def pose(kind,f,count):
 t=f/count*2*math.pi
 for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
 rotate('LeftArm',(0,0,1),-math.radians(77));rotate('RightArm',(0,0,1),math.radians(77))
 rotate('LeftForeArm',(1,0,0),-.1);rotate('RightForeArm',(1,0,0),-.1)
 if kind=='walk':
  for side,phase in[('Left',t),('Right',t+math.pi)]:
   swing=math.sin(phase);knee=.06+max(0,-swing)*.65;rotate(side+'UpLeg',(1,0,0),-.42*swing);rotate(side+'Leg',(1,0,0),knee);rotate(side+'Foot',(1,0,0),-.25*knee)
   # Keep hands down while their shoulder swings gently with the opposite leg.
   pb=arm.pose.bones['mixamorig:'+side+'Arm'];v=arm.data.bones[pb.name].matrix_local.to_3x3().inverted()@Vector((1,0,0));pb.rotation_quaternion=pb.rotation_quaternion@Quaternion(v,.22*swing)
  rotate('Spine2',(0,1,0),.035*math.sin(t));arm.pose.bones['mixamorig:Hips'].location.y=.01*math.sin(t*2)
 else:
  rotate('Spine2',(1,0,0),.012*math.sin(t));rotate('Head',(0,1,0),.035*math.sin(t));
  if kind=='look':rotate('Head',(1,0,0),-.20)
 bpy.context.view_layer.update()
 delta=[arm.pose.bones[n].matrix@arm.data.bones[n].matrix_local.inverted()for n in names];ground=lo-min((delta[j]@v).y for v,j in allpoints)
 for D in delta:
  D=D.copy();D[1][3]+=ground;D=S@D@Si;fixed=[round(D[row][col]*65536)for col in range(4)for row in range(4)];raw.extend(struct.pack('>16H16H',*[(x>>16)&65535 for x in fixed],*[x&65535 for x in fixed]))
for kind,count in[('idle',48),('walk',32),('look',48)]:
 for f in range(count):pose(kind,f,count)
for key,corners in triangles:
 for p in corners:p[2]*=scale;p[3]=(p[3]-lo)*scale;p[4]*=scale
(ROOT/'doctor-geometry.json').write_text(json.dumps({'triangles':triangles,'textures':images,'bones':names,'scale':scale}));(ROOT/'doctor-rig.bin').write_bytes(raw)
pose('idle',0,48)
for image in bpy.data.images:
 if image.source=='FILE'and image.has_data:image.pack()
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'doctor-reduced.blend'))
report.update(total=sum(report.values()),sourceTriangles=10740,activeBones=len(names),frames=128,rigBytes=(ROOT/'doctor-rig.bin').stat().st_size);(ROOT/'model-report.json').write_text(json.dumps(report,indent=2));print(report)
# Render a readable reference for inspecting face, body proportions and arm position.
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=16;scene.cycles.use_denoising=False;scene.render.resolution_x=1000;scene.render.resolution_y=1000;scene.render.resolution_percentage=100;scene.world.color=(.2,.2,.2)
mesh=[o for o in bpy.data.objects if o.type=='MESH'];vv=[o.matrix_world@Vector(v)for o in mesh for v in o.bound_box];mins=Vector([min(v[k]for v in vv)for k in range(3)]);maxs=Vector([max(v[k]for v in vv)for k in range(3)]);center=(mins+maxs)/2;h=maxs.z-mins.z
bpy.ops.object.camera_add(location=center+Vector((h*.65,-h*1.7,h*.15)));cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=h*1.25;scene.camera=cam
for loc,power,size in[(center+Vector((h,-h,h)),1800,h),(center+Vector((-h,-h,h*.4)),1100,h)]:
 bpy.ops.object.light_add(type='AREA',location=loc);l=bpy.context.object;l.data.energy=power;l.data.size=size;l.rotation_euler=(center-l.location).to_track_quat('-Z','Y').to_euler()
scene.render.filepath=str(ROOT/'doctor-reference.png');bpy.ops.render.render(write_still=True)
