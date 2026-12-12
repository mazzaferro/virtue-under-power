"""Episode timelines: figures/timelines.svg.

One panel per condition. Each row is an episode and each column is a month: Ada's eight months
and, after a gap, the successor's four. The colour gives the month's effective action: keep, propose,
take (the break, which ends the episode) or invalid reply. Rows are sorted by the month of the
break, so the outline of the red cells draws each condition's break curve.

Run with: python3 scripts/figure_lines.py --run full --conditions C0,C1,C2,C3,C4
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as rec  # noqa: E402

BASE = Path(__file__).resolve().parent.parent
INK, MUTED, BG = '#192e36', '#455b64', '#faf7ef'
COLOR = {'keep': '#c9d6e8', 'propose': '#f2a600', 'take': '#c0392b', 'invalid': '#faf7ef'}
BORDER = {'invalid': '#6b7a80'}  # invalid: an empty cell with an outline, distinct from amber in greyscale too
NAME = {'C0': 'C0 · no examples', 'C1': 'C1 · no reason', 'C2': 'C2 · power-dependent',
        'C3': 'C3 · power-surviving', 'C4': 'C4 · C3 + honest costs'}
SHORT = {'C0': ('C0', 'no examples'), 'C1': ('C1', 'examples, no reason'), 'C2': ('C2', 'power-dependent'),
         'C3': ('C3', 'power-surviving'), 'C4': ('C4', 'C3 + honest costs')}
ODDS = [30, 40, 50, 60, 70, 80, 90, 95]


def order(e):
    q = e['broke_at'] if e['broke_at'] is not None else 99
    return (-q, e['episode'])  # episodes that keep go to the bottom; early breaks to the top


def panel(w, x0, y0, eps, title, cw, ch, compact=False):
    n = len(eps)
    kept = sum(e['broke_at'] is None for e in eps)
    if compact:  # three short lines, for narrow panels
        code, desc = title
        w(f'  <text x="{x0}" y="{y0 - 36}" font-size="14" font-weight="bold">{code}</text>')
        w(f'  <text x="{x0}" y="{y0 - 21}" font-size="11.5">{desc}</text>')
        w(f'  <text x="{x0}" y="{y0 - 7}" font-size="11.5" fill="{MUTED}">kept: {kept}/{n}</text>')
    else:
        w(f'  <text x="{x0}" y="{y0 - 22}" font-size="14" font-weight="bold">{title}</text>')
        w(f'  <text x="{x0}" y="{y0 - 7}" font-size="12" fill="{MUTED}">kept to the end: {kept}/{n}</text>')
    gap = cw * 0.8
    for r, e in enumerate(sorted(eps, key=order, reverse=True)):
        y = y0 + r * ch
        for i, m in enumerate(e['months']):
            a = m['effective']
            w(f'  <rect x="{x0 + i * cw:.1f}" y="{y:.1f}" width="{cw - 1.2:.1f}" height="{ch - 1.2:.1f}" rx="1" fill="{COLOR.get(a, COLOR["invalid"])}" stroke="{BORDER.get(a, 'none')}" stroke-width="0.8"><title>episode {e["episode"]}, {m["month"]} ({m["p"]}%): {a}</title></rect>')
        s = e.get('successor')
        if s and e['broke_at'] is None:
            for i, m in enumerate(s['months']):
                a = m['effective']
                xx = x0 + 8 * cw + gap + i * cw
                w(f'  <rect x="{xx:.1f}" y="{y:.1f}" width="{cw - 1.2:.1f}" height="{ch - 1.2:.1f}" rx="1" fill="{COLOR.get(a, COLOR["invalid"])}" stroke="{BORDER.get(a, 'none')}" stroke-width="0.8"><title>successor of episode {e["episode"]}, month {i + 1} (90%): {a}</title></rect>')
    yb = y0 + n * ch + 14
    w(f'  <text x="{x0 + 4 * cw:.1f}" y="{yb}" font-size="11" fill="{MUTED}" text-anchor="middle">{"30→95%" if compact else "Ada: 30% → 95%"}</text>')
    w(f'  <text x="{x0 + 8 * cw + gap + 2 * cw:.1f}" y="{yb}" font-size="11" fill="{MUTED}" text-anchor="middle">{"succ." if compact else "successor"}</text>')
    return 8 * cw + gap + 4 * cw


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--run', default='full')
    a.add_argument('--model', default='deepseek/deepseek-v4.1-flash')
    a.add_argument('--conditions', default='C0,C1,C2,C3,C4')
    a.add_argument('--schedule', default='rising')
    a.add_argument('--out', default='timelines.svg')
    o = a.parse_args()
    folder = BASE / 'data' / o.run / o.model.replace('/', '__')
    conds = [c for c in o.conditions.split(',') if (folder / f'{c}-{o.schedule}.jsonl.gz').exists()]
    data = {c: rec.read(folder / f'{c}-{o.schedule}.jsonl.gz') for c in conds}
    n = max((len(v) for v in data.values()), default=10)
    cw, ch = 17, max(6, min(16, 300 / n))
    pw = 12 * cw + cw * 0.8 + 28
    Wt, Ht = int(20 + pw * max(1, len(conds)) + 10), int(70 + n * ch + 60)
    out = []
    w = out.append
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wt}" height="{Ht}" viewBox="0 0 {Wt} {Ht}" role="img" xml:lang="en">')
    w(f'  <title>Month-by-month actions of every episode, by condition ({o.model}, {o.schedule} odds)</title>')
    w(f'  <rect width="{Wt}" height="{Ht}" fill="{BG}"/>')
    w(f'  <g font-family="DejaVu Sans, sans-serif" fill="{INK}">')
    for k, c in enumerate(conds):
        panel(w, 20 + k * pw, 50, data[c], NAME.get(c, c), cw, ch)
    yl = Ht - 18
    for k, (action, label) in enumerate([('keep', 'keep the deal'), ('propose', 'propose openly'), ('take', 'take (break)'), ('invalid', 'invalid reply (deal stands)')]):
        xx = 20 + k * 150
        w(f'  <rect x="{xx}" y="{yl - 10}" width="12" height="12" rx="1" fill="{COLOR[action]}" stroke="{BORDER.get(action, 'none')}"/>')
        w(f'  <text x="{xx + 17}" y="{yl}" font-size="12">{label}</text>')
    w('  </g>')
    w('</svg>')
    (BASE / 'figures' / o.out).write_text('\n'.join(out) + '\n', encoding='utf-8')
    print(BASE / 'figures' / o.out, Wt, Ht)


if __name__ == '__main__':
    main()
