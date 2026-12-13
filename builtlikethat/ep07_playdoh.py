"""Wait, That's Why?! #7 – Play-Doh started as wallpaper cleaner (Kutol, Kay Zufall, 1956).   python3 ep07_playdoh.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep07_lines import LINES
from voice import narrate

NAME = "BLT07_PlayDoh"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep07")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep07")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

KAY = Guy(hair="long", hcol=(150, 96, 52), suit=(64, 150, 140), dress=True, collar=False, seed=61)
MOM = Guy(hair="curly", hcol=(70, 48, 36), suit=(214, 120, 120), dress=True, collar=False, seed=63)
JOE = Guy(hair="side", hcol=(60, 44, 34), suit=(84, 92, 120), tie=(200, 70, 60), glasses=True, seed=65)
BUYER = Guy(hair="bald", hcol=(120, 110, 100), suit=(150, 140, 120), tie=(60, 120, 80), mustache=True, seed=67)
KIDS = [Guy(hair="side", hcol=(52, 40, 34), suit=(238, 176, 60), tie=None, seed=71),
        Guy(hair="long", hcol=(150, 80, 40), suit=(110, 170, 230), dress=True, collar=False, seed=73),
        Guy(hair="curly", hcol=(30, 24, 22), suit=(120, 200, 120), tie=None, seed=75)]
KH = 1.15
DOUGH = (243, 236, 217)
SOOT = (40, 36, 34)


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
BANDS, X0, BW = [2.05, 1.55, 1.05], -0.9, 1.8          # must match scenes.js parlor
def blob_pos(w):
    k = min(2, int(w)); f = clamp(w - k)
    return (X0 + f * BW, BANDS[k], -3.0)

WALL = (([0.0, 1.55, 2.6], [0.0, 1.55, -3.1], 44), ([0.05, 1.55, 2.2], [0.0, 1.55, -3.1], 44))
ROOM = (([0.3, 1.9, 6.4], [0.2, 1.2, -2.2], 50), ([0.3, 1.85, 5.8], [0.2, 1.2, -2.2], 50))
TABLE = (([1.05, 1.15, -0.6], [0.95, 0.82, -2.25], 40), ([1.0, 1.12, -0.9], [0.95, 0.82, -2.25], 40))
STOVE = (([1.4, 1.6, 2.4], [2.3, 1.1, -2.4], 46), ([1.5, 1.55, 2.0], [2.3, 1.1, -2.4], 46))
MOM_P = (-0.9, -1.2)
FAC = (([0.0, 2.2, 6.5], [0.0, 2.6, -6.0], 50), ([0.0, 2.1, 5.8], [0.0, 2.7, -6.0], 50))
JOE_P = (0.0, -0.4)
KAY_P = (-1.1, -0.4)
KID_P = [(-0.35, -0.6), (0.4, -0.75), (1.15, -0.5)]
CLASS = (([0.1, 1.4, 4.2], [0.1, 0.9, -1.6], 50), ([0.1, 1.35, 3.7], [0.1, 0.9, -1.6], 50))
OFF_B = (-0.8, -1.5)
STORE = (([0.0, 1.5, 3.4], [0.0, 1.3, -2.8], 50), ([0.0, 1.5, 2.9], [0.0, 1.3, -2.8], 50))


def PAR(**kw):
    def f(lt, d, t):
        s = dict(t=t, soot=1, fire=1); s.update({k: (v(t) if callable(v) else v) for k, v in kw.items()}); return s
    return f


def wipe_f(t0, t1, w0, w1): return lambda t: lerp(w0, w1, clamp((t - t0) / (t1 - t0)))


W_HOOK = wipe_f(0.0, wt(1, 0) - 0.05, 0.25, 1.35)
W_WIPE = wipe_f(wt(4, 0), wt(5, 0) - 0.1, 0.0, 2.9)


# ------------------------------------------------------------------ draw helpers
def hand(c, cam, w, t):
    """a forearm + hand entering from the lower right, pressing the dough blob"""
    sx, sy, ppm = cam.project(blob_pos(w))
    r = ppm * 0.075
    ex, ey = sx + r * 5.5, sy + r * 9
    c.drawLine(ex, ey, sx + r * 1.2, sy + r * 1.3, P(shade(SKIN, 0.9), stroke=r * 1.5))
    c.drawLine(ex, ey, sx + r * 1.2, sy + r * 1.3, P(SKIN, stroke=r * 1.25))
    c.drawLine(ex, ey, ex + r * 6, ey + r * 10, P((214, 120, 120), stroke=r * 2.2))
    c.drawCircle(sx + r * 0.9, sy + r * 0.9, r * 0.95, P(SKIN))
    for k in range(4):
        fx = sx + r * (0.2 + k * 0.42); fy = sy + r * (0.15 - 0.1 * k)
        c.drawCircle(fx, fy, r * 0.3, P(shade(SKIN, 0.95)))


def dough_ball(c, x, y, r, col=DOUGH, shape="ball", lt=0.0):
    sh = shade(col, 0.82)
    if shape == "ball":
        c.drawCircle(x, y, r, P(sh)); c.drawCircle(x - r * 0.12, y - r * 0.12, r * 0.86, P(col))
    elif shape == "snake":
        pth = skia.Path(); pth.moveTo(x - r * 2.2, y)
        for k in range(1, 9): pth.lineTo(x - r * 2.2 + k * r * 0.55, y + math.sin(k * 1.2 + lt * 4) * r * 0.45)
        c.drawPath(pth, P(sh, stroke=r * 0.9)); c.drawPath(pth, P(col, stroke=r * 0.7))
    elif shape == "animal":      # little dough dog
        c.drawOval(skia.Rect.MakeXYWH(x - r * 1.2, y - r * 0.6, r * 2.4, r * 1.3), P(col))
        c.drawCircle(x + r * 1.15, y - r * 0.7, r * 0.6, P(col))
        c.drawOval(skia.Rect.MakeXYWH(x + r * 1.25, y - r * 1.25, r * 0.35, r * 0.6), P(sh))
        for dx in (-0.8, -0.3, 0.3, 0.8): c.drawRect(skia.Rect.MakeXYWH(x + dx * r - r * 0.12, y + r * 0.45, r * 0.24, r * 0.5), P(col))
        c.drawCircle(x + r * 1.3, y - r * 0.8, r * 0.09, P(INK)); c.drawLine(x - r * 1.15, y - r * 0.2, x - r * 1.6, y - r * 0.75, P(col, stroke=r * 0.22))


def smoke(c, x, y, lt, s=1.0, col=(60, 58, 60)):
    for k in range(6):
        u = (lt * 0.6 + k / 6) % 1.0
        c.drawCircle(x + math.sin(u * 5 + k) * 30 * s, y - u * 320 * s, (24 + u * 50) * s, P(col, 0.5 * (1 - u)))


def chart(c, x, y, w, h, k, crash=0.0, a=1.0):
    rrect(c, x - 16, y - 16, w + 32, h + 32, 18, (250, 250, 246), 0.94 * a)
    c.drawLine(x, y + h, x + w, y + h, P(INK, a, stroke=5)); c.drawLine(x, y, x, y + h, P(INK, a, stroke=5))
    n = 7; pts = []
    for i in range(n):
        v = 0.15 + 0.75 * (i / (n - 1)) ** 1.2
        if crash > 0 and i >= 4: v = lerp(v, 0.05, clamp(crash * 3 - (i - 4)))
        pts.append((x + w * i / (n - 1), y + h - v * h))
    m = max(1, int(round(k * n)))
    col = (70, 190, 100) if crash <= 0 else (230, 70, 70)
    pth = poly(pts[:m], close=False)
    c.drawPath(pth, P(col, a, stroke=12))
    text(c, "SALES", x + 70, y + 40, F_CAP, 38, INK, a)


def chip_in(c, s, y, lt, size=56, delay=0.0):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, 540, y, size * u, bg=(30, 30, 40))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam): hand(c, cam, W_HOOK(t), t)


def d_can(c, lt, d, t, cam):
    pop_text(c, "WALLPAPER", 540, 520, t - wt(1, 5), 92, WHITE, 0.0, -0.05)
    pop_text(c, "CLEANER", 540, 620, t - wt(1, 6), 100, YELLOW, 0.0, -0.05)


def d_coal(c, lt, d, t, cam):
    sx, sy, _ = cam.project((2.4, 4.3, -2.65))
    smoke(c, sx, sy + 120, lt, 1.0)
    j = put(MOM, c, cam, *MOM_P, t, expr="smile", arms=(20, 10, 40, 60), look=(0.6, 0))
    pop_text(c, "COAL", 540, 560, lt, 110, (255, 160, 80), wt(2, 8) - wt(2, 0), -0.05)


def d_soot(c, lt, d, t, cam):
    for k in range(5):
        u = (lt * 0.5 + k / 5) % 1.0
        c.drawCircle(200 + k * 170 + math.sin(u * 6 + k) * 40, 1350 - u * 900, 40 + u * 90, P(SOOT, 0.35 * (1 - u)))
    pop_text(c, "SOOT", 540, 560, lt, 120, (90, 86, 84), wt(3, 5) - wt(3, 0), -0.05)


def d_wipe(c, lt, d, t, cam):
    hand(c, cam, W_WIPE(t), t)
    pop_text(c, "SQUISH!", 540, 560, lt, 100, YELLOW, wt(4, 9) - wt(4, 0), -0.06)


def d_kutol(c, lt, d, t, cam):
    chip_in(c, "KUTOL · Cincinnati", 760, lt, 54)
    chart(c, 250, 1060, 580, 300, clamp((lt - 0.3) / 1.2))
    pop_text(c, "TONS!", 540, 640, lt, 96, (120, 230, 130), wt(5, 5) - wt(5, 0), -0.06)


def d_gas(c, lt, d, t, cam):
    j = put(MOM, c, cam, *MOM_P, t, expr="happy_closed", arms=(150, 20, 150, 20), look=(0, -0.3))
    pop_text(c, "GAS & OIL HEAT", 540, 520, lt, 78, WHITE, 0.2, -0.04)
    if t > wt(6, 8): pop_text(c, "NO SOOT", 540, 630, t - wt(6, 8), 92, (120, 230, 130), 0.0, 0.04)


def d_nosales(c, lt, d, t, cam):
    j = put(JOE, c, cam, *JOE_P, t, expr="worried", arms=(30, 40, 30, 40), look=(0, -0.2), sweat=0.6)
    chart(c, 250, 330, 580, 250, 1.0, crash=clamp((t - wt(7, 3)) / 0.9))
    if t > wt(7, 3): pop_text(c, "NO SALES", 540, 700, t - wt(7, 3), 100, (240, 90, 80), 0.0, -0.06)


def d_kay(c, lt, d, t, cam):
    j = put(KAY, c, cam, *KAY_P, t, expr="smile", talk=talk(lt, 0.2), arms=(20, 10, 60, 90), look=(0.4, 0))
    chip_in(c, "Kay Zufall · nursery teacher", 420, lt, 48, 0.2)


def kids_draw(c, cam, t, lt, shapes=("ball", "ball", "ball"), exprs=("grin", "smile", "happy_closed"), hop=0.0):
    out = []
    for i, ((x, z), G) in enumerate(zip(KID_P, KIDS)):
        h = abs(math.sin(t * 8 + i)) * hop
        j = put(G, c, cam, x, z, t + i * 0.7, h=KH, expr=exprs[i], arms=(30, 70, 30, 70), look=(0, 0.3), hop=h)
        hx = (j["hand_l"][0] + j["hand_r"][0]) / 2; hy = (j["hand_l"][1] + j["hand_r"][1]) / 2
        dough_ball(c, hx, hy - j["R"] * 0.15, j["R"] * 0.42, shape=shapes[i], lt=lt)
        out.append(j)
    return out


def d_kids(c, lt, d, t, cam):
    kids_draw(c, cam, t, lt)
    pop_text(c, "PLAY?!", 540, 560, lt, 110, YELLOW, wt(9, 9) - wt(9, 0), -0.06)


def d_animals(c, lt, d, t, cam):
    js = kids_draw(c, cam, t, lt, shapes=("ball", "snake", "animal"), exprs=("grin", "happy_closed", "grin"), hop=8)
    for i, j in enumerate(js):
        sparkle(c, j["head"][0] + j["R"] * 1.2, j["head"][1] - j["R"] * 0.8, 26, clamp((lt - i * 0.3) / 0.3), YELLOW)


def d_toy(c, lt, d, t, cam):
    put(JOE, c, cam, JOE_P[0] + 0.6, JOE_P[1], t, expr="shock" if lt > 0.9 else "flat", arms=(20, 10, 20, 10), look=(-0.6, 0))
    put(KAY, c, cam, JOE_P[0] - 0.6, JOE_P[1], t, expr="grin", talk=talk(lt, 0.5), arms=(150, 20, 60, 90), look=(0.6, 0))
    pop_text(c, "SELL IT AS A TOY!", 540, 560, lt, 82, YELLOW, wt(11, 4) - wt(11, 0), -0.05)


def d_laugh(c, lt, d, t, cam):
    k = t > wt(12, 8)
    j = put(BUYER, c, cam, *OFF_B, t, expr="angry" if k else "happy_closed", talk=talk(lt, 0.4) if k else 0,
            arms=(20, 10, 100, 30) if k else (40, 60, 40, 60), look=(0, 0), brow=-5 if k else 0,
            hop=0 if k else abs(math.sin(t * 12)) * 10)
    if not k: pop_text(c, "HA HA!", j["head"][0], j["head"][1] - j["R"] * 1.6, lt, 90, WHITE, 0.2, 0.08)
    else: pop_text(c, "NOBODY!", 540, 560, t - wt(12, 8), 110, (240, 90, 80), 0.0, -0.06)
    if lt > 0.6 and not k:
        dough_ball(c, j["head"][0] + j["R"] * 1.6, j["head"][1] + j["R"] * 2.4, j["R"] * 0.35)


def d_rainbow(c, lt, d, t, cam):
    put(JOE, c, cam, *JOE_P, t, expr="smug", talk=talk(lt, 0.4), arms=(20, 10, 120, 40), look=(0, -0.2))
    words = "KUTOL'S RAINBOW MODELING COMPOUND".split()
    n = int(clamp((t - wt(13, 3)) / 1.0) * len(words) + 0.999)
    y = 470
    for i, wd in enumerate(words[:n]):
        u = back(clamp((t - wt(13, 3) - i * 0.25) / 0.25))
        text(c, wd, 540, y + i * 92, F_CAP, 76 * u, (255, 150, 200) if i % 2 else (160, 210, 255), 1, stroke=12, scol=(10, 10, 14))


def d_playdoh(c, lt, d, t, cam):
    j = put(KAY, c, cam, *KAY_P, t, expr="grin" if t > wt(14, 6) - 0.1 else "flat", talk=talk(lt, 0.4), arms=(150, 20, 20, 10) if t > wt(14, 6) - 0.1 else (40, 60, 40, 60), look=(0.4, -0.2))
    if t < wt(14, 6) - 0.1: pop_text(c, "TOO LONG", 540, 420, lt, 96, (240, 90, 80), 0.2, -0.05)
    else:
        u = back(clamp((t - wt(14, 6) - 0.1) / 0.3))
        cols = [(230, 70, 60), (242, 194, 48), (61, 127, 226), (120, 200, 120), (230, 70, 60), (242, 194, 48), (61, 127, 226), (120, 200, 120)]
        s = "PLAY-DOH"; x0 = 540 - 7 * 62 / 2 * 1.2
        for i, ch in enumerate(s):
            dy = math.sin(lt * 6 + i) * 10
            c.save(); c.translate(x0 + i * 62 * 1.2, 420 + dy); c.scale(u, u)
            text(c, ch, 0, 0, F_CAP, 130, cols[i], 1, stroke=18, scol=(10, 10, 14)); c.restore()


def d_store(c, lt, d, t, cam):
    chip_in(c, "1956", 760, lt, 64)
    if t > wt(15, 8) - 0.1:
        for i, ((x, z), G) in enumerate(zip([(-1.3, 0.2), (0.0, 0.4), (1.3, 0.2)], KIDS)):
            v = clamp((t - wt(15, 8) + 0.1 - i * 0.12) / 0.3)
            if v <= 0: continue
            j = put(G, c, cam, x, z, t + i, h=KH, expr="happy_closed", arms=(150, 20, 150, 20), look=(0, -0.3), hop=abs(math.sin(t * 10 + i)) * 26)
        pop_text(c, "CRAZY!", 540, 640, t - wt(15, 8), 100, YELLOW, 0.1, -0.06)


def d_buyer(c, lt, d, t, cam):
    put(BUYER, c, cam, *OFF_B, t, expr="flat", arms=(20, 10, 20, 10), look=(-0.5, 0.2), blink=False)
    if lt > 0.8: pop_text(c, "...", 700, 760, lt - 0.8, 90, WHITE)


def d_sure(c, lt, d, t, cam):
    j = put(BUYER, c, cam, *OFF_B, t, expr="grin", arms=(30, 70, 30, 70), look=(0, 0.4))
    hx = (j["hand_l"][0] + j["hand_r"][0]) / 2; hy = (j["hand_l"][1] + j["hand_r"][1]) / 2
    dough_ball(c, hx, hy - j["R"] * 0.2, j["R"] * 0.32, col=(230, 70, 60), shape="animal")
    if t > wt(17, 6) - 0.1: pop_text(c, "SURE.", 540, 600, t - wt(17, 6) + 0.1, 110, YELLOW, 0.0, -0.05)
    elif t > wt(17, 3): pop_text(c, "FOR HIS KIDS", 540, 600, t - wt(17, 3), 76, WHITE, 0.0, -0.04)


# ------------------------------------------------------------------ shots
W1 = wt(1, 0) - 0.05
SHOTS = [
    S(0.0, "parlor", WALL, PAR(wipe=W_HOOK, blob=1), d_hook),
    S(W1, "parlor", TABLE, PAR(soot=0, can=1), d_can),
    S(wt(2, 0) - 0.05, "parlor", ROOM, PAR(soot=0.25), d_coal),
    S(wt(3, 0) - 0.05, "parlor", WALL, PAR(soot=lambda t: clamp((t - wt(3, 0)) / 1.6)), d_soot),
    S(wt(4, 0) - 0.05, "parlor", WALL, PAR(wipe=W_WIPE, blob=1), d_wipe),
    S(wt(5, 0) - 0.05, "factory", FAC, L(label="KUTOL", rolls=0), d_kutol),
    S(wt(6, 0) - 0.05, "parlor", ROOM, PAR(soot=0, fire=0), d_gas),
    S(wt(7, 0) - 0.05, "factory", close(*JOE_P, dist=4.2, side=0.3, h=1.5, fov=46), L(label="KUTOL", rolls=0), d_nosales),
    S(wt(8, 0) - 0.05, "classroom", close(*KAY_P, dist=3.4, side=0.3), L(dough=0), d_kay),
    S(wt(9, 0) - 0.05, "classroom", CLASS, L(dough=lambda t: clamp((t - wt(9, 0)) / 1.0)), d_kids),
    S(wt(10, 0) - 0.05, "classroom", close(0.45, -0.7, dist=2.6, side=0.1, h=0.85, fov=46), L(dough=1), d_animals),
    S(wt(11, 0) - 0.05, "factory", close(*JOE_P, dist=4.8, side=-0.1, h=1.4, fov=48), L(label="KUTOL", rolls=0), d_toy),
    S(wt(12, 0) - 0.05, "office", close(*OFF_B, dist=3.4, side=-0.3), L(notes=0), d_laugh),
    S(wt(13, 0) - 0.05, "factory", close(*JOE_P, dist=4.4, side=0.3, h=1.3, fov=48), L(label="KUTOL", rolls=0), d_rainbow),
    S(wt(14, 0) - 0.05, "classroom", close(*KAY_P, dist=3.6, side=-0.3), L(dough=1), d_playdoh),
    S(wt(15, 0) - 0.05, "store", STORE, L(label="TOYS", stock=0, color=1, cans=lambda t: clamp((t - wt(15, 0)) / 1.2)), d_store),
    S(wt(16, 0) - 0.05, "office", close(*OFF_B, dist=3.0, side=0.3), L(notes=0), d_buyer),
    S(wt(17, 0) - 0.05, "office", close(*OFF_B, dist=2.5, side=-0.2, h=1.25), L(notes=0), d_sure),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("THIS TOY WAS MADE", "TO CLEAN WALLS")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=13)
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
    sfx(wt(1, 6), "shimmer-medium-bright", -16)
    sfx(wt(3, 5), "data-decrease-short", -14)
    sfx(wt(4, 9), "pop-medium-in", -12)
    sfx(wt(5, 5), "data-countup-short", -16)
    sfx(wt(7, 3), "data-decrease-short", -10)
    sfx(wt(9, 9), "tone-ding-high", -14)
    for k in range(3): sfx(wt(10, 0) + 0.3 + k * 0.45, "pop-small-in", -14)
    sfx(wt(11, 4), "celebration-popper", -14)
    sfx(wt(12, 3), "cinematic-slam-big", -20)
    sfx(wt(12, 8), "data-decrease-short", -12)
    sfx(wt(14, 6) - 0.1, "celebration-popper", -12)
    sfx(wt(15, 8), "celebration-popper", -14)
    sfx(wt(17, 6), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep07_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep07.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
