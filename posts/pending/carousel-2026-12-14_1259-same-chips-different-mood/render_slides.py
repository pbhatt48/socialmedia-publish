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
    """Hook: a price line rises gently, rockets up in one day, then slides back to the dashed starting level."""
    o = [ln(80, 400, 820, 400, o=.4, w=1)]
    base = 300
    o.append(ln(110, base, 800, base, o=.35, w=1, dash="4 8"))
    pts = [(120, base), (220, base + 6), (300, base - 2), (330, base)]
    pts += [(345, 120)]  # the one-day spike
    rnd = random.Random(5)
    x, y = 345, 120
    while x < 760:
        x += 18
        y += (base - 120) / 23 + rnd.uniform(-14, 10)
        pts.append((x, min(y, base + 8)))
    pts.append((780, base))
    o.append(path(pts, o=.95, w=2.4))
    o.append(circ(345, 120, 6, o=0, fill=1))
    o.append(circ(780, base, 6, o=0, fill=1))
    o.append(label(345, 98, "NOV 23 · +31.5%", size=14, ls=3, fill=G))
    o.append(label(780, base + 34, "DEC 10", size=14, ls=3, fill=G))
    o.append(label(120, base + 34, "NOV 20", size=14, ls=3, anchor="start"))
    o.append(label(450, 452, "A ROUND TRIP IN THREE WEEKS", size=14, ls=5))
    return "".join(o)


def art_dates():
    """What's happening: two calendar leaves, one with an up arrow, one with a down arrow."""
    o = []
    for cx, txt, up in [(290, "NOV 23", True), (610, "DEC 10", False)]:
        o.append(rect(cx - 110, 90, 220, 260, o=.75, sw=1.4))
        o.append(ln(cx - 110, 140, cx + 110, 140, o=.6, w=1.2))
        o.append(circ(cx - 60, 90, 6, o=.7, w=1.2))
        o.append(circ(cx + 60, 90, 6, o=.7, w=1.2))
        o.append(label(cx, 124, txt, size=16, ls=4, fill=G))
        o.append(arrow_up(cx, 250, 62, o=.95, w=2.4) if up else arrow_down(cx, 250, 62, o=.95, w=2.4))
    o.append(label(290, 392, "+31.5% · BEST DAY SINCE 2003", size=13, ls=3))
    o.append(label(610, 392, "BACK TO PRE-RALLY LEVEL", size=13, ls=3))
    o.append(path([(410, 220), (490, 220)], o=.5, w=1.2, dash="3 6"))
    o.append(label(450, 452, "SAME COMPANY · SEVENTEEN DAYS", size=14, ls=5))
    return "".join(o)


def art_pendulum():
    """Crowd: a pendulum with a ghosted arc, swinging between euphoria and despair."""
    px, py, L = 450, 60, 300
    o = [ln(330, py, 570, py, o=.6, w=1.4), circ(px, py, 5, o=0, fill=1)]
    a0 = math.radians(38)
    arc = [(px + L * math.sin(a), py + L * math.cos(a)) for a in [(-a0 + 2 * a0 * i / 60) for i in range(61)]]
    o.append(path(arc, o=.35, w=1.2, dash="3 7"))
    for a, op in [(-a0, .25), (-a0 * .6, .4)]:
        bx, by = px + L * math.sin(a), py + L * math.cos(a)
        o.append(ln(px, py, bx, by, o=op, w=1.2))
        o.append(circ(bx, by, 20, o=op, w=1.2))
    bx, by = px + L * math.sin(a0), py + L * math.cos(a0)
    o.append(ln(px, py, bx, by, o=.95, w=2))
    o.append(circ(bx, by, 22, o=.95, w=2, fill=.25))
    lx, ly = px - L * math.sin(a0), py + L * math.cos(a0)
    o.append(label(lx - 10, ly + 66, "EUPHORIA", size=14, ls=4, fill=MUTE))
    o.append(label(bx + 10, by + 66, "DESPAIR", size=14, ls=4, fill=G))
    o.append(label(450, 452, "SAME CHIPS · DIFFERENT MOOD", size=14, ls=5))
    return "".join(o)


def art_letter():
    """History: a folded letter with a tiny crash chart inked in the corner."""
    o = [rect(260, 60, 380, 340, o=.7, sw=1.4)]
    o.append(path([(260, 60), (450, 190), (640, 60)], o=.35, w=1.2))
    rnd = random.Random(11)
    for k in range(4):
        o.append(ln(300, 230 + k * 22, 450 - rnd.uniform(0, 60), 230 + k * 22, o=.28, w=1.2))
    o.append(label(300, 372, "1987", size=26, ls=4, anchor="start", fill=G, family="Pagella"))
    cx = [(480, 260), (505, 254), (530, 262), (555, 256), (570, 260), (582, 330), (600, 318), (615, 324)]
    o.append(path(cx, o=.95, w=2))
    o.append(label(450, 452, "BUFFETT RETELLS GRAHAM · AFTER THE CRASH", size=14, ls=5))
    return "".join(o)


def art_price_value():
    """Principle: a jagged price line wrapped around a slow, steady value line."""
    o = [ln(80, 400, 820, 400, o=.4, w=1)]
    vpts = [(110 + i * 7, 300 - i * 1.0) for i in range(101)]
    o.append(path(vpts, o=.55, w=2, dash="2 7"))
    rnd = random.Random(21)
    ppts = []
    for i in range(51):
        x = 110 + i * 14
        v = 300 - (x - 110) / 7
        ppts.append((x, v - 90 * math.sin(i / 51 * 2 * math.pi * 2.2) + rnd.uniform(-22, 22)))
    o.append(path(ppts, o=.95, w=2.4))
    o.append(label(ppts[-1][0] + 14, ppts[-1][1] + 5, "PRICE", size=13, ls=3, anchor="start", fill=G))
    o.append(label(vpts[-1][0] + 14, vpts[-1][1] + 5, "VALUE", size=13, ls=3, anchor="start"))
    o.append(label(450, 452, "PRICE SHOUTS · VALUE COMPOUNDS", size=14, ls=5))
    return "".join(o)


def art_ledger():
    """Investor's move: a two-column notebook page: price moved, business changed? One box ticked, one empty."""
    o = [rect(250, 60, 400, 350, o=.65, sw=1.4)]
    o.append(ln(450, 100, 450, 390, o=.45, w=1.2))
    o.append(label(350, 102, "THE PRICE", size=13, ls=3, fill=G))
    o.append(label(550, 102, "THE BUSINESS", size=13, ls=3, fill=G))
    o.append(ln(270, 120, 630, 120, o=.45, w=1))
    rnd = random.Random(4)
    for k in range(4):
        y = 160 + k * 52
        o.append(path([(280, y), (300, y - 14), (320, y + 6), (340, y - 18), (360, y + 10), (380, y - 6), (420, y + 4)], o=.75, w=1.6))
        o.append(rect(475, y - 14, 24, 24, o=.6, sw=1.2))
        o.append(ln(512, y, 620 - rnd.uniform(0, 40), y, o=.25, w=1.2))
    o.append(path([(479, 158), (486, 166), (497, 150)], o=.95, w=2))
    o.append(label(450, 452, "WRITE IT DOWN BEFORE YOU REACT", size=14, ls=5))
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
         html='<div class="big" style="font-size:88px">Nvidia added $954 billion in one day. <em>Seventeen days later, it was gone.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_dates(),
         html='<div class="body">Nov. 23: Huang is reinstated as CEO and Nvidia jumps 31.5%. <em>Dec. 10: it closes near $125.53, where it stood before the comeback.</em></div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_pendulum(),
         html='<div class="body">Relief, then whiplash. Shares sit over 47% below October’s record, <em>with more than $2.7 trillion of market value gone.</em></div>'),
    dict(kind="body", eyebrow="What History Says", art=art_letter(),
         html='<div class="body">Months after the Dow’s 22.6% crash in 1987, Buffett retold Graham’s parable: <em>a partner named Mr. Market who shouts a new price every day.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_price_value(),
         html='<div class="body">Mr. Market. A price is the crowd’s mood, quoted daily. <em>Value is what the business earns over years.</em> He offers the first. You don’t have to take it.</div>'),
    dict(kind="quote", eyebrow="On Mr. Market", art="",
         html='<div class="big" style="font-size:64px"><span class="mk">“</span>For, sad to say, the poor fellow has incurable emotional problems. At times he feels euphoric and can see only the favorable factors affecting the business.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1987</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_ledger(),
         html='<div class="body">Before reacting to a price, write down what changed in the business. <em>If the list is short, the price is news about people, not the company.</em></div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:64px">The $954 billion day or the slide that erased it: <em>which was the bigger overreaction?</em></div>'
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
