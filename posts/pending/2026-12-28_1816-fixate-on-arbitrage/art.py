"""Arbitrage: the same asset at two prices; a durable spread between two coin stacks."""
GOLD = "#c9a96a"
MUTED = "#8a8578"

def stack(out, cx, ground, n, rx=58, ry=13, h=16, alpha=0.9):
    for i in range(n):
        y = ground - ry - i * h
        a = alpha * (0.45 + 0.55 * (i + 1) / n)
        out.append(f'<path d="M{cx-rx},{y} L{cx-rx},{y+h-4} A{rx},{ry} 0 0 0 {cx+rx},{y+h-4} L{cx+rx},{y}" '
                   f'stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="1.2" fill="none"/>')
        out.append(f'<ellipse cx="{cx}" cy="{y}" rx="{rx}" ry="{ry}" stroke="{GOLD}" stroke-opacity="{a:.2f}" '
                   f'stroke-width="1.2" fill="#0f0e0c" fill-opacity="0.0"/>')
    top = ground - ry - (n - 1) * h
    out.append(f'<ellipse cx="{cx}" cy="{top}" rx="{rx*0.55:.1f}" ry="{ry*0.55:.1f}" stroke="{GOLD}" stroke-opacity=".5" stroke-width=".8" fill="none"/>')
    return top

def build():
    out = []
    ground = 420
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    lx, rx = 250, 650
    ltop = stack(out, lx, ground, 5)
    rtop = stack(out, rx, ground, 17)
    # arc from cheap market to dear market
    out.append(f'<path d="M{lx},{ltop-22} C{lx+90},{rtop-110} {rx-150},{rtop-90} {rx-70},{rtop-14}" stroke="{GOLD}" '
               f'stroke-opacity=".7" stroke-width="1.4" stroke-dasharray="2 7" stroke-linecap="round" fill="none"/>')
    ax, ay = rx - 70, rtop - 14
    out.append(f'<path d="M{ax-11},{ay-7} L{ax},{ay} L{ax-3},{ay-13}" stroke="{GOLD}" stroke-opacity=".8" stroke-width="1.4" fill="none" stroke-linecap="round"/>')
    # spread bracket between the two levels
    bx = 450
    out.append(f'<line x1="{lx+70}" y1="{ltop}" x2="{bx+12}" y2="{ltop}" stroke="{GOLD}" stroke-opacity=".3" stroke-dasharray="1 5"/>')
    out.append(f'<line x1="{bx-12}" y1="{rtop}" x2="{rx-70}" y2="{rtop}" stroke="{GOLD}" stroke-opacity=".3" stroke-dasharray="1 5"/>')
    out.append(f'<line x1="{bx}" y1="{rtop}" x2="{bx}" y2="{ltop}" stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.2"/>')
    for y in (rtop, ltop):
        out.append(f'<line x1="{bx-8}" y1="{y}" x2="{bx+8}" y2="{y}" stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.2"/>')
    out.append(f'<text x="{bx+16}" y="{(rtop+ltop)/2+5:.0f}" font-family="Inter" font-size="13" letter-spacing="3" fill="{MUTED}">SPREAD</text>')
    for x, lab in ((lx, "BUY"), (rx, "SELL")):
        out.append(f'<line x1="{x}" y1="{ground+6}" x2="{x}" y2="{ground+14}" stroke="{GOLD}" stroke-opacity=".5"/>')
        out.append(f'<text x="{x}" y="{ground+40}" text-anchor="middle" font-family="Inter" font-size="13" letter-spacing="3" fill="{MUTED}">{lab}</text>')
    return "".join(out)
