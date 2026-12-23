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


def art_hook():
    """Hook: a castle, its moat, and a vote tally hanging over it."""
    b = 330
    o = [ln(60, b, 840, b, o=.6, w=1.6), castle(450, b, 1.0)]
    for k in range(3):
        o.append(waves(90, 810, b + 30 + k * 26, amp=6, o=.75 - k * .2))
    o.append(rrect(640, 40, 200, 96, 6, o=1, sw=2, fill=.08))
    o.append(label(740, 68, "THE VOTE", size=14, ls=3, fill=G))
    o.append(big(740, 118, "331 – 0", 44, style="italic"))
    o.append(label(450, 465, "THE MOAT · THE VOTE", size=15, ls=4))
    return "".join(o)


def art_timeline():
    """What's happening: Senate Dec 20, House Dec 21, Nvidia Dec 22."""
    y = 260
    o = [ln(110, y, 790, y, o=.8, w=2)]
    pts = [(170, "SAT · DEC 20", "Senate", "UNANIMOUS"), (450, "MON · DEC 21", "House", "331 – 0"), (730, "TUE · DEC 22", "Nvidia", "−4.6%")]
    for i, (x, d, t, v) in enumerate(pts):
        o.append(circ(x, y, 10, o=1, w=2.2, fill=.9 if i == 2 else .2))
        o.append(label(x, y - 140, d, size=15, ls=2.5, fill=G))
        o.append(big(x, y - 70, t, 46, style="italic"))
        o.append(big(x, y + 80, v, 40) if i else label(x, y + 72, v, size=20, ls=4, fill=INK))
    o.append(arrow_down(730, y + 150, 26, o=.9, w=2))
    o.append(label(450, 465, "EXPORT CONTROLS MODERNIZATION ACT · NOW AT THE WHITE HOUSE", size=14, ls=2))
    return "".join(o)


def art_slide():
    """Crowd: from record close (Oct 6) to half off (Dec 15)."""
    pts = [(120, 300), (190, 250), (260, 180), (330, 90), (380, 110), (440, 160), (500, 150), (560, 220), (620, 260), (680, 250), (740, 330), (780, 345)]
    o = [ln(90, 400, 810, 400, o=.5, w=1.4), path(pts, o=1, w=3)]
    o.append(circ(330, 90, 7, o=1, w=2, fill=.9) + circ(780, 345, 7, o=1, w=2, fill=.9))
    o.append(ln(330, 90, 810, 90, o=.4, dash="3 8") + ln(780, 98, 780, 337, o=.7, dash="3 6"))
    o.append(label(330, 60, "RECORD CLOSE · OCT 6", size=15, ls=2.5, fill=G))
    o.append(big(700, 230, "−50%", 52, style="italic"))
    o.append(label(780, 436, "DEC 15", size=15, ls=2.5, fill=G))
    o.append(label(120, 436, "NVIDIA, 2026", size=15, ls=2.5, anchor="start"))
    return "".join(o)


def calpage(x, y, top, day, num, crossed=False, hl=False):
    o = [rrect(x, y, 230, 260, 6, o=1, sw=2.2, fill=.12 if hl else .04), ln(x, y + 56, x + 230, y + 56, o=.7)]
    o.append(label(x + 115, y + 37, top, size=16, ls=4, fill=G))
    o.append(big(x + 115, y + 160, num, 92, style="italic"))
    o.append(label(x + 115, y + 296, day, size=15, ls=3, fill=INK if hl else MUTE))
    if crossed:
        o.append(path([(x + 24, y + 76), (x + 206, y + 244)], o=1, w=3) + path([(x + 210, y + 76), (x + 20, y + 244)], o=1, w=3))
    for k in (60, 170):
        o.append(circ(x + k, y, 7, o=.9, w=1.6))
    return "".join(o)


def art_ant():
    """History: Ant Group, Nov 2020 — halted Tuesday, listing Thursday never came."""
    o = [calpage(150, 70, "NOV 2020", "HALTED", "3", hl=True), calpage(520, 70, "NOV 2020", "LISTING DAY", "5", crossed=True)]
    o.append(path([(400, 200), (500, 200)], o=.8, w=2, dash="4 8") + path([(484, 190), (500, 200), (484, 210)], o=.8, w=2))
    o.append(label(450, 420, "ANT GROUP · THE BIGGEST IPO EVER PLANNED", size=15, ls=2.5))
    o.append(label(450, 452, "≈ $35 BILLION · STOPPED TWO DAYS OUT", size=15, ls=2.5, fill=G))
    return "".join(o)


def art_gate():
    """Principle: the castle is yours; the sluice gate on the moat is someone else's."""
    b = 300
    o = [ln(60, b, 840, b, o=.6, w=1.6), castle(330, b, .8)]
    for k in range(3):
        o.append(waves(70, 600, b + 30 + k * 26, amp=6, o=.75 - k * .2))
    # sluice gate at right edge of moat
    o.append(rect(610, b - 10, 34, 120, o=1, sw=2.2, fill=.2))
    o.append(ln(627, b - 10, 627, b - 80, o=1, w=2.2) + circ(627, b - 92, 14, o=1, w=2.2))
    o.append(path([(600, b - 98), (612, b - 92)], o=1, w=2) + path([(642, b - 92), (654, b - 86)], o=1, w=2))
    o.append(path([(660, b + 60), (800, b + 60)], o=.8, w=2) + path([(780, b + 48), (802, b + 60), (780, b + 72)], o=.8, w=2))
    o.append(label(728, b - 150, "THE GATE", size=16, ls=4, fill=G))
    o.append(label(728, b - 124, "NOT YOURS", size=14, ls=3))
    o.append(label(330, 465, "THE CHIPS ARE THE MOAT · THE PERMIT IS THE GATE", size=15, ls=2.5))
    return "".join(o)


def art_card():
    """Investor's move: who could drain it?"""
    o = [rrect(190, 30, 520, 410, 8, o=1, sw=2.4, fill=.05), rrect(202, 42, 496, 386, 5, o=.35, sw=1)]
    o.append(label(450, 96, "BEFORE YOU PAY FOR A MOAT", size=16, ls=4, fill=G) + ln(250, 120, 650, 120, o=.4))
    o.append(big(450, 182, "Who could drain it", 40, style="italic"))
    o.append(big(450, 230, "without competing?", 40, style="italic"))
    for k, t in enumerate(["REGULATORS", "VOTERS", "ONE BIG CUSTOMER"]):
        yy = 280 + k * 50
        o.append(rect(300, yy, 28, 28, o=1, sw=2) + label(346, yy + 21, t, size=15, ls=2.5, anchor="start"))
    return "".join(o)


def art_key():
    """Closing: a large key — who holds it?"""
    cx, cy = 300, 230
    o = [circ(cx, cy, 90, o=1, w=2.6, fill=.06), circ(cx, cy, 40, o=.8, w=2)]
    o.append(path([(cx + 90, cy - 14), (720, cy - 14)], o=1, w=2.6) + path([(cx + 90, cy + 14), (720, cy + 14)], o=1, w=2.6))
    o.append(path([(720, cy - 14), (740, cy), (720, cy + 14)], o=1, w=2.6))
    o.append(path([(560, cy + 14), (560, cy + 70), (600, cy + 70), (600, cy + 40), (640, cy + 40), (640, cy + 14)], o=1, w=2.6))
    o.append(path([(670, cy + 14), (670, cy + 56), (700, cy + 56), (700, cy + 14)], o=1, w=2.6))
    o.append(label(450, 440, "WHO HOLDS THE KEY?", size=16, ls=4, fill=G))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:96px">The widest moat in chips just lost a vote. <em>331&nbsp;to&nbsp;0.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_timeline(),
         html='<div class="body">Congress passed a sweeping China chip-export bill: unanimous in the Senate, 331–0 in the House. <em>Nvidia fell 4.6% the next day.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_slide(),
         html='<div class="body">In October, Nvidia’s moat looked unbreachable. By mid&#8209;December the stock was down half. <em>Now the question is who really controls the moat.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_ant(),
         html='<div class="body">November 2020: Ant Group’s record IPO, about $35 billion, was halted two days before listing. <em>The business hadn’t changed. Its permission had.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_gate(),
         html='<div class="body">Great chips are a moat. Permission to sell them is a lease. <em>And the landlord can change the terms with one&nbsp;vote.</em></div>'),
    dict(kind="quote", eyebrow="On Moats", art="",
         html='<div class="big" style="font-size:80px;line-height:1.18"><span class="mk">“</span>A moat that must be continuously rebuilt will eventually be no moat at&nbsp;all.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 2007</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_card(),
         html='<div class="body">For any moat you pay up for, ask who could drain it without competing. <em>Then insist on a price that survives the&nbsp;answer.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_key(),
         html='<div class="big" style="font-size:70px">Which “unbreachable” moat <em>depends most on someone’s&nbsp;permission?</em></div>'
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
