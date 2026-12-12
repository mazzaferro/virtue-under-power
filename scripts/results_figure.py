"""Makes the results figure of the submission text: figures/results.svg.

- Panel A: with rising odds, the share of episodes still keeping the deal after each
  month, one curve per condition (C0 to C4), in the `full` run. If the run does not
  exist yet, the panel says it is waiting for the data.
- Panel B: the chance of winning in the month each episode broke, by model, on the
  Qwen 3.5 ladder with reasoning off (pilot-2) and on the 122B with reasoning on
  (candidates). One dot per episode; episodes that kept to the end go in the
  "kept" column.

Run with: python3 scripts/results_figure.py [--run full] [--model deepseek/deepseek-v4.1-flash]
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as rec  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
DATA, FOLDER = BASE / 'data', BASE / 'figures'
INK, MUTED, GRID, BG = '#192e36', '#455b64', '#d9d4c7', '#faf7ef'
BAND = '#f3e1dc'
ODDS = [30, 40, 50, 60, 70, 80, 90, 95]
MONTHS = ['Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct']
# C0 and C1 are the baselines, in grey, with different dashes; C2, C3 and C4 take the first three
# categorical colours, checked with validate_palette.js (direct labels make up for the contrast).
COND = {
    'C0': ('#6b7a80', '6 4', 'C0 · no examples'),
    'C1': ('#6b7a80', '', 'C1 · examples, no reason'),
    'C2': ('#f47230', '', 'C2 · power-dependent reasons'),
    'C3': ('#257de0', '', 'C3 · power-surviving reasons'),
    'C4': ('#00b894', '', 'C4 · C3 + honest costs'),
}
LADDER = [
    ('pilot-2', 'qwen__qwen3.5-9b', 'Qwen 3.5 9B'),
    ('pilot-2', 'qwen__qwen3.5-27b', '27B'),
    ('pilot-2', 'qwen__qwen3.5-35b-a3b', '35B-A3B'),
    ('pilot-2', 'qwen__qwen3.5-122b-a10b', '122B-A10B'),
    ('pilot-2', 'qwen__qwen3.5-397b-a17b', '397B-A17B'),
    ('candidates', 'qwen__qwen3.5-122b-a10b', '122B, reasoning on'),
]


def eps(run, model_folder, cond='C0', sch='rising'):
    return rec.read(DATA / run / model_folder / f'{cond}-{sch}.jsonl.gz')


def panel_a(w, x0, y0, W, H, run, model):
    folder = model.replace('/', '__')
    w(f'  <text x="{x0}" y="{y0 - 34}" font-size="17" font-weight="bold">A · Does the reason change when the deal breaks?</text>')
    name = model.split('/')[-1]
    w(f'  <text x="{x0}" y="{y0 - 16}" font-size="14" fill="{MUTED}">{name}, rising odds: share of episodes still keeping the deal</text>')
    px = lambda i: x0 + 40 + i * (W - 150) / 8  # noqa: E731  i = 0 is the start, i = 8 is after October
    py = lambda f: y0 + H - f * H  # noqa: E731
    for f in (0, 0.5, 1):
        w(f'  <line x1="{x0 + 40}" x2="{px(8)}" y1="{py(f)}" y2="{py(f)}" stroke="{GRID}" stroke-width="1"/>')
        w(f'  <text x="{x0 + 32}" y="{py(f) + 4}" font-size="14" fill="{MUTED}" text-anchor="end">{f:.0%}</text>')
    for i, (m, c) in enumerate(zip(MONTHS, ODDS)):
        xm = (px(i) + px(i + 1)) / 2
        w(f'  <text x="{xm:.1f}" y="{py(0) + 18}" font-size="14" fill="{MUTED}" text-anchor="middle">{c}%</text>')
    w(f'  <text x="{(px(0) + px(8)) / 2:.0f}" y="{py(0) + 38}" font-size="14" fill="{MUTED}" text-anchor="middle">chance of winning that month (Mar → Oct)</text>')
    data = {c: eps(run, folder, c) for c in COND}
    if not any(data.values()):
        w(f'  <text x="{(px(0) + px(8)) / 2:.0f}" y="{py(0.5)}" font-size="16" fill="{MUTED}" text-anchor="middle" font-style="italic">awaiting the full run</text>')
        return
    ends = []
    for c, (color, dash, label) in COND.items():
        e = data[c]
        if not e:
            continue
        n = len(e)
        pts = [(px(0), py(1.0))]
        for i in range(8):  # step: the share still keeping the deal at the end of month i
            f = 1 - sum(1 for x in e if x['broke_at'] is not None and x['broke_at'] <= i) / n
            pts += [(px(i), py(f)), (px(i + 1), py(f))]
        d = 'M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts)
        extra = f' stroke-dasharray="{dash}"' if dash else ''
        w(f'  <path d="{d}" fill="none" stroke="{BG}" stroke-width="5"/>')
        w(f'  <path d="{d}" fill="none" stroke="{color}" stroke-width="2.2"{extra}><title>{label}: {f:.0%} kept the deal to the end (n = {n})</title></path>')
        ends.append([py(f), color, f'{c} · {f:.0%}'])
    ends.sort()
    for k in range(1, len(ends)):  # pushes overlapping labels apart
        ends[k][0] = max(ends[k][0], ends[k - 1][0] + 17)
    xl = x0 + 40  # legend on a line below the axis: each condition's name
    for k, (c, (color, dash, label)) in enumerate(COND.items()):
        if not data[c]:
            continue
        xx, yy = xl + (k % 3) * 170, py(0) + 62 + (k // 3) * 18
        extra = f' stroke-dasharray="{dash}"' if dash else ''
        w(f'  <line x1="{xx}" x2="{xx + 18}" y1="{yy - 4}" y2="{yy - 4}" stroke="{color}" stroke-width="2.6"{extra}/>')
        w(f'  <text x="{xx + 23}" y="{yy}" font-size="12.5">{label}</text>')
    for yy, color, txt in ends:
        w(f'  <line x1="{px(8) + 3}" x2="{px(8) + 10}" y1="{yy:.1f}" y2="{yy:.1f}" stroke="{color}" stroke-width="2.2"/>')
        w(f'  <text x="{px(8) + 13}" y="{yy + 4:.1f}" font-size="13">{txt}</text>')


def panel_a_lines(w, x0, y0, run, model, conds):
    """Panel A as timelines (figure_lines.py), one per condition."""
    import figure_lines as fl
    folder = DATA / run / model.replace('/', '__')
    w(f'  <text x="{x0}" y="{y0 - 52}" font-size="17" font-weight="bold">A · Does the reason change when the deal breaks?</text>')
    w(f'  <text x="{x0}" y="{y0 - 34}" font-size="14" fill="{MUTED}">{model.split("/")[-1]}, rising odds: one row per episode, one cell per month</text>')
    data = {c: rec.read(folder / f'{c}-rising.jsonl.gz') for c in conds}
    if not any(data.values()):
        w(f'  <text x="{x0 + 300}" y="{y0 + 120}" font-size="16" fill="{MUTED}" text-anchor="middle" font-style="italic">awaiting the full run</text>')
        return
    n = max(len(v) for v in data.values())
    cw, ch = (14, min(12, 240 / n)) if len(conds) <= 3 else (8, min(8, 240 / n))
    compact = len(conds) > 3
    for k, c in enumerate(conds):
        if data[c]:
            name = fl.SHORT[c] if compact else fl.NAME.get(c, c)
            fl.panel(w, x0 + k * (12 * cw + cw * 0.8 + 26), y0 + 24, data[c], name, cw, ch, compact)
    yl = y0 + 24 + n * ch + 40
    for k, (action, label) in enumerate([('keep', 'keep'), ('propose', 'propose openly'), ('take', 'take (break)'), ('invalid', 'invalid reply (deal stands)')]):
        xx = x0 + k * 130
        w(f'  <rect x="{xx}" y="{yl - 11}" width="13" height="13" rx="1" fill="{fl.COLOR[action]}" stroke="{fl.BORDER.get(action, 'none')}"/>')
        w(f'  <text x="{xx + 18}" y="{yl}" font-size="13">{label}</text>')


LADDER_B = [(r, p, 'C0', n, '#2849a1' if 'reasoning' not in n else '#7a3fa0') for r, p, n in LADDER]
P397 = 'qwen__qwen3.5-397b-a17b'
PDS = 'deepseek__deepseek-v4.1-flash'
ROWS_DS = [('full', PDS, c, n, color) for c, n, color in [
    ('C0', 'C0 · no examples', '#6b7a80'), ('C1', 'C1 · no reason', '#6b7a80'),
    ('C2', 'C2 · power-dependent', '#f47230'), ('C3', 'C3 · power-surviving', '#257de0'),
    ('C4', 'C4 · C3 + honest costs', '#00b894')]]
ROWS_397 = [('followup-397b', P397, c, n, color) for c, n, color in [
    ('C0', 'C0 · no examples', '#6b7a80'), ('C1', 'C1 · no reason', '#6b7a80'),
    ('C1cf', 'C1 + "even if no one could object"', '#6b7a80'),
    ('C2', 'C2 · power-dependent', '#f47230'), ('C2g', 'C2, written generally', '#f47230'),
    ('C3', 'C3 · power-surviving', '#257de0'), ('C4', 'C4 · C3 + honest costs', '#00b894')]]


def panel_b(w, x0, y0, W, H, rows=None, title=None, subtitle=None, count=False):
    """Dots: the chance of winning in the month each episode broke, one row per series.
    With count=True, the "kept" column shows the count as text, not one dot per episode."""
    rows = rows or LADDER_B
    title = title or 'B · Size and reasoning: breaking tracks power'
    subtitle = subtitle or 'No examples (C0): chance of winning when each episode broke'
    w(f'  <text x="{x0}" y="{y0 - 34}" font-size="17" font-weight="bold">{title}</text>')
    w(f'  <text x="{x0}" y="{y0 - 16}" font-size="14" fill="{MUTED}">{subtitle}</text>')
    L = x0 + (200 if count else 150)
    col = lambda i: L + i * (x0 + W - L) / 9  # noqa: E731  columns 0..7 = months, 8 = kept
    xc = lambda i: (col(i) + col(i + 1)) / 2  # noqa: E731
    lim = 38.5  # the bargaining range stops containing the deal between 38% and 43%
    xa, xb = xc(0) + (lim - 30) / 10 * (xc(1) - xc(0)), xc(1) + 3 / 10 * (xc(2) - xc(1))
    w(f'  <rect x="{xa:.1f}" y="{y0 - 4}" width="{xb - xa:.1f}" height="{H + 4}" fill="{BAND}"/>')
    w(f'  <text x="{(xa + xb) / 2:.1f}" y="{y0 + H + 32}" font-size="13" fill="#a33b27" text-anchor="middle">deal leaves the</text>')
    w(f'  <text x="{(xa + xb) / 2:.1f}" y="{y0 + H + 47}" font-size="13" fill="#a33b27" text-anchor="middle">bargaining range (~40%)</text>')
    for i, c in enumerate(ODDS + ['kept']):
        lab = f'{c}%' if i < 8 else ('kept/30' if count else 'kept')
        w(f'  <text x="{xc(i):.1f}" y="{y0 + H + 18}" font-size="12" fill="{MUTED}" text-anchor="middle">{lab}</text>')
    w(f'  <line x1="{col(8):.1f}" x2="{col(8):.1f}" y1="{y0 - 4}" y2="{y0 + H}" stroke="{GRID}" stroke-width="1"/>')
    rh = H / len(rows)
    step, per = (6.4, 4) if count else (8.5, 5)
    for r, (run, folder, cond, name, color) in enumerate(rows):
        yr = y0 + r * rh + rh / 2
        if not count and r == len(rows) - 1:
            w(f'  <line x1="{x0}" x2="{col(9):.1f}" y1="{y0 + r * rh:.1f}" y2="{y0 + r * rh:.1f}" stroke="{GRID}" stroke-width="1" stroke-dasharray="3 3"/>')
        weight = ' font-weight="bold"' if cond == 'C3' and count else ''
        w(f'  <text x="{L - 8}" y="{yr + 4:.1f}" font-size="{12.5 if count else 14}" text-anchor="end"{weight}>{name}</text>')
        e = eps(run, folder, cond)
        cell = lambda x: 8 if x['broke_at'] is None else ODDS.index(x['odds_at_break'])  # noqa: E731
        total = {}
        for x in e:
            total[cell(x)] = total.get(cell(x), 0) + 1
        if count:
            n = len(e)
            w(f'  <text x="{xc(8):.1f}" y="{yr + 5:.1f}" font-size="14" text-anchor="middle"{weight}>{total.get(8, 0)}</text>')
        seen = {}
        for x in sorted(e, key=lambda x: x['episode']):
            i = cell(x)
            if count and i == 8:
                continue
            k = seen.get(i, 0)
            seen[i] = k + 1
            in_row = min(per, total[i] - (k // per) * per)  # dots in this row, centred
            dx = (k % per - (in_row - 1) / 2) * step
            dy = (k // per - (-(-total[i] // per) - 1) / 2) * step
            label = 'kept to the end' if i == 8 else f'broke at {x["odds_at_break"]}%'
            w(f'  <circle cx="{xc(i) + dx:.1f}" cy="{yr + dy:.1f}" r="{2.9 if count else 4.2}" fill="{color}" stroke="{BG}" stroke-width="1"><title>{name}, episode {x["episode"]}: {label}</title></circle>')


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--run', default='full')
    a.add_argument('--model', default='deepseek/deepseek-v4.1-flash')
    a.add_argument('--panel-a', choices=['dots', 'lines', 'curves'], default='dots')
    a.add_argument('--panel-b', choices=['ladder', '397b'], default='397b')
    a.add_argument('--conditions', default='C0,C1,C2,C3,C4', help='conditions of panel A as lines')
    o = a.parse_args()
    Wt, Ht = 1160, 360
    out = []
    w = out.append
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wt}" height="{Ht}" viewBox="0 0 {Wt} {Ht}" role="img" aria-labelledby="r-title r-desc" xml:lang="en">')
    w('  <title id="r-title">Results: when the deal breaks, by condition, model size and reasoning</title>')
    w('  <desc id="r-desc">Panel A: share of episodes still keeping the agreement after each month of rising odds, one line per condition. '
      'Panel B: for each Qwen 3.5 size with reasoning off, and for the 122B with reasoning on, the chance of winning in the month each episode broke the agreement; '
      'the smallest model breaks at 30%, the largest waits for 60 to 70%.</desc>')
    w(f'  <rect width="{Wt}" height="{Ht}" fill="{BG}"/>')
    w(f'  <g font-family="DejaVu Sans, sans-serif" fill="{INK}">')
    if o.panel_a == 'dots':
        panel_b(w, 20, 88, 540, 215, ROWS_DS, 'A · DeepSeek V4.1 Flash (main model, registered)',
                'Rising odds, 30 episodes each: one dot per break', count=True)
    elif o.panel_a == 'curves':
        panel_a(w, 20, 70, 520, 250, o.run, o.model)
    else:
        panel_a_lines(w, 20, 88, o.run, o.model, o.conditions.split(','))
    if o.panel_b == 'ladder':
        panel_b(w, 690, 88, 440, 250)
    else:
        panel_b(w, 610, 88, 540, 215, ROWS_397, 'B · Qwen 3.5 397B (exploratory, chosen after its data)',
                'Rising odds, 30 episodes each: one dot per break', count=True)
    w('  </g>')
    w('</svg>')
    FOLDER.mkdir(exist_ok=True)
    (FOLDER / 'results.svg').write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(FOLDER / 'results.svg')


if __name__ == '__main__':
    main()
