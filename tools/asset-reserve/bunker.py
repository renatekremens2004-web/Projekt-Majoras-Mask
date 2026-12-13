"""Preserve an unplaced source archive in unused ROM space, without a DMA entry."""
from pathlib import Path
from struct import pack
import sys,json,hashlib
T=Path(__file__).resolve().parents[1];sys.path[:0]=[str(T/'layton'),str(T/'brundle-labor')]
from build_native import Builder
src,asset,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
b=Builder(src.read_bytes());original=bytes(b.r.data);archive=asset.read_bytes()
name=b'Krabby Patty.zip';payload=b'ASSETRESERVE\0'+pack('>II',1,len(archive))+hashlib.sha256(archive).digest()+pack('>H',len(name))+name+archive
length=(len(payload)+15)&~15
used=[(e[2],e[3]or(e[2]+e[1]-e[0]))for e in b.r.entries if e[2]not in(0,0xffffffff)]
at=len(original)-length
while at>0x100000:
 if not any(original[at:at+length])and all(at+length<=a or at>=z for a,z in used):break
 at-=16
assert at>0x100000
b.r.data[at:at+len(payload)]=payload
old=Builder(original)
assert all(b.r.read(i)==old.r.read(i)for i in range(len(b.r.entries)))
assert bytes(b.r.data[:at])==original[:at] and bytes(b.r.data[at+length:])==original[at+length:]
(out/'final.z64').write_bytes(b.r.data)
r={'name':'Krabby Patty','format':'original source ZIP reserve, not instantiated','offset':at,'storedBytes':len(payload),'archiveBytes':len(archive),'archiveSHA256':hashlib.sha256(archive).hexdigest(),'allDMAFilesUnchanged':True,'newDMAEntries':0,'RAMLoaded':False,'codeROMSHA256':hashlib.sha256(original).hexdigest(),'packagedROMSHA256':hashlib.sha256(b.r.data).hexdigest()}
(out/'reserve.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
