"""Episode 40 v2 (TikTok: Part 37): "I'LL START AT 11 PM" vs STARTS NOW – promised by Part 36 ("the 'I'll start at 11 pm' guy").
Procrastination topic (+ shareable: students). Split screen: left his couch with a game controller, right her desk. Retention-Standard v2.
Frame 0 (climax first): BOOM – an explosion flash on his TV (he's gaming), her keyboard clacks.
Time-lapse 6 PM → 11 PM: his "WORDS 0" stays, her WORDS 0 → 2,000 → "SUBMITTED". Deadline chip: ESSAY DUE 11:59 PM.
TURN 6.4 s: 11:00 PM – he opens his laptop: "INSTALLING UPDATES 0 %".
Second turn: her side goes dark – she's asleep (Zzz); his bar crawls to 3 % at 11:41 PM.
Loop: next day, 6 PM – he picks up the controller again: "I'll start at 11." BOOM (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 37                     # TikTok part number (internal episode 40)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # 6 PM -> 11 PM
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 40
SX = 300
SEAT = G - 66
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Essay due at midnight.\nWho makes it?"
CTA = "Part 38 next:\nthe sibling who 'borrows' money"
END_TXT = "Later is not a plan."
TALK = [(1.0, "h", "I'll start at 11."), (6.85, "h", "No no no no..."), (11.65, "h", "I'll start at 11.")]


def clock(t):
    if t >= 11.5: return "6:00 PM"
    m = int(300 * seg(t, LAPSE0, LAPSE1)) + (int(41 * seg(t, TURN, 9.6)) if t > TURN else 0)
    return f"{6 + m // 60 if 6 + m // 60 <= 12 else 6 + m // 60 - 12}:{m % 60:02d} PM"


def words(t): return min(2000, int(2000 * seg(t, 0.4, LAPSE1)))


GAME = dict(lean=6, head=4, arm_f=55, elb_f=105, arm_b=48, elb_b=110)                # controller in both hands
TYPE_SIT = dict(lean=16, head=14, arm_f=60, elb_f=60, arm_b=52, elb_b=66)


def him(t):
    if t < TURN or t >= 11.5:
        p = dict(sit(t), **GAME); j = math.sin(t * 13)
        p["elb_f"] += 6 * j; p["elb_b"] += 6 * math.sin(t * 11 + 1); p["lean"] += 3 * math.sin(t * 2)
        return p
    if t < 7.6:                                                            # leans forward to the laptop on the table, then freezes
        return mix(dict(sit(t), **GAME), dict(sit(t), lean=22, head=10, arm_f=60, elb_f=45, arm_b=55, elb_b=50), seg(t, TURN, TURN + 0.3))
    k = math.sin(t * 7)                                                    # hands on his head, rocking
    return dict(sit(t), lean=14 + 6 * k, head=6, arm_f=150, elb_f=130, arm_b=150, elb_b=130)


def her(t):
    if t < 7.3 or t >= 11.5:
        p = dict(sit(t), **TYPE_SIT); sp = 26 if LAPSE0 < t < LAPSE1 else 14
        p["elb_f"] += 8 * math.sin(t * sp); p["elb_b"] += 8 * math.sin(t * sp + 1.5)
        if 5.4 < t < 7.3: p = mix(p, dict(sit(t), lean=-6, head=-6, arm_f=150, elb_f=20, arm_b=150, elb_b=20), seg(t, 5.4, 5.7) * (1 - seg(t, 6.0, 6.3)))   # stretches: done
        return p
    return dict(sit(t), lean=40, head=30, arm_f=70, elb_f=110, arm_b=60, elb_b=120)          # asleep on her folded arms


# ------------------------------------------------------------------ world
def rooms(c, t):
    dark_r = seg(t, 7.3, 7.7) * (1 - seg(t, 11.4, 11.6))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((70, 66, 100)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((96, 82, 76)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 120, G - 30), 10, 10), P((150, 70, 70)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-20, G - 120, 0, G - 30), 8, 8), P((130, 60, 60)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 120, G - 30), 10, 10), P(INK, stroke=3))
    # TV on the wall (game flashes)
    fl = (1 - seg(t, 0.0, 0.35)) if t < 0.35 else (seg(t, 12.15, 12.45) if t > 12.1 else 0.3 + 0.2 * abs(math.sin(t * 5)) * (t < TURN))
    c.drawRect(skia.Rect.MakeLTRB(40, G - 330, 150, G - 250), P((20, 20, 30)))
    c.drawRect(skia.Rect.MakeLTRB(44, G - 326, 146, G - 254), P((255, 150, 60) if fl > 0.6 else (60, 120, 200), 0.4 + 0.6 * fl))
    c.drawCircle(95, G - 290, 60, P((255, 170, 80), 0.5 * fl, blur=20))
    # coffee table with his laptop
    c.drawRect(skia.Rect.MakeLTRB(95, G - 40, 160, G - 34), P((110, 80, 60)))
    if TURN <= t < 11.5:
        c.drawRect(skia.Rect.MakeLTRB(110, G - 46, 150, G - 40), P((60, 60, 70)))
        c.drawLine(150, G - 43, 140, G - 76, P((60, 60, 70), stroke=4))
        c.drawCircle(142, G - 62, 24, P((120, 170, 255), 0.3, blur=10))
    # her room
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P(lerpc((245, 228, 196), (60, 58, 80), dark_r)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P(lerpc((190, 160, 120), (70, 62, 60), dark_r)))
    c.drawRect(skia.Rect.MakeLTRB(210, G - 330, 280, G - 230), P(lerpc((160, 210, 240), (30, 30, 60), max(dark_r, seg(t, LAPSE0, LAPSE1)))))
    c.drawRect(skia.Rect.MakeLTRB(210, G - 330, 280, G - 230), P((140, 100, 70), stroke=6))
    # her desk + laptop
    c.drawRect(skia.Rect.MakeLTRB(200, G - 80, 290, G - 72), P((130, 95, 65))); c.drawLine(205, G - 72, 205, G, P((130, 95, 65), stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(215, G - 86, 255, G - 80), P((60, 60, 70)))
    c.drawLine(215, G - 83, 225, G - 116, P((60, 60, 70), stroke=4))
    if dark_r < 0.5: c.drawCircle(225, G - 100, 26, P((150, 200, 255), 0.25, blur=10))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    jh = figure(c, HX, SEAT, him(t), s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.6), light=lo, mode="hip")
    if t < TURN or t >= 11.5:                                              # controller
        px, py = jh["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 12, py - 6, 24, 10), 4, 4), P((40, 40, 50)))
    je = figure(c, SX, SEAT, her(t), s=S, facing=-1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode="hip")
    if 7.6 <= t < 11.5:                                                    # Zzz
        for i in range(3):
            k = ((t - 7.6) * 0.8 + i * 0.33) % 1
            text(c, "z", je["head"][0] - 10 - 20 * k, je["head"][1] - 30 - 50 * k, F_CAP, 14 + 10 * k, (230, 230, 255), 1 - k)
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "I'LL START AT 11", GREY, size=28, a=na)
        chip(c, 760, 720, "STARTS NOW", AMBER, size=28, a=na)
    vignette(c, 0.25)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= 11.5:
        chip(c, 520, 640, clock(t) + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
    if t < 9.6:
        chip(c, 520, 830, "ESSAY DUE 11:59 PM", RED, size=28, a=seg(t, 0.2, 0.4) * (1 - seg(t, 2.0, 2.2)) if t < 2.2 else 0)
        chip(c, 250, 545, "WORDS 0", GREY if t < TURN else RED, size=32)
        w = words(t)
        chip(c, 780, 545, "SUBMITTED" if w >= 2000 else f"WORDS {w:,}", AMBER, size=32, pop=1 + 0.3 * (1 - seg(t, 5.2, 5.45)) * (5.2 < t < 5.7))
    if TURN <= t < 11.4:                                                   # the update screen
        a = seg(t, TURN, TURN + 0.1); pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25))
        pct = 0 if t < 8.0 else (1 if t < 9.0 else 3)
        chip(c, 300, 880, f"INSTALLING UPDATES {pct} %", (120, 190, 255), size=34, a=a * (1 - seg(t, 11.1, 11.4)), pop=pop)
        if t > 9.0: chip(c, 300, 960, "DON'T TURN OFF YOUR PC", (120, 190, 255), size=26, a=1 - seg(t, 11.1, 11.4))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx_, hy_ = heads[who]
            bubble(c, clamp(hx_ + 230, 320, 640), 1080, txt, a, "speech", tail=(hx_ + 40, hy_ - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "boom-hit-medium", -8]]                            # game explosion (frame 0)
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", 5.2, "tone-ding-high", -10], ["sfx", TURN, "tone-step-1", -8], ["thud", TURN + 0.4], ["sfx", 9.0, "data-tick", -10],
           ["sfx", 11.5, "whoosh-medium-soft", -8], ["sfx", 12.42, "boom-hit-medium", -12], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge40_Start11pm_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep40_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 5.6, 6.8, 7.4, 8.4, 9.4, 10.4, 11.7, 12.2, 12.45])
