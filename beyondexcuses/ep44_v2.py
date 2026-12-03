"""Episode 44 v2 (TikTok: Part 41): "I'LL STRETCH LATER" vs STRETCHES NOW – promised by Part 40 ("the 'I'll stretch later' guy").
Sport topic (shareable: every running buddy). Retention-Standard v2.
Frame 0 (climax first): BEEP – both sprint over the finish line of their daily run, stopwatch beeps.
Time-lapse DAY 1 → DAY 42: after every run he grabs his phone ("later"), she does a 5-minute hamstring stretch (STRETCHED 0 → 42 DAYS).
TURN 6.4 s: TOE-TOUCH TEST – she folds down and touches her toes; he only reaches his knees: OUCH, hamstring tight.
Second turn: she shows him the slow fold; he starts – a little further every breath.
Loop: whip cut – next run, both sprint towards the finish (= frame 0).
Poses: forward fold with hands IK-placed on toes (her) / knees (him); legs straight, slight knee bend for him."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 41                     # TikTok part number (internal episode 44)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # DAY 1 -> DAY 42
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
CAMX = 158
HX, SX = 22, 335
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same run. 42 days.\nWho can touch their toes?"
CTA = "Part 42 next:\nthe guy who is always on speaker"
END_TXT = "Five minutes now saves five weeks later."
TALK = [(1.0, "h", "I'll stretch later."), (6.85, "h", "Ow... why so tight?"), (8.2, "s", "5 minutes. Every day.")]


def day(t): return 1 + int(41 * seg(t, LAPSE0, LAPSE1))
def stretched(t): return 1 + int(41 * seg(t, LAPSE0, LAPSE1)) if t > 0.6 else 0


PHONE = dict(stand(), lean=6, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)


def fold(x, depth, hands_y, f=1):
    """forward fold: hips hinge (torso goes below horizontal), hands reach down the legs (IK target hands_y)"""
    p = dict(stand(), lean=20 + 105 * depth, head=10 + 20 * depth, arm_f=30, elb_f=8, arm_b=26, elb_b=8, leg_f=-6 * depth, leg_b=-6 * depth)
    return p, {"f": (x + 12 * f, hands_y), "b": (x + 8 * f, hands_y + 2)}


def runner(t, x0):
    if t < 0.6: return dict(x=x0 - 60 * (1 - seg(t, 0.0, 0.6)), p=run(t * 15), reach=None)
    return None


def him(t):
    if t >= LOOP0: return dict(x=HX - 60 - 30 * max(0.0, 12.5 - 1 / 30 - t), p=run((t - 12.5 + 1 / 30) * 15), reach=None)   # run phase lands on frame 0
    r = runner(t, HX)
    if r: return r
    if t < 5.4: p = dict(PHONE); p["elb_f"] += 6 * math.sin(t * 11); return dict(x=HX, p=p, reach=None)
    if t < TURN: return dict(x=HX, p=stand(), reach=None)
    if t < 8.0:                                                            # test: only reaches his knees, pain
        k = seg(t, TURN, TURN + 0.5); p, rc = fold(HX, 0.45 * k, lerp(G - 150, G - 70, k))
        p["knee_f"] = 12; p["knee_b"] = 12
        return dict(x=HX, p=p, reach=rc if k > 0.05 else None)
    if t < 9.0: return dict(x=HX, p=dict(stand(), lean=-4, head=-6, arm_f=-8, elb_f=95, fore_f=0.45, arm_b=-14, elb_b=95, fore_b=0.45), reach=None)
    k = 0.3 + 0.25 * seg(t, 9.0, 11.4) + 0.05 * math.sin(t * 3)            # slow fold, a bit deeper each breath
    p, rc = fold(HX, k, lerp(G - 80, G - 45, seg(t, 9.0, 11.4)))
    return dict(x=HX, p=p, reach=rc)


def her(t):
    if t >= LOOP0: return dict(x=SX - 60 - 30 * max(0.0, 12.5 - 1 / 30 - t), p=run((t - 12.5 + 1 / 30) * 15), reach=None)
    r = runner(t, SX)
    if r: return r
    if t < 5.4:                                                            # daily stretch: fold down and up (fast in the time-lapse)
        sp = 6.0 if LAPSE0 < t < LAPSE1 else 1.6
        k = 0.5 - 0.5 * math.cos((t - 0.6) * sp)
        p, rc = fold(SX, k, lerp(G - 120, G - 6, k), -1)
        return dict(x=SX, p=p, reach=rc)
    if t < TURN: return dict(x=SX, p=stand(), reach=None)
    if t < 8.0:                                                            # test: touches her toes
        k = seg(t, TURN, TURN + 0.5); p, rc = fold(SX, k, lerp(G - 120, G - 6, k), -1)
        return dict(x=SX, p=p, reach=rc)
    if t < 9.0: return dict(x=SX, p=dict(stand(), head=-4, arm_f=40, elb_f=20, arm_b=6, elb_b=10), reach=None)
    k = 0.5 - 0.5 * math.cos((t - 9.0) * 2.0)
    p, rc = fold(SX, k, lerp(G - 120, G - 6, k), -1)
    return dict(x=SX, p=p, reach=rc)


# ------------------------------------------------------------------ world
def park(c, t):
    sc = 0.0 if t < LOOP0 else max(0.0, 12.5 - 1 / 30 - t) * 160
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((170, 215, 240)))
    for i in range(-4, 10):
        tx = i * 110 - 60 + (sc % 110)
        c.drawLine(tx, G - 60, tx, G - 150, P((110, 80, 60), stroke=8))
        c.drawCircle(tx, G - 175, 42, P((100, 165, 95)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 40, 700, G + 500), P((190, 90, 70)))          # running track
    for j in range(3): c.drawLine(-300, G + 40 + j * 60, 700, G + 40 + j * 60, P((240, 230, 220), stroke=3))
    fx = 175 + sc                                                          # finish line
    c.drawRect(skia.Rect.MakeLTRB(fx - 4, G - 40, fx + 4, G + 200), P((255, 255, 255)))
    c.drawLine(fx, G - 40, fx, G - 240, P((60, 60, 70), stroke=6))
    for i in range(4):
        for j in range(2):
            c.drawRect(skia.Rect.MakeXYWH(fx + 4 + i * 10, G - 240 + j * 10, 10, 10), P((20, 20, 20) if (i + j) % 2 else (250, 250, 250)))


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1500 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1500); c.scale(K, K); c.translate(-CAMX, -G)
    park(c, t)
    lo = (1, -0.6)
    h = him(t); jh = figure(c, h["x"], G, h["p"], s=S, facing=1, body=H_BODY, rim=((210, 220, 255), 0.5), light=lo, reach=h["reach"])
    if 0.6 <= t < 5.4 and t < LOOP0:
        px, py = jh["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 6, py - 22, 12, 24), 3, 3), P((30, 30, 40)))
    if TURN + 0.4 <= t < 8.0:                                              # pain lines at his hamstring
        hx_, hy_ = h["x"] - 6, G - 95
        for i in range(4):
            a = i * 1.6 + t * 8
            c.drawLine(hx_ - 10, hy_, hx_ - 10 - 16 * math.cos(a), hy_ - 16 * math.sin(a), P((255, 80, 70), stroke=3))
    e = her(t); je = figure(c, e["x"], G, e["p"], s=S, facing=(1 if (t < 0.6 or t >= LOOP0) else lerp(1, -1, seg(t, 0.6, 0.9))), body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, reach=e["reach"])
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "I'LL STRETCH LATER", GREY, size=28, a=na)
        chip(c, 780, 720, "STRETCHES NOW", AMBER, size=28, a=na)
    vignette(c, 0.2)
    if t < 0.25 or t > 12.2:                                               # stopwatch beep at the finish
        chip(c, 520, 860, "0:24:51", (255, 240, 210), size=40, a=1 - seg(t, 0.15, 0.25) if t < 0.25 else seg(t, 12.2, 12.3))
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if 0.3 < t < 9.6:
        lab = "TOE-TOUCH TEST" if t >= 5.4 else f"DAY {day(t)}"
        chip(c, 520, 640, lab + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or t >= 5.4 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, "STRETCHED 0 DAYS" if t < TURN else "HAMSTRING: TIGHT", GREY if t < TURN else RED, size=32,
             pop=1 + 0.3 * (1 - seg(t, TURN + 0.4, TURN + 0.65)) * (TURN + 0.4 < t < TURN + 0.9))
        chip(c, 780, 545, f"STRETCHED {stretched(t)} DAYS", AMBER, size=32)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700)
            bubble(c, bx_, 930, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "tone-ding-high", -6], ["step", 0.1, 0]]           # stopwatch beep at the finish (frame 0)
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", 5.4, "pop-medium-in", -8], ["thud", TURN + 0.45], ["sfx", TURN + 0.45, "cinematic-slam-big", -14],
           ["sfx", 10.6, "shimmer-medium-bright", -14], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.42, "tone-ding-high", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge44_Stretch_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep44_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 5.8, 6.9, 7.6, 8.4, 9.4, 10.6, 11.7, 12.2, 12.45])
