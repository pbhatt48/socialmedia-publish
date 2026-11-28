"""A discarded cigar butt: the ghost of the long smoke already gone, one last wisp of smoke rising. 900x520 viewBox."""
import math

GOLD = "#c9a96a"
GREY = "#8a8578"


def build():
    out = []
    ground = 425
    r = 23                      # cigar radius
    cy = ground - r - 1
    left, right = 190, 720      # full original cigar
    ember = 592                 # where the burn has reached
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # ghost of the cigar that has already been smoked
    out.append(f'<path d="M{ember},{cy-r} L{left+r},{cy-r} A{r},{r} 0 0 0 {left+r},{cy+r} L{ember},{cy+r}" '
               f'stroke="{GOLD}" stroke-opacity=".22" stroke-width="1.1" fill="none" stroke-dasharray="3 6"/>')
    # remaining stub body with a rounded cap
    out.append(f'<path d="M{ember},{cy-r} L{right-r},{cy-r} A{r},{r} 0 0 1 {right-r},{cy+r} L{ember},{cy+r}" '
               f'stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    # wrapper texture
    for i in range(6):
        x = ember + 8 + i * 16
        out.append(f'<path d="M{x},{cy-r+2} q5,{r} 0,{2*r-4}" stroke="{GOLD}" stroke-opacity=".22" stroke-width=".8" fill="none"/>')
    # band
    bx = right - 62
    out.append(f'<rect x="{bx}" y="{cy-r}" width="22" height="{2*r}" fill="{GOLD}" fill-opacity=".55"/>')
    out.append(f'<line x1="{bx+3}" y1="{cy-r}" x2="{bx+3}" y2="{cy+r}" stroke="#0f0f0f" stroke-opacity=".45" stroke-width=".8"/>')
    out.append(f'<line x1="{bx+19}" y1="{cy-r}" x2="{bx+19}" y2="{cy+r}" stroke="#0f0f0f" stroke-opacity=".45" stroke-width=".8"/>')
    # ash and ember
    out.append(f'<path d="M{ember},{cy-r} q-9,3 -10,{r} q1,{r-3} 10,{r}" stroke="{GOLD}" stroke-opacity=".5" '
               f'stroke-width="1.2" fill="none" stroke-dasharray="1.5 2.5"/>')
    out.append(f'<ellipse cx="{ember-4}" cy="{cy}" rx="5" ry="{r-3}" fill="url(#ember)"/>')
    out.append(f'<circle cx="{ember-6}" cy="{cy}" r="48" fill="url(#glow)"/>')
    # a few flecks of ash on the street
    for dx, dy, rr in ((-38, -2, 1.6), (-60, -1, 1.2), (-82, -2, 1.0), (-28, -1, 1.0)):
        out.append(f'<circle cx="{ember+dx}" cy="{ground+dy}" r="{rr}" fill="{GOLD}" fill-opacity=".3"/>')
    # one thin wisp of smoke
    sx, sy = ember - 8, cy - 6
    pts = []
    for k in range(0, 61):
        t = k / 60
        y = sy - t * 330
        x = sx + 34 * math.sin(t * 3.0 * math.pi) * t + 40 * t
        pts.append((x, y))
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="url(#fade)" stroke-width="1.8" fill="none" stroke-linecap="round"/>')
    pts2 = [(x + 6 * math.sin(i / 7), y) for i, (x, y) in enumerate(pts[10:48])]
    d2 = "M" + " L".join(f"{x+5:.1f},{y:.1f}" for x, y in pts2)
    out.append(f'<path d="{d2}" stroke="{GOLD}" stroke-opacity=".18" stroke-width="1" fill="none" stroke-linecap="round"/>')
    # labels
    out.append(f'<text x="{(left+ember)/2:.0f}" y="{ground+38}" text-anchor="middle" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="{GREY}">ALREADY SMOKED</text>')
    out.append(f'<text x="{(ember+right)/2:.0f}" y="{ground+38}" text-anchor="middle" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="{GOLD}" fill-opacity=".85">ONE PUFF</text>')
    defs = (f'<defs>'
            f'<radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".4"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>'
            f'<radialGradient id="ember"><stop offset="0" stop-color="#f0d9a8" stop-opacity=".95"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity=".3"/></radialGradient>'
            f'<linearGradient id="fade" x1="0" y1="1" x2="0" y2="0">'
            f'<stop offset="0" stop-color="{GOLD}" stop-opacity=".75"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>'
            f'</defs>')
    return defs + "".join(out)
