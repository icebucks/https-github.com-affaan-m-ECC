"""Wait, That's Why?! #10 – Why jeans have rivets (Jacob Davis + Levi Strauss, patent 1873).   python3 ep10_jeans.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep10_lines import LINES
from voice import narrate

NAME = "BLT10_JeansRivets"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep10")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep10")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

JACOB = Guy(hair="side", hcol=(60, 44, 32), suit=(120, 96, 70), shirt=(240, 236, 226), tie=(40, 40, 46), mustache=True, seed=101)
WIFE = Guy(hair="long", hcol=(110, 64, 40), suit=(120, 140, 110), dress=True, collar=False, seed=103)
WORKER = Guy(hair="curly", hcol=(50, 36, 28), suit=(150, 92, 60), shirt=(230, 220, 200), tie=None, pants=(52, 85, 140), seed=105)
WORKER2 = Guy(hair="side", hcol=(150, 110, 70), suit=(110, 120, 140), tie=None, pants=(52, 85, 140), seed=107)
LEVI = Guy(hair="side", hcol=(40, 34, 30), suit=(44, 46, 56), tie=(150, 40, 40), mustache=True, seed=109)
BOSS = Guy(hair="bald", hcol=(120, 110, 100), suit=(170, 120, 80), shirt=(235, 230, 220), tie=None, pants=(52, 85, 140), glasses=True, seed=111)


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
J_TL, J_BL, J_CR = (-0.44, 2.96, -1.06), (-1.09, 2.18, -1.06), (0.0, 1.89, -1.06)     # top-left rivet, bottom-left rivet, crotch
J_ALL = [(-0.44, 2.96), (-1.09, 2.18), (0.44, 2.96), (1.09, 2.18), (0.49, 2.91), (0.82, 2.91)]
JHOOK = (([-0.25, 2.88, 0.55], [-0.5, 2.72, -1.1], 42), ([-0.32, 2.86, 0.25], [-0.5, 2.72, -1.1], 42))
JW = (([0.0, 2.35, 4.6], [0.0, 2.3, -1.1], 46), ([0.0, 2.35, 4.2], [0.0, 2.3, -1.1], 46))
JRIP = (([-0.75, 2.25, 0.6], [-1.0, 2.2, -1.1], 42), ([-0.8, 2.25, 0.35], [-1.0, 2.2, -1.1], 42))
JCR = (([0.1, 2.1, 0.9], [0.0, 2.0, -1.1], 44), ([0.05, 2.05, 0.6], [0.0, 1.95, -1.1], 44))
TW = (([0.0, 1.75, 4.2], [0.0, 1.25, -2.0], 50), ([0.0, 1.7, 3.7], [0.0, 1.25, -2.0], 50))
BOX = (([-0.95, 1.55, -0.6], [-1.15, 1.1, -1.95], 40), ([-1.0, 1.5, -0.85], [-1.15, 1.1, -1.95], 40))
BLANKET = (([1.6, 1.3, 0.2], [2.3, 0.8, -2.2], 44), ([1.75, 1.25, -0.1], [2.3, 0.8, -2.2], 44))
OW = (([0.2, 1.8, 3.4], [0.3, 1.5, -2.5], 50), ([0.2, 1.75, 2.9], [0.3, 1.5, -2.5], 50))
CAMP = (([0.0, 1.2, 2.6], [-0.5, 0.8, -1.5], 46), ([-0.05, 1.15, 2.2], [-0.5, 0.8, -1.5], 46))
FACT = (([0.0, 1.8, 4.4], [0.0, 1.5, -3.0], 50), ([0.0, 1.75, 3.9], [0.0, 1.5, -3.0], 50))
T_J, T_W, T_H, T_H2 = (-0.7, -1.0), (0.7, -1.0), (0.7, -0.9), (1.5, -1.2)
O_L, O_J = (0.65, -1.6), (-0.2, -1.5)
C_B = (-0.95, -1.25)
TAILOR = lambda **kw: L(label="J. DAVIS · TAILOR", **kw)


def chip_in(c, s, y, lt, size=56, delay=0.0):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, 540, y, size * u, bg=(30, 30, 40))


def stamp(c, s, x, y, lt, col=(220, 50, 50)):
    u = clamp(lt / 0.18)
    if u <= 0: return
    k = 1.8 - 0.8 * u
    c.save(); c.translate(x, y); c.rotate(-12); c.scale(k, k)
    w = len(s) * 46 + 60
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -60, w, 120), 14, 14), P(col, u, stroke=12))
    text(c, s, 0, 30, F_CAP, 84, col, u); c.restore()


def ring(c, cam, p, lt, r=0.09, col=YELLOW, a=1.0, dash=False):
    sx, sy, ppm = cam.project(p)
    u = back(clamp(lt / 0.25))
    if u <= 0: return
    pt = P(col, 0.95 * a, stroke=9)
    if dash: pt.setPathEffect(skia.DashPathEffect.Make([22, 14], lt * 40))
    c.drawCircle(sx, sy, ppm * r * u * (1 + 0.06 * math.sin(lt * 8)), pt)


def hammer(c, x, y, lt):
    a = 70 * (1 - clamp(lt / 0.12)) if lt < 0.12 else 10 * max(0, 1 - (lt - 0.12) / 0.2)
    c.save(); c.translate(x + 40, y + 10); c.rotate(-a)
    c.drawLine(0, 0, 150, 70, P((150, 100, 60), stroke=18)); c.drawLine(0, 0, 150, 70, P(INK, stroke=3))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-30, -34, 60, 50), 8, 8), P((90, 96, 104)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-30, -34, 60, 50), 8, 8), P(INK, stroke=5)); c.restore()


def doc(c, x, y, w, h, title, lines, lt, rot=-4):
    u = back(clamp(lt / 0.3))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 10, -h / 2 + 12, w, h), P((0, 0, 0), 0.25))
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P((250, 244, 226))); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P(INK, stroke=5))
    text(c, title, 0, -h / 2 + 70, F_CAP, 46, INK)
    for i, s_ in enumerate(lines): text(c, s_, 0, -h / 2 + 140 + i * 58, F_SANS, 38, (60, 50, 40))
    c.restore()


def torn_pants(c, j, lt):
    hx, hy = j["hand_r"]; s = j["s"]; sw = math.sin(lt * 9) * 6 * s
    c.save(); c.translate(hx + sw, hy)
    c.drawRect(skia.Rect.MakeXYWH(-40 * s, -10 * s, 80 * s, 50 * s), P((52, 85, 140)))
    for x in (-40, 0): c.drawRect(skia.Rect.MakeXYWH(x * s, 40 * s, 40 * s, 110 * s), P((52, 85, 140)))
    c.drawRect(skia.Rect.MakeXYWH(-40 * s, -10 * s, 80 * s, 50 * s), P(INK, stroke=4))
    c.drawCircle(-22 * s, 20 * s, 14 * s, P((20, 24, 34)))
    for k in range(5): c.drawLine(-22 * s, 20 * s, (-22 + 20 * math.cos(k * 1.3)) * s, (20 + 20 * math.sin(k * 1.3)) * s, P(WHITE, stroke=2))
    c.restore()


def letter(c, j, lt):
    hx, hy = j["hand_r"]; s = j["s"]
    c.save(); c.translate(hx - 30 * s, hy - 60 * s); c.rotate(-8)
    c.drawRect(skia.Rect.MakeXYWH(-60 * s, -40 * s, 120 * s, 150 * s), P((250, 244, 226))); c.drawRect(skia.Rect.MakeXYWH(-60 * s, -40 * s, 120 * s, 150 * s), P(INK, stroke=4))
    for k in range(5): c.drawLine(-44 * s, (-10 + k * 22) * s, (44 - 10 * (k == 4)) * s, (-10 + k * 22) * s, P((90, 80, 70), stroke=3))
    c.restore()


def steam(c, x, y, s, lt):
    for i in range(4):
        u = (lt * 1.8 + i / 4) % 1
        c.drawCircle(x + math.sin(u * 6 + i) * 20 * s, y - u * 160 * s, (14 + 16 * u) * s, P(WHITE, 0.7 * (1 - u)))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    ring(c, cam, J_TL, lt + 0.3, 0.085)


def d_all(c, lt, d, t, cam):
    for i, (x, y) in enumerate(J_ALL): ring(c, cam, (x, y, -1.06), lt - i * 0.06, 0.08)


def d_reno(c, lt, d, t, cam):
    put(JACOB, c, cam, *T_J, t, expr="smile", arms=(20, 10, 60, 90), look=(0.5, 0))
    walk_in = clamp((t - wt(1, 7) + 0.3) / 0.8)
    if walk_in > 0:
        put(WIFE, c, cam, lerp(2.6, T_W[0], walk_in), T_W[1], t, h=1.65, expr="angry", arms=(30, 20, 30, 20), look=(-0.6, 0), walk=t * 7 if walk_in < 1 else None, brow=-6)
    chip_in(c, "RENO, NEVADA · 1870s", 560, lt, 52)


def d_jacob(c, lt, d, t, cam):
    put(JACOB, c, cam, *T_J, t, expr="smile" if t < wt(1, 9) - 0.1 else "worried", arms=(20, 10, 60, 90), look=(0.6, 0), talk=0)
    if t > wt(1, 5) - 0.1: chip_in(c, "JACOB DAVIS · TAILOR", 1180, t - wt(1, 5) + 0.1, 46)
    if t > wt(1, 9) - 0.1: pop_text(c, "COMPLAINT!", 540, 560, t - wt(1, 9) + 0.1, 92, (240, 90, 80), 0.0, -0.05)


def d_wife(c, lt, d, t, cam):
    j = put(WIFE, c, cam, *T_W, t, h=1.65, expr="angry", arms=(30, 20, 55, 35), look=(-0.6, 0), talk=talk(lt, 0.8), brow=-6)
    torn_pants(c, j, lt)
    if t > wt(2, 7) - 0.1: pop_text(c, "RIPPING!", 540, 560, t - wt(2, 7) + 0.1, 104, (240, 90, 80), 0.0, -0.05)


def d_rip(c, lt, d, t, cam):
    ring(c, cam, (-1.02, 2.12, -1.06), lt, 0.2, (240, 90, 80))


def d_week(c, lt, d, t, cam):
    put(WORKER, c, cam, *T_H, t, expr="sad", arms=(20, 10, 40, 30), look=(-0.3, 0.2), sweat=0.5)
    for i, (k, s_) in enumerate(((4, "EVERY."), (5, "SINGLE."), (6, "WEEK."))):
        if t > wt(3, k) - 0.05: pop_text(c, s_, 540, 420 + i * 110, t - wt(3, k) + 0.05, 92, (240, 90, 80) if k == 6 else WHITE, 0.0, -0.04)


def d_look(c, lt, d, t, cam):
    lk = (-0.7 + 1.4 * clamp((t - wt(4, 1)) / 1.2), -0.1)
    j = put(JACOB, c, cam, *T_J, t, expr="flat", arms=(20, 10, 160, 130), look=lk)
    if t > wt(4, 4): pop_text(c, "?", j["head"][0] + j["R"] * 1.1, j["head"][1] - j["R"] * 1.1, t - wt(4, 4), 120, YELLOW)


def d_box(c, lt, d, t, cam):
    ring(c, cam, (-1.15, 1.15, -1.95), lt, 0.26)
    pop_text(c, "RIVETS!", 540, 560, lt - 0.15, 104, YELLOW, 0.0, -0.05)


def d_blanket(c, lt, d, t, cam):
    if t > wt(5, 1) - 0.1: chip_in(c, "COPPER RIVETS", 420, t - wt(5, 1) + 0.1, 50)
    if t > wt(5, 6) - 0.2: chip_in(c, "FOR HORSE BLANKETS", 520, t - wt(5, 6) + 0.2, 50)


RIV_T0 = lambda: wt(6, 1)
RIV_T1 = lambda: wt(6, 8)


def rivets_k(t): return clamp((t - RIV_T0()) / (RIV_T1() - RIV_T0()))


def d_hammer(c, lt, d, t, cam):
    k = rivets_k(t) * len(J_ALL)
    i = min(len(J_ALL) - 1, int(k))
    x, y = J_ALL[i]; sx, sy, _ = cam.project((x, y, -1.06))
    if t < wt(6, 9) + 0.4: hammer(c, sx, sy, (k - i) * (RIV_T1() - RIV_T0()) / len(J_ALL))
    if t > wt(6, 9) - 0.05: pop_text(c, "BAM!", 540, 560, t - wt(6, 9) + 0.05, 130, YELLOW, 0.0, -0.06)


def d_tug(c, lt, d, t, cam):
    pull = 0.5 + 0.5 * math.sin(lt * 7)
    put(WORKER, c, cam, *T_H, t, expr="grin", arms=(30 + 30 * pull, 20, 30 + 30 * pull, 20), look=(-0.2, 0.3))
    if t > wt(7, 3) - 0.1: pop_text(c, "NO RIP!", 540, 560, t - wt(7, 3) + 0.1, 104, (110, 210, 120), 0.0, -0.05)


def d_queue(c, lt, d, t, cam):
    put(JACOB, c, cam, *T_J, t, expr="grin", arms=(20, 10, 60, 90), look=(0.6, 0))
    for k, (G_, x) in enumerate(((WORKER, 0.3), (WORKER2, 1.0), (WORKER, 1.7))):
        if t > wt(7, 4 + k * 2) - 0.2: put(G_, c, cam, x, -1.0 - 0.15 * k, t, expr="smile", arms=(20, 10, 70, 40), look=(-0.6, 0), hop=0.1 * max(0, math.sin((t - wt(7, 4 + 2 * k)) * 9)))
    if t > wt(7, 11) - 0.1: pop_text(c, "EVERYONE WANTS A PAIR", 540, 560, t - wt(7, 11) + 0.1, 70, YELLOW, 0.0, -0.04)


def d_write(c, lt, d, t, cam):
    j = put(JACOB, c, cam, *T_J, t, expr="smile", arms=(20, 10, 70, 60), look=(0.3, 0.4))
    letter(c, j, lt)
    chip_in(c, "A LETTER · 1872", 430, lt, 50)


def d_levi(c, lt, d, t, cam):
    j = put(LEVI, c, cam, *O_L, t, expr="smile" if t < wt(9, 1) else "grin", arms=(20, 10, 70, 60), look=(-0.2, 0.3))
    letter(c, j, lt)
    pop_text(c, "LEVI STRAUSS", 540, 560, lt - 0.05, 100, YELLOW, 0.0, -0.05)


def d_patent(c, lt, d, t, cam):
    put(JACOB, c, cam, *O_J, t, expr="grin", arms=(20, 10, 80, 20), look=(0.6, 0))
    put(LEVI, c, cam, *O_L, t, expr="grin", arms=(80, 20, 20, 10), look=(-0.6, 0))
    if t > wt(10, 7) - 0.2: doc(c, 540, 640, 640, 380, "U.S. PATENT", ["No. 139,121", "MAY 20, 1873", "J. DAVIS & LEVI STRAUSS"], t - wt(10, 7) + 0.2)


def d_birthday(c, lt, d, t, cam):
    pop_text(c, "BLUE JEANS", 540, 540, t - wt(11, 4) + 0.05, 118, YELLOW, 0.0, -0.05)
    chip_in(c, "BORN 1873", 680, lt, 50, 0.2)
    for i in range(26):
        u = (lt * 0.6 + i * 0.137) % 1
        x = (i * 173) % 1080; y = -40 + u * 2000
        c.drawRect(skia.Rect.MakeXYWH(x + 30 * math.sin(u * 9 + i), y, 18, 30), P([(240, 90, 80), YELLOW, (110, 210, 120), (100, 160, 240)][i % 4], 0.9))


def d_today(c, lt, d, t, cam):
    chip_in(c, "TODAY", 430, lt, 52)
    if t > wt(12, 9) - 0.15:
        for i, (x, y) in enumerate(J_ALL): ring(c, cam, (x, y, -1.06), t - wt(12, 9) + 0.15 - i * 0.05, 0.08)


def d_first(c, lt, d, t, cam):
    ring(c, cam, J_BL, lt, 0.09)
    if t > wt(13, 3) - 0.1: pop_text(c, "STRESS POINT", 540, 560, t - wt(13, 3) + 0.1, 90, YELLOW, 0.0, -0.05)


def d_gone(c, lt, d, t, cam):
    ring(c, cam, J_CR, lt - 0.1, 0.09, (240, 90, 80), dash=True)
    if t > wt(14, 4) - 0.1: pop_text(c, "GONE", 540, 560, t - wt(14, 4) + 0.1, 120, (240, 90, 80), 0.0, -0.05)


def d_here(c, lt, d, t, cam):
    if t > wt(15, 5) - 0.1:
        ring(c, cam, J_CR, t - wt(15, 5) + 0.1, 0.07, (240, 90, 80), dash=True)
        pop_text(c, "HERE?!", 540, 560, t - wt(15, 5) + 0.1, 110, YELLOW, 0.0, -0.05)


def d_camp(c, lt, d, t, cam):
    jump = clamp((t - wt(16, 10)) / 0.25)
    if jump <= 0:
        put(BOSS, c, cam, *C_B, t, expr="smile", sit=True, arms=(60, 40, 60, 40), look=(0.6, 0.2), h=1.75)
    else:
        j = put(BOSS, c, cam, *C_B, t, expr="shock", arms=(150, 20, 150, 20), look=(0.2, -0.2), hop=0.5 * math.sin(min(1, jump) * math.pi) + 0.1, sweat=1.0)
        steam(c, j["feet"][0], j["feet"][1] - 300 * j["s"], j["s"], lt)
        pop_text(c, "OUCH!", 540, 560, t - wt(16, 10), 130, (240, 90, 80), 0.0, -0.06)
    chip_in(c, "LEGEND", 430, lt, 50)


def d_war(c, lt, d, t, cam):
    if t > wt(17, 3) - 0.1: chip_in(c, "WORLD WAR II", 600, t - wt(17, 3) + 0.1, 56)
    if t > wt(17, 6) - 0.1: doc(c, 540, 860, 560, 330, "SAVE METAL", ["for the war effort", "no extra rivets"], t - wt(17, 6) + 0.1, 3)


def d_end(c, lt, d, t, cam):
    d_hook(c, lt + 0.3, d, t, cam)
    pop_text(c, "METAL", 540, 1180, lt, 100, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
JEANS = lambda **kw: L(**dict(dict(rivets=1, crotch=0, rip=0, old=0), **kw))
SHOTS = [
    S(0.0, "jeans", JHOOK, JEANS(), d_hook),
    S(wt(0, 7) - 0.05, "jeans", JW, JEANS(), d_all),
    S(wt(1, 0) - 0.05, "tailor", TW, TAILOR(), d_reno),
    S(wt(1, 2) - 0.05, "tailor", close(*T_J, dist=3.0, side=0.3), TAILOR(), d_jacob),
    S(wt(2, 0) - 0.05, "tailor", close(*T_W, dist=3.0, side=-0.3, h=1.25), TAILOR(), d_wife),
    S(wt(3, 0) - 0.05, "jeans", JRIP, L(rivets=0, crotch=0, rip=1, old=1), d_rip),
    S(wt(3, 4) - 0.05, "tailor", close(*T_H, dist=3.2, side=0.2), TAILOR(), d_week),
    S(wt(4, 0) - 0.05, "tailor", close(*T_J, dist=2.8, side=-0.25), TAILOR(), d_look),
    S(wt(4, 6) - 0.05, "tailor", BOX, TAILOR(), d_box),
    S(wt(5, 0) - 0.05, "tailor", BLANKET, TAILOR(), d_blanket),
    S(wt(6, 0) - 0.05, "jeans", JW, L(rivets=rivets_k, crotch=0, rip=0, old=1), d_hammer),
    S(wt(7, 0) - 0.05, "tailor", close(*T_H, dist=3.0, side=-0.2), TAILOR(), d_tug),
    S(wt(7, 4) - 0.05, "tailor", TW, TAILOR(), d_queue),
    S(wt(8, 0) - 0.05, "tailor", close(*T_J, dist=2.9, side=0.3), TAILOR(), d_write),
    S(wt(9, 0) - 0.05, "oldtown", close(*O_L, dist=3.0, side=-0.3), L(label="LEVI STRAUSS & CO.", stall=False), d_levi),
    S(wt(10, 0) - 0.05, "oldtown", OW, L(label="LEVI STRAUSS & CO.", stall=False), d_patent),
    S(wt(11, 0) - 0.05, "jeans", JW, JEANS(old=1), d_birthday),
    S(wt(12, 0) - 0.05, "jeans", JW, JEANS(), d_today),
    S(wt(13, 0) - 0.05, "jeans", JRIP, JEANS(), d_first),
    S(wt(14, 0) - 0.05, "jeans", JW, JEANS(), d_gone),
    S(wt(15, 0) - 0.05, "jeans", JCR, JEANS(), d_here),
    S(wt(16, 0) - 0.05, "campfire", CAMP, L(fire=1), d_camp),
    S(wt(17, 0) - 0.05, "factory", FACT, L(label="LEVI'S · 1940s", rolls=0), d_war),
    S(wt(17, 9) - 0.25, "jeans", JHOOK, JEANS(), d_end),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("THEY'RE NOT", "DECORATION")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=17)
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
    sfx(wt(0, 9), "cinematic-slam-big", -18)
    sfx(wt(1, 9), "pop-medium-in", -12)
    sfx(wt(2, 7), "cinematic-slam-big", -18)
    for k in (4, 5, 6): sfx(wt(3, k), "pop-small-in", -10)
    sfx(wt(4, 7), "tone-ding-high", -14)
    for i in range(len(J_ALL)): sfx(RIV_T0() + (i + 1) * (RIV_T1() - RIV_T0()) / len(J_ALL) - 0.05, "pop-small-in", -12)
    sfx(wt(6, 9), "cinematic-slam-big", -14)
    sfx(wt(7, 3), "pop-medium-in", -12)
    sfx(wt(9, 0), "shimmer-medium-bright", -14)
    sfx(wt(10, 7), "data-countup-short", -14)
    sfx(wt(11, 4), "celebration-popper", -12)
    sfx(wt(14, 4), "data-decrease-short", -10)
    sfx(wt(16, 10), "cinematic-slam-big", -18)
    sfx(wt(17, 6), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep10_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep10.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
