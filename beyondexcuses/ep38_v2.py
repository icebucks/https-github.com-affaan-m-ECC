"""Episode 38 v2 (TikTok: Part 35): NO TIME TO TRAIN vs 20 MINUTES A DAY – promised by Part 34 ("the 'no time to train' guy").
Sport/discipline topic. Split screen: left his couch, right her living room with a mat. Retention-Standard v2.
Frame 0 (climax first): she drops into a deep squat (exhale + thud), his phone pings – he scrolls.
Time-lapse DAY 1 → DAY 30: his SCREEN TIME climbs (0 → 94 H), she does 20 minutes every day (WORKOUTS 1 → 30).
TURN 6.4 s: his monthly screen-time report pops: "94 HOURS THIS MONTH" – she needed 10.
Second turn: he puts the phone down, stands up and does his first squat.
Loop: both squat down together – her squat = frame 0.
Squats: feet IK-planted on the floor, hip goes down/back, arms forward for balance (realistic bodyweight squat)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 35                     # TikTok part number (internal episode 38)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # DAY 1 -> DAY 30
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 40
SX = 255
SEAT = G - 66
STAND = G - 126
DEEP = G - 74
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same 30 days.\nWho really had no time?"
CTA = "Part 36 next:\nthe group project ghost"
END_TXT = "You have the time. You spend it."
TALK = [(1.0, "h", "No time to train."), (6.85, "h", "94 hours?!"), (8.3, "s", "20 minutes. Start.")]


def day(t): return 1 + int(29 * seg(t, LAPSE0, LAPSE1))
def screen_h(t): return 3 + int(91 * seg(t, LAPSE0, LAPSE1))
def workouts(t): return 1 + int(29 * seg(t, LAPSE0, LAPSE1))


def squat_pose(k):
    """k 0 = standing, 1 = deep squat; arms go forward for balance"""
    return dict(lean=8 + 30 * k, head=-6 - 12 * k, arm_f=20 + 70 * k, elb_f=10, arm_b=16 + 70 * k, elb_b=10,
                leg_f=10 + 70 * k, leg_b=6 + 70 * k, knee_f=10 + 110 * k, knee_b=8 + 110 * k)


def squat(c, x, k, col, rim, lo, facing):
    hip_y = lerp(STAND, DEEP, k)
    return figure(c, x - 14 * k * facing, hip_y, squat_pose(k), s=S, facing=facing, body=col, rim=rim, light=lo, mode="hip",
                  plant={"f": (x + 8 * facing, G), "b": (x - 6 * facing, G)})


# ------------------------------------------------------------------ characters
PHONE_SIT = dict(lean=8, head=20, arm_f=62, elb_f=118, arm_b=30, elb_b=100)


def him_seated(t):
    p = dict(sit(t), **PHONE_SIT); p["elb_f"] += 6 * math.sin(t * 11)
    return p


def her_k(t):
    """squat depth over time"""
    if t < 0.5: return 1 - seg(t, 0.25, 0.5) * 0 if t < 0.25 else 1 - seg(t, 0.25, 0.6)       # frame 0: deep, rises
    if t >= 11.9: return seg(t, 11.9, 12.45)                                                  # loop: drops into the squat
    sp = 9 if LAPSE0 < t < LAPSE1 else 3.2
    if 7.6 < t < 9.2: return 0.0                                                              # talks to him
    return 0.5 - 0.5 * math.cos((t - 0.5) * sp)


# ------------------------------------------------------------------ world
def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((80, 78, 110)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((100, 86, 80)))
    c.drawRect(skia.Rect.MakeLTRB(-60, G - 300, 40, G - 200), P((30, 30, 60))); c.drawRect(skia.Rect.MakeLTRB(-60, G - 300, 40, G - 200), P((150, 120, 90), stroke=6))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 120, G - 30), 10, 10), P((150, 70, 70)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-20, G - 120, 0, G - 30), 8, 8), P((130, 60, 60)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 120, G - 30), 10, 10), P(INK, stroke=3))
    c.drawLine(0, G - 30, 0, G, P(INK, stroke=5)); c.drawLine(110, G - 30, 110, G, P(INK, stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((245, 228, 196)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((190, 160, 120)))
    c.drawRect(skia.Rect.MakeLTRB(210, G - 330, 290, G - 220), P((160, 210, 240))); c.drawRect(skia.Rect.MakeLTRB(210, G - 330, 290, G - 220), P((140, 100, 70), stroke=6))
    c.drawRect(skia.Rect.MakeLTRB(SX - 50, G - 4, SX + 50, G + 4), P((90, 160, 150)))                 # yoga mat
    tm = "20:00" if t < 0.5 else f"{19 - int(t * 7) % 20:02d}:{59 - int(t * 47) % 60:02d}"             # her timer on the wall
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(330, G - 330, 400, G - 290), 6, 6), P((30, 30, 40)))
    text(c, tm, 365, G - 302, F_CAP, 18, (120, 230, 150))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    # him
    if t < 8.4:
        p = him_seated(t) if t < 6.7 else mix(him_seated(t), dict(sit(t), lean=-6, head=-2, arm_f=75, elb_f=95, arm_b=30, elb_b=100), seg(t, 6.7, 7.0))
        if t > 7.9: p = mix(p, dict(sit(t), lean=10, head=10, arm_f=40, elb_f=40, arm_b=20, elb_b=30), seg(t, 7.9, 8.3))   # puts the phone down
        jh = figure(c, HX, SEAT, p, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.6), light=lo, mode="hip")
        if t < 8.1:
            px, py = jh["hand_f"]
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 7, py - 26, 14, 28), 3, 3), P((30, 30, 40)))
            c.drawCircle(px - 4, py - 14, 40, P((120, 190, 255), 0.3, blur=14))
    elif t < 9.0:                                                          # stands up from the couch
        k = seg(t, 8.4, 9.0)
        jh = figure(c, HX + 5 * k, lerp(SEAT, STAND, k), mix(dict(sit(t), lean=10, head=10, arm_f=40, elb_f=40, arm_b=20, elb_b=30), stand(), k),
                    s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.6), light=lo, mode="hip")
    else:                                                                  # his first squats (slow), loop: squats down with her
        kk = 0.5 - 0.5 * math.cos((t - 9.0) * 2.2) if t < 11.9 else seg(t, 11.9, 12.45)
        jh = squat(c, HX + 5, kk, H_BODY, ((150, 190, 255), 0.6), lo, 1)
    if t >= 8.1: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(120, G - 76, 22, 6), 2, 2), P((30, 30, 40)))   # phone on the couch arm
    je = squat(c, SX, her_k(t), S_BODY, ((255, 220, 170), 0.6), lo, 1)     # faces away from the split line
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "NO TIME TO TRAIN", GREY, size=28, a=na)
        chip(c, 760, 720, "20 MIN A DAY", AMBER, size=28, a=na)
    vignette(c, 0.25)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"DAY {day(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, f"SCREEN TIME {screen_h(t)} H", GREY if t < TURN else RED, size=32, pop=1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5))
        chip(c, 760, 545, f"WORKOUTS {workouts(t)}/30", AMBER, size=32)
    if t < 0.9:                                                            # frame 0: notification on his phone
        chip(c, 290, 880, "+12 new videos", (120, 190, 255), size=34, a=1 - seg(t, 0.6, 0.9), pop=1 + 0.25 * (1 - seg(t, 0.0, 0.2)))
    if TURN <= t < 8.0:                                                    # the screen-time report
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 7.7, 8.0)); pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25))
        chip(c, 300, 880, "94 HOURS THIS MONTH", RED, size=34, a=a, pop=pop)
        chip(c, 700, 880, "SHE NEEDED 10", AMBER, size=34, a=a, pop=pop)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx_, hy_ = heads[who]
            bx_ = clamp(hx_ + 230 if who == "h" else hx_ - 230, 320, 700)
            bubble(c, bx_, 1010, txt, a, "speech", tail=(hx_ + (40 if who == "h" else -40), hy_ - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.05], ["sfx", 0.1, "pop-medium-in", -8]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -8], ["thud", TURN + 0.3], ["sfx", 8.1, "pop-small-in", -8], ["sfx", 9.0, "tone-step-1", -8],
           ["thud", 12.42], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge38_NoTime_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep38_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.8, 7.4, 8.3, 8.8, 9.8, 11.0, 12.0, 12.45])
