"""Episode 39 v2 (TikTok: Part 36): GROUP PROJECT GHOST vs CARRIER – promised by Part 35 ("the group project ghost").
SHAREABLE topic (uni/school/colleagues, episodes.md "Teilbar"). Retention-Standard v2.
Frame 0 (climax first): THUD – she drops a thick stack of printed research on the study table; he doesn't look up from his phone.
Time-lapse WEEK 1 → WEEK 3: her SLIDES DONE 0 → 24, his CONTRIBUTION stays 0 %; group chat pings he leaves on "seen".
TURN 6.4 s: presentation day – the projector screen rolls down: "SLIDE 3 – presented by: HIM". He freezes.
Second turn: she hands him the clicker … and the notes for his slide stay with her. He stares at the chart.
Loop: next project – she is back at her place and drops the next stack: THUD (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 36                     # TikTok part number (internal episode 39)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # WEEK 1 -> WEEK 3
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
TABLE_Y = G - 120
HX, SX = 40, 320
SCREEN = (120, 250, G - 480, G - 330)      # projector screen (x0, x1, y0, y1)
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same group. Same grade.\nWho did the work?"
CTA = "Part 37 next:\nthe 'I'll start at 11 pm' guy"
END_TXT = "Your name on it. Your part in it."
TALK = [(1.0, "h", "You got this, right?"), (6.9, "h", "Wait... slide 3?"), (8.4, "s", "Your slide. Go.")]


def week(t): return 1 + int(2 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 3
def slides(t): return int(24 * seg(t, 0.4, LAPSE1))


PHONE = dict(stand(), lean=6, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)
TYPE = dict(stand(), lean=16, head=16, arm_f=55, elb_f=60, arm_b=48, elb_b=66)
DROP_UP = dict(stand(), lean=6, head=8, arm_f=80, elb_f=30, arm_b=70, elb_b=30)
DROP_DN = dict(stand(), lean=18, head=14, arm_f=55, elb_f=20, arm_b=48, elb_b=20)


def him(t):
    if t < TURN:
        p = dict(PHONE); p["elb_f"] += 6 * math.sin(t * 11)
        return dict(x=HX, p=p, f=1)
    if t < 8.2:                                                            # looks up at the screen, freezes
        return dict(x=HX, p=mix(PHONE, dict(stand(), lean=-6, head=-22, arm_f=10, elb_f=20, arm_b=6, elb_b=12), seg(t, TURN, TURN + 0.4)), f=1)
    if t < 9.4:                                                            # takes the clicker
        return dict(x=HX, p=dict(stand(), lean=6, head=0, arm_f=70, elb_f=35, arm_b=6, elb_b=12), f=1)
    if t < 11.6:                                                           # holds the clicker up to the screen, stuck, clicking nervously
        sh = math.sin(t * 9)
        return dict(x=HX, p=dict(stand(), lean=-4 + 3 * sh, head=-20 + 6 * math.sin(t * 3), arm_f=110 + 8 * sh, elb_f=25 + 10 * abs(sh), arm_b=6 + 20 * abs(math.sin(t * 4)), elb_b=40), f=1)
    return dict(x=HX, p=dict(stand(), lean=6, head=16, arm_f=40, elb_f=40, arm_b=20, elb_b=30), f=1)


def her(t):
    if t < 0.3: return dict(x=SX, p=mix(DROP_UP, DROP_DN, seg(t, 0.0, 0.25)), f=-1)
    if t < TURN:
        p = dict(TYPE); sp = 26 if LAPSE0 < t < LAPSE1 else 14
        p["elb_f"] += 8 * math.sin(t * sp); p["elb_b"] += 8 * math.sin(t * sp + 1.5)
        return dict(x=SX, p=mix(DROP_DN, p, seg(t, 0.3, 0.6)), f=-1)
    if t < 7.9: return dict(x=SX, p=dict(stand(), lean=-4, head=-20, arm_f=8, elb_f=12, arm_b=6, elb_b=10), f=-1)
    if t < 9.4:                                                            # walks over, hands him the clicker
        return dict(x=lerp(SX, 205, seg(t, 7.9, 8.3)), p=offer() if t > 8.25 else walk(t * 9), f=-1)
    if t < 10.8: return dict(x=205, p=dict(arms_crossed(-6), lean=-4 + 3 * math.sin(t * 6)), f=-1)
    if t < 11.6:                                                           # walks back to her place
        return dict(x=lerp(205, SX, seg(t, 10.8, 11.5)), p=walk(t * 9), f=lerp(-1, 1, seg(t, 10.8, 11.0)) if t < 11.3 else lerp(1, -1, seg(t, 11.3, 11.55)))
    return dict(x=SX, p=DROP_UP if t < 12.15 else mix(DROP_UP, DROP_DN, seg(t, 12.15, 12.45)), f=-1)   # loop: next project, THUD (= frame 0)


# ------------------------------------------------------------------ world
def room(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((226, 222, 210)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 560, 700, G - 540), P((190, 186, 176)))
    for i in range(-2, 8):                                                 # bookshelves
        x = i * 110 - 40
        c.drawRect(skia.Rect.MakeLTRB(x, G - 520, x + 70, G - 200), P((150, 115, 80)))
        for j in range(4):
            for b in range(5):
                c.drawRect(skia.Rect.MakeLTRB(x + 6 + b * 12, G - 505 + j * 78, x + 15 + b * 12, G - 445 + j * 78),
                           P([(180, 70, 60), (60, 110, 170), (90, 150, 90), (220, 190, 90), (120, 90, 150)][(b + j + i) % 5]))
    k = seg(t, TURN, TURN + 0.5) * (1 - seg(t, 11.5, 11.95))               # projector screen rolls down (and up again for the loop)
    x0, x1, y0, y1 = SCREEN
    c.drawRect(skia.Rect.MakeLTRB(x0 - 6, y0 - 10, x1 + 6, y0), P((60, 60, 70)))
    if k > 0:
        yb = lerp(y0, y1, k)
        c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, yb), P((250, 250, 250))); c.drawRect(skia.Rect.MakeLTRB(x0, y0, x1, yb), P(INK, stroke=2))
        if k > 0.95:
            text(c, "SLIDE 3", (x0 + x1) / 2, y0 + 26, F_CAP, 18, INK)
            text(c, "presented by: HIM", (x0 + x1) / 2, y0 + 46, F_SANS, 13, (200, 60, 60))
            for i in range(6):                                             # a complicated chart
                c.drawRect(skia.Rect.MakeLTRB(x0 + 20 + i * 18, y1 - 15 - (20 + 13 * ((i * 7) % 5)), x0 + 32 + i * 18, y1 - 15), P([(90, 150, 220), (230, 150, 70)][i % 2]))


def table(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, TABLE_Y, 700, G + 500), P((120, 90, 70)))
    c.drawRect(skia.Rect.MakeLTRB(-300, TABLE_Y - 10, 700, TABLE_Y + 4), P((160, 120, 90)))
    c.drawRect(skia.Rect.MakeLTRB(-300, TABLE_Y - 10, 700, TABLE_Y + 4), P(INK, stroke=2))
    # her laptop + paper stack (grows)
    lx = SX - 60
    c.drawRect(skia.Rect.MakeLTRB(lx - 26, TABLE_Y - 14, lx + 26, TABLE_Y - 10), P((60, 60, 70)))
    c.drawLine(lx + 26, TABLE_Y - 12, lx + 14, TABLE_Y - 48, P((60, 60, 70), stroke=4))
    if t < TURN: c.drawCircle(lx + 10, TABLE_Y - 30, 30, P((150, 200, 255), 0.25, blur=12))
    n = 6 + int(14 * seg(t, LAPSE0, LAPSE1))
    for i in range(n):
        c.drawRect(skia.Rect.MakeLTRB(SX - 140, TABLE_Y - 12 - i * 2.4, SX - 96, TABLE_Y - 10 - i * 2.4), P((250, 250, 245)))
    c.drawRect(skia.Rect.MakeLTRB(SX - 140, TABLE_Y - 12 - n * 2.4, SX - 96, TABLE_Y - 10), P(INK, stroke=1))


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1610 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1610); c.scale(K, K); c.translate(-CAMX, -G)
    room(c, t)
    lo = (1, -0.6)
    e = her(t); je = figure(c, e["x"], G, e["p"], s=S, facing=e["f"], body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    h = him(t); jh = figure(c, h["x"], G, h["p"], s=S, facing=h["f"], body=H_BODY, rim=((210, 220, 255), 0.5), light=lo)
    table(c, t)
    if t < TURN + 0.2:                                                     # his phone
        px, py = jh["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 7, py - 26, 14, 28), 3, 3), P((30, 30, 40)))
        c.drawCircle(px - 4, py - 14, 40, P((120, 190, 255), 0.3, blur=14))
    if 8.25 <= t < 11.6 or (8.0 <= t < 8.25):                              # the clicker
        hx_, hy_ = (je["hand_f"] if t < 8.6 else jh["hand_f"])
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(hx_ - 4, hy_ - 9, 8, 16), 2, 2), P((40, 40, 50)))
        if t > 9.4: c.drawCircle(hx_, hy_ - 10, 3, P((255, 60, 60)))
    if t < 0.3 or t >= 11.9:                                               # stack in her hands (frame 0 / loop)
        hx_, hy_ = je["hand_f"]
        for i in range(10): c.drawRect(skia.Rect.MakeLTRB(hx_ - 22, hy_ - 6 - i * 2.4, hx_ + 22, hy_ - 4 - i * 2.4), P((250, 250, 245)))
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "GROUP PROJECT GHOST", GREY, size=28, a=na)
        chip(c, 780, 720, "CARRIER", AMBER, size=28, a=na)
    vignette(c, 0.22)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        lab = "PRESENTATION DAY" if t >= TURN else f"WEEK {week(t)}"
        chip(c, 520, 640, lab + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or t >= TURN else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, "CONTRIBUTION 0 %", GREY if t < TURN else RED, size=32, pop=1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5))
        chip(c, 780, 545, f"SLIDES DONE {slides(t)}", AMBER, size=32)
    for t0 in (2.5, 3.4, 4.3):                                             # group chat: "seen"
        if t0 <= t < t0 + 0.8:
            a = seg(t, t0, t0 + 0.08) * (1 - seg(t, t0 + 0.55, t0 + 0.8))
            chip(c, 300, 880, "Who does slide 3?  · Seen", (120, 190, 255), size=32, a=a, pop=1 + 0.2 * (1 - seg(t, t0, t0 + 0.2)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.3:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.1, ts + 1.3))
            hx_, hy_ = heads[who]
            bx_ = clamp(hx_ + 230 if who == "h" else hx_ - 230, 320, 700)
            bubble(c, bx_, 960, txt, a, "speech", tail=(hx_ + (40 if who == "h" else -40), hy_ - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.2]]
    ev += [["sfx", t0, "pop-small-in", -8] for t0 in (2.5, 3.4, 4.3)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "whoosh-slow-medium", -8], ["sfx", TURN + 0.5, "tone-ding-high", -8], ["sfx", 8.3, "pop-medium-in", -8],
           ["sfx", 9.5, "tone-step-1", -10], ["thud", 12.42], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge39_GroupProject_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep39_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 7.0, 7.6, 8.4, 9.0, 10.0, 11.0, 12.0, 12.45])
