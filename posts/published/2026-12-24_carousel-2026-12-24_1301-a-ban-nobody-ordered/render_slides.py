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




def bar(x, top, w, base, **k):
    return rect(x, round(top, 1), w, round(base - top, 1), **k)



def waves(x0, x1, y, amp=7, n=None, o=.8, w=1.8):
    n = n or int((x1 - x0) / 40)
    pts = [(x0 + (x1 - x0) * k / (n * 8), y + amp * math.sin(k / 8 * 2 * math.pi)) for k in range(n * 8 + 1)]
    return path(pts, o=o, w=w)


def castle(cx, base, s=1.0, o=1):
    """Simple keep with two towers and crenellations, centred on cx."""
    W, H = 260 * s, 150 * s
    x0 = cx - W / 2
    out = []
    # central wall with crenels
    pts = [(x0, base), (x0, base - H)]
    step = W / 9
    for k in range(9):
        y = base - H - (14 * s if k % 2 == 0 else 0)
        pts += [(x0 + k * step, y), (x0 + (k + 1) * step, y)]
    pts += [(x0 + W, base - H), (x0 + W, base)]
    out.append(path(pts, o=o, w=2.4))
    # towers
    for tx in (x0 - 50 * s, x0 + W):
        out.append(path([(tx, base), (tx, base - H - 70 * s), (tx + 50 * s, base - H - 70 * s), (tx + 50 * s, base)], o=o, w=2.4))
        out.append(path([(tx - 6 * s, base - H - 70 * s), (tx + 25 * s, base - H - 120 * s), (tx + 56 * s, base - H - 70 * s)], o=o, w=2.4))
    # gate
    gx = cx - 30 * s
    out.append(path([(gx, base), (gx, base - 60 * s)], o=o, w=2) + arc(cx, base - 60 * s, 30 * s, 180, 360, o=o, w=2, head=False) + path([(gx + 60 * s, base - 60 * s), (gx + 60 * s, base)], o=o, w=2))
    return "".join(out)


def rocks(cx, base, s=1.0, o=1):
    """A small pile of angular ore lumps."""
    shapes = [
        [(-150, 0), (-140, -50), (-95, -78), (-50, -60), (-40, 0)],
        [(-50, 0), (-58, -62), (-15, -112), (40, -100), (62, -48), (52, 0)],
        [(45, 0), (60, -55), (110, -70), (150, -35), (155, 0)],
        [(-100, -66), (-80, -118), (-30, -126), (-18, -96), (-52, -62)],
        [(20, -104), (36, -150), (82, -146), (100, -96), (58, -66)],
    ]
    out = []
    for i, sh in enumerate(shapes):
        pts = [(cx + x * s, base + y * s) for x, y in sh] + [(cx + sh[0][0] * s, base + sh[0][1] * s)]
        d = " ".join(("M" if k == 0 else "L") + f"{x:.1f},{y:.1f}" for k, (x, y) in enumerate(pts))
        out.append(f'<path d="{d}" fill="{G}" fill-opacity="{.05 + .03 * i:.2f}" stroke="{G}" stroke-opacity="{o}" stroke-width="2.2" stroke-linejoin="round"/>')
    # facet lines
    out.append(path([(cx - 15 * s, base - 112 * s), (cx + 5 * s, base - 50 * s), (cx + 52 * s, base)], o=o * .45, w=1.2))
    out.append(path([(cx + 110 * s, base - 70 * s), (cx + 105 * s, base - 20 * s)], o=o * .45, w=1.2))
    return "".join(out)


def art_hook():
    """Hook: a newspaper headline with a price spike that falls back through it."""
    o = [rrect(110, 70, 300, 330, 4, o=1, sw=2.2, fill=.05)]
    o.append(label(260, 108, "THE DAILY RUMOR", size=14, ls=3, fill=G) + ln(130, 124, 390, 124, o=.6))
    o.append(big(260, 210, "BAN?", 84, style="italic"))
    for k in range(5):
        o.append(ln(140, 260 + k * 24, 380 if k % 2 == 0 else 330, 260 + k * 24, o=.35, w=4))
    pts = [(460, 330), (510, 318), (560, 290), (600, 210), (640, 110), (670, 96), (700, 150), (740, 250), (780, 300), (820, 342)]
    o.append(ln(450, 330, 840, 330, o=.45, dash="3 8"))
    o.append(path(pts, o=1, w=3) + circ(670, 96, 7, o=1, w=2, fill=.9) + circ(820, 342, 7, o=1, w=2, fill=.9))
    o.append(label(670, 66, "+25%", size=18, ls=3, fill=G))
    o.append(label(450, 460, "A BAN NOBODY ORDERED · A RALLY NOBODY KEPT", size=15, ls=2.5))
    return "".join(o)


def art_day():
    """What's happening: USA Rare Earth, Dec 23 — +25% high, +4.3% close, below start after hours."""
    base = 330
    o = [ln(80, base, 830, base, o=.5, w=1.4, dash="3 8")]
    o.append(label(84, base + 30, "TUESDAY CLOSE", size=13, ls=2.5, anchor="start"))
    pts = [(90, 330), (140, 300), (190, 240), (240, 180), (290, 120), (320, 110), (360, 150), (410, 200), (460, 230), (510, 262), (560, 280), (600, 292)]
    o.append(path(pts, o=1, w=3))
    o.append(path([(600, 292), (650, 318), (700, 340), (760, 350), (810, 355)], o=.9, w=3, dash="2 9"))
    o.append(ln(600, 60, 600, 420, o=.6, w=1.4))
    o.append(label(600, 448, "THE CLOSE · THEN THE TRUCE", size=14, ls=2.5, fill=G))
    o.append(circ(320, 110, 7, o=1, w=2, fill=.9) + label(320, 80, "+25% · INTRADAY HIGH", size=14, ls=2.5, fill=G))
    o.append(circ(600, 292, 7, o=1, w=2, fill=.9) + label(588, 318, "+4.3% CLOSE", size=14, ls=2.5, anchor="end"))
    o.append(circ(810, 355, 7, o=1, w=2, fill=.9) + label(810, 390, "AFTER HOURS", size=14, ls=2.5, anchor="end"))
    o.append(label(840, 80, "USA RARE EARTH", size=14, ls=2.5, anchor="end") + label(840, 104, "DEC 23, 2026", size=14, ls=2.5, anchor="end", fill=G))
    return "".join(o)


def banner(x, y, top, txt, up):
    o = [rrect(x, y, 230, 110, 4, o=1, sw=2, fill=.06)]
    o.append(label(x + 115, y + 32, top, size=14, ls=3, fill=G) + ln(x + 20, y + 46, x + 210, y + 46, o=.4))
    o.append(big(x + 115, y + 90, txt, 34, style="italic"))
    o.append((arrow_up if up else arrow_down)(x + 115, y + 160, 22, o=.9, w=2))
    return "".join(o)


def art_rocks():
    """Crowd: the same rock pile under two opposite headlines."""
    o = [banner(140, 40, "WEDNESDAY", "Ban fears", True), banner(530, 40, "THURSDAY", "Truce", False)]
    o.append(ln(120, 400, 780, 400, o=.6, w=1.6) + rocks(450, 400, 1.0))
    o.append(label(450, 458, "SAME MINES · SAME ROCKS · DIFFERENT HEADLINE", size=15, ls=2.5))
    return "".join(o)


def art_moly():
    """History: Molycorp — $14 IPO (2010), above $75 (2011), bankrupt (2015)."""
    y0 = 400
    o = [ln(100, y0, 820, y0, o=.5, w=1.4)]
    pts = [(150, 342), (190, 300), (230, 250), (270, 170), (300, 120), (330, 90), (370, 140), (420, 230), (470, 290), (540, 320), (610, 350), (680, 370), (740, 390), (790, 398)]
    o.append(path(pts, o=1, w=3))
    o.append(circ(150, 342, 7, o=1, w=2, fill=.9) + label(150, 380, "IPO · $14", size=14, ls=2.5, fill=G))
    o.append(circ(330, 90, 7, o=1, w=2, fill=.9) + label(330, 60, "ABOVE $75", size=14, ls=2.5, fill=G))
    o.append(circ(790, 398, 7, o=1, w=2, fill=.9) + label(790, 368, "BANKRUPT", size=14, ls=2.5, fill=G))
    for x, t in ((150, "2010"), (330, "2011"), (790, "2015")):
        o.append(label(x, 432, t, size=14, ls=2.5))
    o.append(label(560, 150, "MOLYCORP", size=15, ls=4) + big(560, 196, "the last rare earth boom", 30, style="italic"))
    return "".join(o)


def art_balloon():
    """Principle: value sits on the ground; price floats on a headline balloon."""
    o = [ln(140, 400, 760, 400, o=.6, w=1.6), rocks(320, 400, .8)]
    o.append(label(320, 448, "WHAT IS IN THE GROUND", size=14, ls=2.5))
    # balloon
    bx, by = 620, 110
    o.append(f'<ellipse cx="{bx}" cy="{by}" rx="62" ry="74" fill="{G}" fill-opacity=".08" stroke="{G}" stroke-width="2.4"/>')
    o.append(path([(bx - 8, by + 76), (bx, by + 70), (bx + 8, by + 76), (bx - 8, by + 76)], o=1, w=2))
    o.append(label(bx, by + 6, "NEWS", size=14, ls=3, fill=G))
    # string down to tag
    o.append(path([(bx, by + 76), (bx - 10, by + 120), (bx + 8, by + 170), (bx, by + 200)], o=.8, w=1.6))
    # price tag
    tx, ty = bx - 70, by + 200
    o.append(path([(tx, ty + 20), (tx + 20, ty), (tx + 140, ty), (tx + 140, ty + 80), (tx + 20, ty + 80), (tx, ty + 60), (tx, ty + 20)], o=1, w=2.2))
    o.append(circ(tx + 22, ty + 40, 6, o=.9, w=1.6))
    o.append(big(tx + 82, ty + 54, "Price", 32, style="italic"))
    o.append(label(bx, 448, "WHAT THE HEADLINE SAYS", size=14, ls=2.5))
    return "".join(o)


def art_card():
    """Investor's move: the reversal test."""
    o = [rrect(190, 30, 520, 410, 8, o=1, sw=2.4, fill=.05), rrect(202, 42, 496, 386, 5, o=.35, sw=1)]
    o.append(label(450, 96, "THE REVERSAL TEST", size=16, ls=4, fill=G) + ln(250, 120, 650, 120, o=.4))
    o.append(big(450, 182, "If the headline flips", 40, style="italic"))
    o.append(big(450, 230, "tonight, is it still", 40, style="italic"))
    o.append(big(450, 278, "worth the price?", 40, style="italic"))
    for k, t in enumerate(["YES · KEEP THINKING", "NO · YOU ARE RENTING NEWS"]):
        yy = 320 + k * 50
        o.append(rect(280, yy, 26, 26, o=1, sw=2) + label(324, yy + 20, t, size=15, ls=2.5, anchor="start"))
    return "".join(o)


def art_light():
    """Closing: a traffic light that skips yellow."""
    o = [rrect(170, 150, 560, 170, 85, o=1, sw=2.4, fill=.04)]
    o.append(circ(260, 235, 54, o=1, w=2.4, fill=.55) + circ(450, 235, 54, o=.5, w=1.6, dash="4 8") + circ(640, 235, 54, o=1, w=2.4, fill=.15))
    o.append(label(260, 360, "GREEN", size=15, ls=4, fill=G) + label(450, 360, "YELLOW", size=15, ls=4) + label(640, 360, "RED", size=15, ls=4, fill=G))
    o.append(path([(450 - 80, 330 - 230), (450 + 80, 330 - 230)], o=0))
    o.append(arc(450, 210, 190, 205, 335, o=.9, w=2.2))
    o.append(label(450, 440, "NO WARNING LIGHT", size=15, ls=4))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:100px">A ban nobody ordered. <em>A rally nobody&nbsp;kept.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_day(),
         html='<div class="body">A report says Beijing may curb rare earth exports. USA Rare Earth jumps as much as 25%. <em>After the bell, the US and China extend their truce.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_rocks(),
         html='<div class="body">Traders bought the shortage before it existed. By Thursday morning, rare earth stocks were sliding. <em>Same mines. Same rocks. Different&nbsp;headline.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_moly(),
         html='<div class="body">2010: China cut rare earth exports. Molycorp, $14 at its IPO, topped $75 within a year. By 2015 it was bankrupt. <em>The scarcity was real. The price was&nbsp;not.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_balloon(),
         html='<div class="body">Mr. Market will sell you a headline at a premium. <em>A price built on news can be taken back by the next&nbsp;news.</em></div>'),
    dict(kind="quote", eyebrow="On Speed", art="",
         html='<div class="big" style="font-size:84px;line-height:1.18"><span class="mk">“</span>The light can at any time go from green to red without pausing at&nbsp;yellow.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 2017</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_card(),
         html='<div class="body">Before you act on news, flip the headline. <em>If the thesis dies with it, you were never investing. You were renting a&nbsp;rumor.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_light(),
         html='<div class="big" style="font-size:70px">What was the last headline that moved your money? <em>Did the move&nbsp;last?</em></div>'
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
