"""Episode 70 v2 (TikTok: Part 67): "IT WON'T RAIN" vs TAKES AN UMBRELLA – promised by Part 66.
Split screen over one street: same bus stop, same small grey cloud.  Frame 0: he points at the sun, she has an umbrella in her hand.
Cards above the heads: MY GUESS (sun, sun, sun) vs FORECAST (sun, cloud, rain).  Time-lapse 8:00 -> 8:20: the cloud grows over both.
4.75 s: first drop on his nose, "That was a bird."  TURN 6.4 s: lightning, downpour, he holds a newspaper over his head, she opens the umbrella.
He: "...it's just WATER?!"  She: "It was in the forecast."  Second turn (8.95 s): the split line disappears, he comes under her umbrella.
Loop: whip cut.  Everyday situation, no numbers claimed."""
import math
import random
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 67                     # TikTok part number (internal episode 70)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
MERGE = 8.95
END_T0 = 9.8
LOOP0 = 12.0
G = 1300
S = 1.17
K = 2.2
SPLIT = 168
HX = 46
SX = 262
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same bus stop. Same cloud.\nWho stays dry?"
CTA = "Part 68 next:\nthe 'I'm not lost' guy"
END_TXT = "Check it. Stay dry."
TALK = [(0.95, "h", "It won't rain."), (4.75, "h", "That was a bird."), (7.0, "h", "...it's just WATER?!"), (8.2, "s", "It was in the forecast.")]
lib.END_Y_MAX = 1385

IDLE = dict(stand(), lean=0, head=0, arm_f=10, elb_f=14, arm_b=-10, elb_b=14)
POINT0 = dict(stand(), lean=-2, head=-8, arm_f=96, elb_f=24, arm_b=-12, elb_b=16)
POINT1 = dict(stand(), lean=-6, head=-14, arm_f=146, elb_f=6, arm_b=-14, elb_b=20)
WET = dict(stand(), lean=8, head=12, arm_f=8, elb_f=10, arm_b=-4, elb_b=10, knee_f=10, knee_b=10)
HOLD = dict(stand(), lean=0, head=-3, arm_f=40, elb_f=80, arm_b=-8, elb_b=14)


def tl(t): return t - LOOP0 if t >= LOOP0 else t
def seg_l(t, a, b): return clamp((t - a) / (b - a))
def shade(col, k): return tuple(int(clamp(v * k, 0, 255)) for v in col)
def back(x): x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def grey(t): return 0.0 if t >= LOOP0 else 0.75 * seg(t, LAPSE0, LAPSE1) + 0.25 * seg(t, TURN - 0.1, TURN + 0.1)
def rain(t): return 0.0 if t >= LOOP0 else 0.12 * seg(t, 5.3, 6.2) + 0.88 * seg(t, TURN - 0.02, TURN + 0.18)
def opened(t): return 0.0 if t >= LOOP0 else back(seg_l(t, TURN + 0.02, TURN + 0.27))
def merged(t): return 0.0 if t >= LOOP0 else seg(t, MERGE, MERGE + 0.25)
def hx(t): return HX if t >= LOOP0 else lerp(HX, SX - 52, seg(t, MERGE + 0.1, MERGE + 0.95))
def ux(t): return SX + 12 - 34 * (seg(t, MERGE + 0.1, MERGE + 0.8) if t < LOOP0 else 0)
def paper_on(t): return 0.0 if t >= LOOP0 else seg(t, TURN + 0.25, TURN + 0.5) * (1 - seg(t, 8.6, 8.85))


def pose_of(t, who):
    x = tl(t)
    if who == "h":
        w = seg(x, 0.02, 0.24); p = mix(POINT0, POINT1, w); p = dict(p); p["arm_f"] += 5 * math.sin(x * 11) * w; p = mix(p, IDLE, seg(x, 2.1, 2.5))
        if t >= LOOP0: return p
        p = dict(p); p["head"] = p.get("head", 0) - 8 * seg(x, 4.7, 4.85) * (1 - seg(x, 5.8, 6.1)) + 4 * math.sin(x * 3)
        p = mix(p, WET, seg(t, TURN + 0.05, TURN + 0.3)); m = seg(t, MERGE + 0.1, MERGE + 0.2) * (1 - seg(t, MERGE + 0.85, MERGE + 1.0)); p = mix(p, walk(2 * math.pi * (hx(t) - HX) / 100, lean=8, stride=26, arm=28), m); p = mix(p, dict(IDLE, head=-4), seg(t, MERGE + 0.9, MERGE + 1.2))
        if TURN + 0.3 < t < MERGE: p = dict(p); p["lean"] = p.get("lean", 0) + 1.6 * math.sin(t * 38)
        return p
    p = dict(IDLE); p["arm_f"] = 16 + 9 * math.sin(x * 5); p["head"] = 3 * math.sin(x * 2.4)
    return p if t >= LOOP0 else mix(p, dict(HOLD, head=-3 + 3 * math.sin(t * 3)), seg(t, TURN - 0.02, TURN + 0.15))


# ------------------------------------------------------------------ world (one street for both halves)
def street(c, t):
    g = grey(t); x = tl(t); top, low = lerpc((104, 178, 240), (66, 74, 96), g), lerpc((206, 234, 250), (126, 134, 152), g); y0 = G - 660
    c.drawRect(skia.Rect.MakeLTRB(-60, y0, 440, G), skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeLinear([(0, y0), (0, G)], [skia.Color(*map(int, top)), skia.Color(*map(int, low))])))
    sx, sy = 392, G - 505; a = 1 - 0.9 * g
    for i in range(12): an = i * math.pi / 6 + x * 0.8; c.drawLine(sx + 34 * math.cos(an), sy + 34 * math.sin(an), sx + 48 * math.cos(an), sy + 48 * math.sin(an), P((255, 226, 110), a, stroke=6))
    c.drawCircle(sx, sy, 26, P((255, 226, 110), a))
    for i, (w, h, cc) in enumerate(((58, 132, (222, 150, 120)), (64, 168, (236, 200, 140)), (52, 118, (160, 190, 200)), (70, 150, (206, 170, 190)), (56, 178, (226, 180, 130)), (62, 126, (170, 200, 170)), (58, 160, (222, 160, 140)), (60, 140, (180, 186, 214)), (60, 170, (232, 196, 150)))):
        bx = -60 + sum((58, 64, 52, 70, 56, 62, 58, 60, 60)[:i]); col = lerpc(cc, (76, 80, 98), 0.72 * g); r = skia.Rect.MakeLTRB(bx, G - h - 40, bx + w, G - 20); c.drawRect(r, P(col)); c.drawRect(r, P(INK, 0.8, stroke=3)); c.drawRect(skia.Rect.MakeLTRB(bx - 2, G - h - 46, bx + w + 2, G - h - 36), P(shade(col, 0.75)))
        for a_ in range(3):
            for b_ in range(int(h // 40)): q = skia.Rect.MakeXYWH(bx + 7 + a_ * (w - 10) / 3, G - h - 26 + b_ * 38, 11, 18); c.drawRect(q, P(lerpc((214, 236, 248), (255, 222, 130), g if (i + a_ + b_) % 3 else 0.3 * g))); c.drawRect(q, P(INK, 0.6, stroke=2))
    n = 0.24 + 1.0 * seg(x, 1.6, LAPSE1) + 0.35 * seg(x, LAPSE1, TURN) if t < LOOP0 else 0.24; cx, cy = lerp(150, 176, seg(x, 1.6, LAPSE1)) + 5 * math.sin(x * 2.2) + 14 * min(x, 1.6), G - 470; col = lerpc((196, 202, 214), (74, 80, 100), g)
    for w, cc in ((6, INK), (0, col)):
        for dx, dy, r in ((-150, 14, 62), (-92, -22, 78), (-20, -46, 92), (62, -30, 84), (132, 6, 66), (40, 26, 72), (-50, 28, 74), (100, 32, 58), (-116, 36, 54)): c.drawCircle(cx + dx * n * 1.45, cy + dy * n, r * n + w, P(cc))
    for dx, dy, r in ((-60, -34, 50), (20, -58, 54), (84, -30, 40)): c.drawCircle(cx + dx * n * 1.45, cy + dy * n, r * n, P(shade(col, 1.14), 0.6))
    if x < 2.2: bx = -80 + 300 * x; by = G - 330 - 24 * math.sin(x * 2); f = 9 * math.sin(x * 22); p = skia.Path(); p.moveTo(bx - 17, by - f); p.quadTo(bx - 8, by - 8, bx, by); p.quadTo(bx + 8, by - 8, bx + 17, by - f); c.drawPath(p, P(INK, stroke=4))
    c.drawRect(skia.Rect.MakeLTRB(-60, G - 22, 440, G + 60), P(lerpc((214, 208, 198), (132, 136, 148), g))); c.drawLine(-60, G - 22, 440, G - 22, P(INK, 0.7, stroke=3)); [c.drawLine(-60 + i * 62, G - 22, -84 + i * 62, G + 60, P((0, 0, 0), 0.13, stroke=3)) for i in range(10)]
    c.drawRect(skia.Rect.MakeLTRB(-60, G + 60, 440, G + 72), P(lerpc((236, 232, 224), (160, 164, 176), g))); c.drawRect(skia.Rect.MakeLTRB(-60, G + 72, 440, G + 400), P(lerpc((112, 116, 130), (62, 66, 82), g))); [c.drawRect(skia.Rect.MakeXYWH(-50 + i * 86, G + 150, 48, 8), P((240, 226, 170), 0.9)) for i in range(6)]
    for px in (126, 344):                                                  # one sign per half
        c.drawLine(px, G - 6, px, G - 196, P(INK, stroke=10)); c.drawLine(px, G - 6, px, G - 196, P((150, 156, 170), stroke=5)); q = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(px - 21, G - 232, px + 21, G - 190), 6, 6); c.drawRRect(q, P((44, 110, 200))); c.drawRRect(q, P(INK, stroke=4)); text(c, "BUS", px, G - 204, F_CAP, 18, (255, 255, 255))


def puddles(c, t):
    k = seg(t, TURN + 0.1, 8.4) if t < LOOP0 else 0
    if k <= 0: return
    for cx, w in ((HX + 6, 64), (SX - 10, 50), (150, 40), (386, 36)): r = skia.Rect.MakeLTRB(cx - w * k, G + 8 - 9 * k, cx + w * k, G + 10 + 12 * k); c.drawOval(r, P((112, 146, 188), 0.75)); u = (t * 1.8 + cx * 0.01) % 1; c.drawOval(skia.Rect.MakeLTRB(cx - w * 0.6 * u, G + 9 - 5 * u, cx + w * 0.6 * u, G + 9 + 6 * u), P((230, 240, 255), 0.8 * (1 - u), stroke=2.5))


def drops(c, t):
    r = rain(t)
    if r <= 0: return
    rd = random.Random(5); o = opened(t); u0 = ux(t)
    for i in range(int(190 * r)):
        x = -70 + 520 * rd.random(); v = 900 + 260 * rd.random(); y = (rd.random() * 460 + t * v) % 460; X = x - 0.1 * y; Y = G - 420 + y
        if o > 0.5 and abs(X - u0) < 74 and Y > G - 280: continue
        c.drawLine(X, Y, X - 3, Y + 24, P((206, 226, 250), 0.75, stroke=2.6))
        if y > 415: c.drawLine(X - 6, Y + 22, X - 11, Y + 15, P((226, 238, 252), 0.8, stroke=2)); c.drawLine(X, Y + 22, X + 5, Y + 15, P((226, 238, 252), 0.8, stroke=2))


def umbrella(c, hand, t):
    o = opened(t); col = (232, 74, 74)
    if o < 0.04:
        c.save(); c.translate(*hand); c.rotate(8 * math.sin(tl(t) * 5)); p = skia.Path(); p.moveTo(-7, 8); p.lineTo(7, 8); p.lineTo(2, 78); p.lineTo(-2, 78); p.close(); c.drawPath(p, P(col)); c.drawPath(p, P(INK, stroke=4)); c.drawLine(0, 78, 0, 88, P(INK, stroke=4)); h = skia.Path(); h.moveTo(0, 8); h.lineTo(0, -10); h.quadTo(0, -20, 9, -18); c.drawPath(h, P(INK, stroke=9)); c.drawPath(h, P((150, 96, 56), stroke=5)); c.restore(); return
    X = ux(t); Y = G - 262; w, h = 84 * o, 42 * min(1.1, 0.5 + 0.5 * o); c.drawLine(*hand, X, Y - h + 4, P(INK, stroke=8)); c.drawLine(*hand, X, Y - h + 4, P((170, 176, 188), stroke=4)); c.drawLine(*hand, hand[0] + (hand[0] - X) * 0.1, hand[1] + 16, P(INK, stroke=10)); c.drawLine(*hand, hand[0] + (hand[0] - X) * 0.1, hand[1] + 16, P((150, 96, 56), stroke=6))
    p = skia.Path(); p.moveTo(X - w, Y); p.cubicTo(X - w * 0.9, Y - h * 1.3, X + w * 0.9, Y - h * 1.3, X + w, Y); [p.quadTo(X + w * (1 - (i + 0.5) / 2), Y - 13, X + w * (1 - (i + 1) / 2), Y) for i in range(4)]; p.close(); c.drawPath(p, P(col)); c.save(); c.clipPath(p, True); q = skia.Path(); q.moveTo(X, Y - h * 1.1); q.quadTo(X - w * 0.42, Y - h * 0.8, X - w * 0.5, Y); q.lineTo(X, Y); q.close(); c.drawPath(q, P(shade(col, 1.18))); c.drawPath(q, P(INK, 0.5, stroke=3)); c.restore(); c.drawPath(p, P(INK, stroke=5)); c.drawLine(X, Y - h * 0.98, X, Y - h * 0.98 - 9, P(INK, stroke=5))
    for i in range(10): u = (t * 2.4 + i * 0.1) % 1; an = math.pi * (0.12 + 0.076 * i); bx, by = X + w * 0.98 * math.cos(an), Y - h * 1.0 * math.sin(an); c.drawCircle(bx + 9 * math.cos(an) * u, by - 12 * u + 14 * u * u, 2.6, P((226, 238, 252), 1 - u))


def newspaper(c, j, t):
    a = paper_on(t)
    if a <= 0.02: return
    c.save(); c.translate(j["head"][0], j["head"][1] - 30); c.scale(1.4, 1.4); x, y = 0, 0; d = 13 * seg(t, 7.0, 8.4); y -= 26 * (1 - a); p = skia.Path(); p.moveTo(x - 40, y - 4 + d); p.quadTo(x - 18, y - 21, x, y - 23); p.quadTo(x + 18, y - 21, x + 42, y - 4 + d); p.lineTo(x + 40, y + 17 + d); p.quadTo(x + 18, y + 2, x, y); p.quadTo(x - 18, y + 2, x - 38, y + 17 + d); p.close(); c.drawPath(p, P((226, 224, 212), a)); c.drawPath(p, P(INK, a, stroke=4)); text(c, "NEWS", x + 1, y - 6, F_CAP, 13, (60, 62, 74), a); [c.drawLine(x + q * 24, y - 9 + d * 0.4 + k * 6, x + q * 34, y - 4 + d * 0.8 + k * 6, P((120, 122, 134), a, stroke=2)) for q in (-1, 1) for k in (0, 1)]
    for i in range(4): u = (t * 1.9 + i / 4) % 1; c.drawCircle(x + (-39 if i % 2 else 41), y + 18 + d + 60 * u * u, 3, P((190, 216, 246), (1 - u) * a))
    c.restore()


def drips(c, j, t):
    if not TURN + 0.2 < t < LOOP0: return
    hx_, hy = j["head"]
    for i in range(5): u = (t * 1.5 + i * 0.21) % 1; c.drawOval(skia.Rect.MakeXYWH(hx_ - 24 + 11 * i, hy + 10 + 100 * u * u, 5, 9), P((190, 216, 246), (1 - u) * (1 - 0.5 * seg(t, 10, 11))))


# ------------------------------------------------------------------ cards above the heads (screen coordinates)
def icon(c, kind, x, y, a=1.0):
    if kind == "sun": [c.drawLine(x + 24 * math.cos(i * math.pi / 4), y + 24 * math.sin(i * math.pi / 4), x + 34 * math.cos(i * math.pi / 4), y + 34 * math.sin(i * math.pi / 4), P((244, 176, 40), a, stroke=6)) for i in range(8)]; c.drawCircle(x, y, 18, P((255, 206, 70), a)); c.drawCircle(x, y, 18, P(INK, a, stroke=4)); return
    col = (176, 184, 200) if kind == "cloud" else (120, 130, 152); y -= 8 if kind == "rain" else 0
    for w, cc in ((4, INK), (0, col)): [c.drawCircle(x + dx, y + dy, r + w, P(cc, a)) for dx, dy, r in ((-17, 5, 13), (0, -6, 18), (18, 4, 14))]; c.drawRect(skia.Rect.MakeLTRB(x - 17, y + 4 - w, x + 18, y + 18 + w), P(cc, a))
    if kind == "rain": [c.drawLine(x - 14 + 14 * i, y + 27, x - 18 + 14 * i, y + 42, P((60, 130, 230), a, stroke=6)) for i in range(3)]


def clock01(t): x = tl(t); return 0.0 if t >= LOOP0 else seg_l(x, LAPSE0, LAPSE1)


def card(c, cx, cy, t, who):
    u = clock01(t); hot = TURN <= t < LOOP0; c.save(); c.translate(cx, cy); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-150, -100, 150, 100), 20, 20); c.save(); c.translate(6, 8); c.drawRRect(r, P((0, 0, 0), 0.25)); c.restore()
    c.drawRRect(r, P((255, 251, 236) if who == "h" else (232, 243, 255))); c.drawRRect(r, P(INK, stroke=6)); text(c, "MY GUESS" if who == "h" else "FORECAST", 0, -58, F_CAP, 33, (120, 104, 70) if who == "h" else (40, 90, 170)); act = min(2, int(u * 2 + 0.001)) if not hot else 2
    for i, (tm, a, b) in enumerate((("8:00", "sun", "sun"), ("8:10", "sun", "cloud"), ("8:20", "sun", "rain"))):
        x = -98 + 98 * i
        if i == act: q = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 45, -42, x + 45, 90), 12, 12); c.drawRRect(q, P((255, 214, 110), 0.75)); c.drawRRect(q, P(INK, stroke=4))
        icon(c, a if who == "h" else b, x, 4); text(c, tm, x, 78, F_CAP, 28, INK); done = 1 if i == 0 else back(seg_l(u, 0.5, 0.56)) if i == 1 else back(seg_l(t, TURN + 0.1, TURN + 0.3)) if hot else 0
        if t >= LOOP0: done = 1 if i == 0 else 0
        if done > 0.02 and not (i == 0 and tl(t) < 0.0):
            bad = who == "h" and i > 0; k = done
            for w, cc in ((17, INK), (10, (226, 58, 50) if bad else (60, 180, 90))):
                if bad: [c.drawLine(x - 30 * k, 4 - f * 30 * k, x + 30 * k, 4 + f * 30 * k, P(cc, stroke=w)) for f in (1, -1)]
                elif i <= act: c.drawLine(x + 14, 28, x + 22, 38, P(cc, stroke=w * 0.8)); c.drawLine(x + 22, 38, x + 22 + 18 * k, 38 - 24 * k, P(cc, stroke=w * 0.8))
    c.restore()


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    x = tl(t); m = merged(t); J = {}; c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G); street(c, t); puddles(c, t)
    for who, X in (("h", hx(t)), ("s", SX)):
        wet = seg(t, TURN, TURN + 0.6) if who == "h" and t < LOOP0 else 0; kw = {}
        if who == "h" and paper_on(t) > 0.02: a = paper_on(t); kw = dict(reach={"f": (X + 26, G - 236 + 8 * math.sin(t * 20)), "b": (X - 14, G - 234)}) if a > 0.5 else {}
        if who == "s" and opened(t) >= 0.04: kw = dict(reach={"f": (X + 34, G - 150)})
        J[who] = figure(c, X, G, pose_of(t, who), s=S, facing=1, body=lerpc(H_BODY, (138, 156, 190), wet) if who == "h" else S_BODY, rim=((150, 190, 255), 0.5) if who == "h" else ((255, 220, 170), 0.6), light=(1, -0.6), **kw)
        if who == "h": newspaper(c, J[who], t); drips(c, J[who], t)
        else: umbrella(c, J[who]["hand_f"], t)
    if 4.6 < t < 4.95: u = (t - 4.6) / 0.2; hx_, hy = J["h"]["head"]; c.drawOval(skia.Rect.MakeXYWH(hx_ + 16, lerp(hy - 150, hy - 6, min(1, u)), 8, 14), P((90, 160, 240), 1 if u < 1 else max(0, 1 - (u - 1) * 2)))
    drops(c, t); c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30), 1 - m)); c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    for f0, a in ((TURN, 0.85), (TURN + 0.2, 0.5), (7.85, 0.35)):
        if f0 <= t < f0 + 0.14: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((236, 240, 255), a * (1 - seg(t, f0, f0 + 0.14))))
    heads = {k: to_screen(v["head"]) for k, v in J.items()}; vignette(c, 0.22); card(c, 240, 672, t, "h"); card(c, 716, 672, t, "s"); na = 1 - seg(t, 0.95, 1.2)
    if na > 0: chip(c, 235, 1408, "IT WON'T RAIN", GREY, size=28, a=na); chip(c, 715, 1408, "TAKES AN UMBRELLA", AMBER, size=28, a=na)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4)) if t < LOOP0 else 0
    if t < 9.0 or t >= LOOP0: mi = int(20 * clock01(t) + 0.001); hot = TURN <= t < 9.0; chip(c, 470, 1220, f"8:{mi:02d}" + ("  >>" if lapse > 0.5 else ""), RED if hot else AMBER if lapse > 0.5 else (255, 240, 210), size=38 + 8 * lapse + (10 * (1 - seg(t, TURN, TURN + 0.3)) if hot else 0))
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0: chip(c, 240, 535, "LOOKS UP FOR 1 SECOND", GREY, size=25); chip(c, 716, 535, "CHECKED THE FORECAST", AMBER, size=25)
    elif t < MERGE: chip(c, 240, 535, "SOAKED", RED, size=34, pop=pop); chip(c, 716, 535, "DRY ✓", AMBER, size=34, pop=pop)
    else: chip(c, 240, 535, "UNDER HER UMBRELLA" if t > MERGE + 0.8 else "HELP...", AMBER if t > MERGE + 0.8 else GREY, size=27); chip(c, 716, 535, "SHARES IT ✓", AMBER, size=32, pop=1 + 0.25 * (1 - seg(t, MERGE, MERGE + 0.25)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2)); hx2, hy2 = heads[who]; by = 842 if who == "h" else 1080; low = who == "h" and t > TURN; by = 1080 if low else by
            bubble(c, 330 if who == "h" else 655, by, txt, a, "speech", tail=(hx2 + 34, hy2 - 16) if by < 900 else (hx2 + (20 if who == "h" else -34), hy2 + 30), size=42, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15], ["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", 3.7, "pop-medium-in", -10], ["sfx", 4.4, "riser-2s-soft", -9], ["sfx", 4.8, "pop-small-in", -8]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -5], ["sfx", TURN + 0.05, "whoosh-medium-soft", -8], ["sfx", TURN + 0.2, "boom-hit-medium", -8], ["sfx", 7.85, "boom-hit-medium", -12]]
    ev += [["sfx", MERGE, "whoosh-medium-soft", -10], ["sfx", MERGE + 0.9, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge70_WontRain_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep70_v2",
         [0.0, 0.5, 1.4, 2.8, 3.9, 4.75, 5.8, 6.45, 6.7, 7.5, 8.6, 9.3, 10.2, 11.4, 12.3])
