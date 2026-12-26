"""Wait, That's Why?! #20 – Why golf balls have dimples (scratched balls flew farther).   python3 ep20_golfball.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep20_lines import LINES
from voice import narrate

NAME = "BLT20_GolfBall"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep20")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep20")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

PRO = Guy(hair="cap", hcol=(240, 240, 240), suit=(224, 74, 80), tie=None, seed=321)
OLD1 = Guy(hair="cap", hcol=(120, 96, 70), suit=(120, 92, 62), mustache=True, tie=(60, 90, 60), seed=323)
OLD2 = Guy(hair="side", hcol=(170, 96, 48), suit=(70, 96, 78), tie=(170, 60, 50), seed=325)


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
RED_, GRN = (255, 100, 80), (120, 220, 120)
TWO = (([0.05, 0.8, 3.7], [0.0, 0.55, 0], 40), ([-0.05, 0.75, 3.45], [0.0, 0.55, 0], 40))
ONE = (([0.35, 0.72, 1.9], [0, 0.5, 0], 38), ([0.15, 0.66, 1.65], [0, 0.5, 0], 38))
ONEB = (([-0.4, 0.7, 1.7], [0, 0.5, 0], 38), ([-0.2, 0.62, 1.4], [0, 0.5, 0], 38))
FAIR = (([0.3, 3.9, 4.6], [0.1, 0.6, -10], 50), ([0.25, 3.7, 4.1], [0.1, 0.6, -10], 50))
DUO = (([0.0, 1.45, 3.3], [0.0, 1.2, -1], 46), ([0.08, 1.4, 3.0], [0.0, 1.2, -1], 46))
BEN = (([0.3, 1.1, 2.7], [0.06, 0.72, 0], 42), ([0.18, 1.0, 2.4], [0.04, 0.72, 0], 42))
LABC = (([0.2, 0.55, 3.0], [0.2, 0.5, 0], 42), ([0.2, 0.55, 2.8], [0.2, 0.5, 0], 42))
LABZ = (([0.0, 0.62, 2.2], [0.0, 0.52, 0], 42), ([0.0, 0.62, 2.0], [0.0, 0.52, 0], 42))
BX = -0.06                                                     # ball x in the wind-tunnel shots
TEE = (0.25, 0.1, -0.9)


def club(c, h, s, ang, col=(196, 200, 208)):
    a = math.radians(ang); x2, y2 = h[0] + 210 * s * math.cos(a), h[1] + 210 * s * math.sin(a)
    c.drawLine(*h, x2, y2, P(INK, stroke=13 * s)); c.drawLine(*h, x2, y2, P(col, stroke=7 * s))
    c.save(); c.translate(x2, y2); c.rotate(ang - 90)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-10 * s, -14 * s, 50 * s, 26 * s), 8 * s, 8 * s); c.drawRRect(r, P((120, 74, 44))); c.drawRRect(r, P(INK, stroke=4 * s)); c.restore()


def golfer(c, cam, t, th, x=-0.62, z=-0.9):
    """golfer who hits the ball at time th"""
    u = seg(t, th - 0.22, th + 0.08); w = seg(t, th + 0.08, th + 0.35)
    j = put(PRO, c, cam, x, z, t, h=1.7, expr="grin" if t > th + 0.2 else "smile", look=(0.5, -0.3 if t > th else 0.3), arms=(20, 20, lerp(150, 38, u) + 95 * w, lerp(40, 10, u) + 20 * w))
    club(c, j["hand_r"], j["s"], lerp(-60, 62, u) - 100 * w)


def arc(c, cam, t, th, z1, h, col, x1=0.0, dur=0.95):
    """ball flight from the tee to z1, with a trail"""
    u = seg(t, th, th + dur)
    if u <= 0: return u
    def p(v): return cam.project((lerp(TEE[0], x1, v), 0.1 + h * 4 * v * (1 - v), lerp(TEE[2], z1, v)))
    n = 26; pts = [p(u * i / n) for i in range(n + 1)]
    for i in range(n): c.drawLine(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], P(col, 0.25 + 0.6 * i / n, stroke=9))
    q = pts[-1]; r = max(13, min(34, q[2] * 0.12)); c.drawCircle(q[0], q[1], r, P(WHITE)); c.drawCircle(q[0], q[1], r, P(INK, stroke=4))
    return u


def flag_lbl(c, cam, z, s, lt, col):
    x, y, _ = cam.project((-1.75 if z > -15 else 2.0, 3.6, z)); chip_in(c, s, y, lt, 46, x=x, bg=col)


def flow(c, cam, t, xs, a=1.0, x0=BX, n=5, mess=1.0):
    """airflow left -> right around the ball; xs = where the air lets go (in radii, 0 = middle, 1 = back)"""
    cx, cy, ppm = cam.project((x0, 0.5, 0)); R = 0.3 * ppm * 1.03; hw = math.sqrt(max(0, 1 - xs * xs))
    def y_at(x, psi):
        lo, hi = math.sqrt(max(0.0, 1 - x * x)) if abs(x) < 1 else 0.0, 6.0
        for _ in range(26):
            m = (lo + hi) / 2
            if m * (1 - 1 / max(1e-6, x * x + m * m)) < psi: lo = m
            else: hi = m
        return (lo + hi) / 2
    for sgn in (-1, 1):
        for k in range(n):
            psi = 0.05 + 0.3 * k; pth = skia.Path(); hold = y_at(xs, psi)
            for i in range(80):
                x = -4 + 0.1 * i; y = y_at(x, psi) if x < xs else hold - (hold - max(hw, psi)) * 0.35 * (1 - math.exp(-(x - xs) * 0.8))
                (pth.moveTo if i == 0 else pth.lineTo)(cx + x * R, cy + sgn * y * R)
            pt = P((190, 228, 255), 0.9 * a, stroke=7); pt.setPathEffect(skia.DashPathEffect.Make([70, 34], -(t * 520 + k * 37) % 104)); c.drawPath(pth, pt)
    # wake: tumbling curls
    c.save(); c.clipRect(skia.Rect.MakeLTRB(cx + xs * R, cy - (hw + 0.1) * R, 1200, cy + (hw + 0.1) * R))
    rnd = random.Random(4)
    for i in range(int(30 * mess)):
        u = (t * 0.55 + rnd.random()) % 1; x = xs + 0.25 + 3.2 * u; y = (rnd.random() * 2 - 1) * hw * 0.72; r = (0.13 + 0.14 * rnd.random()) * R * (0.6 + 0.5 * hw)
        if math.hypot(x, y) < 1.12: continue
        pth = skia.Path(); ph = t * (7 if i % 2 else -7) + i
        for q in range(24): 
            rr = r * q / 23; an = ph + q * 0.42 * (1 if i % 2 else -1); (pth.moveTo if q == 0 else pth.lineTo)(cx + x * R + rr * math.cos(an), cy + y * R + rr * math.sin(an))
        c.drawPath(pth, P((255, 170, 120), 0.95 * a * min(1, 5 * u) * (1 - u * 0.4), stroke=8))
    c.restore()
    return cx, cy, R


# ------------------------------------------------------------------ draws
def lbl2(c, cam, t, a, b, ta, tb):
    for x, s, tt, col in ((-0.34, a, ta, (150, 50, 44)), (0.34, b, tb, (40, 110, 60))):
        if t > tt - 0.1: sx, sy, _ = cam.project((x, 0.93, 0)); chip_in(c, s, sy, t - tt + 0.1, 50, x=sx, bg=col)


def d_hook(c, lt, d, t, cam):
    lbl2(c, cam, t, "SMOOTH", "DIMPLED", -0.5, -0.5)
    if t > wt(0, 6) - 0.05: pop_text(c, "TERRIBLE!", 330, 1220, t - wt(0, 6) + 0.05, 104, RED_, 0.0, -5)


def d_half(c, lt, d, t, cam):
    th1, th2 = wt(1, 1), wt(1, 7)
    arc(c, cam, t, th1, -23, 6.5, (255, 224, 90), x1=1.75, dur=1.2)
    arc(c, cam, t, th2, -11, 3.2, (255, 130, 110), x1=-1.5, dur=0.8)
    golfer(c, cam, t, th2 if t > th1 + 0.9 else th1)
    if t > th1 + 1.0: flag_lbl(c, cam, -23, "DIMPLED", t - th1 - 1.0, (40, 110, 60))
    if t > th2 + 0.6: flag_lbl(c, cam, -11, "SMOOTH", t - th2 - 0.6, (150, 50, 44))
    if t > wt(1, 9) - 0.05: pop_text(c, "HALF AS FAR", 540, 400, t - wt(1, 9) + 0.05, 124, RED_, 0.0, -3)


def d_1850(c, lt, d, t, cam):
    j = put(OLD1, c, cam, -0.36, -1.0, t, h=1.7, expr="smile", look=(0.4, 0.1), arms=(20, 20, 40, 100)); club(c, j["hand_l"], j["s"], 100)
    b = j["hand_r"]; r = 22 * j["s"] * 1.2; c.drawCircle(b[0], b[1] - r, r, P((250, 247, 238))); c.drawCircle(b[0], b[1] - r, r, P(INK, stroke=4))
    k = put(OLD2, c, cam, 0.42, -1.1, t, h=1.62, expr="smile", look=(-0.4, 0.1), arms=(20, 20, 20, 20))
    if t > wt(2, 3) - 0.1: chip_in(c, "1850s", 250, t - wt(2, 3) + 0.1, 80)
    if t > wt(2, 5) - 0.05: pop_text(c, "NOBODY KNEW", 540, 400, t - wt(2, 5) + 0.05, 116, YELLOW, 0.0, -3)


def d_smooth(c, lt, d, t, cam):
    if t > wt(2, 12) - 0.05: pop_text(c, "SMOOTH", 540, 1220, t - wt(2, 12) + 0.05, 140, YELLOW, 0.0, -3)


def d_weird(c, lt, d, t, cam):
    e = "shock" if t > wt(3, 4) - 0.1 else "smile"
    put(OLD1, c, cam, -0.4, -1.0, t, h=1.7, expr=e, look=(0.5, -0.2), arms=(20, 20, 40, 110)); put(OLD2, c, cam, 0.42, -1.1, t, h=1.62, expr=e, look=(-0.5, -0.2), arms=(40, 110, 20, 20))
    if t > wt(3, 4) - 0.05: pop_text(c, "WAIT... WHAT?", 540, 400, t - wt(3, 4) + 0.05, 112, YELLOW, 0.0, -3)


def d_scuffed(c, lt, d, t, cam):
    if t > wt(4, 1) - 0.1: chip_in(c, "OLD BALL", 400, t - wt(4, 1) + 0.1, 62)
    if t > wt(4, 7) - 0.05: pop_text(c, "SCRATCHED UP", 540, 1220, t - wt(4, 7) + 0.05, 112, YELLOW, 0.0, -3)


def d_farther(c, lt, d, t, cam):
    th = wt(4, 8) - 0.1
    arc(c, cam, t, th, -23, 6.5, (255, 224, 90), x1=1.75, dur=0.9); arc(c, cam, t, th + 0.05, -11, 3.2, (255, 130, 110), x1=-1.5, dur=0.7)
    golfer(c, cam, t, th)
    if t > th + 0.75: flag_lbl(c, cam, -23, "OLD", t - th - 0.75, (40, 110, 60))
    if t > th + 0.95: flag_lbl(c, cam, -11, "NEW", t - th - 0.95, (150, 50, 44))
    if t > wt(4, 9) + 0.2: pop_text(c, "FARTHER!", 540, 400, t - wt(4, 9) - 0.2, 130, GRN, 0.0, -3)


HITS = [wt(5, 3), wt(5, 3) + 0.42, wt(5, 4) + 0.24, wt(5, 6), wt(5, 7) + 0.12, wt(5, 8) + 0.25]


def ham_at(t):
    v = 0.0
    for h in HITS: v = max(v, 1 - abs(t - h) / 0.16)
    return max(0.0, v) ** 0.7


def d_hammer(c, lt, d, t, cam):
    x, y, ppm = cam.project((0.05, 0.8, 0.05))
    for h in HITS:
        u = (t - h) / 0.22
        if 0 <= u < 1:
            for k in range(8): a = k * math.pi / 4 + h; c.drawLine(x + (30 + 60 * u) * math.cos(a), y + (30 + 60 * u) * math.sin(a), x + (60 + 90 * u) * math.cos(a), y + (60 + 90 * u) * math.sin(a), P(YELLOW, 1 - u, stroke=9))
    if t > wt(5, 6) - 0.1: chip_in(c, "BRAND NEW BALL", 480, t - wt(5, 6) + 0.1, 56)
    if t > wt(5, 10) - 0.05: pop_text(c, "ON PURPOSE!", 540, 1220, t - wt(5, 10) + 0.05, 124, YELLOW, 0.0, -3)


def d_early(c, lt, d, t, cam):
    cx, cy, R = flow(c, cam, t, 0.08)
    chip_in(c, "SMOOTH BALL", 480, lt, 58, bg=(150, 50, 44))
    if wt(6, 10) - 0.1 < t < wt(6, 14): 
        for s in (-1, 1): 
            u = back(clamp((t - wt(6, 10) + 0.1) / 0.25)); c.drawCircle(cx + 0.08 * R, cy + s * R, 34 * u, P(YELLOW, stroke=9))
        pop_text(c, "LETS GO EARLY", 540, 1220, t - wt(6, 10) + 0.1, 100, YELLOW, 0.0, -3)
    if t > wt(6, 14) - 0.05: pop_text(c, "BIG MESSY WAKE", 540, 1220, t - wt(6, 14) + 0.05, 100, RED_, 0.0, -3)


def d_drag(c, lt, d, t, cam):
    cx, cy, R = flow(c, cam, t, 0.08, a=0.6)
    k = back(clamp((t - wt(7, 7)) / 0.4))
    if k > 0:                                                          # parachute behind the ball
        px, w = cx + 2.35 * R, 1.15 * R * k; sw = 8 * math.sin(t * 9)
        for yy in (-w, -w * 0.4, w * 0.4, w): c.drawLine(cx + R, cy, px, cy + yy + sw, P(WHITE, stroke=6))
        pth = skia.Path(); pth.moveTo(px, cy - w + sw); pth.cubicTo(px + 1.0 * w, cy - w + sw, px + 1.0 * w, cy + w + sw, px, cy + w + sw); pth.quadTo(px + 0.22 * w, cy + sw, px, cy - w + sw); pth.close()
        c.drawPath(pth, P((236, 84, 70))); c.drawPath(pth, P(INK, stroke=7))
    if t > wt(7, 3) - 0.05 and t < wt(7, 7):
        u = 0.5 + 0.5 * math.sin(t * 12); x = cx + 1.95 * R + 36 * u; c.drawLine(cx + 1.25 * R, cy, x, cy, P(RED_, stroke=26)); hd = skia.Path(); hd.moveTo(x + 70, cy); hd.lineTo(x, cy - 52); hd.lineTo(x, cy + 52); hd.close(); c.drawPath(hd, P(RED_))
    if t > wt(7, 3) - 0.05: pop_text(c, "DRAG", 540, 1220, t - wt(7, 3) + 0.05, 150, RED_, 0.0, -3)


def d_dents(c, lt, d, t, cam):
    cx, cy, ppm = cam.project((0.0, 0.5, 0)); R = 0.31 * ppm
    for i in range(30):                                                # small curls hugging the surface
        u = (t * 0.5 + i / 30) % 1; an = math.radians(200 + 150 * u); r = R * (1.06 + 0.05 * math.sin(i * 2.4)); x, y = cx + r * math.cos(an), cy + r * math.sin(an)
        pth = skia.Path(); ph = t * 12 + i
        for q in range(14): rr = 24 * q / 13; a2 = ph + q * 0.5; (pth.moveTo if q == 0 else pth.lineTo)(x + rr * math.cos(a2), y + rr * math.sin(a2))
        c.drawPath(pth, P((150, 235, 255), 0.95 * min(1, 6 * u, 6 * (1 - u)), stroke=6))
    if t > wt(8, 1) - 0.1: chip_in(c, "DIMPLED BALL", 480, t - wt(8, 1) + 0.1, 58, bg=(40, 110, 60))
    if t > wt(8, 2) - 0.05: pop_text(c, "STIRS UP THE AIR", 540, 1220, t - wt(8, 2) + 0.05, 96, YELLOW, 0.0, -3)


def d_hug(c, lt, d, t, cam):
    flow(c, cam, t, lerp(0.08, 0.82, ease(seg(t, wt(8, 11), wt(8, 12) + 0.5))), mess=0.8)
    if t < wt(9, 0) - 0.05 and t > wt(8, 12) - 0.05: pop_text(c, "HUGS THE BALL", 540, 1220, t - wt(8, 12) + 0.05, 108, GRN, 0.0, -3)
    if t > wt(9, 0) - 0.05: chip_in(c, "SMALLER WAKE", 480, t - wt(9, 0) + 0.05, 58, bg=(40, 110, 60))


def d_bars(c, lt, d, t, cam):
    if card_base(c, lt, 860, 800, 860):
        text(c, "DRAG", 0, -290, F_CAP, 92, INK)
        for x, s, v, col in ((-200, "SMOOTH", 1.0, (226, 84, 70)), (200, "DIMPLED", 0.5, (70, 170, 90))):
            h = 440 * v * ease(seg(lt, 0.1, 0.55)); r = skia.Rect.MakeLTRB(x - 100, 260 - h, x + 100, 260); c.drawRect(r, P(col)); c.drawRect(r, P(INK, stroke=6)); text(c, s, x, 330, F_CAP, 52, INK)
        c.restore()
    if t > wt(9, 3) - 0.05: pop_text(c, "ABOUT HALF", 540, 400, t - wt(9, 3) + 0.05, 124, GRN, 0.0, -3)


def d_patent(c, lt, d, t, cam):
    if t > wt(10, 1) - 0.1: chip_in(c, "1905", 420, t - wt(10, 1) + 0.1, 96)
    if t > wt(10, 8) - 0.05:
        k = back(clamp((t - wt(10, 8) + 0.05) / 0.2)); z = 1 + 0.8 * (1 - clamp((t - wt(10, 8) + 0.05) / 0.15))
        c.save(); c.translate(540, 1200); c.rotate(-8); c.scale(k * z, k * z); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-360, -82, 720, 150), 18, 18); c.drawRRect(r, P((255, 250, 240), 0.92)); c.drawRRect(r, P((200, 40, 36), stroke=12)); text(c, "PATENTED", 0, 34, F_CAP, 118, (200, 40, 36)); c.restore()


def d_deco(c, lt, d, t, cam):
    if t > wt(11, 3) - 0.05: pop_text(c, "NOT DECORATION", 540, 1220, t - wt(11, 3) + 0.05, 104, RED_, 0.0, -3)


def d_end(c, lt, d, t, cam):
    lbl2(c, cam, t, "SMOOTH", "DIMPLED", -0.5, -0.5)
    if t > wt(11, 6) - 0.05: pop_text(c, "PERFECT SCRATCHES", 540, 1220, t - wt(11, 6) + 0.05, 94, YELLOW, 0.0, -3)


# ------------------------------------------------------------------ shots
D2 = dict(mode="tee", a=["smooth", -0.34], b=["dimpled", 0.34])
SHOTS = [
    S(0.0, "golfball", TWO, L(**D2, spin=lambda t: t * 0.7), d_hook),
    S(wt(1, 0) - 0.05, "links", FAIR, L(f1=True, f2=True, ball=False), d_half),
    S(wt(2, 0) - 0.05, "links", DUO, L(ball=False), d_1850),
    S(wt(2, 8) - 0.05, "golfball", ONE, L(mode="tee", a=["smooth", 0], spin=lambda t: t * 0.6), d_smooth),
    S(wt(3, 0) - 0.05, "links", DUO, L(ball=False), d_weird),
    S(wt(4, 0) - 0.05, "golfball", ONEB, L(mode="tee", a=["scuffed", 0], spin=lambda t: t * 0.8), d_scuffed),
    S(wt(4, 8) - 0.35, "links", FAIR, L(f1=True, f2=True, ball=False), d_farther),
    S(wt(5, 0) - 0.05, "golfball", BEN, L(mode="bench", a=["hammered", 0], ham=ham_at, hm=lambda t: sum(t >= h for h in HITS) / len(HITS), spin=lambda t: 0.5 * sum(seg(t, h + 0.12, h + 0.24) for h in HITS)), d_hammer),
    S(wt(6, 0) - 0.05, "golfball", LABC, L(mode="lab", a=["smooth", BX], spin=lambda t: 0.4), d_early),
    S(wt(7, 0) - 0.05, "golfball", LABC, L(mode="lab", a=["smooth", BX], spin=lambda t: 0.4), d_drag),
    S(wt(8, 0) - 0.05, "golfball", LABZ, L(mode="lab", a=["dimpled", 0], spin=lambda t: t * 0.35), d_dents),
    S(wt(8, 10) - 0.05, "golfball", LABC, L(mode="lab", a=["dimpled", BX], spin=lambda t: t * 0.35), d_hug),
    S(wt(9, 2) - 0.05, "golfball", LABC, L(mode="lab", a=["dimpled", BX], spin=lambda t: t * 0.35), d_bars),
    S(wt(10, 0) - 0.05, "golfball", ONE, L(mode="tee", a=["dimpled", 0], spin=lambda t: t * 0.7), d_patent),
    S(wt(11, 0) - 0.05, "golfball", ONEB, L(mode="tee", a=["dimpled", 0], spin=lambda t: t * 0.7), d_deco),
    S(wt(11, 5) - 0.05, "golfball", TWO, L(**D2, spin=lambda t: t * 0.7), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY GOLF BALLS", "HAVE DIMPLES")


def overlay(c, t):
    a = 1 - seg(t, 2.75, 3.0)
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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=67)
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
    for h in HITS: sfx(h, "pop-small-in", -8); sfx(h, "boom-hit-medium", -20)
    for h in (wt(1, 1), wt(1, 7), wt(4, 8) - 0.1): sfx(h, "pop-medium-in", -6); sfx(h, "whoosh-fast-medium", -12)
    for l_, w_, n_, g_ in ((0, 6, "boom-hit-medium", -14), (1, 9, "cinematic-slam-big", -14), (2, 3, "pop-small-in", -14), (2, 5, "pop-medium-in", -12), (2, 12, "shimmer-medium-bright", -14),
                           (3, 4, "tone-ding-high", -12), (4, 1, "pop-small-in", -14), (4, 7, "pop-medium-in", -12), (4, 9, "tone-ding-high", -12), (5, 10, "cinematic-slam-big", -14),
                           (6, 10, "pop-medium-in", -12), (6, 14, "boom-hit-medium", -14), (7, 3, "pop-medium-in", -12), (7, 7, "whoosh-medium-soft", -8), (8, 2, "riser-2s-soft", -16),
                           (8, 12, "tone-ding-high", -12), (9, 3, "cinematic-slam-big", -14), (10, 1, "pop-small-in", -12), (10, 8, "boom-hit-medium", -8), (11, 3, "pop-medium-in", -12),
                           (11, 6, "tone-ding-high", -10)):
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
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep20_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep20.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
