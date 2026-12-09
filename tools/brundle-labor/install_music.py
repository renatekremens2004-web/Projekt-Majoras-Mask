"""Install the approved Synth-Lead mix as a streamed laboratory sequence."""

import argparse
from io import BytesIO
from pathlib import Path
from struct import pack, pack_into, unpack_from
import subprocess
import sys
import tempfile
import wave

from build_native import Builder, add_dma, get_command, romio, write_scene

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "telepod"))
from space import make_room


RATE = 16000
LOOP_SAMPLES = 32 * RATE
SEQUENCE_ID = 0x67
SEQUENCE_TABLE = 0x132EF0
SEQUENCE_FONTS = 0x132CD0
FONT_ENTRY = 0x132A70
PROGRAM = 16
LABS = ((0x31, 1580), (0x3A, 1581))


def convert_mix(source, sampleconv):
    with tempfile.TemporaryDirectory() as work:
        pcm = Path(work) / "loop.wav"
        adpcm = Path(work) / "loop.aifc"
        decoded = Path(work) / "decoded.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-ss", "32", "-t", "32", "-i", str(source),
             "-af", "pan=mono|c0=0.5*c0+0.5*c1", "-ar", str(RATE), "-c:a", "pcm_s16le", str(pcm)],
            check=True,
        )
        subprocess.run([sampleconv, "vadpcm", str(pcm), str(adpcm)], check=True)
        subprocess.run([sampleconv, "pcm16", str(adpcm), str(decoded)], check=True)
        encoded = adpcm.read_bytes()
        with wave.open(BytesIO(decoded.read_bytes()), "rb") as parsed:
            assert parsed.getframerate() == RATE and parsed.getnframes() == LOOP_SAMPLES
            loop_state = pack(">16h", *unpack_from("<16h", parsed.readframes(16)))

    chunks = {}
    offset = 12
    while offset < len(encoded):
        kind, size = unpack_from(">4sI", encoded, offset)
        chunks[kind] = encoded[offset + 8:offset + 8 + size]
        offset += 8 + size + size % 2
    application = chunks[b"APPL"]
    assert application.startswith(b"stoc\x0bVADPCMCODES\x00\x01")
    order, predictors = unpack_from(">2H", application, 18)
    book = pack(">2I", order, predictors) + application[22:]
    assert len(book) == 8 + 16 * order * predictors
    assert chunks[b"SSND"][:8] == bytes(8)
    sample = chunks[b"SSND"][8:]
    assert len(sample) == LOOP_SAMPLES * 9 // 16
    return sample, book, loop_state


def install(builder, sample, book, loop_state):
    rom = builder.r
    code = builder.code
    sequence_entry = SEQUENCE_TABLE + SEQUENCE_ID * 16
    index = SEQUENCE_FONTS + SEQUENCE_ID * 2
    bank_start = rom.entries[3][2]
    sequence_start = rom.entries[4][2]
    font_offset, font_size = unpack_from(">2I", code, FONT_ENTRY)
    font = bytearray(rom.data[bank_start + font_offset:bank_start + font_offset + font_size])
    assert font[0x48:0x50] == bytes(8) and code[FONT_ENTRY + 12] == PROGRAM
    assert unpack_from(">2I", code, sequence_entry) == (0x3F460, 16)

    # Keep the existing instruments and drum kit. Program 16 fills the padding at
    # the end of the instrument pointers and uses an absolute cartridge address.
    relocation = make_room(builder, len(sample) + 128)
    address = (relocation["freedVerifiedZeroSpan"][0] + 15) & ~15
    assert not any(rom.data[address:address + len(sample) + 64])
    rom.data[address:address + len(sample)] = sample
    book_offset = len(font)
    font += book
    loop_offset = len(font)
    font += pack(">4I", 0, LOOP_SAMPLES, 0xFFFFFFFF, LOOP_SAMPLES) + loop_state
    sample_offset = len(font)
    font += pack(">4I", 0x08000000 | len(sample), address, loop_offset, book_offset)
    instrument = len(font)
    volume_envelope = instrument + 32
    font += pack(">4BIIfIfIf", 0, 0, 127, 0xF5, volume_envelope, 0, 0,
                 sample_offset, RATE / 32000, 0, 0)
    font += pack(">6h", 1, 32700, 1000, 32700, -1, 0)
    pack_into(">I", font, 0x48, instrument)
    font.extend(bytes(-len(font) % 16))

    # One centered channel holds C4 over the sample's own 32-second loop.
    # The layer reissues the note at the maximum sequence delay.
    sequence = bytearray.fromhex(
        "dd3c db66 d70001 900010 fdffff fb000a 00 "
        "c110 c4 df70 dd40 d400 88001d ea "
        "67ffff78 fb001d"
    )
    sequence.extend(bytes(-len(sequence) % 16))
    payload = font + sequence
    # Cartridge audio needs the physical, uncompressed representation.
    slot, rom_entry = add_dma(builder, payload, compress=False)
    file_address = rom.entries[slot][2]
    assert rom_entry[1] - rom_entry[0] == len(payload)
    pack_into(">2I", code, FONT_ENTRY, file_address - bank_start, len(font))
    code[FONT_ENTRY + 12] = PROGRAM + 1
    pack_into(">2IH", code, sequence_entry, file_address + len(font) - sequence_start, len(sequence), 0x0202)
    font_mapping = SEQUENCE_FONTS + unpack_from(">H", code, index)[0]
    assert code[font_mapping:font_mapping + 2] == bytes([1, 0x13])
    code[font_mapping + 1] = 3

    for scene, slot in LABS:
        data = bytearray(rom.read(slot))
        sound_offset, _, _ = get_command(data, 0, 0x15)
        assert data[sound_offset + 7] == 0x7F
        data[sound_offset + 6:sound_offset + 8] = bytes([0xFF, SEQUENCE_ID])
        write_scene(builder, scene, builder.place(slot, data, False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rom", type=Path)
    parser.add_argument("mix", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--sampleconv", required=True, type=Path)
    args = parser.parse_args()
    builder = Builder(args.rom.read_bytes())
    install(builder, *convert_mix(args.mix, args.sampleconv))
    builder.place(49, builder.code, False)
    romio.repair_checksum(builder.r.data)
    args.output.write_bytes(builder.r.data)


if __name__ == "__main__":
    main()
