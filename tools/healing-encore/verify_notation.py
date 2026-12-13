"""Verify native MM fingering and the complete generated piano display stream.

No ROM, audio, score or source files are modified. A host C compiler is used to
exercise the actual hs_fingering function from score.c, rather than a copy.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess
import tempfile


# Native chromatic MIDI60..75: (glyph index, R/Z semitones, stick semitones).
# Bb uses C-left+Z, matching the display's flat spelling.
NATIVE = (
    (0, 0, -2), (0, -1, 0), (0, 0, 0), (0, 1, 0),
    (1, -1, 0), (1, 0, 0), (1, 1, 0), (2, 0, -2),
    (2, -1, 0), (2, 0, 0), (3, -1, 0), (3, 0, 0),
    (3, 1, 0), (4, -1, 0), (4, 0, 0), (4, 1, 0),
)
BASE_PITCH = (62, 65, 69, 71, 74)
GLYPHS = ("A", "C-down", "C-right", "C-left", "C-up")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def reference(pitch):
    native = pitch
    while native < 60:
        native += 12
    while native > 75:
        native -= 12
    glyph, rz, bend = NATIVE[native - 60]
    octave = (pitch - native) // 12
    assert BASE_PITCH[glyph] + rz + bend + 12 * octave == pitch
    modifier = 3 if bend else 1 if rz == -1 else 2 if rz == 1 else 0
    return glyph | (modifier << 3), {
        "midi": pitch,
        "nativeMidi": native,
        "glyph": GLYPHS[glyph],
        "modifier": "stick-down-2" if bend else "Z" if rz == -1 else "R" if rz == 1 else None,
        "octaveDisplacement": octave,
    }


def verify(music_dir):
    source = Path(__file__).with_name("score.c").read_text()
    match = re.search(
        r"HEALING_SCORE_INLINE unsigned int hs_fingering\(int pitch\)\{.*?\n\}",
        source, re.S,
    )
    assert match, "Cannot find the actual display fingering function"
    function = match.group()
    program = "#include <stdio.h>\n#define HEALING_SCORE_INLINE static inline\n" + function
    program += '\nint main(void){for(int p=0;p<128;p++)printf("%u\\n",hs_fingering(p));}\n'
    with tempfile.TemporaryDirectory(prefix="mm-notation-") as temp:
        c_path, exe = Path(temp) / "mapping.c", Path(temp) / "mapping"
        c_path.write_text(program)
        subprocess.run(["cc", "-std=c99", "-O2", str(c_path), "-o", str(exe)], check=True)
        actual = list(map(int, subprocess.check_output([str(exe)], text=True).split()))
    expected = [reference(pitch)[0] for pitch in range(128)]
    assert actual == expected, "Display fingering differs from native semitone mapping"

    notes_bytes = (music_dir / "notes.json").read_bytes()
    score_bytes = (music_dir / "score.bin").read_bytes()
    score_json = json.loads((music_dir / "score.json").read_text())
    notes = json.loads(notes_bytes)
    bpm, ppq = score_json["bpm"], score_json["ticksPerQuarter"]
    assert len(score_bytes) % 8 == 0
    events = list(struct.iter_unpack(">IHBB", score_bytes))
    expected_events = [(
        round(n["start"] / ppq * 60000 / bpm),
        round((n["end"] - n["start"]) / ppq * 60000 / bpm),
        n["pitch"], n["hand"],
    ) for n in notes]
    assert events == expected_events, "Score dropped or altered an event, pitch, hand or gate"
    assert events == [(
        e["start_ms"], e["duration_ms"], e["pitch"], e["hand"],
    ) for e in score_json["events"]]
    assert events and all(duration > 0 and hand in (0, 1) for _, duration, _, hand in events)
    assert all(a[0] <= b[0] for a, b in zip(events, events[1:]))
    pitches = Counter(pitch for _, _, pitch, _ in events)
    points = sorted([(n["start"], 1) for n in notes] + [(n["end"], -1) for n in notes])
    active = peak = 0
    for _, delta in points:
        active += delta
        peak = max(peak, active)
    assert active == 0
    return {
        "schema": "mm-piano-notation-proof-v1",
        "fingeringFunctionSHA256": sha256(function.encode()),
        "all128MidiFingeringRoundTripsPassed": True,
        "allGeneratedEventsRetained": True,
        "notesSHA256": sha256(notes_bytes),
        "scoreBinarySHA256": sha256(score_bytes),
        "eventCount": len(events),
        "midiPitchRange": [min(pitches), max(pitches)],
        "uniquePitches": len(pitches),
        "maxSimultaneouslyHeldNotes": peak,
        "displayTimeUnit": "millisecond",
        "displayTimeRoundingMaximumMs": 0.5,
        "sequenceTicksPerQuarter": ppq,
        "tempoBpm": bpm,
        "pitchMappings": [dict(reference(pitch)[1], attacks=pitches[pitch]) for pitch in sorted(pitches)],
        "scope": "Event and notation data integrity; not proof that every attack is separately audible or visually unobscured.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("music_dir", type=Path, help="music.py output containing notes.json and score.bin/json")
    parser.add_argument("--output", type=Path, help="Write the machine-readable proof instead of stdout")
    args = parser.parse_args()
    result = json.dumps(verify(args.music_dir), indent=2) + "\n"
    if args.output:
        args.output.write_text(result)
    else:
        print(result, end="")
