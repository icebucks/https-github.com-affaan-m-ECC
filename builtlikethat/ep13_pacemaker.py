"""Wait, That's Why?! #13 – The pacemaker started with the wrong resistor (Wilson Greatbatch, 1956).   python3 ep13_pacemaker.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep13_lines import LINES
from voice import narrate

NAME = "BLT13_Pacemaker"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep13")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep13")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

GB = Guy(hair="side", hcol=(58, 46, 38), suit=(238, 238, 232), shirt=WHITE, tie=(60, 74, 120), glasses=True, seed=151)
CHARD = Guy(hair="side", hcol=(40, 34, 30), suit=(120, 176, 156), shirt=(150, 196, 178), tie=None, collar=False, pants=(120, 176, 156), seed=153)
CROWD = [Guy(hair=h, hcol=hc, suit=su, tie=None, collar=False, seed=160 + i, **kw) for i, (h, hc, su, kw) in enumerate([
    ("side", (90, 60, 40), (210, 90, 80), {}), ("long", (40, 30, 26), (90, 140, 200), dict(dress=True)), ("curly", (30, 24, 20), (230, 180, 70), dict(skin=(150, 105, 75))),
    ("side", (200, 200, 205), (110, 110, 120), dict(glasses=True)), ("long", (170, 90, 40), (120, 180, 120), dict(dress=True))])]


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
GB_P = (-0.15, -1.3)                                    # Greatbatch behind the bench
CH_P = (1.05, -1.3)                                     # Chardack
SCR = (0.62, 1.27, -0.518)                              # scope screen centre (r 0.13)
DEVP = (0.35, 1.085, -0.25)                              # pacemaker centre
BOXP, SLOT = (-0.6, 1.07, -0.55), (-0.15, 1.06, -0.5)
LABW = (([0.25, 1.65, 3.0], [0.05, 1.25, -0.9], 50), ([0.1, 1.6, 2.6], [0.05, 1.25, -0.9], 50))
LABM = (([0.3, 1.5, 2.1], [0.3, 1.3, -0.9], 45), ([0.2, 1.5, 1.85], [0.3, 1.3, -0.9], 45))
BOXC = (([-0.45, 1.5, 0.95], [-0.45, 1.08, -0.52], 40), ([-0.43, 1.45, 0.8], [-0.45, 1.08, -0.52], 40))
RESC = (([-0.15, 1.13, 0.2], [-0.15, 1.06, -0.5], 40), ([-0.16, 1.12, 0.08], [-0.15, 1.06, -0.5], 40))
SCOPEC = (([0.62, 1.3, 0.3], [0.62, 1.27, -0.52], 40), ([0.6, 1.29, 0.18], [0.62, 1.27, -0.52], 40))
DEVC = (([0.35, 1.1, 0.4], [0.35, 1.085, -0.25], 40), ([0.34, 1.1, 0.3], [0.35, 1.085, -0.25], 40))
LABM2 = (([0.5, 1.55, 2.9], [0.45, 1.3, -0.9], 45), ([0.4, 1.55, 2.6], [0.45, 1.3, -0.9], 45))
GBC = close(*GB_P, dist=4.0, side=0.3, h=1.5)
STREET = (([0.0, 1.7, 6.0], [0.4, 1.6, -2.0], 50), ([0.25, 1.65, 5.4], [0.4, 1.6, -2.0], 50))
PACE = lambda **kw: L(**dict(dict(year="1956", rp=1, bands="1M", on=0, dev=0, modern=False, glow=0, hero=True, barn=False), **kw))
BEAT = 0.85
def beat(t, ph=0.0): u = ((t + ph) % BEAT) / BEAT; return math.exp(-u * 9)


def chip_in(c, s, y, lt, size=56, delay=0.0, x=540, bg=(30, 30, 40)):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, x, y, size * u, bg=bg)


def ring(c, cam, p, lt, r=0.09, col=YELLOW, a=1.0):
    sx, sy, ppm = cam.project(p)
    u = back(clamp(lt / 0.25))
    if u > 0: c.drawCircle(sx, sy, ppm * r * u * (1 + 0.06 * math.sin(lt * 8)), P(col, 0.95 * a, stroke=9))


def heart(c, x, y, r, col, a=1.0, outline=True):
    p = skia.Path(); p.moveTo(x, y + r * 0.95)
    p.cubicTo(x - r * 1.6, y - r * 0.1, x - r * 0.9, y - r * 1.35, x, y - r * 0.45)
    p.cubicTo(x + r * 0.9, y - r * 1.35, x + r * 1.6, y - r * 0.1, x, y + r * 0.95); p.close()
    c.drawPath(p, P(col, a))
    if outline: c.drawPath(p, P(INK, a, stroke=max(3, r * 0.08)))


def scope_trace(c, cam, mode, t):
    sx, sy, ppm = cam.project(SCR); r = ppm * 0.13
    c.save(); cp = skia.Path(); cp.addCircle(sx, sy, r * 0.97); c.clipPath(cp, doAntiAlias=True)
    for k in range(-3, 4):
        c.drawLine(sx + k * r / 3.5, sy - r, sx + k * r / 3.5, sy + r, P((90, 200, 120), 0.18, stroke=max(1, r * 0.01)))
        c.drawLine(sx - r, sy + k * r / 3.5, sx + r, sy + k * r / 3.5, P((90, 200, 120), 0.18, stroke=max(1, r * 0.01)))
    pts = []
    for i in range(121):
        u = i / 120; x = sx - r + 2 * r * u
        if mode == "noise": v = 0.08 * math.sin(u * 37 + t * 9) + 0.05 * math.sin(u * 71 - t * 13)
        else:
            ph = (t * 1.0 - u * 1.6) % BEAT
            v = 0.75 * math.exp(-((ph - 0.05) / 0.018) ** 2) - 0.22 * math.exp(-((ph - 0.1) / 0.02) ** 2) + 0.12 * math.exp(-((ph - 0.32) / 0.05) ** 2)
        pts.append((x, sy - v * r * 0.8))
    path = skia.Path(); path.moveTo(*pts[0])
    for p_ in pts[1:]: path.lineTo(*p_)
    c.drawPath(path, P((120, 255, 150), 0.35, stroke=max(3, r * 0.07))); c.drawPath(path, P((200, 255, 210), 1, stroke=max(2, r * 0.025)))
    c.restore()


def card(c, x, y, w, h, lt, bg=(250, 247, 238)):
    u = back(clamp(lt / 0.3))
    if u <= 0: return 0
    c.save(); c.translate(x, y); c.scale(u, u)
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 36, 36)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 + 12, -h / 2 + 14, w, h), 36, 36), P((0, 0, 0), 0.25))
    c.drawRRect(rr, P(bg)); c.drawRRect(rr, P(INK, stroke=6)); return u


def heart_card(c, lt, t, blocked_t):
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.45 * clamp(lt / 0.3)))
    if not card(c, 540, 860, 760, 700, lt): return
    blocked = t > blocked_t
    rate = 0.85 if not blocked else 2.2
    b = math.exp(-(((t) % rate) / rate) * 7)
    heart(c, 0, 30, 230 * (1 + 0.06 * b), (226, 72, 72))
    path = [(-40, -150), (-20, -40), (0, 60), (0, 170)]
    for i in range(3): c.drawLine(*path[i], *path[i + 1], P((255, 236, 150), 0.9, stroke=10))
    u = (t % 0.9) / 0.9
    if blocked: u = min(u, 0.48)
    seg = min(2, int(u * 3)); f = u * 3 - seg
    px, py = lerp(path[seg][0], path[seg + 1][0], f), lerp(path[seg][1], path[seg + 1][1], f)
    c.drawCircle(px, py, 22, P((255, 245, 120))); c.drawCircle(px, py, 22, P(INK, stroke=5))
    text(c, "ELECTRIC SIGNAL", 0, -250, F_CAP, 50, INK)
    if blocked:
        k = back(clamp((t - blocked_t) / 0.25))
        c.save(); c.translate(0, -10); c.scale(k, k)
        c.drawLine(-50, -50, 50, 50, P((200, 30, 30), stroke=22)); c.drawLine(-50, 50, 50, -50, P((200, 30, 30), stroke=22)); c.restore()
        text(c, "BLOCKED", 0, 310, F_CAP, 72, (200, 30, 30), k)
    c.restore()


def xray_card(c, lt, t):
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.45 * clamp(lt / 0.3)))
    if not card(c, 540, 860, 760, 760, lt, bg=(22, 34, 58)): return
    for k in range(5):
        y = -170 + k * 70
        for sd in (-1, 1):
            p = skia.Path(); p.moveTo(sd * 20, y); p.quadTo(sd * 260, y - 40, sd * 290, y + 80)
            c.drawPath(p, P((170, 200, 235), 0.55, stroke=14))
    c.drawLine(0, -230, 0, 160, P((170, 200, 235), 0.6, stroke=20))
    b = beat(t)
    heart(c, 40, 70, 120 * (1 + 0.08 * b), (230, 90, 100), 0.9)
    dx, dy = -170, -190
    p = skia.Path(); p.moveTo(dx + 20, dy + 20); p.cubicTo(dx + 140, dy + 30, -10, dy + 120, 40, 60)
    c.drawPath(p, P((120, 170, 255), stroke=8))
    c.drawCircle(dx, dy, 52, P((200, 220, 160))); c.drawCircle(dx, dy, 52, P(INK, stroke=6))
    for k in range(5):
        a = k * 1.2566; c.drawCircle(dx + math.cos(a) * 28, dy + math.sin(a) * 28, 11, P((150, 156, 166)))
    w = ((t % BEAT) / BEAT)
    c.drawCircle(dx, dy, 52 + w * 90, P((140, 255, 170), 0.8 * (1 - w), stroke=8))
    text(c, "1960", 0, -300, F_CAP, 64, (255, 220, 120))
    c.restore()


def battery_card(c, lt, t, fill_t0):
    if not card(c, 540, 820, 560, 300, lt): return
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-210, -80, 380, 160), 24, 24), P(INK, stroke=10))
    c.drawRect(skia.Rect.MakeXYWH(172, -36, 34, 72), P(INK))
    f = clamp((t - fill_t0) / 2.5)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-196, -66, 352 * max(0.05, f), 132), 16, 16), P((90, 200, 110)))
    text(c, "Li", -20, 26, F_CAP, 84, WHITE, 1, stroke=10, scol=INK)
    c.restore()


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    ring(c, cam, DEVP, lt + 0.3, 0.075, YELLOW)
    if t > wt(0, 13) - 0.05: pop_text(c, "MISTAKE", 540, 1220, t - wt(0, 13) + 0.05, 110, YELLOW, 0.0, -0.05)


def gb(c, cam, t, **kw):
    kw.setdefault("expr", "smile"); kw.setdefault("look", (0.2, 0.5)); kw.setdefault("arms", (40, 60, 40, 60))
    return put(GB, c, cam, *GB_P, t, **kw)


def d_1956(c, lt, d, t, cam):
    scope_trace(c, cam, "noise", t)
    gb(c, cam, t, look=(0.6, 0.4))
    if t > wt(1, 0) - 0.1: chip_in(c, "1956 · BUFFALO, NEW YORK", 560, t - wt(1, 0) + 0.1, 50)
    if t > wt(1, 5) - 0.1: chip_in(c, "WILSON GREATBATCH", 1180, t - wt(1, 5) + 0.1, 54, bg=(40, 70, 120))
    if t > wt(1, 11) - 0.1: chip_in(c, "GOAL: RECORD HEARTBEATS", 650, t - wt(1, 11) + 0.1, 46)


RP2 = lambda t: ease(clamp((t - wt(2, 9)) / max(0.3, wt(2, 12) - wt(2, 9))))


def d_box(c, lt, d, t, cam):
    if t > wt(2, 4) - 0.1: chip_in(c, "PARTS BOX", 560, t - wt(2, 4) + 0.1, 50)
    if t > wt(2, 8) - 0.1: chip_in(c, "1 TINY RESISTOR", 650, t - wt(2, 8) + 0.1, 50)
    if t > wt(2, 12) - 0.05: pop_text(c, "WRONG ONE!", 540, 1220, t - wt(2, 12) + 0.05, 110, (255, 110, 90), 0.0, -0.05)


def d_res(c, lt, d, t, cam):
    if t > wt(3, 0) - 0.1: chip_in(c, "NEEDED: 10,000 Ω", 560, t - wt(3, 0) + 0.1, 54)
    if t > wt(3, 1) - 0.1: chip_in(c, "GRABBED: 1,000,000 Ω", 660, t - wt(3, 1) + 0.1, 54, bg=(150, 40, 40))
    if t > wt(3, 3) - 0.05: pop_text(c, "×100", 540, 1220, t - wt(3, 3) + 0.05, 150, YELLOW, 0.0, -0.06)


ON4 = lambda t: clamp((t - wt(4, 1)) / 0.4)


def d_on(c, lt, d, t, cam):
    if t > wt(4, 1): scope_trace(c, cam, "beat", t)
    shock = t > wt(4, 8)
    gb(c, cam, t, expr="shock" if shock else "smile", look=(0.7, 0.4), arms=(40, 60, 70, 40) if not shock else (160, 30, 160, 30))
    if shock: pop_text(c, "?!", 760, 600, t - wt(4, 8), 150, YELLOW, 0.0, 0.1)


def d_scope(c, lt, d, t, cam):
    scope_trace(c, cam, "beat", t)
    for k, s_ in enumerate(("PULSE", "PAUSE", "PULSE", "PAUSE")):
        if wt(5, k) - 0.05 < t < wt(5, k + 1) - 0.05 + (0.3 if k == 3 else 0):
            pop_text(c, s_, 540, 560, t - wt(5, k) + 0.05, 100, WHITE if k % 2 else (140, 255, 170), 0.0, -0.04)
    if t > wt(5, 7) - 0.1:
        u = back(clamp((t - wt(5, 7) + 0.1) / 0.25)); b = beat(t)
        heart(c, 540, 1180, 80 * u * (1 + 0.1 * b), (226, 72, 72))
        pop_text(c, "HEARTBEAT!", 540, 1330, t - wt(5, 7) + 0.1, 96, YELLOW, 0.0, -0.04)


def d_making(c, lt, d, t, cam):
    gb(c, cam, t, expr="shock" if t < wt(6, 5) else "grin", look=(0.5, 0.2), arms=(40, 60, 40, 60))
    if t > wt(6, 2) - 0.1: chip_in(c, "RECORDING ✗", 560, t - wt(6, 2) + 0.1, 56, bg=(120, 50, 50))
    if t > wt(6, 7) - 0.1: chip_in(c, "MAKING A HEARTBEAT ✓", 660, t - wt(6, 7) + 0.1, 56, bg=(40, 110, 60))


def d_heart(c, lt, d, t, cam):
    gb(c, cam, t, look=(0.6, 0.4))
    heart_card(c, lt, t, wt(7, 12))


def d_barn(c, lt, d, t, cam):
    scope_trace(c, cam, "beat", t)
    gb(c, cam, t, expr="smile", look=(0.6, 0.4), arms=(40, 60, 60, 80))
    if t > wt(8, 8) - 0.1: chip_in(c, "HIS BARN WORKSHOP", 560, t - wt(8, 8) + 0.1, 54)


WALK9 = lambda t: clamp((t - wt(9, 0) + 0.2) / 1.0)
DEV9 = lambda t: back(clamp((t - wt(9, 7)) / 0.4))


def d_chardack(c, lt, d, t, cam):
    scope_trace(c, cam, "beat", t)
    gb(c, cam, t, expr="grin", look=(0.8, 0.3), arms=(40, 60, 60, 80))
    w = WALK9(t)
    put(CHARD, c, cam, lerp(2.0, CH_P[0], ease(w)), CH_P[1], t, expr="smile", look=(-0.7, 0.3), walk=t * 6 if w < 1 else None, arms=(20, 10, 20, 10))
    if t > wt(9, 1) - 0.1: chip_in(c, "SURGEON WILLIAM CHARDACK", 560, t - wt(9, 1) + 0.1, 48, bg=(40, 110, 90))
    if t > wt(9, 10) - 0.15: ring(c, cam, (DEVP[0], 1.062, DEVP[2]), t - wt(9, 10) + 0.15, 0.1)
    if t > wt(9, 10) - 0.05: pop_text(c, "SMALL ENOUGH!", 540, 1220, t - wt(9, 10) + 0.05, 96, YELLOW, 0.0, -0.04)


def d_1960(c, lt, d, t, cam):
    xray_card(c, lt, t)
    if t > wt(10, 2) - 0.1: chip_in(c, "FIRST PATIENTS", 400, t - wt(10, 2) + 0.1, 54, bg=(40, 70, 120))
    if t > wt(10, 10) - 0.05: pop_text(c, "IT WORKED!", 540, 1340, t - wt(10, 10) + 0.05, 120, (140, 255, 170), 0.0, -0.05)


def d_batt(c, lt, d, t, cam):
    if t > wt(11, 6) - 0.25: battery_card(c, t - wt(11, 6) + 0.25, t, wt(11, 7))
    if t > wt(11, 6) - 0.1: chip_in(c, "LONG-LIFE LITHIUM BATTERY", 560, t - wt(11, 6) + 0.1, 48)
    if t > wt(11, 12) - 0.05: pop_text(c, "RUNS FOR YEARS", 540, 1220, t - wt(11, 12) + 0.05, 100, YELLOW, 0.0, -0.04)


WALKERS = [(-1.1, 0.2, 0.16, 0), (-0.35, 0.9, 0.14, 1), (0.45, 0.35, 0.15, 2), (1.15, 1.0, 0.12, 3), (1.6, 0.0, 0.13, 4)]


def d_street(c, lt, d, t, cam):
    order = sorted(WALKERS, key=lambda w: w[1])
    for x0, z, sp, k in order:
        x = x0 + sp * lt
        j = put(CROWD[k], c, cam, x, z, t, y=0.12, expr="smile", walk=t * 3.2 + k * 0.3, arms=(20, 10, 20, 10), look=(0.6, 0))
        hx, hy = lerp(j["head"][0], j["feet"][0], 0.42), lerp(j["head"][1], j["feet"][1], 0.42)
        heart(c, hx + 6 * j["s"], hy, 24 * j["s"] * (1 + 0.18 * beat(t, k * 0.21)), (230, 60, 70), 0.95)
    if t > wt(12, 1) - 0.05: pop_text(c, "MILLIONS", 540, 560, t - wt(12, 1) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_end(c, lt, d, t, cam):
    ring(c, cam, DEVP, lt, 0.075, YELLOW)
    if t > wt(13, 3) - 0.05: pop_text(c, "ONE WRONG PART", 540, 1220, t - wt(13, 3) + 0.05, 100, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
GLOW = lambda t: beat(t)
SHOTS = [
    S(0.0, "pacer", DEVC, PACE(modern=True, glow=GLOW, hero=False), d_hook),
    S(wt(1, 0) - 0.05, "pacer", LABW, PACE(on=0.6, hero=False), d_1956),
    S(wt(2, 0) - 0.05, "pacer", BOXC, PACE(rp=RP2), d_box),
    S(wt(3, 0) - 0.05, "pacer", RESC, PACE(), d_res),
    S(wt(4, 0) - 0.05, "pacer", LABM, PACE(on=ON4), d_on),
    S(wt(5, 0) - 0.05, "pacer", SCOPEC, PACE(on=1), d_scope),
    S(wt(6, 0) - 0.05, "pacer", GBC, PACE(on=1), d_making),
    S(wt(7, 0) - 0.05, "pacer", LABW, PACE(on=1), d_heart),
    S(wt(8, 0) - 0.05, "pacer", LABW, PACE(on=1, barn=True, year="1958"), d_barn),
    S(wt(9, 0) - 0.05, "pacer", LABM2, PACE(on=1, barn=True, year="1959", dev=DEV9), d_chardack),
    S(wt(10, 0) - 0.05, "pacer", DEVC, PACE(on=1, barn=True, year="1960", dev=1, glow=GLOW), d_1960),
    S(wt(11, 0) - 0.05, "pacer", DEVC, PACE(modern=True, glow=GLOW, hero=False), d_batt),
    S(wt(12, 0) - 0.05, "signal", STREET, L(lit="g", cb=0, flip=0, smash=0, irish=False, many=False), d_street),
    S(wt(13, 0) - 0.05, "pacer", DEVC, PACE(modern=True, glow=GLOW, hero=False), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("A MISTAKE", "BUILT THIS")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=31)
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
    sfx(wt(0, 13), "pop-medium-in", -10)
    sfx(wt(1, 0), "tone-ding-high", -16)
    sfx(wt(2, 12), "cinematic-slam-big", -18)
    sfx(wt(3, 3), "data-countup-short", -14)
    sfx(wt(4, 1), "pop-small-in", -8)
    sfx(wt(4, 8), "shimmer-medium-bright", -14)
    for k_ in range(4): sfx(wt(5, k_), "pop-small-in", -10)
    sfx(wt(5, 7), "tone-ding-high", -12)
    sfx(wt(6, 7), "shimmer-medium-bright", -12)
    sfx(wt(7, 12), "cinematic-slam-big", -18)
    sfx(wt(8, 8), "pop-medium-in", -12)
    sfx(wt(9, 10), "pop-medium-in", -10)
    sfx(wt(10, 10), "celebration-popper", -14)
    sfx(wt(11, 12), "data-countup-short", -14)
    sfx(wt(12, 1), "pop-medium-in", -10)
    sfx(wt(13, 7), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep13_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep13.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
