"""Clean the chosen narration takes: trim the ends, shorten long pauses, filter, denoise and level.

    python3 video/clean_audio.py 0:3 1:3 2:1 ...      scene:take pairs

Writes video/audio/clean/scene-N.wav (48 kHz mono) and prints each duration and the total.
Pauses longer than MAX_PAUSE are shortened to MAX_PAUSE, with 20 ms fades, so the reading keeps its rhythm
but loses hesitations. Loudness goes to -16 LUFS (spoken-word standard for online video), peaks to -1.5 dBFS.
Needs the scratch venv (numpy, soundfile, imageio-ffmpeg).
"""
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
AUDIO = HERE / 'audio'
OUT = AUDIO / 'clean'
FF = imageio_ffmpeg.get_ffmpeg_exe()
FRAME = 0.02          # seconds per analysis frame
MAX_PAUSE = 0.55      # longest pause kept inside a scene
EDGE = 0.12           # silence kept at the start and end of each scene


def voiced(x, sr):
    n = int(FRAME * sr)
    fr = x[: len(x) // n * n].reshape(-1, n)
    rms = 20 * np.log10(np.sqrt((fr ** 2).mean(axis=1)) + 1e-9)
    floor = np.percentile(rms, 10)
    v = rms > floor + 14
    # fill gaps shorter than 120 ms (stops, plosives) so words are not cut
    k = int(0.12 / FRAME)
    idx = np.where(v)[0]
    for a, b in zip(idx[:-1], idx[1:]):
        if 1 < b - a <= k:
            v[a:b] = True
    return v, n


def tighten(x, sr):
    v, n = voiced(x, sr)
    idx = np.where(v)[0]
    start, end = max(0, idx[0] * n - int(EDGE * sr)), min(len(x), (idx[-1] + 1) * n + int(EDGE * sr))
    keep = np.ones(len(v), bool)
    run = None
    for i, on in enumerate(list(v) + [True]):
        if not on and run is None:
            run = i
        elif on and run is not None:
            if i - run > MAX_PAUSE / FRAME and run > idx[0]:
                mid = run + int(MAX_PAUSE / FRAME / 2)
                keep[mid:i - int(MAX_PAUSE / FRAME / 2)] = False
            run = None
    fade = int(0.02 * sr)
    out, i = [], 0
    while i < len(keep):
        j = i
        while j < len(keep) and keep[j] == keep[i]:
            j += 1
        if keep[i]:
            seg = x[max(i * n, start):min(j * n, end)].copy()
            if len(seg) > 2 * fade:
                seg[:fade] *= np.linspace(0, 1, fade)
                seg[-fade:] *= np.linspace(1, 0, fade)
            out.append(seg)
        i = j
    return np.concatenate(out)


def main(pairs):
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0.0
    for pair in pairs:
        scene, take = pair.split(':')
        src = AUDIO / f'scene-{scene}-take-{take}.wav'
        x, sr = sf.read(src)
        tight = OUT / f'scene-{scene}.tight.wav'
        sf.write(tight, tighten(x, sr), sr)
        dst = OUT / f'scene-{scene}.wav'
        flt = ('highpass=f=80,afftdn=nf=-60:nr=10,'
               'acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=2,'
               'loudnorm=I=-16:TP=-1.5:LRA=7,aresample=48000')
        subprocess.run([FF, '-v', 'error', '-y', '-i', str(tight), '-af', flt, '-ac', '1', '-ar', '48000', str(dst)], check=True)
        tight.unlink()
        d = sf.info(dst).duration
        total += d
        print(f'scene {scene} (take {take}): {len(x) / sr:5.1f} s -> {d:5.1f} s')
    print(f'total narration {total:.1f} s')


if __name__ == '__main__':
    main(sys.argv[1:])
