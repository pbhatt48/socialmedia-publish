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


def padlock(cx, cy, s=1.0, o=1, broken=False):
    w, h = 90 * s, 74 * s
    out = [rrect(cx - w / 2, cy, w, h, 8 * s, o=o, sw=2.4, fill=.06)]
    if broken:
        out.append(arc(cx - 6 * s, cy - 6 * s, 30 * s, 180, 300, o=o, w=2.4, head=False))
    else:
        out.append(arc(cx, cy, 30 * s, 180, 360, o=o, w=2.4, head=False))
    out.append(circ(cx, cy + h * .42, 7 * s, o=o, w=2) + ln(cx, cy + h * .42 + 7 * s, cx, cy + h * .72, o=o, w=2.4))
    return "".join(out)


def sapling(cx, base, s=1.0, o=1):
    out = [path([(cx, base), (cx, base - 150 * s)], o=o, w=3)]
    for y, d in ((-70, 1), (-100, -1), (-128, 1)):
        x2 = cx + d * 70 * s
        out.append(path([(cx, base + y * s), (x2, base + (y - 40) * s)], o=o, w=2))
        out.append(f'<ellipse cx="{x2:.1f}" cy="{base + (y - 46) * s:.1f}" rx="{18*s}" ry="{11*s}" fill="{G}" fill-opacity=".18" stroke="{G}" stroke-width="1.8" transform="rotate({-25*d} {x2:.1f} {base + (y - 46) * s:.1f})"/>')
    out.append(f'<ellipse cx="{cx}" cy="{base - 166*s:.1f}" rx="{14*s}" ry="{20*s}" fill="{G}" fill-opacity=".18" stroke="{G}" stroke-width="1.8"/>')
    return "".join(out)


def art_hook():
    """Hook: a quarter-long slide ending at a blank price tag."""
    pts = [(90, 90), (150, 110), (200, 96), (250, 150), (300, 140), (350, 200), (400, 190), (450, 250), (500, 290), (540, 270), (590, 340), (630, 370)]
    o = [ln(80, 90, 640, 90, o=.35, dash="3 8"), path(pts, o=1, w=3)]
    o.append(circ(90, 90, 7, o=1, w=2, fill=.9) + label(90, 60, "SEP 30", size=14, ls=2.5, fill=G))
    o.append(circ(630, 370, 7, o=1, w=2, fill=.9))
    o.append(label(360, 440, "−46% IN ONE QUARTER", size=15, ls=3))
    tx, ty = 680, 250
    o.append(path([(tx, ty + 30), (tx + 30, ty), (tx + 190, ty), (tx + 190, ty + 120), (tx + 30, ty + 120), (tx, ty + 90), (tx, ty + 30)], o=1, w=2.4))
    o.append(circ(tx + 32, ty + 60, 7, o=.9, w=1.8) + ln(630, 370, tx + 25, ty + 60, o=.5, w=1.4, dash="2 6"))
    o.append(big(tx + 112, ty + 84, "$ ?", 58, style="italic"))
    o.append(label(tx + 112, ty + 160, "FAIR VALUE", size=14, ls=3, fill=G))
    return "".join(o)


def art_quarter():
    """What's happening: the Q4 slide, with a padlock (encryption) beside it."""
    o = [ln(80, 400, 640, 400, o=.5, w=1.4)]
    pts = [(100, 110), (160, 125), (210, 115), (260, 170), (310, 230), (340, 215), (380, 290), (430, 330), (470, 360), (520, 340), (560, 330), (610, 336)]
    o.append(path(pts, o=1, w=3))
    o.append(circ(100, 110, 7, o=1, w=2, fill=.9) + label(100, 80, "END OF SEPTEMBER", size=13, ls=2.5, anchor="start", fill=G))
    o.append(circ(610, 336, 7, o=1, w=2, fill=.9) + label(610, 300, "≈ $45,000", size=14, ls=2.5, fill=G))
    for x, t in ((120, "OCT"), (330, "NOV"), (560, "DEC")):
        o.append(label(x, 432, t, size=14, ls=3))
    o.append(ln(700, 60, 700, 420, o=.3))
    o.append(padlock(790, 190, 1.2, broken=True))
    o.append(label(790, 330, "QUANTUM", size=14, ls=3, fill=G) + label(790, 356, "SCARE", size=14, ls=3, fill=G))
    return "".join(o)


def art_exit():
    """Crowd: a fund box with arrows streaming out."""
    o = [rrect(120, 110, 300, 260, 6, o=1, sw=2.4, fill=.05), rrect(132, 122, 276, 236, 4, o=.35, sw=1)]
    o.append(label(270, 200, "SPOT BITCOIN", size=15, ls=3, fill=G) + label(270, 228, "ETFs", size=15, ls=3, fill=G))
    o.append(big(270, 300, "Digital gold", 34, style="italic"))
    for k, y in enumerate((150, 210, 270, 330)):
        x0 = 450 + (k % 2) * 30
        o.append(path([(x0, y), (x0 + 260, y)], o=.9 - k * .12, w=2))
        o.append(path([(x0 + 244, y - 10), (x0 + 260, y), (x0 + 244, y + 10)], o=.9 - k * .12, w=2))
    o.append(label(780, 246, "OUT", size=16, ls=4, anchor="start", fill=G))
    o.append(label(450, 450, "NEARLY $2 BILLION · NET OUTFLOWS · DECEMBER", size=15, ls=2.5))
    return "".join(o)


def art_gold():
    """History: gold's $850 peak in 1980 and the long wait until 2008."""
    y850 = 110
    o = [ln(90, 400, 820, 400, o=.5, w=1.4), ln(150, y850, 770, y850, o=.55, w=1.4, dash="3 8")]
    pts = [(100, 360), (130, 300), (150, y850), (175, 250), (210, 300), (260, 320), (320, 330), (380, 335), (440, 345), (500, 350), (560, 365), (620, 345), (680, 290), (730, 200), (770, y850)]
    o.append(path(pts, o=1, w=3))
    o.append(circ(150, y850, 7, o=1, w=2, fill=.9) + label(150, 80, "$850 · JAN 1980", size=14, ls=2.5, fill=G))
    o.append(circ(770, y850, 7, o=1, w=2, fill=.9) + label(770, 80, "AGAIN · 2008", size=14, ls=2.5, fill=G))
    o.append(label(150, 432, "1980", size=14, ls=2.5) + label(770, 432, "2008", size=14, ls=2.5))
    o.append(big(460, 200, "28 years of waiting", 32, style="italic"))
    o.append(label(460, 236, "GOLD · PRICE PER OUNCE", size=13, ls=3))
    return "".join(o)


def art_anchor():
    """Principle: a sapling (produces) on the ground vs a coin floating on a string."""
    o = [ln(110, 400, 790, 400, o=.6, w=1.6), sapling(260, 400, 1.1)]
    for k, (x, y) in enumerate(((330, 340), (370, 372), (300, 384))):
        o.append(coin(x, y, 12))
    o.append(label(260, 448, "PRODUCES · HAS AN ANCHOR", size=14, ls=2.5))
    o.append(coin(640, 140, 46))
    o.append(path([(640, 186), (628, 240), (650, 300), (640, 360)], o=.6, w=1.4, dash="3 7"))
    o.append(label(640, 380, "?", size=22, ls=0, fill=G))
    o.append(label(640, 448, "PRODUCES NOTHING · NEXT BUYER", size=14, ls=2.5))
    return "".join(o)


def art_card():
    """Investor's move: the source-of-return card."""
    o = [rrect(190, 30, 520, 410, 8, o=1, sw=2.4, fill=.05), rrect(202, 42, 496, 386, 5, o=.35, sw=1)]
    o.append(label(450, 96, "THE SOURCE TEST", size=16, ls=4, fill=G) + ln(250, 120, 650, 120, o=.4))
    o.append(big(450, 186, "Where will my", 42, style="italic"))
    o.append(big(450, 236, "return come from?", 42, style="italic"))
    for k, t in enumerate(["WHAT IT PRODUCES · INVESTMENT", "A BUYER WHO PAYS MORE · BET"]):
        yy = 296 + k * 56
        o.append(rect(248, yy, 26, 26, o=1, sw=2) + label(292, yy + 20, t, size=15, ls=2.5, anchor="start"))
    return "".join(o)


def art_scale():
    """Closing: a balance with a sapling on one pan and a coin on the other."""
    cx = 450
    o = [path([(cx, 420), (cx, 120)], o=1, w=2.4), path([(cx - 70, 420), (cx + 70, 420)], o=1, w=2.4)]
    o.append(path([(cx - 250, 160), (cx + 250, 160)], o=1, w=2.4) + circ(cx, 120, 8, o=1, w=2, fill=.9))
    for side in (-1, 1):
        px = cx + side * 250
        o.append(path([(px, 160), (px - 70, 300)], o=.6, w=1.4) + path([(px, 160), (px + 70, 300)], o=.6, w=1.4))
        o.append(path([(px - 90, 300), (px + 90, 300)], o=1, w=2.4) + arc(px, 300, 90, 0, 180, o=1, w=2.4, head=False))
    o.append(sapling(cx - 250, 300, .7))
    o.append(coin(cx + 250, 262, 34))
    o.append(label(cx - 250, 440, "PRODUCES", size=14, ls=3, fill=G) + label(cx + 250, 440, "HOPE", size=14, ls=3, fill=G))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:100px">Bitcoin fell 46% this quarter. <em>Quick: what is it&nbsp;worth?</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_quarter(),
         html='<div class="body">Bitcoin is heading for its worst quarter since 2022, down about 46%. <em>The selloff sped up after officials urged a shift to quantum-proof&nbsp;encryption.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_exit(),
         html='<div class="body">Spot bitcoin ETFs saw nearly $2&nbsp;billion in net outflows so far this December. <em>Digital gold is being passed around like a hot&nbsp;potato.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_gold(),
         html='<div class="body">January 1980: gold hit $850 an ounce. It didn’t see that price again until 2008. <em>The metal never changed. The buyers&nbsp;did.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_anchor(),
         html='<div class="body">A business pays you in cash. An asset that produces nothing pays only when someone pays more. <em>No cash flow, no anchor, no margin of&nbsp;safety.</em></div>'),
    dict(kind="quote", eyebrow="On Assets That Produce Nothing", art="",
         html='<div class="big" style="font-size:58px;line-height:1.22"><span class="mk">“</span>Owners are not inspired by what the asset itself can produce — it will remain lifeless forever — but rather by the belief that others will desire it even more avidly in the&nbsp;future.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 2011</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_card(),
         html='<div class="body">Write down where your return comes from. <em>If the only answer is “a buyer who pays more,” call it a bet and size it like&nbsp;one.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_scale(),
         html='<div class="big" style="font-size:68px">Which do you own more of: things that produce, <em>or things you hope others will&nbsp;want?</em></div>'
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
