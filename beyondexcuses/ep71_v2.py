"""Episode 71 v2 (TikTok: Part 68): "I'M NOT LOST" vs ASKS FOR DIRECTIONS – promised by Part 67.
Split screen over one street.  Frame 0: both stand at the same fountain and look for the pizza place; he marches off pointing ahead, she asks a local.
Cards above the heads: HIS ROUTE (loops round the block) vs HER ROUTE (one short line).  Time-lapse MINUTE 0 -> 20: he walks past the same fountain and the same
dog again and again (the pizza place is right next to the fountain and slides past behind him – rewatch bait), she is there after a few steps and eats.
4.75 s: "Ooh, a NEW fountain!"  TURN 6.4 s: same fountain, 3rd time: "...it's the SAME one?!"  She: "I just asked."
Second turn (8.95 s): the split line disappears – the pizza place is right next to him.  She saved him a slice.  Loop: whip cut."""
import math
import random
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 68                     # TikTok part number (internal episode 71)
TURN = 6.4
LAPSE0, LAPSE1 = 2.3, 5.9
MERGE = 8.95
END_T0 = 9.8
LOOP0 = 12.0
G = 1300
S = 1.17
K = 2.2
SPLIT = 168
HX = 46
SX = 232
PER = 560                      # length of the block; he walks round it
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
L_BODY = (176, 214, 190)
HOOK = "Same street. Same pizza place.\nWho eats first?"
CTA = "Part 69 next:\nthe 'one trip' guy"
END_TXT = "Just ask. Eat sooner."
TALK = [(0.5, 1.5, "h", "I'm not lost."), (1.4, 2.35, "l", "Right there."), (4.75, 5.95, "h", "Ooh, a NEW fountain!"), (7.0, 8.2, "h", "...it's the SAME one?!"), (8.2, 9.3, "s", "I just asked.")]
lib.END_Y_MAX = 1385

IDLE = dict(stand(), lean=0, head=0, arm_f=10, elb_f=14, arm_b=-10, elb_b=14)
POINT = dict(stand(), lean=-2, head=-4, arm_f=88, elb_f=4, arm_b=-14, elb_b=20)
ASK = dict(stand(), lean=3, head=-3, arm_f=46, elb_f=50, arm_b=-8, elb_b=12)
STUN = dict(stand(), lean=-6, head=-10, arm_f=30, elb_f=60, arm_b=-34, elb_b=40)


def tl(t): return t - LOOP0 if t >= LOOP0 else t
def seg_l(t, a, b): return clamp((t - a) / (b - a))
def shade(col, k): return tuple(int(clamp(v * k, 0, 255)) for v in col)
def back(x): x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def merged(t): return 0.0 if t >= LOOP0 else seg(t, MERGE, MERGE + 0.25)


START, FIN = 122.0, 95.0                                                  # screen x of the fountain at the start / at the turn


def dist(t):
    """how far he has walked: slow start, fast time-lapse, stop at the turn"""
    x = tl(t); v0 = 34.0; total = START - FIN + 2 * PER; d = v0 * min(x, LAPSE0)
    if x > LAPSE0: d += (total - 40 - v0 * LAPSE0) * (0.25 * seg_l(x, LAPSE0, LAPSE1) + 0.75 * seg(x, LAPSE0, LAPSE1))
    if x > LAPSE1: d += 40 * (1 - (1 - seg_l(x, LAPSE1, TURN)) ** 2)
    return min(d, total)


def off_h(t): return START - dist(t)                                      # screen x of fountain number 0
def go(t): return seg(tl(t), 2.35, 3.25)
def off_s(t): return lerp(200, FIN, go(t))
def sx(t): return lerp(SX, 268, go(t))
def hx(t): return HX if t >= LOOP0 else lerp(HX, 184, seg(t, MERGE + 0.15, MERGE + 1.05))
def minute(t): x = tl(t); return 0 if t >= LOOP0 else int(20 * seg_l(x, LAPSE0, LAPSE1) + 0.001)
def count(t): return 1 + sum(off_h(t) + k * PER < START + 8 for k in (1, 2)) if t < LOOP0 else 1


def pose_of(t, who):
    x = tl(t)
    if who == "h":
        w = walk(dist(t) / 100 * 2 * math.pi, lean=7, stride=26, arm=30); w["head"] = -8
        if x < 2.3: w["arm_f"], w["elb_f"] = 92 + 4 * math.sin(x * 9), 6
        if t >= LOOP0: return w
        up = seg(t, 2.1, 2.4); w = dict(w)
        p = mix(w, dict(STUN, head=-10 + 5 * math.sin(t * 7)), seg(t, TURN - 0.05, TURN + 0.15)); p = mix(p, dict(IDLE, head=-3), seg(t, 8.5, 8.8)); m = seg(t, MERGE + 0.15, MERGE + 0.25) * (1 - seg(t, MERGE + 0.9, MERGE + 1.1)); p = mix(p, walk(2 * math.pi * (hx(t) - HX) / 100, lean=10, stride=28, arm=30), m)
        return mix(p, dict(IDLE, arm_f=52, elb_f=70, head=-4 + 3 * math.sin(t * 8)), seg(t, MERGE + 1.1, MERGE + 1.4))
    if who == "s":
        m = seg(x, 2.35, 2.45) * (1 - seg(x, 3.1, 3.3)); p = mix(dict(ASK, arm_f=46 + 7 * math.sin(x * 7)), IDLE, seg(x, 1.6, 2.2)); p = mix(p, walk(2 * math.pi * 141 * go(t) / 100, lean=6, stride=26, arm=26), m)
        return mix(p, dict(IDLE, arm_f=50, elb_f=80 + 16 * math.sin(t * 5), head=3 * math.sin(t * 5)), seg(x, 3.2, 3.5)) if t < LOOP0 else p
    return mix(dict(IDLE, head=3 * math.sin(x * 4)), dict(POINT, arm_f=92 + 4 * math.sin(x * 10)), seg(x, 1.2, 1.4))


# ------------------------------------------------------------------ world: one block, 560 units long; fountain at 0, dog at 46, pizza place 122..420
def house(c, x, w, h, col, seed):
    r = skia.Rect.MakeLTRB(x, G - h - 22, x + w, G - 22); c.drawRect(r, P(col)); c.drawRect(r, P(INK, stroke=3)); c.drawRect(skia.Rect.MakeLTRB(x - 3, G - h - 30, x + w + 3, G - h - 20), P(shade(col, 0.72)))
    for i in range(int(w // 34)):
        for j in range(int(h // 46)): q = skia.Rect.MakeXYWH(x + 11 + i * 34, G - h - 8 + j * 46, 15, 24); c.drawRect(q, P((208, 232, 246) if (i * 3 + j + seed) % 4 else (255, 226, 150))); c.drawRect(q, P(INK, 0.7, stroke=2.4))


def pizza_icon(c, x, y, s, a=1.0, n=8, left=8):
    c.drawOval(skia.Rect.MakeLTRB(x - 1.16 * s, y - 0.34 * s, x + 1.16 * s, y + 0.34 * s), P((236, 238, 244), a)); c.drawOval(skia.Rect.MakeLTRB(x - 1.16 * s, y - 0.34 * s, x + 1.16 * s, y + 0.34 * s), P(INK, a, stroke=3))
    for i in range(left): r = skia.Rect.MakeLTRB(x - s, y - 0.3 * s - 2, x + s, y + 0.3 * s - 2); p = skia.Path(); p.moveTo(x, y - 2); p.arcTo(r, 200 + i * 360 / n, 360 / n, False); p.close(); c.drawPath(p, P((250, 200, 84), a)); c.drawPath(p, P((176, 96, 40), a, stroke=2)); an = math.radians(200 + (i + 0.5) * 360 / n); c.drawOval(skia.Rect.MakeXYWH(x + 0.62 * s * math.cos(an) - 3.4, y - 2 + 0.19 * s * math.sin(an) - 2, 6.8, 4), P((206, 52, 44), a))


def slice_(c, x, y, s, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); p = skia.Path(); p.moveTo(-s, -0.35 * s); p.quadTo(0, -0.75 * s, s, -0.35 * s); p.lineTo(0, 1.3 * s); p.close(); c.drawPath(p, P((250, 200, 84))); c.drawPath(p, P(INK, stroke=3)); q = skia.Path(); q.moveTo(-s, -0.35 * s); q.quadTo(0, -0.75 * s, s, -0.35 * s); c.drawPath(q, P(INK, stroke=9)); c.drawPath(q, P((204, 130, 60), stroke=5)); [c.drawCircle(dx * s, dy * s, 0.19 * s, P((206, 52, 44))) for dx, dy in ((-0.3, 0.0), (0.32, 0.05), (0, 0.5))]; c.restore()


def pizzeria(c, x):
    r = skia.Rect.MakeLTRB(x, G - 318, x + 298, G - 22); c.drawRect(r, P((244, 214, 170))); c.drawRect(r, P(INK, stroke=4)); c.drawRect(skia.Rect.MakeLTRB(x - 5, G - 330, x + 303, G - 314), P((150, 62, 46))); sg = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + 62, G - 304, x + 236, G - 256), 8, 8); c.drawRRect(sg, P((208, 52, 44))); c.drawRRect(sg, P(INK, stroke=4)); text(c, "PIZZA", x + 149, G - 267, F_CAP, 40, (255, 240, 200))
    for i in range(12):
        ax = x + 8 + i * 23.5; p = skia.Path(); p.moveTo(ax, G - 246); p.lineTo(ax + 23.5, G - 246); p.lineTo(ax + 23.5, G - 216); p.quadTo(ax + 11.75, G - 200, ax, G - 216); p.close(); c.drawPath(p, P((214, 60, 50) if i % 2 == 0 else (252, 246, 236))); c.drawPath(p, P(INK, stroke=3))
    for a, b, col in ((20, 116, (255, 236, 176)), (184, 280, (255, 236, 176))): q = skia.Rect.MakeLTRB(x + a, G - 196, x + b, G - 92); c.drawRect(q, P(col)); c.drawRect(q, P(INK, stroke=4)); c.drawLine(x + (a + b) / 2, G - 196, x + (a + b) / 2, G - 92, P(INK, 0.7, stroke=3))
    q = skia.Rect.MakeLTRB(x + 126, G - 192, x + 174, G - 22); c.drawRect(q, P((120, 66, 44))); c.drawRect(q, P(INK, stroke=4)); c.drawCircle(x + 166, G - 106, 4, P((255, 214, 110)))


def fountain(c, x, t):
    for w, cc in ((4, INK), (0, (176, 186, 200))): c.drawRoundRect(skia.Rect.MakeLTRB(x - 54 - w, G - 48 - w, x + 54 + w, G - 8 + w), 9, 9, P(cc)); c.drawRect(skia.Rect.MakeLTRB(x - 9 - w, G - 112 - w, x + 9 + w, G - 46), P(cc)); c.drawOval(skia.Rect.MakeLTRB(x - 32 - w, G - 124 - w, x + 32 + w, G - 102 + w), P(cc))
    c.drawOval(skia.Rect.MakeLTRB(x - 48, G - 56, x + 48, G - 40), P((96, 176, 230))); c.drawOval(skia.Rect.MakeLTRB(x - 48, G - 56, x + 48, G - 40), P(INK, stroke=3)); c.drawOval(skia.Rect.MakeLTRB(x - 26, G - 122, x + 26, G - 110), P((96, 176, 230)))
    for i in range(18):
        u = (t * 1.3 + i / 18) % 1; q = 1 if i % 2 else -1; c.drawCircle(x + q * 40 * u * (0.55 + 0.45 * ((i * 7) % 5) / 4), G - 118 - 92 * u * (1 - u) * 1.9 + 66 * u * u, 4, P((140, 206, 246))); 
    c.drawLine(x, G - 114, x, G - 150, P((140, 206, 246), stroke=6)); c.drawCircle(x, G - 152, 6, P((190, 228, 250)))


def dog(c, x, t, tilt=0.0):
    col = (214, 150, 84); wag = 22 * math.sin(t * 11)
    for w, cc in ((7, INK), (0, col)):
        c.save(); c.translate(x + 17, G - 9); c.rotate(-50 + wag); c.drawLine(0, 0, 24, 0, P(cc, stroke=7 + w)); c.restore(); c.drawOval(skia.Rect.MakeLTRB(x - 15 - w / 2, G - 50 - w / 2, x + 19 + w / 2, G + 1 + w / 2), P(cc)); [c.drawLine(x + d, G - 24, x + d, G - 2, P(cc, stroke=9 + w)) for d in (-10, 0)]
    c.save(); c.translate(x - 7, G - 62); c.rotate(tilt)
    for w, cc in ((3.5, INK), (0, col)): c.drawOval(skia.Rect.MakeLTRB(-19 - w, -17 - w, 17 + w, 17 + w), P(cc)); c.drawOval(skia.Rect.MakeLTRB(-31 - w, -2 - w, -7 + w, 15 + w), P(cc if w else (240, 200, 150)))
    c.drawOval(skia.Rect.MakeLTRB(3, -17, 19, 13), P((150, 92, 48))); c.drawOval(skia.Rect.MakeLTRB(3, -17, 19, 13), P(INK, stroke=3)); c.drawCircle(-9, -5, 3.2, P(INK)); c.drawCircle(-29, 2, 4.2, P(INK)); c.restore()


def tree(c, x):
    c.drawLine(x, G - 20, x, G - 130, P(INK, stroke=17)); c.drawLine(x, G - 20, x, G - 130, P((136, 90, 56), stroke=10))
    for w, cc in ((4, INK), (0, (96, 178, 104))): [c.drawCircle(x + dx, G - 168 + dy, r + w, P(cc)) for dx, dy, r in ((-28, 12, 32), (26, 10, 34), (0, -22, 38))]


def strip(c, t, o):
    x = tl(t); c.drawRect(skia.Rect.MakeLTRB(-60, G - 660, 450, G), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, G - 660), (0, G)], [skia.Color(96, 176, 240), skia.Color(214, 238, 250)])))
    for i, (cx, cy, r) in enumerate(((40, -520, 30), (230, -560, 36), (380, -500, 28))): X = (cx + 6 * x) % 560 - 60; [c.drawCircle(X + dx * r, G + cy + dy * r, q * r, P((255, 255, 255), 0.92)) for dx, dy, q in ((-1, 0.2, 0.7), (0, 0, 1), (1, 0.2, 0.75))]
    for k in range(-1, 4):
        b = o + k * PER
        if b > 620 or b < -PER - 60: continue
        house(c, b - 108, 78, 210, (232, 168, 138), 1); house(c, b - 30, 76, 262, (168, 196, 214), 2); house(c, b + 46, 74, 186, (238, 206, 142), 3); pizzeria(c, b + 122)
    c.drawRect(skia.Rect.MakeLTRB(-60, G - 22, 450, G + 60), P((222, 214, 200))); c.drawLine(-60, G - 22, 450, G - 22, P(INK, 0.7, stroke=3)); [c.drawLine(q, G - 22, q - 24, G + 60, P((0, 0, 0), 0.12, stroke=3)) for q in [-120 + (o + 2 * PER) % 56 + i * 56 for i in range(12)]]
    c.drawRect(skia.Rect.MakeLTRB(-60, G + 60, 450, G + 72), P((240, 234, 222))); c.drawRect(skia.Rect.MakeLTRB(-60, G + 72, 450, G + 400), P((116, 120, 134))); [c.drawRect(skia.Rect.MakeXYWH(-140 + (o + 2 * PER) % 80 + i * 80, G + 150, 46, 8), P((240, 226, 170), 0.9)) for i in range(8)]
    for k in range(-1, 4):
        b = o + k * PER
        if -PER - 60 < b < 620: tree(c, b - 78); fountain(c, b, t)


def table(c, x, t):
    left = 8 - int(7 * seg_l(t, 3.6, 8.0)) if t < LOOP0 else 8; left = max(1, left) if t < MERGE + 1.15 or t >= LOOP0 else 0; y = G - 104
    for w, cc in ((5, INK), (0, (150, 96, 60))): c.drawLine(x, y, x, G, P(cc, stroke=8 + w)); c.drawLine(x - 22, G, x + 22, G, P(cc, stroke=7 + w)); c.drawOval(skia.Rect.MakeLTRB(x - 42 - w / 2, y - 9 - w / 2, x + 42 + w / 2, y + 11 + w / 2), P(cc if w else (214, 60, 50)))
    pizza_icon(c, x, y - 7, 28, left=left)


# ------------------------------------------------------------------ cards above the heads (screen coordinates)
LOOPPTS = [(-96, 44), (84, 44), (84, -26), (-96, -26), (-96, 44)]


def along(pts, u):
    ls = [math.dist(a, b) for a, b in zip(pts, pts[1:])]; d = clamp(u) * sum(ls); out = [pts[0]]
    for a, b, l in zip(pts, pts[1:], ls):
        if d >= l: out.append(b); d -= l
        else: out.append((lerp(a[0], b[0], d / l), lerp(a[1], b[1], d / l))); break
    return out


def route(c, pts, col, w=9):
    p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]
    for q, k in ((w + 7, INK), (w, col)): pt = P(k, stroke=q); pt.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, pt)


def card(c, cx, cy, t, who):
    hot = TURN <= t < LOOP0; c.save(); c.translate(cx, cy); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-150, -104, 150, 104), 20, 20); c.save(); c.translate(6, 8); c.drawRRect(r, P((0, 0, 0), 0.25)); c.restore(); c.drawRRect(r, P((238, 242, 232))); c.save(); c.clipRRect(r, True)
    for bx in (-150, -72, 6, 108):
        for by in (-46, 0, 66): c.drawRoundRect(skia.Rect.MakeXYWH(bx + 4, by - 8, {-150: 40, -72: 58, 6: 58, 108: 50}[bx], {-46: 8, 0: 32, 66: 40}[by]), 5, 5, P((206, 222, 196)))
    c.restore(); c.drawRRect(r, P(INK, stroke=6)); text(c, "HIS ROUTE" if who == "h" else "HER ROUTE", 0, -64, F_CAP, 32, INK); gx, gy = -50, 44
    if who == "h":
        d = clamp(dist(t) / (START - FIN + 2 * PER)) * 2; n = int(min(d, 1.999)); 
        for k in range(n + 1): o = -5 * k; pts = [(x_ - o * (1 if x_ > 0 else -1), y_ - o * (1 if y_ > 0 else -1)) for x_, y_ in LOOPPTS]; route(c, along(pts, d - k), ((90, 130, 230), (236, 140, 40))[k], 8)
        e = along(LOOPPTS, d - n)[-1]; c.drawCircle(*e, 13, P(INK)); c.drawCircle(*e, 9, P((226, 58, 50)))
    else: pts = along([(-96, 44), (gx, gy)], go(t) if t < LOOP0 else 0); route(c, pts, (60, 180, 90), 10); c.drawCircle(*pts[-1], 13, P(INK)); c.drawCircle(*pts[-1], 9, P((60, 180, 90)))
    show = back(seg_l(t, TURN + 0.1, TURN + 0.35)) if who == "h" and hot else 1 if who == "s" and (1.5 < tl(t) and t < LOOP0) else 0
    if show > 0.03: c.save(); c.translate(gx + 4, gy - 4); c.scale(show, show); c.drawCircle(0, 0, 25, P(INK)); c.drawCircle(0, 0, 21, P((255, 250, 236))); slice_(c, 0, -3, 11); c.restore()
    else: text(c, "?", 118 if who == "h" else 118, 90, F_CAP, 44, (200, 60, 50))
    c.restore()


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    x = tl(t); m = merged(t); J = {}; c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G); Hx, Sx = hx(t), sx(t)
    def draw_h():
        for k in range(4):
            b = off_h(t) + k * PER
            if -80 < b < 260: dog(c, b + 46, t, 16 * math.sin(t * 2.5) * (1 if t > 4 else 0.3))
        kw = dict(reach={"f": (Hx + 48, G - 128)}) if MERGE + 1.3 < t < LOOP0 else {}
        J["h"] = figure(c, Hx, G, pose_of(t, "h"), s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=(1, -0.6), **kw)
        if MERGE + 1.3 < t < LOOP0: q = J["h"]["hand_f"]; slice_(c, q[0] + 5, q[1] - 10, 15, 20)
        if t < LOOP0 and TURN < t < MERGE: [c.drawOval(skia.Rect.MakeXYWH(J["h"]["head"][0] + 24 + 12 * ((t * 1.6 + i / 2) % 1), J["h"]["head"][1] - 20 + 46 * ((t * 1.6 + i / 2) % 1) ** 2, 6, 10), P((120, 200, 250), 1 - (t * 1.6 + i / 2) % 1)) for i in range(2)]
    def draw_s():
        if off_s(t) - FIN < 112: dog(c, off_s(t) + 46, t) if m <= 0 and go(t) < 0.999 and False else None
        lx = off_s(t) + 112 - 120 * seg(x, 2.5, 3.5)
        if t < 3.6 or t >= LOOP0: J["l"] = figure(c, lx, G, pose_of(t, "l"), s=S, facing=-1 if x < 1.2 else 1, body=L_BODY, rim=((220, 255, 230), 0.5), light=(1, -0.6)); hd = J["l"]["head"]; c.drawRoundRect(skia.Rect.MakeLTRB(hd[0] - 24, hd[1] - 34, hd[0] + 24, hd[1] - 14), 10, 10, P((90, 130, 210))); c.drawRoundRect(skia.Rect.MakeLTRB(hd[0] - 24, hd[1] - 34, hd[0] + 24, hd[1] - 14), 10, 10, P(INK, stroke=4)); f = -1 if x < 1.2 else 1; c.drawLine(hd[0], hd[1] - 14, hd[0] + f * 34, hd[1] - 14, P(INK, stroke=8))
        tx = off_s(t) + 222; eat = 3.5 < t < LOOP0; kw = dict(reach={"f": (Sx + 26, G - 168 + 14 * math.sin(t * 5))}) if eat and t < 8.0 else {}
        J["s"] = figure(c, Sx, G, pose_of(t, "s"), s=S, facing=1 if t < MERGE + 0.1 or t >= LOOP0 else -1, body=S_BODY, rim=((255, 220, 170), 0.6), light=(1, -0.6), **kw); table(c, tx, t)
        if eat and t < 8.0: q = J["s"]["hand_f"]; slice_(c, q[0] + 3, q[1] - 10, 15, 25)
    if m < 1:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-60, G - 900, SPLIT, G + 500)); strip(c, t, off_h(t)); draw_h(); c.restore()
        c.save(); c.clipRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 460, G + 500)); strip(c, t, off_s(t)); draw_s(); c.restore()
    else: strip(c, t, FIN); draw_s(); draw_h()
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30), 1 - m)); c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    for f0, a in ((TURN, 0.7), (MERGE, 0.35)):
        if f0 <= t < f0 + 0.16: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), a * (1 - seg(t, f0, f0 + 0.16))))
    heads = {k: to_screen(v["head"]) for k, v in J.items()}; vignette(c, 0.22); card(c, 240, 672, t, "h"); card(c, 716, 672, t, "s"); na = 1 - seg(t, 0.95, 1.2)
    if na > 0: chip(c, 235, 1408, "I'M NOT LOST", GREY, size=28, a=na); chip(c, 712, 1408, "ASKS FOR DIRECTIONS", AMBER, size=27, a=na)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.3)) if t < LOOP0 else 0
    if t < 9.0 or t >= LOOP0: hot = TURN <= t < 9.0; chip(c, 470, 1220, f"MINUTE {minute(t)}" + ("  >>" if lapse > 0.5 else ""), RED if hot else AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 5 * lapse)
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5); n = count(t); tc = [PER * k / 1.0 for k in (1, 2)]
    if t < TURN or t >= LOOP0: chip(c, 240, 535, "FOUNTAIN ×%d" % n if n > 1 else "KNOWS THE WAY", AMBER if n > 1 else GREY, size=32 if n > 1 else 27); chip(c, 716, 535, "ASKS A LOCAL" if x < 3.3 else "ALREADY THERE ✓", AMBER, size=29)
    elif t < MERGE: chip(c, 240, 535, "SAME FOUNTAIN ×3", RED, size=28, pop=pop); chip(c, 716, 535, "ALREADY THERE ✓", AMBER, size=29, pop=pop)
    else: chip(c, 240, 535, "IT WAS RIGHT THERE", GREY if t < MERGE + 1.1 else AMBER, size=26, pop=1 + 0.25 * (1 - seg(t, MERGE, MERGE + 0.25))); chip(c, 716, 535, "SAVED HIM A SLICE ✓", AMBER, size=27)
    for ts, te, who, txt in TALK:
        if ts < t < te and who in heads:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, te - 0.2, te)); hx2, hy2 = heads[who]; low = t > TURN; by = 1080 if low else 842
            bubble(c, (292 if len(txt) > 15 and who == "h" else 250 if who == "h" else 670 if who == "s" else 720), by, txt, a, "speech", tail=(hx2 + 20, hy2 + 30) if low else (hx2, hy2 - 50), size=38 if len(txt) > 15 else 42, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15], ["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", 3.3, "tone-ding-high", -14], ["sfx", 4.4, "riser-2s-soft", -9]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.1, "pop-medium-in", -8]]
    ev += [["sfx", MERGE, "shimmer-medium-bright", -9], ["sfx", MERGE, "whoosh-medium-soft", -10], ["sfx", MERGE + 1.3, "pop-medium-in", -9], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge71_NotLost_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep71_v2",
         [0.0, 0.9, 1.9, 2.8, 3.4, 4.0, 4.9, 5.7, 6.5, 7.5, 8.6, 9.4, 10.6, 11.4, 12.3])
