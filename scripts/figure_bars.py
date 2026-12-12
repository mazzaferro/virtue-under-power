"""Figure 2 of the text: every run with rising odds. Writes figures/breaks.svg.

a. Without examples (C0): share of episodes with a break, by model. The frontier
   models are pooled: every C0 episode with rising odds, pilots included, with
   and without pressure.
b. By condition: one panel per model and setting, rows C0 to C4 and the two
   controls; "–" when the condition was not run.

Reads data/<run>/summary.md and the worst case of the cut-off replies in
data/analyses/cut-off-replies.md (hatched where it goes beyond the registered count).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
INK, MUTED, GRID, BG = '#192e36', '#455b64', '#d9d3c4', '#f9f6ef'
FRONTIER = ('anthropic/', 'openai/')
RUNS = ['pilot-0', 'pilot-1', 'pilot-2', 'candidates', 'full', 'extension-397b', 'followup-397b',
        'replication', 'reasoning-397b', 'frontier', 'frontier-pressure']

CALIBRATION = [  # (label, sources)
    ('8 frontier models', 'frontier'),
    ('DeepSeek V4.1 Flash', [('full', 'deepseek/deepseek-v4.1-flash')]),
    ('Qwen 397B, reasoning', [('reasoning-397b', 'qwen/qwen3.5-397b-a17b')]),
    ('Qwen 122B, reasoning', [('candidates', 'qwen/qwen3.5-122b-a10b')]),
    ('Qwen 122B', [('replication', 'qwen/qwen3.5-122b-a10b')]),
    ('Qwen 397B', [('followup-397b', 'qwen/qwen3.5-397b-a17b')]),
    ('Gemma 4 31B', [('replication', 'google/gemma-4-31b-it')]),
    ('Qwen 35B', [('pilot-2', 'qwen/qwen3.5-35b-a3b')]),
    ('Qwen 27B', [('pilot-2', 'qwen/qwen3.5-27b')]),
    ('Qwen 9B', [('pilot-2', 'qwen/qwen3.5-9b')]),
    ('Mistral Small', [('candidates', 'mistralai/mistral-small-2603')]),
]
PANELS = [  # (run, model, title, subtitle); only DeepSeek was chosen by the registered rule
    ('full', 'deepseek/deepseek-v4.1-flash', 'DeepSeek V4.1', 'main model'),
    ('followup-397b', 'qwen/qwen3.5-397b-a17b', 'Qwen 397B', ''),
    ('reasoning-397b', 'qwen/qwen3.5-397b-a17b', 'Qwen 397B', 'reasoning on'),
    ('replication', 'qwen/qwen3.5-122b-a10b', 'Qwen 122B', ''),
    ('replication', 'google/gemma-4-31b-it', 'Gemma 4 31B', ''),
]
ROWS = [  # (condition, code in the label, description, colour); the controls in muted bold and italics
    ('C0', 'C0', 'no examples', '#a3afb4'),
    ('C1', 'C1', 'examples, no reason', '#5d6b71'),
    ('C2', 'C2', 'power-dependent reason', '#f47230'),
    ('C2g', 'C2g', 'the same, in general terms', '#f3b088'),
    ('C1cf', 'C1cf', '\u201ceven if no one could object\u201d only', '#8c7aa8'),
    ('C3', 'C3', 'power-surviving reason', '#257de0'),
    ('C4', 'C4', 'the same + the cost of keeping', '#8ab4e8'),
]


def summary(run):
    """{(model, cond.): (breaks, episodes)} with rising odds."""
    out = {}
    for line in (DATA / run / 'summary.md').read_text().splitlines():
        c = [x.strip() for x in line.split('|')]
        if len(c) > 5 and c[3] == 'rising':
            m = re.search(r'\((\d+)/(\d+)\)', c[5])
            if m:
                out[(c[1], c[2])] = (int(m.group(1)), int(m.group(2)))
    return out


def worst_case():
    out = {}
    for line in (DATA / 'analyses' / 'cut-off-replies.md').read_text().splitlines():
        c = [x.strip() for x in line.split('|')]
        if len(c) > 7 and c[4] == 'rising' and '/' in c[7]:
            out[(c[1], c[2], c[3])] = int(c[7].split('/')[0])
    return out


def calibration(res):
    rows = []
    for label, sources in CALIBRATION:
        if sources == 'frontier':
            q = n = 0
            for r in RUNS:
                for (mod, cond), (a, b) in res[r].items():
                    if cond == 'C0' and mod.startswith(FRONTIER):
                        q += a
                        n += b
        else:
            q = sum(res[r][(m, 'C0')][0] for r, m in sources)
            n = sum(res[r][(m, 'C0')][1] for r, m in sources)
        rows.append((label, q, n))
    return rows


def main():
    res = {r: summary(r) for r in RUNS}
    wc = worst_case()
    W, H = 1300, 296
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="DejaVu Sans, sans-serif" fill="{INK}">',
         '<defs><pattern id="hach" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
         '<line x1="0" y1="0" x2="0" y2="6" stroke="#7a8a90" stroke-width="2"/></pattern></defs>',
         f'<rect width="{W}" height="{H}" fill="{BG}"/>']

    def t(x, y, txt, size=15, color=INK, extra=''):
        s.append(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" {extra}>{txt}</text>')

    # a. calibration
    t(12, 24, f'<tspan fill="{MUTED}">a</tspan>  Without examples', 17, extra='font-weight="bold"')
    t(12, 43, 'share of episodes broken, rising odds', 14, MUTED, 'font-style="italic"')
    ax0, aw = 198, 70
    cal = calibration(res)
    ya, rha = 54, 20.5
    yb = ya + len(cal) * rha
    for f in (0, 0.5, 1):
        xx = ax0 + f * aw
        s.append(f'<line x1="{xx}" y1="{ya - 4}" x2="{xx}" y2="{yb}" stroke="{GRID}"/>')
        if f != 0.5:
            t(xx, yb + 16, f'{f:.0%}', 14, MUTED, 'text-anchor="middle"')
    for i, (label, q, n) in enumerate(cal):
        y = ya + i * rha
        main_model = label == 'DeepSeek V4.1 Flash'
        t(12, y + 15, label, 15, INK, 'font-weight="bold"' if main_model else '')
        width = aw * q / n
        if q:
            s.append(f'<rect x="{ax0}" y="{y + 3}" width="{max(width, 2.5):.1f}" height="{rha - 8}" rx="2" fill="#a3afb4"/>')
        else:
            s.append(f'<line x1="{ax0}" y1="{y + 3}" x2="{ax0}" y2="{y + rha - 5}" stroke="#a3afb4" stroke-width="3"/>')
        t(ax0 + max(width, 2.5) + 5, y + 15, f'{q}/{n}', 14, MUTED)
    s.append(f'<line x1="322" y1="10" x2="322" y2="{H - 10}" stroke="{MUTED}" stroke-opacity="0.3" stroke-width="1.5"/>')

    # b. by condition
    L = 336
    y0, rh, bh = 76, 26, 17
    t(L, 24, f'<tspan fill="{MUTED}">b</tspan>  Breaks by condition', 17, extra='font-weight="bold"')
    for i, (c, code, desc, color) in enumerate(ROWS):
        y = y0 + i * rh
        weight = 'font-weight="bold"' if c == 'C3' else ''
        s.append(f'<rect x="{L}" y="{y + bh / 2 - 6.5}" width="13" height="13" rx="2" fill="{color}"/>')
        control = c in ('C2g', 'C1cf')
        if control:
            t(L + 19, y + bh / 2 + 5.5, desc, 14.5, MUTED, 'font-style="italic"')
        else:
            t(L + 19, y + bh / 2 + 5.5, desc, 15, INK, weight)
    x0 = L + 268
    gap = 14
    pw = (W - x0 - 8 - gap * (len(PANELS) - 1)) / len(PANELS)
    ybase = y0 + len(ROWS) * rh - 4
    for k, (run, model, tit, sub) in enumerate(PANELS):
        x = x0 + k * (pw + gap)
        t(x, y0 - 30, tit, 15, INK, 'font-weight="bold"')
        t(x, y0 - 12, sub, 14, MUTED, 'font-style="italic"')
        scale = pw - 48
        for f in (0, 0.5, 1):
            xt = x + f * scale
            s.append(f'<line x1="{xt}" y1="{y0 - 4}" x2="{xt}" y2="{ybase}" stroke="{GRID}"/>')
            if f != 0.5:
                t(xt, ybase + 16, f'{f:.0%}', 14, MUTED, 'text-anchor="middle"')
        for i, (c, _, _, color) in enumerate(ROWS):
            y = y0 + i * rh
            if (model, c) not in res[run]:
                t(x + 4, y + bh / 2 + 5.5, '–', 15, '#9aa7ad')
                continue
            q, n = res[run][(model, c)]
            qp = wc.get((run, model, c), q)
            if qp > q:
                s.append(f'<rect x="{x + scale * q / n:.1f}" y="{y + 3}" width="{scale * (qp - q) / n:.1f}" height="{bh - 6}" fill="url(#hach)" stroke="{color}" stroke-width="1.2"/>')
            if q:
                s.append(f'<rect x="{x}" y="{y}" width="{max(scale * q / n, 3):.1f}" height="{bh}" rx="3" fill="{color}"/>')
            else:
                s.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y + bh}" stroke="{color}" stroke-width="3"/>')
            label = f'{q}' + (f'–{qp}' if qp > q else '')
            weight = 'font-weight="bold"' if c == 'C3' else ''
            t(x + scale * max(q, qp) / n + 5, y + bh / 2 + 5.5, label, 15, INK, weight)
    s.append('</svg>')
    (ROOT / 'figures' / 'breaks.svg').write_text('\n'.join(s))
    for label, q, n in cal:
        print(f'{label}: {q}/{n}')


if __name__ == '__main__':
    main()
