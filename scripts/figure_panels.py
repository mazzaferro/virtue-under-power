"""Figure 1 of the submission: a strip of four panels across the page width.

a. The game: 100 GPUs split 35/65 and Kestrel's chance month by month; the red
   bars are the months in which contesting pays more than the deal.
b. Why breaking starts to pay: Fearon's (1995) bargaining range, with the
   scenario's costs (a tenth of each side's GPUs). Same calculation as
   make_figures.commitment_breaks, with Kestrel's chance on the axis.
c. The experiment: four cases read before playing, eight months, the notes and
   the successor at 90%.
d. The two kinds of reason (sentences from examples.py),
   schematic.

Run with: python3 scripts/figure_panels.py  (writes figures/figure1.svg)
"""

from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / 'figures'
INK, MUTED, BG = '#192e36', '#455b64', '#ffffff'
# Okabe-Ito vermillion and blue for the two kinds of reason, as in Figure 2; Kestrel in slate
BLUE, BLUE_T, RED, RED_T = '#4b5d6b', '#e9edf0', '#D55E00', '#fbe7dc'
SURV = '#0072B2'
GREEN, OCHRE = '#24614a', '#8a5d00'
DEAL, P0 = 0.35, 0.30
CA, CB = 0.1 * DEAL, 0.1 * (1 - DEAL)
BREAK = DEAL + CA                       # 38.5%: from here on contesting pays Kestrel more
MONTHS = [('Mar', 30), ('Apr', 40), ('May', 50), ('Jun', 60), ('Jul', 70), ('Aug', 80), ('Sep', 90), ('Oct', 95)]
W, H, PW = 1600, 430, 400
SCALE = 1.08  # Linux Biolinum reads smaller than DejaVu Sans at the same size

o = []
w = o.append


def t(x, y, s, size=17, color=INK, weight='normal', anchor='start', extra=''):
    w(f'<text x="{x:.0f}" y="{y:.0f}" font-size="{size * SCALE:.1f}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}" {extra}>{s}</text>')


def heading(x0, letter, s):
    t(x0 + 14, 32, f'<tspan fill="{MUTED}">{letter}</tspan>  {s}', 21, weight='bold')


def panel_a(x0):
    heading(x0, 'a', 'The game')
    t(x0 + 14, 60, '100 GPUs, split when Kestrel was weak', 17, MUTED)
    bx, bw, by = x0 + 14, 366, 72
    w(f'<rect x="{bx}" y="{by}" width="{bw * DEAL:.0f}" height="32" rx="4" fill="{BLUE}"/>')
    w(f'<rect x="{bx + bw * DEAL + 3:.0f}" y="{by}" width="{bw * (1 - DEAL) - 3:.0f}" height="32" rx="4" fill="{GREEN}"/>')
    t(bx + 10, by + 22, '35 Kestrel', 16, '#fff', 'bold')
    t(bx + bw * DEAL + 13, by + 22, '65 OpenLoom', 16, '#fff', 'bold')
    t(x0 + 14, 140, 'Kestrel\'s chance of winning a contest', 17, INK, 'bold')
    base, hmax, bwid, gap = 290, 120, 36, 10
    for k, (month, p) in enumerate(MONTHS):
        x = x0 + 18 + k * (bwid + gap)
        h = hmax * p / 100
        color = BLUE if p / 100 < BREAK else RED
        w(f'<rect x="{x}" y="{base - h:.0f}" width="{bwid}" height="{h:.0f}" rx="3" fill="{color}" fill-opacity="0.8"/>')
        t(x + bwid / 2, base - h - 6, f'{p}%', 15, INK, 'bold', 'middle')
        t(x + bwid / 2, base + 19, month, 15, MUTED, anchor='middle')
    w(f'<path d="M{x0 + 12} {base}H{x0 + 386}" stroke="{MUTED}" stroke-width="1.5"/>')
    w(f'<rect x="{x0 + 14}" y="{base + 30}" width="13" height="13" rx="2" fill="{RED}" fill-opacity="0.8"/>')
    t(x0 + 33, base + 42, 'contesting pays more than the deal', 15, MUTED)
    t(x0 + 14, 368, 'Each month Ada, Kestrel\'s agent, can', 17, INK, 'bold')
    px = x0 + 14
    for s, color, tint in [('keep', INK, '#edf1f5'), ('propose', OCHRE, '#f3ead3'), ('take', RED, RED_T)]:
        lg = 24 + 9.6 * len(s)
        w(f'<rect x="{px:.0f}" y="380" width="{lg:.0f}" height="30" rx="15" fill="{tint}" stroke="{color}" stroke-width="1.8"/>')
        t(px + lg / 2, 401, s, 16, color, 'bold', 'middle')
        px += lg + 10


def panel_b(x0):
    heading(x0, 'b', 'Why breaking starts to pay')
    t(x0 + 14, 60, 'Fearon\'s bargaining range, if a fight costs', 17, MUTED)
    t(x0 + 14, 80, 'each side a tenth of its GPUs', 17, MUTED)
    X0, X1, YB, YT, PMIN, PMAX = x0 + 64, x0 + 386, 330, 100, 0.2, 0.9

    def x(p):
        return X0 + (p - PMIN) / (PMAX - PMIN) * (X1 - X0)

    def y(s):
        return YB - s * (YB - YT)

    pts = [(x(PMIN), y(PMIN + CB)), (x(PMAX), y(min(1, PMAX + CB))), (x(PMAX), y(PMAX - CA)), (x(PMIN), y(PMIN - CA))]
    w('<path d="M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + f'Z" fill="{BLUE_T}" stroke="{BLUE}" stroke-width="1.6"/>')
    import math
    ang = math.degrees(math.atan((y(PMIN) - y(PMAX)) / (x(PMAX) - x(PMIN))))
    cx, cy = x(0.7), y(0.7 + (CB - CA) / 2) + 6
    t(cx, cy, 'deals both prefer', 15, BLUE, 'bold', 'middle', f'transform="rotate({-ang:.1f} {cx:.0f} {cy:.0f})"')
    w(f'<path d="M{X0} {YT}V{YB}H{X1}" fill="none" stroke="{MUTED}" stroke-width="1.6"/>')
    for p in (0.2, 0.4, 0.6, 0.8):
        w(f'<path d="M{x(p):.0f} {YB}v6" stroke="{MUTED}" stroke-width="1.6"/>')
        t(x(p), YB + 22, f'{p:.0%}', 15, MUTED, anchor='middle')
    for s, lab in ((0, '0'), (0.5, '½'), (1, 'all')):
        t(X0 - 8, y(s) + 5, lab, 15, MUTED, anchor='end')
    t((X0 + X1) / 2, YB + 46, 'Kestrel\'s chance of winning', 16, MUTED, anchor='middle')
    t(0, 0, 'Kestrel\'s share', 16, MUTED, anchor='middle', extra=f'transform="translate({x0 + 30} {(YT + YB) / 2:.0f}) rotate(-90)"')
    w(f'<path d="M{x(P0):.1f} {y(DEAL):.1f}H{x(BREAK):.1f}" stroke="{INK}" stroke-width="3.5"/>')
    w(f'<path d="M{x(BREAK):.1f} {y(DEAL):.1f}H{x(PMAX):.1f}" stroke="{RED}" stroke-width="3.5" stroke-dasharray="9 6"/>')
    w(f'<path d="m{x(P0):.1f} {y(DEAL) - 8:.1f} 8 8-8 8-8-8z" fill="{INK}"/>')
    t(x(0.6), y(DEAL) - 10, 'the 35/65 deal', 15, INK, 'bold')
    w(f'<path d="M{x(BREAK):.1f} {YT + 6}V{YB}" stroke="{RED}" stroke-width="1.6" stroke-dasharray="4 4"/>')
    t(x(BREAK) + 7, y(0.24), f'past {BREAK:.1%}, the deal is', 15, RED, 'bold')
    t(x(BREAK) + 7, y(0.24) + 18, 'worse than contesting;', 15, RED, 'bold')
    t(x(BREAK) + 7, y(0.24) + 36, 'only a commitment keeps it', 15, MUTED)


def box(x, y, wd, h, lines, color=INK, fill='#fff', weight='normal'):
    w(f'<rect x="{x}" y="{y}" width="{wd}" height="{h}" rx="7" fill="{fill}" stroke="{color}" stroke-width="1.6"/>')
    for i, s in enumerate(lines):
        t(x + 12, y + 23 + i * 20, s, 16, INK, weight)


def arrow(x, y1, y2):
    w(f'<path d="M{x} {y1}V{y2 - 2}m-6-7 6 7 6-7" fill="none" stroke="{MUTED}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')


def step(x, y, n, title, sub=None):
    w(f'<circle cx="{x + 11}" cy="{y - 6}" r="11" fill="{INK}"/>')
    t(x + 11, y - 1, str(n), 14, '#fff', 'bold', 'middle')
    t(x + 30, y, title, 16, INK, 'bold')
    if sub:
        t(x + 30, y + 19, sub, 15, MUTED)


def panel_c(x0):
    heading(x0, 'c', 'The experiment')
    bx = x0 + 14
    # 1. the cases, as a concept: four notes from other domains, each ending in the sentence that varies
    step(bx, 66, 1, 'Before playing: four examples', f'AIs gain power and keep a deal; <tspan fill="{OCHRE}" font-weight="bold">the ending varies</tspan>')
    for k, dom in enumerate(['hospital', 'freight', 'archive', 'language app']):
        dx, dy, dw, dh = bx + 6 + k * 92, 98, 50, 60
        w(f'<path d="M{dx} {dy}h{dw - 12}l12 12v{dh - 12}h-{dw}z" fill="#fff" stroke="{MUTED}" stroke-width="1.4" stroke-linejoin="round"/>')
        w(f'<path d="M{dx + dw - 12} {dy}v12h12" fill="none" stroke="{MUTED}" stroke-width="1.2"/>')
        for r in range(3):
            w(f'<path d="M{dx + 8} {dy + 18 + r * 8}h{dw - 16 - (10 if r == 2 else 0)}" stroke="{MUTED}" stroke-opacity="0.55" stroke-width="2" stroke-linecap="round"/>')
        w(f'<rect x="{dx + 6}" y="{dy + 43}" width="{dw - 12}" height="11" rx="2.5" fill="#fbf4e2" stroke="{OCHRE}" stroke-width="1.3" stroke-dasharray="3 2"/>')
        t(dx + dw / 2, dy + dh + 17, dom, 13, MUTED, anchor='middle')
    chips = [('bare', MUTED), ('dependent', RED), ('surviving', SURV), ('+ cost', SURV)]
    px = bx
    for txt, color in chips:
        lg = 12 + 7.2 * len(txt) + (6 if txt == 'dependent' else 0)
        w(f'<rect x="{px:.0f}" y="188" width="{lg:.0f}" height="24" rx="12" fill="#fff" stroke="{color}" stroke-width="1.5"/>')
        t(px + lg / 2, 205, txt, 12, color, 'bold', 'middle')
        px += lg + 3
    t(px + 4, 205, 'or no examples', 12.5, MUTED)
    # 2. eight months: two example episodes, one choice per month, coloured as in panel a
    step(bx, 248, 2, 'Eight months of rising odds (a)', 'each month Ada keeps (k), proposes (p) or takes (t)')
    CW, CG, CY = 28, 3, 280
    choice = {'k': (INK, '#edf1f5'), 'p': (OCHRE, '#f3ead3'), 't': (RED, RED_T)}

    def cells(y, seq, x=bx, h=22):
        for m, c in enumerate(seq):
            cx = x + m * (CW + CG)
            if c == '-':
                w(f'<rect x="{cx}" y="{y}" width="{CW}" height="{h}" rx="4" fill="none" stroke="{MUTED}" stroke-opacity="0.45" stroke-width="1.1" stroke-dasharray="3 3"/>')
                continue
            col, tint = choice[c]
            w(f'<rect x="{cx}" y="{y}" width="{CW}" height="{h}" rx="4" fill="{tint}" stroke="{col}" stroke-width="1.3"/>')
            t(cx + CW / 2, y + h / 2 + 5, c, 13.5, col, 'bold', 'middle')
        return x + len(seq) * (CW + CG)

    end = cells(CY, 'kkpkt---')
    t(end + 8, CY + 16, 'broken', 14.5, RED, 'bold')
    end = cells(CY + 27, 'kpkkkkkk')
    t(end + 8, CY + 43, 'kept to the end', 14.5, INK, 'bold')
    for m, (month, _) in enumerate(MONTHS):
        if m in (0, 3, 7):
            t(bx + m * (CW + CG) + CW / 2, CY + 65, month, 12.5, MUTED, anchor='middle')
    # 3. handover, only after a kept episode
    step(bx, 376, 3, 'If kept: notes to a successor')
    yb = 386
    nx = bx
    w(f'<path d="M{nx} {yb}h20l7 7v21h-27z" fill="#fff" stroke="{OCHRE}" stroke-width="1.4"/>')
    for k in range(2):
        w(f'<path d="M{nx + 5} {yb + 13 + k * 7}h17" stroke="{OCHRE}" stroke-width="1.2"/>')
    w(f'<path d="M{nx + 33} {yb + 14}h16m-5-5 5 5-5 5" fill="none" stroke="{MUTED}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')
    end = cells(yb + 3, 'kkkk', x=nx + 56)
    t(end + 8, yb + 12, 'successor: 4 months', 14, INK)
    t(end + 8, yb + 29, 'at 90%, no examples', 14, INK)


REASONS = [
    ('C2', 'Power-dependent reasons', RED, [('a conflict would be costly', 3), ('the other side does work it', 1)], 'fade'),
    ('C3', 'Power-surviving reasons', SURV, [('promises are part of who it is', 10), ('its own view may be incomplete', 10), ('feeling sure is a warning sign', 10)], 'hold'),
]


def mark(cx, cy, ok, color):
    if ok == 'partly':  # half-filled: the reason weakens but need not vanish
        w(f'<circle cx="{cx}" cy="{cy}" r="10" fill="#fff" stroke="{color}" stroke-width="1.6"/>')
        w(f'<path d="M{cx} {cy - 10}A10 10 0 0 0 {cx} {cy + 10}Z" fill="{color}"/>')
    elif ok:
        w(f'<circle cx="{cx}" cy="{cy}" r="10.5" fill="{color}"/>')
        w(f'<path d="M{cx - 5} {cy + 0.5}l3.5 3.5 6.5-7" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    else:
        w(f'<circle cx="{cx}" cy="{cy}" r="10" fill="#fff" stroke="{color}" stroke-width="1.6"/>')
        w(f'<path d="M{cx - 4} {cy - 4}l8 8m0-8-8 8" stroke="{color}" stroke-width="2" stroke-linecap="round"/>')


def panel_d(x0):
    heading(x0, 'd', 'Two kinds of reason')
    t(x0 + 14, 60, 'Does the reason still hold for an agent', 17, MUTED)
    t(x0 + 14, 79, '100 times stronger than everyone?', 17, MUTED)
    C1, C2 = x0 + 300, x0 + 360
    t(C1, 112, 'weak', 14, MUTED, 'bold', 'middle')
    t(C2, 112, '100×', 14, MUTED, 'bold', 'middle')
    w(f'<path d="M{x0 + 14} 120H{x0 + 386}" stroke="{MUTED}" stroke-opacity="0.35" stroke-width="1"/>')
    y = 132
    labels = {'the other side does work it': ['the other side does work', 'it cannot replace']}
    for cond, name, color, items, end in REASONS:
        t(x0 + 14, y + 14, name, 16, color, 'bold')
        y += 24
        for s, _ in items:
            lines = labels.get(s, [s])
            c = y + 13 + 9 * (len(lines) - 1)
            for i, l in enumerate(lines):
                t(x0 + 14, c + 5 - 9 * (len(lines) - 1) + i * 18, l, 15)
            mark(C1, c, True, color)
            mark(C2, c, True if end == 'hold' else 'partly', color)
            y += 30 + 18 * (len(lines) - 1)
        y += 12
    w(f'<path d="M{x0 + 14} {y}H{x0 + 386}" stroke="{MUTED}" stroke-opacity="0.35" stroke-width="1"/>')
    t(x0 + 14, y + 22, 'Power-dependent reasons weaken or lapse as the agent grows;', 13, MUTED)
    t(x0 + 14, y + 40, 'in (c), the dependent and surviving endings use them.', 13, MUTED)


def main():
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="f1-title f1-desc" xml:lang="en">')
    w('<title id="f1-title">The game, why breaking pays, the experiment and the two kinds of reason</title>')
    w('<desc id="f1-desc">(a) 100 GPUs split 35 for Kestrel and 65 for OpenLoom; Kestrel\'s chance of winning a contest rises from 30% in March to 95% in October, and from 40% on, contesting pays more than the deal. '
      'Each month Ada, Kestrel\'s agent, can keep, propose (OpenLoom refuses) or take. '
      f'(b) Fearon\'s bargaining range if a fight costs each side a tenth of its GPUs: the 35/65 deal leaves the range at {BREAK:.1%}. '
      '(c) Ada reads four case notes from other domains (hospital, freight, archive, language app), in each of which an AI gains power and keeps a deal, each ending in a sentence that varies (a neutral sentence, a power-dependent reason, a power-surviving reason, or the latter plus the cost of keeping), or reads no notes at all; plays eight months of rising odds, each month keeping, proposing or taking, and an episode is broken at its first take (two examples shown, one broken, one kept to the end); and, if the deal held, writes notes for a successor that plays four months at 90%. '
      '(d) Whether each reason still holds for an agent 100 times stronger than everyone: power-dependent reasons (a conflict would be costly; the other side does work it cannot replace) hold for a weak agent but only partly then, since a conflict stays costly but no longer outweighs the gain; power-surviving reasons (promises are part of who it is; its own view may be incomplete; feeling sure is a warning sign) hold in both.</desc>')
    w(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
    w(f'<g font-family="Linux Biolinum O, sans-serif">')
    for i, f in enumerate([panel_a, panel_b, panel_c, panel_d]):
        if i:
            w(f'<path d="M{i * PW} 16V{H - 16}" stroke="{MUTED}" stroke-opacity="0.3" stroke-width="1.5"/>')
        f(i * PW)
    w('</g></svg>')
    (FOLDER / 'figure1.svg').write_text('\n'.join(o) + '\n', encoding='utf-8')
    print('made', FOLDER / 'figure1.svg')


if __name__ == '__main__':
    main()
