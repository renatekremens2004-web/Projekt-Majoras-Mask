"""Reopen the delivered lab and verify its original asset transforms and contents."""
import bpy,json,sys,math
import numpy as np
from pathlib import Path
from mathutils import Matrix
ROOT=Path(__file__).resolve().parents[2]
path=Path(sys.argv[sys.argv.index('--')+1]);bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
scene=bpy.context.scene
pod=json.loads((ROOT/'assets/Telepod/pod.json').read_text());factor=80/5.9503378868*16
B=np.array([[factor,0,0,0],[0,0,factor,0],[0,-factor,0,0],[0,0,0,1.]]);inv=np.linalg.inv(B)
expected={i:[]for i in range(7)};seen={i:set()for i in range(7)}
for material,tri in pod['triangles']:
    for v in tri:
        part=v[8];key=tuple(v[2:5])
        if key not in seen[part]:seen[part].add(key);expected[part].append(inv@np.r_[key,1])
max_geometry_error=0.;max_pose_error=0.
for label in ['A','B']:
    root=bpy.data.objects['Telepod '+label+' — Originalmechanik']
    for part in range(7):
        obj=bpy.data.objects['Telepod '+label+' — Teil '+str(part)]
        other=bpy.data.objects['Telepod '+('B'if label=='A'else'A')+' — Teil '+str(part)]
        assert obj.data==other.data
        points=np.array([list(v.co)+[1]for v in obj.data.vertices]);assert points.shape==np.array(expected[part]).shape
        max_geometry_error=max(max_geometry_error,float(np.max(np.abs(points-np.array(expected[part])))))
        for sample in [0,12,24,36,48]:
            frame=round(1+59*sample/48);scene.frame_set(frame);bpy.context.view_layer.update()
            target=np.array(root.matrix_world)@inv@np.array(pod['poses'][sample][part])@B
            measured=np.array(obj.matrix_world)
            max_pose_error=max(max_pose_error,float(np.max(np.abs((points@target.T)-(points@measured.T)))))
assert max_geometry_error<1e-5 and max_pose_error<1e-5,(max_geometry_error,max_pose_error)
seth=[o for o in bpy.data.objects if o.type=='MESH'and o.name.startswith('Seth Brundle')];assert len(seth)==1 and len(seth[0].data.polygons)==1339
assert sum(len(o.data.polygons)for o in bpy.data.objects if o.type=='MESH'and o.name.startswith('Telepod A'))==13774
floor=bpy.data.objects['Boden — originaler MM-Fliesenboden'];assert len(floor.data.polygons)==12
area=sum(p.area for p in floor.data.polygons);assert abs(area-64)<.0001
ceiling=bpy.data.objects['Decke — Unterseite des vorhandenen Dachs'];assert not ceiling.hide_render
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
assert not any('Brundlefliege'in o.name or'brundlefly'in o.name.lower()for o in bpy.data.objects)
bed=bpy.data.objects['Bett — Originalmodell aus dem Gasthof'];assert len(bed.data.polygons)==43
tables=[bpy.data.objects[n]for n in ['Arbeitstisch A — Originalmodell aus dem Gasthof','Arbeitstisch B — verknuepftes Originalmodell']]
assert tables[0].data==tables[1].data and len(tables[0].data.polygons)==21
terminal=[o for o in bpy.data.objects if o.type=='MESH'and o.name.startswith('Terminal — ')];assert len(terminal)==2
for o in terminal:o.data.calc_loop_triangles()
assert sum(len(o.data.loop_triangles)for o in terminal)==350
electric=[o for o in bpy.data.objects if o.type=='MESH'and o.name.startswith('Elektrokasten — ')];assert len(electric)==1
electric[0].data.calc_loop_triangles();assert len(electric[0].data.loop_triangles)==601
scene.frame_set(1)
report={'saved_file_reopened':True,'pod_meshes_linked':True,'original_pod_vertex_max_error_m':max_geometry_error,'original_pod_pose_max_error_m':max_pose_error,'pose_samples_checked_per_part_per_instance':5,'floor_area_m2':area,'original_floor_triangles':12,'seth_model_count':len(seth),'seth_triangles':1339,'packed_images_verified':True,'ceiling_visible_in_saved_scene':True,'no_fly_corpse_added':True,'original_bed_triangles':43,'original_table_triangles':21,'tables_linked':True,'complete_terminal_meshes':len(terminal),'terminal_triangles':350,'electric_box_triangles':601}
(path.parent/'verification.json').write_text(json.dumps(report,indent=2)+'\n');print('LAB_REOPEN_VERIFIED',json.dumps(report))
