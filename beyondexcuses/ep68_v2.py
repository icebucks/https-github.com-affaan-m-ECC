"""Episode 68 v2 (TikTok: Part 65): "THAT LIGHT'S ALWAYS ON" vs CHECKS IT – promised by Part 64.
Two roads on top of each other (first horizontal split): same car, same warning light.  Frame 0: both drive, the light blinks; he tapes over it,
she pulls into a garage.  Time-lapse DAY 1 -> 30: his car shakes, smokes and loses a bolt, hers just drives.
TURN 6.4 s: his hood pops open in a cloud of steam, his road stops, hers keeps moving.
He: "...it was the ENGINE?!"  She: "The light was a hint."  Second turn: he peels off the tape (8.95 s) and gets it fixed.
Loop: whip cut.  Everyday situation, no numbers claimed."""
import math
import random
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 65                     # TikTok part number (internal episode 68)
TURN = 6.4
LAPSE0, LAPSE1 = 2.4, 5.2
END_T0 = 9.6
LOOP0 = 11.6
SPLITY = 950
K = 1.27                       # car scale
LANES = {"h": (0, SPLITY - 5, 910), "s": (SPLITY + 5, 1920, 1400)}          # clip top, clip bottom, road y
CX = 322                       # car centre
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same car. Same light.\nWho makes it home?"
CTA = "Part 66 next:\nthe 'I'll remember it' guy"
END_TXT = "Check it on day one."
TALK = [(0.95, "h", "That light's always on."), (4.75, "h", "Is that smell normal?"), (7.0, "h", "...it was the ENGINE?!"), (8.25, "s", "The light was a hint.")]
FIX_S = (1.25, 2.45)           # she stands in the garage
FIX_H = (10.0, 11.2)


def tl(t): return t - LOOP0 if t >= LOOP0 else t
def seg_l(t, a, b): return clamp((t - a) / (b - a))


def speed(t, who):
    v = lerp(330, 1500, seg(t, LAPSE0, LAPSE0 + 0.35) * (1 - seg(t, LAPSE1 - 0.2, LAPSE1 + 0.15)))
    if who == "s": return v * (1 - seg(t, 0.95, FIX_S[0]) * (1 - seg(t, FIX_S[1], FIX_S[1] + 0.2)))
    v *= 1 - seg(t, TURN - 0.05, TURN + 0.35)
    return v + 2100 * seg(t, 9.3, 9.45) * (1 - seg(t, FIX_H[0] - 0.2, FIX_H[0])) + 330 * seg(t, FIX_H[1], FIX_H[1] + 0.2)


TAB = {}
for _w in "hs":
    acc, TAB[_w] = 0.0, [0.0]
    for _i in range(int(T_END * 120) + 2): acc += speed(_i / 120, _w) / 120; TAB[_w].append(acc)


def dist(t, who): q = tl(t) * 120; i = int(q); return lerp(TAB[who][i], TAB[who][i + 1], q - i)


GAR = {"s": dist(FIX_S[0] + 0.1, "s"), "h": dist(FIX_H[0] + 0.1, "h")}      # scroll position where the garage is behind the car


def light_on(t, who):
    x = tl(t)
    if who == "s": return x < 2.2
    return x < 11.0 or t >= LOOP0


def taped(t):
    x = tl(t); return seg(x, 0.3, 0.55) if x < 5 else 1 - seg(x, 8.95, 9.2)


def hood(t, who):
    x = tl(t)
    if who == "s": return seg(x, 1.35, 1.55) * (1 - seg(x, 2.2, 2.4))
    return back(seg_l(x, TURN, TURN + 0.22)) * (1 - seg(x, 10.95, 11.15)) if x >= TURN else 0.0


def smoke(t):
    x = tl(t)
    if t >= LOOP0 or x < 3.2: return 0.0
    return (0.45 * seg(x, 3.2, 6.2) + 0.55 * seg(x, TURN - 0.05, TURN + 0.15)) * (1 - seg(x, 9.9, 10.9))


def back(x): x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def shade(col, k): return tuple(int(clamp(v * k, 0, 255)) for v in col)


# ------------------------------------------------------------------ world
def night(t):
    x = tl(t)
    if not LAPSE0 <= x < LAPSE1 or t >= LOOP0: return 0.0
    return 0.5 - 0.5 * math.cos(2 * math.pi * 4 * seg_l(x, LAPSE0, LAPSE1))


def road(c, t, who):
    y0, y1, g = LANES[who]; d = dist(t, who); n = night(t); sky = lerpc((150, 208, 246) if who == "s" else (176, 206, 226), (44, 52, 104), n)
    c.drawRect(skia.Rect.MakeLTRB(0, y0, 1080, y1), P(sky))
    if n < 0.5: c.drawCircle(930, g - 270, 34, P((255, 236, 150), 1 - 2 * n))
    else: c.drawCircle(930, g - 270, 28, P((240, 240, 250), 2 * n - 1))
    for i in range(6): px = ((i * 290 - d * 0.12) % 1740) - 300; p = skia.Path(); p.moveTo(px - 260, g - 60); p.quadTo(px, g - 250 - 40 * (i % 2), px + 260, g - 60); p.close(); c.drawPath(p, P(lerpc((126, 180, 130), (44, 66, 92), n)))
    c.drawRect(skia.Rect.MakeLTRB(0, g - 62, 1080, g), P(lerpc((120, 176, 100), (40, 70, 70), n)))
    for i in range(9):
        px = ((i * 211 - d * 0.6) % 1899) - 300; cc = lerpc((74, 146, 88), (30, 66, 62), n); c.drawRect(skia.Rect.MakeLTRB(px - 7, g - 96, px + 7, g - 38), P(lerpc((120, 84, 56), (50, 44, 50), n))); c.drawCircle(px, g - 128, 44 + 6 * (i % 3), P(cc)); c.drawCircle(px, g - 128, 44 + 6 * (i % 3), P(INK, stroke=4))
    x = CX + 1.0 * (GAR[who] - d)
    if -600 < x < 1700: c.save(); c.translate(x, g - 34); c.scale(1.24, 1.24); garage(c, 0, 0); c.restore()
    c.drawRect(skia.Rect.MakeLTRB(0, g - 34, 1080, y1), P(lerpc((104, 108, 120), (52, 54, 72), n))); c.drawLine(0, g - 34, 1080, g - 34, P(INK, stroke=4)); c.drawLine(0, g - 26, 1080, g - 26, P((230, 230, 226), 0.7, stroke=4))
    if who == "s":
        for i in range(9): px = ((i * 190 - d) % 1710) - 300; c.drawRect(skia.Rect.MakeLTRB(px, g + 78, px + 104, g + 92), P((250, 220, 120)))
        r = random.Random(4)
        for i in range(30): px = ((i * 97.3 - d) % 1500) - 200; c.drawOval(skia.Rect.MakeXYWH(px, g + 130 + r.random() * 520, 34, 9), P(lerpc((92, 96, 108), (46, 48, 64), n)))


def garage(c, x, g):
    r = skia.Rect.MakeLTRB(x - 330, g - 330, x + 330, g); c.drawRect(r, P((232, 226, 214))); c.drawRect(r, P(INK, stroke=6)); q = skia.Rect.MakeLTRB(x - 270, g - 226, x + 270, g); c.drawRect(q, P((70, 76, 92))); c.drawRect(q, P(INK, stroke=6))
    s = skia.Rect.MakeLTRB(x - 180, g - 312, x + 180, g - 242); c.drawRect(s, P((214, 62, 52))); c.drawRect(s, P(INK, stroke=5)); text(c, "GARAGE", x, g - 258, F_CAP, 54, (255, 255, 255))


def wheel(c, x, y, r, a):
    c.drawCircle(x, y, r, P((36, 38, 46))); c.drawCircle(x, y, r, P(INK, stroke=5)); c.drawCircle(x, y, r * 0.55, P((206, 210, 220))); c.drawCircle(x, y, r * 0.55, P(INK, stroke=4))
    for i in range(5): an = a + i * 2 * math.pi / 5; c.drawLine(x, y, x + r * 0.5 * math.cos(an), y + r * 0.5 * math.sin(an), P(INK, stroke=4))


def pose(t, who):
    x = tl(t); p = dict(sit(t), lean=2, head=0, arm_f=58, elb_f=26, arm_b=50, elb_b=30)
    if who == "h":
        k = seg(x, 0.08, 0.25) * (1 - seg(x, 0.6, 0.85)); p = mix(p, dict(p, lean=9, arm_f=82, elb_f=6, head=10), k)
        if t < LOOP0:
            j = seg(x, 3.6, 5.0) * (1 - seg(x, TURN, TURN + 0.1)); p = dict(p); p["head"] += 7 * j * math.sin(t * 21); p["lean"] += 2.5 * j * math.sin(t * 17)
            s = seg(x, TURN + 0.08, TURN + 0.3) * (1 - seg(x, 8.6, 8.9)); p = mix(p, dict(p, lean=-6, head=-10, arm_f=128, elb_f=96, arm_b=120, elb_b=100), s)
            k = seg(x, 8.9, 9.02) * (1 - seg(x, 9.2, 9.4)); p = mix(p, dict(p, lean=9, arm_f=82, elb_f=6, head=10), k)
    else:
        p = dict(p); p["head"] += 5 * math.sin(t * 3.1) * (1 - seg(x, 0.8, 1.0) + seg(x, 2.6, 2.8))
    return p


def car(c, t, who):
    x = tl(t); g = LANES[who][2]; d = dist(t, who); live = t < LOOP0; sh = 0.0; dip = 0.0
    if who == "h" and live: sh = seg(x, 3.2, 5.6) * (1 - seg(x, TURN, TURN + 0.1)); dip = seg(x, TURN, TURN + 0.2) * (1 - seg(x, 10.9, 11.15))
    v = clamp(speed(x, who) / 330); by = 2.5 * math.sin(t * 19) * v + 7 * sh * math.sin(t * 43); col = (92, 150, 214)
    ex = 1150 * seg(t, 9.15, 9.75) ** 2 if who == "s" and live else 0.0                 # she drives off, the end line gets the space
    c.save(); c.translate(CX + ex, g); c.scale(K, K); c.translate(-CX, -g)
    c.drawOval(skia.Rect.MakeLTRB(CX - 250, g - 14, CX + 250, g + 16), P((0, 0, 0), 0.28))
    c.save(); c.translate(CX, g + by); c.rotate(2.6 * dip + 1.2 * sh * math.sin(t * 37)); Y = 0
    cab = skia.Path(); cab.moveTo(-176, -138); cab.lineTo(-128, -238); cab.quadTo(-118, -254, -96, -254); cab.lineTo(44, -254); cab.quadTo(62, -254, 74, -240); cab.lineTo(136, -138); cab.close()
    c.drawPath(cab, P((206, 232, 246))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-112, -176, -78, -70), 12, 12), P((70, 60, 66)))
    c.save(); c.clipPath(cab, True)
    J = figure(c, -52, -76, pose(t, who), s=1.42, facing=1, mode="hip", body=H_BODY if who == "h" else S_BODY, light=(1, -0.6)); c.restore()
    c.drawLine(62, -128, 40, -172, P(INK, stroke=13)); c.drawLine(62, -128, 40, -172, P((60, 62, 74), stroke=6))
    c.drawPath(cab, P(INK, stroke=16)); c.drawPath(cab, P(col, stroke=9))
    b = skia.Path(); b.moveTo(-236, -46); b.lineTo(-240, -116); b.quadTo(-238, -138, -214, -140); b.lineTo(140, -140); b.lineTo(140, -46); b.close(); f = skia.Path(); f.moveTo(136, -140); f.lineTo(136, -46); f.lineTo(240, -46); f.quadTo(250, -60, 246, -92); f.quadTo(238, -116, 206, -122) if hood(t, who) < 0.05 else f.lineTo(206, -92); f.close()
    c.drawPath(f, P(shade(col, 0.96) if hood(t, who) < 0.05 else (70, 74, 86))); c.drawPath(f, P(INK, stroke=6)); c.drawPath(b, P(col)); c.drawPath(b, P(INK, stroke=6)); c.drawRect(skia.Rect.MakeLTRB(-232, -62, 242, -46), P(shade(col, 0.7)))
    c.drawLine(-20, -138, -20, -62, P(shade(col, 0.72), stroke=4)); c.drawLine(-52, -116, -30, -116, P(INK, stroke=7))
    h = hood(t, who)
    if h > 0.02: c.save(); c.translate(138, -140); c.rotate(-62 * h); q = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, -7, 112, 7), 5, 5); c.drawRRect(q, P(col)); c.drawRRect(q, P(INK, stroke=5)); c.restore(); e = skia.Rect.MakeLTRB(152, -112, 226, -72); c.drawRect(e, P((150, 154, 166))); c.drawRect(e, P(INK, stroke=4))
    c.drawCircle(236, -92, 13, P((255, 240, 170))); c.drawCircle(236, -92, 13, P(INK, stroke=4)); c.drawRect(skia.Rect.MakeLTRB(-242, -110, -230, -84), P((220, 60, 50)))
    c.restore()
    for wx in (-150, 160): wheel(c, CX + wx, g - 36, 38, d / 38)
    if who == "s" and FIX_S[0] + 0.15 < x < 2.2 or who == "h" and live and FIX_H[0] + 0.15 < x < 10.95: wrench(c, CX + 190, g - 190, 26 * math.sin(t * 16))
    if who == "h" and live and 4.35 < x < 5.1: u = x - 4.35; c.save(); c.translate(CX + 60 - 520 * u, g - 40 - 260 * u + 640 * u * u); c.rotate(700 * u); c.drawRect(skia.Rect.MakeLTRB(-15, -9, 15, 9), P((190, 196, 206))); c.drawRect(skia.Rect.MakeLTRB(-15, -9, 15, 9), P(INK, stroke=4)); c.restore()
    c.restore()
    return J


def wrench(c, x, y, rot):
    c.save(); c.translate(x, y); c.rotate(rot - 30); c.drawLine(0, 0, 0, 74, P(INK, stroke=24)); c.drawLine(0, 0, 0, 74, P((196, 202, 212), stroke=14)); c.drawArc(skia.Rect.MakeLTRB(-22, -34, 22, 10), -40, 260, False, P(INK, stroke=22)); c.drawArc(skia.Rect.MakeLTRB(-22, -34, 22, 10), -40, 260, False, P((196, 202, 212), stroke=12)); c.restore()


def steam(c, t):
    a = smoke(t)
    if a <= 0: return
    g = LANES["h"][2]; c.save(); c.translate(CX, g); c.scale(K, K); c.translate(-CX, -g); v = clamp(speed(tl(t), "h") / 600, 0, 1.6); burst = seg(t, TURN, TURN + 0.2)
    for i in range(int(8 + 16 * a)):
        u = (t * (0.7 + 0.1 * (i % 3)) + i * 0.137) % 1; x = CX + 190 - 260 * v * u + (60 + 60 * burst) * math.sin(i * 2.3 + t) * u; y = g - 130 - (120 + 130 * burst) * u; r = (14 + 40 * u) * (0.55 + 0.6 * a); k = (110, 112, 122) if i % 3 == 0 else (225, 228, 234)
        c.drawCircle(x, y, r, P(k, min(1, 5 * u) * (1 - u) * 0.85 * min(1, 1.6 * a)))
    c.restore()


def dash(c, cx, cy, t, who):
    """dashboard close-up with the engine warning light"""
    on = light_on(t, who); bl = on and (t * 2.4) % 1 < 0.62; hot = who == "h" and TURN <= t < 8.95; col = (255, 80, 60) if hot else (255, 178, 40)
    c.save(); c.translate(cx, cy); r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-140, -88, 140, 88), 22, 22); c.save(); c.translate(5, 7); c.drawRRect(r, P((0, 0, 0), 0.25)); c.restore(); c.drawRRect(r, P((34, 36, 46))); c.drawRRect(r, P(INK, stroke=6)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-130, -78, 130, 78), 16, 16), P((92, 96, 112), stroke=3))
    c.drawArc(skia.Rect.MakeLTRB(-118, -52, -26, 40), 150, 240, False, P((210, 214, 224), stroke=6)); an = math.radians(150 + 200 * clamp(speed(tl(t), who) / 900)); c.drawLine(-72, -6, -72 + 36 * math.cos(an), -6 + 36 * math.sin(an), P((255, 90, 70), stroke=6)); c.drawCircle(-72, -6, 7, P((230, 230, 236)))
    if bl: c.drawCircle(48, -12, 70, P(col, 0.28))
    k = P(col if bl else ((150, 104, 30) if on else (84, 88, 102)))
    for q in ((14, -34, 82, 14), (24, -52, 62, -42), (38, -44, 48, -32), (0, -20, 14, 4), (-8, -28, 0, 12), (82, -22, 96, 6), (30, 14, 74, 24)): c.drawRect(skia.Rect.MakeLTRB(*q), k)
    text(c, "CHECK ENGINE" if on else "ALL GOOD", 42, 62, F_CAP, 21 if on else 27, col if on else (110, 220, 130))
    if not on: c.drawLine(22, -10, 42, 12, P((110, 230, 130), stroke=13)); c.drawLine(42, 12, 80, -36, P((110, 230, 130), stroke=13))
    if who == "h":
        u = taped(t); x = tl(t); peel = x > 5
        if u > 0.01: ox, oy, rr = (0, 0, 0) if u >= 1 else ((1 - u) * 190, (1 - u) * (-120 if not peel else 160), (1 - u) * 90); c.save(); c.translate(48 + ox, -10 + oy); c.rotate(-9 + rr); z = skia.Rect.MakeLTRB(-84, -32, 84, 32); c.drawRect(z, P((222, 200, 150), 0.97)); c.drawRect(z, P(INK, stroke=4)); [c.drawLine(sx, -32 + i * 13, sx, -26 + i * 13, P((180, 156, 108), stroke=5)) for sx in (-80, 80) for i in range(5)]; text(c, "TAPE", 0, 12, F_CAP, 34, (150, 126, 82)); c.restore()
    c.restore()


def frame(c, t):
    x = tl(t); J = {}
    for who in "hs":
        y0, y1, g = LANES[who]; c.save(); c.clipRect(skia.Rect.MakeLTRB(0, y0, 1080, y1)); road(c, t, who); J[who] = car(c, t, who)
        if who == "h": steam(c, t)
        c.restore()
    c.drawRect(skia.Rect.MakeLTRB(0, SPLITY - 6, 1080, SPLITY + 6), P((20, 20, 30)))
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 200, 180), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    vignette(c, 0.22)
    dash(c, 752, 660, t, "h"); dash(c, 752, 1112, t, "s")
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0: chip(c, 300, 850, "IT'S ALWAYS ON", GREY, size=27, a=na); chip(c, 300, 1340, "CHECKS IT", AMBER, size=29, a=na)
    if t >= LOOP0 or t < 9.3:
        lapse = seg(x, LAPSE0, LAPSE0 + 0.2) * (1 - seg(x, LAPSE1, LAPSE1 + 0.3)) if t < LOOP0 else 0
        if TURN <= t < 9.3: chip(c, 470, SPLITY, "DAY 30", RED, size=38 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else: dd = 1 + int(29 * seg_l(x, LAPSE0, LAPSE1)) if t < LOOP0 else 1; chip(c, 470, SPLITY, f"DAY {dd}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 14 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0; pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0:
        chip(c, 752, 535, "TAPE. PROBLEM SOLVED." if taped(t) > 0.9 else "WARNING LIGHT", GREY if taped(t) > 0.9 else (255, 240, 210), size=25)
        chip(c, 752, 990, "FIXED ON DAY 1 ✓" if x > 2.2 and t < LOOP0 else ("GOES TO THE GARAGE" if x > 1.0 else "WARNING LIGHT"), AMBER if x > 1.0 else (255, 240, 210), size=26)
    elif t < 8.95: chip(c, 752, 535, "BROKEN DOWN", RED, size=32, pop=pop); chip(c, 752, 990, "STILL DRIVING ✓", AMBER, size=31, pop=pop)
    else:
        ok = x > 11.0; chip(c, 752, 535, "FIXED ✓" if ok else "FINALLY CHECKS IT...", AMBER if ok else GREY, size=28, a=ca, pop=1 + 0.25 * (1 - seg(t, 11.0, 11.2)) * ok); chip(c, 752, 990, "STILL DRIVING ✓", AMBER, size=31, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2)); hx, hy = CX - 40, LANES[who][2] - 268
            bubble(c, 312, 548 if who == "h" else 1034, txt, a, "speech", tail=(hx, hy - 8), size=40, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "tone-ding-high", -6], ["sfx", 0.45, "pop-medium-in", -6], ["thud", 0.5], ["sfx", 1.6, "pop-small-in", -12], ["sfx", 1.9, "pop-small-in", -12], ["sfx", 2.2, "tone-ding-high", -10]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -12], ["sfx", 4.4, "riser-2s-soft", -10], ["sfx", 4.35, "pop-medium-in", -10]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.05, "whoosh-medium-soft", -8]]
    ev += [["sfx", 8.95, "whoosh-medium-soft", -12], ["sfx", 10.3, "pop-small-in", -12], ["sfx", 10.6, "pop-small-in", -12], ["sfx", 11.0, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge68_WarningLight_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep68_v2",
         [0.0, 0.4, 1.1, 1.8, 2.5, 3.6, 4.6, 5.8, 6.5, 7.4, 8.6, 9.1, 10.4, 11.3, 12.3])
