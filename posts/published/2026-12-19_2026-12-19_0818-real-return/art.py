"""Nominal vs real growth: the quiet gap carved out by taxes and inflation. SVG inner markup for 900x520."""
import math

GOLD = "#c9a96a"
GREY = "#8a8578"

X0, X1, GROUND, TOP = 70, 700, 420, 70

def curve(rate, years=30):
    pts = []
    end = (1 + 0.10) ** years
    for i in range(years + 1):
        v = (1 + rate) ** i
        x = X0 + (X1 - X0) * i / years
        y = GROUND - (GROUND - TOP) * (v - 1) / (end - 1)
        pts.append((x, y))
    return pts

def path(pts):
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

def build():
    out = []
    out.append(f'<line x1="40" y1="{GROUND}" x2="860" y2="{GROUND}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    nominal = curve(0.10)
    real = curve(0.045)
    # the gap: fine vertical hatching between the two curves, fading in with time
    for (xn, yn), (xr, yr) in zip(nominal, real):
        if yr - yn < 2:
            continue
        frac = (xn - X0) / (X1 - X0)
        out.append(f'<line x1="{xn:.1f}" y1="{yn+3:.1f}" x2="{xr:.1f}" y2="{yr-3:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{0.08 + 0.22*frac:.2f}" stroke-width="0.8" stroke-dasharray="1.5 4"/>')
    out.append(f'<path d="{path(nominal)}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1.3" fill="none" '
               f'stroke-dasharray="3 6" stroke-linecap="round"/>')
    out.append(f'<path d="{path(real)}" stroke="{GOLD}" stroke-opacity=".95" stroke-width="2" fill="none" stroke-linecap="round"/>')
    # endpoints
    xn, yn = nominal[-1]
    xr, yr = real[-1]
    out.append(f'<circle cx="{xn:.1f}" cy="{yn:.1f}" r="4" fill="none" stroke="{GOLD}" stroke-opacity=".6" stroke-width="1.2"/>')
    out.append(f'<circle cx="{xr:.1f}" cy="{yr:.1f}" r="4.5" fill="{GOLD}"/>')
    out.append(f'<circle cx="{X0}" cy="{GROUND}" r="4.5" fill="{GOLD}"/>')
    # small labels
    def label(x, y, text, anchor="end", color=GREY):
        out.append(f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{anchor}" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="{color}">{text}</text>')
    label(xn - 14, yn + 5, "NOMINAL")
    label(xr - 10, yr + 24, "REAL")
    bx = X1 + 22
    out.append(f'<path d="M{bx-6},{yn:.1f} L{bx},{yn:.1f} L{bx},{yr:.1f} L{bx-6},{yr:.1f}" stroke="{GOLD}" '
               f'stroke-opacity=".6" stroke-width="1" fill="none"/>')
    gy = (yn + yr) / 2
    out.append(f'<line x1="{bx}" y1="{gy:.1f}" x2="{bx+8}" y2="{gy:.1f}" stroke="{GOLD}" stroke-opacity=".6"/>')
    label(bx + 16, gy - 4, "TAXES +", anchor="start", color=GOLD)
    label(bx + 16, gy + 16, "INFLATION", anchor="start", color=GOLD)
    for i, lab in ((0, "YEAR 0"), (10, "10"), (20, "20"), (30, "30")):
        tx = X0 + (X1 - X0) * i / 30
        out.append(f'<line x1="{tx:.1f}" y1="{GROUND+6}" x2="{tx:.1f}" y2="{GROUND+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        label(tx, GROUND + 40, lab, anchor="middle")
    return "".join(out)
