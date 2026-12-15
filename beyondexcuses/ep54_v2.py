"""Episode 54 v2 (TikTok: Part 51): "I'LL START MONDAY" vs STARTS TODAY – promised by Part 50 ("the 'I'll start Monday' guy").
Habit/fitness topic. Split screen: left his living room (couch, chips, wall calendar with a "START MONDAY" note), right her room
(she does jumping jacks every day). Retention-Standard v2.
Frame 0 (climax first): SLAP – he sticks "START MONDAY" on the calendar; across the split she jumps into her first jumping jack.
Time-lapse THU → WEEK 8: every Monday his note moves one week (MONDAYS SKIPPED 0 → 8), chip bags pile up; she keeps going (DAYS IN A ROW 1 → 56).
TURN 6.4 s: WEEK 8 – "DAY 0" vs "DAY 56". He tries one jumping jack and runs out of breath.
Second turn: he rips the note off – TODAY – and starts next to the couch.
Loop: whip cut – Thursday week 1, same calendar … SLAP (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 51                     # TikTok part number (internal episode 54)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # THU week 1 -> week 8
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 60
SX = 330
SEAT = G - 66
STAND = G - 126
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same goal. Same Thursday.\nWho actually starts?"
CTA = "Part 52 next:\nthe 'I'll just check my phone' guy"
END_TXT = "Monday isn't a plan. Today is."
TALK = [(1.0, "h", "Monday. For sure."), (6.95, "h", "...one is enough?"), (8.4, "s", "Today. Not Monday.")]
BREATH = dict(stand(), lean=28, head=-10, arm_f=40, elb_f=60, arm_b=30, elb_b=50)
SNACK = dict(sit(0), lean=-8, head=6, arm_f=95, elb_f=120, arm_b=20, elb_b=30)


def jj(ph):
    """jumping jack (side view: arms swing up/down, legs open)"""
    u = (1 - math.cos(ph)) / 2
    return dict(stand(), arm_f=lerp(8, 172, u), elb_f=10, arm_b=lerp(-8, -172, u), elb_b=10, leg_f=lerp(3, 20, u), leg_b=lerp(-3, -20, u))


def hop(ph): return -10 * abs(math.sin(ph / 2))


def week(t):
    if t >= LOOP0 or t < LAPSE0: return "THU · WEEK 1"
    if t >= TURN: return "WEEK 8"
    return f"WEEK {1 + int(7 * seg(t, LAPSE0, LAPSE1))}"


def skipped(t): return 0 if (t < LAPSE0 or t >= LOOP0) else (8 if t >= TURN else int(8 * seg(t, LAPSE0, LAPSE1)))
def days(t): return 1 if (t < LAPSE0 or t >= LOOP0) else (56 if t >= TURN else 1 + int(55 * seg(t, LAPSE0, LAPSE1)))
def bags(t): return 0 if (t < LAPSE0 or t >= LOOP0) else min(6, int(7 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 6)


def note_k(t):
    """the sticky note slaps on in frame 0 / at the loop end; jumps one week every Monday during the lapse"""
    if t < 0.25: return seg(t, 0.0, 0.2)
    if t >= 12.2: return seg(t, 12.2, 12.4)
    if LOOP0 <= t < 12.2: return 0.0
    return 1.0


def note_y(t):
    """row of the calendar (weeks) the note sits on"""
    if t < LAPSE0 or t >= LOOP0: return 0
    return min(4, skipped(t)) if t < TURN else 4


def him(t):
    """(x, y, pose, mode)"""
    if t < 0.25 or t >= 12.2:                                               # slaps the note on the calendar
        return (HX + 20, G, dict(stand(), arm_f=120, elb_f=20), "feet")
    if t >= LOOP0: return (HX + 20, G, stand(), "feet")
    if t < 0.6: return (HX + 20, G, mix(dict(stand(), arm_f=120, elb_f=20), stand(), seg(t, 0.25, 0.6)), "feet")
    if t < TURN:
        if t < 1.0: k = seg(t, 0.6, 1.0); return (lerp(HX + 20, HX, k), lerp(STAND, SEAT, k), mix(stand(), SNACK, k), "hip")
        p = dict(SNACK, elb_f=120 + 25 * math.sin(t * 6))
        return (HX, SEAT, p, "hip")
    if t < 6.6: k = seg(t, TURN, 6.6); return (HX, lerp(SEAT, STAND, k), mix(SNACK, stand(), k), "hip")
    if t < 8.0: return (HX + 6, G, mix(jj((t - 6.6) * 9), BREATH, seg(t, 7.0, 7.3)), "feet")   # ...out of breath
    if t < 8.4: k = seg(t, 8.0, 8.4); return (HX + 6, G, mix(stand(), dict(stand(), arm_f=150, elb_f=20), k), "feet")  # rips the note off
    if t < 9.0: return (HX + 6, G, mix(dict(stand(), arm_f=150, elb_f=20), stand(), seg(t, 8.4, 9.0)), "feet")
    return (HX + 6, G, jj((t - 9.0) * 9), "feet")                              # starts. today.


def her_ph(t): return (t - T_END) * 9 if t >= 11.9 else t * 9      # loop end hits the frame-0 phase


TALK_P = dict(stand(), arm_f=70, elb_f=20)


def her(t):
    if t >= LOOP0:
        return (SX, G, mix(stand(), jj(her_ph(t)), seg(t, 11.9, 12.2)), 1)
    if 7.8 <= t < 9.2:                                                       # turns to him and talks, then back to jumping
        k = seg(t, 7.8, 8.05) * (1 - seg(t, 8.9, 9.2))
        return (SX, G, mix(jj(her_ph(t)), TALK_P, k), lerp(1, -1, seg(t, 7.8, 8.05) * (1 - seg(t, 8.85, 9.05))))
    return (SX, G, jj(her_ph(t)), 1)


# ------------------------------------------------------------------ world
def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((214, 200, 170)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((120, 96, 80)))
    # calendar
    cx0, cy0 = -10, G - 360
    c.drawRect(skia.Rect.MakeLTRB(cx0, cy0, cx0 + 120, cy0 + 130), P((250, 250, 246)))
    c.drawRect(skia.Rect.MakeLTRB(cx0, cy0, cx0 + 120, cy0 + 22), P((210, 70, 60)))
    c.drawRect(skia.Rect.MakeLTRB(cx0, cy0, cx0 + 120, cy0 + 130), P(INK, stroke=3))
    for r in range(5):
        for k in range(7):
            x, y = cx0 + 6 + k * 16, cy0 + 30 + r * 19
            c.drawRect(skia.Rect.MakeXYWH(x, y, 12, 14), P((225, 225, 222)))
            if k == 0 and r < note_y(t) + (0 if t < TURN else 1) and LAPSE0 <= t < LOOP0:                    # skipped Mondays crossed out
                c.drawLine(x, y, x + 12, y + 14, P(RED, stroke=2)); c.drawLine(x + 12, y, x, y + 14, P(RED, stroke=2))
    nk = note_k(t)
    if t >= 8.3 and t < LOOP0: nk = 0
    if nk > 0:
        ny = cy0 + 30 + note_y(t) * 19 + 7
        sc = 1 + 0.6 * (1 - nk)
        c.save(); c.translate(cx0 + 12, ny); c.scale(sc, sc); c.rotate(-6)
        c.drawRect(skia.Rect.MakeLTRB(-6, -12, 46, 12), P((255, 232, 90), nk)); c.drawRect(skia.Rect.MakeLTRB(-6, -12, 46, 12), P(INK, nk, stroke=1.5))
        text(c, "START", 20, -2, F_CAP, 9, INK, nk); text(c, "MONDAY", 20, 8, F_CAP, 9, INK, nk)
        c.restore()
    if 8.3 <= t < LOOP0:                                                    # TODAY sticker
        a = seg(t, 8.3, 8.5)
        c.save(); c.translate(cx0 + 60, cy0 + 72); c.scale(1 + 0.4 * (1 - a), 1 + 0.4 * (1 - a)); c.rotate(-8)
        c.drawRect(skia.Rect.MakeLTRB(-34, -14, 34, 14), P((120, 220, 120), a)); c.drawRect(skia.Rect.MakeLTRB(-34, -14, 34, 14), P(INK, a, stroke=2))
        text(c, "TODAY", 0, 5, F_CAP, 15, INK, a); c.restore()
    # couch
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(10, G - 70, 130, G - 30), 10, 10), P((90, 120, 160)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-2, G - 125, 20, G - 30), 8, 8), P((80, 108, 146)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(10, G - 70, 130, G - 30), 10, 10), P(INK, stroke=3))
    c.drawLine(20, G - 30, 20, G, P(INK, stroke=5)); c.drawLine(120, G - 30, 120, G, P(INK, stroke=5))
    for i in range(bags(t)):                                               # empty chip bags pile up
        x = 110 + (i % 3) * 14 - 10; y = G - 8 - (i // 3) * 10
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 8, y - 10, x + 8, y + 4), 3, 3), P((230, 90, 60)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 8, y - 10, x + 8, y + 4), 3, 3), P(INK, stroke=1.2))
    # her room: window with sun, mat, water bottle
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((236, 230, 214)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(400, G - 340, 500, G - 220), P((170, 215, 245))); c.drawRect(skia.Rect.MakeLTRB(400, G - 340, 500, G - 220), P((130, 100, 70), stroke=5))
    c.drawCircle(470, G - 310, 12, P((255, 220, 120)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(SX - 50, G - 4, SX + 60, G + 4), 3, 3), P((120, 200, 170)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(SX + 80, G - 36, SX + 92, G), 3, 3), P((90, 160, 230))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(SX + 80, G - 36, SX + 92, G), 3, 3), P(INK, stroke=1.5))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    hx, hy, hp, hm = him(t)
    if hm == "feet" and (6.6 <= t < 7.0 or (t >= 9.0 and t < LOOP0)): hy += hop((t - (6.6 if t < 7.0 else 9.0)) * 9)
    jh = figure(c, hx, hy, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, mode=hm)
    if 6.95 < t < 8.0:                                                      # sweat drops
        for i in range(3):
            u = (t * 1.5 + i * 0.33) % 1
            c.drawCircle(jh["head"][0] + 14 + 4 * i, jh["head"][1] + u * 30, 2.5, P((140, 190, 255), 1 - u))
    c.restore()
    sx_, sy_, sp_, sf_ = her(t)
    sy_ += hop(her_ph(t)) * (1 - seg(t, 7.8, 8.05) * (1 - seg(t, 8.9, 9.2))) * (seg(t, 11.9, 12.2) if t >= LOOP0 else 1)
    je = figure(c, sx_, sy_, sp_, s=S, facing=sf_, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "I'LL START MONDAY", GREY, size=28, a=na)
        chip(c, 780, 720, "STARTS TODAY", AMBER, size=28, a=na)
    vignette(c, 0.24)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        chip(c, 520, 640, week(t) + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or TURN <= t < 9.6 else (255, 240, 210), size=34 + 16 * lapse)
    if t < 9.6 or t >= LOOP0:
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        chip(c, 250, 545, f"MONDAYS SKIPPED {skipped(t)}" if t < TURN or t >= LOOP0 else "DAY 0", GREY if (t < TURN or t >= LOOP0) else RED, size=30, pop=pop)
        chip(c, 780, 545, f"DAYS IN A ROW {days(t)}" if t < TURN or t >= LOOP0 else "DAY 56", AMBER, size=30, pop=pop)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15]]                                  # SLAP – note on the calendar (frame 0)
    ev += [["sfx", LAPSE0 + i * 0.43, "pop-small-in", -14] for i in range(7)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -6], ["thud", 6.95], ["sfx", 8.0, "whoosh-fast-medium", -10], ["sfx", 8.3, "pop-medium-in", -8],
           ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.2, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge54_StartMonday_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep54_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.2, 10.6, 11.7, 12.3, 12.45])
