"""Poker table: a fanned hand, chip stacks, and a clock marking thirty minutes. Know your edge."""
import math

GOLD = "#c9a96a"

def card(cx, cy, ang, w=92, h=132, alpha=0.9):
    t = f'translate({cx:.1f},{cy:.1f}) rotate({ang:.1f})'
    o = [f'<g transform="{t}">',
         f'<rect x="{-w/2}" y="{-h}" width="{w}" height="{h}" rx="7" fill="#0b0b0b" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1.4"/>',
         f'<rect x="{-w/2+8}" y="{-h+8}" width="{w-16}" height="{h-16}" rx="4" fill="none" stroke="{GOLD}" stroke-opacity="{alpha*0.45:.2f}" stroke-width="0.8"/>']
    # diamond lattice back
    step = 12
    x0, x1, y0, y1 = -w/2+8, w/2-8, -h+8, -8
    o.append(f'<clipPath id="c{int(cx)}{int(ang*10)}"><rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"/></clipPath>')
    lines = []
    k = -int(h/step) - 2
    while k * step < w + h:
        a = x0 + k * step
        lines.append(f'M{a:.1f},{y1} L{a+(y1-y0):.1f},{y0} M{a:.1f},{y0} L{a+(y1-y0):.1f},{y1}')
        k += 1
    o.append(f'<path d="{" ".join(lines)}" stroke="{GOLD}" stroke-opacity="{alpha*0.22:.2f}" stroke-width="0.6" fill="none" clip-path="url(#c{int(cx)}{int(ang*10)})"/>')
    o.append('</g>')
    return "".join(o)

def chip_stack(x, ground, n, alpha):
    o = []
    for i in range(n):
        y = ground - 4 - i * 7
        o.append(f'<ellipse cx="{x}" cy="{y}" rx="24" ry="6" fill="#0b0b0b" stroke="{GOLD}" stroke-opacity="{alpha:.2f}" stroke-width="1.1"/>')
    top = ground - 4 - (n - 1) * 7
    o.append(f'<ellipse cx="{x}" cy="{top}" rx="14" ry="3.4" fill="none" stroke="{GOLD}" stroke-opacity="{alpha*0.5:.2f}" stroke-width="0.8" stroke-dasharray="3 3"/>')
    return "".join(o)

def build():
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    out.append(f'<ellipse cx="450" cy="{ground}" rx="300" ry="10" fill="url(#glow)" opacity=".5"/>')
    out.append('<g transform="translate(450,420) scale(1.35) translate(-450,-420)">')
    # fanned hand, center
    for i, a in enumerate([-24, -12, 0, 12, 24]):
        out.append(card(450, ground - 22, a, alpha=0.55 + 0.1 * (2 - abs(i - 2)) + 0.15))
    # chip stacks, left
    out.append(chip_stack(205, ground, 9, 0.85))
    out.append(chip_stack(258, ground, 5, 0.6))
    out.append(chip_stack(178, ground - 0, 2, 0.4) if False else "")
    # clock, right: thirty minutes elapsed
    cx, cy, r = 680, 316, 62
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.3"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{r-9}" fill="none" stroke="{GOLD}" stroke-opacity=".25" stroke-width="0.7"/>')
    for m in range(60):
        a = math.radians(m * 6 - 90)
        r1 = r - (10 if m % 5 == 0 else 5)
        out.append(f'<line x1="{cx+r1*math.cos(a):.1f}" y1="{cy+r1*math.sin(a):.1f}" x2="{cx+(r-2)*math.cos(a):.1f}" y2="{cy+(r-2)*math.sin(a):.1f}" '
                   f'stroke="{GOLD}" stroke-opacity="{0.8 if m % 5 == 0 else 0.35}" stroke-width="{1.2 if m % 5 == 0 else 0.6}"/>')
    ra = r + 10
    out.append(f'<path d="M{cx},{cy-ra} A{ra},{ra} 0 0 1 {cx},{cy+ra}" fill="none" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.2" stroke-dasharray="2 5" stroke-linecap="round"/>')
    out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy+r-16}" stroke="{GOLD}" stroke-width="1.6" stroke-linecap="round"/>')
    out.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+14}" y2="{cy-24}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="2.2" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{GOLD}"/>')
    out.append(f'<text x="{cx}" y="{cy+ra+15}" text-anchor="middle" font-family="Inter" font-size="9" letter-spacing="2" fill="{GOLD}" fill-opacity=".7">30 MIN</text>')
    return "\n".join(out)
