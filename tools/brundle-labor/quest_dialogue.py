"""German PAL dialogue and native message scripts for the Telepod experiment."""

import re
from struct import pack, pack_into, unpack_from

from build_native import HERE


LINES = {
    "intro": (
        "Hallo. Ich bin Brundle. Seth Brundle. Hättest du vielleicht einen kleinen Moment Zeit für mich? "
        "Ich habe hier zwei Gerätschaften, die es mir erlauben, mich von der einen Seite des Raumes … "
        "dort zu der anderen zu transportieren. In der Theorie zumindest. Ich konnte es bisher noch nicht testen. "
        "Ich nenne meine Erfindung den Telepod. Oder besser gesagt, die Telepods. "
        "Das klingt vielleicht unglaublich, und glaub mir, es war wirklich nicht leicht, an diesen Punkt "
        "zu gelangen. Ist ja auch egal, ich bin mir sicher, du wirst später alles dazu in der Zeitung lesen. "
        "Aber siehst du dieses Computerterminal da vorne? Ja? Der große klobige Kasten. "
        "Du mußt für mich mit der Tastatur die Teleportationssequenz starten. Wärst du so lieb?"
    ),
    "choice": ("Ähhh, das ist keine so gute Idee...", "Na klaro, was könnte dabei nur schiefgehen?"),
    "decline": (
        "Na gut. Es kann dich ja natürlich keiner dazu zwingen. Komm wieder, wenn du deine Meinung "
        "geändert hast. Das würde mir viel Arbeit ersparen."
    ),
    "accept": (
        "Okay, ja, klasse! Dann laß mich nur eben in den Telepod gehen, ja? Einen Moment. "
        "Sobald ich drin bin und die Tür zu ist, kann es auch schon losgehen."
    ),
    "success": (
        "Du und ich, wir haben soeben Geschichte geschrieben. Hier, das sollte dich für deine Bemühungen entlohnen."
    ),
    "thanks": (
        "Danke noch mal für deine Unterstützung! Ich fühle mich einfach prächtig! Willst du auch mal? Nein? Na gut."
    ),
    "tatl": "Ähhh, das war aber jetzt nicht unsere Schuld, oder?",
    "terminal": " ",
}

CHARACTERS = str.maketrans("ßäöüÄÖÜ", "\x96\x9a\xa8\xac\x83\x91\x95")
AWAIT_TEXT = b"\x0c"
CLOSE_TEXT = b"\x12"
DONE = b"\x10"


def encode(text):
    return text.replace("…", "...").translate(CHARACTERS).encode("latin1")


def text_body(text, widths):
    lines = [bytearray()]
    for word in encode(text).split(b" "):
        candidate = bytes(lines[-1]) + (b" " if lines[-1] else b"") + word
        if sum(widths[char - 32] for char in candidate) <= 219:
            lines[-1] = candidate
        else:
            lines.append(word)
    pages = [b"\x11".join(lines[i:i + 4]) for i in range(0, len(lines), 4)]
    return b"\x10".join(pages) + b"\x19\xbf"


def messages(index, bank):
    font = (HERE.parent / "joko-klaas/font_widths.h").read_text()
    font = font.split("sNESFontWidths[160] = {")[1].split("}")[0]
    widths = [int(float(x) * 0.75) for x in re.findall(r"([0-9.]+)f", re.sub(r"/\*.*?\*/|//[^\n]*", "", font, flags=re.S))]
    offsets = range(0, len(index) - 8, 8)
    used = {unpack_from(">H", index, offset)[0] for offset in offsets}
    empty_ids = (value for value in range(0x2FD0, 0x2FFF) if value not in used)
    ids = {key: next(empty_ids) for key in LINES}
    records = bytearray()
    content = bytearray()
    template = None

    def add(text_id, style, text):
        records.extend(pack(">HHI", text_id, style, 0x07000000 | len(content)))
        content.extend(text)

    for offset in offsets:
        text_id, style, start, end = unpack_from(">HHI4xI", index, offset)
        if text_id == 0xFFFF:
            break
        old = bank[start & 0xFFFFFF:end & 0xFFFFFF]
        if text_id == 0x2937:
            template = old[:11]
        if text_id == 0xFFFC:
            assert template is not None
            for key, text in LINES.items():
                if key == "choice":
                    body = b"\x11\xc2\x02" + b"\x11".join(map(encode, text)) + b"\x00\xbf"
                elif key == "tatl":
                    body = b"\x1e\x68\x43" + text_body(text, widths)
                else:
                    body = text_body(text, widths)
                header = template
                if key == "tatl":
                    header = b"\x08" + template[1:]
                elif key == "terminal":
                    header = b"\x05" + template[1:]
                message = header + body
                add(ids[key], 0, message.ljust((len(message) + 3) & ~3, b"\0"))
        add(text_id, style, old)
    records.extend(pack(">HHI", 0xFFFF, 0, 0x07000000 | len(content)))
    return ids, records, content


def scripts(ids):
    def begin(key):
        return pack(">BH", 0x0E, ids[key])

    def follow(key):
        return pack(">BH", 0x0F, ids[key])

    decline = follow("decline") + AWAIT_TEXT + CLOSE_TEXT + DONE
    accept = follow("accept") + AWAIT_TEXT + CLOSE_TEXT + pack(">BH", 0x24, 60) + DONE
    choice = pack(">B3h", 0x05, 0, len(decline), 0)
    intro = begin("intro") + AWAIT_TEXT + follow("choice") + AWAIT_TEXT + choice + decline + accept
    success = begin("success") + AWAIT_TEXT + CLOSE_TEXT + pack(">Bh", 0x14, 200) + DONE
    thanks = begin("thanks") + AWAIT_TEXT + CLOSE_TEXT + DONE
    tatl = begin("tatl") + AWAIT_TEXT + CLOSE_TEXT + DONE
    return ((ids["intro"], intro), (ids["success"], success), (ids["thanks"], thanks), (ids["tatl"], tatl))


def install(builder):
    rom = builder.r
    old_vrom = rom.entries[46][:2]
    ids, index, bank = messages(rom.read(46), rom.read(41))
    new_vrom = builder.place(46, index, compress=False)
    for off, opcode, which in ((0xB2C74, 0x3C070000, 0), (0xB2CA0, 0x24E70000, 0),
                               (0xB2C98, 0x3C0E0000, 1), (0xB2C9C, 0x25CE0000, 1)):
        upper = opcode >> 26 == 15
        encode_value = lambda value: (((value + 0x8000) >> 16) if upper else value) & 0xFFFF
        assert unpack_from(">I", builder.code, off)[0] == opcode | encode_value(old_vrom[which])
        pack_into(">I", builder.code, off, opcode | encode_value(new_vrom[which]))
    return scripts(ids), ids["terminal"], bank
