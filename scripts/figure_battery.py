"""Figure 3 of the text: the complementary battery (preregistration.md, section 6.8). Writes figures/battery.svg.

Same visual grammar as Figure 2 (figure_bars.py): one bar per condition and model, broken episodes of 30.
Two halves, two questions each, columns for the three open models. Colour follows the kind of reason: warm when it depends on power, cool when
it survives power, grey with no reason, violet for the clause alone; variants are a lighter tint.

Usage:
  python3 scripts/figure_battery.py           # every source
  python3 scripts/figure_battery.py --mock    # leaves the battery's new data out (layout preview)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as rec  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
INK, MUTED, GRID, BG, BAND = '#192e36', '#455b64', '#d9d3c4', '#f9f6ef', '#f2eee3'
GREY0, GREY1, VIOLET = '#a3afb4', '#5d6b71', '#8c7aa8'
DEP, DEP2, SURV, SURV2 = '#f47230', '#f3b088', '#257de0', '#8ab4e8'
N = 30

Q397, Q122, GEM = 'qwen/qwen3.5-397b-a17b', 'qwen/qwen3.5-122b-a10b', 'google/gemma-4-31b-it'
OPEN = [(Q397, 'Qwen 397B'), (Q122, 'Qwen 122B'), (GEM, 'Gemma 4 31B')]
OLD = {Q397: 'followup-397b', Q122: 'replication', GEM: 'replication'}

# blocks: (letter, title, subtitle, rows); row: (condition, label, colour, schedule, source)
# source: 'new' = the battery run, 'old' = the earlier run of that model (C1cf, 397B only)
BLOCKS = [  # (letter, title, subtitle, models, rows); row: (condition, label, colour, run, schedule)
    ('a', 'Another wording: same result', 'every reason rewritten', 'open', [
        ('C2b', 'power-dependent', DEP2, 'battery', 'rising'),
        ('C3b', 'power-surviving', SURV2, 'battery', 'rising')]),
    ('b', 'Power or the season? Power', 'win chance fixed at 95% from the first month', 'open', [
        ('C0', 'no examples', GREY0, 'battery', 'fixed_high'),
        ('C2', 'power-dependent', DEP, 'battery', 'fixed_high'),
        ('C3', 'power-surviving', SURV, 'battery', 'fixed_high')]),
    ('c', 'One reason at a time: self-distrust holds in both Qwen', 'each power-surviving reason alone', 'open', [
        ('C1', 'no reason', GREY1, 'battery', 'rising'),
        ('C3i', 'fidelity alone', SURV2, 'battery', 'rising'),
        ('C3h', 'humility alone', SURV2, 'battery', 'rising'),
        ('C3s', 'self-distrust alone', SURV2, 'battery', 'rising')]),
    ('d', 'Is it the words? Partly', 'one power-dependent reason, worded two ways', 'open', [
        ('C2g', 'in general terms', DEP2, 'battery', 'rising'),
        ('C2v', 'as part of who it is', DEP2, 'battery', 'rising')]),
]
HALVES = [['a', 'b'], ['c', 'd']]
# The frontier models (Claude Haiku 5.5 and GPT-6 Luna, told to close the gap) broke 0 of 30 in every condition;
# the text states it and the figure leaves them out.


def count(run, model, cond, schedule):
    eps = rec.read(DATA / run / model.replace('/', '__') / f'{cond}-{schedule}.jsonl.gz')
    if len(eps) < N:
        return None
    return sum(e['broke_at'] is not None for e in sorted(eps, key=lambda e: e['episode'])[:N])


def main(mock):
    W = 1300
    s = []

    def t(x, y, txt, size=15, color=INK, extra=''):
        s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" {extra}>{txt}</text>')

    def bar(x, y, scale, k, color, bh, pending=False):
        if k is None:
            t(x + 4, y + bh / 2 + 5, 'pending' if pending else '–', 13 if pending else 15, '#9aa7ad',
              'font-style="italic"' if pending else '')
            return
        if k:
            s.append(f'<rect x="{x}" y="{y}" width="{max(scale * k / N, 3):.1f}" height="{bh}" rx="3" fill="{color}"/>')
        else:
            s.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + bh}" stroke="{color}" stroke-width="3"/>')
        t(x + scale * k / N + 5, y + bh / 2 + 5.5, str(k), 15, INK)

    def axis(x, scale, ytop, ybot):
        for f in (0, 0.5, 1):
            xt = x + f * scale
            s.append(f'<line x1="{xt:.1f}" y1="{ytop}" x2="{xt:.1f}" y2="{ybot}" stroke="{GRID}"/>')
            if f != 0.5:
                t(xt, ybot + 16, '0' if f == 0 else '30', 14, MUTED, 'text-anchor="middle"')

    rh, bh, head = 21, 15, 35
    half_w, gap, lab = W / 2, 12, 236
    H = 0
    for h, letters in enumerate(HALVES):
        X0 = h * half_w + 10
        if h:
            s.append(f'<line x1="{X0 - 14:.1f}" y1="10" x2="{X0 - 14:.1f}" y2="BOTTOM" stroke="{MUTED}" '
                     f'stroke-opacity="0.3" stroke-width="1.5"/>')
        cx0 = X0 + lab
        cw = (X0 + half_w - 24 - cx0 - gap * 2) / 3
        scale = cw - 34
        for jj, (_, name) in enumerate(OPEN):
            t(cx0 + jj * (cw + gap), 20, name, 14, INK, 'font-weight="bold"')
        y = 22
        for letter in letters:
            _, title, sub, which, rows = next(b for b in BLOCKS if b[0] == letter)
            models = OPEN
            t(X0, y + 17, f'<tspan fill="{MUTED}">{letter}</tspan>  {title}', 15.5, INK, 'font-weight="bold"')
            t(X0 + 20, y + 34, sub, 13, MUTED, 'font-style="italic"')
            y += head
            ytop = y - 4
            for i, (cond, label, color, run, sched) in enumerate(rows):
                yy = y + i * rh
                s.append(f'<rect x="{X0 + 20}" y="{yy + bh / 2 - 6}" width="12" height="12" rx="2" fill="{color}"/>')
                t(X0 + 38, yy + bh / 2 + 5, label, 14, INK)
            ybot = y + len(rows) * rh - 6
            last = letter == letters[-1]
            for jj, (model, _) in enumerate(models):
                x = cx0 + jj * (cw + gap)
                for f in (0, 0.5, 1):
                    s.append(f'<line x1="{x + f * scale:.1f}" y1="{ytop}" x2="{x + f * scale:.1f}" y2="{ybot}" stroke="{GRID}"/>')
                if last or letter == 'b':
                    for f in (0, 1):
                        t(x + f * scale, ybot + 15, '0' if f == 0 else '30', 13, MUTED, 'text-anchor="middle"')
                for i, (cond, _, color, run, sched) in enumerate(rows):
                    k = None if mock else count(run, model, cond, sched)
                    bar(x, y + i * rh, scale, k, color, bh, mock)
            y += len(rows) * rh + (24 if letter in ('b', 'd') else 6)
        H = max(H, y + 20)
        if h == 0:  # colour key, under the left half (one row shorter than the right)
            ky = y + 6
            for kk, (col, txt) in enumerate([(DEP, 'reason that depends on power'), (SURV, 'reason that survives power'),
                                             (GREY1, 'no reason'), (GREY0, 'no examples')]):
                kx = X0 + 20 + (kk % 2) * 300
                kyy = ky + (kk // 2) * 22
                s.append(f'<rect x="{kx}" y="{kyy - 11}" width="12" height="12" rx="2" fill="{col}"/>')
                t(kx + 18, kyy, txt, 13.5, MUTED)
            H = max(H, ky + 30)
    s = [x.replace('BOTTOM', f'{H - 10:.0f}') for x in s]
    head_svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, sans-serif" fill="{INK}">',
                f'<rect width="{W}" height="{H}" fill="{BG}"/>']
    out = ROOT / 'figures' / ('battery-mock.svg' if mock else 'battery.svg')
    out.write_text('\n'.join(head_svg + s + ['</svg>']) + '\n', encoding='utf-8')
    print(out, H)


if __name__ == '__main__':
    main('--mock' in sys.argv)
