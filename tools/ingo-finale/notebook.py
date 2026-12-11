"""Append Ingo to the already extended PAL notebook (21 existing people).

Keep the third juggler's row, all original event numbers, portraits and flags.
Only the person lookups use new 22-entry tables; quest-event lookups stay put.
The new native notification uses the original queue, sound and save machinery.
"""
from struct import pack,pack_into,unpack_from

FLAG=0x6380
EVENT=55

def install(b,description,notification,portrait):
    code=b.code; original=bytes(code)
    def word(at,old,new):
        assert unpack_from('>I',code,at)[0]==old,(hex(at),hex(unpack_from('>I',code,at)[0]))
        pack_into('>I',code,at,new)
    # These bytes belong to the previous notebook extension's unused reserve.
    assert code[0x117f24:0x118000]==bytes(0xdc)
    assert code[0x117cf0:0x117d10]==bytes(32)
    person_flags=bytes(code[0x117d90:0x117d90+42])+pack('>H',FLAG)
    person_text=bytes(code[0x117e58:0x117e58+42])+pack('>H',description)
    code[0x117f40:0x117f6c]=person_flags
    code[0x117f70:0x117f9c]=person_text
    # A person entry with a description, without inventing a timed side quest.
    pack_into('>H',code,0x117cf0,0x9999)
    # Additional portrait in the existing, independently loaded UI texture file.
    ui=bytearray(b.r.read(31));oldstart,oldend=b.r.entries[31][:2]
    assert (oldstart,oldend)==(0xa5aa10,0xa610e0)
    assert len(portrait)==2048
    pack_into('>I',code,0x117f24,0x08000000|len(ui));ui.extend(portrait)
    b.place(31,ui,grow=False)
    newend=b.r.entries[31][1]
    assert newend<=b.r.entries[32][0]
    word(0xca7b0,0x3c0a00a6,0x3c0a0000|((newend+0x8000)>>16))
    word(0xca7c4,0x254a10e0,0x254a0000|(newend&65535))
    # DrawRows and the selected-person test; do not shift native event indices.
    word(0xc7830,0x2739dd70,0x27390000|((0x800a5fe0+0x117f40)&65535))
    word(0xcaa40,0x95420000,0x954201b0)
    # Only the photo/person-description branch changes; event descriptions remain.
    word(0xcaca4,0x94a5de38,0x94a50000|((0x800a5fe0+0x117f70)&65535))
    for at,old,new in [(0xc77ec,0x240e0015,0x240e0016),
                        (0xc77f0,0x2841000d,0x2841000e),
                        (0xca288,0x28410011,0x28410012),
                        (0xcad10,0x2b010011,0x2b010012)]:word(at,old,new)
    # Preserve the new acquaintance across Song of Time, like native people.
    mask=unpack_from('>H',code,0x121bb0+99*2)[0]
    pack_into('>H',code,0x121bb0+99*2,mask|0xc000)
    # Exact padding at the ends of the native 55-entry arrays: no new global RAM.
    assert code[0x122006:0x122008]==bytes(2)
    assert code[0x122076:0x122078]==bytes(2)
    pack_into('>H',code,0x122006,notification)
    pack_into('>H',code,0x122076,FLAG)
    assert code[0x117804:0x117cf0]==original[0x117804:0x117cf0]
    assert code[0x117ed0:0x117f24]==original[0x117ed0:0x117f24]
    return {'peopleBefore':21,'peopleAfter':22,'newPersonIndex':21,
            'nativeNotificationEvent':EVENT,'weekEventFlag':hex(FLAG),
            'originalPeopleAndPortraitsPreserved':True,'UIExtraRAM':2048,
            'descriptionId':description,'notificationId':notification}
