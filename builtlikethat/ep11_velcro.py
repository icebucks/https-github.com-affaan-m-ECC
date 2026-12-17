"""Wait, That's Why?! #11 – Velcro came from a dog walk (George de Mestral, 1941 / patent 1955).   python3 ep11_velcro.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep11_lines import LINES
from voice import narrate

NAME = "BLT11_Velcro"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep11")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep11")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

GEORGE = Guy(hair="side", hcol=(80, 60, 44), suit=(84, 110, 70), shirt=(236, 232, 220), tie=(120, 60, 40), seed=121)
LAUGH1 = Guy(hair="curly", hcol=(40, 30, 26), suit=(110, 100, 140), seed=123)
LAUGH2 = Guy(hair="bald", hcol=(120, 110, 100), suit=(150, 110, 80), mustache=True, seed=125)
WEAVER = Guy(hair="long", hcol=(150, 90, 50), suit=(170, 80, 90), dress=True, collar=False, seed=127)
ASTRO = Guy(hair="side", hcol=(60, 44, 32), suit=(240, 240, 244), shirt=(240, 240, 244), tie=None, pants=(236, 236, 240), shoes=(200, 200, 206), seed=129)
KID = Guy(hair="curly", hcol=(150, 90, 40), suit=(240, 170, 60), tie=None, collar=False, seed=131)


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


# ------------------------------------------------------------------ layout
P_G, P_D = (0.25, -1.2), (-0.75, -0.95)                 # parlor: George, dog
A_G, A_D = (-0.35, -1.0), (0.55, -1.15)                 # alps
PW = (([0.0, 1.6, 3.8], [0.0, 1.0, -2.0], 50), ([0.0, 1.55, 3.3], [0.0, 1.0, -2.0], 50))
DOGC = (([-0.5, 0.8, 1.7], [-0.6, 0.45, -0.95], 44), ([-0.55, 0.78, 1.35], [-0.6, 0.45, -0.95], 44))
SCOPE = (([0.55, 1.35, -1.1], [0.9, 0.95, -2.3], 40), ([0.6, 1.3, -1.35], [0.9, 0.95, -2.3], 40))
AW = (([0.0, 1.6, 4.4], [0.0, 1.0, -2.0], 50), ([0.2, 1.55, 3.9], [0.0, 1.0, -2.0], 50))
BUR = (([0.0, 1.35, 2.0], [0.0, 1.05, -0.5], 44), ([0.15, 1.3, 1.6], [0.0, 1.0, -0.5], 44))
HOOKC = (([0.3, 1.5, 0.7], [0.15, 1.3, -0.5], 34), ([0.25, 1.45, 0.45], [0.15, 1.28, -0.5], 34))
STRIPC = (([0.0, 0.85, 1.2], [0.0, 0.5, -0.5], 44), ([0.1, 0.82, 0.95], [0.0, 0.5, -0.5], 44))
FACT = (([0.0, 1.8, 4.4], [0.0, 1.5, -3.0], 50), ([0.0, 1.75, 3.9], [0.0, 1.5, -3.0], 50))
GLC = (([0.0, 0.4, 7.0], [0.0, 0.2, 0.0], 44), ([0.3, 0.4, 6.4], [0.0, 0.2, 0.0], 44))
CLS = (([0.2, 1.4, 2.8], [0.0, 1.0, -1.0], 46), ([0.15, 1.35, 2.4], [0.0, 1.0, -1.0], 46))
F_G, F_W = (-0.5, -1.1), (0.6, -1.25)
PARLOR = lambda **kw: L(**dict(dict(soot=0, wipe=0, blob=False, can=False, fire=1, scope=False), **kw))
BURRS_T0 = lambda: wt(2, 2)


def chip_in(c, s, y, lt, size=56, delay=0.0):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, 540, y, size * u, bg=(30, 30, 40))


def ring(c, cam, p, lt, r=0.09, col=YELLOW, a=1.0):
    sx, sy, ppm = cam.project(p)
    u = back(clamp(lt / 0.25))
    if u > 0: c.drawCircle(sx, sy, ppm * r * u * (1 + 0.06 * math.sin(lt * 8)), P(col, 0.95 * a, stroke=9))


def doc(c, x, y, w, h, title, lines, lt, rot=-4):
    u = back(clamp(lt / 0.3))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 10, -h / 2 + 12, w, h), P((0, 0, 0), 0.25))
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P((250, 244, 226))); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P(INK, stroke=5))
    text(c, title, 0, -h / 2 + 70, F_CAP, 46, INK)
    for i, s_ in enumerate(lines): text(c, s_, 0, -h / 2 + 140 + i * 58, F_SANS, 38, (60, 50, 40))
    c.restore()


def burr_dot(c, x, y, r):
    for k in range(8):
        a = k * 0.785
        c.drawLine(x, y, x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5, P((90, 66, 34), stroke=max(1.5, r * 0.25)))
    c.drawCircle(x, y, r, P((128, 96, 50))); c.drawCircle(x, y, r, P(INK, stroke=max(1.2, r * 0.18)))


def dog(c, x, y, s, t, face=1, burrs=0.0, run=0.0, shake=0.0):
    k = s * 1.15
    x += math.sin(t * 40) * 6 * k * shake
    fur, dark = (214, 160, 95), (160, 108, 60)
    c.drawOval(skia.Rect.MakeLTRB(x - 100 * k, y - 10 * k, x + 100 * k, y + 10 * k), P((0, 0, 0), 0.18))
    ph = t * 12 * run
    def leg(lx, off, col):
        a = math.sin(ph + off) * 0.5 * run
        c.drawLine(lx, y - 70 * k, lx + math.sin(a) * 60 * k, y - 4 * k, P(INK, stroke=22 * k)); c.drawLine(lx, y - 70 * k, lx + math.sin(a) * 60 * k, y - 4 * k, P(col, stroke=16 * k))
    leg(x - face * 50 * k, 1.6, dark); leg(x + face * 42 * k, 0.0, dark)
    c.drawOval(skia.Rect.MakeLTRB(x - 88 * k, y - 140 * k, x + 88 * k, y - 62 * k), P(fur)); c.drawOval(skia.Rect.MakeLTRB(x - 88 * k, y - 140 * k, x + 88 * k, y - 62 * k), P(INK, stroke=4 * k))
    leg(x - face * 62 * k, 3.1, fur); leg(x + face * 56 * k, 4.7, fur)
    wa = math.sin(t * 14) * 0.5
    tx, ty = x - face * 84 * k, y - 116 * k
    c.drawLine(tx, ty, tx - face * 50 * k * math.cos(0.9 + wa), ty - 50 * k * math.sin(0.9 + wa), P(INK, stroke=16 * k)); c.drawLine(tx, ty, tx - face * 50 * k * math.cos(0.9 + wa), ty - 50 * k * math.sin(0.9 + wa), P(fur, stroke=10 * k))
    hx, hy = x + face * 92 * k, y - 158 * k
    c.drawOval(skia.Rect.MakeLTRB(hx + face * 10 * k - 34 * k, hy - 2 * k, hx + face * 10 * k + 34 * k, hy + 34 * k), P(fur))
    c.drawCircle(hx, hy, 46 * k, P(fur)); c.drawCircle(hx, hy, 46 * k, P(INK, stroke=4 * k))
    c.drawOval(skia.Rect.MakeLTRB(hx + face * 30 * k - 28 * k, hy + 2 * k, hx + face * 30 * k + 28 * k, hy + 34 * k), P((236, 200, 150)))
    c.drawCircle(hx + face * 54 * k, hy + 8 * k, 9 * k, P(INK))
    c.drawCircle(hx + face * 12 * k, hy - 12 * k, 7 * k, P(INK)); c.drawCircle(hx + face * 14 * k, hy - 14 * k, 2.5 * k, P(WHITE))
    c.save(); c.translate(hx - face * 22 * k, hy - 10 * k); c.rotate(face * (18 + 8 * math.sin(t * 6)))
    c.drawOval(skia.Rect.MakeLTRB(-16 * k, -6 * k, 16 * k, 56 * k), P(dark)); c.drawOval(skia.Rect.MakeLTRB(-16 * k, -6 * k, 16 * k, 56 * k), P(INK, stroke=3 * k)); c.restore()
    c.drawLine(hx + face * 30 * k, hy + 26 * k, hx + face * 44 * k, hy + 34 * k, P(INK, stroke=3 * k))
    n = int(burrs * 24); r = random.Random(7)
    for i in range(n):
        if i < 17: px, py = x + (r.random() - 0.5) * 150 * k, y - 100 * k + (r.random() - 0.5) * 60 * k
        else: px, py = hx + (r.random() - 0.5) * 60 * k, hy + (r.random() - 0.6) * 60 * k
        burr_dot(c, px, py, 7 * k)
    return dict(head=(hx, hy), body=(x, y - 100 * k), k=k)


def put_dog(c, cam, x, z, t, **kw):
    sx, sy, s = place(cam, x, z, height=1.75)
    return dog(c, sx, sy, s, t, **kw)


def pants_burrs(c, j, n):
    r = random.Random(3); fx, fy = j["feet"]; s = j["s"]
    for i in range(n): burr_dot(c, fx + (r.random() - 0.5) * 90 * s, fy - (40 + r.random() * 130) * s, 13 * s)


def floaty(c, x, y, lt, kind, stuck=0.0, tx=0, ty=0):
    u = clamp(stuck)
    fx = lerp(x + 30 * math.sin(lt * 1.3 + x), tx, u); fy = lerp(y + 24 * math.cos(lt * 1.1 + y), ty, u)
    rot = (1 - u) * (lt * 40 + x)
    c.save(); c.translate(fx, fy); c.rotate(rot)
    if kind == "pen":
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-70, -10, 140, 20), 8, 8), P((60, 110, 220))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-70, -10, 140, 20), 8, 8), P(INK, stroke=4))
    elif kind == "cup":
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-34, -40, 68, 80), 10, 10), P((240, 240, 236))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-34, -40, 68, 80), 10, 10), P(INK, stroke=4))
    else:
        c.drawRect(skia.Rect.MakeXYWH(-50, -36, 100, 72), P((230, 90, 70))); c.drawRect(skia.Rect.MakeXYWH(-50, -36, 100, 72), P(INK, stroke=4))
    c.restore()


def helmet(c, j):
    hx, hy = j["head"]; R = j["R"]
    c.drawCircle(hx, hy, R * 1.28, P((190, 225, 255), 0.25)); c.drawCircle(hx, hy, R * 1.28, P((230, 236, 244), stroke=R * 0.12)); c.drawCircle(hx, hy, R * 1.28, P(INK, stroke=5))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    j = put_dog(c, cam, *P_D, t, burrs=1.0, shake=0.0)
    ring(c, cam, (P_D[0] - 0.05, 0.42, P_D[1]), lt + 0.3, 0.12)


def d_velcro(c, lt, d, t, cam):
    pop_text(c, "VELCRO", 540, 560, t - wt(0, 12) + 0.05, 130, YELLOW, 0.0, -0.05)


def d_walk(c, lt, d, t, cam):
    dx = lt * 0.25
    put(GEORGE, c, cam, A_G[0] + dx, A_G[1], t, expr="smile", walk=t * 6, arms=(20, 10, 20, 10), look=(0.5, 0))
    put_dog(c, cam, A_D[0] + dx * 1.6, A_D[1], t, run=1.0)
    chip_in(c, "SWITZERLAND · 1941", 560, lt, 52)


def d_george(c, lt, d, t, cam):
    put(GEORGE, c, cam, *A_G, t, expr="smile", arms=(20, 10, 60, 90), look=(0.5, 0))
    if t > wt(1, 3) - 0.1: chip_in(c, "GEORGE DE MESTRAL · ENGINEER", 330, t - wt(1, 3) + 0.1, 42)


def d_run(c, lt, d, t, cam):
    x = lerp(-2.6, 0.8, clamp(lt / 1.6))
    put_dog(c, cam, x, -1.9 + 0.4, t, run=1.0, burrs=clamp(lt / 1.6) * 0.5)


def d_burrs(c, lt, d, t, cam):
    k = clamp((t - BURRS_T0()) / 0.9)
    put_dog(c, cam, *P_D, t, burrs=k, shake=0.3)
    if t > wt(2, 7) - 0.05: pop_text(c, "BURRS!", 540, 560, t - wt(2, 7) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_pants(c, lt, d, t, cam):
    j = put(GEORGE, c, cam, *P_G, t, expr="worried", arms=(20, 10, 30, 30), look=(0.2, 0.6), sweat=0.4)
    pants_burrs(c, j, 4 + int(8 * clamp((t - wt(3, 3)) / 1.2)))
    for i, (k_, s_) in enumerate(((3, "STUCK"), (4, "EVERYWHERE"))):
        if t > wt(3, k_) - 0.05: pop_text(c, s_, 540, 250 + i * 95, t - wt(3, k_) + 0.05, 74, WHITE, 0.0, -0.04)
    if t > wt(3, 8) - 0.05: pop_text(c, "EVEN HIS PANTS", 540, 1250, t - wt(3, 8) + 0.05, 76, YELLOW, 0.0, -0.04)


def d_pull(c, lt, d, t, cam):
    j = put(GEORGE, c, cam, *P_G, t, expr="flat", arms=(20, 10, 60, 40), look=(-0.4, 0.4))
    put_dog(c, cam, *P_D, t, burrs=1.0)
    if t > wt(4, 4): pop_text(c, "PULL OFF?", 540, 560, t - wt(4, 4), 84, WHITE, 0.0, -0.04)


def d_scope(c, lt, d, t, cam):
    ring(c, cam, (0.9, 1.05, -2.3), lt, 0.25)
    pop_text(c, "MICROSCOPE", 540, 560, t - wt(4, 10) + 0.05, 96, YELLOW, 0.0, -0.05)


def d_hooks(c, lt, d, t, cam):
    if t > wt(5, 6) - 0.15:
        ring(c, cam, (0.15, 1.28, -0.5), t - wt(5, 6) + 0.15, 0.14)
        pop_text(c, "HOOKS!", 540, 560, t - wt(5, 6) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_loops(c, lt, d, t, cam):
    if t > wt(6, 4) - 0.05: pop_text(c, "LOOPS", 540, 560, t - wt(6, 4) + 0.05, 120, (120, 210, 255), 0.0, -0.05)
    if t > wt(6, 1): chip_in(c, "HOOK + LOOP = GRIP", 1180, t - wt(6, 1), 46, 0.6)


def d_strip(c, lt, d, t, cam):
    if t > wt(7, 3) - 0.1: chip_in(c, "HOOKS", 430, t - wt(7, 3) + 0.1, 52)
    if t > wt(7, 8) - 0.1: chip_in(c, "LOOPS", 1250, t - wt(7, 8) + 0.1, 52)
    if t > wt(7, 10) - 0.05: pop_text(c, "STUCK!", 540, 600, t - wt(7, 10) + 0.05, 130, YELLOW, 0.0, -0.06)


def d_laugh(c, lt, d, t, cam):
    for G_, x, e in ((LAUGH1, -0.55, "grin"), (LAUGH2, 0.55, "happy_closed")):
        put(G_, c, cam, x, -1.1, t, expr=e, arms=(30, 40, 40, 120), look=(0, 0), talk=talk(lt, 0.6), hop=0.04 * abs(math.sin(t * 12)))
    if t > wt(8, 1) - 0.05: pop_text(c, "HA HA HA", 540, 470, t - wt(8, 1) + 0.05, 96, WHITE, 0.0, -0.05)
    if t > wt(8, 5) - 0.05: pop_text(c, "FROM WEEDS?", 540, 590, t - wt(8, 5) + 0.05, 84, YELLOW, 0.0, -0.04)


def d_lyon(c, lt, d, t, cam):
    put(GEORGE, c, cam, *F_G, t, expr="smile", arms=(20, 10, 60, 40), look=(0.6, 0))
    put(WEAVER, c, cam, *F_W, t, h=1.65, expr="smile", arms=(60, 30, 20, 10), look=(-0.6, 0), talk=talk(lt, 0.4))
    if t > wt(9, 4) - 0.1: chip_in(c, "LYON, FRANCE · WEAVER", 1180, t - wt(9, 4) + 0.1, 46)
    if t > wt(9, 10) - 0.1:
        yrs = 1945 + int(10 * clamp((t - wt(9, 10) + 0.1) / 0.6))
        pop_text(c, f"~10 YEARS", 540, 470, t - wt(9, 10) + 0.1, 100, YELLOW, 0.0, -0.05)


def d_nylon(c, lt, d, t, cam):
    if t > wt(10, 2) - 0.1: chip_in(c, "NYLON", 430, t - wt(10, 2) + 0.1, 56)
    if t > wt(10, 5) - 0.1:
        a = clamp((t - wt(10, 5) + 0.1) / 0.4)
        c.drawCircle(540, 760, 520, P((255, 170, 80), 0.22 * a, blur=60))
        chip_in(c, "+ HOT LIGHT", 520, t - wt(10, 5) + 0.1, 50)
    if t > wt(10, 9) - 0.05: pop_text(c, "PERFECT HOOKS", 540, 640, t - wt(10, 9) + 0.05, 92, YELLOW, 0.0, -0.05)


def word_card(c, x, y, big, small, lt, hi):
    u = back(clamp(lt / 0.25))
    if u <= 0: return
    c.save(); c.translate(x, y); c.scale(u, u)
    w = 400
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -80, w, 170), 26, 26), P((30, 30, 40), 0.9))
    f = skia.Font(F_CAP, 84); full = f.measureText(big); part = f.measureText(big[:3])
    text(c, big[:3], -full / 2 + part / 2, 10, F_CAP, 84, YELLOW if hi else WHITE)
    text(c, big[3:], -full / 2 + part + f.measureText(big[3:]) / 2, 10, F_CAP, 84, WHITE)
    text(c, small, 0, 64, F_SANS, 36, (200, 200, 210)); c.restore()


def d_name(c, lt, d, t, cam):
    hi = t > wt(11, 10) - 0.3
    if t > wt(11, 7) - 0.1: word_card(c, 540, 500, "VELOURS", "velvet", t - wt(11, 7) + 0.1, hi)
    if t > wt(11, 9) - 0.1: word_card(c, 540, 720, "CROCHET", "hook", t - wt(11, 9) + 0.1, hi)
    if t > wt(11, 10) - 0.05: pop_text(c, "VEL + CRO = VELCRO", 540, 1000, t - wt(11, 10) + 0.05, 74, YELLOW, 0.0, -0.04)


def d_patent(c, lt, d, t, cam):
    put(GEORGE, c, cam, *P_G, t, expr="grin", arms=(20, 10, 150, 30), look=(0, 0))
    put_dog(c, cam, *P_D, t, burrs=0.0)
    if t > wt(12, 5) - 0.25: doc(c, 540, 600, 560, 300, "PATENT", ["HOOK-AND-LOOP", "1955"], t - wt(12, 5) + 0.25)


ITEMS = [(300, 560, "pen"), (800, 520, "cup"), (760, 1180, "book")]


def d_space(c, lt, d, t, cam):
    for x, y, k in ITEMS: floaty(c, x, y, t, k)
    j = put(ASTRO, c, cam, 0.0, 2.6, t, y=-1.05, expr="worried", arms=(80, 30, 100, 40), look=(0.5, -0.3), bob=False)
    helmet(c, j)
    if t > wt(13, 6) - 0.1: pop_text(c, "FLOATING AWAY", 540, 400, t - wt(13, 6) + 0.1, 80, WHITE, 0.0, -0.04)


def d_stick(c, lt, d, t, cam):
    j = put(ASTRO, c, cam, 0.0, 2.6, t, y=-1.05, expr="grin", arms=(60, 30, 60, 30), look=(0.2, 0), bob=False)
    hx, hy = j["head"]; R = j["R"]
    px, py = hx, hy + R * 2.1
    c.drawRect(skia.Rect.MakeXYWH(px - 150, py - 20, 300, 140), P((150, 150, 156))); c.drawRect(skia.Rect.MakeXYWH(px - 150, py - 20, 300, 140), P(INK, stroke=4))
    for i, (x, y, k) in enumerate(ITEMS):
        st = clamp((t - wt(14, 8) - i * 0.15) / 0.3)
        floaty(c, x, y, t, k, st, px - 90 + i * 90, py + 50)
    helmet(c, j)
    if t > wt(14, 6) - 0.1: chip_in(c, "APOLLO · 1960s", 430, t - wt(14, 6) + 0.1, 50)
    if t > wt(14, 13) - 0.05: pop_text(c, "VELCRO!", 540, 560, t - wt(14, 13) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_kid(c, lt, d, t, cam):
    j = put(KID, c, cam, 0.0, -1.0, t, h=1.25, expr="grin", arms=(40, 30, 40, 30), look=(0, 0.4))
    fx, fy = j["feet"]; s = j["s"]
    for dx in (-40, 40):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(fx + dx * s - 36 * s, fy - 34 * s, 72 * s, 20 * s), 6 * s, 6 * s), P((80, 120, 220)))
    for i, (k_, s_) in enumerate(((3, "SHOES"), (4, "JACKETS"))):
        if t > wt(15, k_) - 0.05: chip_in(c, s_, 430 + i * 90, t - wt(15, k_) + 0.05, 52)
    if t > wt(15, 9) - 0.05: pop_text(c, "RRRIP!", 540, 640, t - wt(15, 9) + 0.05, 110, YELLOW, 0.0, -0.06)


def d_end(c, lt, d, t, cam):
    put_dog(c, cam, *P_D, t, burrs=1.0)
    ring(c, cam, (P_D[0] - 0.05, 0.42, P_D[1]), lt, 0.12)
    if t > wt(16, 7) - 0.05: pop_text(c, "WEEDS", 540, 1180, t - wt(16, 7) + 0.05, 100, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
PRESS = lambda t: clamp((t - wt(6, 1)) / 0.8)
SPRESS = lambda t: clamp((t - wt(7, 9)) / 0.35)
SHOTS = [
    S(0.0, "parlor", DOGC, PARLOR(), d_hook),
    S(wt(0, 7) - 0.05, "burr", BUR, L(press=0), d_velcro),
    S(wt(1, 0) - 0.05, "alps", AW, L(burrs=1), d_walk),
    S(wt(1, 3) - 0.05, "alps", close(*A_G, dist=4.2, side=0.3), L(burrs=1), d_george),
    S(wt(1, 10) - 0.05, "alps", AW, L(burrs=1), d_run),
    S(wt(2, 0) - 0.05, "parlor", DOGC, PARLOR(), d_burrs),
    S(wt(3, 0) - 0.05, "parlor", close(*P_G, dist=4.0, side=-0.3, h=0.8), PARLOR(), d_pants),
    S(wt(4, 0) - 0.05, "parlor", PW, PARLOR(), d_pull),
    S(wt(4, 7) - 0.05, "parlor", SCOPE, PARLOR(scope=True), d_scope),
    S(wt(5, 0) - 0.05, "burr", HOOKC, L(press=0), d_hooks),
    S(wt(6, 0) - 0.05, "burr", BUR, L(press=PRESS), d_loops),
    S(wt(7, 0) - 0.05, "burr", STRIPC, L(strip=True, press=SPRESS), d_strip),
    S(wt(8, 0) - 0.05, "parlor", PW, PARLOR(), d_laugh),
    S(wt(9, 0) - 0.05, "factory", FACT, L(label="LYON · 1940s", rolls=0), d_lyon),
    S(wt(10, 0) - 0.05, "burr", STRIPC, L(strip=True, press=0), d_nylon),
    S(wt(11, 0) - 0.05, "burr", STRIPC, L(strip=True, press=1), d_name),
    S(wt(12, 0) - 0.05, "parlor", PW, PARLOR(), d_patent),
    S(wt(13, 0) - 0.05, "globe", GLC, L(boxes=False), d_space),
    S(wt(14, 0) - 0.05, "globe", GLC, L(boxes=False), d_stick),
    S(wt(15, 0) - 0.05, "classroom", CLS, L(dough=0), d_kid),
    S(wt(16, 0) - 0.05, "parlor", DOGC, PARLOR(), d_end),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("A DOG'S WALK", "INVENTED THIS")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=23)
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
    sfx(wt(0, 12), "shimmer-medium-bright", -12)
    sfx(wt(2, 7), "pop-medium-in", -10)
    sfx(wt(3, 8), "pop-small-in", -10)
    sfx(wt(4, 10), "tone-ding-high", -14)
    sfx(wt(5, 6), "pop-medium-in", -10)
    sfx(wt(6, 4), "pop-small-in", -10)
    sfx(wt(7, 10), "cinematic-slam-big", -16)
    sfx(wt(8, 1), "celebration-popper", -20)
    sfx(wt(9, 10), "data-countup-short", -14)
    sfx(wt(10, 9), "pop-medium-in", -12)
    sfx(wt(11, 10), "shimmer-medium-bright", -12)
    sfx(wt(12, 5), "tone-ding-high", -14)
    sfx(wt(14, 8), "pop-small-in", -10)
    sfx(wt(14, 13), "celebration-popper", -14)
    sfx(wt(15, 9), "whoosh-fast-medium", -10)
    sfx(wt(16, 7), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep11_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep11.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
