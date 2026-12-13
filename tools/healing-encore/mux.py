"""Mux the uninterrupted native capture with its measured audio capture alignment."""
from pathlib import Path
import argparse
import json
import subprocess

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('capture', type=Path)
parser.add_argument('timing', type=Path)
parser.add_argument('output', type=Path)
args = parser.parse_args()
timing = json.loads(args.timing.read_text())
ratio = timing['pcmSecondsPerVideoSecond']
offset = timing['constantResidualAfterRateCorrectionMs'] / 1000
audio_filter = (f'atempo={ratio:.15f},atrim=start={offset:.15f},'
                'asetpts=PTS-STARTPTS,apad')
subprocess.run([
    'ffmpeg', '-v', 'error', '-y', '-i', str(args.capture / 'video.mp4'),
    '-f', 's16le', '-ar', '44100', '-ac', '2',
    '-i', str(args.capture / 'capture.raw'),
    '-map', '0:v:0', '-map', '1:a:0', '-vf', 'fps=30',
    '-af', audio_filter, '-c:v', 'libx264', '-profile:v', 'baseline',
    '-level:v', '3.1', '-pix_fmt', 'yuv420p', '-preset', 'fast',
    '-crf', '20', '-threads', '2', '-c:a', 'aac', '-b:a', '160k',
    '-movflags', '+faststart', '-shortest', str(args.output),
], check=True)
