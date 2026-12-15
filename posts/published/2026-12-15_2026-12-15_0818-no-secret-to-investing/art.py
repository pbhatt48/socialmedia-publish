"""An open book under plain daylight, a key lying unused beside it: the 'secret' was never locked away."""
import math

GOLD = "#c9a96a"


def build():
    out = []
    ground = 420
    cx = 450
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{GOLD}" stop-opacity=".30"/>'
            f'<stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient></defs>')
    out.append(f'<ellipse cx="{cx}" cy="{ground-150}" rx="260" ry="170" fill="url(#glow)"/>')
    # rays from the open pages
    for i in range(23):
        a = math.pi * (0.12 + 0.76 * i / 22)
        r1, r2 = 150, 150 + (70 if i % 2 else 120)
        x1, y1 = cx + r1 * math.cos(a), ground - 95 - r1 * math.sin(a) * 0.95
        x2, y2 = cx + r2 * math.cos(a), ground - 95 - r2 * math.sin(a) * 0.95
        op = 0.12 + 0.28 * math.sin(math.pi * i / 22)
        out.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{op:.2f}" stroke-width="1" stroke-linecap="round"/>')
    # ground
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # book: two pages curving from spine
    spine_top, base = ground - 70, ground - 16
    for s in (-1, 1):
        ox = cx + s * 190
        out.append(f'<path d="M{cx},{base} C{cx+s*60},{base-30} {cx+s*130},{base-22} {ox},{base-8} '
                   f'L{ox},{base-110} C{cx+s*130},{base-124} {cx+s*60},{base-132} {cx},{spine_top-52} Z" '
                   f'fill="{GOLD}" fill-opacity=".05" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" stroke-linejoin="round"/>')
        # page edges beneath
        for k in (1, 2, 3):
            out.append(f'<path d="M{cx},{base+k*3} C{cx+s*60},{base-30+k*3} {cx+s*130},{base-22+k*3} {ox+s*k*1.5:.1f},{base-8+k*3}" '
                       f'stroke="{GOLD}" stroke-opacity="{0.5-0.12*k:.2f}" stroke-width="1" fill="none"/>')
        # text lines on page
        for j in range(7):
            t0, t1 = 0.18, 0.88
            yb = base - 92 + j * 12
            x0, x1 = cx + s * 190 * t0, cx + s * 190 * t1
            sag = -14 + j * 1.2
            ln = 1.0 if j != 6 else 0.55
            x1 = cx + s * 190 * (t0 + (t1 - t0) * ln)
            out.append(f'<path d="M{x0:.1f},{yb-16:.1f} Q{(x0+x1)/2:.1f},{yb-16+sag*0.5:.1f} {x1:.1f},{yb-4:.1f}" '
                       f'stroke="{GOLD}" stroke-opacity=".38" stroke-width=".9" fill="none" stroke-linecap="round"/>')
    out.append(f'<line x1="{cx}" y1="{spine_top-52}" x2="{cx}" y2="{base}" stroke="{GOLD}" stroke-opacity=".7" stroke-width="1.2"/>')
    # unused key lying on the ground to the right
    kx, ky = 720, ground - 7
    out.append(f'<circle cx="{kx}" cy="{ky}" r="10" stroke="{GOLD}" stroke-width="1.6" fill="none" stroke-opacity=".85"/>'
               f'<circle cx="{kx}" cy="{ky}" r="4" stroke="{GOLD}" stroke-width="1" fill="none" stroke-opacity=".5"/>'
               f'<line x1="{kx+10}" y1="{ky}" x2="{kx+62}" y2="{ky}" stroke="{GOLD}" stroke-width="1.6" stroke-opacity=".85"/>'
               f'<path d="M{kx+50},{ky} v6 M{kx+57},{ky} v8 M{kx+62},{ky} v5" stroke="{GOLD}" stroke-width="1.6" stroke-opacity=".85" fill="none"/>')
    # small label
    out.append(f'<text x="{cx}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="#8a8578">IN PRINT SINCE 1934</text>')
    return defs + "".join(out)
