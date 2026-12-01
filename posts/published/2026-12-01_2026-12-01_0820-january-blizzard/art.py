"""A cabin weathering a blizzard beneath the Rockies; the market dips and recovers. Prepared, it can't hurt you."""
import math, random

GOLD = "#c9a96a"


def build():
    rnd = random.Random(19)
    out = []
    ground = 420
    # distant ridges
    far = [(40, 330), (130, 250), (200, 290), (290, 170), (360, 240), (430, 200), (520, 120), (600, 220), (680, 180), (760, 260), (860, 330)]
    out.append('<polyline points="' + " ".join(f"{x},{y}" for x, y in far) + f'" fill="none" stroke="{GOLD}" stroke-opacity=".28" stroke-width="1"/>')
    near = [(60, ground), (180, 330), (250, 360), (340, 280), (420, 340), (500, 300), (610, 370), (700, 320), (840, ground)]
    out.append('<polyline points="' + " ".join(f"{x},{y}" for x, y in near) + f'" fill="none" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1.2"/>')
    # snowcaps on far peaks
    for px, py in [(290, 170), (520, 120), (680, 180)]:
        out.append(f'<path d="M{px-22},{py+24} L{px},{py} L{px+22},{py+24} L{px+11},{py+18} L{px},{py+26} L{px-10},{py+18} Z" fill="{GOLD}" fill-opacity=".22"/>')
    # ground
    out.append(f'<line x1="20" y1="{ground}" x2="880" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # pines
    def pine(x, h, a):
        s = []
        for i in range(4):
            w = h * (0.42 - i * 0.08)
            y0 = ground - h * (0.18 + i * 0.2)
            s.append(f'<path d="M{x-w:.1f},{y0:.1f} L{x},{y0 - h*0.32:.1f} L{x+w:.1f},{y0:.1f}" fill="none" stroke="{GOLD}" stroke-opacity="{a}" stroke-width="1.3" stroke-linejoin="round"/>')
        s.append(f'<line x1="{x}" y1="{ground}" x2="{x}" y2="{ground-h*0.2:.1f}" stroke="{GOLD}" stroke-opacity="{a}" stroke-width="1.6"/>')
        return "".join(s)
    out.append(pine(250, 90, .7))
    out.append(pine(285, 62, .5))
    out.append(pine(650, 80, .6))
    # cabin
    cx, w, h = 450, 110, 58
    out.append(f'<rect x="{cx-w/2}" y="{ground-h}" width="{w}" height="{h}" fill="none" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6"/>')
    out.append(f'<path d="M{cx-w/2-14},{ground-h+2} L{cx},{ground-h-42} L{cx+w/2+14},{ground-h+2}" fill="none" stroke="{GOLD}" stroke-width="2" stroke-linejoin="round"/>')
    out.append(f'<path d="M{cx-w/2-10},{ground-h-2} L{cx},{ground-h-38} L{cx+w/2+10},{ground-h-2} L{cx+w/2-6},{ground-h+4} Q{cx},{ground-h-22} {cx-w/2+6},{ground-h+4} Z" fill="{GOLD}" fill-opacity=".25"/>')
    # windows lit
    for wx in (cx - 34, cx + 18):
        out.append(f'<rect x="{wx}" y="{ground-h+16}" width="16" height="16" fill="{GOLD}" fill-opacity=".55"/>')
        out.append(f'<circle cx="{wx+8}" cy="{ground-h+24}" r="26" fill="url(#glow)"/>')
    out.append(f'<rect x="{cx-7}" y="{ground-30}" width="14" height="30" fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.2"/>')
    # chimney + smoke
    out.append(f'<rect x="{cx+24}" y="{ground-h-34}" width="12" height="22" fill="{GOLD}" fill-opacity=".8"/>')
    out.append(f'<path d="M{cx+30},{ground-h-38} C{cx+20},{ground-h-60} {cx+48},{ground-h-72} {cx+36},{ground-h-96} C{cx+28},{ground-h-112} {cx+52},{ground-h-120} {cx+46},{ground-h-140}" fill="none" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1.2" stroke-linecap="round"/>')
    # stacked woodpile: prepared
    for r in range(3):
        for c in range(4 - r):
            out.append(f'<circle cx="{cx+w/2+22+c*9+r*4.5:.1f}" cy="{ground-5-r*8.5:.1f}" r="4" fill="none" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1"/>')
    # market path: dip and recovery, dashed, under the scene
    pts = []
    for i in range(61):
        x = 60 + i * 13
        t = i / 60
        y = 470 - 30 * t - 26 * math.exp(-((t - 0.45) / 0.08) ** 2) + 4 * math.sin(i * 1.3)
        pts.append(f"{x:.1f},{y:.1f}")
    out.append('<polyline points="' + " ".join(pts) + f'" fill="none" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.2" stroke-dasharray="2 5" stroke-linecap="round"/>')
    out.append(f'<text x="60" y="500" font-family="Inter" font-size="11" letter-spacing="2" fill="#8a8578">JANUARY</text>')
    out.append(f'<text x="840" y="500" text-anchor="end" font-family="Inter" font-size="11" letter-spacing="2" fill="#8a8578">SPRING</text>')
    # snowfall
    for _ in range(70):
        x, y = rnd.uniform(30, 870), rnd.uniform(30, 400)
        r = rnd.uniform(0.8, 2.2)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{GOLD}" fill-opacity="{rnd.uniform(.2,.7):.2f}"/>')
    for _ in range(8):
        x, y = rnd.uniform(60, 840), rnd.uniform(40, 260)
        s = rnd.uniform(4, 7)
        arms = "".join(f'<line x1="{x - s*math.cos(a):.1f}" y1="{y - s*math.sin(a):.1f}" x2="{x + s*math.cos(a):.1f}" y2="{y + s*math.sin(a):.1f}"/>' for a in (0, math.pi/3, 2*math.pi/3))
        out.append(f'<g stroke="{GOLD}" stroke-opacity=".6" stroke-width=".9">{arms}</g>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
