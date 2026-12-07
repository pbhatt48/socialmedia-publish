"""Rain over a deep valley; a small lit motel sits in the trough while a faint dotted path climbs out: buying in distress."""
import random

GOLD = "#c9a96a"

def build():
    rnd = random.Random(42)
    out = []
    ground = 420
    # horizon line
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".25" stroke-width="1"/>')
    # jagged decline into a valley, then flat trough
    pts = [(70, 150), (110, 170), (140, 160), (180, 205), (215, 195), (250, 250), (285, 240), (320, 300),
           (350, 290), (385, 345), (420, 360), (455, 362), (490, 360)]
    d = "M" + " L".join(f"{x},{y}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".85" stroke-width="1.6" fill="none" stroke-linejoin="round" stroke-linecap="round"/>')
    # dotted recovery path
    out.append(f'<path d="M490,360 C580,355 660,300 720,220 S800,120 830,110" stroke="{GOLD}" stroke-opacity=".45" '
               f'stroke-width="1.3" stroke-dasharray="2 7" fill="none" stroke-linecap="round"/>')
    out.append(f'<circle cx="830" cy="110" r="3" fill="{GOLD}" fill-opacity=".7"/>')
    # small motel at trough
    mx, my = 455, 362
    w, h = 64, 30
    out.append(f'<rect x="{mx-w/2}" y="{my-h-4}" width="{w}" height="{h}" stroke="{GOLD}" stroke-width="1.3" fill="#0f0f10" fill-opacity=".0"/>')
    out.append(f'<path d="M{mx-w/2-6},{my-h-4} L{mx},{my-h-22} L{mx+w/2+6},{my-h-4}" stroke="{GOLD}" stroke-width="1.3" fill="none" stroke-linejoin="round"/>')
    for i in range(4):
        wx = mx - w/2 + 7 + i * 14
        op = .95 if i == 1 else .3
        out.append(f'<rect x="{wx}" y="{my-h+4}" width="8" height="9" fill="{GOLD}" fill-opacity="{op}"/>')
    out.append(f'<circle cx="{mx - w/2 + 25}" cy="{my-h+8}" r="22" fill="url(#glow)"/>')
    # storm cloud + rain over the decline
    for cx, cy, r in [(220, 70, 34), (260, 58, 42), (305, 68, 36), (340, 78, 26), (185, 82, 22)]:
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{GOLD}" stroke-opacity=".35" stroke-width="1" fill="none"/>')
    for _ in range(46):
        x = rnd.uniform(160, 380)
        y = rnd.uniform(110, 300)
        L = rnd.uniform(10, 22)
        out.append(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x-3:.1f}" y2="{y+L:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{rnd.uniform(.12,.4):.2f}" stroke-width=".9" stroke-linecap="round"/>')
    # tiny labels
    for tx, lab in [(110, "FEAR"), (455, "PRICE"), (790, "VALUE")]:
        out.append(f'<text x="{tx}" y="{ground+36}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="#8a8578">{lab}</text>')
        out.append(f'<line x1="{tx}" y1="{ground+6}" x2="{tx}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
