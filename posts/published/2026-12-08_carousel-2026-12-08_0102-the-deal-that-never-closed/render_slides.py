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


def label(x, y, t, anchor="middle", size=13, fill=MUTE):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="Inter" font-size="{size}" '
            f'letter-spacing="3" fill="{fill}">{t}</text>')


def path(pts, o=1, w=2.2, dash=None):
    d = " ".join(("M" if i == 0 else "L") + f"{x:.1f},{y:.1f}" for i, (x, y) in enumerate(pts))
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="{o}" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round"{da}/>')


def jag(x0, y0, x1, y1, n, amp, seed):
    rnd = random.Random(seed)
    pts = [(x0, y0)]
    for i in range(1, n):
        t = i / n
        pts.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + rnd.uniform(-amp, amp)))
    pts.append((x1, y1))
    return pts


def art_bridge():
    """Hook: two cliffs; a bridge built out from the left that stops in mid-air, its missing span only dotted."""
    o = []
    # left cliff
    o.append(path([(60, 440), (60, 250), (250, 250), (290, 440)], o=.8, w=1.6))
    # right cliff
    o.append(path([(840, 440), (840, 250), (650, 250), (610, 440)], o=.8, w=1.6))
    for k in range(6):  # strata hatching
        o.append(ln(80 + k * 30, 275 + k * 26, 230 - k * 4, 275 + k * 26, o=.18, w=1))
        o.append(ln(820 - k * 30, 275 + k * 26, 670 + k * 4, 275 + k * 26, o=.18, w=1))
    # built deck from left
    o.append(ln(250, 250, 430, 250, o=1, w=2.6))
    for x in range(260, 431, 34):
        o.append(ln(x, 250, x + 17, 285, o=.5, w=1)); o.append(ln(x + 17, 285, x + 34 if x + 34 <= 430 else 430, 250, o=.5, w=1))
    o.append(ln(250, 285, 413, 285, o=.5, w=1))
    # missing span: dotted
    o.append(ln(440, 250, 650, 250, o=.45, w=1.4, dash="2 9"))
    # a few falling fragments
    for (x, y, a) in ((446, 300, 20), (470, 350, -35), (452, 410, 60)):
        o.append(f'<rect x="{x}" y="{y}" width="16" height="4" fill="{G}" fill-opacity=".55" transform="rotate({a} {x+8} {y+2})"/>')
    o.append(label(545, 230, "THE DEAL", size=12, fill=G))
    return "".join(o)


def art_drop():
    """News: price line runs along, then a sharp one-day gap down, measured."""
    o = [ln(80, 420, 830, 420, o=.4), ln(80, 60, 80, 420, o=.22)]
    pts = jag(80, 330, 600, 130, 20, 14, 4) + [(640, 150)]
    o.append(path(pts, w=2.4))
    o.append(path([(640, 150), (660, 320)], w=1.4, o=.6, dash="3 6"))
    o.append(path(jag(660, 320, 820, 330, 6, 10, 9), w=2.4))
    o.append(f'<circle cx="640" cy="150" r="6" fill="none" stroke="{G}" stroke-width="1.6"/>')
    o.append(f'<circle cx="660" cy="320" r="6" fill="{G}"/>')
    o.append(ln(720, 150, 720, 320, o=.8, w=1)); o.append(ln(712, 150, 728, 150, o=.8)); o.append(ln(712, 320, 728, 320, o=.8))
    o.append(label(740, 242, "−10.4%", anchor="start", size=16, fill=G))
    o.append(label(640, 120, "DEC 4", size=12)); o.append(label(660, 452, "DEC 7 · TALKS END", size=12, fill=G))
    return "".join(o)


def art_round_trip():
    """Crowd: Nov 20 -> Dec 3 -> Dec 7, plotted to scale from closing prices."""
    pts = [(345.82, 140, "NOV 20", "$345.82"), (424.76, 520, "DEC 3", "$424.76"), (368.12, 760, "DEC 7", "$368.12")]
    lo, hi = 330, 440
    def y(p): return 400 - (p - lo) / (hi - lo) * 320
    o = [ln(80, 420, 830, 420, o=.4)]
    xy = [(x, y(p)) for p, x, _, _ in pts]
    o.append(path(xy, w=2.4))
    o.append(ln(80, y(345.82), 830, y(345.82), o=.3, w=1, dash="3 8"))
    for (p, x, d, v), (_, yy) in zip(pts, xy):
        o.append(f'<circle cx="{x}" cy="{yy:.1f}" r="6" fill="{G}"/>')
        o.append(label(x, 452, d, size=12, fill=G if d == "DEC 7" else MUTE))
        o.append(label(x, yy + (34 if d == "DEC 7" else -22), v, size=13, fill=G))
    o.append(label(250, 170, "+23% ON HOPE", size=12))
    return "".join(o)


def art_dotcom():
    """History: an outlined '.com' with a steep arrow drawn up through it."""
    o = [f'<text x="450" y="330" text-anchor="middle" font-family="Pagella" font-style="italic" font-size="250" '
         f'fill="none" stroke="{G}" stroke-opacity=".55" stroke-width="1.3">.com</text>']
    o.append(path(jag(120, 420, 780, 70, 14, 12, 21), w=2.2))
    o.append(path([(752, 74), (780, 70), (770, 97)], w=2.2))
    o.append(label(450, 465, "1998 – 1999 · SAME BUSINESS, NEW NAME", size=12, fill=G))
    return "".join(o)


def art_mood_value():
    """Principle: a calm straight value line with a wild price line swinging around it."""
    o = [ln(80, 420, 830, 420, o=.35)]
    o.append(ln(80, 300, 830, 180, o=1, w=2.6))
    rnd = random.Random(5)
    pts = []
    for i in range(41):
        x = 80 + i * 750 / 40
        base = 300 - (x - 80) * 120 / 750
        amp = 110 * math.sin(i / 40 * math.pi * 3.2) + rnd.uniform(-25, 25)
        pts.append((x, base - amp))
    o.append(path(pts, o=.55, w=1.5))
    o.append(label(95, 330, "VALUE", anchor="start", size=12, fill=G))
    o.append(label(80, 60, "PRICE · MR. MARKET’S MOOD", anchor="start", size=12))
    return "".join(o)


def art_scale():
    """Investor's move: a balance where a solid block (what exists) outweighs a dashed one (what's rumored)."""
    cx = 450
    o = [path([(cx - 70, 430), (cx, 410), (cx + 70, 430)], o=.8, w=1.6), ln(cx, 410, cx, 110, o=.9, w=2)]
    t = math.radians(-12)  # tilt: left side heavier (down)
    L = 260
    x1, y1 = cx - L * math.cos(t), 110 - L * math.sin(t)
    x2, y2 = cx + L * math.cos(t), 110 + L * math.sin(t)
    o.append(ln(x1, y1, x2, y2, o=1, w=2.2))
    o.append(f'<circle cx="{cx}" cy="110" r="7" fill="{G}"/>')
    for (x, y, solid, txt) in ((x1, y1, True, "WHAT EXISTS"), (x2, y2, False, "WHAT’S RUMORED")):
        py = y + 120
        o.append(ln(x, y, x - 60, py, o=.5, w=1)); o.append(ln(x, y, x + 60, py, o=.5, w=1))
        o.append(f'<path d="M{x-80:.1f},{py:.1f} Q{x:.1f},{py+30:.1f} {x+80:.1f},{py:.1f}" fill="none" stroke="{G}" stroke-width="1.6"/>')
        if solid:
            o.append(f'<rect x="{x-40:.1f}" y="{py-60:.1f}" width="80" height="62" fill="{G}" fill-opacity=".85"/>')
        else:
            o.append(f'<rect x="{x-40:.1f}" y="{py-60:.1f}" width="80" height="62" fill="none" stroke="{G}" stroke-opacity=".6" stroke-width="1.4" stroke-dasharray="4 6"/>')
        o.append(label(x, py + 62, txt, size=12, fill=G if solid else MUTE))
    return "".join(o)


def art_signature():
    """Closing: a contract page with an empty, dotted signature line."""
    o = [f'<rect x="250" y="30" width="400" height="420" fill="none" stroke="{G}" stroke-opacity=".8" stroke-width="1.6"/>',
         f'<path d="M600,30 L650,80 L600,80 Z" fill="none" stroke="{G}" stroke-opacity=".6" stroke-width="1.2"/>']
    for k, w in enumerate((260, 320, 300, 330, 240, 310, 280)):
        o.append(ln(295, 100 + k * 30, 295 + w, 100 + k * 30, o=.28, w=1.4))
    o.append(label(300, 370, "X", anchor="start", size=20, fill=G))
    o.append(ln(325, 372, 605, 372, o=.7, w=1.2, dash="2 7"))
    o.append(label(450, 400, "UNSIGNED", size=11))
    return "".join(o)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="This Week in Markets", art=art_bridge(),
         html='<div class="big" style="font-size:94px">Tesla fell 10%<br><em>for losing something<br>it never had.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_drop(),
         html='<div class="body">Dec. 7: Tesla and SpaceX ended merger talks after failing to agree on terms, <em>including valuation</em>. Tesla closed down <em>10.4%</em>.</div>'
              '<div class="small">Tesla 8-K · Electrek · Yahoo Finance, Dec 7, 2026</div>'),
    dict(kind="body", eyebrow="What the Crowd Felt", art=art_round_trip(),
         html='<div class="body">On merger hopes, the stock rose about <em>23%</em> in two weeks. Monday erased most of it.</div>'
              '<div class="body" style="margin-top:22px">Same cars. Same factories. <em>Different mood.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_dotcom(),
         html='<div class="body">In 1998–99, companies that simply added <em>“.com”</em> to their names saw their shares jump.</div>'
              '<div class="body" style="margin-top:22px">The business hadn’t changed. <em>Only the story had.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_mood_value(),
         html='<div class="body">Mr. Market quotes you a price every day. Some days euphoric, some days despairing. <em>The price is his mood.</em> The value is the business.</div>'),
    dict(kind="quote", eyebrow="On Mr. Market", art="",
         html='<div class="big" style="font-size:64px"><span class="mk">“</span>Mr. Market has another endearing characteristic: He doesn’t mind being ignored. If his quotation is uninteresting to you today, he will be back with a new one tomorrow.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway Shareholder Letter, 1987</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_scale(),
         html='<div class="body">Value what exists, not what’s rumored. If your thesis needs a deal to close, <em>you own a coin flip,</em> not a business.</div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_signature(),
         html='<div class="big" style="font-size:66px">Have you ever paid full price for a story that never closed?</div>'),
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
