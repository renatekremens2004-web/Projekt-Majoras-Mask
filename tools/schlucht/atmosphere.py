"""Update the released 93d6244 PAL 1.1 patch using only its public assets."""
import argparse
import json
import os
import subprocess
import wave
from pathlib import Path
from struct import pack, pack_into, unpack_from as u

import numpy as np

from install import (ACTOR, ACTOR_ENTRY, BASE_VRAM, Builder, SCENE, SLOT, SOUTH,
                     TABLE, append, object_text, romio, sha)
from build import field_headers
from build_native import get_command, write_scene
from frozen_cast import install_cast
from install import make_room

ROOT = Path(__file__).resolve().parent
BASE = 'dfee0d4804ce7a5635ffb9af532a2c79ee64e91ae74d2ac10e9296b3a8ed7a81'
PAL = "f760c811e02b4951873a5919b3a1c84fda68e5042aa5d9f69ee8368ac72b0297"
FIELD_SCENE, FIELD_ROOM = 1331, 1332
FIELD_ACTOR, FIELD_VRAM = 0x59, 0x80e90000
SAVE_SCENE = 0x0F
FONT = 0x132a40 + 26 * 16


def compile_overlay(source, actor_id, vram, instance_bytes, out, bank=None):
    obj = out / (source.stem + '.o')
    cmd = [os.environ.get('ZIG', 'zig'), '-cc1', '-triple', 'mips-unknown-unknown',
           '-target-cpu', 'mips2', '-target-abi', 'o32', '-mfloat-abi', 'hard',
           '-target-feature', '-soft-float', '-target-feature', '+noabicalls',
           '-mrelocation-model', 'static', '-emit-obj', '-Os', '-ffreestanding',
           '-fno-jump-tables', '-o', str(obj), '-x', 'c', str(source)]
    if bank is not None:
        cmd.insert(2, '-DENCOUNTER')
    subprocess.run(cmd, check=True)
    text, symbols = object_text(obj)
    raw = bytearray(160) + text
    callbacks = ('init', 'destroy', 'update', 'draw')
    profile = append(raw, pack('>HBBIHHI4I', actor_id, 6, 0, 0x100030, 1, 0,
                               instance_bytes, *(vram + 40*j if name in symbols else 0
                                                 for j, name in enumerate(callbacks))), 16)
    bank_at = append(raw, bank, 16) if bank is not None else 0
    relocs = []
    for j, name in enumerate(callbacks):
        if name not in symbols:
            continue
        pos = j*40
        offset = bank_at-pos-16 if bank is not None else 0
        target = 160+symbols[name]
        assert 0 <= offset < 32768
        pack_into('>10I', raw, pos, 0x27bdffe0, 0xafbf001c, 0x04110001, 0,
                  0x27e60000|offset, 0x04110000|((target-pos-24)//4&65535),
                  0, 0x8fbf001c, 0x03e00008, 0x27bd0020)
        relocs.append(0x82000000 | (16 + 4*j))
    raw.extend(bytes(-len(raw) % 16))
    footer = pack('>5I', profile, len(raw)-profile, 0, 0, len(relocs))
    footer += pack(f'>{len(relocs)}I', *relocs)
    footer += bytes(-(len(footer)+4) % 16)
    raw.extend(footer+pack('>I', len(footer)+4))
    return raw, profile


def replace_dialogue(b):
    idx, text = bytearray(b.r.read(46)), bytearray(b.r.read(41))
    text_base = 0x07000000
    assert u('>H', idx, len(idx)-24)[0] == 0x2fa4
    first = u('>I', idx, len(idx)-20)[0] - text_base
    sentinel = u('>I', idx, len(idx)-12)[0] - text_base
    header = text[first:first+11]
    recognition = header + b'\x16 was ist das??\x11Warum stehst da du?\x11Warum stehst du da?!\xbf'
    warning = header + b'Renn!\xbf'
    new = recognition.ljust((len(recognition)+3)&~3, b'\0')
    second = first+len(new)
    new += warning.ljust((len(warning)+3)&~3, b'\0')
    text[first:sentinel] = new
    idx[-24:] = b''.join(pack('>HHI', tid, 0, text_base+ptr)
                         for tid, ptr in ((0x2fa4, first), (0x2fa5, second),
                                          (0xfffc, first+len(new)), (0xffff, len(text))))
    before = b.r.entries[46][1]
    for slot, raw in ((41, text), (46, idx)):
        lo, hi, phys, flag = b.r.entries[slot]
        assert not flag and lo+len(raw) <= min(v for v,*_ in b.r.entries if v>=hi)
        assert not any(b.source[phys+hi-lo:phys+len(raw)])
        b.r.data[phys:phys+len(raw)] = raw
        if len(raw)<hi-lo:
            b.r.data[phys+len(raw):phys+hi-lo] = bytes(hi-lo-len(raw))
        b.entry(slot, (lo, lo+len(raw), phys, 0))
    after = b.r.entries[46][1]
    assert (after+32768)>>16 == (before+32768)>>16
    assert u('>I', b.code, 0xb2c9c)[0] == 0x25ce0000 | (before&65535)
    pack_into('>H', b.code, 0xb2c9e, after&65535)


def bass_sample(out, strike=False):
    rate = 16000
    duration = 6.1 if strike else 38.0
    t = np.arange(round(rate*duration)) / rate
    # Two descending, detuned sub voices. Their close harmonics beat
    # irregularly as the pitch bends. Add a lower growl audible on TV speakers.
    f = 33 + 13*np.exp(-.12*t) + 1.8*np.sin(2*np.pi*.21*t)
    phase = 2*np.pi*np.cumsum(f)/rate
    drift = 2*np.pi*(1.9*t+.42*np.sin(2*np.pi*.23*t))
    body = .51*np.sin(phase)+.36*np.sin(phase+drift)
    growl = (.17*np.sin(2*phase-.8*np.sin(phase+drift))
             +.075*np.sin(3*phase+.3*np.sin(drift))
             +.045*np.sin(5*phase+.5*np.sin(drift)))
    pulse = .76+.24*np.sin(2*np.pi*(1.35*t+.063*t*t))**2
    ramp = np.clip(t/5,0,1)*np.clip((duration-t)/1.8,0,1)
    build = .40+.55*np.clip(t/27,0,1)+.14*np.sin(t*.59)**2
    pcm = ramp*pulse*build*(body+growl)
    if strike:
        # The impact follows bass playback by 27 PAL game updates.
        hit = np.maximum(0,t-1.62)
        impact = np.minimum(hit/.045,1)*np.exp(-2.2*hit)
        drop = 2*np.pi*(28*hit + 7*(1-np.exp(-6*hit)))
        lead = np.clip(t/.22,0,1)*np.clip((duration-t)/1.2,0,1)
        pcm = lead*.75*pulse*(body+growl)
        pcm += impact*(.85*np.sin(drop)+.26*np.sin(2*drop))
    name = 'Masterhand-Treffer' if strike else 'Masterhand-Verfolgung'
    wav, aif = out/(name+'.wav'), out/(name+'.aifc')
    with wave.open(str(wav), 'wb') as audio:
        audio.setparams((1, 2, rate, len(pcm), 'NONE', ''))
        audio.writeframes(np.round(30000*np.tanh(pcm*1.9)).astype('<i2').tobytes())
    subprocess.run([os.environ.get('SAMPLECONV', 'sampleconv'), 'vadpcm', wav, aif], check=True)
    raw = aif.read_bytes()
    chunks = {}
    at = 12
    while at<len(raw):
        tag, n = u('>4sI', raw, at)
        chunks[tag] = raw[at+8:at+8+n]
        at += 8+n+n%2
    app = chunks[b'APPL']
    return chunks[b'SSND'][8:], pack('>2I', *u('>2H', app, 18))+app[22:], len(t)


def install_bass(b, bank, out):
    music, length = u('>2I', bank, 384)
    stream = bytearray(b.source[music:music+length])
    # Reuse the published one-shot sample playback program, with just one
    # centred channel. Its dormant second channel is never started.
    assert stream[0:13].hex() == 'd320d532d7000390001b91002b'
    stream[6] = 1
    # Keep the channel and layer addresses stable.
    stream[10:13] = pack('>BH', 0xfb, 13)
    assert stream[31:36].hex() == 'df6cdd00d4' and stream[37:39] == bytes([0xc1,4])
    stream[32], stream[34], stream[38] = 127, 64, 6

    audio = [bass_sample(out), bass_sample(out, strike=True)]
    off, size = u('>2I', b.code, FONT)
    ab = b.r.entries[3][2]
    base = b.source[ab+off:ab+off+size]
    assert b.code[FONT+12:FONT+16] == bytes([6,0,0,0]) and base[:8] == bytes(8)
    font = bytearray(base[:32]+bytes(16)+base[32:])
    seen = set()

    def rebase(at):
        ptr = u('>I', base, at)[0]
        if ptr:
            assert 32 <= ptr < len(base)
            pack_into('>I', font, at+(16 if at>=32 else 0), ptr+16)
        return ptr

    for j in range(6):
        inst = rebase(8+4*j)
        rebase(inst+4)
        for offset in (8,16,24):
            snd = rebase(inst+offset)
            if snd and snd not in seen:
                rebase(snd+8)
                rebase(snd+12)
                seen.add(snd)

    # Reserved zero tail immediately after the released Place stream.
    physical = (music+length+15)&~15
    payload = bytearray()
    for program,(sample, book, samples) in enumerate(audio,6):
        address = physical+append(payload,sample,16)
        bo = append(font, book, 16)
        lo = append(font, pack('>4I', 0, samples, 0, samples), 16)
        so = append(font, pack('>4I', 0x08000000|len(sample), address, lo, bo), 16)
        env = append(font, pack('>6h', 1, 32700, 1000, 32700, -1, 0))
        ins = append(font, pack('>4BIIfIfIf', 0,0,127,245,env,0,0,so,.5,0,0), 16)
        pack_into('>I', font, 8+program*4, ins)
    font.extend(bytes(-len(font)%16))
    font_at = append(payload, font, 16)
    seq_at = append(payload, stream, 16)
    stream[38] = 7
    strike_at = append(payload, stream, 16)
    assert not any(b.source[physical:physical+len(payload)])
    assert all(p in (0,0xffffffff) or (q or p+y-x)<=physical or p>=physical+len(payload)
               for x,y,p,q in b.r.entries)
    b.r.data[physical:physical+len(payload)] = payload
    pack_into('>II', b.code, FONT, physical+font_at-ab, len(font))
    b.code[FONT+12] = 8
    # Four reserved cast-row words carry the two audio descriptors.
    pack_into('>I', bank, 384+32+28, physical+seq_at)
    pack_into('>I', bank, 384+64+28, len(stream))
    pack_into('>I', bank, 384+32+4*32+28, physical+strike_at)
    pack_into('>I', bank, 384+32+5*32+28, len(stream))
    return physical+seq_at


def darken_figures(bank):
    # RGBA16 palettes referenced by the CI textures of these two cast copies.
    # Addresses are relative to the original object inside the pinned build.
    # Recolor only the scene's copies and preserve each texel's alpha bit.
    palettes = {
        0: ((0x8b88, 16), (0x9c78, 16), (0xa2f8, 16), (0xa8d8, 16),
            (0xca58, 16), (0xdab8, 256)),  # Ran
        3: ((0x0000, 16), (0x0820, 16)),  # Mr. Incredible
    }
    for figure, regions in palettes.items():
        red_key, bounce, cool_g, cool_b = (15, 4, 6, 9) if figure == 0 else (15, 3, 11, 13)
        mesh = 384+u('>I', bank, 384+32+figure*32+4)[0]
        for offset, entries in regions:
            for at in range(mesh+offset, mesh+offset+entries*2, 2):
                value = u('>H', bank, at)[0]
                r, g, b = value>>11, (value>>6)&31, (value>>1)&31
                # Let bright surfaces catch some red from the floor. Retain
                # differences in pigment and skin tone in the dark.
                red = (red_key*r+bounce*max(g,b))//32
                green = cool_g*g//32
                blue = cool_b*b//32
                pack_into('>H', bank, at, red<<11|green<<6|blue<<1|(value&1))

    # Ran's arms and cuffs use an untextured SHADE display list. Their
    # baked RGBA colors bypass both the texture palettes and scene lights.
    ran = 384+u('>I', bank, 384+32+4)[0]
    for vertex in range(0xe7f0, 0xebf0, 16):
        at = ran+vertex+12
        r, g, b, alpha = u('>4B', bank, at)
        pack_into('>4B', bank, at, (11*r+3*g)//32, 6*g//32, 8*b//32, alpha)



def persistence(b):
    # The known PAL table prefix (zero entries 0x03–0x06 followed by the
    # Lone Peak grotto mask). Match a longer slice for an unambiguous offset.
    masks = [(0,0,0,0),(0,0,0,0),(0,0,0,0),(0,0,0,0),
             (0,0,0,0xC04),(0,0,0,0),(0,0,0,0),(0,0,0,0),
             (0,0,0,0x80000000),(0,0,0,0x80000000)]
    signature = b''.join(pack('>4I', *row) for row in masks)
    at = b.code.find(signature)
    assert at>=0 and b.code.find(signature, at+1)<0
    at += (SAVE_SCENE-3)*16 + 8
    assert b.code[TABLE+SAVE_SCENE*16:TABLE+(SAVE_SCENE+1)*16] == bytes(16)
    assert u('>I', b.code, at)[0] == 0
    pack_into('>I', b.code, at, 0xffffffff)
    return at


def install_field(b):
    scene, room = bytearray(b.r.read(FIELD_SCENE)), bytearray(b.r.read(FIELD_ROOM))
    spawn = pack('>H6hH', FIELD_ACTOR, 0,0,0,7,127,127,0)
    lists = {}
    for at, op, count, ptr in list(field_headers(room)):
        if op!=1:
            continue
        old = ptr&0xffffff
        if old not in lists:
            lists[old] = append(room, room[old:old+count*16]+spawn)
        room[at+1] = count+1
        pack_into('>I', room, at+4, 0x03000000|lists[old])
    ranges = b.place(FIELD_ROOM, room)
    for _, op, count, ptr in field_headers(scene, 2):
        if op==4:
            assert count==1
            pack_into('>2I', scene, ptr&0xffffff, *ranges)
    write_scene(b, 0x2d, b.place(FIELD_SCENE, scene))
    return len(lists)


def build(b, out):
    start, stop, phys, flag = b.r.entries[SLOT]
    scene, actor = u('>2I', b.code, TABLE+SCENE*16)
    room = u('>I', b.r.data, phys+scene-start+88)[0]
    assert not flag and u('>2I', b.code, ACTOR_ENTRY) == (actor, stop)
    old_actor = b.source[phys+actor-start:phys+stop-start]
    bank_at = 16+u('>H', old_actor,18)[0]
    footer = u('>I', old_actor, len(old_actor)-4)[0]
    bank = bytearray(old_actor[bank_at:-footer])

    replace_dialogue(b)
    bass = install_bass(b, bank, out)
    darken_figures(bank)
    extra_cast = install_cast(b, bank, out)
    # Recenter the closed fist on its horizontal footprint and its lowest
    # vertex. Keep the existing palm/knuckle normals and colors.
    pose_offset = 384+u('>I',bank,384+28)[0]+38*241*8
    fist = np.frombuffer(bank[pose_offset:pose_offset+241*8],dtype='>i2').reshape(241,4).astype(np.int32)
    lo,hi=fist[:,:3].min(axis=0),fist[:,:3].max(axis=0)
    fist[:,:3] -= ((lo[0]+hi[0])//2,lo[1],(lo[2]+hi[2])//2)
    fist_at=append(bank,fist.astype('>i2').tobytes(),16)-384
    pack_into('>I',bank,384+32+6*32+28,fist_at)
    persist = persistence(b)
    lists = install_field(b)
    normal, _, _ = make_room()
    dark, _, _ = make_room(darker=True)
    assert len(normal) == len(dark) == scene-room
    assert normal == b.r.data[phys+room-start:phys+scene-start]
    b.r.data[phys+room-start:phys+scene-start] = dark
    _, _, lights = get_command(b.r.data, phys+scene-start, 0xf)
    light = pack('>3B3b3B3b3B3B2H', 42,15,20, -45,85,40, 100,48,53,
                 20,-75,-58, 239,17,26, 22,0,5, 0x4000+981, 5400)
    at = phys+scene-start+lights
    b.r.data[at:at+len(light)] = light

    # PAL's talk cleanup can request a stop one frame after the global talk
    # cutscene ended. The native lookup indexes entry -1 in that case. Give
    # this scene's empty list an inert preceding entry with scriptIndex -1.
    cmd, count, ptr = get_command(b.r.data, phys+scene-start, 0x1b)
    assert count == ptr == 0
    neutral = pack('>5hBBhBB', -1, 0, -1, -1, -1, 0, 255, 0, 0, 0)
    scene_tail = phys+actor-start
    b.r.data[scene_tail:scene_tail+32] = neutral*2
    pack_into('>I', b.r.data, cmd+4, 0x02000000|(actor-scene+16))
    actor += 32
    write_scene(b, SCENE, (scene,actor))

    gaze, gaze_profile = compile_overlay(ROOT/'gaze.c', ACTOR, BASE_VRAM, 0x5400, out, bank)
    fall, fall_profile = compile_overlay(ROOT/'noclip.c', FIELD_ACTOR, FIELD_VRAM, 0x170, out)
    tail = phys+actor-start
    end = actor+len(gaze)+len(fall)
    assert end <= min(v for v,*_ in b.r.entries if v>=stop)
    assert tail+len(gaze)+len(fall) <= min(p for _,_,p,_ in b.r.entries if p>phys)
    assert not any(b.source[phys+stop-start:phys+end-start])
    b.r.data[tail:tail+len(gaze)+len(fall)] = gaze+fall
    b.entry(SLOT, (start,end,phys,0))
    for ident,vram,low,raw,profile in ((ACTOR,BASE_VRAM,actor,gaze,gaze_profile),
                                     (FIELD_ACTOR,FIELD_VRAM,actor+len(gaze),fall,fall_profile)):
        entry=0x109b20+32*ident
        if ident==FIELD_ACTOR:
            assert b.code[entry:entry+32] == bytes(32)
        pack_into('>6I', b.code, entry, low, low+len(raw), vram, vram+len(raw), 0, vram+profile)
    return dict(bassSequence=hex(bass), resetMask=hex(persist), fieldActorLists=lists,
                fieldActor=hex(FIELD_ACTOR), encounterBytes=len(gaze), fieldActorBytes=len(fall), extraCastBytes=extra_cast)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('clean', 'base_patch', 'out'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    clean = args.clean.read_bytes()
    source = romio.apply_bps(clean,args.base_patch.read_bytes())
    assert sha(clean)==PAL and sha(source)==BASE
    b=Builder(source)
    report=build(b,args.out)
    for variant in ('normal','suedtor'):
        folder=args.out/variant
        folder.mkdir(exist_ok=True)
        if variant=='suedtor':
            assert b.code[SOUTH:SOUTH+4].hex()=='2d064102'
            pack_into('>BBH',b.code,SOUTH,SCENE,0,0x0102)
        b.place(49,b.code,grow=False)
        romio.repair_checksum(b.r.data)
        (folder/'final.z64').write_bytes(b.r.data)
        info=dict(report,targetSHA256=sha(b.r.data),previewSouthGate=variant=='suedtor')
        (folder/'build.json').write_text(json.dumps(info,indent=2)+'\n')
        print(info,flush=True)


if __name__=='__main__':
    main()
