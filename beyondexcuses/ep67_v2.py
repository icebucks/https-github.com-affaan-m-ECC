"""Episode 67 v2 (TikTok: Part 64): "NO INSTRUCTIONS NEEDED" vs READS THE MANUAL – promised by Part 63.
Split screen: same flat-pack shelf.  Frame 0: he tosses the manual over his shoulder, she reads it.
Time-lapse MINUTE 0 -> 60: his shelf comes together fast but crooked (4 screws stay on the floor), hers straight and square.
5.3-6.1 s: both put three books on top.  TURN 6.4 s: his shelf collapses, hers holds.
He: "...EXTRA screws?!"  She: "Page three."  Second turn: he picks up the manual (8.95 s) and rebuilds it straight.
Loop: whip cut.  Everyday situation, no numbers claimed."""
import math
import random
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 64                     # TikTok part number (internal episode 67)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 30
SX = 212
SHX = 50                       # shelf: left edge relative to the figure
SW, SHH = 78, 200              # shelf width / height
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same shelf. Same box.\nWhich one holds?"
CTA = "Part 65 next:\nthe 'that light's always on' guy"
END_TXT = "Five minutes of reading."
TALK = [(0.95, "h", "I don't need instructions."), (4.3, "h", "Done. Easy."), (7.0, "h", "...EXTRA screws?!"), (8.25, "s", "Page three.")]
BOOKS = [((214, 78, 66), 5.45), ((72, 130, 200), 5.8), ((88, 168, 96), 6.15)]

IDLE = dict(stand(), lean=0, head=0, arm_f=14, elb_f=18, arm_b=-12, elb_b=14)
READ = dict(stand(), lean=3, head=14, arm_f=38, elb_f=72, arm_b=30, elb_b=74)
WORK = dict(stand(), lean=12, head=12, arm_f=62, elb_f=40, arm_b=40, elb_b=40)
PROUD = dict(hands_on_hips())
SHOCK = dict(stand(), lean=-8, head=-8, arm_f=118, elb_f=112, arm_b=-14, elb_b=20)
TOSS0 = dict(stand(), lean=-4, head=4, arm_f=96, elb_f=46, arm_b=-10, elb_b=16)
TOSS1 = dict(stand(), lean=-9, head=-4, arm_f=166, elb_f=66, arm_b=-14, elb_b=16)

# parts: (length, thickness, straight centre x, y above floor, rotation) – boards first lie in a pile
PARTS = [(SHH, 7, 3.5, SHH / 2, 90), (SW, 8, SW / 2, 14, 0), (SW, 8, SW / 2, 76, 0), (SW, 8, SW / 2, 138, 0), (SHH, 7, SW - 3.5, SHH / 2, 90), (SW + 8, 9, SW / 2, SHH + 3, 0)]
CROOK = [(1, 0, -3.0), (0, 0, 4.0), (0, 3, -8.0), (0, -3, 7.0), (-3, 0, 4.0), (0, 2, 5.0)]
FALL = [(30, 12, 8), (48, 5, 0), (30, 20, -16), (56, 26, 14), (52, 34, -7), (36, 44, 11)]


def tl(t): return t - LOOP0 if t >= LOOP0 else t


def progress(t, who):
    if t >= LOOP0: return 0.0
    if who == "s": return seg_l(t, 2.7, 5.0)
    return seg_l(t, 1.5, 4.4)


def seg_l(t, a, b): return clamp((t - a) / (b - a))


def broken(t): return 0.0 if t < TURN or t >= LOOP0 else seg_l(t, TURN, TURN + 0.42)
def rebuilt(t): return 0.0 if t < 9.95 or t >= LOOP0 else seg_l(t, 9.95, 11.25)


def hit(t): return abs(math.sin(t * 13))


def reading(t, who):
    if who == "s": return 1 - seg(t, 2.45, 2.7) if t < LOOP0 else 1.0
    return seg(t, 8.95, 9.2) * (1 - seg(t, 9.75, 9.95)) if t < LOOP0 else 0.0


def pose_of(t, who):
    x = tl(t)
    if who == "h" and (t >= LOOP0 or t < 1.5):
        p = mix(TOSS0, TOSS1, seg(x, 0.05, 0.28)); return mix(p, IDLE, seg(x, 0.4, 0.75))
    p = mix(IDLE, READ, reading(t, who)); w0, w1 = (1.4, 4.4) if who == "h" else (2.6, 5.0)
    k = seg(t, w0, w0 + 0.2) * (1 - seg(t, w1, w1 + 0.15))
    if who == "h": k = max(k, seg(t, 9.95, 10.1) * (1 - seg(t, 11.25, 11.4))) if t < LOOP0 else 0
    p = dict(mix(p, WORK, k)); p["arm_f"] += 34 * k * (hit(t) - 0.4); p["elb_f"] += 20 * k * hit(t + 0.05)
    if who == "h":
        p = mix(p, PROUD, seg(t, 4.5, 4.65) * (1 - seg(t, 5.15, 5.25)))
        p = dict(mix(p, SHOCK, seg(t, TURN + 0.08, TURN + 0.3) * (1 - seg(t, 8.6, 8.9))))
        if TURN < t < 8.9: p["head"] += 6 * math.sin(t * 8)
    elif TURN <= t < LOOP0:
        p = dict(mix(p, PROUD, seg(t, TURN + 0.2, TURN + 0.5))); p["head"] = p.get("head", 0) + 3 * math.sin(t * 3)
    return p


# ------------------------------------------------------------------ world
def shade(col, k): return tuple(int(clamp(v * k, 0, 255)) for v in col)


def room(c, t, x0, x1, x, who):
    wall = (206, 220, 226) if who == "h" else (240, 226, 204)
    c.drawRect(skia.Rect.MakeLTRB(x0, G - 900, x1, G), P(wall))
    for i in range(-4, 12): c.drawLine(x0 + i * 46, G - 900, x0 + i * 46, G - 26, P(shade(wall, 0.965), stroke=10))
    u = seg(t, LAPSE0, LAPSE1) if t < LOOP0 else 0.0; wx = x - 62
    c.drawRect(skia.Rect.MakeXYWH(wx, G - 268, 58, 92), P(lerpc((150, 206, 244), (255, 184, 120), u))); sy = G - 250 + 60 * u; c.save(); c.clipRect(skia.Rect.MakeXYWH(wx, G - 268, 58, 92)); c.drawCircle(wx + 14 + 30 * u, sy, 11, P((255, 236, 150))); c.restore()
    c.drawRect(skia.Rect.MakeXYWH(wx, G - 268, 58, 92), P((250, 248, 240), stroke=6)); c.drawLine(wx + 29, G - 268, wx + 29, G - 176, P((250, 248, 240), stroke=4))
    c.drawRect(skia.Rect.MakeLTRB(x0, G - 26, x1, G - 8), P((250, 248, 240))); fl = (176, 132, 92); c.drawRect(skia.Rect.MakeLTRB(x0, G - 8, x1, G + 500), P(fl))
    for i in range(7): c.drawLine(x0, G + 24 + i * 52, x1, G + 24 + i * 52, P(shade(fl, 0.86), stroke=3))
    r = random.Random(7)
    for i in range(16): gx = x0 + r.random() * (x1 - x0); gy = G - 8 + 52 * (i % 7) - 20; c.drawLine(gx, gy + 1, gx, gy + 51, P(shade(fl, 0.86), stroke=2.5))
    c.drawOval(skia.Rect.MakeLTRB(x - 60, G - 4, x + 150, G + 26), P((150, 70, 66) if who == "h" else (70, 120, 130)))


def plank(c, cx, cy, ln, th, rot, col):
    c.save(); c.translate(cx, cy); c.rotate(rot); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-ln / 2, -th / 2, ln / 2, th / 2), 2, 2); c.drawRRect(r, P(col)); c.drawLine(-ln / 2 + 6, -th * 0.1, ln / 2 - 8, -th * 0.1, P(shade(col, 0.86), stroke=1.4)); c.drawRRect(r, P(INK, stroke=2.4)); c.restore()


def part_state(t, who, i):
    ln, th, px, py, rot = PARTS[i]; n = len(PARTS)
    pile = (SW / 2 + (3 if i % 2 else -2), 5 + i * 8.6, 0.0)
    pr = progress(t, who); u = ease(clamp(pr * n - i)); tx, ty, tr_ = px, py, rot
    if who == "h": d = CROOK[i]; tx, ty, tr_ = px + d[0], py + d[1], rot + d[2]
    if who == "h" and LAPSE1 < t < TURN: w = seg(t, 5.3, TURN); tr_ += 1.6 * w * math.sin(t * 34 + i); tx += 1.2 * w * math.sin(t * 30)
    a = tuple(lerp(p, q, u) for p, q in zip(pile, (tx, ty, tr_))); ly = 16 * math.sin(math.pi * u); a = (a[0], a[1] + ly, a[2])
    b = broken(t) if who == "h" else 0.0
    if b > 0:
        f = FALL[i]; g = b * b; bounce = 7 * math.sin(math.pi * clamp((t - TURN - 0.42) / 0.2)); a = (lerp(tx, f[0], b), lerp(ty, f[1], g) + bounce, lerp(tr_, f[2] + (180 if i in (0, 4) else 0) * 0, g))
        q = ease(clamp(rebuilt(t) * n - i))
        if q > 0: a = tuple(lerp(p, w, q) for p, w in zip((f[0], f[1], f[2]), (px, py, rot)))
    return a, ln, th


def shelf(c, t, x, who):
    x0 = x + SHX; col = (222, 178, 122)
    for i in (1, 2, 3, 0, 4, 5):
        a, ln, th = part_state(t, who, i); plank(c, x0 + a[0], G - a[1], ln, th, -a[2], col if i not in (0, 4) else shade(col, 0.94))
    if who == "h" and (t < 9.95 or t >= LOOP0):                       # leftover screws on the floor: the clue
        k = seg(t, 3.4, 3.7) if t < LOOP0 else 0
        for i in range(4): screw(c, x + 4 + i * 11, G + 16 + 5 * (i % 2), 20 + 50 * i, k)
    if who == "h" and broken(t) > 0 and t < 7.6:                       # dust
        v = t - TURN
        for i in range(12): an = i * 0.55; rr = (30 + 60 * v) * (0.6 + 0.4 * (i % 3)); c.drawCircle(x0 + SW / 2 + rr * math.cos(an) * 1.1, G - 18 - abs(rr * math.sin(an)) * 0.7, 10 + 16 * v, P((232, 222, 204), 0.75 * (1 - seg(v, 0.2, 1.1))))


def screw(c, x, y, rot, a):
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(a, a); c.drawLine(0, 0, 13, 0, P(INK, stroke=6)); c.drawLine(0, 0, 13, 0, P((196, 202, 212), stroke=3)); c.drawLine(-1, -5, -1, 5, P(INK, stroke=6)); c.drawLine(-1, -4, -1, 4, P((196, 202, 212), stroke=3)); c.restore()


def book_pos(t, x, who, i):
    """(cx, cy, rot, visible)"""
    col, tb = BOOKS[i]; x0 = x + SHX; home = (x0 + 24 + i * 15, G - SHH - 26, 0.0)
    if t >= LOOP0 or t < tb - 0.3: return (0, 0, 0, False)
    u = ease(clamp((t - tb + 0.3) / 0.3)); p = (lerp(x + 40, home[0], u), lerp(G - 170, home[1], u) - 26 * math.sin(math.pi * u), 14 * (1 - u))
    if who == "h" and t >= TURN:
        b = broken(t); f = [(x0 - 6, G - 14, -80), (x0 + 44, G - 66 + 6, 24), (x0 + 88, G - 12, 84)][i]; p = (lerp(home[0], f[0], b), lerp(home[1], f[1], b * b), lerp(0, f[2], b))
        q = seg(t, 11.0, 11.3)
        if q > 0: p = tuple(lerp(m, n, q) for m, n in zip(f, home))
    return p + (True,)


def books(c, t, x, who):
    for i, (col, _) in enumerate(BOOKS):
        px, py, rot, v = book_pos(t, x, who, i)
        if not v: continue
        c.save(); c.translate(px, py); c.rotate(rot); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-6.5, -18, 6.5, 18), 2, 2); c.drawRRect(r, P(col)); c.drawLine(-6, -10, 6, -10, P((255, 244, 214), stroke=2)); c.drawLine(-6, 10, 6, 10, P((255, 244, 214), stroke=2)); c.drawRRect(r, P(INK, stroke=2.4)); c.restore()


def reach_of(t, x):
    """front hand carries the books to the top board"""
    for i, (_, tb) in enumerate(BOOKS):
        if tb - 0.3 <= t < tb + 0.05: px, py, _, _ = book_pos(min(t, TURN - 0.01), x, "s", i); return {"f": (px - 6, py + 4)}
    return None


def manual(c, cx, cy, rot, k=1.0):
    if k <= 0.02: return
    c.save(); c.translate(cx, cy); c.rotate(rot); c.scale(k, k); r = skia.Rect.MakeLTRB(-25, -19, 25, 17); c.drawRect(r, P((252, 250, 244))); c.drawRect(r, P(INK, stroke=2.4)); c.drawLine(0, -19, 0, 17, P((190, 190, 196), stroke=2))
    for s in (-1, 1): c.drawRect(skia.Rect.MakeXYWH(s * 12.5 - 7, -12, 14, 10), P((120, 160, 210), stroke=2)); c.drawLine(s * 12.5 - 7, 4, s * 12.5 + 7, 4, P((160, 160, 170), stroke=2)); c.drawLine(s * 12.5 - 7, 10, s * 12.5 + 4, 10, P((160, 160, 170), stroke=2))
    c.restore()


def hammer(c, j, k, t):
    if k <= 0.05: return
    x, y = j["hand_f"]; c.save(); c.translate(x, y); c.rotate(60 - 50 * hit(t)); c.scale(k, k); c.drawLine(0, 6, 0, -30, P(INK, stroke=8)); c.drawLine(0, 6, 0, -30, P((178, 116, 66), stroke=4.5)); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-13, -39, 13, -27), 3, 3); c.drawRRect(r, P((120, 126, 138))); c.drawRRect(r, P(INK, stroke=2.4)); c.restore()


def steps(c, cx, cy, t, who):
    """panel above the head: the four steps of the manual"""
    c.save(); c.translate(cx, cy); W_, H_ = 270, 150; r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W_ / 2, -H_ / 2, W_, H_), 12, 12); c.save(); c.translate(5, 7); c.drawRRect(r, P((0, 0, 0), 0.22)); c.restore(); c.drawRRect(r, P((252, 250, 244))); c.drawRRect(r, P(INK, stroke=4))
    text(c, "THE MANUAL", 0, -42, F_CAP, 26, INK); fixed = who == "h" and rebuilt(t) > 0; n = 4 * (rebuilt(t) if fixed else progress(t, who))
    for i in range(4):
        x = -93 + i * 62; q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 26, -24, 52, 52), 8, 8); done = n >= i + 0.9
        if who == "s" or fixed: c.drawRRect(q, P((190, 232, 196) if done else (232, 230, 222)))
        else: c.drawRRect(q, P((232, 230, 222)))
        c.drawRRect(q, P(INK, stroke=3))
        if (who == "s" or fixed) and done: c.drawLine(x - 13, 2, x - 3, 13, P((30, 140, 70), stroke=8)); c.drawLine(x - 3, 13, x + 14, -11, P((30, 140, 70), stroke=8))
        elif who == "h" and not fixed and i == 2 and TURN <= t < LOOP0: c.drawLine(x - 14, -12, x + 14, 16, P((214, 50, 42), stroke=8)); c.drawLine(x + 14, -12, x - 14, 16, P((214, 50, 42), stroke=8))
        else: text(c, str(i + 1), x, 14, F_CAP, 34, (150, 148, 142))
    text(c, "NOT READ" if who == "h" and reading(t, "h") < 0.5 and not fixed else "READ", 0, 60, F_CAP, 22, (200, 50, 42) if who == "h" and reading(t, "h") < 0.5 and not fixed else (30, 140, 70)); c.restore()


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    lo = (1, -0.6); J = {}
    for who, x, a, b in (("h", HX, -400, SPLIT - 4), ("s", SX, SPLIT + 4, 700)):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(a, G - 900, b, G + 500)); room(c, t, a, b, x, who); shelf(c, t, x, who)
        J[who] = j = figure(c, x, G, pose_of(t, who), s=S, facing=1, body=H_BODY if who == "h" else S_BODY, rim=((150, 190, 255), 0.5) if who == "h" else ((255, 220, 170), 0.6), light=lo, reach=reach_of(t, x) if t < LOOP0 else None)
        books(c, t, x, who); w0, w1 = (1.4, 4.4) if who == "h" else (2.6, 5.0); hk = seg(t, w0, w0 + 0.15) * (1 - seg(t, w1, w1 + 0.12)) if t < LOOP0 else 0
        if who == "h" and t < LOOP0: hk = max(hk, seg(t, 9.95, 10.1) * (1 - seg(t, 11.25, 11.35)))
        hammer(c, j, hk, t); k = reading(t, who)
        if k > 0: manual(c, (j["hand_f"][0] + j["hand_b"][0]) / 2 + 6, (j["hand_f"][1] + j["hand_b"][1]) / 2 - 8, -12, k)
        if who == "h":
            v = tl(t)
            if v < 0.26: manual(c, j["hand_f"][0] + 8, j["hand_f"][1] - 12, 10 - 60 * v)
            elif v < 1.3: q = (v - 0.26) / 0.7; manual(c, x + 6 - 105 * q, G - 330 - 170 * q + 330 * q * q, -40 - 420 * q)
        c.restore()
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 200, 180), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {k: to_screen(v["head"]) for k, v in J.items()}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0: chip(c, 240, 1290, "NO INSTRUCTIONS", GREY, size=28, a=na); chip(c, 715, 1290, "READS THE MANUAL", AMBER, size=28, a=na)
    vignette(c, 0.22)
    steps(c, 245, 655, t, "h"); steps(c, 720, 655, t, "s")
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.3))
    if t < 9.3 or t >= LOOP0:
        if TURN <= t < 9.3: chip(c, 470, 1290, "3 BOOKS LATER", RED, size=36 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        elif t > 1.2 and t < LOOP0: m = int(60 * seg_l(t, LAPSE0, LAPSE1)); chip(c, 470, 1290, f"MINUTE {m}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 14 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0: chip(c, 245, 545, "TOSSED IT", GREY, size=30); chip(c, 720, 545, "READS IT FIRST ✓", AMBER, size=28)
    elif t < 8.95: chip(c, 245, 545, "COLLAPSED", RED, size=32, pop=pop); chip(c, 720, 545, "SOLID ✓", AMBER, size=32, pop=pop)
    else:
        ok = rebuilt(t) >= 1
        chip(c, 245, 545, "SOLID ✓" if ok else ("REBUILDING..." if rebuilt(t) > 0 else "READS IT NOW..."), AMBER if ok else GREY, size=30, a=ca, pop=1 + 0.25 * (1 - seg(t, 11.25, 11.45)) * ok); chip(c, 720, 545, "SOLID ✓", AMBER, size=30, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2)); hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 210 if who == "h" else hx2 - 180, 340, 690), 960, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 20), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["sfx", 0.24, "whoosh-medium-soft", -8]] + [["sfx", 1.6 + 0.48 * i, "pop-small-in", -12] for i in range(8)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -12], ["sfx", 4.4, "riser-2s-soft", -10]] + [["sfx", tb, "pop-medium-in", -8] for _, tb in BOOKS]
    ev += [["thud", TURN + 0.1], ["thud", TURN + 0.4], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.25, "tone-ding-high", -12]]
    ev += [["sfx", 8.95, "pop-small-in", -10], ["sfx", 11.25, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge67_NoInstructions_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep67_v2",
         [0.0, 0.2, 0.6, 1.3, 2.4, 3.4, 4.7, 5.6, 6.2, 6.6, 7.4, 8.6, 9.5, 10.6, 11.4, 11.8, 12.3])
