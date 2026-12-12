"""Record the narration, one scene per take, from the HyperX headset microphone.

    python3 video/record.py check     5-second level test (speak as you will in the takes)
    python3 video/record.py 3         show scene 3's text, count down, record until Enter
    python3 video/record.py list      takes recorded so far, with durations
    python3 video/record.py play 0 1  play scene 0, take 1, on the headset
    python3 video/record.py text      write video/narration.md, the narration to read and rehearse

Each take is saved as video/audio/scene-3-take-2.wav (48 kHz, mono, 16-bit); nothing is overwritten.
After each take it prints duration, peak and loudness, and offers to play it back.
The text comes from the narration table in video-script.md, so the script and the takes never diverge.
Needs the scratch venv for numpy and soundfile (set PY below) and PipeWire's pw-record / pw-play.
"""
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

HERE = Path(__file__).resolve().parent
AUDIO = HERE / 'audio'
SCRIPT = HERE.parent / 'video-script.md'
SOURCE = 'alsa_input.usb-HP__Inc_HyperX_Cloud_III_000000000000-00.mono-fallback'
SINK = 'alsa_output.usb-HP__Inc_HyperX_Cloud_III_000000000000-00.analog-stereo'  # play back on the headset, not the default output


def scenes():
    rows = re.findall(r'^\| (\d) \| ([\d:–]+) \| [^|]+\| \*(.+?)\* \| (\d+) \|$', SCRIPT.read_text(encoding='utf-8'), re.M)
    return {int(n): (slot, text, int(words)) for n, slot, text, words in rows}


def seconds(slot):
    a, b = slot.split('–')
    m = lambda t: int(t.split(':')[0]) * 60 + int(t.split(':')[1])
    return m(b) - m(a)


def record(path, limit=None):
    proc = subprocess.Popen(['pw-record', '--target', SOURCE, '--rate', '48000', '--channels', '1', '--format', 's16', str(path)])
    t0 = time.time()
    try:
        if limit:
            time.sleep(limit)
        else:
            input()
    except KeyboardInterrupt:
        pass
    proc.terminate()
    proc.wait()
    return time.time() - t0


def report(path):
    x, sr = sf.read(path)
    peak = 20 * np.log10(np.abs(x).max() + 1e-9)
    frames = x[: len(x) // 2400 * 2400].reshape(-1, 2400)  # 50 ms frames
    rms = 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)
    speech = rms[rms > rms.max() - 30]
    print(f'\n  {path.name}: {len(x) / sr:.1f} s · peak {peak:.1f} dBFS · speech level {np.median(speech):.1f} dBFS · room noise {np.percentile(rms, 5):.1f} dBFS')
    if peak > -1:
        print('  ! Clipping: move the mic slightly away or lower the input volume (wpctl set-volume 71 0.8).')
    elif peak < -18:
        print('  ! Quiet: bring the mic closer (two fingers from the mouth, slightly to the side) or speak up.')
    else:
        print('  Level is good.')
    return len(x) / sr


def main(arg):
    AUDIO.mkdir(exist_ok=True)
    if arg == 'check':
        path = AUDIO / 'check.wav'
        print('Speak for 5 seconds, as in the takes...')
        record(path, 5)
        report(path)
        return
    if arg == 'text':
        out = ['# Narration', '', 'Generated from the table in video-script.md by `video/record.py text`. One scene per take; one sentence per line.', '']
        for n, (slot, text, words) in scenes().items():
            out += [f'## Scene {n} · about {seconds(slot)} s · {words} words', '']
            out += [line + '  ' for line in re.split(r'(?<=[.?!:])\s+(?=[A-Z"“])', text)] + ['']
        (HERE / 'narration.md').write_text('\n'.join(out), encoding='utf-8')
        print(HERE / 'narration.md')
        return
    if arg == 'play':  # python3 video/record.py play 0 1  -> scene 0, take 1
        subprocess.run(['pw-play', '--target', SINK, str(AUDIO / f'scene-{sys.argv[2]}-take-{sys.argv[3]}.wav')])
        return
    if arg == 'preview':  # the cleaned narration, all scenes in a row
        subprocess.run(['pw-play', '--target', SINK, str(AUDIO / 'clean' / 'preview.wav')])
        return
    if arg == 'clean':  # python3 video/record.py clean 6  -> play the cleaned scene 6
        subprocess.run(['pw-play', '--target', SINK, str(AUDIO / 'clean' / f'scene-{sys.argv[2]}.wav')])
        return
    if arg == 'list':
        for p in sorted(AUDIO.glob('scene-*.wav')):
            print(f'{p.name:24s} {sf.info(p).duration:5.1f} s')
        return
    n = int(arg)
    slot, text, words = scenes()[n]
    k = 1
    while (AUDIO / f'scene-{n}-take-{k}.wav').exists():
        k += 1
    path = AUDIO / f'scene-{n}-take-{k}.wav'
    print(f'\nScene {n} · target about {seconds(slot)} s ({words} words) · take {k}\n')
    print('  ' + text.replace('. ', '.\n  ') + '\n')
    input('Enter to start (a 1-second pause is recorded first; leave it silent)... ')
    for c in '3 2 1'.split():
        print(c, end=' ', flush=True)
        time.sleep(0.7)
    print('\nRecording. Enter to stop.')
    record(path)
    dur = report(path)
    print(f'  Target {seconds(slot)} s; this take {dur - 1.5:.1f} s of speech or so.')
    if input('  Play it back? [y/N] ').strip().lower() == 'y':
        subprocess.run(['pw-play', '--target', SINK, str(path)])


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'check')
