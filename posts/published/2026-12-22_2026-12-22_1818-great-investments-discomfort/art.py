"""Two paths: the crowd's smooth road to a crowded plateau vs. a lone steep, rocky trail
to a glowing summit. Discomfort first, reward later. 900x520 viewBox."""
import random

GOLD = "#c9a96a"
MUTED = "#8a8578"


def build():
    rnd = random.Random(42)
    out = []
    ground = 430
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')

    # Summit glow
    sx, sy = 640, 92
    out.append(f'<circle cx="{sx}" cy="{sy}" r="70" fill="url(#glow)"/>')

    # Jagged ridge (the uncomfortable climb)
    ridge = [(430, ground), (470, 372), (492, 386), (522, 318), (546, 334), (572, 248),
             (592, 262), (612, 168), (628, 178), (sx, sy), (668, 160), (700, 150),
             (730, 228), (760, 214), (800, 330), (840, ground)]
    d = "M" + " L".join(f"{x},{y}" for x, y in ridge)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    # hatch shading on the ridge's shadow side
    for i in range(len(ridge) - 1):
        (x1, y1), (x2, y2) = ridge[i], ridge[i + 1]
        if x2 > x1 and y2 > y1 and x1 >= sx:
            for t in [k / 6 for k in range(1, 6)]:
                px, py = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
                out.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px-8:.1f}" y2="{py+18:.1f}" '
                           f'stroke="{GOLD}" stroke-opacity=".22" stroke-width=".8"/>')
    # Inner strata lines of the mountain
    for off, a in ((40, .25), (80, .16), (120, .1)):
        pts = [(x, min(ground, y + off)) for x, y in ridge[1:-1]]
        dd = "M" + " L".join(f"{x},{y}" for x, y in pts)
        out.append(f'<path d="{dd}" stroke="{GOLD}" stroke-opacity="{a}" stroke-width=".8" fill="none"/>')

    # Lone switchback trail up the ridge (dotted)
    trail = [(300, ground), (430, 424), (468, 392), (500, 380), (520, 334), (552, 318),
             (570, 262), (598, 246), (612, 184), (628, 140), (sx, sy + 6)]
    td = "M" + " L".join(f"{x},{y}" for x, y in trail)
    out.append(f'<path d="{td}" stroke="{GOLD}" stroke-width="1.3" stroke-dasharray="1.5 6" '
               f'stroke-linecap="round" fill="none"/>')
    # a single walker marker on the trail
    out.append(f'<circle cx="552" cy="318" r="4" fill="{GOLD}"/>')
    # summit flag
    out.append(f'<line x1="{sx}" y1="{sy}" x2="{sx}" y2="{sy-30}" stroke="{GOLD}" stroke-width="1.4"/>'
               f'<path d="M{sx},{sy-30} L{sx+18},{sy-24} L{sx},{sy-18} Z" fill="{GOLD}"/>')

    # The crowd's wide, smooth road heading to a low flat plateau on the left
    for k, a in enumerate((.5, .35, .25)):
        y = ground - 4 - k * 5
        out.append(f'<path d="M300,{ground} C260,{y} 220,{y} 192,{y}" stroke="{GOLD}" '
                   f'stroke-opacity="{a}" stroke-width="1" fill="none"/>')
    # low plateau
    out.append(f'<path d="M60,{ground} L80,{ground-44} L170,{ground-44} L190,{ground}" stroke="{GOLD}" '
               f'stroke-opacity=".5" stroke-width="1.2" fill="none"/>')
    # crowd: many dots gathered on the plateau and along the road
    for _ in range(46):
        x = rnd.uniform(86, 165)
        y = ground - 48 - rnd.uniform(0, 10)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rnd.uniform(1.6, 2.6):.1f}" fill="{GOLD}" '
                   f'fill-opacity="{rnd.uniform(.35, .7):.2f}"/>')
    for _ in range(14):
        t = rnd.uniform(0, 1)
        x = 296 - 100 * t
        y = ground - 4
        out.append(f'<circle cx="{x:.1f}" cy="{y - rnd.uniform(1,4):.1f}" r="1.8" fill="{GOLD}" fill-opacity=".45"/>')

    # fork marker
    out.append(f'<circle cx="300" cy="{ground}" r="3" fill="{GOLD}" fill-opacity=".8"/>')

    # tiny labels
    for x, lab in ((125, "COMFORT"), (560, "DISCOMFORT")):
        out.append(f'<text x="{x}" y="{ground+38}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="{MUTED}">{lab}</text>')

    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".45"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
