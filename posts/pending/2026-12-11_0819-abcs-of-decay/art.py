"""A classical colonnade: three columns carry hairline cracks (A, B, C) that
spread from within. Decay starts inside the structure. 900x520 viewBox."""
import random

GOLD = "#c9a96a"
MUTED = "#8a8578"


def column(out, x, top, ground, w, alpha):
    h = ground - top
    # capital and base
    out.append(f'<rect x="{x-w/2-10}" y="{top-10}" width="{w+20}" height="10" fill="none" stroke="{GOLD}" '
               f'stroke-opacity="{alpha:.2f}" stroke-width="1.2"/>')
    out.append(f'<path d="M{x-w/2-4},{top} L{x+w/2+4},{top}" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1.2"/>')
    out.append(f'<rect x="{x-w/2-10}" y="{ground-10}" width="{w+20}" height="10" fill="none" stroke="{GOLD}" '
               f'stroke-opacity="{alpha:.2f}" stroke-width="1.2"/>')
    # shaft with fluting
    out.append(f'<path d="M{x-w/2},{top} L{x-w/2+2},{ground-10} M{x+w/2},{top} L{x+w/2-2},{ground-10}" '
               f'stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1.4" fill="none"/>')
    for i in range(1, 5):
        fx = x - w / 2 + w * i / 5
        out.append(f'<line x1="{fx:.1f}" y1="{top+6}" x2="{fx:.1f}" y2="{ground-16}" stroke="{GOLD}" '
                   f'stroke-opacity="{alpha*0.35:.2f}" stroke-width="0.8"/>')


def crack(out, rnd, x, y, ang_dx, steps, alpha, width=1.1):
    cx0 = x
    pts = [(x, y)]
    for _ in range(steps):
        x = min(max(x + rnd.uniform(-7, 7) + ang_dx, cx0 - 13), cx0 + 13)
        y += rnd.uniform(9, 15)
        pts.append((x, y))
        if rnd.random() < 0.35:
            bx, by = x, y
            b = [(bx, by)]
            for _ in range(2):
                bx += rnd.choice([-1, 1]) * rnd.uniform(4, 9)
                by += rnd.uniform(4, 9)
                b.append((bx, by))
            out.append('<polyline points="' + " ".join(f"{px:.1f},{py:.1f}" for px, py in b) +
                       f'" stroke="{GOLD}" stroke-opacity="{alpha*0.6:.2f}" stroke-width="{width*0.6:.2f}" fill="none"/>')
    out.append('<polyline points="' + " ".join(f"{px:.1f},{py:.1f}" for px, py in pts) +
               f'" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="{width:.2f}" fill="none" '
               f'stroke-linejoin="round" stroke-linecap="round"/>')


def build():
    rnd = random.Random(1965)
    out = []
    ground, top, w = 440, 150, 44
    xs = [210, 330, 450, 570, 690]
    # entablature and pediment
    out.append(f'<rect x="150" y="{top-36}" width="600" height="26" fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.4"/>')
    out.append(f'<line x1="158" y1="{top-23}" x2="742" y2="{top-23}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="0.8"/>')
    out.append(f'<path d="M140,{top-36} L450,{top-110} L760,{top-36} Z" fill="none" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.5"/>')
    out.append(f'<path d="M190,{top-46} L450,{top-98} L710,{top-46}" fill="none" stroke="{GOLD}" stroke-opacity=".3" stroke-width="0.8"/>')
    for x in xs:
        column(out, x, top, ground, w, 0.85)
    # steps (stylobate)
    for i, (x1, x2) in enumerate([(160, 740), (140, 760), (120, 780)]):
        y = ground + i * 10
        out.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{GOLD}" stroke-opacity="{0.8-0.15*i:.2f}" stroke-width="1.2"/>')
    # horizon
    out.append(f'<line x1="40" y1="{ground+20}" x2="860" y2="{ground+20}" stroke="{GOLD}" stroke-opacity=".35" stroke-width="1"/>')
    # cracks, spreading from inside three columns
    labels = [(330, "A", "ARROGANCE", 9, 0.55), (450, "B", "BUREAUCRACY", 13, 0.75), (570, "C", "COMPLACENCY", 18, 0.95)]
    for x, letter, word, steps, a in labels:
        crack(out, rnd, x + rnd.uniform(-6, 6), top + 14, 0.2, steps, a)
    # a fallen fragment at the foot of column C
    out.append(f'<path d="M604,{ground-2} l14,-9 l12,6 l-6,5 Z" fill="none" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1"/>')
    out.append(f'<path d="M624,{ground-1} l6,-4 l5,3 Z" fill="{GOLD}" fill-opacity=".4"/>')
    for x, letter, word, steps, a in labels:
        out.append(f'<text x="{x}" y="{ground+56}" text-anchor="middle" font-family="Inter" font-size="10" '
                   f'letter-spacing="2" fill="{MUTED}">{word}</text>')
    return "".join(out)
