"""BPS encoding and verified cumulative composition for the MM PAL Rev.1 build."""
import argparse
from bisect import bisect_right
import hashlib
from pathlib import Path
from struct import pack, unpack_from
from zlib import crc32

from romio import PAL_MD5, apply_bps, canonical_rom, cic6105


def number(value):
    result = bytearray()
    while value >= 0x80:
        result.append(value & 0x7F)
        value = (value >> 7) - 1
    result.append(0x80 | value)
    return result


def signed(value):
    return abs(value) * 2 + (value < 0)


class BpsReader:
    def __init__(self, patch):
        self.patch = patch
        self.position = 4
        self.source_size = self.number()
        self.target_size = self.number()
        metadata_size = self.number()
        self.position += metadata_size

    def number(self):
        result, scale = 0, 1
        while True:
            byte = self.patch[self.position]
            self.position += 1
            result += (byte & 0x7F) * scale
            if byte & 0x80:
                return result
            scale <<= 7
            result += scale

    def offset(self):
        value = self.number()
        return -(value >> 1) if value & 1 else value >> 1

    def commands(self):
        out = source = target = 0
        while out < self.target_size:
            command = self.number()
            size = (command >> 2) + 1
            mode = command & 3
            if mode == 0:
                start = out
            elif mode == 1:
                start = self.position
                self.position += size
            elif mode == 2:
                source += self.offset()
                start = source
                source += size
            else:
                target += self.offset()
                start = target
                target += size
            yield out, size, mode, start
            out += size
        if out != self.target_size or self.position != len(self.patch) - 12:
            raise ValueError("Ungültige Befehlslänge im Basispatch.")


class BpsWriter:
    def __init__(self, source_size, target_size):
        self.patch = bytearray(b"BPS1")
        self.patch.extend(number(source_size))
        self.patch.extend(number(target_size))
        self.patch.extend(number(0))
        self.source = self.target = self.position = 0

    def emit(self, mode, size, start=0, literal=None):
        if size == 0:
            return
        self.patch.extend(number((size - 1) * 4 + mode))
        if mode == 1:
            self.patch.extend(literal)
        elif mode == 2:
            self.patch.extend(number(signed(start - self.source)))
            self.source = start + size
        elif mode == 3:
            if start >= self.position:
                raise ValueError("Ungültige Zielreferenz.")
            self.patch.extend(number(signed(start - self.target)))
            self.target = start + size
        self.position += size

    def literal(self, data):
        if len(data) >= 16 and data.count(data[:1]) == len(data):
            start = self.position
            self.emit(1, 1, literal=data[:1])
            self.emit(3, len(data) - 1, start)
        else:
            self.emit(1, len(data), literal=data)

    def finish(self, source, target):
        if self.position != len(target):
            raise ValueError("Unvollständiger Zielpatch.")
        self.patch.extend(pack("<II", crc32(source), crc32(target)))
        self.patch.extend(pack("<I", crc32(self.patch)))
        return self.patch


class DiffRanges:
    def __init__(self, original, target):
        # Treat changed pages as indivisible ranges. This keeps re-encoding
        # short even when a row has many small edits.
        self.starts = []
        self.ends = []
        page = 4096
        for start in range(0, len(target), page):
            end = min(start + page, len(target))
            if original[start:end] != target[start:end]:
                if self.ends and self.ends[-1] == start:
                    self.ends[-1] = end
                else:
                    self.starts.append(start)
                    self.ends.append(end)

    def overlaps(self, start, end):
        index = bisect_right(self.ends, start)
        return index < len(self.starts) and self.starts[index] < end

    def split(self, start, end):
        index = bisect_right(self.ends, start)
        while index < len(self.starts) and self.starts[index] < end:
            cut = self.starts[index]
            if start < cut:
                yield start, cut, False
            start = max(start, cut)
            cut = min(end, self.ends[index])
            yield start, cut, True
            start = cut
            index += 1
        if start < end:
            yield start, end, False


def cumulative_patch(source, baseline_bps, baseline, target):
    if len(baseline) != len(target):
        raise ValueError("Der Sonderpatch erwartet die gleiche ROM-Größe.")
    changes = DiffRanges(baseline, target)
    commands = BpsReader(baseline_bps)
    output = BpsWriter(len(source), len(target))
    for at, size, mode, ref in commands.commands():
        # A TargetCopy with overlapping source/destination repeats bytes from
        # the prefix that existed before the command started. Any edit in that
        # prefix requires re-emitting the original output for unchanged pages.
        changed_prefix = mode == 3 and changes.overlaps(ref, min(at, ref + size))
        for start, end, changed in changes.split(at, at+size):
            length = end-start
            offset = start-at
            if changed or changed_prefix:
                output.literal(target[start:end])
            elif mode == 1:
                output.emit(1, length, literal=baseline_bps[ref+offset:ref+offset+length])
            else:
                # If a split changed part of an overlapping copy, that copy
                # could repeat edited bytes. Emit the intact slice instead.
                if mode == 3 and ref+size > at and changes.overlaps(at, start):
                    output.literal(target[start:end])
                else:
                    output.emit(mode, length, ref+offset)
    patch = output.finish(source, target)
    if apply_bps(source, patch) != target:
        raise ValueError("Der kumulative BPS-Patch wurde nicht exakt reproduziert.")
    return patch

