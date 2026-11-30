"""Margin of safety shrinking as price paid rises. SVG inner markup for a 900x520 viewBox."""
GOLD = "#c9a96a"
GREY = "#8a8578"

def build():
    out = []
    ground = 430
    value_y = 150
    out.append(f'<line x1="40" y1="{ground}" x2="860" y2="{ground}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # intrinsic value line
    out.append(f'<line x1="80" y1="{value_y}" x2="820" y2="{value_y}" stroke="{GOLD}" stroke-opacity=".85" '
               f'stroke-width="1.4" stroke-dasharray="6 6"/>')
    out.append(f'<text x="80" y="{value_y-14}" text-anchor="start" font-family="Inter" font-size="13" '
               f'letter-spacing="3" fill="{GREY}">INTRINSIC VALUE</text>')
    cols = [(220, 330, "LARGE"), (450, 215, "SMALL"), (680, 105, "NONE")]
    w = 92
    for cx, price_y, lab in cols:
        x0 = cx - w / 2
        # price column (outline with faint hatching)
        out.append(f'<rect x="{x0}" y="{price_y}" width="{w}" height="{ground-price_y}" fill="{GOLD}" fill-opacity=".06" '
                   f'stroke="{GOLD}" stroke-opacity=".75" stroke-width="1.2"/>')
        for y in range(int(price_y) + 14, ground, 14):
            out.append(f'<line x1="{x0+6}" y1="{y}" x2="{x0+w-6}" y2="{y}" stroke="{GOLD}" stroke-opacity=".14" stroke-width="1"/>')
        # cap mark at price paid
        out.append(f'<line x1="{x0-10}" y1="{price_y}" x2="{x0+w+10}" y2="{price_y}" stroke="{GOLD}" stroke-width="2"/>')
        if price_y > value_y:
            # margin bracket between price and value
            bx = x0 + w + 22
            out.append(f'<path d="M{bx-6},{value_y+3} L{bx},{value_y+3} L{bx},{price_y-3} L{bx-6},{price_y-3}" '
                       f'stroke="{GOLD}" stroke-opacity=".9" stroke-width="1.2" fill="none"/>')
            out.append(f'<rect x="{x0}" y="{value_y}" width="{w}" height="{price_y-value_y}" fill="{GOLD}" fill-opacity=".12"/>')
        else:
            out.append(f'<rect x="{x0}" y="{price_y}" width="{w}" height="{value_y-price_y}" fill="{GOLD}" fill-opacity=".03" '
                       f'stroke="{GOLD}" stroke-opacity=".35" stroke-dasharray="2 4"/>')
        out.append(f'<text x="{cx}" y="{ground+38}" text-anchor="middle" font-family="Inter" font-size="13" '
                   f'letter-spacing="3" fill="{GREY}">{lab}</text>')
    return "".join(out)
