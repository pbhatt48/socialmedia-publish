"""Build slides.json (text + line art) and render each slide to a numbered JPEG."""
import io, json, math, pathlib, random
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


def art_hook():
    """Hook: a fine spreadsheet grid; every cell ticked, one cell empty and glowing with a question mark."""
    o = []
    cols, rows, x0, y0, cw, rh = 7, 6, 135, 50, 90, 60
    for r in range(rows):
        for c in range(cols):
            x, y = x0 + c * cw, y0 + r * rh
            o.append(rect(x, y, cw, rh, o=.28, sw=1))
            if (r, c) == (3, 4):
                continue
            if r == 0:
                o.append(ln(x + 18, y + 30, x + cw - 18, y + 30, o=.5, w=2))
            else:
                w = 24 + ((r * 7 + c * 13) % 38)
                o.append(ln(x + cw - 14 - w, y + 32, x + cw - 14, y + 32, o=.32, w=1.6))
    gx, gy = x0 + 4 * cw, y0 + 3 * rh
    o.append(f'<rect x="{gx-30}" y="{gy-30}" width="{cw+60}" height="{rh+60}" fill="url(#glow)"/>')
    o.append(rect(gx, gy, cw, rh, o=1, sw=2.2, fill=.08))
    o.append(label(gx + cw / 2, gy + 44, "?", size=38, fill=G, family="Pagella", ls=0, style="italic"))
    o.append(label(x0, y0 + rows * rh + 40, "REVENUE · MARGINS · UNITS · CAPEX", anchor="start", size=14))
    o.append(label(x0 + cols * cw, y0 + rows * rh + 40, "TRUST", anchor="end", size=14, fill=G))
    defs = (f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{G}" stop-opacity=".30"/>'
            f'<stop offset="1" stop-color="{G}" stop-opacity="0"/></radialGradient></defs>')
    return defs + "".join(o)


def art_timeline():
    """News: a December timeline. A price line steps down at Dec 4 and Dec 7; the 10-Q sheet waits, dotted, at Dec 9."""
    o = [ln(80, 400, 830, 400, o=.4)]
    days = {1: 140, 4: 330, 7: 520, 9: 650}
    for d, x in days.items():
        o.append(ln(x, 394, x, 406, o=.6))
        o.append(label(x, 436, f"DEC {d}", size=14, fill=G if d == 9 else MUTE))
    pts = [(80, 110), (140, 104), (250, 112), (330, 108), (345, 190), (430, 198), (520, 194), (535, 252), (600, 258)]
    o.append(path(pts, w=2.4))
    o.append(label(360, 160, "−7.8%", anchor="start", size=14, fill=G))
    o.append(label(550, 228, "−5.7%", anchor="start", size=14, fill=G))
    # the filing, still a dotted outline
    x, y = 700, 120
    o.append(rect(x, y, 120, 156, o=.9, sw=1.6, dash="5 6"))
    o.append(f'<path d="M{x+92},{y} L{x+120},{y+28} L{x+92},{y+28} Z" fill="none" stroke="{G}" stroke-opacity=".9" stroke-width="1.4"/>')
    for k in range(5):
        o.append(ln(x + 18, y + 54 + k * 18, x + (100 if k % 2 else 82), y + 54 + k * 18, o=.35, w=1.2, dash="2 5"))
    o.append(label(x + 60, y + 30, "10-Q", size=14, fill=G))
    o.append(ln(650, 300, 650, 394, o=.6, w=1.2, dash="3 6"))
    o.append(path([(650, 300), (700, 260)], o=.6, w=1.2, dash="3 6"))
    return "".join(o)


def art_refresh():
    """Crowd: a page under a looping refresh arrow; the circle is drawn over and over."""
    o = []
    cx, cy = 450, 230
    for k, (r, op) in enumerate(((175, .12), (155, .22), (135, .45))):
        a0, a1 = math.radians(-60 + k * 25), math.radians(240 + k * 25)
        x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        o.append(f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 1 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{G}" '
                 f'stroke-opacity="{op}" stroke-width="{1.2 + k*.5}" stroke-linecap="round"/>')
        if k == 2:
            ax, ay = x1, y1
            ang = a1 + math.pi / 2
            for s in (-0.5, 0.5):
                o.append(ln(ax, ay, ax - 16 * math.cos(ang + s), ay - 16 * math.sin(ang + s), o=op, w=2))
    o.append(rect(cx - 45, cy - 58, 90, 116, o=.9, sw=1.6))
    for k in range(5):
        o.append(ln(cx - 30, cy - 30 + k * 16, cx + (30 if k % 2 else 14), cy - 30 + k * 16, o=.4, w=1.2))
    o.append(label(cx, 452, "F5 · F5 · F5", size=14))
    return "".join(o)


def art_fifty():
    """History: fifty small circles in a grid. One-decision stocks: all lit in 1972, most dimmed after."""
    o = []
    rnd = random.Random(72)
    dim = set(rnd.sample(range(50), 38))
    for i in range(50):
        r, c = divmod(i, 10)
        x, y = 135 + c * 70, 70 + r * 66
        if i in dim:
            o.append(f'<circle cx="{x}" cy="{y}" r="17" fill="none" stroke="{G}" stroke-opacity=".45" stroke-width="1.2" stroke-dasharray="2 4"/>')
        else:
            o.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{G}" fill-opacity=".18" stroke="{G}" stroke-width="1.6"/>')
    o.append(ln(100, 410, 800, 410, o=.4))
    o.append(label(100, 445, "1972 · “ONE-DECISION” STOCKS", anchor="start", size=14, fill=G))
    o.append(label(800, 445, "THE NIFTY FIFTY", anchor="end", size=14))
    return "".join(o)


def art_circle():
    """Principle: circle of competence. Solid inner circle of the knowable; dotted outer ring of the unknowable."""
    o = []
    cx, cy = 450, 225
    o.append(f'<circle cx="{cx}" cy="{cy}" r="205" fill="none" stroke="{G}" stroke-opacity=".3" stroke-width="1" stroke-dasharray="2 7"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="110" fill="{G}" fill-opacity=".07" stroke="{G}" stroke-width="2.2"/>')
    o.append(label(cx, cy - 18, "DEMAND", size=13, fill=G))
    o.append(label(cx, cy + 8, "MARGINS", size=13, fill=G))
    o.append(label(cx, cy + 34, "PRODUCTS", size=13, fill=G))
    for ang, t in ((180, "HEARINGS"), (0, "REGULATORS"), (90, "LATE FILINGS")):
        a = math.radians(ang)
        x, y = cx + 192 * math.cos(a), cy + 165 * math.sin(a)
        o.append(label(round(x), round(y + 4), t, size=14))
    o.append(label(cx, 462, "INSIDE: KNOWABLE &#160;·&#160; OUTSIDE: NOT", size=14))
    return "".join(o)


def art_ledger():
    """Investor's move: a two-column ledger, I KNOW vs I ASSUME, the second column longer."""
    o = [ln(450, 60, 450, 420, o=.5, w=1.2), ln(130, 100, 770, 100, o=.5, w=1.2)]
    o.append(label(290, 82, "WHAT I KNOW", size=13, fill=G))
    o.append(label(610, 82, "WHAT I ASSUME", size=13, fill=G))
    for k in range(3):
        y = 140 + k * 46
        o.append(ln(170, y, 170 + 150 + (k * 37) % 60, y, o=.85, w=2))
    for k in range(6):
        y = 140 + k * 46
        o.append(ln(490, y, 490 + 140 + (k * 41) % 90, y, o=.45, w=2, dash="3 7"))
    o.append(ln(130, 420, 770, 420, o=.35, w=1))
    return "".join(o)


def art_close():
    """Closing: an unfinished compass circle, its gap marked by a small question."""
    o = []
    cx, cy, r = 450, 230, 150
    a0, a1 = math.radians(-70), math.radians(235)
    x0, y0 = cx + r * math.cos(a0), cy + r * math.sin(a0)
    x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
    o.append(f'<path d="M{x0:.1f},{y0:.1f} A{r},{r} 0 1 1 {x1:.1f},{y1:.1f}" fill="none" stroke="{G}" stroke-width="2.2" stroke-linecap="round"/>')
    o.append(f'<path d="M{x1:.1f},{y1:.1f} A{r},{r} 0 0 1 {x0:.1f},{y0:.1f}" fill="none" stroke="{G}" stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="2 6"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="3" fill="{G}"/>')
    o.append(ln(cx, cy, x0, y0, o=.4, w=1))
    o.append(label(cx + 2, cy - 140 - 18, "?", size=34, fill=G, family="Pagella", ls=0, style="italic"))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Nvidia · This Week", art=art_hook(),
         html='<div class="big" style="font-size:92px">Your model has<br>a tab for chips.<br><em>Where’s the tab<br>for trust?</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_timeline(),
         html='<div class="body">Nvidia’s quarterly 10-Q is late. The stock fell 7.8% on Dec. 4 and 5.7% more on Monday. <em>The extended deadline is today.</em></div>'
              '<div class="small">Reuters · Bloomberg · Schwab · Motley Fool, Dec 4–9</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_refresh(),
         html='<div class="body">Investors who modeled GPU demand to the decimal are now refreshing SEC filings and replaying a congressional hearing.</div>'
              '<div class="body" style="margin-top:22px"><em>Certainty became anxiety in a week.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_fifty(),
         html='<div class="body">1972: Wall Street called the Nifty Fifty <em>“one-decision” stocks.</em> Buy them, never sell. The analysis felt finished.</div>'
              '<div class="body" style="margin-top:22px">It wasn’t.</div>'),
    dict(kind="body", eyebrow="The Principle", art=art_circle(),
         html='<div class="body">Circle of competence: you can forecast chip demand. You can’t forecast what’s inside a late filing. <em>Size your conviction to what’s knowable.</em></div>'),
    dict(kind="quote", eyebrow="On Knowing What You Don’t", art="",
         html='<div class="big" style="font-size:66px"><span class="mk">“</span>What counts for most people in investing is not how much they know, but rather how realistically they define what they don’t know.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1992</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_ledger(),
         html='<div class="body">For every big holding, keep two lists: what you know and what you assume. <em>If the second list is longer, demand a wider margin of safety.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:66px">What’s on your “things I don’t know” list right now?</div>'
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
