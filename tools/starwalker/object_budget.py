"""Repair the existing object-pool hook and reserve room for heavy temple banks.
Only Snowhead, inverted Stone Tower and the already-special Great Bay get 1600 KiB.
All other native scene budgets and the real Object_InitContext continuation remain.
"""
from struct import unpack_from,pack_into
BASE=0x800a5fe0
HOOK=0x8012f7b8-BASE
CAVE=0x130214
RETURN=0x8012f7ec

def install(code):
 assert unpack_from('>2I',code,HOOK)==(0x08071290,0x34e79000)
 saved=bytes(code[CAVE:CAVE+48]);assert saved.startswith(b'Z2_HAKUGIN')and all(b==0 or 32<=b<127 for b in saved)
 jump=lambda target:0x08000000|((target>>2)&0x3ffffff)
 # v0 is the scene id; a3 already holds the stock default size in the jump delay slot.
 words=[0x24080049,0x10480007,0,0x24080021,0x10480004,0,0x24080018,0x14480002,0,0x3c070019,jump(RETURN),0]
 pack_into('>12I',code,CAVE,*words);pack_into('>I',code,HOOK,jump(BASE+CAVE))
 return {'repairedExistingHookReturn':hex(RETURN),'selectivePoolBytes':0x190000,'scenes':[0x49,0x21,0x18],'defaultBytes':0x159000,'otherNativeSceneBudgetsPreserved':True,'hookOffset':HOOK,'caveOffset':CAVE,'caveBytes':48}
