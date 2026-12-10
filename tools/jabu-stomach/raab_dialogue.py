"""Install Raab's German parody dialogue through the existing PAL message system."""
import re
from struct import pack, pack_into, unpack_from

from build_native import HERE
from quest_dialogue import text_body

TEXT = (
    "Jaa, meine Damen und Herren. Ich bin hier in so einer Art Wal. "
    "Von außen war der deutlich größer. Innen eher Einzimmerwohnung. "
    "Aber gut, zentrale Lage, fließend Wasser. "
    "Und da liegt ein Tintenfisch. Der ist vermutlich schon länger hier. "
    "Hör mal, wenn du den Ausgang findest, sag Bescheid. "
    "Ich habe mit dem Vermieter noch ein Hühnchen zu rupfen."
)


def install(builder):
    bank, table = builder.r.read(41), builder.r.read(46)
    font = (HERE.parent/'joko-klaas/font_widths.h').read_text()
    font = font.split('sNESFontWidths[160] = {')[1].split('}')[0]
    widths = [int(float(s)*.75) for s in re.findall(r'([0-9.]+)f',re.sub(r'/\*.*?\*/|//[^\n]*','',font,flags=re.S))]
    used = {unpack_from('>H',table,at)[0] for at in range(0,len(table),8)}
    text_id = next(n for n in range(0x2f80,0x2fc0) if n not in used)
    output, index = bytearray(),bytearray()
    for at in range(0,len(table)-8,8):
        current,style,start,end = unpack_from('>HHI4xI',table,at)
        old = bank[start&0xffffff:end&0xffffff]
        if current == 0x2937:
            header = old[:11]
        if current == 0xfffc:
            message = header+text_body(TEXT,widths)
            index.extend(pack('>HHI',text_id,0,0x07000000|len(output)))
            output.extend(message.ljust((len(message)+3)&~3,b'\0'))
        index.extend(pack('>HHI',current,style,0x07000000|len(output)))
        output.extend(old)
    index.extend(pack('>HHI',0xffff,0,0x07000000|len(output)))
    old_vrom = builder.r.entries[46][:2]
    new_vrom = builder.place(46,index,compress=False)
    for off,opcode,which in ((0xb2c74,0x3c070000,0),(0xb2ca0,0x24e70000,0),
                             (0xb2c98,0x3c0e0000,1),(0xb2c9c,0x25ce0000,1)):
        high = opcode>>26==15
        value = lambda n: (((n+0x8000)>>16) if high else n)&0xffff
        assert unpack_from('>I',builder.code,off)[0] == opcode|value(old_vrom[which])
        pack_into('>I',builder.code,off,opcode|value(new_vrom[which]))
    return text_id,output
