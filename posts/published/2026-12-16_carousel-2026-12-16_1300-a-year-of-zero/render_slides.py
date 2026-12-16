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


def art_wheel():
    """Hook: a briefcase running nowhere in an exercise wheel."""
    cx, cy, R = 450, 200, 172
    o = [circ(cx, cy, R, o=.95, w=2.4), circ(cx, cy, R - 14, o=.45)]
    for k in range(48):
        a = k * math.pi / 24
        o.append(ln(cx + (R - 14) * math.cos(a), cy + (R - 14) * math.sin(a), cx + R * math.cos(a), cy + R * math.sin(a), o=.55))
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        o.append(ln(cx + 12 * math.cos(a), cy + 12 * math.sin(a), cx + (R - 14) * math.cos(a), cy + (R - 14) * math.sin(a), o=.22))
    o.append(circ(cx, cy, 9, o=.9, fill=.6))
    o.append(path([(cx, cy), (cx - 150, 410)], o=.7, w=2) + path([(cx, cy), (cx + 150, 410)], o=.7, w=2) + ln(250, 410, 650, 410, o=.8, w=2))
    o.append('<g transform="rotate(-7 450 305)">')
    o.append(f'<rect x="398" y="262" width="104" height="70" rx="7" fill="#15161a" stroke="{G}" stroke-width="2.4"/>')
    o.append(path([(430, 262), (430, 246), (470, 246), (470, 262)], o=1, w=2.4) + ln(398, 290, 502, 290, o=.7) + rect(443, 284, 14, 13, o=1, fill=.8))
    o.append(path([(422, 332), (408, 350), (394, 346)], o=1, w=2.4) + path([(476, 332), (490, 346), (504, 340)], o=1, w=2.4) + '</g>')
    for y, x in ((262, 372), (284, 360), (306, 372)):
        o.append(ln(x - 34, y, x, y, o=.5))
    o.append(label(450, 462, "JAN 1 TO DEC 15, 2026", size=18, ls=6, fill=G))
    return "".join(o)


def art_lift():
    """What's happening: an elevator that visited the top floor and ended in the basement."""
    X, W = 300, 130
    Y = lambda v: 400 - (v - 47000) / 7800 * 380
    o = [rect(X, 10, W, 440, o=.6, sw=1.6)]
    floors = [(54350, "≈54,350", "AUG 5 · RECORD CLOSE"), (48063, "48,063", "START OF 2026"), (47714, "47,714", "DEC 15 CLOSE")]
    ys = [60, 285, 400]
    for y in ys:
        o.append(ln(X - 26, y + 34, X + W + 26, y + 34, o=.5))
    o.append(rect(X + 22, 2, W - 44, 8, o=.7, fill=.3))
    for x in (X + 58, X + 72):
        o.append(ln(x, 10, x, 366, o=.4))
    o.append(rect(X + 14, 366, W - 28, 68, o=1, sw=2.2, fill=.16) + ln(X + 65, 366, X + 65, 434, o=.8))
    o.append(path([(X - 64, 100), (X - 64, 390)], o=.8, w=2) + path([(X - 78, 372), (X - 64, 390), (X - 50, 372)], o=.8, w=2))
    for y, (_, n, t) in zip(ys, floors):
        o.append(label(X + W + 50, y + 6, n, anchor="start", size=38, fill="#efe8d8", family="Pagella", ls=1))
        o.append(label(X + W + 50, y + 34, t, anchor="start", size=16, ls=3, fill=G))
    return "".join(o)


def art_board():
    """Crowd: a stadium scoreboard nobody is cheering."""
    o = [rrect(170, 60, 560, 270, 8, o=.95, sw=2.2, fill=.04), rrect(184, 74, 532, 242, 4, o=.35)]
    o.append(ln(300, 330, 300, 420, o=.7, w=2) + ln(312, 330, 312, 420, o=.4) + ln(600, 330, 600, 420, o=.7, w=2) + ln(588, 330, 588, 420, o=.4) + ln(140, 420, 760, 420, o=.5))
    o.append(label(450, 116, "THE DOW IN 2026", size=20, ls=7, fill=G) + ln(184, 138, 716, 138, o=.4) + ln(450, 138, 450, 316, o=.4))
    o.append(label(317, 238, "349", size=92, family="Pagella", fill="#efe8d8", ls=4) + label(583, 238, "0", size=92, family="Pagella", fill="#efe8d8", ls=0))
    o.append(label(317, 286, "DAYS PLAYED", size=16, ls=4) + label(583, 286, "POINTS KEPT", size=16, ls=4))
    return "".join(o)


def art_2011():
    """History: 2011's up, down and back to the same line."""
    base = 210
    o = [ln(90, base, 810, base, o=.6, w=1.3, dash="3 7")]
    o.append(f'<path d="M130,{base} C200,{base} 250,84 330,84 C450,84 520,372 610,372 C690,372 700,{base} 770,{base}" fill="{G}" fill-opacity=".07" stroke="{G}" stroke-width="2.8" stroke-linecap="round"/>')
    for x, y in ((130, base), (330, 84), (610, 372), (770, base)):
        o.append(circ(x, y, 6, o=0, fill=1))
    o.append(label(330, 56, "APRIL · UP 8%", size=17, ls=3, fill=G) + label(610, 412, "OCTOBER · DOWN 12%", size=17, ls=3, fill=G))
    o.append(label(130, base + 36, "JAN", size=17, ls=3, fill=G) + label(770, base - 22, "DEC", size=17, ls=3, fill=G))
    o.append(label(450, 466, "S&amp;P 500 IN 2011, STYLIZED. CHANGE FROM START OF YEAR.", size=14, ls=2.5))
    return "".join(o)


def art_roots():
    """Principle: nothing much above the line, plenty going on below it."""
    sys.path.insert(0, str(HERE.parents[2] / "studio" / "art"))
    import oak
    t = []
    oak.tree(t, 23, 450, 0, 1.0, 7, alpha=.8)
    o = [f'<g transform="translate(-135 150) scale(1.3 -1.1)">' + "".join(t) + "</g>"]
    o.append(ln(90, 150, 810, 150, o=.9, w=2))
    o.append(path([(450, 150), (450, 92)], o=.95, w=2.6))
    for s in (-1, 1):
        o.append(f'<path d="M450,104 C{450+s*14},{74} {450+s*38},{66} {450+s*58},{70} C{450+s*48},{98} {450+s*22},{106} 450,104 Z" fill="{G}" fill-opacity=".2" stroke="{G}" stroke-width="1.8"/>')
    o.append(label(100, 130, "PRICE", anchor="start", size=19, ls=6, fill=G) + label(100, 186, "BUSINESS", anchor="start", size=19, ls=6, fill=G))
    return "".join(o)


def art_ledger():
    """Investor's move: a report card with price written last."""
    o = [rrect(255, 16, 390, 440, 6, o=.95, sw=2.2, fill=.04), ln(305, 16, 305, 456, o=.35)]
    for k in range(7):
        o.append(circ(280, 58 + k * 60, 6, o=.6))
    o.append(label(475, 72, "REPORT CARD", size=20, ls=6, fill=G) + ln(325, 94, 625, 94, o=.5))
    for k, t in enumerate(["What it earned", "What it owes", "What changed", "The price"]):
        y = 160 + k * 78
        last = k == 3
        o.append(label(335, y, f"{k+1}", anchor="start", size=20, ls=0, fill=G))
        o.append(label(372, y, t, anchor="start", size=34, family="Pagella", ls=0, style="italic", fill=MUTE if last else "#efe8d8"))
        o.append(ln(325, y + 24, 625, y + 24, o=.3))
    return "".join(o)


def art_envelope():
    """Closing: the year's prices arrive once, in a sealed envelope."""
    o = [rrect(220, 70, 460, 290, 6, o=.95, sw=2.2, fill=.04)]
    o.append(path([(224, 74), (450, 238), (676, 74)], o=.9, w=2) + path([(224, 356), (392, 198)], o=.35) + path([(676, 356), (508, 198)], o=.35))
    o.append(f'<circle cx="450" cy="234" r="40" fill="#1d1a15" stroke="{G}" stroke-width="2.2"/>' + circ(450, 234, 31, o=.5))
    o.append(label(450, 246, "$", size=36, family="Pagella", ls=0, fill=G))
    o.append(label(450, 424, "THIS YEAR’S PRICES", size=18, ls=6, fill=G) + label(450, 456, "DELIVERED ANNUALLY", size=15, ls=5))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_wheel(),
         html='<div class="big">The Dow worked all year <em>for less than nothing.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_lift(),
         html='<div class="body">On December 15, the Dow fell 786 points and closed below where it started 2026. <em>The whole year’s gain took the elevator down.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Is Feeling", art=art_board(),
         html='<div class="body">“Equities just can’t catch a break,” one economist told CNN. The tempting conclusion: <em>a year of worry, and nothing to show for it.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_2011(),
         html='<div class="body">In 2011, the S&amp;P 500 rose 8%, sank to 12% below its start, then finished 0.04 points from where it began. <em>Corporate profits hit a record anyway.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_roots(),
         html='<div class="body">A flat price is not a flat business. Price records what owners feel today. Value builds on what the business earns for years. <em>Don’t confuse the two.</em></div>'),
    dict(kind="quote", eyebrow="On Fellow Owners", art="",
         html='<div class="big" style="font-size:70px"><span class="mk">“</span>Owners of stocks, however, too often let the capricious and often irrational behavior of their fellow owners cause them to behave irrationally as well.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 2013</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_ledger(),
         html='<div class="body">Grade the business before the stock. What did it earn? What does it owe? What changed? <em>Only then look at the price.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_envelope(),
         html='<div class="big" style="font-size:70px">If stock prices came out once a year, <em>what would you do differently?</em></div>'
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
