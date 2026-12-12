"""Assemble the video: cleaned narration + screens timed to the words + burned-in captions.

    python3 video/assemble.py

Reads video/audio/clean/scene-N.wav (from clean_audio.py) and video/screens/*.png (from make_screens.py).
Whisper (small.en) gives each spoken word a time; the script text is aligned to those words, so the
captions show the script's exact wording and each screen step appears on its cue phrase.
Writes video/out/virtue-under-power.mp4 and video/captions.srt.
"""
import difflib
import re
import subprocess
import sys
from pathlib import Path

import imageio_ffmpeg
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import record  # noqa: E402

FF = imageio_ffmpeg.get_ffmpeg_exe()
CLEAN = HERE / 'audio' / 'clean'
SCREENS = HERE / 'screens'
OUT = HERE / 'out'
FONT = HERE.parent / 'submission' / '.build' / 'fonts' / 'LinBiolinum_R.ttf'
SR = 48000
LEAD, GAP, TAIL, CREDITS = 0.4, 0.45, 0.6, 3.0

# (scene, cue phrase in the script, screen); '' = the scene's first word
CUES = [
    (0, '', 'S01-title-1'),
    (1, 'each step', 'S02-power-1'),
    *[(1, None, f'S02-power-{k}') for k in range(2, 8)],   # spread evenly up to the next cue
    (1, 'what keeps them', 'S02-power-8'),
    (2, '', 'S03-fearon-1'), (2, 'past a point', 'S03-fearon-2'),
    (3, '', 'S04-reasons-1'), (3, 'a conflict would', 'S04-reasons-2'), (3, 'promises are part', 'S04-reasons-3'),
    (4, '', 'S05-game-1'), (4, 'before playing', 'S06-experiment-1'), (4, 'only the reason', 'S06-experiment-2'),
    (5, '', 'S07-stated-1'), (5, 'what grows', 'S07-stated-2'), (5, 'stating the power', 'S07-stated-3'),
    (6, '', 'S08-depends-1'), (6, 'power dependent reasons left', 'S08-depends-2'),
    (6, 'one model wrote', 'S09-quote-take-1'), (6, 'power surviving reasons held', 'S10-survives-1'),
    (6, 'integrity is not', 'S11-quote-keep-1'), (6, 'the gap survived', 'S10-survives-1'),
    (7, '', 'S12-limits-1'), (7, 'with reasoning both', 'S12-limits-2'), (7, 'and two power dependent', 'S12-limits-3'),
    (8, '', 'S13-takeaway-1'),
]


def tokens(text):
    return re.sub(r"[^a-z0-9' ]", ' ', text.lower().replace('-', ' ').replace('’', "'")).split()


def word_times(n, audio_path, text, model):
    raw = subprocess.run([FF, '-v', 'quiet', '-i', str(audio_path), '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    segs, _ = model.transcribe(np.frombuffer(raw, np.float32), word_timestamps=True, language='en',
                               beam_size=5, initial_prompt=text)
    heard = [(tokens(w.word), w.start, w.end) for s in segs for w in s.words]
    flat = [(t, a, b) for ts, a, b in heard for t in ts]
    script = tokens(text)
    times = [None] * len(script)
    sm = difflib.SequenceMatcher(None, script, [t for t, _, _ in flat], autojunk=False)
    for i, j, size in sm.get_matching_blocks():
        for d in range(size):
            times[i + d] = (flat[j + d][1], flat[j + d][2])
    # interpolate words Whisper did not match
    known = [k for k, v in enumerate(times) if v]
    for k in range(len(times)):
        if times[k] is None:
            prev = max([q for q in known if q < k], default=None)
            nxt = min([q for q in known if q > k], default=None)
            a = times[prev][1] if prev is not None else 0.0
            b = times[nxt][0] if nxt is not None else sf.info(audio_path).duration
            lo = prev if prev is not None else -1
            hi = nxt if nxt is not None else len(times)
            f0, f1 = (k - lo) / (hi - lo), (k - lo + 1) / (hi - lo)
            times[k] = (a + (b - a) * f0, a + (b - a) * f1)
    print(f'scene {n}: {len(known)}/{len(script)} words matched')
    return script, times


def find(script, phrase, after):
    p = tokens(phrase)
    for i in range(after, len(script) - len(p) + 1):
        if script[i:i + len(p)] == p:
            return i
    raise ValueError(f'cue not found: {phrase}')


def chunks(text):
    """Caption chunks: sentences, split near the middle at a comma, colon or semicolon when long."""
    out = []
    for s in re.split(r'(?<=[.?!])\s+(?=[A-Z"“])', text.strip()):
        while len(s) > 84:
            cut = [m.end() for m in re.finditer(r'[,;:]\s', s) if 25 < m.end() < len(s) - 15]
            if not cut:
                break
            c = min(cut, key=lambda x: abs(x - len(s) / 2))
            out.append(s[:c].strip())
            s = s[c:].strip()
        out.append(s)
    return out


def caption_image(base, text, font):
    img = base.copy()
    d = ImageDraw.Draw(img, 'RGBA')
    words, lines, cur = text.split(), [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if d.textlength(trial, font=font) > 1500 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    lines.append(cur)
    lh = 52
    h = lh * len(lines) + 28
    wmax = max(d.textlength(l, font=font) for l in lines)
    x0, y1 = (1920 - wmax) / 2 - 28, 1080 - 34
    d.rounded_rectangle([x0, y1 - h, 1920 - x0, y1], radius=14, fill=(28, 36, 44, 232))
    for k, l in enumerate(lines):
        d.text((960, y1 - h + 14 + k * lh + lh / 2), l, font=font, fill=(255, 255, 255), anchor='mm')
    return img


def srt_time(t):
    ms = int(round(t * 1000))
    return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'


def main():
    from faster_whisper import WhisperModel
    model = WhisperModel('small.en', device='cpu', compute_type='int8')
    scenes = record.scenes()
    OUT.mkdir(exist_ok=True)
    audio, t, screen_cues, captions = [np.zeros(int(LEAD * SR))], LEAD, [], []
    for n in sorted(scenes):
        path = CLEAN / f'scene-{n}.wav'
        x, sr = sf.read(path)
        assert sr == SR
        text = scenes[n][1]
        script, times = word_times(n, path, text, model)
        # screens
        pos, pending = 0, []
        for sc, phrase, png in [c for c in CUES if c[0] == n]:
            if phrase is None:
                pending.append(png)
                continue
            i = 0 if phrase == '' else find(script, phrase, pos)
            start = 0.0 if phrase == '' else times[i][0] - 0.15
            if pending:   # evenly between the previous cue and this one
                t0 = screen_cues[-1][0] - t
                for k, p in enumerate(pending, 1):
                    screen_cues.append((t + t0 + (start - t0) * k / (len(pending) + 1), p))
                pending = []
            screen_cues.append((t + max(0.0, start), png))
            pos = i
        # captions
        pos = 0
        for c in chunks(text):
            ct = tokens(c)
            i = find(script, ' '.join(ct), pos)
            captions.append([t + times[i][0] - 0.1, t + times[i + len(ct) - 1][1] + 0.25, c])
            pos = i + len(ct)
        audio += [x, np.zeros(int(GAP * SR))]
        t += len(x) / SR + GAP
    t += TAIL - GAP
    audio[-1] = np.zeros(int(TAIL * SR))
    screen_cues.append((t, 'S14-credits-1'))
    total = t + CREDITS
    audio.append(np.zeros(int(CREDITS * SR)))
    narration = np.concatenate(audio)
    sf.write(OUT / 'narration.wav', narration, SR)
    # captions never overlap; each ends when the next starts at the latest
    captions.sort()
    for a, b in zip(captions, captions[1:]):
        a[1] = min(a[1], b[0])
    with open(HERE / 'captions.srt', 'w', encoding='utf-8') as f:
        for k, (a, b, c) in enumerate(captions, 1):
            f.write(f'{k}\n{srt_time(a)} --> {srt_time(b)}\n{c}\n\n')
    # frames: one image per interval between any screen or caption change
    marks = sorted({0.0, total, *[s for s, _ in screen_cues], *[a for a, _, _ in captions], *[b for _, b, _ in captions]})
    font = ImageFont.truetype(str(FONT), 40)
    frames = OUT / 'frames'
    frames.mkdir(exist_ok=True)
    for old in frames.glob('*.png'):
        old.unlink()
    lines, cache = [], {}
    for k, (a, b) in enumerate(zip(marks, marks[1:])):
        if b - a < 1e-3:
            continue
        mid = (a + b) / 2
        png = ([p for s, p in screen_cues if s <= mid] or [screen_cues[0][1]])[-1]
        cap = next((c for s, e, c in captions if s <= mid < e), None)
        key = (png, cap)
        if key not in cache:
            base = Image.open(SCREENS / f'{png}.png').convert('RGB')
            img = caption_image(base, cap, font) if cap else base
            cache[key] = frames / f'f{len(cache):03d}.png'
            img.save(cache[key])
        lines.append(f"file '{cache[key]}'\nduration {b - a:.3f}")
    lines.append(f"file '{cache[key]}'")
    (OUT / 'frames.txt').write_text('\n'.join(lines) + '\n')
    mp4 = OUT / 'virtue-under-power.mp4'
    subprocess.run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(OUT / 'frames.txt'),
                    '-i', str(OUT / 'narration.wav'), '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                    '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    '-movflags', '+faststart', str(mp4)], check=True)
    print(f'{mp4}: {total:.1f} s, {len(cache)} distinct frames, {len(captions)} captions')


if __name__ == '__main__':
    main()
