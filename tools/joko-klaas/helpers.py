from struct import *
from collections import defaultdict,deque
import re,math,romio

def headers(data, segment=3):
    pending, visited = [0], set()
    while pending:
        cursor = pending.pop()
        if cursor in visited:
            continue
        visited.add(cursor)
        for offset in range(cursor, len(data) - 7, 8):
            command, count, ptr = unpack_from('>BB2xI', data, offset)
            if command == 0x14:
                break
            if command == 0x18:
                assert ptr >> 24 == segment
                for other in unpack_from('>III', data, ptr & 0xFFFFFF):
                    if other >> 24 == segment:
                        pending.append(other & 0xFFFFFF)
            yield offset, command, count, ptr

def polygon_floor(scene):
    pointer = next(ptr & 0xFFFFFF for _, cmd, _, ptr in headers(scene, 2) if cmd == 3)
    v_count, v_ptr, p_count, p_ptr = unpack_from('>H2xIH2xI', scene, pointer + 12)
    vertices = [unpack_from('>hhh', scene, (v_ptr & 0xFFFFFF) + i * 6) for i in range(v_count)]
    polys = []
    for i in range(p_count):
        _, a, b, c, nx, ny, nz, dd = unpack_from('>4H4h', scene, (p_ptr & 0xFFFFFF) + i * 16)
        if ny >= 8000:
            corners = [vertices[j & 0x1FFF] for j in (a, b, c)]
            polys.append((corners, nx, ny, nz, dd))

    def floor(x, y, z):
        hits = []
        for corners, nx, ny, nz, dd in polys:
            a, b, c = corners
            edges = [(v[0] - u[0]) * (z - u[2]) - (v[2] - u[2]) * (x - u[0])
                     for u, v in ((a, b), (b, c), (c, a))]
            if min(edges) >= -0.01 or max(edges) <= 0.01:
                hits.append((-dd * 32767 - nx * x - nz * z) / ny)
        assert hits, (x, y, z)
        return min(hits, key=lambda yy: abs(yy - y))
    return floor

def install_messages(rom, code, font_source, bank, table, ref):
    data, index = rom.read(bank), rom.read(table)
    font_text = font_source.read_text().split('sNESFontWidths[160] = {')[1].split('}')[0]
    font_text = re.sub(r'/\*.*?\*/|//[^\n]*', '', font_text, flags=re.S)
    width = [int(float(s) * .75) for s in re.findall(r'([0-9.]+)f', font_text)]
    assert len(width) == 160
    accents = str.maketrans('ßäöüÄÖÜ', '\x96\x9a\xa8\xac\x83\x91\x95')

    def encode(text):
        pages = []
        for paragraph in text.split('\n'):
            lines = ['']
            for word in paragraph.translate(accents).split():
                candidate = ' '.join(filter(None, (lines[-1], word)))
                if sum(width[ord(ch) - 32] for ch in candidate) <= 218:
                    lines[-1] = candidate
                else:
                    lines.append(word)
            if len(lines) > 4:
                split = (len(lines) + 1) // 2
                pages.extend((lines[:split], lines[split:]))
            else:
                pages.append(lines)
        assert all(1 <= len(page) <= 4 for page in pages)
        return '\x10'.join('\x11'.join(lines) for lines in pages).encode('latin1')

    content, records, seen = bytearray(), bytearray(), set()

    def add(text_id, flags, body):
        assert text_id not in seen
        seen.add(text_id)
        records.extend(pack('>HHI', text_id, flags, 0x07000000 | len(content)))
        content.extend(body)

    for offset in range(0, len(index) - 8, 8):
        text_id, kind, ptr, next_ptr = unpack_from('>HHI4xI', index, offset)
        if text_id == 0xFFFF:
            break
        assert ptr >> 24 == next_ptr >> 24 == 7
        body = data[ptr & 0xFFFFFF:next_ptr & 0xFFFFFF]
        if text_id == 0x2937:
            template = body[:11]
        if text_id == 0xFFFC:
            for new_id, text in MESSAGES.values():
                new = template + encode(text) + b'\x19\xbf'
                add(new_id, 0, new.ljust(romio.align(len(new), 4), b'\0'))
        add(text_id, kind, body)
    assert 0xFFFC in seen
    records.extend(pack('>HHI', 0xFFFF, 0, 0x07000000 | len(content)))
    write_gap(rom, bank, content)
    start_before,end_before=rom.entries[table][:2]
    end_after=write_gap(rom,table,records)
    start_after=rom.entries[table][0]
    # Native loader uses signed ADDIU pairs, including allocation length end-start.
    for off,value,before,opcode in [(ref-40,start_after,start_before,0x3c070000),
                                    (ref+4,start_after,start_before,0x24e70000),
                                    (ref-4,end_after,end_before,0x3c0e0000),
                                    (ref,end_after,end_before,0x25ce0000)]:
        word=unpack_from('>I',code,off)[0]
        expected=((before+0x8000)>>16)&65535 if opcode>>26==15 else before&65535
        assert word==opcode|expected,(hex(off),hex(word),hex(opcode|expected))
        immediate=((value+0x8000)>>16)&65535 if opcode>>26==15 else value&65535
        pack_into('>I',code,off,opcode|immediate)

def batches(faces):
    """Group neighboring triangles into the F3DEX2 32-entry vertex cache."""
    pending=dict(enumerate(tuple(tuple(v) for v in face) for face in faces))
    neighbors=defaultdict(set)
    for i,face in pending.items():
        for v in face:
            neighbors[v].add(i)
    while pending:
        vertices={}
        tris=[]
        queue=deque([next(iter(pending))])
        queued=set(queue)
        while queue:
            i=queue.popleft()
            face=pending[i]
            if len(vertices.keys() | set(face))>32:
                continue
            del pending[i]
            tris.append(tuple(vertices.setdefault(v,len(vertices)) for v in face))
            for v in face:
                for candidate in sorted(neighbors[v]):
                    if candidate in pending and candidate not in queued:
                        queue.append(candidate)
                        queued.add(candidate)
        yield list(vertices),tris

def tri_bits(a,b,c):return (a*2<<16)|(b*2<<8)|(c*2)
