"""Wait, That's Why?! #25 – The treadmill was a prison punishment.   python3 ep25_treadmill.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep25_lines import LINES
from voice import narrate

NAME = "BLT25_Treadmill"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep25")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep25")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

GYMA = Guy(hair="side", hcol=(66, 44, 34), suit=(60, 130, 220), tie=None, collar=False, pants=(44, 50, 70), seed=391)
GYMB = Guy(hair="long", hcol=(120, 70, 44), suit=(236, 90, 120), tie=None, collar=False, pants=(60, 44, 80), seed=393)
GYMC = Guy(hair="flat", hcol=(48, 38, 34), suit=(90, 180, 110), tie=None, collar=False, pants=(44, 50, 60), seed=395)
CON1 = Guy(hair="flat", hcol=(92, 62, 42), suit=(226, 224, 214), tie=None, collar=False, pants=(200, 198, 188), seed=397)
CON2 = Guy(hair="curly", hcol=(54, 40, 34), suit=(226, 224, 214), tie=None, collar=False, pants=(200, 198, 188), seed=399)
CON3 = Guy(hair="side", hcol=(168, 104, 54), suit=(226, 224, 214), tie=None, collar=False, pants=(200, 198, 188), seed=401)
CUB = Guy(hair="side", hcol=(80, 62, 50), suit=(52, 66, 60), mustache=True, tie=(226, 180, 74), seed=403)
STAUB = Guy(hair="side", hcol=(84, 62, 46), suit=(200, 120, 50), tie=(80, 50, 40), glasses=True, seed=405)
OLD = Guy(hair="side", hcol=(238, 238, 240), suit=(200, 120, 50), tie=None, collar=False, glasses=True, seed=405)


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
GYM = (([0.25, 1.75, 6.6], [0.0, 1.2, -0.4], 50), ([0.05, 1.7, 6.0], [0.0, 1.2, -0.4], 50))
GYM1 = (([0.3, 1.55, 4.6], [0.0, 1.25, -0.4], 50), ([0.1, 1.5, 4.2], [0.0, 1.25, -0.4], 50))
HOME = (([0.35, 1.7, 5.3], [0.05, 1.35, -0.6], 50), ([0.1, 1.65, 4.8], [0.05, 1.35, -0.6], 50))
WHEEL = (([0.35, 2.7, 7.3], [0.0, 2.35, -1.0], 50), ([0.0, 2.65, 6.6], [0.0, 2.35, -1.0], 50))
SIDE = (([4.35, 2.7, 3.6], [1.35, 1.75, -1.6], 56), ([4.3, 2.5, 3.0], [1.35, 1.75, -1.6], 56))
WNEAR = (([1.7, 2.7, 4.0], [0.05, 2.15, -0.6], 50), ([1.3, 2.65, 3.7], [0.05, 2.15, -0.6], 50))
HALL = (([0.2, 1.9, 6.5], [0.0, 1.45, -1.0], 50), ([0.0, 1.85, 6.0], [0.0, 1.45, -1.0], 50))
WALL_ = (([0.0, 1.9, 3.9], [0.0, 1.45, -1.0], 50), ([0.0, 1.9, 3.5], [0.0, 1.75, -1.0], 50))
WSP = 1.25                                                                # wheel speed (rad / s)


def torso_stripes(c, j, back=False):
    x, y = j["feet"]; s = j["s"]; shy, hipy = y - 268 * s, y - 150 * s; r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 53 * s, shy - 3 * s, x + 53 * s, hipy + 13 * s), 33 * s, 33 * s)
    c.save(); c.clipRRect(r, True)
    for i in range(5): c.drawRect(skia.Rect.MakeLTRB(x - 60 * s, shy + (8 + i * 28) * s, x + 60 * s, shy + (20 + i * 28) * s), P((70, 72, 84)))
    c.restore()


def climber(c, cam, x, t, G, dx=0.0, stop=False, h=1.7):
    """prisoner seen from behind, on the wheel"""
    ph = 0.0 if stop else (t * WSP / (2 * math.pi / 24) / 2 + dx) % 1; bob = 0 if stop else 0.05 * abs(math.sin(ph * 2 * math.pi)); z = -0.35
    sx, sy, s = place(cam, x, z, y=1.5 + bob, height=h); G.draw(c, sx, sy, s, t, walk=None if stop else ph, arms=(142, 8, 142, 8), blink=False, bob=False, shadow=False); j = dict(feet=(sx, sy), s=s); torso_stripes(c, j)
    R = 128 * s; hx, hy = sx, sy - 268 * s - R * 0.86; c.drawCircle(hx, hy, R, P(G.hcol)); p = skia.Path(); p.addCircle(hx, hy, R); c.save(); c.clipPath(p, True)
    for i in range(7): c.drawArc(skia.Rect.MakeLTRB(hx - R * (0.9 - 0.13 * i), hy - R * 1.1, hx + R * (0.9 - 0.13 * i), hy + R * 0.9), 20, 140, False, P(shade(G.hcol, 0.8), stroke=4 * s))
    c.drawOval(skia.Rect.MakeLTRB(hx - R * 0.62, hy + R * 0.62, hx + R * 0.62, hy + R * 1.5), P(shade(G.skin, 0.93)))
    c.restore(); c.drawCircle(hx, hy, R, P(OUTL, stroke=5.5 * s))
    for q in (-1, 1):                                                     # fists on the rail, in front of the hair
        a = math.radians(142); ex, ey = sx + q * 48 * s, sy - 254 * s; L = 132 * s; X, Y = ex + q * L * 0.72, ey - L * 0.8
        for w, k in ((27, OUTL), (18, shade(G.suit, 0.95))): c.drawLine(ex, ey, X, Y, P(k, stroke=w * s))
        c.drawCircle(X, Y, 17 * s, P(G.skin)); c.drawCircle(X, Y, 17 * s, P(OUTL, stroke=4.2 * s))
    if not stop:
        for i in range(3): u = (t * 1.3 + i / 3 + dx) % 1; c.drawOval(skia.Rect.MakeXYWH(hx + R * (1.05 + 0.5 * u), hy - R * 0.5 + R * 0.9 * u * u + i * 6, 12 * s, 18 * s), P((130, 200, 255), 1 - u))


def climbers(c, cam, t, stop=False):
    for x, G, d in ((-1.3, CON1, 0.0), (0.0, CON2, 0.35), (1.3, CON3, 0.7)): climber(c, cam, x, t, G, d, stop)


def console(c, cam, X, body, acc):
    """front of the treadmill again, on top of the runner"""
    def Q(x0, x1, y0, y1, z, col): pts = [cam.project((X + x, y, z))[:2] for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; p = skia.Path(); p.addPoly([skia.Point(*q) for q in pts], True); c.drawPath(p, P(col)); c.drawPath(p, P(INK, stroke=6))
    for q in (-1, 1): Q(q * 0.46 - 0.05, q * 0.46 + 0.05, 0.2, 1.05, 0.55, shade(body, 0.85))
    Q(-0.52, 0.52, 0.02, 0.27, 0.77, body); Q(-0.44, 0.44, 0.1, 0.18, 0.77, acc); Q(-0.52, 0.52, 1.03, 1.3, 0.6, body); Q(-0.2, 0.2, 1.09, 1.24, 0.61, (40, 46, 62))


def runner(G, c, cam, x, t, k=1.0, body=(233, 236, 242), acc=(255, 122, 60), con=True, h=1.7, **kw):
    ph = (t * 1.5 * k + x) % 1; q = math.sin(ph * 2 * math.pi); s0 = 42 * q
    j = put(G, c, cam, x, -0.45, t, h=h, y=0.21, hop=16 * abs(math.cos(ph * 2 * math.pi)) * min(1, k), walk=ph, arms=(38 + s0 * 0.5, 100, 38 - s0 * 0.5, 100), **kw)
    if con: console(c, cam, x, body, acc)
    X, Y = j["feet"]; s = j["s"]
    if kw.get("expr") != "grin":
        for i in range(3): u = (t * 1.4 + i / 3) % 1; c.drawOval(skia.Rect.MakeXYWH(X + 128 * s * (1.0 + 0.6 * u), Y - 460 * s + 150 * s * u * u, 13 * s, 20 * s), P((130, 200, 255), 1 - u))
    return j


def stamp(c, tx, u, x=540, y=700):
    z = (1 + 0.9 * (1 - u)) * back(u); c.save(); c.translate(x, y); c.rotate(-10); c.scale(z, z); q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -100, 660, 186), 20, 20); c.drawRRect(q, P((255, 250, 240), 0.95)); c.drawRRect(q, P((200, 40, 36), stroke=14)); text(c, tx, 0, 44, F_CAP, 146, (200, 40, 36)); c.restore()


def book(c, j, a=1.0):
    h1, h2, s = j["hand_l"], j["hand_r"], j["s"]; x, y = (h1[0] + h2[0]) / 2, (h1[1] + h2[1]) / 2 - 22 * s; w, hh = 104 * s, 118 * s
    for q in (-1, 1): p = skia.Path(); p.moveTo(x, y - hh * 0.5); p.lineTo(x + q * w, y - hh * 0.6); p.lineTo(x + q * w, y + hh * 0.45); p.lineTo(x, y + hh * 0.55); p.close(); c.drawPath(p, P((214, 74, 58))); c.drawPath(p, P(INK, stroke=6))
    c.drawLine(x, y - hh * 0.5, x, y + hh * 0.55, P(INK, stroke=9)); text(c, "FITNESS", x + w * 0.52, y + 4 * s, F_CAP, 23 * s, WHITE); c.drawLine(x - w * 0.75, y - 10 * s, x - w * 0.3, y - 10 * s, P(WHITE, 0.8, stroke=6 * s)); c.drawLine(x - w * 0.75, y + 14 * s, x - w * 0.4, y + 14 * s, P(WHITE, 0.8, stroke=6 * s))
    for h in (h1, h2): c.drawCircle(*h, 16 * s, P(STAUB.skin)); c.drawCircle(*h, 16 * s, P(INK, stroke=5 * s))


# ------------------------------------------------------------------ draws
def gym3(c, cam, t, ex="tired", **kw):
    runner(GYMB, c, cam, -1.45, t, 1.0, expr=ex, look=(0.2, 0)); runner(GYMC, c, cam, 1.45, t + 0.3, 1.0, expr=ex, look=(-0.2, 0)); return runner(GYMA, c, cam, 0.0, t, 1.0, expr=ex, look=(0, 0), **kw)


def d_hook(c, lt, d, t, cam):
    gym3(c, cam, t)
    if t > wt(0, 5) - 0.05: pop_text(c, "YOU'RE RIGHT.", 540, 620, t - wt(0, 5) + 0.05, 104, GRN, 0.0, -3)


def d_pris(c, lt, d, t, cam):
    climbers(c, cam, t)
    if t > wt(0, 11) - 0.05: pop_text(c, "PRISONERS!", 540, 560, t - wt(0, 11) + 0.05, 140, RED_, 0.0, -4)


def d_idle(c, lt, d, t, cam):
    for x, G, e in ((-1.25, CON1, "tired"), (0.1, CON2, "flat"), (1.3, CON3, "tired")): j = put(G, c, cam, x, -0.25, t, h=1.7, expr=e, look=(0.5 * math.sin(t + x), 0.3), arms=(20, 20, 20, 20), sit=False) if False else put(G, c, cam, x, -0.1, t, h=1.7, expr=e, look=(0.4 * math.sin(t + x), 0.2), arms=(20, 20, 20, 20), sit=True); torso_stripes(c, j)
    u = ease(clamp((t - wt(1, 3)) / 0.6))
    if u > 0: put(CUB, c, cam, lerp(2.9, 0.7, u), 1.0, t, h=1.75, expr="shock" if t > wt(1, 10) else "worried", look=(-0.7, 0), arms=(62, 95, 20, 20), walk=(t * 2) % 1 if u < 1 else None)
    chip_in(c, "ENGLAND, 1818", 290, lt, 84, bg=NAVY)
    for i in range(3): v = (t * 0.6 + i / 3) % 1; x, y, _ = cam.project((-1.25, 1.75, 0)); text(c, "Z", x + 30 + 70 * v, y - 60 - 170 * v, F_CAP, 40 + 34 * v, WHITE, 1 - v, stroke=8)
    if t > wt(1, 11) - 0.05: pop_text(c, "DOING NOTHING", 540, 520, t - wt(1, 11) + 0.05, 112, YELLOW, 0.0, -3)


def d_build(c, lt, d, t, cam):
    put(CUB, c, cam, 2.35, 0.9, t, h=1.75, expr="grin", look=(0, -0.5), arms=(118, 12, 118, 12)); 
    if t > wt(2, 4) - 0.05: pop_text(c, "GIANT WHEEL!", 540, 480, t - wt(2, 4) + 0.05, 124, YELLOW, 0.0, -3)


def d_step(c, lt, d, t, cam):
    climber(c, cam, 0.0, t, CON2, 0.0, h=1.7); k = (t * 1.6) % 1
    if t > wt(2, 14) - 0.05:
        for q in range(3): u = (k + q / 3) % 1; x, y, _ = cam.project((-0.55, 1.9 - 1.4 * u, -0.2)); a = 1 - abs(2 * u - 1); p = skia.Path(); p.moveTo(x - 46, y - 30); p.lineTo(x + 46, y - 30); p.lineTo(x, y + 34); p.close(); c.drawPath(p, P(RED_, a)); c.drawPath(p, P(INK, a, stroke=8))
        pop_text(c, "IT SINKS!", 540, 430, t - wt(2, 14) + 0.05, 130, RED_, 0.0, -4)
    elif t > wt(2, 9) - 0.05: pop_text(c, "STEP UP", 540, 430, t - wt(2, 9) + 0.05, 130, GRN, 0.0, 3)


def d_never(c, lt, d, t, cam):
    climbers(c, cam, t); n = int(1 + (t - wt(3, 0)) * 7)
    chip_in(c, f"STEPS: {n}", 300, lt, 78, bg=NAVY)
    if t > wt(3, 6) - 0.05: pop_text(c, "DISTANCE: 0", 540, 520, t - wt(3, 6) + 0.05, 128, RED_, 0.0, -3)


def d_hours(c, lt, d, t, cam):
    climbers(c, cam, t); h = min(10, int(1 + 10 * seg(t, wt(4, 0), wt(4, 4)))); pop_text(c, f"{h} HOURS A DAY" if h > 1 else "1 HOUR", 540, 480, lt + 0.2, 112, YELLOW if h < 10 else RED_, 0.0, -3)


def d_quiet(c, lt, d, t, cam):
    w = t > wt(4, 9) - 0.05; j = put(CON2, c, cam, 0.0, 0.0, t, h=1.7, expr="tired" if not w else "flat", look=(0, 0), arms=(20, 20, 20, 20), bob=False); torso_stripes(c, j)
    for q in (-1, 1):
        r = skia.Rect.MakeLTRB(*((-20, 240, 215, 1940) if q < 0 else (865, 240, 1100, 1940))); c.drawRect(r, P((134, 90, 54))); [c.drawLine(r.left() + 50 + 60 * i, 246, r.left() + 50 + 60 * i, 1940, P((108, 70, 40), stroke=6)) for i in range(4)]; c.drawRect(r, P(INK, stroke=10))
    if not w: pop_text(c, "SILENCE", 540, 430, t - wt(4, 6), 140, WHITE, 0.0, 0)
    else: pop_text(c, "JUST A WALL", 540, 430, t - wt(4, 9) + 0.05, 96, RED_, 0.0, -3)


def d_corn(c, lt, d, t, cam):
    if card_base(c, lt, 920, 1000, 860):
        n = t > wt(5, 4) - 0.05; a = t * 2.2; k = seg(t, wt(5, 5), wt(5, 9)); text(c, "WHAT IT MADE:", 0, -390, F_CAP, 66, INK)
        c.save(); c.translate(-200, -70); c.rotate(math.degrees(a)); c.drawCircle(0, 0, 175, P((176, 122, 74))); c.drawCircle(0, 0, 175, P(INK, stroke=9)); [c.drawLine(0, 0, 200 * math.cos(q * math.pi / 6), 200 * math.sin(q * math.pi / 6), P(INK, stroke=10)) for q in range(12)]; c.drawCircle(0, 0, 40, P((110, 70, 42))); c.drawCircle(0, 0, 40, P(INK, stroke=8)); c.restore()
        c.drawLine(-160, -70, 160, -70, P(INK, stroke=22)); c.drawLine(-160, -70, 160, -70, P((150, 156, 168), stroke=12)); ax = 1 - k
        if ax > 0.02:
            c.save(); c.translate(215 + 420 * k, -40); c.rotate(60 * k); r = skia.Rect.MakeLTRB(-105, -40, 105, 40); c.drawRoundRect(r, 16, 16, P((180, 180, 188), ax)); c.drawRoundRect(r, 16, 16, P(INK, ax, stroke=8)); r2 = skia.Rect.MakeLTRB(-90, -118, 90, -44); c.drawRoundRect(r2, 16, 16, P((204, 204, 212), ax)); c.drawRoundRect(r2, 16, 16, P(INK, ax, stroke=8)); c.restore()
            if t > wt(5, 2): [c.drawCircle(150 + 130 * ((i * 0.37) % 1), 10 + 190 * ((t * 1.2 + i * 0.13) % 1), 9, P((255, 206, 80), ax)) for i in range(14)]
        y = 330
        if not n: text(c, "CORN FLOUR", 0, y, F_CAP, 92, (60, 140, 70), seg(t, wt(5, 3) - 0.1, wt(5, 3) + 0.1))
        else: text(c, "NOTHING.", 0, y, F_CAP, 128, (200, 50, 42), seg(t, wt(5, 10) - 0.1, wt(5, 10) + 0.05))
        c.restore()


def d_ban(c, lt, d, t, cam):
    b = t > wt(6, 12) - 0.05; climbers(c, cam, t if not b else 0, stop=b)
    if wt(6, 4) - 0.1 < t: chip_in(c, "1902", 300, t - wt(6, 4) + 0.1, 104, bg=NAVY)
    if t < wt(6, 3): pop_text(c, "OUCH!", 540, 480, t - wt(6, 2) + 0.05, 140, RED_, 0.0, -5)
    if b: stamp(c, "BANNED", clamp((t - wt(6, 12) + 0.05) / 0.16), 540, 640)


def d_book(c, lt, d, t, cam):
    j = put(STAUB, c, cam, 0.0, 0.6, t, h=1.75, expr="smile", look=(0.1, 0.7), arms=(28, 118, 28, 118), bob=False); book(c, j); chip_in(c, "THE 1960s", 290, lt, 90, bg=(170, 78, 40))
    if t > wt(7, 7) - 0.05: chip_in(c, "BILL STAUB, ENGINEER", 420, t - wt(7, 7) + 0.05, 58)


def d_mile(c, lt, d, t, cam):
    hm = t > wt(8, 10) - 0.05
    if hm: j = put(STAUB, c, cam, 0.0, 0.6, t, h=1.75, expr="grin", look=(0.4, -0.5), arms=(20, 20, 118, 12)); pop_text(c, "AT HOME!", 540, 470, t - wt(8, 16) + 0.25, 140, GRN, 0.0, -3)
    else:
        j = put(STAUB, c, cam, 0.0, 0.6, t, h=1.75, expr="shock" if t > wt(8, 8) else "smile", look=(0, 0.6), arms=(28, 118, 28, 118), bob=False); book(c, j)
        if t > wt(8, 5) - 0.05: pop_text(c, "1 MILE", 540, 360, t - wt(8, 5) + 0.05, 130, YELLOW, 0.0, -3)
        if t > wt(8, 8) - 0.05: pop_text(c, "8 MINUTES", 540, 510, t - wt(8, 8) + 0.05, 130, RED_, 0.0, -3)


def d_sell(c, lt, d, t, cam):
    bk = wt(9, 8) - 0.05; run = t > wt(9, 5)
    if run: runner(STAUB, c, cam, 0.0, t, 1.0, (154, 95, 52), (233, 217, 184), h=1.75, expr="grin", look=(0, 0))
    else:
        put(STAUB, c, cam, -0.86, 0.1, t, h=1.75, expr="smile", look=(0.7, 0.5), arms=(20, 20, 60 + 40 * abs(math.sin(t * 10)), 60)); x, y, _ = cam.project((0.0, 0.7, 0.5)); r = random.Random(int(t * 9))
        for i in range(8): a = r.random() * 6.28; c.drawLine(x + 60 * math.cos(a), y + 60 * math.sin(a), x + 130 * math.cos(a), y + 130 * math.sin(a), P(YELLOW, stroke=11))
    if t > bk:
        pop_text(c, "SOLD!", 540, 440, t - wt(9, 11) + 0.1, 170, GRN, 0.0, -5); r = random.Random(3)
        for i in range(16): u = ((t - bk) * 0.7 + r.random()) % 1; x = r.random() * 1080; c.save(); c.translate(x, -60 + 1500 * u); c.rotate(200 * u + 40 * i); q = skia.Rect.MakeXYWH(-52, -26, 104, 52); c.drawRect(q, P((132, 196, 120))); c.drawRect(q, P(INK, stroke=5)); text(c, "$", 0, 17, F_CAP, 48, (40, 90, 50)); c.restore()
    elif run: pop_text(c, "IT WORKS!", 540, 440, t - wt(9, 5), 120, YELLOW, 0.0, -3)


def d_pay(c, lt, d, t, cam):
    gym3(c, cam, t); pop_text(c, "$ EVERY MONTH $", 540, 520, t - wt(10, 2) + 0.05, 100, YELLOW, 0.0, -3)


def d_same(c, lt, d, t, cam):
    climbers(c, cam, t)
    if t > wt(10, 9) - 0.05: pop_text(c, "FORCED!", 540, 520, t - wt(10, 9) + 0.05, 150, RED_, 0.0, -4)


def d_96(c, lt, d, t, cam):
    runner(OLD, c, cam, 0.0, t, 0.75, (154, 95, 52), (233, 217, 184), h=1.7, expr="grin", look=(0, 0))
    if t > wt(11, 9) - 0.05: pop_text(c, "96!", 540, 460, t - wt(11, 9) + 0.05, 230, YELLOW, 0.0, -4)


def d_end(c, lt, d, t, cam):
    gym3(c, cam, t, "tired" if t < wt(11, 16) else "worried")
    if t > wt(11, 13) - 0.05: pop_text(c, "DON'T QUIT!", 540, 600, t - wt(11, 13) + 0.05, 130, GRN, 0.0, -3)


# ------------------------------------------------------------------ shots
def bv(t): return -t * 1.1
def wa(t): return t * WSP
def wstop(t): return min(t, wt(6, 12)) * WSP


SHOTS = [
    S(0.0, "gym", GYM, L(room="gym", v=bv), d_hook),
    S(wt(0, 7) - 0.05, "treadwheel", WHEEL, L(a=wa), d_pris),
    S(wt(1, 0) - 0.05, "treadwheel", HALL, L(wheel=False, bench=True), d_idle),
    S(wt(2, 0) - 0.05, "treadwheel", SIDE, L(a=wa), d_build),
    S(wt(2, 8) - 0.05, "treadwheel", WNEAR, L(a=wa), d_step),
    S(wt(3, 0) - 0.05, "treadwheel", WHEEL, L(a=wa), d_never),
    S(wt(4, 0) - 0.05, "treadwheel", WHEEL, L(a=wa, part=True), d_hours),
    S(wt(4, 6) - 0.05, "treadwheel", WALL_, L(wheel=False), d_quiet),
    S(wt(5, 0) - 0.05, "treadwheel", WHEEL, L(a=wa), d_corn),
    S(wt(6, 0) - 0.05, "treadwheel", WHEEL, L(a=wstop, part=True), d_ban),
    S(wt(7, 0) - 0.05, "gym", HOME, L(room="home", mill=False), d_book),
    S(wt(8, 0) - 0.05, "gym", GYM1, L(room="home", mill=False), d_mile),
    S(wt(9, 0) - 0.05, "gym", HOME, L(room="home", v=lambda t: bv(t) if t > wt(9, 5) else 0), d_sell),
    S(wt(10, 0) - 0.05, "gym", GYM, L(room="gym", v=bv), d_pay),
    S(wt(10, 6) - 0.05, "treadwheel", WHEEL, L(a=wa), d_same),
    S(wt(11, 0) - 0.05, "gym", HOME, L(room="home", v=lambda t: -t * 0.8), d_96),
    S(wt(11, 10) - 0.05, "gym", GYM, L(room="gym", v=bv), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("THE TREADMILL WAS", "A PUNISHMENT")


def overlay(c, t):
    a = 1 - seg(t, 2.95, 3.15)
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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=89)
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
    for l_, w_, n_, g_ in ((0, 5, "tone-ding-high", -12), (0, 7, "whoosh-medium-soft", -10), (0, 11, "cinematic-slam-big", -8), (1, 1, "pop-small-in", -12), (1, 3, "whoosh-medium-soft", -14), (1, 11, "pop-medium-in", -12), (2, 4, "boom-hit-medium", -10),
                           (2, 9, "pop-medium-in", -12), (2, 14, "whoosh-medium-soft", -10), (3, 2, "time-clock-fast", -14), (3, 6, "boom-hit-medium", -10), (4, 1, "time-clock-fast", -12), (4, 5, "boom-hit-medium", -10), (4, 8, "pop-small-in", -14), (4, 12, "boom-hit-medium", -12),
                           (5, 3, "tone-ding-high", -12), (5, 5, "whoosh-medium-soft", -12), (5, 10, "cinematic-slam-big", -10), (6, 2, "pop-medium-in", -10), (6, 4, "pop-small-in", -12), (6, 12, "cinematic-slam-big", -8), (7, 3, "shimmer-medium-bright", -12), (7, 7, "pop-small-in", -14),
                           (8, 5, "pop-medium-in", -12), (8, 8, "pop-medium-in", -10), (8, 16, "tone-ding-high", -10), (9, 2, "boom-hit-medium", -14), (9, 4, "boom-hit-medium", -14), (9, 5, "pop-medium-in", -12), (9, 11, "shimmer-medium-bright", -8), (10, 2, "pop-medium-in", -12),
                           (10, 6, "whoosh-medium-soft", -10), (10, 9, "cinematic-slam-big", -10), (11, 9, "tone-ding-high", -8), (11, 13, "boom-hit-medium", -10)):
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
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep25_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep25.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
