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




def circ(cx, cy, r, o=.6, w=1.2, fill=0, dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{G}" fill-opacity="{fill}" stroke="{G}" '
            f'stroke-opacity="{o}" stroke-width="{w}"{da}/>')


def rack(x, y, w, h, o=.7, lit=True, dash=None):
    out = [rect(x, y, w, h, o=o, sw=1.4, dash=dash)]
    n = 9
    for i in range(1, n):
        yy = y + i * h / n
        out.append(ln(x + 8, yy, x + w - 8, yy, o=o * .45, w=1, dash=dash))
        if lit:
            out.append(circ(x + w - 16, yy - h / n / 2, 2.6, o=0, fill=.9))
    return "".join(out)


def art_hook():
    """Hook: a long row of identical server racks, every one lit, each a perfectly sensible decision."""
    o = [ln(40, 410, 860, 410, o=.5, w=1)]
    for i in range(8):
        x = 70 + i * 98
        o.append(rack(x, 110, 74, 300, o=.75))
    o.append(label(450, 450, "EACH ONE RATIONAL", size=14, ls=5))
    return "".join(o)


def art_pause():
    """What's happening: a tower crane holding still over a half-built rack frame, a pause mark beside it."""
    o = [ln(60, 430, 840, 430, o=.5, w=1)]
    mx = 250
    o.append(ln(mx - 14, 430, mx - 14, 70, o=.8, w=1.6))
    o.append(ln(mx + 14, 430, mx + 14, 70, o=.8, w=1.6))
    for k in range(12):
        y1 = 430 - k * 30
        o.append(ln(mx - 14, y1, mx + 14, y1 - 30, o=.45, w=1))
    o.append(ln(120, 70, 700, 70, o=.85, w=1.8))
    o.append(ln(120, 90, 700, 90, o=.5, w=1))
    for k in range(20):
        x = 120 + k * 29
        o.append(ln(x, 90, x + 29, 70, o=.35, w=1))
    o.append(ln(mx, 70, mx, 30, o=.8, w=1.6))
    o.append(ln(mx, 30, 120, 70, o=.5, w=1))
    o.append(ln(mx, 30, 700, 70, o=.5, w=1))
    o.append(rect(130, 92, 60, 44, o=.6))
    hx = 560
    o.append(ln(hx, 90, hx, 210, o=.7, w=1))
    o.append(path([(hx, 210), (hx, 226), (hx - 10, 232)], o=.8, w=1.6))
    # half-built frame
    o.append(rack(420, 300, 74, 130, o=.75))
    o.append(rack(510, 300, 74, 130, o=.75))
    o.append(rack(600, 300, 74, 130, o=.35, lit=False, dash="4 6"))
    o.append(rack(690, 300, 74, 130, o=.25, lit=False, dash="4 6"))
    # pause
    o.append(circ(770, 190, 46, o=.8, w=1.6))
    o.append(rect(754, 170, 10, 40, o=0, fill=.9))
    o.append(rect(776, 170, 10, 40, o=0, fill=.9))
    o.append(label(770, 270, "RAMP-DOWN", size=13, ls=4))
    return "".join(o)


def art_crowd():
    """Crowd: a confident climbing line that rolls over, with a question mark where the money should be."""
    o = [ln(80, 400, 820, 400, o=.5, w=1), ln(80, 60, 80, 400, o=.3, w=1)]
    pts = []
    for i in range(0, 61):
        t = i / 60
        x = 80 + t * 560
        y = 380 - 290 * (t ** 1.8)
        pts.append((x, y))
    o.append(path(pts, o=.95, w=2.4))
    x0, y0 = pts[-1]
    o.append(path([(x0, y0), (668, 96), (700, 150), (730, 132), (770, 230)], o=.95, w=2.4))
    o.append(circ(x0, y0, 5, o=0, fill=1))
    o.append(label(340, 200, "“BUILD EVERYTHING”", size=14, ls=4))
    o.append(label(780, 300, "?", size=72, fill=G, family="Pagella", ls=0, style="italic"))
    o.append(label(780, 340, "WHO FUNDS IT", size=13, ls=4))
    return "".join(o)


def art_fiber():
    """History: a bundle of fibre strands drawn across the frame, almost all dark, one lit."""
    o = []
    n = 15
    for i in range(n):
        y = 120 + i * 18
        lit = i == 7
        d = f"M60,{y} C300,{y - 70 + i * 4} 560,{y + 90 - i * 6} 840,{y}"
        o.append(f'<path d="{d}" fill="none" stroke="{G}" stroke-opacity="{1 if lit else .22}" '
                 f'stroke-width="{2.6 if lit else 1.2}"' + ('' if lit else ' stroke-dasharray="3 7"') + ' stroke-linecap="round"/>')
    o.append(circ(60, 246, 6, o=0, fill=1))
    o.append(circ(840, 246, 6, o=.9, w=1.4))
    o.append(label(450, 440, "1999 – 2001 · LAID FAST, LIT SLOWLY", size=14, ls=5))
    return "".join(o)


def art_cycle():
    """Principle: the capital cycle as a closed loop of four stations."""
    o = []
    cx, cy, r = 450, 230, 160
    o.append(circ(cx, cy, r, o=.5, w=1.4))
    names = ["SCARCITY", "BUILD", "GLUT", "BUST"]
    for k, nm in enumerate(names):
        a = math.radians(-90 + k * 90)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        o.append(circ(x, y, 7, o=.9, w=1.4, fill=1 if nm == "GLUT" else .0))
        lx = x + (0 if k in (0, 2) else (95 if k == 1 else -95))
        ly = y + (-24 if k == 0 else (40 if k == 2 else 5))
        o.append(label(lx, ly, nm, size=15, ls=5, fill=G if nm == "GLUT" else MUTE))
        # arrowhead midway to next station (clockwise)
        am = math.radians(-90 + k * 90 + 45)
        ax, ay = cx + r * math.cos(am), cy + r * math.sin(am)
        tx, ty = -math.sin(am), math.cos(am)
        nx, ny = math.cos(am), math.sin(am)
        p1 = (ax - 14 * tx + 8 * nx, ay - 14 * ty + 8 * ny)
        p2 = (ax - 14 * tx - 8 * nx, ay - 14 * ty - 8 * ny)
        o.append(path([p1, (ax, ay), p2], o=.9, w=1.8))
    o.append(label(cx, cy + 8, "CAPITAL", size=13, ls=5))
    o.append(label(cx, cy + 30, "CYCLE", size=13, ls=5))
    return "".join(o)


def art_scale():
    """Investor's move: a balance weighing the return on the capacity against the debt that built it."""
    o = []
    cx = 450
    o.append(path([(cx - 60, 420), (cx, 410), (cx + 60, 420)], o=.8, w=1.6))
    o.append(ln(cx, 410, cx, 120, o=.85, w=1.8))
    o.append(circ(cx, 112, 7, o=.9, w=1.4))
    tilt = 22
    lx, ly, rx, ry = cx - 260, 120 - tilt, cx + 260, 120 + tilt
    o.append(ln(lx, ly, rx, ry, o=.9, w=1.8))
    for (px, py, nm) in ((lx, ly, "RETURN ON SUPPLY"), (rx, ry, "DEBT TO BUILD IT")):
        o.append(ln(px, py, px - 70, py + 130, o=.5, w=1))
        o.append(ln(px, py, px + 70, py + 130, o=.5, w=1))
        o.append(f'<path d="M{px-90},{py+130} Q{px},{py+180} {px+90},{py+130}" fill="none" stroke="{G}" stroke-opacity=".85" stroke-width="1.6"/>')
        o.append(ln(px - 90, py + 130, px + 90, py + 130, o=.85, w=1.6))
        o.append(label(px, py + 215, nm, size=14, ls=4))
    return "".join(o)


def art_close():
    """Closing: one lit strand running into a small seedling — the part that compounds."""
    o = [ln(80, 380, 820, 380, o=.4, w=1)]
    for i, y in enumerate((300, 318, 336)):
        lit = i == 1
        o.append(f'<path d="M80,{y} C260,{y-60} 380,{y+60} 520,{y}" fill="none" stroke="{G}" '
                 f'stroke-opacity="{.95 if lit else .22}" stroke-width="{2.4 if lit else 1.2}"'
                 + ('' if lit else ' stroke-dasharray="3 7"') + ' stroke-linecap="round"/>')
    import sys
    sys.path.insert(0, str(HERE.parents[2] / "studio" / "art"))
    import oak
    t = []
    oak.tree(t, 7, 670, 380, 1.3, 7, alpha=.85)
    o.extend(t)
    return "".join(o)


TOTAL = 8
SRC = "Proactive · TIKR · Benzinga · Parameter, Dec 10"
SLIDES = [
    dict(kind="hook", eyebrow="The AI Buildout · This Week", art=art_hook(),
         html='<div class="big" style="font-size:90px">Every AI data center makes sense.<br><em>That’s the problem.</em></div>'),
    dict(kind="body", eyebrow="What’s Happening", art=art_pause(),
         html='<div class="body">Nscale began a <em>“managed ramp-down”</em> at its West Virginia AI campus to sort out financing. Caterpillar, its generator supplier, fell about 6%.</div>'
              f'<div class="small">{SRC}</div>'),
    dict(kind="body", eyebrow="What the Crowd Feels", art=art_crowd(),
         html='<div class="body">Wall Street went from <em>“build everything”</em> to <em>“who’s paying for this?”</em> AI cloud stocks slid, a day after the Fed raised rates again.</div>'),
    dict(kind="body", eyebrow="What History Says", art=art_fiber(),
         html='<div class="body">1999: telecoms borrowed heavily to lay fiber for an internet that really did arrive. Much of the glass sat dark. <em>Many builders went bust anyway.</em></div>'),
    dict(kind="body", eyebrow="The Principle", art=art_cycle(),
         html='<div class="body">Capital cycles. When everyone builds at once, each plan looks rational and the total doesn’t. <em>Returns get competed away, and the weakest balance sheet finds out first.</em></div>'),
    dict(kind="quote", eyebrow="On Building Together", art="",
         html='<div class="big" style="font-size:64px"><span class="mk">“</span>Viewed individually, each company’s capital investment decision appeared cost-effective and rational; viewed collectively, the decisions neutralized each other and were irrational.<span class="mk">”</span></div>'
              '<div class="byline"><div class="rule"></div><div class="name">WARREN BUFFETT</div><div class="src">Berkshire Hathaway shareholder letter, 1985</div></div>'),
    dict(kind="body", eyebrow="The Investor’s Move", art=art_scale(),
         html='<div class="body">Stop asking whether the demand is real. Ask <em>who earns a return on the supply</em>, and who borrowed to build it.</div>'),
    dict(kind="closing", eyebrow="Your Turn", art=art_close(),
         html='<div class="big" style="font-size:64px">Is AI the internet, or the fiber?</div>'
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
