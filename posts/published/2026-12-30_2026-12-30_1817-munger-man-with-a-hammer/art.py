"""One hammer, many problems: a row of differently shaped problems, all being treated as nails,
beside a faint rack of other tools (compass, scale, lens, ruler). Returns SVG inner markup for 900x520."""
GOLD = "#c9a96a"

def hammer(x, y, a=1.0, rot=-18):
    """Head vertical (face at bottom, claw at top), handle extending right."""
    st = f'stroke="{GOLD}" stroke-opacity="{a}" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    return (f'<g transform="translate({x},{y}) rotate({rot})" {st}>'
            f'<path d="M14,-6 L150,-4 Q156,0 150,6 L14,8" stroke-width="1.6"/>'
            f'<line x1="70" y1="1" x2="142" y2="1" stroke-opacity="{a*.35}" stroke-width="1"/>'
            f'<path d="M-14,-30 L14,-30 L14,34 L10,40 L10,52 L-10,52 L-10,40 L-14,34 Z" stroke-width="1.8"/>'
            f'<line x1="-12" y1="56" x2="12" y2="56" stroke-width="2.2"/>'
            f'<path d="M-12,-30 Q-16,-52 -34,-66 M12,-30 Q8,-54 -14,-72" stroke-width="1.5"/>'
            f'</g>')

def nail(x, ground, h, a):
    return (f'<line x1="{x-9}" y1="{ground-h}" x2="{x+9}" y2="{ground-h}" stroke="{GOLD}" stroke-opacity="{a}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<line x1="{x}" y1="{ground-h}" x2="{x}" y2="{ground}" stroke="{GOLD}" stroke-opacity="{a}" stroke-width="1.4"/>')

def build():
    g = 400
    out = []
    out.append(f'<line x1="70" y1="{g}" x2="830" y2="{g}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1"/>')
    # Problems of different shapes (circle, triangle, square, hexagon), each with a nail driven through it
    shapes = [
        (130, f'<circle cx="130" cy="{g-34}" r="30"/>'),
        (225, f'<path d="M225,{g-70} L259,{g-4} L191,{g-4} Z"/>'),
        (320, f'<rect x="292" y="{g-60}" width="56" height="56" rx="2"/>'),
        (415, f'<path d="M415,{g-66} L443,{g-50} L443,{g-18} L415,{g-2} L387,{g-18} L387,{g-50} Z"/>'),
    ]
    for i, (x, sh) in enumerate(shapes):
        a = .55 + .1 * i
        out.append(f'<g stroke="{GOLD}" stroke-opacity="{a:.2f}" stroke-width="1.3" fill="none">{sh}</g>')
        out.append(nail(x, g - 20, 70, min(a + .2, 1)))
    out.append(hammer(418, 236, 1.0, -14))
    for dx in (-26, 26):
        out.append(f'<line x1="{415+dx}" y1="{g-96}" x2="{415+dx*1.5}" y2="{g-104}" stroke="{GOLD}" stroke-opacity=".5" stroke-width="1" stroke-linecap="round"/>')
    # faint rack of unused tools on the right
    rx = 600
    out.append(f'<line x1="{rx}" y1="110" x2="800" y2="110" stroke="{GOLD}" stroke-opacity=".3" stroke-width="1"/>')
    t = f'stroke="{GOLD}" stroke-opacity=".38" stroke-width="1.2" fill="none" stroke-linecap="round"'
    # compass
    out.append(f'<g {t}><circle cx="625" cy="128" r="5"/><line x1="622" y1="132" x2="608" y2="230"/><line x1="628" y1="132" x2="645" y2="230"/>'
               f'<path d="M612,200 Q627,208 641,200"/></g>')
    # balance scale
    out.append(f'<g {t}><line x1="700" y1="118" x2="700" y2="230"/><line x1="670" y1="140" x2="730" y2="140"/>'
               f'<path d="M670,140 L660,178 M670,140 L680,178 M656,178 Q670,192 684,178 Z"/>'
               f'<path d="M730,140 L720,178 M730,140 L740,178 M716,178 Q730,192 744,178 Z"/><line x1="688" y1="230" x2="712" y2="230"/></g>')
    # magnifying lens
    out.append(f'<g {t}><circle cx="775" cy="150" r="18"/><line x1="775" y1="168" x2="775" y2="230"/></g>')
    # ruler below rack
    out.append(f'<g {t}><rect x="610" y="270" width="180" height="22" rx="2"/>'
               + "".join(f'<line x1="{610+i*15}" y1="270" x2="{610+i*15}" y2="{278 if i%2 else 284}"/>' for i in range(1, 12)) + '</g>')
    out.append(f'<text x="700" y="345" text-anchor="middle" font-family="Inter" font-size="12" letter-spacing="4" fill="#8a8578">UNUSED</text>')
    out.append(f'<text x="285" y="{g+38}" text-anchor="middle" font-family="Inter" font-size="12" letter-spacing="4" fill="#8a8578">EVERY PROBLEM</text>')
    return "".join(out)
