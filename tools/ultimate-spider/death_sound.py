"""Measure the sustained falling triad from the old spider landing effect."""
import json
import subprocess
import sys
import numpy as np


def falling_chord(x, rate, flames):
    # Observed in the previous PAL capture, starting at the first flames.
    # After 4.75 s the fanfare is over. Search for all three partials at
    # once in consecutive 250 ms frames. Short pickup sounds are allowed.
    size = round(rate * .25)
    window = np.hanning(size)
    bins = np.fft.rfftfreq(size, 1 / rate)
    offset = round((flames + 4.75) * rate)
    peaks = []
    for pos in range(offset, len(x) - size + 1, size):
        t = (pos + size / 2) / rate - flames
        f = (883 - 3.75 * t) * 2 ** (np.arange(3) / 3)
        if f[0] < 800:
            break
        spectrum = 2 * abs(np.fft.rfft(x[pos:pos + size] * window)) / window.sum()
        peaks.append([max(spectrum[abs(bins - freq) < 12]) for freq in f])
    assert len(peaks) >= 24
    levels = 20 * np.log10(np.maximum(1e-10, peaks))
    match = levels.min(axis=1) > -40
    run = longest = 0
    for hit in match:
        run = run + 1 if hit else 0
        longest = max(longest, run)
    return dict(startAfterFirstFlame=4.75, windowSec=.25, thresholdDBFS=-40,
                windows=len(peaks), matchingWindows=int(match.sum()),
                longestRunSec=longest * .25,
                medianPeakDBFS=np.round(np.median(levels, axis=0), 1).tolist())


if __name__ == '__main__':
    data = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', sys.argv[1],
                                    '-vn', '-ac', '1', '-ar', '44100', '-f', 'f32le', '-'])
    print(json.dumps(falling_chord(np.frombuffer(data, '<f4'), 44100, float(sys.argv[2]))))
