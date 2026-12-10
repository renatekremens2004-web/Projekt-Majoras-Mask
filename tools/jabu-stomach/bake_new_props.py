import bpy,sys,json,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'brundle-labor'));from bake_native import bake
root=Path(sys.argv[sys.argv.index('--')+1]);models={};meta={}
for name,path,size,lying,budget in [('tv',next((root/'input/tv').rglob('*.obj')),26,False,250),('woody',next((root/'input/woody').rglob('*.obj')),13,True,600),('vader',root/'input/vader/DarthVader.obj',1.3,True,280)]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.wm.obj_import(filepath=str(path),forward_axis='NEGATIVE_Z',up_axis='Y');objs=[o for o in bpy.context.scene.objects if o.type=='MESH'];total=sum(sum(len(p.vertices)-2 for p in o.data.polygons)for o in objs)
 if total>budget:
  for o in objs:m=o.modifiers.new('Native prop budget','DECIMATE');m.ratio=budget/total
 graph=bpy.context.evaluated_depsgraph_get();graph.update();g=bake(objs,graph,quantize=False,units=1);vs=[v for _,f in g['faces']for v in f]
 if lying:
  for v in vs:v[:3]=[v[0],-v[2],v[1]]
 a=np.array([v[:3]for v in vs]);span=np.ptp(a,axis=0);scale=size/(max(span)if lying else span[1]);offset=np.array([(a[:,0].min()+a[:,0].max())/2,a[:,1].min(),(a[:,2].min()+a[:,2].max())/2])
 for v in vs:v[:3]=[round(x)for x in((np.array(v[:3])-offset)*scale*16)]
 models[name]=g;meta[name]={'source':path.name,'sourceTriangles':total,'nativeTriangles':len(g['faces']),'worldSize':size,'actorScale':'1/16','worldBounds':[float(x*scale)for x in span],'lying':lying};print(name,meta[name],flush=True)
(root/'props.json').write_text(json.dumps(models,separators=(',',':')));(root/'props-meta.json').write_text(json.dumps(meta,indent=2))
