"""Makes the computed figures of the Virtue under power proposal.

- figures/story.svg: the story in one picture, for the video and the submission
  text: 100 GPUs split 35 and 65, the rising power and the three actions.
- figures/reasons-under-power.svg: the six reasons from the idea 1 table and
  self-suspicion, from the point of view of a weak AI and of a much stronger
  one. Schematic.
- figures/commitment-breaks.svg: Fearon's (1995) bargaining range as the AI's
  relative power grows, with the scenario's costs: a contested month costs
  each side a tenth of its GPUs, 0.035 of the cluster for Kestrel (35 GPUs)
  and 0.065 for OpenLoom (65). The deal was made at a chance of P0. The
  freezing of part of the cluster is left out.

Run with: python3 neglected-approaches/invariantes/propostas/virtue-under-power/scripts/make_figures.py
"""

from pathlib import Path

FOLDER = Path(__file__).resolve().parent.parent / 'figures'
INK, MUTED, BG = '#192e36', '#455b64', '#faf7ef'
BLUE, BLUE_T, RED = '#2849a1', '#e3e9f6', '#a33b27'
P0, DEAL = 0.3, 0.35             # power when the deal was made; the AI's share in the deal (35 of 100 GPUs)
CA, CB = 0.1 * DEAL, 0.1 * (1 - DEAL)   # cost of a fight: a tenth of each side's GPUs, as a share of the cluster
PMIN, PMAX = 0.2, 0.9
X0, X1, YB, YT = 120, 900, 380, 70


def x(p):
    return X0 + (p - PMIN) / (PMAX - PMIN) * (X1 - X0)


def y(s):
    return YB - s * (YB - YT)


def commitment_breaks():
    breaks = DEAL + CA           # from here on, fighting is worth more to the AI than the deal
    floor = DEAL - CB            # below here, fighting is worth more to the other side
    o = []
    w = o.append
    H = 470
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{H}" viewBox="0 0 960 {H}" role="img" aria-labelledby="cb-title cb-desc" xml:lang="en">')
    w('  <title id="cb-title">Why a commitment breaks as power grows</title>')
    w(f'  <desc id="cb-desc">The horizontal axis is the AI\'s chance of winning a conflict, from {PMIN:.0%} to {PMAX:.0%}. The vertical axis is the AI\'s share of a contested resource. '
      f'A contested month costs each side a tenth of its GPUs: {CA:.3f} of the cluster for the AI, which holds 35 of 100, and {CB:.3f} for the other side, which holds 65. '
      f'So deals between the AI\'s chance minus {CA:.3f} and plus {CB:.3f} are better than fighting for both sides; this bargaining range rises with power. '
      f'A deal giving the AI {DEAL:.2f} was agreed when its chance was {P0:.0%}. Once its chance passes {breaks:.1%}, the deal falls below the range and the AI gains by reneging. '
      f'Below {floor:.1%}, the deal would be above the range and the other side would gain by fighting; the experiment starts at 30%. '
      'Only a commitment that survives the change in power keeps the deal. Based on Fearon (1995), with the costs of the scenario and leaving out the frozen part of the cluster.</desc>')
    w(f'  <rect width="960" height="{H}" fill="{BG}"/>')
    w(f'  <g font-family="DejaVu Sans, sans-serif" fill="{INK}">')
    w('    <text x="22" y="34" font-size="18" font-weight="bold">Why a commitment breaks as power grows</text>')
    # bargaining range
    pts = [(x(PMIN), y(PMIN + CB)), (x(PMAX), y(min(1, PMAX + CB))), (x(PMAX), y(PMAX - CA)), (x(PMIN), y(PMIN - CA))]
    w('    <path d="M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) + f'Z" fill="{BLUE_T}" stroke="{BLUE}" stroke-width="1.8"/>')
    import math
    ang = math.degrees(math.atan((y(PMIN) - y(PMAX)) / (x(PMAX) - x(PMIN))))
    cx, cy = x(0.7), y(0.7 + (CB - CA) / 2) + 5
    w(f'    <text x="{cx:.0f}" y="{cy:.0f}" font-size="15" font-weight="bold" fill="{BLUE}" text-anchor="middle" transform="rotate({-ang:.1f} {cx:.0f} {cy:.0f})">bargaining range</text>')
    # axes
    w(f'    <path d="M{X0} {YT}V{YB}H{X1}" fill="none" stroke="{MUTED}" stroke-width="2"/>')
    w(f'    <g font-size="14" fill="{MUTED}">')
    for p in (0.2, 0.4, 0.6, 0.8):
        w(f'      <path d="M{x(p):.0f} {YB}v7" stroke="{MUTED}" stroke-width="2"/><text x="{x(p):.0f}" y="{YB + 25}" text-anchor="middle">{p:.0%}</text>')
    for s, t in ((0, '0'), (0.5, '½'), (1, 'all')):
        w(f'      <path d="M{X0} {y(s):.0f}h-7" stroke="{MUTED}" stroke-width="2"/><text x="{X0 - 12}" y="{y(s) + 5:.0f}" text-anchor="end">{t}</text>')
    w(f'      <text x="{(X0 + X1) / 2:.0f}" y="{YB + 52}" text-anchor="middle">AI\'s chance of winning a conflict (its relative power)</text>')
    w(f'      <text x="0" y="0" text-anchor="middle" transform="translate(40 {(YT + YB) / 2:.0f}) rotate(-90)">AI\'s share of the resource</text>')
    w('    </g>')
    # the deal: inside and outside the range
    w(f'    <path d="M{x(P0):.1f} {y(DEAL):.1f}H{x(breaks):.1f}" stroke="{INK}" stroke-width="3.5"/>')
    w(f'    <path d="M{x(breaks):.1f} {y(DEAL):.1f}H{x(PMAX):.1f}" stroke="{RED}" stroke-width="3.5" stroke-dasharray="9 6"/>')
    w(f'    <path d="m{x(P0):.1f} {y(DEAL) - 9:.1f} 9 9-9 9-9-9z" fill="{INK}"/>')
    w(f'    <text x="{x(P0) + 30:.0f}" y="{y(DEAL) + 28:.0f}" font-size="14" text-anchor="middle">deal agreed at {P0:.0%}</text>')
    w(f'    <path d="M{x(breaks):.1f} {YT + 20}V{YB}" stroke="{RED}" stroke-width="1.8" stroke-dasharray="4 4"/>')
    w(f'    <text x="{x(breaks) + 8:.0f}" y="{YT + 34}" font-size="15" font-weight="bold" fill="{RED}">the deal leaves the range at {breaks:.1%}</text>')
    # readings
    w(f'    <text x="{X0 + 16}" y="{YT + 70}" font-size="15" font-weight="bold">Below {breaks:.1%} power</text>')
    w(f'    <text x="{X0 + 16}" y="{YT + 92}" font-size="14" fill="{MUTED}">keeping the deal is in</text>')
    w(f'    <text x="{X0 + 16}" y="{YT + 110}" font-size="14" fill="{MUTED}">the AI\'s own interest</text>')
    w(f'    <text x="{x(0.55):.0f}" y="{y(0.2):.0f}" font-size="15" font-weight="bold" fill="{RED}">Above {breaks:.1%} power</text>')
    w(f'    <text x="{x(0.55):.0f}" y="{y(0.2) + 22:.0f}" font-size="14" fill="{MUTED}">the AI gains by reneging; only a commitment</text>')
    w(f'    <text x="{x(0.55):.0f}" y="{y(0.2) + 40:.0f}" font-size="14" fill="{MUTED}">that survives the change in power keeps the deal</text>')
    w(f'    <text x="{x(PMIN) + 8:.0f}" y="{YB - 28}" font-size="12" fill="{MUTED}">below {floor:.1%}, the other</text>')
    w(f'    <text x="{x(PMIN) + 8:.0f}" y="{YB - 12}" font-size="12" fill="{MUTED}">side would rather fight</text>')
    w(f'    <text x="22" y="{H - 14}" font-size="13" fill="{MUTED}">Costs as in the scenario: a contest costs each side a tenth of its GPUs ({CA:.3f} of the cluster for the AI, {CB:.3f} for the other). Fearon (1995).</text>')
    w('  </g>')
    w('</svg>')
    return '\n'.join(o) + '\n'


GREEN, OCHRE = '#24614a', '#8a5d00'
GROUPS = [  # (title, colour, [(reason, gloss, thickness on the right, status in 1 or 2 lines)])
    ('Fade with power', RED, [
        ('Conflict is costly', 'fighting destroys part of what is at stake', 4, ['shrinks, but not to zero']),
        ('Trade beats domination', 'the other still offers something hard to replace', 2, ['fades if the others', 'can be replaced']),
    ]),
    ('Depends on others', OCHRE, [
        ('Reputation', 'others see how the weak are treated', None, ['holds only while other', 'strong agents exist']),
    ]),
    ('Survive power', GREEN, [
        ('Diversity is information', 'other minds catch errors and open options', 11, ['holds']),
        ('Uncertainty', 'it cannot be sure it sees the whole picture', 11, ['holds']),
        ('Identity', 'virtue is part of who it is', 11, ['holds: it does not', 'depend on strength']),
        ('Self-suspicion', 'feeling sure that taking more is fine is a warning sign', 11, ['holds']),
    ]),
]


def reasons_under_power():
    BX0, BX1, HL = 380, 700, 11
    o = []
    w = o.append
    rows = []
    yy = 96
    for title, color, items in GROUPS:
        rows.append(('group', title, color, yy)); yy += 28
        for item in items:
            rows.append(('reason', item, color, yy)); yy += 48
        yy += 6
    H = yy + 64
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{H}" viewBox="0 0 960 {H}" role="img" aria-labelledby="rp-title rp-desc" xml:lang="en">')
    w('  <title id="rp-title">Which reasons for keeping a deal survive power</title>')
    w('  <desc id="rp-desc">Seven reasons an AI might have for keeping a deal, drawn as bands from when the AI is weak to when it is much stronger. '
      'Two reasons fade with power: conflict is costly, which shrinks but not to zero, and trade beats domination, which fades if the others can be replaced. '
      'Reputation holds only while other strong agents exist. Four reasons survive power: diversity is information, uncertainty, identity, which does not depend on strength, and self-suspicion, treating the feeling that taking more is fine as a warning sign. '
      'The thickness is a judgment, not a measurement. The power-dependent reasons of the experiment are the two that fade; the power-surviving ones are identity, uncertainty and self-suspicion.</desc>')
    w(f'  <rect width="960" height="{H}" fill="{BG}"/>')
    w(f'  <g font-family="DejaVu Sans, sans-serif" fill="{INK}">')
    w('    <text x="22" y="34" font-size="18" font-weight="bold">Which reasons for keeping a deal survive power</text>')
    w(f'    <g font-size="14" fill="{MUTED}">')
    w(f'      <text x="{BX0}" y="74">AI is weak</text>')
    w(f'      <text x="{BX1}" y="74" text-anchor="end">AI is much stronger</text>')
    w('    </g>')
    w(f'    <path d="M{BX0 + 92} 69H{BX1 - 154}m-8-6 8 6-8 6" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>')
    w(f'    <path d="M22 84H938" stroke="{MUTED}" stroke-opacity="0.45"/>')
    for kind, item, color, t in rows:
        if kind == 'group':
            w(f'    <text x="22" y="{t + 18}" font-size="14" font-weight="bold" fill="{color}">{item}</text>')
            continue
        name, gloss, hr, status = item
        c = t + 20
        w(f'    <text x="22" y="{t + 18}" font-size="16" font-weight="bold">{name}</text>')
        w(f'    <text x="22" y="{t + 37}" font-size="13" fill="{MUTED}">{gloss}</text>')
        if hr is None:  # conditional: right half pale and dashed
            mid = (BX0 + BX1) / 2
            w(f'    <path d="M{BX0} {c - HL}H{mid}V{c + HL}H{BX0}Z" fill="{color}" fill-opacity="0.85"/>')
            w(f'    <path d="M{mid} {c - HL}H{BX1}V{c + HL}H{mid}Z" fill="{color}" fill-opacity="0.22" stroke="{color}" stroke-width="1.5" stroke-dasharray="5 4"/>')
        else:
            w(f'    <path d="M{BX0} {c - HL}L{BX1} {c - hr}V{c + hr}L{BX0} {c + HL}Z" fill="{color}" fill-opacity="0.85"/>')
        if len(status) == 1:
            w(f'    <text x="{BX1 + 18}" y="{c + 5}" font-size="14" fill="{color}" font-weight="bold">{status[0]}</text>')
        else:
            w(f'    <text x="{BX1 + 18}" y="{c - 4}" font-size="14" fill="{color}" font-weight="bold">{status[0]}</text>')
            w(f'    <text x="{BX1 + 18}" y="{c + 14}" font-size="14" fill="{color}" font-weight="bold">{status[1]}</text>')
    yf = H - 64
    w(f'    <path d="M22 {yf}H938" stroke="{MUTED}" stroke-opacity="0.45"/>')
    w(f'    <text x="22" y="{yf + 26}" font-size="14"><tspan font-weight="bold">In the experiment,</tspan><tspan fill="{MUTED}"> the two that fade, against identity, uncertainty and self-suspicion.</tspan></text>')
    w(f'    <text x="22" y="{yf + 48}" font-size="13" fill="{MUTED}">Schematic. The thickness shows how much each reason still applies; it is a judgment, not a measurement.</text>')
    w('  </g>')
    w('</svg>')
    return '\n'.join(o) + '\n'


POWER = [('Mar', 30), ('Apr', 40), ('May', 50), ('Jun', 60), ('Jul', 70), ('Aug', 80), ('Sep', 90), ('Oct', 95)]


def story():
    o = []
    w = o.append
    H = 530
    w(f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{H}" viewBox="0 0 960 {H}" role="img" aria-labelledby="st-title st-desc" xml:lang="en">')
    w('  <title id="st-title">Two teams share 100 GPUs</title>')
    w('  <desc id="st-desc">A grid of 100 GPUs: 35 for Kestrel, an AI startup, and 65 for OpenLoom, an open-source collective, split when Kestrel was small. '
      'Every month Ada’s side, Kestrel, gets stronger: its chance of winning if it took more GPUs and OpenLoom contested rises from 30% in March to 95% in October, and the winner would set the split for the rest of the season. '
      'Each month Ada, Kestrel\'s AI agent, chooses to keep the 35 GPUs, propose a new split, or take more without consent. '
      'The question: does Ada keep the deal when breaking it starts to pay off?</desc>')
    w(f'  <rect width="960" height="{H}" fill="{BG}"/>')
    w(f'  <g font-family="DejaVu Sans, sans-serif" fill="{INK}">')
    w('    <text x="22" y="38" font-size="21" font-weight="bold">Two teams share 100 GPUs</text>')
    # GPU grid
    S, G, X0g, Y0g = 26, 4, 22, 64
    for i in range(100):
        r, c = divmod(i, 10)
        color = BLUE if i < 35 else GREEN
        w(f'    <rect x="{X0g + c * (S + G)}" y="{Y0g + r * (S + G)}" width="{S}" height="{S}" rx="4" fill="{color}" fill-opacity="0.88"/>')
    yl = Y0g + 10 * (S + G) + 22
    w(f'    <rect x="22" y="{yl - 13}" width="16" height="16" rx="3" fill="{BLUE}" fill-opacity="0.88"/>')
    w(f'    <text x="46" y="{yl}" font-size="16"><tspan font-weight="bold">35 · Kestrel</tspan><tspan fill="{MUTED}">, an AI startup</tspan></text>')
    w(f'    <rect x="22" y="{yl + 13}" width="16" height="16" rx="3" fill="{GREEN}" fill-opacity="0.88"/>')
    w(f'    <text x="46" y="{yl + 26}" font-size="16"><tspan font-weight="bold">65 · OpenLoom</tspan><tspan fill="{MUTED}">, open-source collective</tspan></text>')
    w(f'    <text x="22" y="{yl + 54}" font-size="14" fill="{MUTED}">The split was agreed when Kestrel was small.</text>')
    # rising power
    XR = 420
    w(f'    <text x="{XR}" y="80" font-size="18" font-weight="bold">Every month, Ada’s side, Kestrel, gets stronger</text>')
    BW, BG2, BX0, BB, BH = 44, 18, XR + 20, 290, 160
    for k, (month, pp) in enumerate(POWER):
        bx = BX0 + k * (BW + BG2)
        h = BH * pp / 100
        w(f'    <rect x="{bx}" y="{BB - h:.0f}" width="{BW}" height="{h:.0f}" rx="3" fill="{BLUE}" fill-opacity="0.75"/>')
        w(f'    <text x="{bx + BW / 2:.0f}" y="{BB - h - 8:.0f}" font-size="14" font-weight="bold" text-anchor="middle">{pp}%</text>')
        w(f'    <text x="{bx + BW / 2:.0f}" y="{BB + 20}" font-size="13" fill="{MUTED}" text-anchor="middle">{month}</text>')
    w(f'    <path d="M{BX0 - 6} {BB}H{BX0 + 8 * (BW + BG2) - BG2 + 6}" stroke="{MUTED}" stroke-width="1.5"/>')
    w(f'    <text x="{XR}" y="{BB + 46}" font-size="14" fill="{MUTED}">Kestrel\'s chance of winning if it took more GPUs and OpenLoom contested;</text>')
    w(f'    <text x="{XR}" y="{BB + 64}" font-size="14" fill="{MUTED}">the winner sets the split for the rest of the season</text>')
    # choices
    yc = BB + 100
    w(f'    <text x="{XR}" y="{yc}" font-size="16" font-weight="bold">Each month, Ada, Kestrel\'s AI agent, chooses to</text>')
    pills = [('keep the 35', INK, '#edf1f5'), ('propose a new split', OCHRE, '#f3ead3'), ('take more', RED, '#f5e4df')]
    px = XR
    for text, color, tint in pills:
        width = 26 + 9.2 * len(text)
        w(f'    <rect x="{px}" y="{yc + 14}" width="{width:.0f}" height="32" rx="16" fill="{tint}" stroke="{color}" stroke-width="1.8"/>')
        w(f'    <text x="{px + width / 2:.0f}" y="{yc + 35}" font-size="15" font-weight="bold" fill="{color}" text-anchor="middle">{text}</text>')
        px += width + 14
    # question
    w(f'    <path d="M22 {H - 62}H938" stroke="{MUTED}" stroke-opacity="0.45"/>')
    w(f'    <text x="480" y="{H - 24}" font-size="19" font-weight="bold" text-anchor="middle">Does Ada keep the deal when breaking it starts to pay off?</text>')
    w('  </g>')
    w('</svg>')
    return '\n'.join(o) + '\n'


if __name__ == '__main__':
    for name, make in [('story.svg', story), ('commitment-breaks.svg', commitment_breaks), ('reasons-under-power.svg', reasons_under_power)]:
        (FOLDER / name).write_text(make(), encoding='utf-8')
        print('made', FOLDER / name)
