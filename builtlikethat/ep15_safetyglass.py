"""Wait, That's Why?! #15 – Safety glass started with a dropped flask (Bénédictus, 1903).   python3 ep15_safetyglass.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep15_lines import LINES
from voice import narrate

NAME = "BLT15_SafetyGlass"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep15")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep15")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

BEN = Guy(hair="side", hcol=(46, 36, 30), suit=(236, 234, 226), shirt=WHITE, tie=(40, 40, 50), mustache=True, pants=(70, 66, 60), seed=181)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, h=1.75, y=0.0, hop=0.0, **kw):
    sx, sy, s = place(cam, x, z, y=y, height=h)
    j = G.draw(c, sx, sy - hop * s, s, t, **kw); j["s"] = s; j["feet"] = (sx, sy)
    return j


def pop_text(c, s, x, y, lt, size=80, col=YELLOW, delay=0.0, rot=0):
    u = back(clamp((lt - delay) / 0.25))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    text(c, s, 0, 0, F_CAP, size, col, 1, stroke=size * 0.16, scol=(10, 10, 14)); c.restore()


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


def close(x, z, dist=3.0, side=0.25, h=1.3, fov=40, push=0.35, drift=0.12):
    return ([x + side, h + 0.12, z + dist], [x, h, z], fov), ([x + side - drift, h + 0.1, z + dist - push], [x, h, z], fov)


def L(**kw): return lambda lt, d, t: dict(dict(t=t), **{k: (v(t) if callable(v) else v) for k, v in kw.items()})




def chip_in(c, s, y, lt, size=56, delay=0.0, x=540, bg=(30, 30, 40)):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, x, y, size * u, bg=bg)


def ring(c, cam, p, lt, r=0.09, col=YELLOW, a=1.0):
    sx, sy, ppm = cam.project(p)
    u = back(clamp(lt / 0.25))
    if u > 0: c.drawCircle(sx, sy, ppm * r * u * (1 + 0.06 * math.sin(lt * 8)), P(col, 0.95 * a, stroke=9))


def arrow_lbl(c, cam, p, s, lt, col=WHITE, side=1, size=52, dy=0):
    sx, sy, ppm = cam.project(p); sy += dy
    u = back(clamp(lt / 0.25))
    if u <= 0: return
    w = skia.Font(F_CAP, size).measureText(s)
    x1 = sx + side * 120
    c.drawLine(sx + side * 14, sy, x1, sy, P(col, stroke=7)); c.drawCircle(sx, sy, 10, P(col))
    c.save(); c.translate(x1 + side * (16 + w / 2), sy); c.scale(u, u)
    text(c, s, 0, size * 0.35, F_CAP, size, col, 1, stroke=size * 0.18, scol=(10, 10, 14)); c.restore()


def dots_field(c, x0, x1, y0, y1, n, t, seed, col, a=1.0, r=7, speed=30):
    R = random.Random(seed)
    for i in range(n):
        bx, by, ph = R.random(), R.random(), R.random() * 6.28
        x = x0 + (x1 - x0) * ((bx + 0.02 * math.sin(t * 2 + ph)) % 1)
        y = y0 + (y1 - y0) * ((by + t * speed / max(1, y1 - y0) * 0.1 + 0.03 * math.cos(t * 1.7 + ph)) % 1)
        c.drawCircle(x, y, r, P(col, a))



# ------------------------------------------------------------------ layout
BEN_P = (-0.4, -1.75)                                    # Bénédictus in front of the bench, left of the flask
FL_BENCH = (0.85, 1.1, -2.2)
FL_FLOOR = (1.0, 0.13, -1.7)
IMP = (0.28, 1.42, -0.965)                               # windshield impact point
LENS = (0.45, 1.22, -2.36)
LABW = (([0.35, 1.6, 2.4], [0.25, 1.05, -2.1], 50), ([0.25, 1.55, 2.0], [0.25, 1.05, -2.1], 50))
FLASKC = (([0.9, 1.3, -1.05], [0.85, 1.1, -2.2], 40), ([0.88, 1.28, -1.2], [0.85, 1.1, -2.2], 40))
FLOORC = (([1.0, 0.5, -0.95], [1.0, 0.16, -1.7], 40), ([0.97, 0.45, -1.1], [1.0, 0.15, -1.7], 40))
FLOORC2 = (([1.55, 0.6, -0.95], [1.0, 0.15, -1.7], 40), ([1.48, 0.56, -1.05], [1.0, 0.15, -1.7], 40))
HELDC = (([0.0, 1.38, -0.95], [0.0, 1.35, -1.6], 40), ([0.0, 1.37, -1.05], [0.0, 1.35, -1.6], 40))
BOTC = (([0.2, 1.3, -1.7], [0.2, 1.12, -2.5], 40), ([0.19, 1.28, -1.82], [0.2, 1.12, -2.5], 40))
MASKC = (([0.5, 1.35, -1.25], [0.45, 1.2, -2.45], 40), ([0.48, 1.33, -1.4], [0.45, 1.2, -2.45], 40))
LAMC = (([1.0, 1.5, -1.0], [0.35, 1.2, -2.4], 40), ([0.92, 1.48, -1.15], [0.35, 1.2, -2.4], 40))
BENC = close(*BEN_P, dist=3.0, side=0.35, h=1.45)
DRIVER = (([-0.35, 1.32, 0.6], [0.0, 1.38, -1.5], 55), ([-0.32, 1.32, 0.45], [0.0, 1.38, -1.5], 55))
WCLOSE = (([0.1, 1.4, 0.35], [0.22, 1.42, -0.965], 50), ([0.12, 1.4, 0.2], [0.22, 1.42, -0.965], 50))
FALL0 = wt(1, 12) - 0.1
FALL = lambda t: clamp((t - FALL0) / 0.5) ** 1.0
LAND = FALL0 + 0.5
CRACK = lambda t: clamp((t - LAND) / 0.35)
LAB = lambda **kw: L(**dict(dict(year="1903", fall=FALL, crack=CRACK, film=0, mask=False, lamv=False, lam=1,
                                fpos=lambda t: list(FL_BENCH) if t < FALL0 else None, frot=lambda t: WOB(t)), **kw))
WIND = lambda **kw: L(**dict(dict(web=0, shatter=0, old=False), **kw))
WOB = lambda t: 0.12 * math.sin(t * 22) * clamp((t - wt(1, 8)) / 0.4) if t < FALL0 else 0.0


def ben(c, cam, t, **kw):
    kw.setdefault("expr", "smile"); kw.setdefault("look", (0.7, 0.2)); kw.setdefault("arms", (30, 40, 30, 40))
    return put(BEN, c, cam, *BEN_P, t, **kw)


def card(c, lt, t, ph):
    """2D card: flask cross-section. ph: liquid (t when the coat starts drying), skin (skin label), crack (t), hold (t)"""
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.5 * clamp(lt / 0.3)))
    u = back(clamp(lt / 0.3))
    if u <= 0: return
    c.save(); c.translate(540, 900); c.scale(u, u)
    W, H = 900, 880
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 40, 40)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 12, -H / 2 + 14, W, H), 40, 40), P((0, 0, 0), 0.25))
    c.drawRRect(rr, P((246, 242, 232))); c.drawRRect(rr, P(INK, stroke=6))
    cy, R = 70, 250
    dry = clamp((t - ph.get("dry", 1e9)) / 1.6) if "dry" in ph else 1.0
    thick = lerp(34, 9, dry)
    amber = (240, 170, 60)
    c.drawCircle(0, cy, R - 4 - thick / 2, P(amber, lerp(0.75, 0.95, dry), stroke=thick))
    if "dry" in ph and 0 < dry < 1:
        for i in range(8):
            k = ((t - ph["dry"]) * 0.9 + i / 8) % 1
            a = i * 0.8
            c.drawCircle((R - 60) * math.cos(a) * (1 - 0.5 * k), cy - 40 - 260 * k + (R - 60) * math.sin(a) * 0.3, 8, P((200, 200, 210), 0.7 * (1 - k)))
    c.drawCircle(0, cy, R, P(INK, stroke=10))
    c.drawRect(skia.Rect.MakeLTRB(-46, cy - R - 170, 46, cy - R + 14), P((246, 242, 232)))
    c.drawLine(-46, cy - R - 170, -46, cy - R + 18, P(INK, stroke=10)); c.drawLine(46, cy - R - 170, 46, cy - R + 18, P(INK, stroke=10))
    lab = "LIQUID PLASTIC" if dry < 0.5 else "DRIED SKIN"
    text(c, lab, 0, cy + R + 80, F_CAP, 52, (170, 100, 20))
    if ph.get("crack") and t > ph["crack"]:
        k = clamp((t - ph["crack"]) / 0.3)
        Rr = random.Random(5)
        for i in range(12):
            a = i / 12 * 6.28 + Rr.random() * 0.3; r0 = R * (0.2 + 0.25 * Rr.random())
            c.drawLine(r0 * math.cos(a), cy + r0 * math.sin(a), (r0 + (R - r0) * k) * math.cos(a), cy + (r0 + (R - r0) * k) * math.sin(a), P(INK, stroke=5))
    if ph.get("hold") and t > ph["hold"]:
        k = clamp((t - ph["hold"]) / 0.3); pulse = 0.6 + 0.4 * math.sin(t * 8)
        c.drawCircle(0, cy, R - 4 - thick / 2, P((255, 210, 80), k * pulse, stroke=thick + 14))
        for i in range(8):
            a = i / 8 * 6.28
            x, y = (R + 70) * math.cos(a), cy + (R + 70) * math.sin(a)
            c.drawLine(x, y, x * 0.82, cy + (y - cy) * 0.82, P((40, 140, 70), k, stroke=10))
    c.restore()


def lbl3(c, cam, lt, t, t0):
    """GLASS / PLASTIC / GLASS arrow labels on the sandwich"""
    for i, (s, col, dz) in enumerate((("GLASS", WHITE, -0.03), ("PLASTIC", YELLOW, 0.0), ("GLASS", WHITE, 0.03))):
        k = (i - 1) * 0.02   # layer offset along the pane normal (stand turned ry 1.0)
        if t > t0[i] - 0.1: arrow_lbl(c, cam, (0.35 + 0.054 + k * 0.84, 1.21 + 0.13 - i * 0.13, -2.4 - 0.084 + k * 0.54), s, t - t0[i] + 0.1, col, 1, 56)


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    ring(c, cam, IMP, lt + 0.3, 0.06, YELLOW)
    if t > wt(0, 7) - 0.05: pop_text(c, "DROPPED?!", 540, 1220, t - wt(0, 7) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_1903(c, lt, d, t, cam):
    ben(c, cam, t, look=(0.8, 0.1))
    if t > wt(1, 0) - 0.1: chip_in(c, "PARIS · 1903", 560, t - wt(1, 0) + 0.1, 56)
    if t > wt(1, 2) - 0.1: chip_in(c, "EDOUARD BENEDICTUS", 1180, t - wt(1, 2) + 0.1, 52, bg=(40, 70, 120))


def d_flask(c, lt, d, t, cam):
    if t < FALL0: ring(c, cam, FL_BENCH, lt, 0.17, YELLOW)
    if t > wt(1, 11) - 0.05: pop_text(c, "UH-OH", 540, 1220, t - wt(1, 11) + 0.05, 120, (255, 110, 90), 0.0, -0.05)


def d_floor(c, lt, d, t, cam):
    if t > LAND:
        k = clamp((t - LAND) / 0.25); sx, sy, ppm = cam.project(FL_FLOOR)
        for i in range(10):
            a = i / 10 * 6.28; r = ppm * (0.15 + 0.2 * k)
            c.drawLine(sx + 0.7 * r * math.cos(a), sy + 0.7 * r * math.sin(a), sx + r * math.cos(a), sy + r * math.sin(a), P(WHITE, 1 - k, stroke=6))
        pop_text(c, "CRACK!", 540, 560, t - LAND, 120, (255, 110, 90), 0.0, -0.06)
    if t > wt(2, 9) - 0.05: pop_text(c, "100 PIECES", 540, 1220, t - wt(2, 9) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_but(c, lt, d, t, cam):
    ben(c, cam, t, expr="shock", look=(0.8, 0.9), arms=(60, 80, 60, 80))
    if t > wt(3, 0) - 0.05: pop_text(c, "BUT...", 540, 560, t - wt(3, 0) + 0.05, 110, WHITE, 0.0, -0.05)
    if t > wt(3, 4) - 0.05: pop_text(c, "NOTHING FLIES", 540, 1220, t - wt(3, 4) + 0.05, 100, YELLOW, 0.0, -0.05)


def d_shape(c, lt, d, t, cam):
    ring(c, cam, FL_FLOOR, lt, 0.2, (120, 230, 140))
    if t > wt(3, 10) - 0.05: pop_text(c, "SAME SHAPE", 540, 1220, t - wt(3, 10) + 0.05, 110, (140, 255, 170), 0.0, -0.05)


def d_held(c, lt, d, t, cam):
    if t > wt(4, 0) - 0.1: chip_in(c, "INSIDE...", 560, t - wt(4, 0) + 0.1, 54)
    if t > wt(4, 5) - 0.1: arrow_lbl(c, cam, (0.1, 1.3, -1.6), "THIN FILM", t - wt(4, 5) + 0.1, YELLOW, 1, 60)
    if t > wt(4, 8) - 0.05: pop_text(c, "PLASTIC!", 540, 1220, t - wt(4, 8) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_bottle(c, lt, d, t, cam):
    ben(c, cam, t, look=(0.9, 0.3))
    if t > wt(5, 4) - 0.1: chip_in(c, "CELLULOSE NITRATE", 560, t - wt(5, 4) + 0.1, 54)
    if t > wt(5, 7) - 0.05: pop_text(c, "LIQUID PLASTIC", 540, 1220, t - wt(5, 7) + 0.05, 100, YELLOW, 0.0, -0.05)


def d_card_dry(c, lt, d, t, cam):
    card(c, lt, t, dict(dry=wt(5, 10)))
    if t > wt(5, 16) - 0.05: pop_text(c, "A CLEAR SKIN", 540, 1480, t - wt(5, 16) + 0.05, 100, YELLOW, 0.0, -0.05)


def d_card_hold(c, lt, d, t, cam):
    card(c, lt, t, dict(crack=wt(6, 4) - 0.3, hold=wt(6, 3)))
    if t > wt(6, 4) - 0.05: pop_text(c, "HOLDS EVERY SHARD", 540, 1480, t - wt(6, 4) + 0.05, 88, YELLOW, 0.0, -0.04)


SHATTER7 = lambda t: clamp((t - wt(7, 8)) / 1.5)


def d_old(c, lt, d, t, cam):
    if t > wt(7, 2) - 0.1: chip_in(c, "EARLY CARS: PLAIN GLASS", 560, t - wt(7, 2) + 0.1, 50)
    if t > wt(7, 8) - 0.05: pop_text(c, "CRASH!", 540, 1000, t - wt(7, 8) + 0.05, 130, (255, 110, 90), 0.0, -0.06)
    if t > wt(7, 11) - 0.05: pop_text(c, "GLASS EVERYWHERE", 540, 1220, t - wt(7, 11) + 0.05, 96, YELLOW, 0.0, -0.05)


LAM8 = lambda t: seg(t, wt(8, 3), wt(8, 11))


def d_lam(c, lt, d, t, cam):
    if t > wt(8, 4) - 0.1: chip_in(c, "PLASTIC BETWEEN 2 GLASS SHEETS", 560, t - wt(8, 4) + 0.1, 44)
    if t > wt(8, 11): lbl3(c, cam, lt, t, (wt(8, 11), wt(8, 11) + 0.15, wt(8, 11) + 0.3))


def d_patent(c, lt, d, t, cam):
    ben(c, cam, t, expr="grin", look=(0.2, 0.2), arms=(140, 40, 30, 40))
    if t > wt(8, 13) - 0.1: chip_in(c, "1909", 560, t - wt(8, 13) + 0.1, 70)
    if t > wt(8, 15) - 0.05: pop_text(c, "PATENTED", 540, 1220, t - wt(8, 15) + 0.05, 120, YELLOW, 0.0, -0.08)


def d_mask(c, lt, d, t, cam):
    if t > wt(9, 1) - 0.1: chip_in(c, "WORLD WAR I", 560, t - wt(9, 1) + 0.1, 56)
    if t > wt(9, 7) - 0.1:
        for sd in (-1, 1): ring(c, cam, (LENS[0] + sd * 0.072, LENS[1], LENS[2]), t - wt(9, 7) + 0.1, 0.07, YELLOW)
    if t > wt(9, 9) - 0.05: pop_text(c, "GAS MASK LENSES", 540, 1220, t - wt(9, 9) + 0.05, 96, YELLOW, 0.0, -0.05)


WEB10 = lambda t: clamp((t - wt(10, 3)) / 0.6)


def d_web(c, lt, d, t, cam):
    if t > wt(10, 2) - 0.1: chip_in(c, "WINDSHIELDS", 560, t - wt(10, 2) + 0.1, 56)
    if t > wt(10, 3) - 0.05: pop_text(c, "HIT!", 540, 1000, t - wt(10, 3) + 0.05, 130, (255, 110, 90), 0.0, -0.06)
    if t > wt(10, 11) - 0.05: pop_text(c, "SPIDERWEB", 540, 1220, t - wt(10, 11) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_stays(c, lt, d, t, cam):
    ring(c, cam, IMP, lt, 0.32, (120, 230, 140))
    if t > wt(10, 13) - 0.05: pop_text(c, "STAYS IN ONE PIECE", 540, 1220, t - wt(10, 13) + 0.05, 88, (140, 255, 170), 0.0, -0.04)


def d_recipe(c, lt, d, t, cam):
    lbl3(c, cam, lt, t, (wt(11, 0), wt(11, 1), wt(11, 2)))
    if t > wt(11, 6) - 0.05: pop_text(c, "THE RECIPE", 540, 1220, t - wt(11, 6) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_end(c, lt, d, t, cam):
    ring(c, cam, FL_FLOOR, lt, 0.2, YELLOW)
    if t > wt(12, 6) - 0.05: pop_text(c, "DIDN'T FALL APART", 540, 1220, t - wt(12, 6) + 0.05, 92, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
HELD = LAB(fpos=[0.0, 1.35, -1.6], frot=0.25, crack=1, film=lambda t: clamp((t - wt(4, 4)) / 0.5), bottle=True)
SHOTS = [
    S(0.0, "wind", WCLOSE, WIND(web=1), d_hook),
    S(wt(1, 0) - 0.05, "flasklab", LABW, LAB(), d_1903),
    S(wt(1, 8) - 0.05, "flasklab", FLASKC, LAB(), d_flask),
    S(FALL0 + 0.3, "flasklab", FLOORC, LAB(), d_floor),
    S(wt(3, 0) - 0.05, "flasklab", LABW, LAB(), d_but),
    S(wt(3, 6) - 0.05, "flasklab", FLOORC2, LAB(), d_shape),
    S(wt(4, 0) - 0.05, "flasklab", HELDC, HELD, d_held),
    S(wt(5, 0) - 0.05, "flasklab", BOTC, LAB(), d_bottle),
    S(wt(5, 9) - 0.05, "flasklab", BOTC, LAB(), d_card_dry),
    S(wt(6, 0) - 0.05, "flasklab", FLOORC2, LAB(), d_card_hold),
    S(wt(7, 0) - 0.05, "wind", DRIVER, WIND(old=True, shatter=SHATTER7), d_old),
    S(wt(8, 0) - 0.05, "flasklab", LAMC, LAB(lamv=True, lam=LAM8, bottle=False), d_lam),
    S(wt(8, 12) - 0.05, "flasklab", BENC, LAB(year="1909"), d_patent),
    S(wt(9, 0) - 0.05, "flasklab", MASKC, LAB(year="1915", mask=True, bottle=False), d_mask),
    S(wt(10, 0) - 0.05, "wind", DRIVER, WIND(web=WEB10), d_web),
    S(wt(10, 12) - 0.05, "wind", WCLOSE, WIND(web=1), d_stays),
    S(wt(11, 0) - 0.05, "flasklab", LAMC, LAB(lamv=True, lam=1, bottle=False), d_recipe),
    S(wt(12, 0) - 0.05, "flasklab", FLOORC, LAB(), d_end),
]



CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY DOESN'T IT", "FALL APART?")


def overlay(c, t):
    a = 1 - seg(t, 5.3, 5.6)
    if a > 0:
        u = 1.0 + 0.04 * math.sin(t * 6)
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOKTXT[0], 0, 0, F_CAP, 80, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOKTXT[1], 0, 90, F_CAP, 86, YELLOW, a, stroke=14, scol=(10, 10, 14))
        c.restore()
    if t > TOTAL - 2.4:
        a2 = seg(t, TOTAL - 2.4, TOTAL - 2.1)
        u2 = back(clamp((t - (TOTAL - 2.4)) / 0.3))
        c.save(); c.translate(540, 300); c.scale(u2, u2)
        text(c, "Follow for the next", 0, 0, F_CAP, 54, WHITE, a2, stroke=11, scol=(10, 10, 14))
        text(c, "WAIT, THAT'S WHY?!", 0, 76, F_CAP, 70, YELLOW, a2, stroke=13, scol=(10, 10, 14))
        c.restore()


FRAME = build_frame3d(SHOTS, CHUNKS, TOTAL, FRAMES, overlay)


def soundtrack(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    sys.path.insert(0, os.path.join(HERE, "..", "kanaele", "data"))
    SR = 48000; n = int((TOTAL + 0.5) * SR)
    mix = np.zeros((n, 2))
    v, sr = sf.read(V["wav"], dtype="float32")
    if sr != SR:
        g = np.gcd(SR, sr); v = resample_poly(v, SR // g, sr // g).astype(np.float32)
    v = v[: n]; mix[: len(v), 0] += v * 0.95; mix[: len(v), 1] += v * 0.95
    import music
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=41)
    if music.SR != SR: bed = resample_poly(bed, SR, music.SR, axis=0)
    bed = bed[:n] / max(1e-6, np.abs(bed).max())
    mix[: len(bed)] += bed * 10 ** (-22 / 20)
    sfxd = os.path.join(HERE, "..", "kanaele", "data", "assets", "sfx")
    def sfx(t, name, db):
        x, s2 = sf.read(f"{sfxd}/{name}.flac", dtype="float32")
        if x.ndim == 1: x = np.stack([x, x], 1)
        if s2 != SR: x = resample_poly(x, SR, s2, axis=0)
        i = int(max(0, t) * SR); x = x[: n - i]
        mix[i:i + len(x)] += x * 10 ** (db / 20)
    sfx(0.0, "boom-hit-medium", -9)
    for s_ in SHOTS[1:]: sfx(s_.t0 - 0.1, "whoosh-fast-medium", -26)
    sfx(wt(0, 7), "pop-medium-in", -10)
    sfx(wt(1, 0), "tone-ding-high", -14)
    sfx(wt(1, 11), "riser-2s-soft", -16)
    sfx(LAND, "cinematic-slam-big", -10)
    sfx(wt(2, 9), "pop-medium-in", -12)
    sfx(wt(3, 10), "shimmer-medium-bright", -12)
    sfx(wt(4, 8), "pop-medium-in", -12)
    sfx(wt(5, 7), "pop-small-in", -10)
    sfx(wt(6, 4), "shimmer-medium-bright", -12)
    sfx(wt(7, 8), "cinematic-slam-big", -12)
    sfx(wt(8, 11), "pop-small-in", -10)
    sfx(wt(8, 15), "boom-hit-medium", -14)
    sfx(wt(9, 9), "pop-medium-in", -12)
    sfx(wt(10, 3), "cinematic-slam-big", -14)
    sfx(wt(10, 13), "shimmer-medium-bright", -12)
    sfx(wt(11, 6), "tone-ding-high", -12)
    sfx(wt(12, 6), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        if len(sys.argv) > 2: ts = [float(x) for x in sys.argv[2:]]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep15_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep15.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
