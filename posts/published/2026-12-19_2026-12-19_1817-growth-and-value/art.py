"""Growth as a component of value: a rising stream of future cash flows, each one
discounted (fading) back to the present; the shaded sum beneath the curve is value."""
import math

GOLD = "#c9a96a"

def build():
    out = []
    ground = 430
    x0, x1 = 110, 790
    out.append(f'<line x1="60" y1="{ground}" x2="840" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    n = 34
    pts = []
    for i in range(n):
        t = i / (n - 1)
        x = x0 + (x1 - x0) * t
        h = 26 * math.exp(2.25 * t)            # growing cash flow
        disc = math.exp(-3.1 * t)              # discount factor
        pts.append((x, ground - h))
        # the cash flow at full height (faint) and its discounted present value (stronger)
        out.append(f'<line x1="{x:.1f}" y1="{ground}" x2="{x:.1f}" y2="{ground-h:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{0.10 + 0.08*disc:.2f}" stroke-width="1"/>')
        pv = h * disc
        out.append(f'<line x1="{x:.1f}" y1="{ground}" x2="{x:.1f}" y2="{ground-pv:.1f}" stroke="{GOLD}" '
                   f'stroke-opacity="{0.35 + 0.5*disc:.2f}" stroke-width="3" stroke-linecap="butt"/>')
    # growth curve over the tops
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    out.append(f'<path d="{d}" stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.6" fill="none" stroke-linecap="round"/>')
    for x, y in pts[::3]:
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{GOLD}" fill-opacity=".8"/>')
    # present-value marker at the origin
    out.append(f'<line x1="{x0-38}" y1="{ground}" x2="{x0-38}" y2="{ground-150}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1" stroke-dasharray="2 4"/>')
    out.append(f'<circle cx="{x0-38}" cy="{ground-150}" r="4" fill="none" stroke="{GOLD}" stroke-width="1.2"/>')
    lab = 'font-family="Inter" font-size="13" letter-spacing="3" fill="#c9a96a"'
    out.append(f'<text x="{x1-10}" y="{pts[-1][1]-16:.1f}" text-anchor="end" {lab} fill-opacity=".8">GROWTH</text>')
    out.append(f'<text x="{x0-38}" y="{ground-166}" text-anchor="middle" {lab} fill-opacity=".8">VALUE</text>')
    out.append(f'<text x="{x0-38}" y="{ground+26}" text-anchor="middle" {lab} fill-opacity=".45">TODAY</text>')
    out.append(f'<text x="{x1}" y="{ground+26}" text-anchor="end" {lab} fill-opacity=".45">YEARS AHEAD</text>')
    return "\n".join(out)
