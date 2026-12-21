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


INK = "#efe8d8"


def big(x, y, t, size=38, **k):
    return label(x, y, t, size=size, family="Pagella", fill=INK, ls=k.pop("ls", 1), **k)


def arc(cx, cy, r, a0, a1, o=.9, w=2.2, head=True):
    """Arc from a0 to a1 degrees (screen clockwise), arrowhead at the end."""
    pts = [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / 40)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * k / 40))) for k in range(41)]
    s = path(pts, o=o, w=w)
    if head:
        (x0, y0), (x1, y1) = pts[-3], pts[-1]
        t = math.atan2(y1 - y0, x1 - x0)
        s += path([(x1 - 18 * math.cos(t - .5), y1 - 18 * math.sin(t - .5)), (x1, y1), (x1 - 18 * math.cos(t + .5), y1 - 18 * math.sin(t + .5))], o=o, w=w)
    return s


def coin(x, y, r=24, o=.95, rx=None):
    rx = rx or r
    return (f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{r}" fill="#15161a" stroke="{G}" stroke-opacity="{o}" stroke-width="2.4"/>'
            f'<ellipse cx="{x}" cy="{y}" rx="{rx*.68:.1f}" ry="{r*.68:.1f}" fill="{G}" fill-opacity=".22" stroke="{G}" stroke-opacity="{o*.6:.2f}" stroke-width="1.2"/>')


def art_well():
    """Hook: coins thrown into a well that has not given any back."""
    o = [ln(60, 200, 330, 200, o=.8, w=2), ln(570, 200, 840, 200, o=.8, w=2)]
    for x in (330, 546):
        for k in range(8):
            o.append(rect(x, 200 + k * 32, 24, 32, o=.8, sw=1.4, fill=.05 + .03 * (k % 2)))
    o.append(rect(318, 176, 48, 24, o=1, sw=2, fill=.18) + rect(534, 176, 48, 24, o=1, sw=2, fill=.18))
    o.append(ln(330, 456, 570, 456, o=.9, w=2))
    for x, y, rx in ((392, 436, 27), (450, 438, 27), (508, 436, 27), (420, 402, 27), (480, 404, 27)):
        o.append(coin(x, y, 13, o=.7, rx=rx))
    for x, y, rx in ((438, 28, 24), (466, 116, 15), (440, 214, 23), (462, 306, 11)):
        o.append(coin(x, y, 24, rx=rx))
    for x in (406, 496):
        o.append(ln(x, 60, x, 330, o=.35, dash="2 9"))
    return "".join(o)


def bar(x, top, w, base, **k):
    return rect(x, round(top, 1), w, round(base - top, 1), **k)


def art_half():
    """What's happening: 100 becomes 49 in three months."""
    b, s = 390, 3.0
    h = 49.45 * s
    o = [ln(120, b, 780, b, o=.8, w=2)]
    o.append(bar(210, b - 100 * s, 170, b, o=1, sw=2.2, fill=.28))
    o.append(bar(520, b - 100 * s, 170, b - h, o=.5, sw=1.4, dash="4 8") + bar(520, b - h, 170, b, o=1, sw=2.2, fill=.28))
    o.append(big(295, b - 100 * s - 20, "100", 40) + big(605, b - h - 66, "−51%", 58, style="italic"))
    o.append(label(295, b + 36, "3 MONTHS EARLIER", size=16, ls=2.5, fill=G) + label(605, b + 36, "MID-DECEMBER", size=16, ls=2.5, fill=G))
    o.append(label(450, 474, "KODEX LEVERAGE ETF, PRICE INDEXED TO 100", size=17, ls=2.5))
    return "".join(o)


def art_two():
    """Crowd: two funds, each with 14 of 100 squares left."""
    o = []
    for gx, name in ((130, "SAMSUNG’S FUND"), (510, "MIRAE ASSET’S FUND")):
        for i in range(100):
            r, c = divmod(i, 10)
            on = i >= 86
            o.append(rect(gx + c * 26, 60 + r * 26, 20, 20, o=1 if on else .3, sw=1.4 if on else 1, fill=.85 if on else 0))
        o.append(big(gx + 127, 376, "−86%", 48, style="italic") + label(gx + 127, 412, name, size=16, ls=2.5, fill=G))
    o.append(label(450, 470, "2X SK HYNIX ETFS, SIX-MONTH RETURN", size=17, ls=2.5))
    return "".join(o)


def art_2009():
    """History: index up 8, its triple-leveraged fund down 53."""
    z, s = 120, 5.0
    o = [ln(130, z, 770, z, o=.9, w=2)]
    o.append(bar(220, z - 8 * s, 150, z, o=1, sw=2, fill=.7) + bar(530, z, 150, z + 53 * s, o=1, sw=2, fill=.16))
    o.append(arrow_down(605, z + 132, 72, o=.8, w=2))
    o.append(big(295, 60, "+8%", 46, style="italic") + label(295, 158, "THE INDEX", size=16, ls=2.5, fill=G))
    o.append(big(605, 432, "−53%", 46, style="italic") + label(605, 98, "THE 3X FUND", size=16, ls=2.5, fill=G))
    o.append(label(450, 474, "RUSSELL 1000 FINANCIAL SERVICES, DEC 1, 2008 TO APR 30, 2009", size=16, ls=1.8))
    return "".join(o)


def art_seven():
    """Principle: one block left, seven needed."""
    b, h = 400, 48
    o = [ln(150, b, 750, b, o=.8, w=2)]
    o.append(rect(240, b - h, 150, h, o=1, sw=2.2, fill=.45))
    for k in range(7):
        o.append(rect(510, b - h * (k + 1), 150, h, o=1 if k == 0 else .7, sw=2.2 if k == 0 else 1.4, fill=.45 if k == 0 else .06, dash=None if k == 0 else "5 6"))
    o.append(big(315, b - h - 22, "What’s left", 34, style="italic") + big(585, b - 7 * h - 20, "What “even” takes", 34, style="italic"))
    o.append(label(315, b + 36, "1×", size=20, ls=2, fill=G) + label(585, b + 36, "ABOUT 7×", size=20, ls=2, fill=G))
    return "".join(o)


def art_ledger():
    """Investor's move: strike out the price paid; keep the value question."""
    o = [rrect(200, 40, 500, 390, 8, o=1, sw=2.4, fill=.05), rrect(212, 52, 476, 366, 5, o=.35, sw=1)]
    o.append(label(450, 106, "ONE QUESTION", size=17, ls=4, fill=G) + ln(260, 130, 640, 130, o=.4))
    o.append(big(450, 214, "What I paid", 42, style="italic").replace('fill="#efe8d8"', 'fill="#8a8578"') + ln(318, 203, 582, 203, o=1, w=3))
    o.append(ln(260, 256, 640, 256, o=.3, dash="2 6"))
    o.append(big(450, 334, "What it’s worth now", 46, style="italic") + ln(270, 362, 630, 362, o=1, w=2.2))
    return "".join(o)


def art_fork():
    """Closing: one path loops back to the hole, the other walks on."""
    o = [f'<ellipse cx="260" cy="330" rx="92" ry="24" fill="#050607" stroke="{G}" stroke-width="2.4"/>',
         f'<ellipse cx="260" cy="336" rx="70" ry="15" fill="none" stroke="{G}" stroke-opacity=".35" stroke-width="1.2"/>']
    o.append(f'<path d="M450,420 C450,170 270,110 262,276" fill="none" stroke="{G}" stroke-opacity=".75" stroke-width="2.4" stroke-dasharray="3 9" stroke-linecap="round"/>')
    o.append(path([(249, 262), (262, 282), (274, 261)], o=.85, w=2.4))
    o.append(f'<path d="M450,420 C452,270 560,190 760,150" fill="none" stroke="{G}" stroke-width="4" stroke-linecap="round"/>')
    o.append(path([(737, 142), (762, 149.5), (745, 169)], o=1, w=3.4))
    o.append(circ(450, 420, 12, o=1, w=2.4, fill=.8))
    o.append(big(250, 118, "Win it back", 38, style="italic") + big(700, 104, "Walk on", 38, style="italic") + label(450, 464, "YOU, AFTER A LOSS", size=17, ls=3))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_well(),
         html='<div class="big" style="font-size:88px">It fell by half.<br>They bought more.<br><em>They want their money&nbsp;back.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_half(),
         html='<div class="body">In South Korea, one 2x stock fund fell 51% in three months. <em>Individuals bought more of it than any other ETF.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Is Doing", art=art_two(),
         html='<div class="body">Many hope to recoup earlier losses. Over six months, nearly 4&nbsp;trillion won went into two leveraged SK hynix funds. <em>Both are down 86%.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_2009(),
         html='<div class="body">From December 2008 to April 2009, a US financial index rose 8%. A fund built to triple its daily moves fell 53%. <em>Even the right rebound didn’t rescue it.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_seven(),
         html='<div class="body">After an 86% loss, breaking even takes roughly a sevenfold rise. <em>The market doesn’t know what you paid, and it doesn’t owe you a refund.</em></div>'),
    dict(kind="quote", eyebrow="On Getting Even", art="",
         html='<div class="big" style="font-size:80px;line-height:1.16"><span class="mk">“</span>. . . a very important principle in investing is you don’t have to make it back the way you lost it.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway annual meeting, 1995</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_ledger(),
         html='<div class="body">Imagine you held cash instead. Would you choose this today, at this price? <em>If the only reason is getting even, that’s a wound, not a thesis.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_fork(),
         html='<div class="big" style="font-size:70px">What has cost you more: the loss, <em>or trying to win it&nbsp;back?</em></div>'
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
