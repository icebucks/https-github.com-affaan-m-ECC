"""Episode 69 v2 (TikTok: Part 66): "I'LL REMEMBER IT" vs WRITES A LIST – promised by Part 65.
Split screen: same shop, same 6 things, both came for MILK.  Frame 0: both push a cart, above him a thought cloud with 6 things, above her a list.
Time-lapse MINUTE 0 -> 30: the things in his cloud vanish one by one while his cart fills with nonsense, she ticks off her list.
4.75 s: "Something... white?" and he grabs toilet paper.  TURN 6.4 s: back home at the breakfast table, cereal, no milk.
He: "...I forgot the MILK?!"  She: "Six things. One list."  Second turn: he writes it down (8.95 s) and gets the milk.
Loop: whip cut.  Everyday situation, no numbers claimed."""
import math
import random
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 66                     # TikTok part number (internal episode 69)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
END_T0 = 9.6
LOOP0 = 12.0
MILK_T = 10.7                  # he finally has the milk
G = 1300
S = 1.17
CS = 1.2                       # cart scale
lib.END_Y_MAX = 1385           # end line on the floor below the bowls
K = 2.2
SPLIT = 168
HX = 14
SX = 226
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same shop. Same 6 things.\nWho forgets the milk?"
CTA = "Part 67 next:\nthe 'it won't rain' guy"
END_TXT = "Write it down."
TALK = [(0.95, "h", "I'll remember it."), (4.75, "h", "Something... white?"), (7.0, "h", "...I forgot the MILK?!"), (8.25, "s", "Six things. One list.")]
ITEMS = ["milk", "eggs", "bread", "cheese", "apple", "banana"]
WRONG = [("chips", 2.7), ("duck", 3.15), ("cactus", 3.6), ("donut", 4.05), ("soda", 4.4), ("paper", 5.35)]
GONE = {"eggs": 2.6, "banana": 3.05, "bread": 3.5, "apple": 3.95, "cheese": 4.35, "milk": 4.75}
TICK = {"eggs": 2.5, "bread": 2.95, "cheese": 3.4, "apple": 3.85, "banana": 4.3, "milk": 4.75}

IDLE = dict(stand(), lean=0, head=0, arm_f=14, elb_f=18, arm_b=-12, elb_b=14)
WRITE = dict(stand(), lean=5, head=14, arm_f=44, elb_f=66, arm_b=30, elb_b=74)
SHOCK = dict(stand(), lean=-8, head=-8, arm_f=118, elb_f=112, arm_b=-14, elb_b=20)
PROUD = dict(stand(), lean=-3, head=-6, arm_f=66, elb_f=60, arm_b=-14, elb_b=16)


def tl(t): return t - LOOP0 if t >= LOOP0 else t
def seg_l(t, a, b): return clamp((t - a) / (b - a))
def shade(col, k): return tuple(int(clamp(v * k, 0, 255)) for v in col)
def back(x): x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def home(t): return TURN <= t < LOOP0
def run_len(t, a, b, v): return v * max(0.0, min(t, b) - a)


def dist(t, who): t = tl(t) if t >= LOOP0 else t; return run_len(t, 0, LAPSE0, 95) + run_len(t, LAPSE0, LAPSE1, 360) + run_len(t, LAPSE1, TURN, 95)


def pose_of(t, who):
    if not home(t):
        ph = 2 * math.pi * dist(t, who) / 155.0; p = dict(walk(ph, lean=7, stride=22, arm=0)); p.update(arm_f=52, elb_f=38, arm_b=46, elb_b=42)
        x = tl(t)
        if who == "h": p["head"] = 6 * math.sin(x * 9) * seg(x, 2.4, 2.8) - 10 * seg(x, 4.7, 4.9) * (1 - seg(x, 5.7, 5.9))
        else: p["head"] = 8 * abs(math.sin(x * 3.2))
        return p
    p = dict(IDLE)
    if who == "h":
        p = mix(p, SHOCK, seg(t, TURN + 0.1, TURN + 0.32) * (1 - seg(t, 8.6, 8.9))); p = mix(p, WRITE, seg(t, 8.95, 9.15) * (1 - seg(t, 10.35, 10.6))); p = dict(mix(p, PROUD, seg(t, MILK_T, MILK_T + 0.25)))
        if t < 8.9: p["head"] += 6 * math.sin(t * 8)
        if 9.15 < t < 10.35: p["elb_f"] += 7 * math.sin(t * 30)
    else:
        p = dict(mix(p, PROUD, seg(t, TURN + 0.05, TURN + 0.3))); p["head"] = p.get("head", 0) + 3 * math.sin(t * 3)
    return p


# ------------------------------------------------------------------ things (centred, about 40 units high)
def item(c, n, x, y, s=1.0, a=1.0, rot=0.0):
    if a <= 0.01 or s <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    def R(l, t_, r, b, col, rad=2): q = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, t_, r, b), rad, rad); c.drawRRect(q, P(col, a)); c.drawRRect(q, P(INK, a, stroke=2.4))
    def O(cx, cy, rx, ry, col, st=2.4): q = skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry); c.drawOval(q, P(col, a)); c.drawOval(q, P(INK, a, stroke=st))
    def F(pts, col): p = skia.Path(); [(p.lineTo if i else p.moveTo)(*q) for i, q in enumerate(pts)]; p.close(); c.drawPath(p, P(col, a)); c.drawPath(p, P(INK, a, stroke=2.4))
    if n == "milk": R(-12, -8, 12, 21, (250, 252, 255)); F([(-12, -8), (12, -8), (7, -18), (-7, -18)], (90, 160, 230)); R(-7, -22, 7, -17, (90, 160, 230), 1); c.drawRect(skia.Rect.MakeLTRB(-11, 0, 11, 11), P((90, 160, 230), a)); text(c, "MILK", 0, 8.6, F_CAP, 8.6, (255, 255, 255), a)
    elif n == "eggs": R(-21, 2, 21, 15, (176, 160, 146), 4); [O(q, 0, 6.2, 8, (255, 238, 216)) for q in (-13, 0, 13)]; c.drawRect(skia.Rect.MakeLTRB(-19, 4, 19, 13), P((176, 160, 146), a))
    elif n == "bread": R(-20, -8, 20, 14, (222, 160, 92), 9); [c.drawLine(q, -6, q + 5, 3, P((170, 108, 54), a, stroke=2.6)) for q in (-11, -2, 7)]
    elif n == "cheese": F([(-20, 14), (20, 14), (20, -2), (-20, 6)], (255, 208, 84)); F([(-20, 6), (20, -2), (8, -12)], (255, 226, 130)); [c.drawCircle(q, w, 2.6, P((226, 164, 44), a)) for q, w in ((-6, 10), (6, 7), (14, 10))]
    elif n == "apple": O(-5, 3, 11, 13, (226, 62, 56)); O(5, 3, 11, 13, (226, 62, 56)); c.drawOval(skia.Rect.MakeLTRB(-12, -7, 12, 13), P((226, 62, 56), a)); c.drawLine(0, -8, 3, -17, P((110, 70, 40), a, stroke=3)); c.drawOval(skia.Rect.MakeLTRB(3, -17, 14, -11), P((90, 170, 80), a))
    elif n == "banana": p = skia.Path(); p.moveTo(-18, -8); p.quadTo(-10, 16, 18, 8); p.quadTo(20, 4, 17, 1); p.quadTo(-2, 4, -11, -11); p.close(); c.drawPath(p, P((255, 220, 80), a)); c.drawPath(p, P(INK, a, stroke=2.4))
    elif n == "chips": F([(-15, -18), (15, -18), (12, 0), (15, 18), (-15, 18), (-12, 0)], (232, 70, 60)); O(0, 1, 9, 6, (255, 212, 90), 1.6)
    elif n == "duck": O(-1, 7, 15, 10, (255, 214, 60)); O(8, -8, 9, 9, (255, 214, 60)); c.drawCircle(11, -10, 1.8, P(INK, a)); F([(16, -9), (24, -6), (16, -4)], (246, 140, 40))
    elif n == "cactus": R(-10, 6, 10, 20, (206, 110, 70)); R(-6, -20, 6, 6, (80, 160, 90), 6); R(-16, -12, -9, 0, (80, 160, 90), 3); R(9, -8, 16, 2, (80, 160, 90), 3)
    elif n == "donut": O(0, 0, 17, 17, (240, 140, 180)); O(0, 0, 5.5, 5.5, (250, 240, 226)); [c.drawLine(11 * math.cos(q), 11 * math.sin(q), 11 * math.cos(q) + 3, 11 * math.sin(q) + 2, P((255, 255, 255), a, stroke=2.4)) for q in range(6)]
    elif n == "soda": R(-9, -16, 9, 17, (70, 190, 160), 3); c.drawRect(skia.Rect.MakeLTRB(-8, -4, 8, 6), P((250, 250, 250), a))
    elif n == "paper": R(-17, -10, 17, 17, (252, 252, 252), 3); O(0, -10, 17, 7, (252, 252, 252)); O(0, -10, 6, 2.6, (190, 160, 120)); c.drawLine(17, 6, 17, 22, P((236, 236, 240), a, stroke=3))
    c.restore()


# ------------------------------------------------------------------ world
def shop(c, t, a, b, who):
    d = dist(t, who); wall = (224, 232, 226) if who == "s" else (214, 222, 230); c.drawRect(skia.Rect.MakeLTRB(a, G - 900, b, G), P(wall)); c.drawRect(skia.Rect.MakeLTRB(a, G - 262, b, G - 250), P((240, 110, 90) if who == "h" else (90, 170, 130)))
    cols = [(236, 110, 96), (255, 206, 96), (110, 178, 226), (140, 200, 130), (196, 150, 220), (250, 250, 250), (246, 160, 90)]
    c.drawRect(skia.Rect.MakeLTRB(a, G - 236, b, G - 6), P((150, 158, 172)))
    for j in range(3):
        y = G - 170 + j * 76; r = random.Random(j * 5 + 1); c.drawRect(skia.Rect.MakeLTRB(a, y - 60, b, y), P((122, 130, 146))); W0 = 34; n = 24; o = d % (W0 * n)
        for i in range(n):
            x = -120 + ((i * W0 - d * 0.8 + 120) % (W0 * n)); w, h, col = 20 + r.random() * 9, 30 + r.random() * 20, cols[r.randrange(7)]
            if a - 40 < x < b + 10: q = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, y - h, x + w, y), 3, 3); c.drawRRect(q, P(col)); c.drawRect(skia.Rect.MakeLTRB(x + 3, y - h * 0.62, x + w - 3, y - h * 0.32), P((255, 255, 255), 0.65)); c.drawRRect(q, P(INK, 0.7, stroke=2))
        c.drawRect(skia.Rect.MakeLTRB(a, y, b, y + 8), P((232, 236, 240))); c.drawLine(a, y + 8, b, y + 8, P(INK, 0.5, stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(a, G - 6, b, G + 500), P((226, 222, 212)))
    for i in range(-1, 12): x = -120 + ((i * 70 - d) % 840); c.drawLine(x + 40, G - 6, x - 60, G + 500, P((200, 196, 186), stroke=3))
    for y in (24, 70, 134, 220): c.drawLine(a, G + y, b, G + y, P((200, 196, 186), stroke=3))


def kitchen(c, t, a, b, x, who):
    wall = (250, 226, 190) if who == "s" else (214, 220, 214); c.drawRect(skia.Rect.MakeLTRB(a, G - 900, b, G), P(wall))
    for i in range(12):
        for j in range(3): q = skia.Rect.MakeXYWH(a + i * 26, G - 150 + j * 26 - 26, 25, 25); c.drawRect(q, P(shade(wall, 1.06 if (i + j) % 2 else 0.95)))
    w = skia.Rect.MakeXYWH(x + 34, G - 262, 74, 78); c.drawRect(w, P((160, 214, 246))); c.drawCircle(x + 88, G - 238, 13, P((255, 236, 140))); c.drawRect(w, P((255, 252, 244), stroke=8)); c.drawLine(x + 71, G - 262, x + 71, G - 184, P((255, 252, 244), stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(a, G - 20, b, G - 6), P((255, 252, 244))); fl = (190, 146, 104); c.drawRect(skia.Rect.MakeLTRB(a, G - 6, b, G + 500), P(fl)); [c.drawLine(a, G + 26 + i * 50, b, G + 26 + i * 50, P(shade(fl, 0.86), stroke=3)) for i in range(8)]


def cart(c, t, x, who):
    """x = left end of the basket"""
    y1 = G - 34; ty = G - 88; T = tl(t); d = dist(t, who); things = [(n, tt) for n, tt in WRONG] if who == "h" else sorted(TICK.items(), key=lambda q: q[1])
    for i, (n, tt) in enumerate(things):
        u = seg_l(T, tt, tt + 0.28)
        if u > 0 and t < LOOP0: px = x + 15 + 20 * (i % 3) + 4 * (i // 3); py = ty + 12 - 18 * (i // 3) + 1.6 * math.sin(t * 24 + i); item(c, n, lerp(x + 74, px, ease(u)), lerp(ty - 92, py, u * u), 0.86, 1.0, (i * 37 % 30) - 15 + 120 * (1 - u))
    p = skia.Path(); p.moveTo(x - 4, ty); p.lineTo(x + 78, ty + 4); p.lineTo(x + 68, y1); p.lineTo(x + 8, y1); p.close(); c.drawPath(p, P((226, 232, 240), 0.35))
    for i in range(1, 6): c.drawLine(x - 4 + 13.6 * i, ty + i * 0.7, x + 8 + 10 * i, y1, P((120, 128, 144), stroke=2.2))
    for q in (0.35, 0.7): c.drawLine(x - 4 + 12 * q, lerp(ty, y1, q), x + 78 - 10 * q, lerp(ty + 4, y1, q), P((120, 128, 144), stroke=2.2))
    c.drawPath(p, P(INK, stroke=7)); c.drawPath(p, P((206, 212, 224), stroke=3)); hc = (226, 74, 66) if who == "h" else (70, 160, 120)
    for w, col in ((8, INK), (4, (206, 212, 224))): c.drawLine(x - 4, ty, x - 14, ty - 12, P(col, stroke=w)); c.drawLine(x + 8, y1, x + 2, G - 12, P(col, stroke=w)); c.drawLine(x + 2, G - 14, x + 66, G - 14, P(col, stroke=w))
    c.drawLine(x - 22, ty - 12, x - 8, ty - 12, P(INK, stroke=11)); c.drawLine(x - 22, ty - 12, x - 8, ty - 12, P(hc, stroke=6))
    for q in (6, 62): c.drawCircle(x + q, G - 3, 8, P((60, 62, 74))); c.drawCircle(x + q, G - 3, 8, P(INK, stroke=3)); an = d / 8; c.drawLine(x + q, G - 3, x + q + 6 * math.cos(an), G - 3 + 6 * math.sin(an), P((200, 204, 214), stroke=2.4))


def table(c, t, x, who):
    y = G - 74; x0, x1 = x + 36, x + 136; wood = (176, 116, 72)
    for q in (x0 + 10, x1 - 14): c.drawRect(skia.Rect.MakeLTRB(q, y, q + 9, G + 4), P(shade(wood, 0.85))); c.drawRect(skia.Rect.MakeLTRB(q, y, q + 9, G + 4), P(INK, stroke=3))
    q = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, y - 4, x1, y + 8), 4, 4); c.drawRRect(q, P(wood)); c.drawRRect(q, P(INK, stroke=3.4)); u = back(seg_l(t, TURN, TURN + 0.25)); bx = x + 62; full = seg(t, 7.0, 7.7) if who == "s" else seg(t, MILK_T + 0.35, MILK_T + 0.9)
    things = [("cactus", 122, 0), ("chips", 101, 0), ("duck", 118, 38), ("paper", 96, 36)] if who == "h" else [("bread", 116, 0), ("eggs", 116, 24), ("apple", 107, 45), ("banana", 125, 44)]
    for n, dx, up in things: item(c, n, x + dx, y - 21 - up + (3 if n in ("bread", "eggs") else 0) - 40 * (1 - u), 0.86)
    # bowl with cereal
    c.drawOval(skia.Rect.MakeLTRB(bx - 20, y - 26, bx + 20, y - 14), P(lerpc((232, 176, 96), (252, 252, 255), full))); r = random.Random(2)
    for i in range(11): c.drawCircle(bx - 15 + r.random() * 30, y - 22 + r.random() * 5 - (3 if full < 0.5 else 0), 3.2, P((214, 140, 60))); 
    p = skia.Path(); p.moveTo(bx - 21, y - 20); p.quadTo(bx - 16, y - 4, bx, y - 4); p.quadTo(bx + 16, y - 4, bx + 21, y - 20); p.quadTo(bx, y - 11, bx - 21, y - 20); p.close(); c.drawPath(p, P((90, 160, 230) if who == "h" else (240, 120, 100))); c.drawPath(p, P(INK, stroke=3))
    pour = (t - 6.8) / 1.0 if who == "s" else (t - MILK_T - 0.25) / 0.75
    if who == "s" or t >= MILK_T:
        k = seg(pour, 0, 0.2) * (1 - seg(pour, 0.85, 1.05)); mx, my = (x + 88, y - 24) if who == "h" else (x + 90, y - 24); ox = 0 if who == "s" else -90 * (1 - ease(seg_l(t, MILK_T, MILK_T + 0.25)))
        if 0.2 < pour < 0.9: c.drawLine(bx + 4, y - 62, bx + 2, y - 22, P(INK, stroke=9)); c.drawLine(bx + 4, y - 62, bx + 2, y - 22, P((252, 252, 255), stroke=5))
        item(c, "milk", lerp(mx, bx + 26, k), lerp(my, y - 70, k) + ox, 1.0, 1.0, -112 * k)


def paper_hand(c, j, a):
    if a <= 0.02: return
    h = j["hand_f"]; c.save(); c.translate(h[0] + 2, h[1] - 4); c.rotate(-14); c.scale(a, a); r = skia.Rect.MakeLTRB(-4, -20, 22, 8); c.drawRect(r, P((255, 253, 244))); c.drawRect(r, P(INK, stroke=2.6)); [c.drawLine(0, -14 + i * 6, 17, -14 + i * 6, P((150, 160, 180), stroke=2)) for i in range(3)]; c.restore()


# ------------------------------------------------------------------ panels above the heads (screen coordinates)
def cloud(c, cx, cy, t):
    x = tl(t); hot = home(t); lst = hot and t >= 9.2
    if lst: return sheet(c, cx, cy, t, "h")
    for q, (dx, dy, r) in enumerate(((-60, 128, 13), (-40, 108, 19))): c.drawCircle(cx + dx, cy + dy, r, P((255, 255, 255))); c.drawCircle(cx + dx, cy + dy, r, P(INK, stroke=5))
    B = [(-112, 10, 56), (-62, -44, 62), (10, -58, 66), (84, -38, 60), (116, 16, 54), (62, 46, 56), (-20, 50, 62), (-78, 44, 50)]
    for w in (1, 0):
        for dx, dy, r in B: r += 3 * math.sin(t * 3 + dx); c.drawCircle(cx + dx, cy + dy, r + (5 if w else 0), P(INK if w else (255, 255, 255)))
    c.drawRect(skia.Rect.MakeLTRB(cx - 100, cy - 50, cx + 100, cy + 50), P((255, 255, 255)))
    if hot:
        z = 2.7 + 0.12 * math.sin(t * 9); item(c, "milk", cx, cy, z); k = back(seg_l(t, TURN + 0.25, TURN + 0.45)); q = 62 * k
        for w, col in ((30, INK), (18, (232, 60, 52))): [c.drawLine(cx - q, cy - f * q, cx + q, cy + f * q, P(col, stroke=w)) for f in (1, -1)] if k > 0 else None
        return
    for i, n in enumerate(ITEMS):
        px, py = cx - 88 + 88 * (i % 3), cy - 40 + 82 * (i // 3); g = seg_l(x, GONE[n], GONE[n] + 0.3) if t < LOOP0 else 0
        if g < 1: item(c, n, px, py - 50 * g, (1.75 if n == "milk" else 1.55) * (1 + 0.5 * g), 1 - g)
        if g > 0.4: text(c, "?", px, py + 24, F_CAP, 66, (150, 156, 172), seg_l(g, 0.4, 1))


def sheet(c, cx, cy, t, who):
    x = tl(t); c.save(); c.translate(cx, cy); c.rotate(-2 if who == "s" else 2); r = skia.Rect.MakeLTRB(-140, -106, 140, 106); c.save(); c.translate(6, 8); c.drawRect(r, P((0, 0, 0), 0.25)); c.restore(); c.drawRect(r, P((255, 252, 236))); c.drawRect(r, P(INK, stroke=6)); c.drawLine(-104, -103, -104, 103, P((240, 140, 130), stroke=3))
    if who == "h":
        w = seg_l(t, 9.3, 10.2); text(c, "MILK"[:int(round(4 * w))], 14, 34, F_CAP, 92, (40, 60, 120)); k = back(seg_l(t, MILK_T, MILK_T + 0.25))
        if k > 0.02: [c.drawLine(56, 62, 56 + 24 * k, 84, P(col, stroke=q)) or c.drawLine(56 + 24 * k, 84, 56 + 70 * k, 84 - 60 * k, P(col, stroke=q)) for q, col in ((24, INK), (14, (70, 190, 100)))]
    else:
        for i, n in enumerate(ITEMS):
            px, py = (-84 if i < 3 else 24), -66 + 62 * (i % 3); item(c, n, px + 22, py + 6, 1.15); q = skia.Rect.MakeXYWH(px + 54, py - 12, 34, 34); c.drawRect(q, P((255, 255, 255))); c.drawRect(q, P(INK, stroke=4)); k = 1.0 if home(t) else (back(seg_l(x, TICK[n], TICK[n] + 0.2)) if t < LOOP0 else 0)
            if k > 0.02: [c.drawLine(px + 58, py + 4, px + 69, py + 16, P(col, stroke=w)) or c.drawLine(px + 69, py + 16, px + 69 + 24 * k, py + 16 - 32 * k, P(col, stroke=w)) for w, col in ((15, INK), (9, (70, 190, 100)))]
    c.restore()


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G); J = {}
    for who, x, a, b in (("h", HX, -400, SPLIT - 4), ("s", SX, SPLIT + 4, 700)):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(a, G - 900, b, G + 500)); hm = home(t); kitchen(c, t, max(a, -60), b, x, who) if hm else shop(c, t, max(a, -60), min(b, 440), who)
        if hm: table(c, t, x, who)
        kw = {} if hm else dict(reach={"f": (x + 38, G - 121), "b": (x + 33, G - 121)})
        J[who] = figure(c, x, G, pose_of(t, who), s=S, facing=1, body=H_BODY if who == "h" else S_BODY, rim=((150, 190, 255), 0.5) if who == "h" else ((255, 220, 170), 0.6), light=(1, -0.6), **kw)
        if not hm: c.save(); c.translate(x + 54, G); c.scale(CS, CS); c.translate(0, -G); cart(c, t, 0, who); c.restore()
        elif who == "h": paper_hand(c, J[who], seg(t, 9.0, 9.2) * (1 - seg(t, 10.35, 10.5)))
        c.restore()
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30))); c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 200, 180), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {k: to_screen(v["head"]) for k, v in J.items()}; vignette(c, 0.22); cloud(c, 245, 672, t); sheet(c, 722, 672, t, "s"); x = tl(t); na = 1 - seg(t, 0.95, 1.2)
    if na > 0: chip(c, 240, 1408, "I'LL REMEMBER IT", GREY, size=28, a=na); chip(c, 720, 1408, "WRITES A LIST", AMBER, size=28, a=na)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4)) if t < LOOP0 else 0
    if t < 9.3 or t >= LOOP0:
        if TURN <= t < 9.3: chip(c, 470, 985, "BACK HOME", RED, size=36 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else: m = int(30 * seg_l(x, LAPSE0, LAPSE1)) if t < LOOP0 else 0; chip(c, 455, 1065, f"MINUTE {m}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=30 + 5 * lapse)
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if not home(t):
        k = sum(1 for n in ITEMS if x < GONE[n]) if t < LOOP0 else 6; j = sum(1 for n in ITEMS if x >= TICK[n]) if t < LOOP0 else 0
        chip(c, 245, 535, f"REMEMBERS {k} OF 6", GREY if k > 2 else RED, size=29); chip(c, 722, 535, f"{j} OF 6 ✓" if j else "ALL ON THE LIST", AMBER, size=29)
    elif t < 8.95: chip(c, 245, 535, "NO MILK", RED, size=34, pop=pop); chip(c, 722, 535, "6 OF 6 ✓", AMBER, size=34, pop=pop)
    else: ok = t >= MILK_T; chip(c, 245, 535, "GOT THE MILK ✓" if ok else "WRITES IT DOWN...", AMBER if ok else GREY, size=30, pop=1 + 0.25 * (1 - seg(t, MILK_T, MILK_T + 0.25)) * ok); chip(c, 722, 535, "6 OF 6 ✓", AMBER, size=31)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2)); hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 200, 320, 700), 842, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 20), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15], ["sfx", LAPSE0, "time-clock-fast", -12], ["sfx", 4.4, "riser-2s-soft", -10]]
    ev += [["sfx", v, "pop-small-in", -14] for v in GONE.values()] + [["sfx", 5.6, "pop-medium-in", -10]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.25, "pop-medium-in", -8]]
    ev += [["sfx", 8.95, "pop-small-in", -10], ["sfx", MILK_T, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge69_RememberIt_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep69_v2",
         [0.0, 0.5, 1.4, 2.6, 3.6, 4.6, 5.2, 5.8, 6.5, 7.4, 8.6, 9.6, 10.9, 11.4, 12.3])
