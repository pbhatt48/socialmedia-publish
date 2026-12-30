"""Price vs value: a balance where a small price is set against a heavy block of value."""
import math
GOLD = "#c9a96a"
MUTED = "#8a8578"

def pan(out, cx, top, drop, label):
    # chains from beam end to pan rim
    py = top + drop
    for dx in (-52, 0, 52):
        out.append(f'<line x1="{cx}" y1="{top}" x2="{cx+dx}" y2="{py}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    out.append(f'<path d="M{cx-62},{py} Q{cx},{py+34} {cx+62},{py}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" fill="{GOLD}" fill-opacity=".06"/>')
    out.append(f'<line x1="{cx-62}" y1="{py}" x2="{cx+62}" y2="{py}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>')
    out.append(f'<text x="{cx}" y="{py+62}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="4" fill="{MUTED}">{label}</text>')
    return py

def build():
    out = []
    ground = 440
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    cx, pivot = 450, 130
    # stand
    out.append(f'<path d="M{cx-70},{ground} L{cx+70},{ground} L{cx+40},{ground-16} L{cx-40},{ground-16} Z" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.3" fill="{GOLD}" fill-opacity=".08"/>')
    out.append(f'<line x1="{cx}" y1="{ground-16}" x2="{cx}" y2="{pivot}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="2.2"/>')
    out.append(f'<circle cx="{cx}" cy="{pivot}" r="7" stroke="{GOLD}" stroke-width="1.6" fill="#0f0f10"/>')
    out.append(f'<circle cx="{cx}" cy="{pivot}" r="40" fill="url(#glow)"/>')
    # tilted beam: value side (right) lower
    half, ang = 230, math.radians(9)
    lx, ly = cx - half * math.cos(ang), pivot - half * math.sin(ang)
    rx, ry = cx + half * math.cos(ang), pivot + half * math.sin(ang)
    out.append(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{rx:.1f}" y2="{ry:.1f}" stroke="{GOLD}" stroke-width="2" stroke-linecap="round"/>')
    for x, y in ((lx, ly), (rx, ry)):
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.5" fill="{GOLD}"/>')
    # pointer
    out.append(f'<line x1="{cx}" y1="{pivot}" x2="{cx + 46*math.sin(ang):.1f}" y2="{pivot - 46*math.cos(ang):.1f}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>')
    out.append(f'<path d="M{cx-34},{pivot-40} A52,52 0 0 1 {cx+34},{pivot-40}" stroke="{GOLD}" stroke-opacity=".3" stroke-width="1" fill="none"/>')
    # pans
    lp = pan(out, lx, ly, 150, "PRICE")
    rp = pan(out, rx, ry, 150, "VALUE")
    # price: a single small coin
    out.append(f'<ellipse cx="{lx:.1f}" cy="{lp-7:.1f}" rx="16" ry="5" stroke="{GOLD}" stroke-width="1.3" fill="{GOLD}" fill-opacity=".35"/>')
    # value: stacked solid blocks
    for i, (w, h) in enumerate(((84, 26), (66, 24), (46, 22))):
        y = rp - sum(hh for _, hh in ((84, 26), (66, 24), (46, 22))[:i + 1])
        out.append(f'<rect x="{rx - w/2:.1f}" y="{y:.1f}" width="{w}" height="{h}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.3" fill="{GOLD}" fill-opacity="{.10 + i*.06:.2f}"/>')
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(out)
