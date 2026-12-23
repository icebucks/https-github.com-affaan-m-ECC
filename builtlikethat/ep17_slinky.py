"""Wait, That's Why?! #17 – The Slinky started with a spring falling off a shelf (Richard James, 1943).   python3 ep17_slinky.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep17_lines import LINES
from voice import narrate

NAME = "BLT17_Slinky"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep17")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep17")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

RJ = Guy(hair="side", hcol=(70, 52, 40), suit=(96, 104, 120), tie=(150, 50, 50), seed=201)
BETTY = Guy(hair="long", hcol=(120, 72, 40), suit=(70, 130, 120), dress=True, collar=False, seed=203)
CROWD = [Guy(hair="flat", hcol=(60, 50, 44), suit=(150, 96, 60), tie=(240, 200, 80), seed=205),
         Guy(hair="long", hcol=(176, 96, 52), suit=(226, 112, 150), dress=True, collar=False, seed=207),
         Guy(hair="side", hcol=(52, 40, 34), suit=(238, 176, 60), tie=None, seed=209),
         Guy(hair="curly", hcol=(48, 38, 34), suit=(110, 170, 230), tie=None, seed=211),
         Guy(hair="cap", hcol=(200, 70, 60), suit=(90, 140, 90), tie=None, seed=213),
         Guy(hair="bald", hcol=(128, 116, 106), suit=(42, 46, 60), mustache=True, tie=(40, 92, 176), seed=215)]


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
PI = math.pi
SH = 0.17                                               # slinky arch height
LAB_STEPS = [(0.42, 1.45, -3.02), (0.85, 1.16, -2.95), (1.22, 1.02, -2.9), (1.55, 0.92, -2.55), (2.0, 0.525, -2.05), (2.45, 0.0, -1.7)]
STAIR_STEPS = [(-0.3, 1.62, -1.1)] + [(k * 0.3 + 0.15, 1.44 - 0.18 * k, -1.1) for k in range(8)] + [(2.75, 0.0, -1.1)]
TOY_STEPS = [(-0.9 + k * 0.3 + 0.15, 0.95 + 0.1 * (5 - k), -1.6) for k in range(5)] + [(0.58, 0.95, -1.45)]
RJ_P = (1.0, -1.8)
BETTY_P = (0.45, -1.55)

HOOKC = (([1.25, 1.6, 0.35], [0.75, 1.1, -1.1], 45), ([1.55, 1.35, 0.3], [1.15, 0.8, -1.1], 45))
LABW = (([0.9, 1.6, 2.3], [0.9, 1.05, -2.6], 50), ([0.8, 1.55, 2.0], [0.9, 1.05, -2.6], 50))
INSC = (([1.95, 1.25, -1.9], [1.85, 1.08, -2.85], 40), ([1.92, 1.22, -2.0], [1.85, 1.08, -2.85], 40))
SHELFC = (([0.75, 1.62, -1.85], [0.6, 1.3, -3.0], 45), ([0.7, 1.58, -1.95], [0.65, 1.25, -3.0], 45))
FOLLOWC = (([1.0, 1.55, -0.6], [0.8, 1.15, -2.9], 52), ([1.9, 1.1, -0.2], [2.0, 0.45, -2.0], 52))
WATCHC = (([2.0, 1.45, 1.7], [1.9, 0.7, -1.6], 48), ([1.95, 1.4, 1.45], [1.9, 0.7, -1.6], 48))
TESTC = (([0.8, 1.65, -0.9], [0.8, 0.98, -2.55], 42), ([0.78, 1.6, -1.05], [0.8, 0.98, -2.55], 42))
STOREW = (([0.0, 1.55, 2.6], [0.0, 1.05, -1.8], 52), ([0.0, 1.5, 2.3], [0.0, 1.05, -1.8], 52))
DEMOC = (([0.2, 1.65, 0.6], [0.22, 1.05, -1.6], 50), ([0.28, 1.6, 0.4], [0.28, 1.05, -1.6], 50))
STAIRW = (([0.9, 1.6, 1.7], [0.8, 1.0, -1.1], 52), ([1.1, 1.45, 1.5], [1.0, 0.9, -1.1], 52))


def V3(p): return list(p)


def rest(p): return [V3(p), [p[0], p[1] + SH, p[2]], [p[0], p[1] + SH, p[2]], V3(p)]


def step(p, q, e):
    """slinky going from rest at p to rest at q, e 0..1"""
    up = lambda x: [x[0], x[1] + SH, x[2]]
    if e <= 0: return rest(p)
    if e >= 1: return rest(q)
    if e < 0.5:
        f = ease(e / 0.5)
        b = [lerp(p[0], q[0], f), lerp(p[1], q[1], f) + 0.8 * SH * math.sin(PI * f), lerp(p[2], q[2], f)]
        return [V3(p), up(p), up(b), b]
    f = ease((e - 0.5) / 0.5)
    a = [lerp(p[0], q[0], f), lerp(p[1], q[1], f) + 0.8 * SH * math.sin(PI * f), lerp(p[2], q[2], f)]
    return [a, up(a), up(q), V3(q)]


def walk(steps, t, t0, per=0.75, loop=False):
    u = (t - t0) / per
    if u <= 0: return rest(steps[0])
    n = len(steps) - 1
    if loop: u = u % n
    if u >= n: return rest(steps[-1])
    k = int(u); return step(steps[k], steps[k + 1], u - k)


def shifted(pts, dx=0.0, dz=0.0): return [[x + dx, y, z + dz] for x, y, z in pts]


def rj(c, cam, t, **kw):
    kw.setdefault("expr", "smile"); kw.setdefault("look", (0.3, -0.2))
    return put(RJ, c, cam, kw.pop("x", RJ_P[0]), kw.pop("z", RJ_P[1]), t, **kw)


def card_base(c, lt, W=900, H=900, cy=900):
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.5 * clamp(lt / 0.3)))
    u = back(clamp(lt / 0.3))
    if u <= 0: return False
    c.save(); c.translate(540, cy); c.scale(u, u)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 12, -H / 2 + 14, W, H), 40, 40), P((0, 0, 0), 0.25))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 40, 40)
    c.drawRRect(rr, P((246, 242, 232))); c.drawRRect(rr, P(INK, stroke=6))
    return True


def card_ship(c, lt, t):
    """ship rolls on waves, the spring-mounted gauge inside stays level"""
    if not card_base(c, lt, 900, 760): return
    c.save(); c.clipRect(skia.Rect.MakeXYWH(-450, -380, 900, 760))
    roll = 0.22 * math.sin(t * 2.4)
    c.save(); c.translate(0, 60); c.rotate(math.degrees(roll))
    hull = poly([(-330, -40), (330, -40), (260, 90), (-260, 90)]); c.drawPath(hull, P((90, 100, 120))); c.drawPath(hull, P(INK, stroke=6))
    c.drawRect(skia.Rect.MakeLTRB(-120, -150, 140, -40), P((200, 205, 214))); c.drawRect(skia.Rect.MakeLTRB(-120, -150, 140, -40), P(INK, stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(-20, -230, 20, -150), P((90, 100, 120))); c.drawRect(skia.Rect.MakeLTRB(-20, -230, 20, -150), P(INK, stroke=5))
    # gauge on springs: counter-rotated so it stays level
    c.save(); c.translate(10, -95); c.rotate(-math.degrees(roll) * 0.85)
    for x in (-40, 40):
        pth = skia.Path(); pth.moveTo(x, 40)
        for k in range(1, 9): pth.lineTo(x + (10 if k % 2 else -10), 40 - k * 5)
        c.drawPath(pth, P((120, 124, 132), stroke=4))
    c.drawCircle(0, -20, 28, P((246, 242, 232))); c.drawCircle(0, -20, 28, P(INK, stroke=5)); c.drawLine(0, -20, 0, -42, P((220, 50, 40), stroke=5))
    c.restore(); c.restore()
    pth = skia.Path(); pth.moveTo(-460, 380)
    for i in range(0, 47): x = -460 + i * 20; pth.lineTo(x, 150 + 18 * math.sin(x / 50 + t * 4))
    pth.lineTo(460, 380); pth.close(); c.drawPath(pth, P((70, 130, 200), 0.9))
    c.restore()
    text(c, "KEEP IT STEADY", 0, -300, F_CAP, 50, (60, 100, 170))
    c.restore()


def card_dict(c, lt, t, word=False):
    if not card_base(c, lt, 900, 800): return
    c.drawRect(skia.Rect.MakeLTRB(-6, -360, 6, 360), P((180, 170, 150)))
    flip = (t * 6) % 1 if not word else 0.0
    if not word:
        c.save(); c.scale(1 - 2 * flip if flip < 0.5 else -(1 - 2 * (1 - flip)) * -1, 1)
        c.drawRect(skia.Rect.MakeLTRB(0, -340, 420, 340), P((252, 248, 238)))
        c.restore()
    for side in (-1, 1):
        for i in range(10):
            y = -300 + i * 62; w = 300 if (i + side) % 3 else 220
            if word and side == 1 and 2 <= i <= 6: continue
            c.drawRect(skia.Rect.MakeXYWH(-410 if side < 0 else 50, y, w, 14), P((190, 186, 178)))
    if word:
        k = back(clamp((t - wt(8, 1)) / 0.3))
        c.save(); c.translate(230, -110); c.scale(k, k)
        text(c, "slinky", 0, 0, F_CAP, 92, INK)
        text(c, "(adj.)", 0, 60, F_CAP, 38, (120, 120, 130))
        c.restore()
        if t > wt(8, 5) - 0.1:
            a = clamp((t - wt(8, 5) + 0.1) / 0.3)
            text(c, "SLEEK AND", 230, 70, F_CAP, 50, (60, 100, 170), a); text(c, "GRACEFUL", 230, 130, F_CAP, 50, (60, 100, 170), a)
    text(c, "DICTIONARY", 0, -335, F_CAP, 40, (60, 100, 170))
    c.restore()


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    if t > wt(0, 6) - 0.05: pop_text(c, "A FALLEN SPRING", 540, 1220, t - wt(0, 6) + 0.05, 100, YELLOW, 0.0, -0.05)


def d_lab(c, lt, d, t, cam):
    rj(c, cam, t, look=(-0.2, -0.1), arms=(30, 20, 120, 60))
    if t > wt(1, 0) - 0.1: chip_in(c, "1943", 560, t - wt(1, 0) + 0.1, 64)
    if t > wt(1, 1) - 0.1: chip_in(c, "RICHARD JAMES", 650, t - wt(1, 1) + 0.1, 56)
    if t > wt(1, 6) - 0.1: chip_in(c, "NAVY ENGINEER", 740, t - wt(1, 6) + 0.1, 54, bg=(31, 58, 104))


def d_ship(c, lt, d, t, cam):
    card_ship(c, lt, t)
    if t > wt(2, 13) - 0.05: pop_text(c, "ROUGH SEAS", 540, 1430, t - wt(2, 13) + 0.05, 100, (255, 110, 90), 0.0, -0.05)


def d_shelf(c, lt, d, t, cam):
    if t > wt(3, 4) - 0.05: pop_text(c, "OOPS", 540, 560, t - wt(3, 4) + 0.05, 130, (255, 110, 90), 0.0, -0.06)


def d_follow(c, lt, d, t, cam):
    if t > wt(4, 6) - 0.05: pop_text(c, "IT WALKS!", 540, 560, t - wt(4, 6) + 0.05, 130, YELLOW, 0.0, -0.05)
    if t > wt(4, 7) - 0.1: chip_in(c, "STEP BY STEP", 680, t - wt(4, 7) + 0.1, 56)


def d_watch(c, lt, d, t, cam):
    j = rj(c, cam, t, x=1.75, z=-1.4, expr="grin" if t > wt(5, 5) else "smile", look=(-0.6, 0.7), arms=(140, 80, 20, 20))
    if t > wt(5, 4) - 0.1:
        u = back(clamp((t - wt(5, 4) + 0.1) / 0.3))
        c.save(); c.translate(540, 330); c.scale(u, u)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-330, -80, 330, 80), 60, 60), P(WHITE)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-330, -80, 330, 80), 60, 60), P(INK, stroke=6))
        for i, r_ in enumerate((22, 14, 9)): c.drawCircle(120 + i * 40, 110 + i * 40, r_, P(WHITE)); c.drawCircle(120 + i * 40, 110 + i * 40, r_, P(INK, stroke=5))
        text(c, "KIDS WOULD", 0, -10, F_CAP, 56, INK); text(c, "LOVE THIS!", 0, 55, F_CAP, 56, (220, 60, 120))
        c.restore()


def d_tests(c, lt, d, t, cam):
    for i, (w, ok) in enumerate(((2, False), (4, False), (8, True))):
        if t > wt(6, w) - 0.1:
            u = back(clamp((t - wt(6, w) + 0.1) / 0.25)); x = 300 + i * 240
            (icon_check if ok else icon_x)(c, x, 600, 60 * u)
    if t > wt(6, 8) - 0.05: pop_text(c, "PERFECT", 540, 1220, t - wt(6, 8) + 0.05, 120, (140, 255, 170), 0.0, -0.05)


def d_betty(c, lt, d, t, cam):
    rj(c, cam, t, x=1.35, z=-1.7, look=(-0.6, 0), arms=(20, 20, 20, 20))
    put(BETTY, c, cam, BETTY_P[0], BETTY_P[1], t, expr="smile", look=(0.6, 0), arms=(60, 90, 60, 90), talk=0.0)
    if t > wt(7, 2) - 0.1: chip_in(c, "BETTY JAMES", 560, t - wt(7, 2) + 0.1, 56, bg=(150, 60, 100))
    if t > wt(7, 4) - 0.1: chip_in(c, "NEEDS A NAME", 650, t - wt(7, 4) + 0.1, 54)


def d_dict(c, lt, d, t, cam):
    card_dict(c, lt, t, word=False)


def d_word(c, lt, d, t, cam):
    card_dict(c, 1.0, t, word=True)
    if t > wt(8, 2) - 0.05: pop_text(c, "SLINKY", 540, 430, t - wt(8, 2) + 0.05, 140, YELLOW, 0.0, -0.05)


CROWD_P = [(-0.95, -0.85), (0.95, -0.8), (-0.9, -0.35), (0.9, -0.3), (-1.15, -0.6), (1.15, -0.55)]


def crowd(c, cam, t, k=1.0, cheer=False):
    for i, (x, z) in enumerate(CROWD_P[: max(0, int(round(len(CROWD_P) * k)))]):
        G = CROWD[i % len(CROWD)]
        put(G, c, cam, x, z, t, expr="grin" if cheer else "smile", look=(-0.1 * x, -0.3), arms=(150, 60, 150, 60) if cheer and (int(t * 3 + i) % 2) else (20, 20, 20, 20), shadow=True)


def d_store(c, lt, d, t, cam):
    rj(c, cam, t, x=-1.2, z=-2.1, look=(0.6, 0.2), arms=(100, 30, 20, 20))
    crowd(c, cam, t, seg(t, wt(9, 3), wt(9, 11)))
    if t > wt(9, 2) - 0.1: chip_in(c, "1945", 560, t - wt(9, 2) + 0.1, 64)
    if t > wt(9, 7) - 0.1: chip_in(c, "PHILADELPHIA", 650, t - wt(9, 7) + 0.1, 56)
    if t > wt(9, 10) - 0.05: pop_text(c, "DEMO!", 540, 1220, t - wt(9, 10) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_sold(c, lt, d, t, cam):
    rj(c, cam, t, x=-1.2, z=-2.1, expr="grin", look=(0.6, 0.2), arms=(130, 50, 20, 20))
    n = int(round(400 * (1 - seg(t, wt(10, 7), wt(10, 11) + 0.4))))
    if t > wt(10, 2) - 0.1: chip_in(c, f"{n} LEFT", 560, t - wt(10, 2) + 0.1, 64, bg=(31, 58, 104))
    if t > wt(10, 4) - 0.1: chip_in(c, "$1 EACH", 650, t - wt(10, 4) + 0.1, 56, bg=(40, 110, 60))
    if t > wt(10, 10) - 0.1: chip_in(c, "90 MINUTES", 740, t - wt(10, 10) + 0.1, 56, bg=(170, 60, 50))
    if t > wt(10, 11) + 0.3: pop_text(c, "SOLD OUT", 540, 1220, t - wt(10, 11) - 0.3, 130, (255, 110, 90), 0.0, -0.05)


def d_stairs(c, lt, d, t, cam):
    if t > wt(11, 2) - 0.05: pop_text(c, "HUNDREDS OF", 540, 520, t - wt(11, 2) + 0.05, 100, YELLOW, 0.0, -0.04)
    if t > wt(11, 4) - 0.05: pop_text(c, "MILLIONS", 540, 640, t - wt(11, 4) + 0.05, 130, YELLOW, 0.0, -0.04)


def d_end(c, lt, d, t, cam):
    if t > wt(12, 2) - 0.05: pop_text(c, "ONE FALLEN SPRING", 540, 560, t - wt(12, 2) + 0.05, 96, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
T_FALL = wt(3, 4)
T_FALL2 = wt(12, 4)
SHOTS = [
    S(0.0, "stairs", HOOKC, L(sl=lambda t: walk(STAIR_STEPS, t, -1.5, 0.62)), d_hook),
    S(wt(1, 0) - 0.05, "springlab", LABW, L(year=1943, sl=rest(LAB_STEPS[0])), d_lab),
    S(wt(2, 0) - 0.05, "springlab", INSC, L(year=1943, sl=rest(LAB_STEPS[0]), rock=lambda t: 0.06 * math.sin(t * 3)), d_ship),
    S(wt(3, 0) - 0.05, "springlab", SHELFC, L(year=1943, sl=lambda t: walk(LAB_STEPS, t, T_FALL, 0.7)), d_shelf),
    S(wt(4, 0) - 0.05, "springlab", FOLLOWC, L(year=1943, sl=lambda t: walk(LAB_STEPS, t, T_FALL, 0.7)), d_follow),
    S(wt(5, 0) - 0.05, "springlab", WATCHC, L(year=1943, sl=rest(LAB_STEPS[-1])), d_watch),
    S(wt(6, 0) - 0.05, "springlab", TESTC, L(year=1943, sl=rest(LAB_STEPS[-1]), coils=lambda t: seg(t, wt(6, 1), wt(6, 8))), d_tests),
    S(wt(7, 0) - 0.05, "springlab", LABW, L(year=1944, sl=rest(LAB_STEPS[-1]), coils=1.0), d_betty),
    S(wt(7, 8) - 0.05, "springlab", LABW, L(year=1944, sl=rest(LAB_STEPS[-1]), coils=1.0), d_dict),
    S(wt(8, 0) - 0.05, "springlab", LABW, L(year=1944, sl=rest(LAB_STEPS[-1]), coils=1.0), d_word),
    S(wt(9, 0) - 0.05, "toystore", STOREW, L(sl=lambda t: walk(TOY_STEPS, t, wt(9, 3), 0.6, loop=True), stock=1.0), d_store),
    S(wt(10, 0) - 0.05, "toystore", DEMOC, L(sl=lambda t: walk(TOY_STEPS, t, wt(10, 0), 0.55, loop=True),
                                            stock=lambda t: 1 - seg(t, wt(10, 7), wt(10, 11) + 0.4)), d_sold),
    S(wt(11, 0) - 0.05, "stairs", STAIRW, L(sl=lambda t: walk(STAIR_STEPS, t, wt(11, 0) - 0.3, 0.6),
                                           sl2=lambda t: walk(shifted(STAIR_STEPS, 0, 0.28), t, wt(11, 0) + 0.9, 0.6),
                                           sl3=lambda t: walk(shifted(STAIR_STEPS, 0, -0.28), t, wt(11, 0) + 2.0, 0.6)), d_stairs),
    S(wt(12, 0) - 0.05, "springlab", SHELFC, L(year=1943, sl=lambda t: walk(LAB_STEPS, t, T_FALL2, 0.7)), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("IT STARTED", "BY ACCIDENT")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=47)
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
    sfx(wt(0, 6), "pop-medium-in", -10)
    for k in range(3): sfx(wt(1, 0) + 0.0 + k * 0.0, "pop-small-in", -12) if k == 0 else None
    sfx(wt(2, 13), "cinematic-slam-big", -16)
    sfx(T_FALL, "pop-medium-in", -10)
    for k in range(5): sfx(T_FALL + 0.35 + k * 0.7, "pop-small-in", -14)
    sfx(wt(4, 6), "tone-ding-high", -12)
    sfx(wt(5, 7), "shimmer-medium-bright", -12)
    sfx(wt(6, 8), "tone-ding-high", -12)
    sfx(wt(8, 2), "pop-medium-in", -10)
    sfx(wt(9, 10), "pop-medium-in", -12)
    sfx(wt(10, 11) + 0.3, "cinematic-slam-big", -14)
    sfx(wt(11, 4), "shimmer-medium-bright", -12)
    sfx(T_FALL2, "pop-medium-in", -12)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        if len(sys.argv) > 2: ts = [float(x) for x in sys.argv[2:]]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep17_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep17.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
