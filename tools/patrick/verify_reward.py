"""Check native first-acquisition and already-owned reward captures."""
from pathlib import Path
from struct import unpack_from
import json,re,sys

results={}
for name,directory in zip(('firstAcquisition','alreadyOwned'),sys.argv[1:3]):
 root=Path(directory);log=(root/'probe.log').read_text();ram=(root/'ram.bin').read_bytes()
 r8=lambda a:ram[(a&0x7fffff)^3]
 r16=lambda a:r8(a)*256+r8(a+1)
 r32=lambda a:unpack_from('<I',ram,a&0x7fffff)[0]
 play=int(re.findall(r'BOOT f=\d+ p=([0-9a-f]+) scene=49 room=7 stage=2',log)[-1],16)
 player=r32(play+0x1ccc);patrick=int(re.findall(r'pat=([0-9a-f]+) state=9',log)[-1],16)
 values=dict(iceArrowInventory=r8(0x801e6ef0+0x73),patrickPhase=r32(patrick+0x1b0),playerCutsceneAction=r8(player+0x394),activeCamera=r16(play+0x810),message=r16(play+0x16810),sequence=r8(0x801fc914),font99=r16(0x800a5fe0+0x132cd0+198),encounters=r8(0x801e6ef0+0xf59),rewards=r8(0x801e6ef0+0xf5a))
 assert values==dict(iceArrowInventory=3,patrickPhase=9,playerCutsceneAction=0,activeCamera=0,message=0,sequence=0x66,font99=0x1c7,encounters=4,rewards=3),values
 native_gift=bool(re.search(r'msg=26 ',log));assert native_gift==(name=='firstAcquisition')
 memory=[int(v)for v in re.search(r'MEMORY samples=(\d+) minFree=(\d+) minLargest=(\d+) arenaFailures=(\d+) objectOverflowFrames=(\d+) maxObjectsBytes=(\d+) objectCapacity=(\d+)',log).groups()]
 assert memory[0]>10 and memory[3:5]==[0,0] and memory[5]<=memory[6]
 values.update(nativeIceArrowGiftShown=native_gift,memory=dict(zip(('samples','minArenaFree','minArenaLargest','arenaFailures','objectOverflowFrames','maxObjectsBytes','objectCapacity'),memory)),passed=True)
 results[name]=values
Path(sys.argv[3]).write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
