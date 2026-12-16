"""Episode 55 v2 (TikTok: Part 52): "JUST CHECKING MY PHONE" vs PHONE AWAY – promised by Part 51 ("the 'I'll just check my phone' guy").
Focus/work topic (different from Part 20's library: home office, to-do board, free evening). Split screen: left his desk, right hers.
Retention-Standard v2.
Frame 0 (climax first): BZZ – his phone buzzes and he grabs it; across the split she drops hers into the desk drawer – SLAM.
Time-lapse 2 PM → 6 PM: SCREEN TIME 1 MIN → 3H 12M, he slumps; she types, her to-do board ticks TASKS 0/5 → 5/5.
TURN 6.4 s: 6 PM – "TASKS 0/5" vs "5/5 DONE". She closes the laptop and stretches; he: "...it's 6 PM?!"
Second turn: she points – "Phone in the drawer." – he drops his phone into the drawer and starts typing, task 1 ticks.
Loop: whip cut – 2 PM again, phone on his desk buzzes … grab (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 52                     # TikTok part number (internal episode 55)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # 2 PM -> 6 PM
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 22
SX = 236
SEAT = G - 66
DESK = G - 104                 # desk top
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same deadline. Same afternoon.\nWho's done by 6?"
CTA = "Part 53 next:\nthe 'I'll save next month' guy"
END_TXT = "Phone away. Evening free."
TALK = [(1.0, "h", "Just checking my phone."), (6.95, "h", "...it's 6 PM?!"), (8.0, "s", "Phone in the drawer.")]

GRAB = dict(sit(), lean=14, head=10, arm_f=70, elb_f=14, arm_b=20, elb_b=40)
PHONE_S = dict(sit(), lean=10, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)
SLUMP = dict(PHONE_S, lean=24, head=22)
LOOK = dict(PHONE_S, lean=2, head=-8)
DROP = dict(sit(), lean=16, head=14, arm_f=28, elb_f=8, arm_b=20, elb_b=40)
TYPE = dict(sit(), lean=12, head=10, arm_f=64, elb_f=66, arm_b=54, elb_b=72)
STRETCH = dict(sit(), lean=-4, head=-6, arm_f=165, elb_f=10, arm_b=160, elb_b=10)
POINT = dict(sit(), lean=4, head=2, arm_f=58, elb_f=40, arm_b=20, elb_b=40)


def typing(t, k=1.0):
    p = dict(TYPE); p["elb_f"] += 7 * k * math.sin(t * 19); p["elb_b"] += 7 * k * math.sin(t * 17 + 1.3)
    return p


def lapse_k(t): return seg(t, LAPSE0, LAPSE1)


def clock(t):
    if t < LAPSE0 or t >= LOOP0: return "2:00 PM"
    if t >= TURN: return "6:00 PM"
    m = int(240 * lapse_k(t)); return f"{2 + m // 60}:{m % 60:02d} PM"


def screen_min(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    return 192 if t >= TURN else 1 + int(191 * lapse_k(t))


def fmt_min(m): return f"{m} MIN" if m < 60 else f"{m // 60}H {m % 60:02d}M"


def her_tasks(t):
    if t < LAPSE0 or t >= LOOP0: return 0
    return 5 if t >= TURN else min(5, int(5.6 * lapse_k(t)))


def his_tasks(t): return 1 if 10.2 <= t < LOOP0 else 0


def him(t):
    """(pose, has_phone)"""
    if t < 0.25 or t >= 12.2: return GRAB, True
    if t >= LOOP0:
        return mix(typing(t, 0.3), GRAB, seg(t, 11.9, 12.2)), False
    if t < 0.7: return mix(GRAB, PHONE_S, seg(t, 0.25, 0.7)), True
    if t < TURN:
        p = mix(PHONE_S, SLUMP, lapse_k(t)); p = dict(p); p["elb_f"] += 5 * math.sin(t * 9)
        return p, True
    if t < 8.7: return mix(SLUMP, LOOK, seg(t, TURN, 6.8)), True                   # looks up: 6 PM?!
    if t < 9.1: return mix(LOOK, DROP, seg(t, 8.7, 9.0)), t < 8.95                    # phone into the drawer
    return mix(DROP, typing(t), seg(t, 9.1, 9.5)), False


def her(t):
    """(pose, facing, has_phone)"""
    if t < 0.08 or t >= 12.2: return DROP, 1, True
    if t >= LOOP0: return mix(typing(t), DROP, seg(t, 11.9, 12.2)), 1, False
    if t < 0.6: return mix(DROP, typing(t), seg(t, 0.25, 0.6)), 1, False
    if t < TURN: return typing(t), 1, False
    if t < 7.8: return mix(typing(t), STRETCH, seg(t, TURN, 6.8)), 1, False          # done – laptop shut, stretch
    if t < 9.2:                                                                    # turns to him and points at the drawer
        k = seg(t, 7.8, 8.05) * (1 - seg(t, 8.95, 9.2))
        return mix(STRETCH, POINT, k), lerp(1, -1, k), False
    return STRETCH, 1, False


def drawer_open(who, t):
    if who == "s":
        if t < 0.05: return 1.0
        if t < 0.25: return 1 - seg(t, 0.05, 0.22)
        if t >= LOOP0: return seg(t, 11.9, 12.15)
        return 0.0
    if 8.6 <= t < 9.3: return seg(t, 8.6, 8.8) * (1 - seg(t, 9.0, 9.2))
    return 0.0


def laptop_lid(who, t):
    """1 = open"""
    if who == "s" and TURN <= t < LOOP0: return 1 - seg(t, TURN, TURN + 0.3)
    return 1.0


# ------------------------------------------------------------------ world
def desk(c, x0, x1, t, who):
    c.drawRect(skia.Rect.MakeLTRB(x0, DESK, x1, DESK + 8), P((150, 104, 70)))
    c.drawRect(skia.Rect.MakeLTRB(x0, DESK, x1, DESK + 8), P(INK, stroke=2.5))
    c.drawLine(x1 - 6, DESK + 8, x1 - 6, G, P(INK, stroke=5))
    # drawer box under the top (slides toward the sitter)
    o = drawer_open(who, t) * 34
    c.drawRect(skia.Rect.MakeLTRB(x0 + 22, DESK + 8, x1 - 12, DESK + 34), P((130, 90, 60)))
    c.drawRect(skia.Rect.MakeLTRB(x0 + 22 - o, DESK + 10, x0 + 30 - o, DESK + 34), P((170, 120, 82)))
    if o > 1: c.drawRect(skia.Rect.MakeLTRB(x0 + 26 - o, DESK + 30, x0 + 24, DESK + 34), P((110, 76, 50)))
    c.drawRect(skia.Rect.MakeLTRB(x0 + 22 - o, DESK + 10, x0 + 30 - o, DESK + 34), P(INK, stroke=2))
    c.drawCircle(x0 + 26 - o, DESK + 22, 2, P(INK))
    # laptop: base + lid hinged at the back edge
    bx = x0 + 40
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(bx, DESK - 4, bx + 46, DESK), 2, 2), P((170, 176, 186)))
    a = math.radians(lerp(0, 105, laptop_lid(who, t)))
    hx, hy = bx + 46, DESK - 3
    ex, ey = hx - 44 * math.cos(a), hy - 44 * math.sin(a)
    c.drawLine(hx, hy, ex, ey, P((150, 156, 166), stroke=6))
    if laptop_lid(who, t) > 0.5:
        c.drawCircle((hx + ex) / 2 - 8, (hy + ey) / 2, 26, P((150, 200, 255), 0.18 * laptop_lid(who, t), blur=10))
    c.drawLine(hx, hy, ex, ey, P(INK, stroke=1.5))


def todo(c, x, y, n, a_red=False):
    c.drawRect(skia.Rect.MakeLTRB(x, y, x + 74, y + 92), P((255, 248, 200)))
    c.drawRect(skia.Rect.MakeLTRB(x, y, x + 74, y + 92), P(INK, stroke=2))
    text(c, "TO DO", x + 37, y + 14, F_CAP, 11, INK)
    for i in range(5):
        yy = y + 26 + i * 13
        c.drawRect(skia.Rect.MakeXYWH(x + 7, yy - 4, 8, 8), P(INK, stroke=1.4))
        c.drawLine(x + 20, yy, x + 64, yy, P((150, 140, 110), stroke=2))
        if i < n:
            c.drawLine(x + 7, yy, x + 11, yy + 4, P((40, 160, 80), stroke=2.5)); c.drawLine(x + 11, yy + 4, x + 18, yy - 7, P((40, 160, 80), stroke=2.5))


def chair(c, x):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 26, G - 72, x + 18, G - 60), 4, 4), P((70, 74, 84)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 32, G - 150, x - 22, G - 64), 4, 4), P((70, 74, 84)))
    c.drawLine(x - 4, G - 60, x - 4, G - 6, P(INK, stroke=5)); c.drawLine(x - 22, G - 2, x + 14, G - 2, P(INK, stroke=5))


def rooms(c, t):
    dusk = seg(t, LAPSE0, LAPSE1) if t < LOOP0 else 0.0
    wall_h = tuple(int(lerp(a, b, dusk)) for a, b in zip((214, 206, 186), (150, 150, 170)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P(wall_h))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((120, 96, 80)))
    # his window: day -> dusk
    sky = tuple(int(lerp(a, b, dusk)) for a, b in zip((175, 215, 245), (250, 150, 110)))
    c.drawRect(skia.Rect.MakeLTRB(-40, G - 360, 40, G - 250), P(sky)); c.drawRect(skia.Rect.MakeLTRB(-40, G - 360, 40, G - 250), P((130, 100, 70), stroke=5))
    todo(c, 70, G - 340, his_tasks(t))
    chair(c, HX)
    desk(c, HX + 10, SPLIT - 6, t, "h")
    # her room
    wall_s = tuple(int(lerp(a, b, dusk)) for a, b in zip((236, 230, 214), (230, 196, 160)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P(wall_s))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT + 18, G - 360, SPLIT + 98, G - 250), P(sky)); c.drawRect(skia.Rect.MakeLTRB(SPLIT + 18, G - 360, SPLIT + 98, G - 250), P((130, 100, 70), stroke=5))
    todo(c, 300, G - 340, her_tasks(t))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(408, G - 60, 424, G), 4, 4), P((110, 160, 110)))           # plant
    c.drawCircle(416, G - 70, 18, P((90, 170, 100)))
    chair(c, SX)
    desk(c, SX + 10, 400, t, "s")
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def phone(c, x, y, glow=0.0, buzz=False, t=0.0):
    if glow > 0: c.drawCircle(x, y - 10, 34, P((140, 190, 255), 0.25 * glow, blur=12))
    jx = 1.5 * math.sin(t * 90) if buzz else 0
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 6 + jx, y - 22, 12, 24), 3, 3), P((30, 30, 40)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 4 + jx, y - 20, 8, 19), 2, 2), P((120, 180, 255), 0.9))
    if buzz:
        for d in (-1, 1):
            c.drawLine(x + d * 12, y - 18, x + d * 18, y - 22, P(INK, stroke=2)); c.drawLine(x + d * 12, y - 8, x + d * 19, y - 8, P(INK, stroke=2))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    hp, hph = him(t)
    jh = figure(c, HX, SEAT, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, mode="hip")
    buzz = t < 0.4 or t >= 11.95
    if hph: phone(c, *jh["hand_f"], glow=0.0 if (t < 0.25 or t >= 12.2) else 1.0, buzz=buzz, t=t)
    elif t >= LOOP0: phone(c, HX + 70, DESK, buzz=buzz, t=t)
    if TURN + 0.3 < t < 8.6:                                                 # shock lines
        hx_, hy_ = jh["head"]
        for i in range(3):
            a = -1.2 + i * 0.6
            c.drawLine(hx_ + 20 * math.cos(a), hy_ - 22 + 20 * math.sin(a), hx_ + 32 * math.cos(a), hy_ - 22 + 32 * math.sin(a), P(INK, stroke=2.5))
    c.restore()
    sp, sf, sph = her(t)
    je = figure(c, SX, SEAT, sp, s=S, facing=sf, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode="hip")
    if sph: phone(c, *je["hand_f"], t=t)
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "JUST 1 MINUTE", GREY, size=28, a=na)
        chip(c, 780, 720, "PHONE IN DRAWER", AMBER, size=28, a=na)
    vignette(c, 0.24)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        chip(c, 520, 640, clock(t) + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or TURN <= t < 9.6 else (255, 240, 210), size=34 + 16 * lapse)
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        if t < TURN or t >= LOOP0:
            chip(c, 250, 545, f"SCREEN TIME {fmt_min(screen_min(t))}", GREY, size=30)
            chip(c, 780, 545, f"TASKS {her_tasks(t)}/5", AMBER, size=30)
        else:
            chip(c, 250, 545, "TASKS 0/5", RED, size=30, pop=pop)
            chip(c, 780, 545, "5/5 DONE", AMBER, size=30, pop=pop)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.2]]                                   # BZZ grab + drawer SLAM (frame 0)
    ev += [["sfx", LAPSE0 + i * 0.6, "pop-small-in", -14] for i in range(5)]                   # her ticks
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -6], ["thud", TURN + 0.25], ["sfx", 9.0, "whoosh-fast-medium", -10], ["thud", 9.15],
           ["sfx", 10.2, "pop-medium-in", -8], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 11.95, "pop-small-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge55_CheckPhone_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep55_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.2, 10.6, 11.7, 12.3, 12.45])
