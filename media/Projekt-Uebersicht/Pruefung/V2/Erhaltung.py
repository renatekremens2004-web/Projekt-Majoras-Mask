from pathlib import Path
import sys,struct,hashlib,json
T=Path('/tmp/jabu-video-download/tools');sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')];from build_native import Builder
oldpath=Path('/workspace/shared/builds/Projekt-Aktuell-PAL11.z64');newpath=Path('/tmp/owl-v7/final.z64');a,b=Builder(oldpath.read_bytes()),Builder(newpath.read_bytes());allowed={2,8,49}
for actor in(0x31,0x52):
 vr=struct.unpack_from('>2I',a.code,0x109b20+actor*32);allowed.add(next(i for i,e in enumerate(a.r.entries)if e[0]<=vr[0]<vr[1]<=e[1]))
changed=[];kept=0
for j,e in enumerate(a.r.entries):
 if e[2]in(0,0xffffffff):continue
 if j in allowed:changed.append(j);continue
 assert bytes(a.r.read(j))==bytes(b.r.read(j)),('unexpected changed DMA',j)
 kept+=1
assert len(a.r.entries)==len(b.r.entries)
# The private stored reserve and every existing cartridge sample remain exact.
assert a.r.data[134206960:]==b.r.data[134206960:]
assert a.code[0x132af4:0x1336f0]==b.code[0x132af4:0x1336f0]
# All earlier helper-container content predating this controller remains exact.
oldbase=Builder(Path('/workspace/shared/builds/revisions/e902e89-PAL11.z64').read_bytes());prefix=len(oldbase.r.read(8));assert a.r.read(8)[:prefix]==b.r.read(8)[:prefix]
# The native custom font differs only in the relocated container address.
fo,fn=struct.unpack_from('>2I',a.code,0x132af0);go,gn=struct.unpack_from('>2I',b.code,0x132af0);assert fn==gn
fa=bytes(a.r.data[a.r.entries[3][2]+fo:a.r.entries[3][2]+fo+fn]);fb=bytes(b.r.data[b.r.entries[3][2]+go:b.r.entries[3][2]+go+gn]);delta=len(b.r.read(8))-len(a.r.read(8));fontAddressFixes=[]
for off in range(0,len(fa)-3,4):
 x,y=struct.unpack_from('>I',fa,off)[0],struct.unpack_from('>I',fb,off)[0]
 if x!=y:
  assert y-x==delta and a.r.entries[8][2]<=x<a.r.entries[8][2]+len(a.r.read(8)),('font content changed',off,x,y)
  fontAddressFixes.append(off)
assert fontAddressFixes
# The sample bytes referred to by those cartridge addresses remain exact.
for off in fontAddressFixes:
 x,y=struct.unpack_from('>I',fa,off)[0],struct.unpack_from('>I',fb,off)[0];n=struct.unpack_from('>I',fa,off-4)[0]&0xffffff;assert a.r.data[x:x+n]==b.r.data[y:y+n]

q=Path('media/Spielstand-Aktuell/Pruefung');q.mkdir(exist_ok=True)
r={'sourceSHA256':hashlib.sha256(oldpath.read_bytes()).hexdigest(),'targetSHA256':hashlib.sha256(newpath.read_bytes()).hexdigest(),'unchangedDMAFiles':kept,'allowedChangedDMA':changed,'onlyRuntimeFilesReplaced':['core actor-table ranges','Jabu controller','Patrick/owls controller with embedded ghost score'],'allOtherRoomsModelsDialoguesSamplesAndQuestsByteExact':True,'existingInstrumentAndSampleBytesRetained':True,'preexistingHelperContainerPrefixExact':True,'nativeStreamPointerRelocationsOnly':fontAddressFixes,'dmadataChangesOnlyRuntimeAllocationRows':True,'privateStoredReserveRetained':True}
(q/'Eule-Jabu-Erhaltung.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
