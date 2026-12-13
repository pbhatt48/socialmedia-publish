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



def magnifier(cx, cy, r, o=.95):
    return (circ(cx, cy, r, o=o, w=2.2) + circ(cx, cy, r - 9, o=.3, w=1)
            + path([(cx + r * .71, cy + r * .71), (cx + r * 1.5, cy + r * 1.5)], o=o, w=6))


def art_hook():
    """Hook: a soaring bar chart; down in the corner, a tiny asterisk under a magnifying glass."""
    o = [ln(80, 400, 820, 400, o=.4, w=1)]
    hs = [40, 52, 60, 74, 90, 120, 170, 250, 330]
    for i, h in enumerate(hs):
        o.append(rect(110 + i * 52, 400 - h, 30, h, o=.85, sw=1.4, fill=.12 if i == len(hs) - 1 else 0))
    o.append(label(110 + 8 * 52 + 15, 400 - 330 - 16, "+245%", size=20, ls=2, fill=G, family="Pagella"))
    o.append(label(700, 300, "*", size=46, ls=0, fill=G, family="Pagella"))
    o.append(magnifier(700, 284, 58))
    o.append(label(450, 440, "THE HEADLINE · AND THE ASTERISK", size=14, ls=5))
    return "".join(o)


def art_scale():
    """What's happening: two squares drawn to scale by area: $1.5B today vs ~$50B expected."""
    o = [ln(80, 400, 820, 400, o=.4, w=1)]
    big = 300
    small = big * math.sqrt(1.5 / 50)
    o.append(rect(200, 400 - small, small, small, o=.95, sw=1.6, fill=.35))
    o.append(rect(420, 400 - big, big, big, o=.85, sw=1.6, dash="6 6"))
    o.append(label(200 + small / 2, 400 - small - 16, "$1.5B", size=20, ls=2, fill=G, family="Pagella"))
    o.append(label(570, 260, "~$50B", size=34, ls=2, fill=G, family="Pagella"))
    o.append(path([(260, 360), (400, 300)], o=.6, w=1.2, dash="3 6"))
    o.append(label(450, 440, "NOV 1, 2026 → END OF FISCAL 2027 (EXPECTED)", size=14, ls=4))
    return "".join(o)


def art_split():
    """Crowd: two lines diverge on one day: the index slides, one name climbs."""
    o = [ln(80, 400, 820, 400, o=.4, w=1)]
    rnd = random.Random(7)
    a, b, pa, pb = 220, 240, [], []
    for i in range(30):
        x = 170 + i * 18
        a += rnd.uniform(-4, 9)
        b += rnd.uniform(-8, 4)
        pa.append((x, a))
        pb.append((x, b))
    o.append(path(pa, o=.45, w=2, dash="2 6"))
    o.append(path(pb, o=.95, w=2.4))
    o.append(label(pa[-1][0] + 12, pa[-1][1] + 5, "NASDAQ −3%", size=13, ls=3, anchor="start"))
    o.append(label(pb[-1][0] + 12, pb[-1][1] + 5, "BROADCOM +2%", size=13, ls=3, anchor="start", fill=G))
    o.append(circ(pb[-1][0], pb[-1][1], 5, o=0, fill=1))
    o.append(label(450, 440, "THURSDAY, DECEMBER 10", size=14, ls=5))
    return "".join(o)


def pole(x, base, h, o=.8):
    return (ln(x, base, x, base - h, o=o, w=2) + ln(x - 34, base - h + 18, x + 34, base - h + 18, o=o, w=1.8)
            + ln(x - 24, base - h + 40, x + 24, base - h + 40, o=o * .8, w=1.4))


def art_lucent():
    """History: a line of telephone poles; the wire sags, then snaps and dangles."""
    o = [ln(80, 400, 820, 400, o=.4, w=1)]
    xs = [140, 330, 520, 710]
    for x in xs:
        o.append(pole(x, 400, 260))
    top = 400 - 260 + 18
    for i in range(2):
        x1, x2 = xs[i] + 34, xs[i + 1] - 34
        o.append(f'<path d="M{x1},{top} Q{(x1 + x2) / 2},{top + 40} {x2},{top}" fill="none" stroke="{G}" stroke-width="1.6" stroke-opacity=".85"/>')
    x1, x2 = xs[2] + 34, xs[3] - 34
    o.append(f'<path d="M{x1},{top} Q{x1 + 30},{top + 60} {x1 + 20},{top + 150}" fill="none" stroke="{G}" stroke-width="1.6" stroke-opacity=".85"/>')
    o.append(f'<path d="M{x2},{top} Q{x2 - 20},{top + 50} {x2 - 10},{top + 120}" fill="none" stroke="{G}" stroke-width="1.6" stroke-opacity=".85"/>')
    o.append(label(450, 440, "1999–2001 · VENDOR FINANCING", size=14, ls=5))
    return "".join(o)


def art_cycle():
    """Principle: one long cycle wave; at the trough, two marks where the hits land."""
    o = [ln(80, 250, 820, 250, o=.3, w=1, dash="3 7")]
    pts = [(100 + i * 6, 250 - 130 * math.sin(i * 6 / 720 * 2 * math.pi * 1.25)) for i in range(121)]
    o.append(path(pts, o=.95, w=2.4))
    tx = 100 + 720 * (0.75 / 1.25)
    o.append(circ(tx - 26, 380, 7, o=0, fill=1))
    o.append(circ(tx + 26, 380, 7, o=0, fill=1))
    o.append(label(tx - 40, 410, "ORDERS", size=12, ls=3, fill=G, anchor="end"))
    o.append(label(tx + 40, 410, "IOUs", size=12, ls=3, fill=G, anchor="start"))
    o.append(label(200, 100, "GOOD YEARS LOOK BETTER", size=12, ls=3, anchor="start"))
    o.append(label(450, 460, "SAME CYCLE · TWO HITS", size=14, ls=5))
    return "".join(o)


def art_footnote():
    """Investor's move: a filing page; the body text is dim, one footnote line is boxed in gold."""
    o = [rect(300, 60, 300, 360, o=.6, sw=1.4)]
    rnd = random.Random(3)
    for k in range(10):
        o.append(ln(328, 96 + k * 22, 572 - rnd.uniform(0, 70), 96 + k * 22, o=.3, w=1.2))
    o.append(ln(328, 340, 420, 340, o=.4, w=1))
    o.append(ln(328, 362, 560, 362, o=.95, w=1.6))
    o.append(ln(328, 382, 500, 382, o=.95, w=1.6))
    o.append(rect(316, 348, 270, 48, o=.95, sw=1.6))
    o.append(path([(596, 372), (680, 372)], o=.7, w=1.2))
    o.append(label(690, 377, "WHO PAYS?", size=13, ls=4, anchor="start", fill=G))
    o.append(label(450, 452, "READ THE FOOTNOTE", size=14, ls=5))
    return "".join(o)


def art_close():
    sys.path.insert(0, str(HERE.parents[2] / "studio" / "art"))
    import oak
    t = [ln(80, 380, 820, 380, o=.4, w=1)]
    oak.tree(t, 11, 450, 380, 1.35, 7, alpha=.85)
    return "".join(t)


TOTAL = 8
SLIDES = [
    dict(kind="hook", eyebrow="Markets · This Week", art=art_hook(),
         html='<div class="big" style="font-size:92px">245% growth.<br>One footnote.<br><em>Guess which one<br>Wall Street read.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_scale(),
         html='<div class="body">Broadcom’s AI chip revenue jumped 245% to $22.3 billion. <em>Its vendor financing for two customers: $1.5 billion of exposure now, about $50 billion by fiscal 2027’s end.</em></div>'
              '<div class="small">Broadcom Q4 earnings call · Dec 9, 2026</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_split(),
         html='<div class="body">The next day, the Nasdaq fell 3% on AI-financing fears. Broadcom closed up 2%. <em>The crowd read the growth line and filed the guarantee under “later.”</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_lucent(),
         html='<div class="body">1999–2000: Lucent lent billions so telecom upstarts could buy Lucent gear. Sales boomed. <em>Then the customers ran dry, and Lucent lost $16 billion in fiscal 2001.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_cycle(),
         html='<div class="body">Cycles. Selling on credit makes good years look better, and bad years hit twice: the order vanishes and the IOU sours. <em>Cycles don’t cancel. They collect.</em></div>'),
    dict(kind="quote", eyebrow="On Easy Times", art="",
         html='<div class="big" style="font-size:76px"><span class="mk">“</span>In my experience, times of laxness have always been followed eventually by corrections in which penalties are imposed.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">HOWARD MARKS</div><div class="src">“The Race to the Bottom,” Oaktree memo, 2007</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_footnote(),
         html='<div class="body">Read the revenue and the footnote as one sentence. For every boom-time sale, ask: if this customer stumbles, who pays? <em>Value the business on its bad year.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:66px">When a seller backs its buyer’s bill: <em>confidence, or a cycle in disguise?</em></div>'
              '<div class="small">Make your case in the comments</div>'),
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
