"""Episode 43 v2 (TikTok: Part 40): ALWAYS CANCELS vs SHOWS UP – promised by Part 39 ("the friend who always cancels").
SHAREABLE topic (friends, episodes.md "Teilbar"). Split screen: left his couch, right the restaurant table with the group. Retention-Standard v2.
Frame 0 (climax first): FLASH – the group photo at dinner; his chair is empty ("RESERVED").
Time-lapse WEEK 1 → WEEK 9: every Friday his text pops "Can't make it, sorry!" (CANCELLED 1 → 9); she always shows up (9/9).
TURN 6.4 s: the photo lands on his phone: "Best night ever!" – everyone tagged, except him.
Second turn: he jumps up, grabs his jacket and runs out.
Loop: he sits down in the empty chair – FLASH, the next group photo (= frame 0 flash)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 40                     # TikTok part number (internal episode 43)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # WEEK 1 -> WEEK 9
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 40
SEAT = G - 66
TABLE_Y = G - 95
SX, EX = 228, 322              # her, his empty chair (the rest of the group sits off-screen right)
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
F_BODY = (235, 200, 170)
HOOK = "Same friends. 9 dinners.\nWho's in the photo?"
CTA = "Part 41 next:\nthe 'I'll stretch later' guy"
END_TXT = "Show up. Even when it's hard."
TALK = [(1.0, "h", "Can't make it, sorry!"), (6.9, "h", "...without me?"), (8.2, "h", "I'm coming!")]
CANCELS = [0.55] + [LAPSE0 + 0.15 + i * (LAPSE1 - LAPSE0 - 0.3) / 7 for i in range(8)]


def week(t): return 1 + int(8 * seg(t, LAPSE0, LAPSE1))
def cancelled(t): return sum(1 for c0 in CANCELS if t >= c0)
def flash(t):
    if t < 0.3: return 1 - seg(t, 0.0, 0.3)
    if 12.1 < t: return seg(t, 12.15, 12.45)
    return 0.0


PHONE_SIT = dict(lean=8, head=20, arm_f=62, elb_f=118, arm_b=30, elb_b=100)
POSE_PHOTO = dict(lean=-4, head=-8, arm_f=150, elb_f=30, arm_b=20, elb_b=40)          # one arm up for the photo


def him(t):
    """returns (x, y, pose, facing, hip_mode, side)"""
    if t < 8.0:
        p = dict(sit(t), **PHONE_SIT); p["elb_f"] += 6 * math.sin(t * 11)
        if t > TURN: p = mix(p, dict(sit(t), lean=-6, head=-2, arm_f=75, elb_f=95, arm_b=30, elb_b=100), seg(t, TURN, TURN + 0.3))
        return (HX, SEAT, p, 1, True, "L")
    if t < 8.6:                                                            # jumps up
        k = seg(t, 8.0, 8.5)
        return (HX + 10 * k, lerp(SEAT, G - 126, k), mix(dict(sit(t), **PHONE_SIT), stand(), k), 1, True, "L")
    if t < 10.0:                                                           # runs out of his room
        return (lerp(HX + 10, SPLIT - 30, seg(t, 8.6, 9.8)), G, run(t * 14), 1, False, "L")
    if t < 11.3:                                                           # arrives at the restaurant, walks to the empty chair
        return (lerp(SPLIT + 30, EX, seg(t, 10.0, 11.2)), G, walk(t * 9), 1, False, "R")
    k = seg(t, 11.3, 11.7)                                                 # sits down, arm up for the photo
    return (EX, lerp(G - 126, SEAT, k), mix(stand(), dict(sit(t), **POSE_PHOTO), k), lerp(1, -1, seg(t, 11.3, 11.6)), True, "R")


def table_people(c, t, lo):
    """her + friend seated behind the table (eating, then posing for the photo)"""
    pose = lambda ph: dict(sit(t), lean=6, head=4, arm_f=50, elb_f=95 + 15 * math.sin(t * 4 + ph), arm_b=30, elb_b=60)
    ph_k = max(1 - seg(t, 0.25, 0.6), seg(t, 11.7, 12.0)) if (t < 0.6 or t > 11.7) else 0
    je = figure(c, SX, SEAT, mix(pose(0), dict(sit(t), **POSE_PHOTO), ph_k), s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode="hip")
    return je


# ------------------------------------------------------------------ world
def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((74, 70, 104)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((96, 82, 76)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 120, G - 30), 10, 10), P((150, 70, 70)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-20, G - 120, 0, G - 30), 8, 8), P((130, 60, 60)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 120, G - 30), 10, 10), P(INK, stroke=3))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((120, 70, 50)))           # restaurant: warm
    for i in range(6):
        lx = SPLIT + 30 + i * 50
        c.drawLine(lx, G - 420, lx, G - 380, P((60, 40, 30), stroke=2))
        c.drawCircle(lx, G - 372, 8, P((255, 210, 130)))
        c.drawCircle(lx, G - 372, 26, P((255, 190, 110), 0.25, blur=10))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((90, 60, 45)))
    # his reserved chair
    c.drawRect(skia.Rect.MakeLTRB(EX - 24, SEAT + 4, EX + 24, SEAT + 12), P((140, 95, 60)))
    c.drawLine(EX + 24, SEAT + 12, EX + 24, SEAT - 80, P((140, 95, 60), stroke=7))


def table(c, t):
    c.drawRect(skia.Rect.MakeLTRB(SPLIT + 30, TABLE_Y, 400, TABLE_Y + 10), P((240, 235, 225)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT + 30, TABLE_Y, 400, TABLE_Y + 10), P(INK, stroke=2))
    c.drawLine(SPLIT + 50, TABLE_Y + 10, SPLIT + 50, G, P((90, 60, 40), stroke=6)); c.drawLine(390, TABLE_Y + 10, 390, G, P((90, 60, 40), stroke=6))
    for x in (SX + 22, EX - 22):
        c.drawOval(skia.Rect.MakeLTRB(x - 14, TABLE_Y - 6, x + 14, TABLE_Y + 1), P((255, 255, 255))); c.drawOval(skia.Rect.MakeLTRB(x - 14, TABLE_Y - 6, x + 14, TABLE_Y + 1), P(INK, stroke=1.5))
    if t < 11.2:                                                           # "RESERVED" card on his place
        c.drawRect(skia.Rect.MakeLTRB(EX - 28, TABLE_Y - 20, EX + 8, TABLE_Y), P((255, 255, 255))); c.drawRect(skia.Rect.MakeLTRB(EX - 28, TABLE_Y - 20, EX + 8, TABLE_Y), P(INK, stroke=1.5))
        text(c, "RESERVED", EX - 10, TABLE_Y - 7, F_CAP, 7, (180, 50, 50))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    x, y, p, f, hip, side = him(t)
    je = table_people(c, t, lo)
    jh = figure(c, x, y, p, s=S, facing=f, body=H_BODY, rim=((150, 190, 255), 0.6), light=lo, mode="hip" if hip else "feet")
    if t < 8.0:
        px, py = jh["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 7, py - 26, 14, 28), 3, 3), P((30, 30, 40)))
        c.drawCircle(px - 4, py - 14, 40, P((120, 190, 255), 0.3, blur=14))
    table(c, t)
    c.restore()
    fl = flash(t)
    if fl > 0:
        c.drawRect(skia.Rect.MakeLTRB(488, 0, 1080, 1920), P((255, 255, 255), 0.55 * fl))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "ALWAYS CANCELS", GREY, size=28, a=na)
        chip(c, 760, 720, "SHOWS UP", AMBER, size=28, a=na)
    vignette(c, 0.25)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"WEEK {week(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, f"CANCELLED {cancelled(t)}", GREY if t < TURN else RED, size=32)
        chip(c, 760, 545, f"SHOWED UP {min(9, week(t))}/{min(9, week(t))}", AMBER, size=32)
    for c0 in CANCELS[1:]:                                                 # his texts during the time-lapse
        if c0 <= t < c0 + 0.32:
            a = seg(t, c0, c0 + 0.05) * (1 - seg(t, c0 + 0.22, c0 + 0.32))
            chip(c, 300, 880, "Can't make it, sorry!", (120, 190, 255), size=32, a=a)
    if TURN <= t < 8.0:                                                    # the photo lands on his phone
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 7.7, 8.0)); pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25))
        chip(c, 300, 880, "\"Best night ever!\" – 8 tagged", (120, 190, 255), size=30, a=a, pop=pop)
        chip(c, 300, 960, "NOT YOU", RED, size=38, a=a, pop=pop)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx_, hy_ = heads[who]
            bubble(c, clamp(hx_ + 230, 320, 640), 1070, txt, a, "speech", tail=(hx_ + 40, hy_ - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-large-in", -6]]                                # camera flash (frame 0)
    ev += [["sfx", c0, "pop-small-in", -12] for c0 in CANCELS[1:]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -8], ["thud", TURN + 0.35], ["sfx", 8.6, "whoosh-fast-medium", -10],
           ["sfx", 11.4, "pop-small-in", -10], ["sfx", 12.3, "pop-large-in", -8], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge43_Cancels_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep43_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.4, 10.6, 11.6, 12.2, 12.45])
