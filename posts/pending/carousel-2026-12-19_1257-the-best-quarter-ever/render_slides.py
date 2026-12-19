"""Build slides.json (text + line art) and render each slide to a numbered JPEG."""
import io, json, math, pathlib, random, sys
from playwright.sync_api import sync_playwright
from PIL import Image

HERE = pathlib.Path(__file__).parent.resolve()
G = "#c9a96a"
MUTE = "#8a8578"


def ln(x1, y1, x2, y2, o=.6, w=1.2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def label(x, y, t, anchor="middle", size=13, fill=MUTE, family="Inter", ls=3, style=""):
    st = f' font-style="{style}"' if style else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" font-size="{size}" '
            f'letter-spacing="{ls}" fill="{fill}"{st}>{t}</text>')


def path(pts, o=1, w=2.2, dash=None):
    d = " ".join(("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="{o}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}/>')


def rect(x, y, w, h, o=.6, sw=1.2, fill=0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{G}" fill-opacity="{fill}" '
            f'stroke="{G}" stroke-opacity="{o}" stroke-width="{sw}"{da}/>')


def circ(cx, cy, r, o=.6, w=1.2, fill=0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{G}" fill-opacity="{fill}" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}"{da}/>')


def arrow_down(x, y, s, o=.85, w=1.6):
    return path([(x, y - s), (x, y + s)], o=o, w=w) + path([(x - s * .55, y + s * .4), (x, y + s), (x + s * .55, y + s * .4)], o=o, w=w)


def arrow_up(x, y, s, o=.85, w=1.6):
    return path([(x, y + s), (x, y - s)], o=o, w=w) + path([(x - s * .55, y - s * .4), (x, y - s), (x + s * .55, y - s * .4)], o=o, w=w)


def rrect(x, y, w, h, r, **k):
    return rect(x, y, w, h, **k).replace('<rect ', f'<rect rx="{r}" ')


def art_coaster():
    """Hook: a memory chip sitting at the very top of a roller coaster."""
    f = lambda x: 232 - 140 * math.cos((x - 450) / 300 * math.pi)
    xs = [60 + k * 6 for k in range(131)]
    o = [path([(x, f(x)) for x in xs], o=1, w=3), path([(x, f(x) + 14) for x in xs], o=.45)]
    for x in range(72, 841, 32):
        o.append(ln(x, f(x) + 14, x, 420, o=.28))
        if x + 32 <= 840:
            o.append(ln(x, f(x) + 14, x + 32, 420, o=.12))
    o.append(ln(50, 420, 850, 420, o=.8, w=2))
    o.append(rrect(400, 18, 100, 58, 5, o=1, sw=2.4, fill=1).replace(f'fill="{G}" fill-opacity="1"', 'fill="#15161a"'))
    o.append(rect(418, 30, 64, 34, o=.6, fill=.14))
    for k in range(6):
        o.append(ln(412 + k * 15.2, 18, 412 + k * 15.2, 8, o=.9, w=2))
    o.append(circ(422, 82, 7, o=1, w=2, fill=.5) + circ(478, 82, 7, o=1, w=2, fill=.5))
    o.append(label(450, 462, "BEST VIEW ON THE RIDE", size=18, ls=6, fill=G))
    return "".join(o)


def art_bars():
    """What's happening: revenue a year apart, then the share price reaction."""
    base, s = 400, 330 / 63.613
    o = [ln(110, base, 560, base, o=.7, w=1.6)]
    for x, v, t, q, fl in ((170, 13.643, "$13.6B", "A YEAR AGO", .08), (390, 63.613, "$63.6B", "LATEST QUARTER", .2)):
        h = v * s
        o.append(rect(x, round(base - h, 1), 110, round(h, 1), o=.95, sw=2, fill=fl))
        o.append(label(x + 55, round(base - h - 18, 1), t, size=38, family="Pagella", fill="#efe8d8", ls=1))
        o.append(label(x + 55, base + 34, q, size=16, ls=2.5, fill=G))
    o.append(label(335, 470, "QUARTERLY REVENUE", size=14, ls=3))
    o.append(ln(620, 60, 620, 440, o=.25) + arrow_down(735, 180, 78, o=1, w=2.8))
    o.append(label(735, 330, "−6.2%", size=46, family="Pagella", fill="#efe8d8", ls=1) + label(735, 366, "STOCK, DEC 18", size=16, ls=2.5, fill=G))
    return "".join(o)


def art_scale():
    """Crowd: two camps weighing the same price tag."""
    o = [ln(450, 70, 450, 400, o=.9, w=2.4), ln(370, 400, 530, 400, o=.9, w=2.4), ln(200, 110, 700, 110, o=1, w=2.6), circ(450, 70, 9, o=1, fill=.6)]
    for x, t in ((200, "“PEAK”"), (700, "“CONTRACTS”")):
        o.append(path([(x - 90, 270), (x, 110), (x + 90, 270)], o=.6, w=1.4))
        o.append(f'<path d="M{x-100},270 L{x+100},270 C{x+80},318 {x-80},318 {x-100},270 Z" fill="{G}" fill-opacity=".14" stroke="{G}" stroke-width="2"/>')
        o.append(label(x, 356, t, size=19, ls=4, fill=G))
    o.append(f'<path d="M392,180 L450,152 L508,180 L508,286 L392,286 Z" fill="#15161a" stroke="{G}" stroke-width="2.2"/>' + circ(450, 176, 5, o=1))
    o.append(label(450, 246, "≈5×", size=46, family="Pagella", fill="#efe8d8", ls=0))
    o.append(label(450, 452, "PRICE ÷ (LATEST QUARTER’S GAAP EPS × 4)", size=14, ls=2.5))
    return "".join(o)


def art_flip():
    """History: fiscal 2022 profit above the line, fiscal 2023 loss below it."""
    z, s = 258, 22
    o = [ln(150, z, 750, z, o=.9, w=2)]
    a, b = 8.687 * s, 5.833 * s
    o.append(rect(250, round(z - a, 1), 130, round(a, 1), o=1, sw=2.2, fill=.22))
    o.append(rect(520, z, 130, round(b, 1), o=1, sw=2.2, fill=.03, dash="5 6"))
    o.append(label(315, round(z - a - 20, 1), "+$8.7B", size=42, family="Pagella", fill="#efe8d8", ls=1) + label(315, z + 34, "FISCAL 2022", size=17, ls=3, fill=G))
    o.append(label(585, round(z + b + 46, 1), "−$5.8B", size=42, family="Pagella", fill="#efe8d8", ls=1) + label(585, z - 18, "FISCAL 2023", size=17, ls=3, fill=G))
    o.append(label(450, 470, "MICRON NET INCOME, GAAP", size=14, ls=3))
    return "".join(o)


def art_fraction():
    """Principle: a solid P over an E drawn only in dashes."""
    o = [label(450, 180, "P", size=180, family="Pagella", fill="#efe8d8", ls=0), ln(330, 222, 570, 222, o=1, w=3)]
    o.append(f'<text x="450" y="382" text-anchor="middle" font-family="Pagella" font-size="180" fill="{G}" fill-opacity=".12" stroke="{G}" stroke-width="2" stroke-dasharray="5 5">E</text>')
    o.append(label(640, 130, "TODAY’S PRICE", anchor="start", size=16, ls=3, fill=G) + ln(530, 124, 622, 124, o=.5))
    o.append(label(640, 316, "WHICH YEAR?", anchor="start", size=16, ls=3, fill=G) + ln(530, 310, 622, 310, o=.5))
    return "".join(o)


def art_average():
    """Investor's move: a cycle with a steady average running through it."""
    m = 225
    f = lambda x: m - 130 * math.sin((x - 90) / 720 * 4 * math.pi)
    pts = [(90 + k * 6, f(90 + k * 6)) for k in range(121)]
    o = [path(pts, o=.55, w=2), ln(90, m, 810, m, o=1, w=3)]
    for x in (180, 540):
        o.append(circ(x, f(x), 7, o=1, fill=.15) + label(x, 72, "BEST YEAR", size=16, ls=3))
    for x in (360, 720):
        o.append(circ(x, f(x), 7, o=1, fill=.15) + label(x, 392, "WORST YEAR", size=16, ls=3))
    o.append(label(450, 448, "VALUE THE LINE, NOT THE CREST", size=18, ls=5, fill=G))
    return "".join(o)


def art_sign():
    """Closing: a signpost, one arm loops back, the other climbs away."""
    o = [ln(450, 40, 450, 430, o=1, w=3), ln(330, 430, 570, 430, o=.8, w=2)]
    o.append(f'<path d="M440,90 L190,90 L150,130 L190,170 L440,170 Z" fill="{G}" fill-opacity=".08" stroke="{G}" stroke-width="2.2"/>')
    o.append(f'<path d="M460,210 L710,210 L750,250 L710,290 L460,290 Z" fill="{G}" fill-opacity=".08" stroke="{G}" stroke-width="2.2"/>')
    o.append(label(312, 142, "Same cycle", size=36, family="Pagella", ls=0, fill="#efe8d8", style="italic") + label(588, 262, "New normal", size=36, family="Pagella", ls=0, fill="#efe8d8", style="italic"))
    o.append(f'<path d="M256,262 A52,52 0 1 1 216,296" fill="none" stroke="{G}" stroke-width="2" stroke-opacity=".8"/>' + path([(208, 316), (216, 294), (234, 310)], o=.8, w=2))
    o.append(path([(590, 160), (640, 130), (680, 136), (740, 84)], o=.8, w=2) + path([(718, 84), (740, 84), (738, 106)], o=.8, w=2))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_coaster(),
         html='<div class="big">Micron earned $47 billion in a quarter. <em>The stock fell 6%.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_bars(),
         html='<div class="body">On December 17, Micron reported record quarterly revenue of $63.6 billion, up from $13.6 billion a year earlier. <em>Next day, the stock fell&nbsp;6.2%.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Is Feeling", art=art_scale(),
         html='<div class="body">Bears see a peak. Bulls see signed contracts. Both are staring at the same price: <em>about five times the latest quarter’s profit, annualized.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_flip(),
         html='<div class="body">In fiscal 2022, Micron earned $8.7 billion. In fiscal 2023, it lost $5.8 billion. <em>One year turned a fat profit into a deep loss.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_fraction(),
         html='<div class="body">A low P/E looks like a discount. In a cyclical business, it can also mean the market doubts the E. <em>Cheap, compared with which year?</em></div>'),
    dict(kind="quote", eyebrow="On Cyclical Stocks", art="",
         html='<div class="big" style="font-size:70px"><span class="mk">“</span>Buying a cyclical after several years of record earnings and when the p/e ratio has hit a low point is a proven method for losing half your money in a short period of time.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">PETER LYNCH</div><div class="src">Beating the Street, 1993</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_average(),
         html='<div class="body">Don’t value a cycle on its best quarter. Average the good years with the bad. <em>Then ask whether the price still makes sense.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_sign(),
         html='<div class="big" style="font-size:70px">What would convince you <em>a cycle has really changed?</em></div>'
              '<div class="small">Tell us in the comments</div>'),
]
for i, s in enumerate(SLIDES, 1):
    s["n"], s["total"] = i, TOTAL
assert len(SLIDES) == TOTAL

(HERE / "slides.json").write_text(json.dumps(SLIDES, ensure_ascii=False, indent=1))

with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"])
    for s in SLIDES:
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        pg.add_init_script("window.SLIDE = " + json.dumps(s) + ";")
        pg.goto((HERE / "slides.html").as_uri())
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(300)
        png = pg.screenshot(full_page=False)
        Image.open(io.BytesIO(png)).convert("RGB").save(HERE / f"{s['n']:02d}.jpg", quality=92)
        pg.close()
    b.close()
print("rendered", TOTAL)
