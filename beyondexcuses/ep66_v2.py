"""Episode 66 v2 (TikTok: Part 63): "I KNOW THE WAY" vs CHECKS THE MAP – promised by Part 62 ("the 'I know the way' guy").
Split screen: same trail, same summit.  Frame 0: he marches past the START sign, she looks at the map first.
Time-lapse HOUR 0 -> 3, small trail map above each head: his line curls into a circle, hers goes to the summit.
5.2 s: he passes the same odd rock again.  TURN 6.4 s: he is back at the START sign, she stands at the summit flag.
He: "...I'm back at the START?!"  She: "Ten seconds. One look."  Second turn: he checks the map (8.95 s) and takes the right trail.
Loop: whip cut.  Everyday situation, no numbers claimed."""
import math
import random
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 63                     # TikTok part number (internal episode 66)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 36
SX = 216
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same trail. Same summit.\nWho gets there?"
CTA = "Part 64 next:\nthe 'no instructions needed' guy"
END_TXT = "Ten seconds. One look."
TALK = [(0.95, "h", "I know the way."), (5.2, "h", "That rock again...?"), (7.0, "h", "...I'm back at the START?!"), (8.25, "s", "Ten seconds. One look.")]
V1, V2 = 110.0, 380.0                                          # walking speed: normal / time-lapse (units per second)

IDLE = dict(stand(), lean=0, head=0, arm_f=14, elb_f=18, arm_b=-12, elb_b=14)
READ = dict(stand(), lean=3, head=14, arm_f=38, elb_f=72, arm_b=30, elb_b=74)
CHEER = dict(stand(), lean=-3, head=-12, arm_f=152, elb_f=14, arm_b=-14, elb_b=16)
SHOCK = dict(stand(), lean=-8, head=-8, arm_f=118, elb_f=112, arm_b=-14, elb_b=20)


def run_len(t, a, b, v): return v * max(0.0, min(t, b) - a)


def dist(t, who):
    """distance walked so far"""
    if t >= LOOP0: t = t - LOOP0; return run_len(t, 0.0 if who == "h" else 1.0, 99, V1)
    d = run_len(t, 0.0 if who == "h" else 1.0, LAPSE0, V1) + run_len(t, LAPSE0, LAPSE1, V2) + run_len(t, LAPSE1, TURN, V1)
    if who == "h": d += run_len(t, 10.05, LOOP0, V1)
    return d


DH, DS = dist(TURN, "h"), dist(TURN, "s")


def going(t, who):
    """0..1: walking"""
    if t >= LOOP0: t -= LOOP0; return 1.0 if who == "h" else seg(t, 1.0, 1.2)
    k = (1.0 if who == "h" else seg(t, 1.0, 1.2)) * (1 - seg(t, TURN - 0.12, TURN + 0.06))
    return max(k, seg(t, 10.0, 10.2)) if who == "h" else k


def reading(t, who):
    if who == "s": tt = t - LOOP0 if t >= LOOP0 else t; return 1 - seg(tt, 0.85, 1.1)
    return seg(t, 8.95, 9.2) * (1 - seg(t, 9.8, 10.05)) if t < LOOP0 else 0.0


def pose_of(t, who):
    ph = 2 * math.pi * dist(t, who) / 155.0
    p = mix(IDLE, READ, reading(t, who))
    if who == "h" and TURN <= t < LOOP0: p = mix(p, SHOCK, seg(t, TURN + 0.1, TURN + 0.35) * (1 - seg(t, 8.6, 8.9)))
    if who == "s" and TURN <= t < LOOP0: p = mix(p, CHEER, seg(t, TURN, TURN + 0.25) * (1 - seg(t, 7.9, 8.2)))
    k = going(t, who); p = dict(mix(p, walk(ph, lean=5, stride=24, arm=28), k))
    if who == "h" and TURN < t < 8.9: p["head"] += 6 * math.sin(t * 8)
    if who == "s" and TURN < t < LOOP0: p["head"] += 3 * math.sin(t * 3)
    return p


# ------------------------------------------------------------------ world
def tree(c, x, y, s, col):
    c.drawRect(skia.Rect.MakeLTRB(x - 5 * s, y - 46 * s, x + 5 * s, y), P((112, 78, 52)))
    for i in range(3):
        w = (44 - 10 * i) * s; yy = y - (34 + 34 * i) * s; pth = skia.Path(); pth.moveTo(x - w, yy); pth.lineTo(x + w, yy); pth.lineTo(x, yy - 56 * s); pth.close()
        c.drawPath(pth, P(shade(col, 0.92 + 0.08 * i))); c.drawPath(pth, P(INK, stroke=2.2 * s))


def shade(col, k): return tuple(int(clamp(v * k, 0, 255)) for v in col)


def rock(c, x):
    """the odd rock he passes twice: leaning stone with a red mushroom"""
    pth = skia.Path(); pth.moveTo(x - 34, G); pth.quadTo(x - 40, G - 58, x - 4, G - 74); pth.quadTo(x + 36, G - 62, x + 34, G); pth.close()
    c.drawPath(pth, P((176, 150, 190))); c.drawPath(pth, P(INK, stroke=3)); c.drawLine(x - 14, G - 60, x - 4, G - 34, P(INK, stroke=2)); c.drawLine(x - 4, G - 34, x - 14, G - 18, P(INK, stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(x + 6, G - 88, x + 14, G - 66), P((250, 244, 232))); c.drawRect(skia.Rect.MakeLTRB(x + 6, G - 88, x + 14, G - 66), P(INK, stroke=2))
    cap = skia.Path(); cap.addArc(skia.Rect.MakeLTRB(x - 8, G - 106, x + 28, G - 72), 180, 180); cap.close(); c.drawPath(cap, P((222, 60, 52))); c.drawPath(cap, P(INK, stroke=2.4))
    for dx, dy in ((0, -92), (10, -99), (20, -92)): c.drawCircle(x + dx, G + dy, 2.6, P((255, 255, 255)))


def sign(c, x):
    c.drawRect(skia.Rect.MakeLTRB(x - 4, G - 150, x + 4, G), P((140, 98, 62))); c.drawRect(skia.Rect.MakeLTRB(x - 4, G - 150, x + 4, G), P(INK, stroke=2))
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 35, G - 184, x + 35, G - 146), 5, 5); c.drawRRect(r, P((214, 164, 104))); c.drawRRect(r, P(INK, stroke=3)); text(c, "START", x, G - 158, F_CAP, 19, INK)


def flag(c, x, t):
    for i, (dx, w) in enumerate(((0, 30), (2, 22), (-1, 14))): r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + dx - w, G - 14 * (i + 1), x + dx + w, G - 14 * i), 6, 6); c.drawRRect(r, P((150, 154, 164))); c.drawRRect(r, P(INK, stroke=2))
    c.drawLine(x, G - 40, x, G - 188, P(INK, stroke=6)); c.drawLine(x, G - 40, x, G - 188, P((230, 230, 234), stroke=3))
    pth = skia.Path(); pth.moveTo(x, G - 186); w = 5 * math.sin(t * 7); pth.quadTo(x + 22, G - 194 + w, x + 46, G - 182 + w); pth.lineTo(x + 46, G - 152 + w); pth.quadTo(x + 22, G - 162 + w, x, G - 154); pth.close(); c.drawPath(pth, P((236, 72, 60))); c.drawPath(pth, P(INK, stroke=2.5))


def trail(c, t, x0, x1, x, who):
    d = dist(t, who); up = 0.0
    if who == "s" and t < LOOP0: up = seg(d, DS - 620, DS - 40)            # she climbs: forest -> rocky summit above the clouds
    day = seg(t, LAPSE0, LAPSE1) if t < LOOP0 else 0.0
    sky = lerpc((150, 206, 244), (250, 196, 140), 0.75 * day if who == "h" else 0.35 * day)
    c.drawRect(skia.Rect.MakeLTRB(x0, G - 900, x1, G), P(sky))
    for i in range(5):                                                    # far peaks, slow parallax; they sink when she climbs
        px = ((i * 170 - d * 0.06) % 850) - 200 + x; h = 190 + 60 * (i % 2); y0 = G - 60 + 110 * up
        pth = skia.Path(); pth.moveTo(px - 130, y0); pth.lineTo(px, y0 - h); pth.lineTo(px + 130, y0); pth.close(); c.drawPath(pth, P(lerpc(sky, (110, 130, 160), 0.55)))
        sn = skia.Path(); sn.moveTo(px - 28, y0 - h + 41); sn.lineTo(px, y0 - h); sn.lineTo(px + 28, y0 - h + 41); sn.lineTo(px + 9, y0 - h + 32); sn.lineTo(px - 8, y0 - h + 43); sn.close(); c.drawPath(sn, P((250, 252, 255)))
    if up > 0:
        for i in range(8): cx = ((i * 74 - d * 0.1 + t * 8) % 600) - 160 + x; c.drawOval(skia.Rect.MakeXYWH(cx - 60, G - 78 + 10 * (i % 3), 120, 44), P((255, 255, 255), 0.85 * up))
    a = 1 - up
    if a > 0:
        c.drawRect(skia.Rect.MakeLTRB(x0, G - 70 + 90 * up, x1, G + 20), P((120, 172, 104), a))
        for i in range(12):                                               # tree row behind the trail
            tx = ((i * 97 - d * 0.55) % 1164) - 420 + x; tree(c, tx, G - 34 + 80 * up, 0.8 + 0.18 * (i % 3), ((72, 140, 88), (90, 156, 92), (60, 124, 84))[i % 3])
    ground = lerpc((196, 158, 110), (158, 160, 170), up); c.drawRect(skia.Rect.MakeLTRB(x0, G - 12, x1, G + 500), P(ground)); c.drawLine(x0, G - 12, x1, G - 12, P(shade(ground, 0.75), stroke=4))
    for i in range(40):                                                   # pebbles move with the ground
        gx = ((i * 53.7 - d) % 1100) - 420 + x; gy = G + 16 + (i * 37) % 190; c.drawOval(skia.Rect.MakeXYWH(gx, gy, 14 + i % 9, 6), P(shade(ground, 0.82)))
    if who == "h":
        for wx in (215, DH - 60): 
            if t < LOOP0 or wx < 300: rock(c, x + wx - d)


def props(c, t, x, who):
    """things in front of the figure"""
    d = dist(t, who); sign(c, x + 78 - d)
    if who == "h" and LAPSE1 - 1 < t < LOOP0: sign(c, x + 78 + DH - d)
    if who == "s" and LAPSE1 - 1 < t < LOOP0: flag(c, x + 74 + DS - d, t)


def paper(c, j, k):
    if k <= 0.02: return
    hx, hy = (j["hand_f"][0] + j["hand_b"][0]) / 2 + 6, (j["hand_f"][1] + j["hand_b"][1]) / 2
    c.save(); c.translate(hx, hy - 8); c.rotate(-12); c.scale(k, k); r = skia.Rect.MakeLTRB(-24, -20, 24, 16); c.drawRect(r, P((250, 244, 220))); c.drawRect(r, P(INK, stroke=2.2))
    for q in (-8, 8): c.drawLine(q, -20, q, 16, P((200, 190, 160), stroke=1.5))
    pth = skia.Path(); pth.moveTo(-18, 10); pth.quadTo(-6, -12, 4, 2); pth.quadTo(10, 8, 17, -13); c.drawPath(pth, P((220, 60, 50), stroke=2.4)); c.restore()


def curve(who, u):
    """trail map coordinates (px, panel centred at 0,0)"""
    if who == "s": return -104 + 206 * u, 48 - 88 * u + 20 * math.sin(u * 7.5)
    a = math.pi * (0.5 + 2 * u) ; return -10 - 94 * math.cos(math.pi * 2 * u) * (1.0) + 0 * a, 48 - 44 * (1 - math.cos(2 * math.pi * u)) * 0.5 - 40 * math.sin(2 * math.pi * u)


def trailmap(c, cx, cy, t, who):
    c.save(); c.translate(cx, cy); W_, H_ = 262, 158
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W_ / 2, -H_ / 2, W_, H_), 12, 12); c.save(); c.translate(5, 7); c.drawRRect(r, P((0, 0, 0), 0.22)); c.restore(); c.drawRRect(r, P((248, 241, 216)))
    c.save(); c.clipRRect(r, True)
    for i in range(4): c.drawOval(skia.Rect.MakeXYWH(36 - 26 * i - 20, -52 - 18 * i, 120 + 52 * i, 74 + 36 * i), P((214, 200, 160), stroke=2.5))
    c.restore(); c.drawRRect(r, P(INK, stroke=4))
    pth = skia.Path(); [(pth.moveTo if i == 0 else pth.lineTo)(*curve("s", i / 30)) for i in range(31)]
    dash = P((150, 140, 120), stroke=4); dash.setPathEffect(skia.DashPathEffect.Make([9, 8], 0)); c.drawPath(pth, dash)
    fx, fy = curve("s", 1.0); c.drawLine(fx, fy, fx, fy - 30, P(INK, stroke=4)); f = skia.Path(); f.moveTo(fx, fy - 30); f.lineTo(fx - 22, fy - 22); f.lineTo(fx, fy - 14); f.close(); c.drawPath(f, P((236, 72, 60)))
    u = clamp(dist(t, who) / (DH if who == "h" else DS), 0, 1) if t < LOOP0 else dist(t, who) / DH
    off = who == "h"; col = (222, 56, 46) if off else (40, 160, 84); n = max(2, int(60 * u))
    pth = skia.Path(); [(pth.moveTo if i == 0 else pth.lineTo)(*curve(who, u * i / n)) for i in range(n + 1)]; fixed = off and 10.05 <= t < LOOP0
    c.drawPath(pth, P(col, 0.35 if fixed else 1.0, stroke=7)); mx, my = curve(who, u)
    if fixed:
        v = (dist(t, "h") - DH) / DH * 2.2; pth = skia.Path(); [(pth.moveTo if i == 0 else pth.lineTo)(*curve("s", v * i / 20)) for i in range(21)]; c.drawPath(pth, P((40, 160, 84), stroke=7)); mx, my = curve("s", v); col = (40, 160, 84)
    b = 1 + 0.2 * math.sin(t * 9); c.drawCircle(mx, my, 11 * b, P((255, 255, 255))); c.drawCircle(mx, my, 8 * b, P(col)); c.restore()


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def back(x):
    x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    lo = (1, -0.6); J = {}
    for who, x, a, b in (("h", HX, -400, SPLIT - 4), ("s", SX, SPLIT + 4, 700)):
        c.save(); c.clipRect(skia.Rect.MakeLTRB(a, G - 900, b, G + 500)); trail(c, t, a, b, x, who)
        bob = 0.0
        J[who] = figure(c, x, G + bob, pose_of(t, who), s=S, facing=1, body=H_BODY if who == "h" else S_BODY, rim=((150, 190, 255), 0.5) if who == "h" else ((255, 220, 170), 0.6), light=lo)
        paper(c, J[who], reading(t, who)); props(c, t, x, who); c.restore()
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 200, 180), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {k: to_screen(v["head"]) for k, v in J.items()}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 240, 1290, "I KNOW THE WAY", GREY, size=28, a=na)
        chip(c, 720, 1290, "CHECKS THE MAP", AMBER, size=28, a=na)
    vignette(c, 0.22)
    trailmap(c, 250, 655, t, "h"); trailmap(c, 725, 655, t, "s")
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.3 or t >= LOOP0:
        if TURN <= t < 9.3: chip(c, 540, 1190, "3 HOURS LATER", RED, size=36 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            h = 0 if t >= LOOP0 else int(3 * seg(t, LAPSE0, LAPSE1) + 1e-6)
            chip(c, 540, 1190, f"HOUR {h}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 14 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0:
        chip(c, 250, 545, "NO MAP NEEDED", GREY, size=30); chip(c, 725, 545, "10-SECOND CHECK ✓", AMBER, size=28)
    elif t < 8.95:
        chip(c, 250, 545, "BACK AT THE START", RED, size=30, pop=pop); chip(c, 725, 545, "AT THE SUMMIT ✓", AMBER, size=30, pop=pop)
    else:
        ok = t >= 10.05
        chip(c, 250, 545, "RIGHT TRAIL ✓" if ok else "CHECKS THE MAP...", AMBER if ok else GREY, size=30, a=ca, pop=1 + 0.25 * (1 - seg(t, 10.05, 10.3)) * ok); chip(c, 725, 545, "AT THE SUMMIT ✓", AMBER, size=30, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2)); hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 985, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 20), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15], ["sfx", 1.0, "pop-small-in", -12]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", 4.4, "riser-2s-soft", -10]] + [["sfx", LAPSE0 + i, "tone-ding-high", -18] for i in (1, 2, 2.95)]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.25, "tone-ding-high", -12]]
    ev += [["sfx", 8.95, "pop-small-in", -10], ["sfx", 10.05, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.0, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge66_KnowTheWay_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep66_v2",
         [0.0, 0.5, 1.5, 3.0, 4.4, 5.6, 6.5, 7.4, 8.6, 9.5, 10.6, 11.3, 11.7, 12.3])
