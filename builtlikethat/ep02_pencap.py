"""Wait, That's Why?! #2 – the tiny hole in a pen cap (ISO 11540).   python3 ep02_pencap.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep02_lines import LINES
from voice import narrate

NAME = "BLT02_PenCap"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep02")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep02")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

DAVE = Guy(hair="flat", hcol=(196, 110, 50), suit=(92, 148, 96), tie=None, seed=11)
LADY = Guy(hair="long", hcol=(60, 44, 36), suit=(226, 112, 150), dress=True, collar=False, seed=5)
BOSS = Guy(hair="bald", hcol=(128, 116, 106), suit=(42, 46, 60), mustache=True, tie=(40, 92, 176), seed=7)
KID = Guy(hair="side", hcol=(52, 40, 34), suit=(238, 176, 60), tie=None, seed=13)
KID2 = Guy(hair="long", hcol=(150, 80, 40), suit=(110, 170, 230), dress=True, collar=False, seed=15)
TEACH = Guy(hair="curly", hcol=(70, 50, 40), suit=(150, 96, 170), tie=None, glasses=True, seed=17)
KH = 1.25   # kid height (m)
PEN = (42, 98, 201)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, h=1.75, hop=0.0, **kw):
    sx, sy, s = place(cam, x, z, height=h)
    j = G.draw(c, sx, sy - hop * s, s, t, **kw); j["s"] = s
    return j


def chew(G, c, cam, x, z, t, h=1.75, expr="grin", chomp=True, **kw):
    """character chewing a pen (right hand at the mouth)"""
    k = abs(math.sin(t * 9)) if chomp else 0
    j = put(G, c, cam, x, z, t, h=h, expr=expr, arms=(20, 10, 120, 150), talk=0.5 * k, **kw)
    hx, hy = j["head"]; R = j["R"]; ax, ay = j["hand_r"]
    mx, my = hx - 0.02 * R, hy + 0.5 * R + 2 * k
    ex, ey = ax + 0.55 * R, ay + 0.12 * R
    c.drawLine(ex, ey, mx, my, P(OUTL, stroke=0.15 * R)); c.drawLine(ex, ey, mx, my, P(PEN, stroke=0.11 * R))
    c.drawLine(mx + (ex - mx) * 0.22, my + (ey - my) * 0.22, mx, my, P((30, 70, 160), stroke=0.13 * R))
    c.drawCircle(ax, ay, 0.12 * R, P(SKIN)); c.drawCircle(ax, ay, 0.12 * R, P(OUTL, stroke=4.2 * j["s"]))
    return j


def pop_text(c, s, x, y, lt, size=80, col=YELLOW, delay=0.0, rot=0):
    u = back(clamp((lt - delay) / 0.25))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    text(c, s, 0, 0, F_CAP, size, col, 1, stroke=size * 0.16, scol=(10, 10, 14)); c.restore()


def close(x, z, dist=3.4, side=0.25, h=1.3, fov=40, push=0.35, drift=0.12):
    return ([x + side, h + 0.12, z + dist], [x, h, z], fov), ([x + side - drift, h + 0.1, z + dist - push], [x, h, z], fov)


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


# ------------------------------------------------------------------ positions
DAVE_P = (0.0, -1.15)          # sitting on the chair (office)
OFF = lambda lt, d, t: dict(chair=[0, 0, -1.45])
LADY_P, BOSS_P = (-1.35, -0.4), (1.35, -0.4)
MAC = lambda **kw: (lambda lt, d, t: dict(dict(t=t), **kw))


def hole_ring(c, cam, lt, a=1.0, col=YELLOW, cap_y=0.0):
    sx, sy, ppm = cam.project((0, cap_y + 1.31, 0))
    r = 0.16 * ppm * (1 + 0.08 * math.sin(lt * 8))
    c.drawCircle(sx, sy, r, P(col, a, stroke=max(6, r * 0.14)))
    # arrow
    k = 0.5 + 0.5 * math.sin(lt * 7)
    ax, ay = sx + r * 1.4 + 20 * k, sy - r * 1.4 - 20 * k
    c.drawLine(ax, ay, sx + r * 0.85, sy - r * 0.85, P(col, a, stroke=max(8, r * 0.16)))
    c.drawPath(poly([(sx + r * 0.75, sy - r * 0.75), (sx + r * 1.25, sy - r * 0.8), (sx + r * 0.8, sy - r * 1.25)]), P(col, a))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam): hole_ring(c, cam, lt)


def d_ink(c, lt, d, t, cam):
    put(LADY, c, cam, -0.55, -0.6, t, expr="grin", talk=talk(lt, 0.5), arms=(20, 10, 110, -20), look=(0.4, -0.2))
    put(BOSS, c, cam, 0.55, -0.6, t, expr="smile", arms=(40, 60, 20, 10), look=(-0.4, -0.2))
    pop_text(c, "\"IT'S FOR THE INK!\"", 540, 640, lt, 64, WHITE, 0.1)


def d_notx(c, lt, d, t, cam):
    hole_ring(c, cam, lt, 0.9)
    u = back(clamp((lt - 0.15) / 0.25))
    if u > 0: icon_x(c, 540, 1080, 120 * u)


def d_swallow(c, lt, d, t, cam):
    j = chew(DAVE, c, cam, *DAVE_P, t, sit=True)
    pop_text(c, "GULP?", j["head"][0] - j["R"] * 0.9, j["head"][1] - j["R"] * 1.15, lt, 70, YELLOW, 0.25, -0.15)


def d_meet(c, lt, d, t, cam):
    j = chew(DAVE, c, cam, *DAVE_P, t, sit=True, look=(0.2, 0))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "DAVE", j["head"][0], j["head"][1] - j["R"] * 1.35, 54 * u, bg=(30, 30, 40))


def d_chomp(c, lt, d, t, cam):
    j = chew(DAVE, c, cam, *DAVE_P, t, sit=True, expr="happy_closed")
    if math.sin(t * 9) > 0.6: pop_text(c, "CHOMP", j["head"][0] - j["R"] * 1.3, j["head"][1] + j["R"] * 0.2, 1, 62, WHITE, 0, -0.2)


def d_gross_l(c, lt, d, t, cam):
    j = put(LADY, c, cam, *LADY_P, t, expr="frown", brow=-5, arms=(20, 10, 150, 170), look=(0.7, 0), tilt=-4)
    pop_text(c, "EWW", j["head"][0] + j["R"] * 0.2, j["head"][1] - j["R"] * 1.25, lt, 80, (140, 220, 120), 0.1, -0.15)


def d_gross_b(c, lt, d, t, cam):
    j = put(BOSS, c, cam, *BOSS_P, t, expr="tired", arms=(20, 10, 20, 10), look=(-0.7, 0))
    pop_text(c, "YES.", j["head"][0] + j["R"] * 1.1, j["head"][1] - j["R"] * 1.0, lt, 70, WHITE, 0.05, 0.12)


def d_danger(c, lt, d, t, cam):
    chew(DAVE, c, cam, *DAVE_P, t, sit=True, expr="grin")
    u = back(clamp((t - wt(3, 3)) / 0.25))
    if u > 0:
        c.save(); c.translate(540, 560); c.scale(u, u)
        c.drawPath(poly([(0, -120), (130, 105), (-130, 105)]), P((250, 200, 40)))
        c.drawPath(poly([(0, -120), (130, 105), (-130, 105)]), P(OUTL, stroke=14))
        text(c, "!", 0, 80, F_CAP, 170, OUTL); c.restore()


KIDS = [(-0.85, -1.35, KID), (0.0, -1.5, KID2), (0.85, -1.35, KID)]


def d_kids(c, lt, d, t, cam):
    for i, (x, z, G) in enumerate(KIDS):
        chew(G, c, cam, x, z, t + i * 0.7, h=KH, expr=("grin", "smile", "happy_closed")[i])


def d_kid_close(c, lt, d, t, cam):
    chew(KID2, c, cam, 0.0, -1.5, t, h=KH, expr="smile", look=(0.3, -0.4))


def d_kid_oops(c, lt, d, t, cam):
    j = put(KID2, c, cam, 0.0, -1.5, t, h=KH, expr="shock" if lt > 0.35 else "smile", arms=(20, 10, 120, 150) if lt < 0.35 else (40, 60, 40, 60), look=(0, -0.3))
    if lt > 0.35: pop_text(c, "?!", j["head"][0] - j["R"] * 1.0, j["head"][1] - j["R"] * 0.8, lt, 96, YELLOW, 0.35)


def st_slip(lt, d, t):
    return dict(t=t, mode="tube", hole=0, capY=round(lerp(3.2, 0.9, ease(clamp(lt / max(0.4, d - 0.2)))), 4), air=0)


def d_cork(c, lt, d, t, cam):
    u = back(clamp((t - wt(6, 9) + 0.05) / 0.25))
    if u > 0:
        c.save(); c.translate(800, 760); c.scale(u, u); c.rotate(-18)
        rrect(c, -70, -95, 140, 190, 26, (214, 164, 108)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-70, -95, 140, 190), 26, 26), P(OUTL, stroke=10))
        for (px, py) in ((-25, -40), (20, 10), (-15, 50), (30, -60)): c.drawCircle(px, py, 9, P((170, 120, 70)))
        c.restore()
        pop_text(c, "LIKE A CORK", 540, 1120, t - wt(6, 9) + 0.05, 64, WHITE)


def d_blocked(c, lt, d, t, cam):
    icon_x(c, 540, 380, 90 * back(clamp((lt - 0.2) / 0.25)))


def d_gauge_zero(c, lt, d, t, cam):
    pop_text(c, "0 AIR", 540, 400, lt, 96, (240, 90, 80), 0.2)


def d_drill(c, lt, d, t, cam):
    th = wt(8, 5) - 0.05
    if t > th:
        for i in range(6):
            a = i * 1.047 + lt * 2; sx, sy, ppm = cam.project((0, 1.33, 0))
            sparkle(c, sx + math.cos(a) * 0.28 * ppm, sy + math.sin(a) * 0.18 * ppm, 30 * clamp((t - th) / 0.2), 0.95, YELLOW)


def d_hole_close(c, lt, d, t, cam):
    if lt > 0.15: hole_ring(c, cam, lt, clamp((lt - 0.15) / 0.2))


def d_flow(c, lt, d, t, cam):
    pop_text(c, "AIR GETS THROUGH", 540, 420, lt, 64, (120, 220, 255), 0.25)


def d_breath(c, lt, d, t, cam):
    pass


def d_help(c, lt, d, t, cam):
    kid_x, kid_z = 0.0, -1.5
    put(KID2, c, cam, kid_x, kid_z, t, h=KH, expr="worried", arms=(20, 10, 20, 10), look=(0.6, 0))
    x = lerp(1.9, 0.8, ease(clamp(lt / 0.8)))
    put(TEACH, c, cam, x, -1.2, t, expr="worried", walk=t * 1.6 if lt < 0.8 else None, arms=(40, 30, 70, 20), look=(-0.7, 0))


def d_iso(c, lt, d, t, cam):
    u = back(clamp((lt - 0.1) / 0.3))
    if u > 0:
        c.save(); c.translate(540, 1000); c.rotate(-8); c.scale(u, u)
        rrect(c, -330, -110, 660, 220, 30, (255, 255, 255), 0.95)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -110, 660, 220), 30, 30), P((40, 120, 220), stroke=14))
        text(c, "ISO 11540", 0, 35, F_CAP, 110, (40, 120, 220)); c.restore()


def d_iso_cap(c, lt, d, t, cam):
    s0 = wt(11, 5) - 0.05
    u = back(clamp((t - s0) / 0.22))
    if u > 0:
        c.save(); c.translate(540, 1020); c.rotate(-10); c.scale(1.6 - 0.6 * u, 1.6 - 0.6 * u)
        a = clamp((t - s0) / 0.1)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-310, -95, 620, 190), 26, 26), P((220, 50, 50), a, stroke=16))
        text(c, "ISO 11540", 0, 32, F_CAP, 100, (220, 50, 50), a); c.restore()


def d_eight(c, lt, d, t, cam):
    if t > wt(12, 7) - 0.1:
        pop_text(c, "8 LITERS / MIN", 540, 420, t - wt(12, 7) + 0.1, 78, YELLOW)


def d_fresh(c, lt, d, t, cam):
    put(LADY, c, cam, -0.55, -0.6, t, expr="shock", arms=(20, 10, 20, 10), look=(0.4, -0.2))
    put(BOSS, c, cam, 0.55, -0.6, t, expr="open_wide", arms=(150, 20, 20, 10), look=(-0.4, -0.2))
    pop_text(c, "\"IT'S FOR THE INK!\"", 540, 640, 1, 64, (160, 160, 170))
    c.drawLine(250, 640 - 20, 830, 640 - 20, P((230, 60, 60), stroke=12))


def d_alive(c, lt, d, t, cam):
    j = chew(DAVE, c, cam, *DAVE_P, t, sit=True, expr="happy_closed")
    hx, hy, R = j["head"][0], j["head"][1], j["R"]
    u = clamp(lt / 0.3)
    c.drawOval(skia.Rect.MakeXYWH(hx - R * 0.8, hy - R * 1.55, R * 1.6, R * 0.38), P((255, 220, 90), u, stroke=R * 0.09))
    for i in range(4): sparkle(c, hx + (i - 1.5) * R * 0.9, hy - R * (1.3 + 0.2 * (i % 2)), 22 + 8 * math.sin(lt * 5 + i), u)


def d_stare(c, lt, d, t, cam):
    chew(DAVE, c, cam, *DAVE_P, t, sit=True, expr="grin", chomp=lt < 0.25)
    put(LADY, c, cam, -0.8, -0.35, t, expr="angry", brow=-6, arms=(40, 100, 40, 100), look=(0.8, 0))
    put(BOSS, c, cam, 0.8, -0.35, t, expr="angry", brow=-6, arms=(40, 100, 40, 100), look=(-0.8, 0))


def d_stop(c, lt, d, t, cam):
    t_back = wt(15, 3) + 0.35
    if t < t_back:
        put(DAVE, c, cam, *DAVE_P, t, sit=True, expr="worried", arms=(20, 10, 60, 40), look=(0.4, 0), sweat=0.8)
    else:
        j = chew(DAVE, c, cam, *DAVE_P, t, sit=True, expr="grin")
        if math.sin(t * 9) > 0.5: pop_text(c, "CHOMP", j["head"][0] - j["R"] * 1.3, j["head"][1] + j["R"] * 0.2, 1, 62, WHITE, 0, -0.2)


# ------------------------------------------------------------------ shots
HOOK = (([0.25, 2.05, 1.35], [0, 1.25, 0], 42), ([0.18, 1.95, 1.05], [0, 1.27, 0], 40))
WIDE_OFF = (([0, 1.45, 3.4], [0, 1.0, -1.5], 50), ([0, 1.45, 3.0], [0, 1.0, -1.5], 50))
TUBE = (([0, 1.5, 3.6], [0, 1.4, 0], 46), ([0, 1.5, 3.2], [0, 1.4, 0], 46))
TUBE_C = (([0.25, 1.6, 2.1], [0, 1.4, 0], 42), ([0.15, 1.55, 1.8], [0, 1.45, 0], 42))
GAUGE = (([1.4, 1.6, 1.95], [1.05, 1.5, 0.1], 40), ([1.33, 1.58, 1.7], [1.05, 1.5, 0.1], 40))
CLASS = (([0, 1.35, 3.0], [0, 0.85, -2], 50), ([0, 1.35, 2.6], [0, 0.85, -2], 50))
CLS = lambda lt, d, t: dict()
DAVE_C = close(*DAVE_P, dist=2.6, side=0.3, h=1.05, fov=40)
LADY_C = close(*LADY_P, dist=2.9, side=0.35)
BOSS_C = close(*BOSS_P, dist=2.9, side=-0.35)
DUO = (([0, 1.45, 3.4], [0, 1.25, -0.6], 46), ([0, 1.45, 3.1], [0, 1.25, -0.6], 46))
TW = lambda **kw: (lambda lt, d, t: dict(dict(t=t, mode="tube", capY=0.9), **kw))

SHOTS = [
    # L0 hook: the hole
    S(0.0, "macro", HOOK, MAC(hole=1), d_hook),
    S(wt(0, 10) - 0.05, "office", DUO, OFF, d_ink),
    # L1
    S(wt(1, 0) - 0.05, "macro", (([0.1, 1.9, 1.7], [0, 1.1, 0], 44), ([0.05, 1.9, 1.5], [0, 1.15, 0], 44)), MAC(hole=1), d_notx),
    S(wt(1, 2) - 0.05, "office", DAVE_C, OFF, d_swallow),
    # L2 Dave
    S(wt(2, 0) - 0.05, "office", WIDE_OFF, OFF, d_meet),
    S(wt(2, 3) - 0.05, "office", close(*DAVE_P, dist=2.2, side=-0.2, h=1.1, fov=38), OFF, d_chomp),
    S(wt(2, 5) - 0.05, "office", (([0.8, 1.2, -1.6], [0.55, 1.0, -2.55], 38), ([0.72, 1.15, -1.8], [0.55, 1.0, -2.55], 38)), OFF),
    # L3 gross
    S(wt(3, 0) - 0.05, "office", LADY_C, OFF, d_gross_l),
    S(wt(3, 2) - 0.05, "office", DAVE_C, OFF, d_danger),
    # L4 kids
    S(wt(4, 0) - 0.05, "classroom", CLASS, CLS, d_kids),
    S(wt(4, 4) - 0.05, "classroom", close(0.0, -1.5, dist=2.4, side=0.2, h=0.95, fov=40), CLS, d_kid_close),
    # L5 wrong pipe
    S(wt(5, 0) - 0.05, "classroom", close(0.0, -1.5, dist=2.2, side=-0.2, h=0.95, fov=40), CLS, d_kid_oops),
    S(wt(5, 2) - 0.05, "macro", TUBE, st_slip),
    # L6 cork
    S(wt(6, 0) - 0.05, "macro", TUBE_C, TW(hole=0, air=1)),
    S(wt(6, 6) - 0.05, "macro", (([1.9, 1.2, 2.2], [0, 1.1, 0], 44), ([1.7, 1.15, 1.95], [0, 1.1, 0], 44)), TW(hole=0, air=1), d_cork),
    # L7 nothing gets through
    S(wt(7, 0) - 0.05, "macro", TUBE, TW(hole=0, air=1, gauge=True, needle=0), d_blocked),
    S(wt(7, 4) - 0.05, "macro", GAUGE, TW(hole=0, air=1, gauge=True, needle=0), d_gauge_zero),
    # L8 the hole
    S(wt(8, 0) - 0.05, "macro", (([0.3, 2.0, 2.0], [0, 1.15, 0], 44), ([0.2, 2.0, 1.6], [0, 1.2, 0], 44)), lambda lt, d, t: dict(t=t, hole=round(seg(t, wt(8, 5) - 0.05, wt(8, 5) + 0.25), 4)), d_drill),
    S(wt(8, 6) - 0.05, "macro", (([0.02, 2.3, 0.55], [0, 1.3, 0], 40), ([0.02, 2.0, 0.45], [0, 1.3, 0], 40)), MAC(hole=1), d_hole_close),
    # L9 air flows through
    S(wt(9, 0) - 0.05, "macro", TUBE, TW(hole=1, air=0.35)),
    S(wt(9, 7) - 0.05, "macro", TUBE_C, TW(hole=1, air=1), d_flow),
    # L10 breathing until help arrives
    S(wt(10, 0) - 0.05, "macro", GAUGE, lambda lt, d, t: dict(t=t, mode="tube", capY=0.9, hole=1, air=1, gauge=True, needle=round(0.6 * ease(clamp(lt / 0.9)), 4)), d_breath),
    S(wt(10, 5) - 0.05, "classroom", (([0.5, 1.25, 2.2], [0.4, 0.85, -1.4], 48), ([0.45, 1.25, 1.95], [0.4, 0.85, -1.4], 48)), CLS, d_help),
    # L11 ISO
    S(wt(11, 0) - 0.05, "globe", (([0, 0.3, 8.2], [0, 0, 0], 40), ([0, 0.1, 6.8], [0, 0, 0], 40)), lambda lt, d, t: dict(t=t), d_iso),
    S(wt(11, 5) - 0.1, "macro", (([0.35, 1.7, 2.6], [0, 0.95, 0], 44), ([0.25, 1.7, 2.3], [0, 0.95, 0], 44)), MAC(hole=1, air=0.6), d_iso_cap),
    # L12 eight liters
    S(wt(12, 0) - 0.05, "macro", (([0.7, 1.7, 3.7], [0.5, 1.4, 0], 46), ([0.65, 1.65, 3.3], [0.5, 1.4, 0], 46)), lambda lt, d, t: dict(t=t, mode="tube", capY=0.9, hole=1, air=1, gauge=True, needle=round(0.6 + 0.25 * seg(t, wt(12, 5), wt(12, 8)), 4))),
    S(wt(12, 7) - 0.05, "macro", GAUGE, lambda lt, d, t: dict(t=t, mode="tube", capY=0.9, hole=1, air=1, gauge=True, needle=round(0.8 + 0.05 * math.sin(lt * 4), 4)), d_eight),
    # L13 not for freshness
    S(wt(13, 0) - 0.05, "office", DUO, OFF, d_fresh),
    # L14 keeps Dave alive
    S(wt(14, 0) - 0.05, "office", DAVE_C, OFF, d_alive),
    # L15 callback
    S(wt(15, 0) - 0.05, "office", WIDE_OFF, OFF, d_stare),
    S(wt(15, 2) - 0.05, "office", close(*DAVE_P, dist=2.2, side=0.2, h=1.1, fov=38), OFF, d_stop),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("THIS HOLE ISN'T", "FOR THE INK")


def overlay(c, t):
    a = 1 - seg(t, 3.3, 3.6)
    if a > 0:
        u = 1.0 + 0.04 * math.sin(t * 6)
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOKTXT[0], 0, 0, F_CAP, 74, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOKTXT[1], 0, 88, F_CAP, 80, YELLOW, a, stroke=14, scol=(10, 10, 14))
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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=5)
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
    sfx(wt(1, 0) + 0.1, "cinematic-slam-big", -18)
    sfx(wt(2, 1), "pop-small-in", -14)
    for k in range(4): sfx(wt(2, 3) + k * 0.35, "pop-small-in", -20)
    sfx(wt(3, 3), "tone-ding-high", -16)
    sfx(wt(5, 2), "riser-1s-soft", -18)
    sfx(wt(6, 9), "cinematic-slam-big", -16)
    sfx(wt(7, 0) + 0.2, "data-decrease-short", -14)
    sfx(wt(8, 5), "tone-ding-high", -12); sfx(wt(8, 5), "shimmer-medium-bright", -18)
    sfx(wt(9, 7), "riser-1s-soft", -20)
    sfx(wt(11, 5) - 0.05, "boom-hit-medium", -14)
    sfx(wt(12, 5), "data-countup-medium", -18); sfx(wt(12, 7), "tone-ding-high", -14)
    sfx(wt(14, 3), "shimmer-long-sparkle", -18)
    sfx(wt(15, 3) + 0.35, "pop-small-in", -10)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep02_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=8)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep02.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
