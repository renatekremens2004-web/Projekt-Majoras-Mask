"""Verify native interpreted/allocated piano notes against the finite source score.

Usage:
    python tools/healing-encore/verify_native_notes.py notes.json \
        piano-native-layers.csv --output piano-layer-audit.json

The CSV is emitted by native_audio_audit.h. P rows represent actual unmuted
NOTE commands; A rows additionally verify a layer-owned synthesis voice.
All pitches, original durations and recovered native start ticks must agree.
This verifies engine events and enabled voices, not perceptual separation of
every overlapping voice in the final stereo mix.
"""
from __future__ import annotations

import argparse
from collections import Counter
import csv
import json
from pathlib import Path
from typing import Any


def verify(notes_path: Path, trace_path: Path) -> dict[str, Any]:
    expected = json.loads(notes_path.read_text(encoding="utf-8"))
    if not isinstance(expected, list) or not expected:
        raise ValueError("The source notes JSON must contain a nonempty note list")
    for note in expected:
        if note["end"] <= note["start"]:
            raise ValueError("Source note durations must be positive")
    with trace_path.open(newline="", encoding="utf-8") as source:
        reader = csv.DictReader(source)
        required = {
            "type", "channel", "layer", "script_pc", "midi", "decoded_midi",
            "duration", "recovered_start_tick", "parent_match", "sample_enabled",
        }
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("The native trace CSV is missing required columns")
        rows = list(reader)
    if any(row["type"] not in ("P", "A") for row in rows):
        raise ValueError("Unexpected row type in native piano trace")
    parsed = [row for row in rows if row["type"] == "P"]
    allocated = [row for row in rows if row["type"] == "A"]

    def pc_key(row: dict[str, str]) -> tuple[int, int, int]:
        return int(row["channel"]), int(row["layer"]), int(row["script_pc"], 16)

    def native_key(row: dict[str, str]) -> tuple[int, int, int, int]:
        return (
            int(row["channel"]), int(row["midi"]),
            int(row["recovered_start_tick"]), int(row["duration"]),
        )

    def source_key(note: dict[str, int]) -> tuple[int, int, int, int]:
        return note["channel"], note["pitch"], note["start"], note["end"] - note["start"]

    want = Counter(map(source_key, expected))
    got = Counter(map(native_key, parsed))
    voiced = Counter(map(native_key, allocated))
    parsed_pcs = set(map(pc_key, parsed))
    allocated_pcs = set(map(pc_key, allocated))
    unique_parsed = len(parsed_pcs) == len(parsed)
    unique_allocated = len(allocated_pcs) == len(allocated)
    same_pcs = parsed_pcs == allocated_pcs
    pitch_mismatches = sum(int(row["midi"]) != int(row["decoded_midi"]) for row in parsed)
    parent_mismatches = sum(int(row["parent_match"]) != 1 for row in allocated)
    enabled = sum(int(row["sample_enabled"]) == 1 for row in allocated)
    counts_match = len(parsed) == len(allocated) == len(expected)
    exact_parsed = got == want
    exact_allocated = voiced == want
    passed = all((
        counts_match, exact_parsed, exact_allocated, unique_parsed, unique_allocated,
        same_pcs, pitch_mismatches == 0, parent_mismatches == 0,
        enabled == len(expected),
    ))

    def readable(counter: Counter) -> list[dict[str, int]]:
        return [
            {"channel": ch, "pitch": pitch, "start_tick": start, "duration_ticks": duration}
            for ch, pitch, start, duration in list(counter.elements())[:30]
        ]

    return {
        "passed": passed,
        "expectedAttacks": len(expected),
        "nativeParsedAttacks": len(parsed),
        "nativeAllocatedAttacks": len(allocated),
        "nativePitchDurationAndStartTickMultisetExact": exact_parsed,
        "allocatedPitchDurationAndStartTickMultisetExact": exact_allocated,
        "everyParsedNOTEHasAllocatedVoice": same_pcs and counts_match,
        "uniqueParsedInstructionAddresses": unique_parsed,
        "uniqueAllocatedInstructionAddresses": unique_allocated,
        "decodedVsNativePitchMismatchRows": pitch_mismatches,
        "parentMismatchAllocatedRows": parent_mismatches,
        "synthesisEnabledAllocatedRows": enabled,
        "missingOrUnobservedAttacks": readable(want - got),
        "extraParsedAttacks": readable(got - want),
        "missingAllocatedAttacks": readable(want - voiced),
        "sourceNotesJSON": str(notes_path),
        "nativeTraceCSV": str(trace_path),
        "scope": (
            "Read-only native NOTE interpretation and allocated, enabled synthesis voices. "
            "Each channel, pitch, original duration and recovered start tick is compared "
            "exactly, without timing tolerance. Stereo audibility is assessed separately."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("notes", type=Path, help="Source notes.json generated by music.py")
    parser.add_argument("trace", type=Path, help="piano-native-layers.csv from the native probe")
    parser.add_argument("--output", type=Path, help="Optional JSON report; stdout always receives the report")
    args = parser.parse_args()
    if args.output and args.output.resolve() in (args.notes.resolve(), args.trace.resolve()):
        parser.error("The report output must not overwrite either input file")
    report = verify(args.notes, args.trace)
    text = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
