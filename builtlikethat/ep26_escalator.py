"""Wait, That's Why?! #26 – Escalator brushes are not for your shoes.   python3 ep26_escalator.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep26_lines import LINES
from voice import narrate

NAME = "BLT26_Escalator"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep26")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep26")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

MAN = Guy(hair="side", hcol=(66, 44, 34), suit=(226, 74, 66), tie=None, collar=False, pants=(54, 74, 128), seed=411)
LADY = Guy(hair="long", hcol=(150, 84, 44), suit=(90, 170, 160), tie=None, collar=False, pants=(70, 60, 96), seed=413)
KID = Guy(hair="flat", hcol=(196, 140, 70), suit=(255, 190, 60), tie=None, collar=False, pants=(60, 90, 160), seed=415)
GUYB = Guy(hair="curly", hcol=(44, 34, 30), suit=(110, 120, 220), tie=None, collar=False, pants=(50, 54, 70), seed=417)
GENT = Guy(hair="side", hcol=(70, 50, 40), suit=(60, 62, 80), mustache=True, tie=(150, 50, 50), seed=419)
DAME = Guy(hair="long", hcol=(110, 62, 40), suit=(150, 80, 130), tie=None, collar=True, pants=(150, 80, 130), seed=421)
WAIT = Guy(hair="flat", hcol=(40, 34, 32), suit=(40, 42, 52), tie=(240, 240, 240), seed=423)
ENG = Guy(hair="bald", hcol=(90, 70, 56), suit=(84, 120, 150), glasses=True, tie=(226, 180, 74), seed=425)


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



def card_base(c, lt, W=900, H=900, cy=900):
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.5 * clamp(lt / 0.3)))
    u = back(clamp(lt / 0.3))
    if u <= 0: return False
    c.save(); c.translate(540, cy); c.scale(u, u)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 12, -H / 2 + 14, W, H), 40, 40), P((0, 0, 0), 0.25))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 40, 40)
    c.drawRRect(rr, P((246, 242, 232))); c.drawRRect(rr, P(INK, stroke=6))
    return True


# ------------------------------------------------------------------ layout
RED_, GRN, NAVY, GOLD = (255, 100, 80), (120, 220, 120), (38, 56, 104), (255, 214, 110)
MAC = (([-0.85, 1.6, 5.5], [-0.36, 0.9, 0], 40), ([-0.75, 1.5, 4.9], [-0.36, 0.9, 0], 40))
MACN = (([-0.5, 1.5, 4.6], [-0.25, 0.75, 0], 40), ([-0.35, 1.4, 4.0], [-0.2, 0.7, 0], 40))
ESC = (([0.5, 2.0, 6.6], [0.0, 1.75, -1.5], 48), ([0.15, 2.0, 6.0], [0.0, 1.75, -1.5], 48))
ESCN = (([0.35, 2.0, 4.6], [0.1, 1.65, -1.5], 48), ([0.2, 1.95, 4.2], [0.1, 1.65, -1.5], 48))
SIDE_ = (([1.2, 2.3, 3.0], [0.45, 1.1, -1.4], 48), ([1.0, 2.2, 2.6], [0.45, 1.05, -1.4], 48))
SPEED = 0.55                                                              # steps per second


def vv(t): return (t * SPEED) % 1


def on_step(n0, t, mv=True):
    n = n0 - (t * SPEED if mv else 0); return n * 0.22, -n * 0.42 - 0.2


def rider(G, c, cam, x, n0, t, mv=True, h=1.7, **kw):
    y, z = on_step(n0, t, mv); return put(G, c, cam, x, z, t, h=h, y=y, **kw)


def seat(k, t0): return k + math.ceil(t0 * SPEED)                          # integer step that is near step k at time t0


def shoe(c, cam, x, y=0.0, z=0.35, kind="sneaker", col=(226, 74, 66), rot=0.0, pants=(54, 74, 128), sc=1.0, lace=0.0):
    """big shoe seen from the front, sole centre at (x, y, z)"""
    X, Y, s = cam.project((x, y, z)); s *= sc; c.save(); c.translate(X, Y); c.rotate(rot); INKW = 0.022 * s
    if kind != "clog" or True:
        p = skia.Path(); p.moveTo(-0.23 * s, -0.55 * s); p.lineTo(-0.27 * s, -3.6 * s); p.lineTo(0.27 * s, -3.6 * s); p.lineTo(0.23 * s, -0.55 * s); p.close(); pc = pants if kind != "clog" else (246, 205, 170)
        c.drawPath(p, P(pc)); c.drawPath(p, P(INK, stroke=INKW))
        if kind != "clog": r = skia.Rect.MakeLTRB(-0.29 * s, -0.78 * s, 0.29 * s, -0.56 * s); c.drawRoundRect(r, 0.05 * s, 0.05 * s, P(shade(pants, 1.25))); c.drawRoundRect(r, 0.05 * s, 0.05 * s, P(INK, stroke=INKW))
    b = skia.Path(); b.moveTo(-0.46 * s, -0.1 * s); b.cubicTo(-0.5 * s, -0.42 * s, -0.33 * s, -0.66 * s, 0, -0.66 * s); b.cubicTo(0.33 * s, -0.66 * s, 0.5 * s, -0.42 * s, 0.46 * s, -0.1 * s); b.close(); c.drawPath(b, P(col)); c.save(); c.clipPath(b, True)
    c.drawOval(skia.Rect.MakeLTRB(-0.4 * s, -0.62 * s, -0.02 * s, -0.3 * s), P(shade(col, 1.18), 0.7))
    if kind == "clog":
        for i, (hx, hy) in enumerate(((-0.24, -0.36), (-0.08, -0.4), (0.08, -0.4), (0.24, -0.36), (-0.16, -0.25), (0, -0.28), (0.16, -0.25))): c.drawCircle(hx * s, hy * s, 0.042 * s, P(shade(col, 0.5)))
    else:
        t_ = skia.Path(); t_.moveTo(-0.47 * s, -0.08 * s); t_.cubicTo(-0.4 * s, -0.33 * s, 0.4 * s, -0.33 * s, 0.47 * s, -0.08 * s); t_.close(); c.drawPath(t_, P((250, 248, 242))); c.drawPath(t_, P(INK, stroke=INKW * 0.8))
    c.restore(); c.drawPath(b, P(INK, stroke=INKW))
    r = skia.Rect.MakeLTRB(-0.5 * s, -0.13 * s, 0.5 * s, 0.0); c.drawRoundRect(r, 0.06 * s, 0.06 * s, P((250, 248, 242) if kind != "clog" else shade(col, 0.85))); c.drawRoundRect(r, 0.06 * s, 0.06 * s, P(INK, stroke=INKW))
    if kind != "clog":
        for i in range(3): yy = -0.36 * s - i * 0.085 * s; w = (0.16 - 0.02 * i) * s; c.drawLine(-w, yy, w, yy - 0.05 * s, P(INK, stroke=0.06 * s)); c.drawLine(-w, yy, w, yy - 0.05 * s, P(WHITE, stroke=0.035 * s))
        for q in (-1, 1):
            p = skia.Path(); p.moveTo(0, -0.58 * s); p.cubicTo(q * 0.1 * s, -0.74 * s, q * 0.26 * s, -0.66 * s, q * 0.17 * s, -0.56 * s); p.close(); c.drawPath(p, P(INK, stroke=0.055 * s)); c.drawPath(p, P(WHITE, stroke=0.032 * s))
    c.restore(); return X, Y, s


def lace_pull(c, cam, x, u):
    a = cam.project((x + 0.05, 0.52, 0.36)); g = cam.project((0.1, lerp(0.35, -0.02, min(1, u * 2)), 0.7)); m = ((a[0] + g[0]) / 2, min(a[1], g[1]) + lerp(120, -10, u)); p = skia.Path(); p.moveTo(*a[:2]); p.quadTo(*m, g[0], g[1])
    for w, k in ((24, INK), (13, WHITE)): c.drawPath(p, P(k, stroke=w))


def zap(c, x, y, t, col=YELLOW, n=8, r0=60, r1=140):
    r = random.Random(int(t * 12))
    for i in range(n): a = r.random() * 6.28; c.drawLine(x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a), P(INK, stroke=18)); c.drawLine(x + r0 * math.cos(a), y + r0 * math.sin(a), x + r1 * math.cos(a), y + r1 * math.sin(a), P(col, stroke=10))


def arrow(c, x0, y0, x1, y1, col=RED_, u=1.0):
    a = math.atan2(y1 - y0, x1 - x0); X, Y = lerp(x0, x1, u), lerp(y0, y1, u); bx, by = X - 46 * math.cos(a), Y - 46 * math.sin(a)
    for w, k in ((34, INK), (20, col)): c.drawLine(x0, y0, bx, by, P(k, stroke=w))
    p = skia.Path(); p.moveTo(X, Y); [p.lineTo(X - 74 * math.cos(a + q), Y - 74 * math.sin(a + q)) for q in (0.55, -0.55)]; p.close(); c.drawPath(p, P(col)); c.drawPath(p, P(INK, stroke=9))


def hat(c, j, col=(40, 40, 52)):
    x, y = j["feet"]; s = j["s"]; hy = y - 378 * s; r = skia.Rect.MakeLTRB(x - 82 * s, hy - 232 * s, x + 82 * s, hy - 96 * s); c.drawRoundRect(r, 10 * s, 10 * s, P(col)); c.drawRoundRect(r, 10 * s, 10 * s, P(INK, stroke=6 * s)); c.drawRect(skia.Rect.MakeLTRB(x - 82 * s, hy - 128 * s, x + 82 * s, hy - 104 * s), P((170, 60, 50)))
    b = skia.Rect.MakeLTRB(x - 138 * s, hy - 108 * s, x + 138 * s, hy - 86 * s); c.drawRoundRect(b, 11 * s, 11 * s, P(col)); c.drawRoundRect(b, 11 * s, 11 * s, P(INK, stroke=6 * s))


def glasses_tray(c, h, s, n=2):
    x, y = h; y -= 14 * s; r = skia.Rect.MakeLTRB(x - 105 * s, y - 8 * s, x + 105 * s, y + 8 * s); c.drawRoundRect(r, 8 * s, 8 * s, P((214, 220, 230))); c.drawRoundRect(r, 8 * s, 8 * s, P(INK, stroke=5 * s))
    for i in range(n):
        gx = x + (i - (n - 1) / 2) * 92 * s; c.drawLine(gx, y - 8 * s, gx, y - 44 * s, P(INK, stroke=8 * s)); b = skia.Path(); b.moveTo(gx - 24 * s, y - 104 * s); b.cubicTo(gx - 50 * s, y - 60 * s, gx - 26 * s, y - 42 * s, gx, y - 42 * s); b.cubicTo(gx + 26 * s, y - 42 * s, gx + 50 * s, y - 60 * s, gx + 24 * s, y - 104 * s); b.close()
        c.drawPath(b, P((235, 245, 250), 0.9)); c.save(); c.clipPath(b, True); c.drawRect(skia.Rect.MakeLTRB(gx - 50 * s, y - 72 * s, gx + 50 * s, y - 40 * s), P((206, 112, 36))); c.restore(); c.drawPath(b, P(INK, stroke=5 * s))


def phone(c, j):
    x, y = (j["hand_l"][0] + j["hand_r"][0]) / 2, (j["hand_l"][1] + j["hand_r"][1]) / 2; s = j["s"]; r = skia.Rect.MakeLTRB(x - 26 * s, y - 62 * s, x + 26 * s, y + 26 * s); c.drawRoundRect(r, 9 * s, 9 * s, P((40, 44, 58))); c.drawRoundRect(r, 9 * s, 9 * s, P(INK, stroke=5 * s)); c.drawCircle(x, y - 44 * s, 6 * s, P((120, 180, 230)))


# ------------------------------------------------------------------ draws
def rub(t): return 0.5 + 0.5 * math.sin(t * 9.5)


def d_hook(c, lt, d, t, cam):
    x = -0.86 + 0.34 * rub(t); X, Y, s = shoe(c, cam, x, 0.0, rot=-3 + 5 * rub(t)); r = random.Random(4)
    for i in range(7): u = (t * 1.3 + i / 7) % 1; sparkle(c, X + 0.45 * s + 190 * (r.random() - 0.3) * u, Y - 0.3 * s - 260 * u * (0.4 + r.random()), 24 * (1 - u), t) if False else c.drawCircle(X + 0.42 * s + 210 * (r.random() - 0.4) * u, Y - 0.25 * s - 260 * u * (0.3 + r.random()), 11 * (1 - u) + 3, P((170, 140, 104), 1 - u))


def d_proud(c, lt, d, t, cam):
    w = t > wt(0, 12) - 0.05; j = rider(MAN, c, cam, 0.42, seat(3, wt(0, 7)), t, expr="shock" if w else "grin", look=(0.6, 0.9) if w else (0, 0), arms=(20, 20, 20, 20) if not w else (70, 60, 70, 60))
    rider(LADY, c, cam, -0.35, seat(6, wt(0, 7)), t, expr="flat", look=(0.3, 0)) if False else None
    if w: pop_text(c, "A WARNING!", 540, 560, t - wt(0, 12) + 0.05, 132, RED_, 0.0, -4); zap(c, *cam.project((0.86, j["y"] + 0.28, j["z"]))[:2], t) if "y" in j else None


def d_1898(c, lt, d, t, cam):
    n0 = seat(4, wt(1, 0)); j2 = rider(DAME, c, cam, 0.3, n0 + 3, t, expr="worried", look=(-0.4, 0.4), arms=(60, 80, 60, 80)); j = rider(GENT, c, cam, -0.3, n0, t, expr="shock" if t > wt(1, 7) else "smug", look=(0, 0.5), arms=(70, 60, 70, 60) if t > wt(1, 7) else (20, 20, 20, 20)); hat(c, j)
    chip_in(c, "LONDON, 1898", 290, lt, 84, bg=NAVY)
    if t > wt(1, 8) - 0.05: pop_text(c, "MOVING STAIRCASE!", 540, 480, t - wt(1, 8) + 0.05, 92, YELLOW, 0.0, -3)


def d_shaken(c, lt, d, t, cam):
    q = 9 * math.sin(t * 60); j = put(GENT, c, cam, -0.05 + 0.012 * math.sin(t * 55), 0.9, t, h=1.75, expr="shock", look=(0.3 * math.sin(t * 9), 0), arms=(62 + q, 70, 62 - q, 70)); hat(c, j)
    pop_text(c, "SO SHAKEN", 540, 470, t - wt(2, 3) + 0.05, 130, RED_, 0.0, 3 * math.sin(t * 40))


def d_brandy(c, lt, d, t, cam):
    b = t > wt(2, 11) - 0.05; j = put(GENT, c, cam, 0.55, -0.6, t, h=1.7, expr="happy_closed" if b else "worried", look=(-0.7, 0), arms=(64, 104, 20, 20) if b else (30, 60, 30, 60)); hat(c, j)
    w = put(WAIT, c, cam, -0.55, -0.6, t, h=1.75, expr="smile", look=(0.7, 0), arms=(20, 20, 74, 42)); glasses_tray(c, w["hand_r"], w["s"], 1 if b else 2)
    if b: h = j["hand_l"]; s = j["s"]; c.save(); c.translate(h[0], h[1] + 46 * s); glasses_one(c, s); c.restore(); pop_text(c, "BRANDY!", 540, 420, t - wt(2, 11) + 0.05, 150, YELLOW, 0.0, -4)
    else: chip_in(c, "TOP OF THE RIDE", 290, lt, 70, bg=NAVY)


def glasses_one(c, s):
    y = 0; c.drawLine(0, y - 8 * s, 0, y - 44 * s, P(INK, stroke=8 * s)); c.drawLine(-20 * s, y - 8 * s, 20 * s, y - 8 * s, P(INK, stroke=8 * s)); b = skia.Path(); b.moveTo(-24 * s, -104 * s); b.cubicTo(-50 * s, -60 * s, -26 * s, -42 * s, 0, -42 * s); b.cubicTo(26 * s, -42 * s, 50 * s, -60 * s, 24 * s, -104 * s); b.close(); c.drawPath(b, P((235, 245, 250), 0.95)); c.save(); c.clipPath(b, True); c.drawRect(skia.Rect.MakeLTRB(-50 * s, -72 * s, 50 * s, -40 * s), P((206, 112, 36))); c.restore(); c.drawPath(b, P(INK, stroke=5 * s))


def d_used(c, lt, d, t, cam):
    n0 = seat(3, wt(3, 0))
    for G, x, k in ((KID, 0.35, 8), (LADY, -0.38, 4), (MAN, 0.38, 0)): j = rider(G, c, cam, x, n0 + k, t, expr="flat", look=(0, 0.9), arms=(30, 112, 30, 112), h=1.35 if G is KID else 1.7); phone(c, j)
    if t > wt(3, 8) - 0.1:
        y, z = on_step(n0 - 0.2, wt(3, 11)); X, Y, _ = cam.project((0.85, y + 0.12, z + 0.1)); u = back(clamp((t - wt(3, 8) + 0.1) / 0.3)); c.drawOval(skia.Rect.MakeLTRB(X - 120 * u, Y - 80 * u, X + 120 * u, Y + 80 * u), P(INK, stroke=24)); c.drawOval(skia.Rect.MakeLTRB(X - 120 * u, Y - 80 * u, X + 120 * u, Y + 80 * u), P(RED_, stroke=13))
    if t > wt(3, 8) - 0.05: pop_text(c, "THIS SPOT", 540, 400, t - wt(3, 8) + 0.05, 130, RED_, 0.0, -3)


def d_moves(c, lt, d, t, cam):
    if t > wt(4, 2) - 0.05 and t < wt(4, 9): pop_text(c, "MOVES", 330, 800, t - wt(4, 2) + 0.05, 110, GRN, 0.0, -3); q = 30 * math.sin(t * 4.2); arrow(c, 330, 880 + q, 330, 1040 + q, GRN)
    if wt(4, 8) - 0.05 < t < wt(4, 9): pop_text(c, "DOESN'T", 800, 560, t - wt(4, 8) + 0.05, 100, RED_, 0.0, 3)
    if t > wt(4, 15) - 0.05:
        X, Y, s = cam.project((0.1, 0.1, 1.0)); arrow(c, X, Y - 430, X, Y - 60 - 20 * abs(math.sin(t * 6)), RED_); pop_text(c, "THE GAP", X - 120, Y - 520, t - wt(4, 15) + 0.05, 140, YELLOW, 0.0, -3)


def d_grab(c, lt, d, t, cam):
    k = 0 if t < wt(5, 6) - 0.06 else 1 if t < wt(5, 7) - 0.06 else 2; names = ("LACES", "CLOGS", "SOFT SHOES"); t0 = (wt(5, 5), wt(5, 6), wt(5, 7))[k]
    u = ease(clamp((t - t0 + 0.05) / 0.3)); q = 0.012 * math.sin(t * 70) * u; x = lerp(-0.82, -0.44, u) + q
    if t < wt(5, 5) - 0.05: u = 0.25 * (0.5 + 0.5 * math.sin(t * 5)); x = -0.75
    X, Y, s = shoe(c, cam, x, 0.0, z=0.5, kind=("sneaker", "clog", "sneaker")[k], col=((226, 74, 66), (82, 190, 110), (120, 130, 235))[k], rot=(0, 9, 12)[k] * u, pants=((54, 74, 128), (0, 0, 0), (70, 70, 84))[k])
    if k == 0: lace_pull(c, cam, x, u)
    else: zap(c, *cam.project((0.08, 0.1, 0.9))[:2], t, RED_, 7, 50, 130)
    if t > wt(5, 3) - 0.05 and t < wt(5, 5) - 0.05: pop_text(c, "IT GRABS!", 540, 420, t - wt(5, 3) + 0.05, 140, RED_, 0.0, -4)
    elif t >= wt(5, 5) - 0.05: pop_text(c, names[k], 540, 420, t - t0 + 0.05, 140, YELLOW, 0.0, (-3, 3, -3)[k])


def d_1979(c, lt, d, t, cam):
    st = t > wt(6, 6) - 0.05; n0 = 2; j2 = rider(LADY, c, cam, -0.42, n0 + 1, t, mv=False, expr="shock" if st else "smile", look=(0.7, 0.5), arms=(20, 20, 70, 60) if st else (20, 20, 20, 20)); q = 8 * math.sin(t * 22) if st else 0
    j = rider(KID, c, cam, 0.5 + (0.02 * math.sin(t * 22) if st else 0), n0, t, mv=False, h=1.3, expr="worried" if st else "smile", look=(0.5, 0.9) if st else (0, 0), arms=(70 + q, 50, 70 - q, 50) if st else (20, 20, 20, 20)); chip_in(c, "ENGLAND, 1979", 290, lt, 84, bg=(150, 84, 40))
    if st: pop_text(c, "STUCK!", 540, 540, t - wt(6, 6) + 0.05, 150, RED_, 0.0, -4); X, Y = j["feet"]; zap(c, X + 90, Y - 10, t, RED_, 7, 36, 92)


def d_fix(c, lt, d, t, cam):
    j = put(ENG, c, cam, 0.0, 1.3, t, h=1.75, expr="worried", look=(0.2 * math.sin(t * 3), -0.6), arms=(20, 20, 62, 128)); pop_text(c, "FIX IT. HOW?", 540, 440, t - wt(6, 15) + 0.3, 120, YELLOW, 0.0, -3)


def d_close(c, lt, d, t, cam):
    no = t > wt(7, 4) - 0.05
    if not no: u = ease(clamp(lt / 0.5)); arrow(c, 180, 1130, 560, 1130, YELLOW, max(0.35, u)); pop_text(c, "CLOSE IT?", 540, 480, lt, 130, YELLOW, 0.0, -3)
    else:
        for z in (0.9, 0.2, -0.6): zap(c, *cam.project((0.2, 0.05, z))[:2], t + z, YELLOW, 6, 20, 120)
        pop_text(c, "SCRRRAPE!", 540, 480, t - wt(7, 4) + 0.05, 136, RED_, 0.0, 3 * math.sin(t * 50))


def d_brist(c, lt, d, t, cam):
    if t > wt(7, 16) - 0.05: pop_text(c, "BRISTLES!", 500, 480, t - wt(7, 16) + 0.05, 150, GRN, 0.0, -4)
    else: pop_text(c, "?", 860, 700, lt, 260, YELLOW, 0.0, 6 * math.sin(t * 6))


def foot_x(t):
    return -1.15 + 0.62 * ease(seg(t, wt(8, 0), wt(8, 4))) + 0.03 * math.sin(t * 30) * (wt(8, 6) < t < wt(8, 9)) - 1.0 * back(seg(t, wt(8, 11), wt(8, 12) + 0.25))


def d_tick(c, lt, d, t, cam):
    x = foot_x(t); X, Y, s = shoe(c, cam, x, 0.05 * math.sin(math.pi * seg(t, wt(8, 11), wt(8, 12) + 0.25)) * 3, rot=5 * seg(t, wt(8, 6), wt(8, 7)) * (1 - seg(t, wt(8, 11), wt(8, 12))) * math.sin(t * 24))
    if wt(8, 7) - 0.05 < t < wt(8, 11): pop_text(c, "TICKLE TICKLE", 500, 470, t - wt(8, 7) + 0.05, 112, (255, 170, 210), 0.0, 3 * math.sin(t * 20))
    if t > wt(8, 11) - 0.02: pop_text(c, "MOVE AWAY!", 500, 470, t - wt(8, 11) + 0.05, 124, GRN, 0.0, -3)


def d_shift(c, lt, d, t, cam):
    rider(MAN, c, cam, lerp(0.45, -0.02, ease(clamp(lt / 0.45))), seat(3, wt(8, 13)), t, expr="flat", look=(0, 0), arms=(20, 20, 20, 20)); pop_text(c, "AUTOPILOT", 540, 560, lt - 0.3, 124, YELLOW, 0.0, -3)


def d_rule(c, lt, d, t, cam):
    for G, x, k in ((LADY, -0.28, 5), (GUYB, 0.25, 1)): rider(G, c, cam, x, seat(3, wt(9, 0)) + k, t, expr="smile", look=(0, 0), arms=(20, 20, 20, 20))
    if t > wt(9, 1) - 0.05: chip_in(c, "SINCE 2005", 290, t - wt(9, 1) + 0.05, 88, bg=NAVY)
    if t > wt(9, 8) - 0.05:
        u = clamp((t - wt(9, 8) + 0.05) / 0.16); z = (1 + 0.9 * (1 - u)) * back(u); c.save(); c.translate(540, 560); c.rotate(-7); c.scale(z, z); q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-400, -92, 800, 172), 20, 20); c.drawRRect(q, P((255, 250, 240), 0.95)); c.drawRRect(q, P((34, 74, 170), stroke=14)); text(c, "REQUIRED IN EU", 0, 36, F_CAP, 92, (34, 74, 170)); c.restore()


def d_close2(c, lt, d, t, cam):
    x = -0.86 + 0.34 * rub(t); shoe(c, cam, x, 0.0, rot=-3 + 5 * rub(t))
    if t > wt(10, 10) - 0.05: pop_text(c, "TOO CLOSE!", 500, 470, t - wt(10, 10) + 0.05, 146, RED_, 0.0, -4)


def d_mid(c, lt, d, t, cam):
    rider(MAN, c, cam, 0.0, seat(3, wt(11, 0)), t, expr="grin", look=(0, 0), arms=(20, 20, 116, 15)); pop_text(c, "MIDDLE = SAFE", 540, 560, t - wt(11, 3) + 0.05, 112, GRN, 0.0, -3)


def d_stop(c, lt, d, t, cam):
    pr = seg(t, wt(11, 11) - 0.02, wt(11, 11) + 0.1); c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((20, 24, 36), 0.45)); cx, cy = 540, 860; r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 360, cy - 360, cx + 360, cy + 360), 46, 46); c.drawRRect(r, P((206, 213, 224))); c.drawRRect(r, P(INK, stroke=13))
    for a in (-1, 1):
        for b in (-1, 1): c.drawCircle(cx + a * 305, cy + b * 305, 20, P((130, 138, 152))); c.drawCircle(cx + a * 305, cy + b * 305, 20, P(INK, stroke=7)); c.drawLine(cx + a * 305 - 11, cy + b * 305 - 8, cx + a * 305 + 11, cy + b * 305 + 8, P(INK, stroke=6))
    c.drawCircle(cx, cy, 262, P((255, 206, 60))); c.drawCircle(cx, cy, 262, P(INK, stroke=12)); k = 34 * (1 - pr); c.drawCircle(cx, cy + 12, 205, P((130, 24, 20))); c.drawCircle(cx, cy + 12, 205, P(INK, stroke=12)); c.drawCircle(cx, cy - k, 205, P((226, 48, 40))); c.drawCircle(cx, cy - k, 205, P(INK, stroke=12)); c.drawArc(skia.Rect.MakeLTRB(cx - 170, cy - k - 170, cx + 170, cy - k + 170), 200, 70, False, P(WHITE, 0.6, stroke=22)); text(c, "STOP", cx, cy - k + 44, F_CAP, 128, WHITE, stroke=12, scol=(110, 16, 14))
    hy = lerp(760, 190, ease(seg(lt, 0.0, 0.35))) + 40 * (1 - pr) + 20 * pr; hx = cx + 60; f = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - 40, cy + hy - 90, hx + 40, cy + hy + 260), 40, 40); h = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - 60, cy + hy + 130, hx + 190, cy + hy + 420), 80, 80); sl = skia.Rect.MakeLTRB(hx - 30, cy + hy + 380, hx + 170, cy + hy + 1200)
    c.drawRect(sl, P((226, 74, 66))); c.drawRect(sl, P(INK, stroke=12)); c.drawRRect(h, P(MAN.skin)); c.drawRRect(h, P(INK, stroke=12)); c.drawRRect(f, P(MAN.skin)); c.drawRRect(f, P(INK, stroke=12)); c.drawRect(skia.Rect.MakeLTRB(hx - 33, cy + hy + 140, hx + 33, cy + hy + 265), P(MAN.skin))
    if pr > 0.5: zap(c, cx, cy, t, YELLOW, 10, 300, 400)


# ------------------------------------------------------------------ shots
def dy_(t): return 0.16 * math.sin(t * 4.2)


SHOTS = [
    S(0.0, "escgap", MAC, L(br=1.0, bend=lambda t: 0.9 * rub(t)), d_hook),
    S(wt(0, 7) - 0.05, "escal", ESCN, L(era="mall", v=vv), d_proud),
    S(wt(1, 0) - 0.05, "escal", ESC, L(era="old", v=vv), d_1898),
    S(wt(2, 0) - 0.05, "escal", ESCN, L(era="old", run=False), d_shaken),
    S(wt(2, 4) - 0.05, "escal", ESCN, L(era="old", run=False), d_brandy),
    S(wt(3, 0) - 0.05, "escal", ESC, L(era="mall", v=vv, br=False), d_used),
    S(wt(4, 0) - 0.05, "escgap", MACN, L(br=0.0, dy=dy_, gap=lambda t: seg(t, wt(4, 15), wt(4, 16)) * (0.6 + 0.4 * math.sin(t * 12))), d_moves),
    S(wt(5, 0) - 0.05, "escgap", MAC, L(br=0.0, gap=lambda t: 0.5 + 0.5 * math.sin(t * 12)), d_grab),
    S(wt(6, 0) - 0.05, "escal", ESCN, L(era="mall", v=0, br=False), d_1979),
    S(wt(6, 11) - 0.05, "escal", ESC, L(era="mall", v=0, br=False), d_fix),
    S(wt(7, 0) - 0.05, "escgap", MACN, L(br=0.0, cl=lambda t: ease(seg(t, wt(7, 0), wt(7, 2))), dy=lambda t: 0.02 * math.sin(t * 55) if t > wt(7, 4) else 0), d_close),
    S(wt(7, 11) - 0.05, "escgap", MAC, L(br=lambda t: back(seg(t, wt(7, 16) - 0.1, wt(7, 16) + 0.25))), d_brist),
    S(wt(8, 0) - 0.05, "escgap", MAC, L(br=1.0, bend=lambda t: clamp((foot_x(t) + 0.86) / 0.34)), d_tick),
    S(wt(8, 13) - 0.05, "escal", ESCN, L(era="mall", v=vv), d_shift),
    S(wt(9, 0) - 0.05, "escal", ESC, L(era="mall", v=vv), d_rule),
    S(wt(10, 0) - 0.05, "escgap", MAC, L(br=1.0, bend=lambda t: 0.9 * rub(t)), d_close2),
    S(wt(11, 0) - 0.05, "escal", ESCN, L(era="mall", v=vv), d_mid),
    S(wt(11, 9) - 0.25, "escal", ESC, L(era="mall", v=vv), d_stop),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("NOT FOR CLEANING", "YOUR SHOES!")


def overlay(c, t):
    a = 1 - seg(t, 2.5, 2.65)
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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=97)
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
    for l_, w_, n_, g_ in ((0, 3, "pop-small-in", -14), (0, 7, "whoosh-medium-soft", -12), (0, 12, "cinematic-slam-big", -8), (1, 1, "pop-small-in", -12), (1, 8, "boom-hit-medium", -10), (2, 3, "pop-medium-in", -10), (2, 6, "pop-small-in", -14), (2, 11, "tone-ding-high", -8),
                           (3, 4, "pop-small-in", -14), (3, 8, "pop-medium-in", -10), (4, 2, "pop-medium-in", -12), (4, 8, "pop-medium-in", -12), (4, 15, "cinematic-slam-big", -10), (5, 3, "boom-hit-medium", -8), (5, 5, "pop-medium-in", -10), (5, 6, "pop-medium-in", -10), (5, 7, "pop-medium-in", -10),
                           (6, 1, "pop-small-in", -12), (6, 6, "cinematic-slam-big", -8), (6, 13, "pop-small-in", -12), (7, 0, "whoosh-medium-soft", -12), (7, 4, "boom-hit-medium", -8), (7, 11, "riser-2s-soft", -12), (7, 16, "shimmer-medium-bright", -8), (8, 3, "whoosh-medium-soft", -14),
                           (8, 7, "pop-small-in", -10), (8, 8, "pop-small-in", -12), (8, 11, "whoosh-medium-soft", -8), (8, 14, "pop-medium-in", -12), (9, 1, "pop-small-in", -12), (9, 8, "boom-hit-medium", -8), (10, 3, "pop-small-in", -14), (10, 10, "cinematic-slam-big", -9), (11, 3, "tone-ding-high", -9),
                           (11, 9, "whoosh-medium-soft", -12), (11, 11, "boom-hit-medium", -6)):
        sfx(wt(l_, w_), n_, g_)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        if len(sys.argv) > 2: ts = [float(x) for x in sys.argv[2:]]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep26_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep26.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
