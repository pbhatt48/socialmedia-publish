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


def art_hook():
    """Hook: six days up, a dashed line where the buyers arrive, then the dip."""
    pts = [(110, 380), (200, 352), (290, 360), (380, 318), (470, 300), (560, 262), (650, 150)]
    o = [ln(90, 420, 810, 420, o=.5, w=1.4)]
    o.append(path(pts, o=1, w=3))
    o.append(path([(650, 150), (760, 205)], o=1, w=3))
    o.append(arrow_down(760, 245, 26, o=.9, w=2))
    for x, y in pts:
        o.append(circ(x, y, 6, o=1, w=2, fill=.9 if (x, y) == (650, 150) else .2))
    o.append(ln(705, 60, 705, 420, o=.7, w=1.4, dash="3 8"))
    o.append(label(705, 44, "THE BUYERS ARRIVE", size=15, ls=3, fill=G))
    o.append(label(380, 456, "SIX DAYS UP", size=15, ls=3) + label(760, 456, "DAY ONE", size=15, ls=3))
    return "".join(o)


def art_three():
    """What's happening: $83 -> $155.07 -> $148.50."""
    b, s = 410, 2.2
    o = [ln(110, b, 790, b, o=.8, w=2)]
    vals = [(150, 83, "$83", "IPO · NOV 19"), (370, 155.07, "$155.07", "FRI · DEC 18"), (590, 148.50, "$148.50", "MON · DEC 21")]
    for x, v, t, lab in vals:
        hl = lab.startswith("MON")
        o.append(bar(x, b - v * s, 160, b, o=1, sw=2.2, fill=.6 if hl else .2))
        o.append(big(x + 80, b - v * s - 20, t, 40, style="italic"))
        o.append(label(x + 80, b + 36, lab, size=15, ls=2.5, fill=G))
    o.append(label(450, 474, "ANTHROPIC: IPO PRICE, RECORD CLOSE, FIRST CLOSE IN THE INDEX", size=15, ls=2))
    return "".join(o)


def art_race():
    """Crowd: small fast arrow (traders) ahead of a big slow block arrow (index funds)."""
    o = [ln(760, 50, 760, 420, o=.9, w=2), label(760, 450, "DEC 21", size=16, ls=3, fill=G)]
    # traders: thin fast arrow already at the line
    o.append(path([(160, 150), (735, 150)], o=1, w=2.6) + path([(712, 136), (737, 150), (712, 164)], o=1, w=2.6))
    for k in range(3):
        o.append(ln(110 - k * 18, 140 + k * 10, 140 - k * 18, 140 + k * 10, o=.5, w=1.4))
    o.append(label(160, 120, "TRADERS", size=16, ls=3, fill=G, anchor="start"))
    # index funds: heavy block arrow, still arriving
    o.append(f'<path d="M150,270 L560,270 L560,236 L660,310 L560,384 L560,350 L150,350 Z" fill="{G}" fill-opacity=".16" stroke="{G}" stroke-width="2.4" stroke-linejoin="round"/>')
    o.append(big(370, 322, "Index funds", 36, style="italic"))
    o.append(label(150, 420, "FORCED TO BUY, AT ANY PRICE", size=15, ls=2.5, anchor="start"))
    return "".join(o)


def mini(x0, title, sub, up, down):
    pts = [(x0, 330), (x0 + 60, 300), (x0 + 120, 292), (x0 + 180, 230), (x0 + 240, 150)]
    o = [ln(x0 - 20, 380, x0 + 330, 380, o=.5, w=1.4), path(pts, o=1, w=2.8), path([(x0 + 240, 150), (x0 + 310, 200)], o=1, w=2.8)]
    o.append(circ(x0 + 240, 150, 6, o=1, w=2, fill=.9))
    o.append(big(x0 + 155, 70, title, 46, style="italic"))
    o.append(label(x0 + 95, 215, up, size=20, ls=2, fill=G) + label(x0 + 300, 255, down, size=20, ls=2, fill=G))
    o.append(label(x0 + 155, 420, sub, size=15, ls=2.5))
    return "".join(o)


def art_twins():
    """History: Dec 21, 2020 and Dec 21, 2026, same shape."""
    o = [mini(90, "2020", "TESLA · S&P 500", "≈ +60%", "−6.5%"), mini(500, "2026", "ANTHROPIC · NASDAQ-100", "+13% FRI", "−4%")]
    o.append(ln(450, 60, 450, 400, o=.35, dash="2 8"))
    o.append(label(450, 470, "BOTH ON DECEMBER 21 · FIRST DAY IN THE INDEX", size=15, ls=2))
    return "".join(o)


def house(x, base):
    o = [rect(x, base - 200, 220, 200, o=1, sw=2.2, fill=.06)]
    o.append(path([(x - 14, base - 200), (x + 110, base - 290), (x + 234, base - 200)], o=1, w=2.2))
    for r in range(3):
        for c in range(3):
            o.append(rect(x + 28 + c * 62, base - 180 + r * 52, 38, 34, o=.6, sw=1.2, fill=.12))
    return "".join(o)


def art_same():
    """Principle: the business on Friday equals the business on Monday."""
    b = 400
    o = [ln(90, b, 810, b, o=.8, w=2), house(150, b), house(530, b)]
    o.append(big(450, 300, "=", 72))
    o.append(label(260, b + 36, "FRIDAY", size=16, ls=3, fill=G) + label(640, b + 36, "MONDAY", size=16, ls=3, fill=G))
    o.append(label(450, 470, "THE BUSINESS DIDN’T CHANGE. THE BUYERS DID.", size=15, ls=2))
    return "".join(o)


def art_card():
    """Investor's move: one question on a card, with an empty box."""
    o = [rrect(170, 40, 560, 390, 8, o=1, sw=2.4, fill=.05), rrect(182, 52, 536, 366, 5, o=.35, sw=1)]
    o.append(label(450, 106, "BEFORE ANY BUY", size=17, ls=4, fill=G) + ln(240, 130, 660, 130, o=.4))
    o.append(big(450, 210, "Would I want it if", 42, style="italic"))
    o.append(big(450, 268, "nobody else had to?", 42, style="italic"))
    o.append(rect(300, 318, 34, 34, o=1, sw=2) + label(350, 344, "YES, ON ITS OWN MERITS", size=15, ls=2.5, anchor="start"))
    return "".join(o)


def art_paper():
    """Closing: a folded newspaper whose headline everyone already read."""
    o = [rect(230, 40, 440, 390, o=1, sw=2.4, fill=.05), ln(450, 40, 450, 430, o=.25, dash="3 7")]
    o.append(label(450, 84, "THE OBVIOUS TIMES", size=16, ls=4, fill=G) + ln(260, 102, 640, 102, o=.6) + ln(260, 108, 640, 108, o=.3))
    o.append(big(450, 186, "Everyone Knew", 52, style="italic"))
    for k in range(6):
        y = 236 + k * 28
        o.append(ln(262, y, 430, y, o=.35) + ln(470, y, 638 - (60 if k == 5 else 0), y, o=.35))
    o.append(rect(262, 412 - 2, 376, 1, o=.2))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:92px">Everyone knew the buyers were coming. <em>That was the&nbsp;problem.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_three(),
         html='<div class="body">Anthropic joined the Nasdaq&#8209;100 on Monday, barely a month after its IPO. Index funds had to buy it. <em>The stock fell 4%.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Did", art=art_race(),
         html='<div class="body">Traders raced ahead of the funds: up nearly 13% Friday, to a record. <em>On Monday they sold to the buyers they’d been racing.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_twins(),
         html='<div class="body">December 21, 2020: Tesla’s first day in the S&amp;P&nbsp;500, after surging almost 60% on the news. It closed down 6.5%. <em>Six years later, to the day.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_same(),
         html='<div class="body">Index funds buy by size, not value. Forced buying can move a price. <em>It can’t make a business worth&nbsp;more.</em></div>'),
    dict(kind="quote", eyebrow="On Mechanical Buying", art="",
         html='<div class="big" style="font-size:66px;line-height:1.2"><span class="mk">“</span>In my opinion, investment success will not be produced by arcane formulae, computer programs or signals flashed by the price behavior of stocks and markets.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1987</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_card(),
         html='<div class="body">Would you want this business if no one else were forced to buy it? <em>If your thesis is “someone has to,” you might be the&nbsp;someone.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_paper(),
         html='<div class="big" style="font-size:72px">Have you ever bought news <em>that everyone saw&nbsp;coming?</em></div>'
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
