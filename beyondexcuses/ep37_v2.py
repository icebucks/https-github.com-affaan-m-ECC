"""Episode 37 v2 (TikTok: Part 34): DIET STARTS MONDAY vs STARTS TODAY – promised by Part 33 ("the 'diet starts Monday' friend").
SHAREABLE topic (friends/roommates, episodes.md "Teilbar"). Retention-Standard v2. No body shaming: the story is the habit, not the body.
Frame 0 (climax first): THUD – he drops a pizza box on the counter; a sticky note on his calendar: "START MONDAY".
Time-lapse WEEK 1 → WEEK 8: every Monday he sticks a NEW "START MONDAY" note on top; her calendar fills with ticks (STREAK 1 → 56 DAYS).
TURN 6.4 s: the pile of 8 notes peels off and rains down – "8 MONDAYS. 0 STARTS."
Second turn: she slides her salad bowl over: "Start with lunch." He tears up the last note.
Loop: he puts the bowl down – THUD (= frame 0 motion)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 34                     # TikTok part number (internal episode 37)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # WEEK 1 -> WEEK 8
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
COUNTER_Y = G - 120
HX, SX = 40, 320
CAL_H = (0, 90)                # his calendar (x range)
CAL_S = (270, 370)             # her calendar
CAL_Y = (G - 470, G - 360)
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same goal. 8 weeks.\nWho actually started?"
CTA = "Part 35 next:\nthe 'no time to train' guy"
END_TXT = "Monday never comes. Today does."
TALK = [(1.0, "h", "Diet starts Monday."), (6.8, "h", "Next Monday... for real."), (8.2, "s", "Start with lunch.")]


def week(t): return 1 + int(7 * seg(t, LAPSE0, LAPSE1))
def notes(t): return 1 if t < LAPSE0 else (1 + int(7 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 8)
def streak(t): return 1 + int(55 * seg(t, LAPSE0, LAPSE1)) if t < 9.6 else 56


# ------------------------------------------------------------------ characters
DROP_UP = dict(stand(), lean=6, head=8, arm_f=80, elb_f=30, arm_b=70, elb_b=30)        # holds the box/bowl in front
DROP_DN = dict(stand(), lean=16, head=14, arm_f=55, elb_f=20, arm_b=48, elb_b=20)      # puts it down on the counter
EAT = dict(stand(), lean=4, head=6, arm_f=40, elb_f=135, arm_b=30, elb_b=60)           # hand to mouth


def him(t):
    if t < 0.4: return dict(x=HX, p=mix(DROP_UP, DROP_DN, seg(t, 0.0, 0.25)), f=1)
    if t < LAPSE0:                                                         # grabs a slice, eats
        p = mix(DROP_DN, EAT, seg(t, 0.4, 0.9)); p["elb_f"] += 10 * math.sin(t * 6) * (t > 0.9)
        return dict(x=HX, p=p, f=1)
    if t < LAPSE1:                                                         # each "Monday": turns, slaps a new note on the calendar
        ph = (t - LAPSE0) / (LAPSE1 - LAPSE0) * 7 % 1
        reach = dict(stand(), lean=-4, head=-18, arm_f=150, elb_f=20, arm_b=8, elb_b=10)
        p = mix(EAT, reach, math.sin(math.pi * min(1, ph / 0.45)) if ph < 0.45 else 0)
        return dict(x=HX, p=p, f=1)
    if t < TURN: return dict(x=HX, p=EAT, f=1)
    if t < 8.0:                                                            # notes rain down – looks up, shrugs
        return dict(x=HX, p=mix(dict(stand(), head=-20), shrug(1.0), seg(t, 6.9, 7.3)), f=1)
    if t < 9.0:                                                            # takes the bowl she slides over
        return dict(x=HX, p=dict(stand(), lean=8, arm_f=70, elb_f=40, arm_b=6, elb_b=12), f=1)
    if t < 10.4:                                                           # tears the last note off, crumples it
        return dict(x=HX, p=dict(stand(), lean=-4, head=-16, arm_f=145, elb_f=25, arm_b=60, elb_b=90), f=1)
    if t < 11.6: return dict(x=HX, p=EAT, f=1)                             # eats the salad
    return dict(x=HX, p=mix(EAT, DROP_UP, seg(t, 11.6, 11.9)) if t < 12.2 else mix(DROP_UP, DROP_DN, seg(t, 12.2, 12.45)), f=1)


def her(t):
    if t < 7.8:                                                            # eats her salad, ticks the calendar each evening
        if LAPSE0 < t < LAPSE1:
            ph = (t - LAPSE0) / (LAPSE1 - LAPSE0) * 14 % 1
            tick = dict(stand(), lean=-4, head=-16, arm_f=145, elb_f=25, arm_b=8, elb_b=10)
            p = mix(EAT, tick, math.sin(math.pi * min(1, ph / 0.4)) if ph < 0.4 else 0)
        else:
            p = dict(EAT); p["elb_f"] += 10 * math.sin(t * 5)
        return dict(x=SX, p=p, f=-1)
    if t < 9.0:                                                            # slides her bowl over
        return dict(x=lerp(SX, 190, seg(t, 7.8, 8.2)), p=offer() if t > 8.1 else walk(t * 9), f=-1)
    if t < 9.6: return dict(x=190, p=hands_on_hips(), f=-1)
    k = seg(t, 9.6, 10.2)
    return dict(x=lerp(190, SX, k), p=walk(t * 9) if k < 1 else EAT, f=lerp(-1, 1, seg(t, 9.6, 9.8)) if t < 10.0 else lerp(1, -1, seg(t, 10.0, 10.25)))


# ------------------------------------------------------------------ world
def kitchen(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((236, 226, 204)))
    for i in range(-6, 14): c.drawLine(i * 50, G - 300, i * 50, COUNTER_Y, P((214, 204, 182), stroke=2))
    for j in range(4): c.drawLine(-300, G - 300 + j * 45, 700, G - 300 + j * 45, P((214, 204, 182), stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(140, G - 470, 220, G - 340), P((160, 210, 240)))          # window between the calendars
    c.drawRect(skia.Rect.MakeLTRB(140, G - 470, 220, G - 340), P((130, 95, 65), stroke=5))
    # his calendar + sticky notes
    x0, x1 = CAL_H; y0, y1 = CAL_Y
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P((255, 255, 255))); c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(INK, stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 14), P((200, 80, 80)))
    n = notes(t)
    fall = seg(t, TURN, TURN + 1.2)
    for i in range(n):
        nx, ny = x0 + 20 + (i % 3) * 3, y0 + 30 + i * 3
        if TURN <= t < 10.4:                                               # notes peel off and flutter down
            d = max(0.0, fall - i * 0.06)
            nx += 30 * math.sin(d * 6 + i) * d; ny += 600 * d * d          # falls behind the counter and disappears
        if t >= 10.4: continue
        c.save(); c.translate(nx + 22, ny + 18); c.rotate(-6 + 5 * math.sin(i * 1.7) + (120 * (fall - i * 0.06) if TURN <= t else 0))
        c.drawRect(skia.Rect.MakeXYWH(-22, -18, 44, 36), P((255, 225, 80)))
        c.drawRect(skia.Rect.MakeXYWH(-22, -18, 44, 36), P((180, 150, 40), stroke=1))
        if i == n - 1:
            text(c, "START", 0, -3, F_CAP, 9, INK); text(c, "MONDAY", 0, 9, F_CAP, 9, INK)
        c.restore()
    # her calendar with ticks
    x0, x1 = CAL_S
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P((255, 255, 255))); c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), P(INK, stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, y0 + 14), P((90, 170, 110)))
    for d in range(streak(t)):
        cx, cy = x0 + 8 + (d % 7) * 13, y0 + 22 + (d // 7) * 11
        c.drawLine(cx, cy + 4, cx + 3, cy + 7, P((40, 150, 70), stroke=2)); c.drawLine(cx + 3, cy + 7, cx + 9, cy, P((40, 150, 70), stroke=2))


def counter(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, COUNTER_Y, 700, G + 500), P((140, 110, 90)))
    c.drawRect(skia.Rect.MakeLTRB(-300, COUNTER_Y - 10, 700, COUNTER_Y + 4), P((235, 232, 226)))
    c.drawRect(skia.Rect.MakeLTRB(-300, COUNTER_Y - 10, 700, COUNTER_Y + 4), P(INK, stroke=2))


def pizza_box(c, x, y, a=1.0):
    c.drawRect(skia.Rect.MakeLTRB(x - 34, y - 10, x + 34, y), P((210, 170, 110), a)); c.drawRect(skia.Rect.MakeLTRB(x - 34, y - 10, x + 34, y), P(INK, a, stroke=2))
    text(c, "PIZZA", x, y - 2, F_CAP, 8, (200, 60, 50), a)


def bowl(c, x, y, a=1.0):
    pth = skia.Path(); pth.addArc(skia.Rect.MakeXYWH(x - 22, y - 22, 44, 30), 0, 180)
    c.drawPath(pth, P((250, 250, 250), a)); c.drawPath(pth, P(INK, a, stroke=2))
    for i in range(5): c.drawCircle(x - 14 + i * 7, y - 8 - 3 * (i % 2), 5, P((90, 180, 80), a))


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1610 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1610); c.scale(K, K); c.translate(-CAMX, -G)
    kitchen(c, t)
    lo = (1, -0.6)
    e = her(t); je = figure(c, e["x"], G, e["p"], s=S, facing=e["f"], body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    h = him(t); jh = figure(c, h["x"], G, h["p"], s=S, facing=h["f"], body=H_BODY, rim=((210, 220, 255), 0.5), light=lo)
    counter(c, t)
    # objects on the counter
    if t < 0.25: pizza_box(c, jh["hand_f"][0], jh["hand_f"][1])
    elif t < 8.2: pizza_box(c, HX + 60, COUNTER_Y - 10)
    if 7.8 <= t < 8.6:                                                     # her bowl slides along the counter to him
        bowl(c, lerp(SX - 50, HX + 70, seg(t, 8.1, 8.55)), COUNTER_Y - 10)
    elif t >= 8.6 and t < 11.6: bowl(c, HX + 70, COUNTER_Y - 10)
    elif t >= 11.6: bowl(c, *jh["hand_f"]) if t < 12.4 else bowl(c, HX + 70, COUNTER_Y - 10)
    if t < 7.8: bowl(c, SX - 50, COUNTER_Y - 10)
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "DIET STARTS MONDAY", GREY, size=28, a=na)
        chip(c, 780, 720, "STARTS TODAY", AMBER, size=28, a=na)
    vignette(c, 0.22)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"WEEK {week(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, "STARTED: NOT YET" if t < TURN else "8 MONDAYS. 0 STARTS.", GREY if t < TURN else RED, size=32,
             pop=1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5))
        chip(c, 780, 545, f"STREAK {streak(t)} DAYS", AMBER, size=32)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.3:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.1, ts + 1.3))
            hx_, hy_ = heads[who]
            bx_ = clamp(hx_ + 230 if who == "h" else hx_ - 230, 320, 700)
            bubble(c, bx_, 900, txt, a, "speech", tail=(hx_ + (40 if who == "h" else -40), hy_ - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.2]]                                                 # pizza box THUD (frame 0)
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -8], ["sfx", TURN + 0.1, "whoosh-slow-medium", -10], ["sfx", 8.1, "whoosh-fast-medium", -10],
           ["sfx", 9.2, "pop-small-in", -8], ["thud", 12.42], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge37_Monday_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep37_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.8, 7.4, 8.3, 9.0, 10.0, 11.0, 12.0, 12.45])
