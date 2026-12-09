"""Wait, That's Why?! #3 – the microwave was invented by a melted candy bar (and paid $2).   python3 ep03_microwave.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep03_lines import LINES
from voice import narrate

NAME = "BLT03_Microwave"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep03")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep03")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

PERCY = Guy(hair="side", hcol=(150, 146, 140), suit=(122, 92, 62), tie=(60, 120, 80), glasses=True, seed=21)
HANK = Guy(hair="curly", hcol=(48, 38, 34), suit=(236, 238, 242), tie=(40, 92, 176), seed=23)
KIDP = Guy(hair="side", hcol=(120, 84, 50), suit=(122, 92, 62), tie=None, seed=25)
MOM = Guy(hair="long", hcol=(176, 96, 52), suit=(226, 112, 150), dress=True, collar=False, seed=5)
KH = 1.25
GOO = (96, 56, 32)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, h=1.75, hop=0.0, **kw):
    sx, sy, s = place(cam, x, z, height=h)
    j = G.draw(c, sx, sy - hop * s, s, t, **kw); j["s"] = s; j["feet"] = (sx, sy)
    return j


def pop_text(c, s, x, y, lt, size=80, col=YELLOW, delay=0.0, rot=0):
    u = back(clamp((lt - delay) / 0.25))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    text(c, s, 0, 0, F_CAP, size, col, 1, stroke=size * 0.16, scol=(10, 10, 14)); c.restore()


def goo(c, j, k):
    """melted chocolate on the right trouser pocket, k = 0..1"""
    if k <= 0: return
    s = j["s"]; x, y = j["feet"]; px, py = x + 34 * s, y - 150 * s
    c.drawOval(skia.Rect.MakeXYWH(px - 26 * s * k, py - 18 * s * k, 52 * s * k, 40 * s * k), P(GOO))
    for i, dx in enumerate((-14, 2, 16)):
        L = (24 + 18 * i) * s * k
        c.drawLine(px + dx * s * k, py, px + dx * s * k, py + L, P(GOO, stroke=10 * s * k))
        c.drawCircle(px + dx * s * k, py + L, 7 * s * k, P(GOO))


def bill(c, j, lt, scale=1.0):
    s = j["s"] * scale; hx, hy = j["head"][0], j["head"][1] + j["R"] * 1.55
    c.save(); c.translate(hx, hy); c.rotate(-4 + 3 * math.sin(lt * 3))
    rrect(c, -150 * s, -62 * s, 300 * s, 124 * s, 12 * s, (150, 200, 140))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-150 * s, -62 * s, 300 * s, 124 * s), 12 * s, 12 * s), P((60, 110, 60), stroke=5 * s))
    text(c, "$2", 0, 32 * s, F_CAP, 92 * s, (40, 90, 40))
    c.restore()


def egg_face(c, j, k=1.0):
    hx, hy, R = j["head"][0], j["head"][1], j["R"]
    for (dx, dy, r, col) in ((-0.3, 0.1, 0.42, (255, 255, 255)), (0.25, -0.25, 0.35, (255, 255, 255)), (-0.2, 0.1, 0.2, (250, 196, 40)), (0.35, 0.3, 0.22, (250, 196, 40))):
        c.drawCircle(hx + dx * R, hy + dy * R, r * R * k, P(col, 0.95))
    for i in range(3):
        c.drawLine(hx + (-0.4 + i * 0.3) * R, hy + 0.3 * R, hx + (-0.4 + i * 0.3) * R, hy + (0.6 + 0.2 * i) * R * k, P((250, 196, 40), stroke=0.08 * R))


def laugh(G, c, cam, x, z, t, side=1, **kw):
    hop = abs(math.sin(t * 13)) * 12
    j = put(G, c, cam, x, z, t, hop=hop, expr="happy_closed", talk=1, arms=(20, 10, 70, 70) if side > 0 else (70, 70, 20, 10), tilt=math.sin(t * 13) * 4, **kw)
    hx, hy = j["head"]; R = j["R"]
    for k in range(2):
        u = (t * 2.2 + k * 0.5) % 1.0
        text(c, "HA!" if k else "HA", hx + side * R * (1.05 + 0.3 * k), hy - R * (0.9 - 0.45 * k) - 30 * u, F_CAP, R * 0.42, YELLOW, 1 - u * 0.6, stroke=R * 0.07)
    return j


def close(x, z, dist=3.2, side=0.25, h=1.3, fov=40, push=0.35, drift=0.12):
    return ([x + side, h + 0.12, z + dist], [x, h, z], fov), ([x + side - drift, h + 0.1, z + dist - push], [x, h, z], fov)


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


PP, HP = (-1.15, -1.2), (1.15, -1.2)       # Percy, Hank in the lab
T_GOO = wt(6, 7)
T_POP = wt(9, 0) - 0.05
T_EGG = wt(11, 1)
def L(**kw): return lambda lt, d, t: dict(dict(t=t), **kw)
def LABS(**kw):
    def f(lt, d, t):
        s = dict(t=t, on=1 if t > wt(5, 0) else 0, pop=round(clamp((t - T_POP) / 1.4), 4) if t > T_POP else 0,
                 egg=round(clamp((t - T_EGG) / 0.6), 4) if t > T_EGG else 0, radarange=t > wt(13, 0) - 0.2)
        s.update(kw); return s
    return f
WIDE = (([0, 1.5, 4.0], [0, 1.1, -1.8], 52), ([0, 1.5, 3.6], [0, 1.1, -1.8], 52))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    j = put(PERCY, c, cam, 0.62, -1.7, t, expr="flat", arms=(50, 70, 50, 70), look=(-0.5, 0))
    bill(c, j, lt)


def d_pocket(c, lt, d, t, cam):
    j = put(PERCY, c, cam, *PP, t, expr="smile", arms=(20, 10, 20, 10), look=(0.6, 0))
    goo(c, j, seg(lt, 0.2, 1.3))


def d_millions(c, lt, d, t, cam):
    for i in range(10):
        u = ((lt * 0.8 + i * 0.137) % 1.0)
        x = 120 + (i * 97) % 840; y = -60 + u * 1500
        c.save(); c.translate(x, y); c.rotate(math.sin(lt * 3 + i) * 25)
        rrect(c, -55, -26, 110, 52, 6, (150, 200, 140)); text(c, "$", 0, 16, F_CAP, 40, (40, 90, 40)); c.restore()
    pop_text(c, "$ MILLIONS", 540, 900, lt, 110, (120, 230, 130), 0.1)


def d_paid(c, lt, d, t, cam):
    j = put(PERCY, c, cam, *PP, t, expr="sad" if lt > 0.5 else "flat", arms=(50, 70, 50, 70), look=(0.3, 0.2))
    bill(c, j, lt, 1.3)


def d_1945(c, lt, d, t, cam):
    put(PERCY, c, cam, *PP, t, expr="smile", arms=(20, 10, 40, 60), look=(0.6, -0.2))
    put(HANK, c, cam, *HP, t, expr="smile", arms=(40, 60, 20, 10), look=(-0.6, -0.2))


def d_name(c, lt, d, t, cam):
    j = put(PERCY, c, cam, *PP, t, expr="grin", talk=talk(lt, 0.3), arms=(20, 10, 40, 60), look=(0.3, 0))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "Percy Spencer", j["head"][0], j["head"][1] - j["R"] * 1.35, 48 * u, bg=(30, 30, 40))


def d_school(c, lt, d, t, cam):
    x = lerp(0.0, 1.2, ease(clamp((lt - 0.3) / 1.2)))
    j = put(KIDP, c, cam, x, -1.4, t, h=KH, expr="sad", walk=t * 1.8 if lt > 0.3 else None, arms=(20, 10, 20, 10), look=(0.8, 0))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "5th grade", 540, 520, 54 * u, bg=(30, 30, 40))


def d_selftaught(c, lt, d, t, cam):
    j = put(PERCY, c, cam, *PP, t, expr="grin", arms=(20, 10, 150, 30), look=(0.3, -0.5))
    for i in range(3): sparkle(c, j["head"][0] + (i - 1) * j["R"] * 1.1, j["head"][1] - j["R"] * 1.45, 26 + 8 * math.sin(lt * 6 + i), 0.95, YELLOW)
    u = back(clamp((lt - 0.2) / 0.25))
    if u > 0: chip(c, "SELF-TAUGHT", 540, 560, 54 * u, bg=(30, 30, 40))


def waves(c, cam, lt, n=4):
    sx, sy, ppm = cam.project((-0.55 + 0.17, 1.14, -2.45 + 0.45))
    for i in range(n):
        u = (lt * 1.2 + i / n) % 1.0
        r = (0.1 + u * 0.9) * ppm
        c.drawArc(skia.Rect.MakeXYWH(sx - r, sy - r, 2 * r, 2 * r), -60, 120, False, P((255, 170, 80), 1 - u, stroke=max(4, ppm * 0.03)))


def d_mag_wide(c, lt, d, t, cam):
    put(PERCY, c, cam, -1.0, -1.55, t, expr="smile", arms=(20, 10, 60, 30), look=(0.7, -0.2))
    if lt > 0.3: waves(c, cam, lt)


def d_mag(c, lt, d, t, cam): waves(c, cam, lt, 5)


def d_goo(c, lt, d, t, cam):
    shocked = t > T_GOO
    j = put(PERCY, c, cam, *PP, t, expr="shock" if shocked else "smile", arms=(20, 10, 40, 40) if shocked else (20, 10, 20, 10), look=(0.2, 0.6 if shocked else 0))
    goo(c, j, clamp((t - wt(6, 2)) / 1.0))
    if shocked: pop_text(c, "GOO?!", j["head"][0] - j["R"] * 0.4, j["head"][1] - j["R"] * 1.35, t - T_GOO, 76, (200, 140, 90), 0, -0.1)


def d_hank_laugh(c, lt, d, t, cam): laugh(HANK, c, cam, *HP, t, side=-1)


def d_pants(c, lt, d, t, cam):
    j = put(PERCY, c, cam, *PP, t, expr="worried", arms=(20, 10, 45 + 10 * math.sin(lt * 9), 30), look=(0.2, 0.7), sweat=0.7)
    goo(c, j, 1)
    laugh(HANK, c, cam, *HP, t, side=-1)


def d_curious(c, lt, d, t, cam):
    j = put(PERCY, c, cam, *PP, t, expr="smug", brow=4, arms=(20, 10, 150, 160), look=(0.6, -0.3))
    goo(c, j, 1)
    pop_text(c, "?", j["head"][0] + j["R"] * 1.15, j["head"][1] - j["R"] * 0.8, lt, 110, YELLOW, 0.15)


def d_pop(c, lt, d, t, cam):
    if t > T_POP:
        for i in range(4):
            u = clamp((t - T_POP - i * 0.22) / 0.4)
            if 0 < u < 1: pop_text(c, "POP!", 260 + (i * 211) % 560, 520 + (i % 2) * 140 - 50 * u, 1, 74, YELLOW, 0, (i % 2 - 0.5) * 0.3)


def d_pop_wide(c, lt, d, t, cam):
    put(PERCY, c, cam, *PP, t, expr="happy_closed" if t > T_POP + 0.2 else "grin", arms=(150, 20, 150, 20) if t > T_POP + 0.3 else (20, 10, 20, 10), look=(0.5, -0.3))
    put(HANK, c, cam, *HP, t, expr="shock" if t > T_POP + 0.2 else "smile", arms=(40, 60, 40, 60), look=(-0.5, -0.3))
    d_pop(c, lt, d, t, cam)


def d_egg(c, lt, d, t, cam):
    pop_text(c, "?", 700, 560, lt, 120, YELLOW, 0.3)


def d_boom(c, lt, d, t, cam):
    hit = t > T_EGG + 0.15
    j = put(HANK, c, cam, 1.1, -1.75, t, expr="shock" if hit else "smile", arms=(60, 80, 60, 80) if hit else (20, 10, 20, 10), look=(-0.8, 0.4))
    if hit: egg_face(c, j, clamp((t - T_EGG - 0.15) / 0.15))
    if t > T_EGG: pop_text(c, "SPLAT!", 380, 560, t - T_EGG, 100, (250, 200, 40), 0, -0.1)


def d_eggface(c, lt, d, t, cam):
    j = put(HANK, c, cam, *HP, t, expr="flat", arms=(20, 10, 20, 10), look=(0, 0), blink=False)
    egg_face(c, j)


def d_cook(c, lt, d, t, cam):
    j = put(PERCY, c, cam, *PP, t, expr="grin", arms=(150, 20, 150, 20), look=(0.3, -0.3))
    goo(c, j, 1)
    u = clamp(lt / 0.3)
    for i in range(5): sparkle(c, j["head"][0] + math.cos(i * 1.26 + lt) * j["R"] * 1.5, j["head"][1] + math.sin(i * 1.26 + lt) * j["R"] * 1.2, 26, u, YELLOW)


def d_radarange(c, lt, d, t, cam):
    j = put(PERCY, c, cam, -1.55, -1.6, t, expr="grin", arms=(20, 10, 70, 20), look=(-0.6, -0.2))
    u = clamp((lt - 0.4) / 0.4)
    if u > 0:
        x0, y0, _ = cam.project((-2.05, 0.0, -1.85)); x1, y1, _ = cam.project((-2.05, 1.8, -1.85))
        c.drawLine(x0, y0, x0, y0 + (y1 - y0) * u, P(YELLOW, stroke=8))
        for yy in (y0, y0 + (y1 - y0) * u): c.drawLine(x0 - 20, yy, x0 + 20, yy, P(YELLOW, stroke=8))
        if u > 0.95: pop_text(c, "6 FT", x0 - 70, (y0 + y1) / 2, lt - 0.8, 70, YELLOW)


def d_pounds(c, lt, d, t, cam):
    if t > wt(13, 10) - 0.1: pop_text(c, "750 LBS", 540, 520, t - wt(13, 10) + 0.1, 120, YELLOW, 0, -0.06)


def d_kitchen(c, lt, d, t, cam):
    put(MOM, c, cam, 0.85, -1.4, t, expr="smile", arms=(20, 10, 60, 30), look=(-0.6, -0.2))


def d_ding(c, lt, d, t, cam):
    if lt > 0.5: pop_text(c, "DING!", 760, 560, lt - 0.5, 90, YELLOW, 0, 0.15)


def d_percy_q(c, lt, d, t, cam):
    put(PERCY, c, cam, 0.62, -1.7, t, expr="smile", arms=(20, 10, 20, 10), look=(-0.4, 0))


def d_two(c, lt, d, t, cam):
    j = put(PERCY, c, cam, 0.62, -1.7, t, expr="sad", arms=(50, 70, 50, 70), look=(-0.2, 0.3))
    bill(c, j, lt, 1.3)
    if t > wt(15, 9) - 0.1: pop_text(c, "$2", 540, 560, t - wt(15, 9) + 0.1, 170, (120, 230, 130), 0, -0.08)


def d_end(c, lt, d, t, cam):
    j = put(HANK, c, cam, *HP, t, expr="flat", arms=(20, 10, 20, 10), look=(0, 0), blink=False)
    egg_face(c, j)
    if lt > 0.7: pop_text(c, "...", j["head"][0] + j["R"] * 1.1, j["head"][1] - j["R"] * 0.9, lt - 0.7, 80, WHITE)


# ------------------------------------------------------------------ shots
KIT_MW = (([0.4, 1.45, 1.9], [0.3, 1.15, -2.6], 46), ([0.38, 1.42, 1.6], [0.3, 1.15, -2.6], 46))
PERCY_C = close(*PP, dist=2.9, side=0.35)
HANK_C = close(*HP, dist=2.9, side=-0.35)
SHOTS = [
    S(0.0, "kitchen", KIT_MW, L(on=1), d_hook),
    S(wt(0, 2) - 0.05, "lab", close(*PP, dist=1.6, side=0.25, h=0.85, fov=40, push=0.2), LABS(on=0), d_pocket),
    S(wt(1, 0) - 0.05, "factory", (([0, 1.8, 6.8], [0, 3.0, -4], 52), ([0, 1.8, 6.0], [0, 3.2, -4], 52)), L(rolls=0, label="RAYTHEON", sign=round(back(clamp((wt(1, 0) - 0.05) * 0 + 1)), 3))),
    S(wt(1, 3) - 0.05, "factory", (([0, 4.2, 1.0], [0, 5.2, -7.6], 44), ([0, 4.6, 0.0], [0, 5.5, -7.6], 40)), L(rolls=0, label="RAYTHEON"), d_millions),
    S(wt(2, 0) - 0.05, "lab", PERCY_C, LABS(on=0), d_paid),
    S(wt(3, 0) - 0.05, "lab", (([-1.0, 1.7, 2.6], [-1.6, 1.9, -3.3], 46), ([0, 1.5, 3.8], [0, 1.1, -1.8], 52)), LABS(on=0), d_1945),
    S(wt(3, 3) - 0.05, "lab", PERCY_C, LABS(on=0), d_name),
    S(wt(3, 5) - 0.05, "lab", (([2.0, 1.6, 0.3], [3.1, 1.85, -2.6], 44), ([2.2, 1.55, -0.1], [3.1, 1.85, -2.6], 44)), LABS(on=0)),
    S(wt(4, 0) - 0.05, "classroom", (([0.4, 1.2, 2.6], [0.4, 0.85, -1.6], 48), ([0.45, 1.2, 2.3], [0.5, 0.85, -1.6], 48)), L(), d_school),
    S(wt(4, 6) - 0.05, "lab", PERCY_C, LABS(on=0), d_selftaught),
    S(wt(5, 0) - 0.05, "lab", (([-0.5, 1.45, 1.6], [-0.6, 1.1, -2.4], 46), ([-0.5, 1.4, 1.25], [-0.6, 1.1, -2.4], 46)), LABS(), d_mag_wide),
    S(wt(5, 7) - 0.05, "lab", (([-0.2, 1.35, -1.3], [-0.55, 1.12, -2.45], 40), ([-0.25, 1.3, -1.5], [-0.55, 1.12, -2.45], 40)), LABS(), d_mag),
    S(wt(6, 0) - 0.05, "lab", close(*PP, dist=2.5, side=0.3, h=1.0, fov=42), LABS(), d_goo),
    S(wt(7, 0) - 0.05, "lab", HANK_C, LABS(), d_hank_laugh),
    S(wt(7, 3) - 0.05, "lab", WIDE, LABS(), d_pants),
    S(wt(8, 0) - 0.05, "lab", PERCY_C, LABS(), d_curious),
    S(wt(8, 3) - 0.05, "lab", (([0.25, 1.5, -1.2], [0.05, 1.1, -2.35], 40), ([0.2, 1.45, -1.4], [0.05, 1.1, -2.35], 40)), LABS(), d_pop),
    S(wt(9, 0) - 0.05, "lab", WIDE, LABS(), d_pop_wide),
    S(wt(10, 0) - 0.05, "lab", (([0.75, 1.35, -0.3], [0.55, 1.05, -2.35], 42), ([0.7, 1.3, -0.6], [0.55, 1.05, -2.35], 42)), LABS(), d_egg),
    S(wt(11, 0) - 0.1, "lab", (([0.4, 1.45, 1.6], [0.6, 1.2, -2.0], 46), ([0.4, 1.45, 1.4], [0.6, 1.2, -2.0], 46)), LABS(), d_boom),
    S(wt(11, 6) - 0.05, "lab", HANK_C, LABS(), d_eggface),
    S(wt(12, 0) - 0.05, "lab", PERCY_C, LABS(), d_cook),
    S(wt(12, 3) - 0.05, "factory", (([1.8, 1.6, 1.6], [0, 0.9, -2.2], 42), ([1.4, 1.5, 1.2], [0, 0.9, -2.2], 42)), L(rolls=0, label="RAYTHEON")),
    S(wt(13, 0) - 0.05, "lab", (([-1.6, 1.4, 2.3], [-2.2, 1.0, -2.0], 46), ([-1.7, 1.35, 1.9], [-2.2, 1.0, -2.0], 46)), LABS(radarange=True, pop=0, egg=0), d_radarange),
    S(wt(13, 9) - 0.05, "lab", (([-2.2, 1.3, 0.2], [-2.6, 1.0, -2.2], 42), ([-2.25, 1.25, -0.05], [-2.6, 1.0, -2.2], 42)), LABS(radarange=True, pop=0, egg=0), d_pounds),
    S(wt(14, 0) - 0.05, "kitchen", (([0, 1.5, 3.4], [0, 1.1, -2.0], 48), ([0, 1.5, 3.0], [0, 1.1, -2.0], 48)), L(on=1), d_kitchen),
    S(wt(14, 4) - 0.05, "kitchen", (([0.1, 1.25, -1.2], [0, 1.15, -2.6], 42), ([0.08, 1.22, -1.4], [0, 1.15, -2.6], 42)), L(on=1), d_ding),
    S(wt(15, 0) - 0.05, "kitchen", KIT_MW, L(on=0), d_percy_q),
    S(wt(15, 7) - 0.05, "kitchen", (([0.72, 1.5, 0.9], [0.62, 1.35, -1.7], 40), ([0.7, 1.48, 0.7], [0.62, 1.35, -1.7], 40)), L(on=0), d_two),
    S(wt(16, 0) - 0.05, "lab", HANK_C, LABS(), d_end),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("HE WAS PAID $2", "FOR THIS")


def overlay(c, t):
    a = 1 - seg(t, 5.9, 6.2)
    if a > 0:
        u = 1.0 + 0.04 * math.sin(t * 6)
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOKTXT[0], 0, 0, F_CAP, 76, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOKTXT[1], 0, 88, F_CAP, 82, YELLOW, a, stroke=14, scol=(10, 10, 14))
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
    bed = music.render("lofi", 98, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=7)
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
    for s in SHOTS[1:]: sfx(s.t0 - 0.1, "whoosh-fast-medium", -26)
    sfx(wt(1, 3), "money-register", -12); sfx(wt(1, 3), "money-coins-pour", -20)
    sfx(wt(2, 4), "data-decrease-short", -14)
    sfx(wt(3, 2), "pop-small-in", -16); sfx(wt(3, 3), "pop-small-in", -14)
    sfx(wt(4, 9), "tone-ding-high", -18)
    sfx(wt(5, 0), "riser-2s-soft", -18)
    sfx(T_GOO, "cinematic-slam-big", -18)
    sfx(wt(7, 2), "celebration-applause-small", -22)
    for i in range(9): sfx(T_POP + i * 0.15, "pop-small-in", -10)
    sfx(T_EGG + 0.1, "boom-hit-medium", -10)
    sfx(wt(12, 2), "shimmer-medium-bright", -18)
    sfx(wt(13, 13), "cinematic-slam-big", -18)
    sfx(wt(14, 4) + 0.5, "tone-ding-high", -10)
    sfx(wt(15, 9), "money-coin-drop", -12)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep03_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=8)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep03.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
