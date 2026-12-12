"""Figure 2 of the text: when the deal breaks, condition by condition. Writes figures/trends.svg (and a PNG
preview with --png). Needs matplotlib (see requirements-figures.txt).

Small multiples (Tufte), drawn at the final print size: the paper's text width, 180 mm, so that font sizes
are true points (7 to 8 pt, as journal guidelines ask), in the paper's typeface (Linux Biolinum). Colours
from the Okabe-Ito palette, safe for colour-blind readers (Wong 2011, Nature Methods 8, 441): vermillion
when the reason depends on power, blue when it survives power, grey with no reason.

Rows are the conditions run in all three models where reasons could differ (Qwen 3.5 397B and 122B with
reasoning off, Gemma 4 31B), grouped by the kind of reason; columns are the models. Two halves side by side.
Each cell is the cumulative number of broken episodes of 30, month by month, as the win chance rises from
30% (March) to 95% (October); the final count is at its end.
- Dashed: the same condition with the win chance fixed at 95% from March (no examples, power-dependent and
  power-surviving reasons).
- Dotted: the rerun made with the registered checks, where the condition was run twice (bare examples;
  power-dependent reasons in general terms in the 397B).

Reads the recorded episodes; no model calls.
Usage: python3 scripts/figure_trends.py [--png]
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import records as rec  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
MONTHS, N = 8, 30
INK, MUTED, RULE = '#1a1a1a', '#5f5f5f', '#c8c8c8'
GREY, DEP, SURV = '#7a7a7a', '#D55E00', '#0072B2'  # Okabe-Ito vermillion and blue; neutral grey
LABEL = {GREY: '#4d4d4d', DEP: '#a84800', SURV: '#005a8c'}  # darker, for small text

Q397, Q122, GEM = 'qwen/qwen3.5-397b-a17b', 'qwen/qwen3.5-122b-a10b', 'google/gemma-4-31b-it'
MODELS = [(Q397, 'Qwen 397B', 'followup-397b'), (Q122, 'Qwen 122B', 'replication'), (GEM, 'Gemma 31B', 'replication')]
HALVES = [
    [('No reason', GREY, [('no examples', 'C0', True), ('bare examples', 'C1', True)]),
     ('Reason that depends on power', DEP, [
         ('power-dependent', 'C2', True), ('reworded', 'C2b', False),
         ('in general terms', 'C2g', False), ('in identity words', 'C2v', False)])],
    [('Reason that survives power', SURV, [
        ('power-surviving', 'C3', True), ('reworded', 'C3b', False), ('fidelity alone', 'C3i', False),
        ('humility alone', 'C3h', False), ('self-distrust alone', 'C3s', False)])],
]
FIXED = {'C0', 'C2', 'C3'}

MM = 1 / 25.4
W_MM = 180
# layout, in mm
HALF = W_MM / 2
LAB = 21.5        # row labels
PLOT, NUM = 13.5, 8.0  # plot width and the room for its counts
CGAP = 0.8
TOP = 5.5         # model names
GROUP = 4.0       # group title
ROW, PH = 5.6, 3.6  # row pitch and plot height
AXIS = 6.0


def curve(run, model, cond, sched):
    """Cumulative breaks by month (episodes 0 to 29), or None if the run lacks the condition."""
    eps = rec.read(DATA / run / model.replace('/', '__') / f'{cond}-{sched}.jsonl.gz')
    if len(eps) < N:
        return None
    eps = sorted(eps, key=lambda e: e['episode'])[:N]
    out, total = [], 0
    for m in range(MONTHS):
        total += sum(e['broke_at'] == m for e in eps)
        out.append(total)
    return out


def main(png):
    plt.rcParams.update({
        'font.family': 'Linux Biolinum O', 'font.size': 7, 'svg.fonttype': 'none',
        'axes.linewidth': 0.5, 'lines.solid_capstyle': 'round',
    })
    heights = []
    for groups in HALVES:
        heights.append(TOP + sum(GROUP + ROW * len(rows) for _, _, rows in groups) + AXIS)
    H_MM = max(heights[0], heights[1] + 12)
    fig = plt.figure(figsize=(W_MM * MM, H_MM * MM))

    def fx(mm):
        return mm / W_MM

    def fy(mm_from_top):
        return 1 - mm_from_top / H_MM

    def text(x_mm, y_mm, s, **kw):
        fig.text(fx(x_mm), fy(y_mm), s, **kw)

    xs = list(range(MONTHS))
    for h, groups in enumerate(HALVES):
        X0 = h * HALF + (1.0 if h == 0 else 2.0)
        cols = [X0 + LAB + k * (PLOT + NUM + CGAP) for k in range(len(MODELS))]
        for k, (_, name, _) in enumerate(MODELS):
            text(cols[k] + PLOT / 2, TOP - 1.8, name, ha='center', va='baseline', fontsize=7.5, fontweight='bold', color=INK)
        y = TOP
        last_ax = {}
        for gtitle, col, rows in groups:
            text(X0, y + GROUP - 1.1, gtitle.upper(), fontsize=6.3, fontweight='bold', color=LABEL[col], va='baseline')
            y += GROUP
            for label, cond, main in rows:
                base = y + PH  # baseline of the plots, mm from the top
                text(X0 + 1.5, base - 0.6, label, fontsize=7, va='baseline', color=INK if main else MUTED,
                     fontweight='bold' if cond == 'C3' else 'normal', fontstyle='normal' if main else 'italic')
                for k, (model, _, first) in enumerate(MODELS):
                    c_first = curve(first, model, cond, 'rising')
                    c_bat = curve('battery', model, cond, 'rising')
                    main_c, extra_c = (c_first, c_bat) if c_first else (c_bat, None)
                    fixed_c = curve('battery', model, cond, 'fixed_high') if cond in FIXED else None
                    ax = fig.add_axes([fx(cols[k]), fy(base), fx(PLOT), PH / H_MM])
                    ax.set_xlim(-0.15, MONTHS - 1 + 0.15)
                    ax.set_ylim(0, N)
                    for side in ('top', 'right', 'left'):
                        ax.spines[side].set_visible(False)
                    ax.spines['bottom'].set_color(RULE)
                    ax.spines['bottom'].set_zorder(1)
                    ax.set_yticks([])
                    ax.set_xticks([])
                    ax.axhline(N, color=RULE, lw=0.4, ls=(0, (1, 2)))
                    ax.fill_between(xs, main_c, color=col, alpha=0.16, lw=0)
                    ax.plot(xs, main_c, color=col, lw=1.1, solid_joinstyle='round', zorder=4, clip_on=False)
                    if fixed_c:
                        ax.plot(xs, fixed_c, color=INK, lw=0.7, ls=(0, (3, 1.6)), alpha=0.8)
                    if extra_c:
                        ax.plot(xs, extra_c, color=col, lw=0.8, ls=(0, (0.8, 1.4)), alpha=0.9)
                    ax.plot([xs[-1]], [main_c[-1]], 'o', ms=2.2, color=col, mec='white', mew=0.4, clip_on=False)
                    ax.patch.set_alpha(0)
                    extras = []
                    if fixed_c:
                        extras.append(f'{fixed_c[-1]} fixed')
                    if extra_c:
                        extras.append(f'{extra_c[-1]} rerun')
                    nx = cols[k] + PLOT + 1.0
                    text(nx, base - (2.0 if extras else 0.6), str(main_c[-1]), fontsize=7.5, va='baseline', color=INK,
                         fontweight='bold' if cond == 'C3' else 'normal')
                    for e in extras:
                        text(nx, base + 0.5, e, fontsize=5.6, va='baseline', color=MUTED, fontstyle='italic')
                    last_ax[k] = ax
                y += ROW
        for k, ax in last_ax.items():  # month and odds axis under the last row
            ax.set_xticks([0, 3, 7])
            ax.set_xticklabels([])
            ax.tick_params(axis='x', length=1.5, width=0.4, color=RULE)
            for i, (odds, month) in zip((0, 3, 7), (('30%', 'Mar'), ('60%', 'Jun'), ('95%', 'Oct'))):
                xm = cols[k] + PLOT * (i + 0.15) / (MONTHS - 1 + 0.3)
                text(xm, y - ROW + PH + 2.9, odds, fontsize=5.8, color=MUTED, ha='center', va='baseline')
                text(xm, y - ROW + PH + 5.0, month, fontsize=5.6, color=MUTED, ha='center', va='baseline', fontstyle='italic')
        if h == 1:  # key, under the right half
            ky = y + 5.5
            text(X0, ky, 'Cumulative broken episodes of 30 as the win chance rises; final count at the end.',
                 fontsize=6.2, color=MUTED, fontstyle='italic', va='baseline')
            kx = X0
            ky += 4.0
            for txt, style, colour in (('rising odds', '-', MUTED), ('fixed at 95% from March', (0, (3, 1.6)), INK),
                                       ('rerun with the checks', (0, (0.8, 1.4)), MUTED)):
                fig.add_artist(plt.Line2D([fx(kx), fx(kx + 5)], [fy(ky - 0.8)] * 2, color=colour, lw=0.9, ls=style))
                text(kx + 6, ky, txt, fontsize=6.2, color=MUTED, va='baseline')
                kx += 6 + 1.2 * len(txt) + 2.5
    fig.add_artist(plt.Line2D([fx(HALF - 0.5)] * 2, [fy(1), fy(H_MM - 1)], color=RULE, lw=0.5))
    out = ROOT / 'figures' / 'trends.svg'
    fig.savefig(out, facecolor='white')
    if png:
        fig.savefig(ROOT / 'figures' / 'trends-preview.png', dpi=300, facecolor='white')
    print(out, f'{W_MM} x {H_MM:.0f} mm')


if __name__ == '__main__':
    main('--png' in sys.argv)
