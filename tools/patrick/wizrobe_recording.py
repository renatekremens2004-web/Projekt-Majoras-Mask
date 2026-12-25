"""Check Mupen traces and export one continuous PAL gameplay clip with native PCM."""

import itertools
import json
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def trace(root, first):
    log = (root / "log").read_text()
    events = [
        tuple(map(int, row))
        for row in re.findall(
            r"EVENT (\d+) phase=(\d+) frog=(\d+) hits=(\d+) action=(\d+) alpha=(\d+) yaw=(\d+)", log
        )
    ]
    phases = [row[1] for row in events]
    assert sorted(set(phases)) in ([0, 1, 2, 3, 4, 5, 9], [1, 2, 3, 4, 5, 9]) and phases == sorted(
        phases
    )
    starts = {i: next(row[0] for row in events if row[1] == i) for i in set(phases)}
    if first:
        assert "owl=2 phase=0" in log and "msg=2f97/" in log
    else:
        assert "msg=2f97/" not in log
    assert "owl=9 phase=1" in log and "msg=2fa6/" in log
    assert {row[3] for row in events if row[1] == 4} == set(range(15))
    death = next(
        t for t, ph, stage, hits, act, *_ in events if (ph, stage, hits, act) == (4, 4, 14, 5)
    )
    flames = next(
        t for t, ph, stage, hits, act, *_ in events if (ph, stage, hits, act) == (4, 4, 14, 6)
    )
    assert len({yaw for t, ph, stage, hits, act, alpha, yaw in events if act == 5}) >= 3
    assert any(act == 6 and alpha < 60 for _, _, _, _, act, alpha, _ in events)
    assert starts[4] < death < flames < starts[5] < starts[9]
    assert "arenaFailures=0 objectOverflowFrames=0" in log
    assert re.search(r"CHECK freeControl=(\d+) badClear=0", log)
    samples = re.findall(
        r"^T (\d+) owl=9 phase=(\d+) .*?wiz=([0-9a-f]+).*?g=([0-9a-f]+) hp=(\d+) .*?cam=0 msg=0/0 cs=0 link=(-?\d+)/(-?\d+)",
        log,
        re.MULTILINE,
    )
    control = [row for row in samples if row[1] == "9"]
    assert len(control) >= 2 and all(r[2] == "0" and int(r[4]) > 0 for r in control)
    assert len({r[5:] for r in control}) >= 2 and len({r[3] for r in control}) >= 2
    assert "phase=1" in log
    assert re.search(r"phase=9 frog=4 hits=14 .*update=([0-9a-f]+)", log)[1] in re.findall(
        r"phase=1 frog=0 hits=0 .*update=([0-9a-f]+)", log
    )
    frames, audio = map(int, re.search(r"FRAMES v=(\d+) a=(\d+)", log).groups())
    return {
        "owlAlreadySeen": not first,
        "startsVI": starts,
        "deathVI": death,
        "flamesVI": flames,
        "hits": 14,
        "resumed": True,
        "prematureClear": False,
        "frames": frames,
        "audio": audio,
        "memory": re.search(r"MEMORY .*", log)[0],
    }


def render(root, out, run):
    frames, pcm = run["frames"], run["audio"]
    fps = Fraction(frames * 44100, pcm).limit_denominator(10000)
    assert 16.5 < float(fps) < 16.8
    clock = pcm / 44100 / (frames * 3)
    at = run["startsVI"]
    # End of the owl beat through the first seconds of returned control.
    start = at[1] - 325
    end = min(at[9] + 205, frames * 3 - 9)
    parts = [
        (start, "Die Eule"),
        (at[1], "Zurück im Kampf"),
        (at[2], "Wizrobe"),
        (run["deathVI"], "Der Abgang"),
        (end, ""),
    ]
    metadata = root / "chapters.txt"
    metadata.write_text(
        ";FFMETADATA1\n"
        + "".join(
            f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={round((a - start) * clock * 1000)}\nEND={round((b - start) * clock * 1000)}\ntitle={title}\n"
            for (a, title), (b, _) in itertools.pairwise(parts)
        )
    )
    begin, stop = start * clock, end * clock
    graph = (
        f"[0:v]settb=1/44100,setpts=N*44100*{fps.denominator}/{fps.numerator},"
        f"trim=start={begin}:end={stop},setpts=PTS-STARTPTS,fps=25[v];"
        f"[1:a]atrim=start={begin + 0.10}:end={stop + 0.10},asetpts=PTS-STARTPTS[a]"
    )
    dest = out / "Wizrobe-Gekko.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-i",
            root / "native.mp4",
            "-f",
            "s16le",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-i",
            root / "audio.raw",
            "-f",
            "ffmetadata",
            "-i",
            metadata,
            "-filter_complex",
            graph,
            "-map",
            "[v]",
            "-map",
            "[a]",
            "-map_chapters",
            "2",
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "16",
            "-threads",
            "3",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            dest,
        ],
        check=True,
    )
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", dest, "-f", "null", "-"], check=True)
    return {
        "duration": round(stop - begin, 2),
        "guestAt": round((at[2] - start) * clock, 2),
        "continuous": True,
        "fixture": "South Gate entrance with initial Gekko hit staged before the owl speech. Controller input thereafter.",
    }


if __name__ == "__main__":
    root, repeat, out = map(Path, sys.argv[1:])
    first = trace(root, True)
    prior = trace(repeat, False)
    video = render(root, out, first)
    data = {"first": first, "priorOwl": prior, "video": video}
    print(json.dumps(data, indent=2))
    (out / "Emulator.json").write_text(json.dumps(data, indent=2) + "\n")
