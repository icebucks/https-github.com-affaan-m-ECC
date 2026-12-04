"""Episode 46 v2 (TikTok: Part 43): SKIPS LEG DAY vs TRAINS LEGS – promised by Part 42 ("the guy who skips leg day").
Sport topic (shareable: every gym has him). Retention-Standard v2.
Frame 0 (climax first): THUD – she drives up out of a deep back squat, plates rattle; he curls in front of the mirror.
Time-lapse WEEK 1 → WEEK 12: her squat 40 → 100 KG, his LEG DAYS stays 0 (curls, curls, curls).
TURN 6.4 s: SQUAT TEST – he gets under the empty 20 kg bar, sinks down … and can't stand back up: STUCK.
Second turn: she spots him – hands on the bar, together they stand up. "Legs. Monday. Together."
Loop: she squats again – drive up, THUD (= frame 0).
Poses: barbell back squat – bar on the upper back (plate drawn at the shoulders), hands IK-locked to the bar next to the shoulders,
feet IK-planted, hips go down and back; curls: upper arm still, only the elbow bends."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 43                     # TikTok part number (internal episode 46)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # WEEK 1 -> WEEK 12
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
HX, SX = 40, 315
HSQ = 140                      # where he tries his squat (away from her rack)
STAND = G - 126
DEEP = G - 72
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same gym. 12 weeks.\nWho can squat the bar?"
CTA = "Part 44 next:\nthe friend who never splits the bill"
END_TXT = "Big arms don't carry you upstairs."
TALK = [(1.0, "h", "Legs? Next week."), (6.95, "h", "Help... I'm stuck."), (8.4, "s", "Legs. Monday. Together.")]


def week(t): return 1 + int(11 * seg(t, LAPSE0, LAPSE1))
def her_kg(t): return 40 + 5 * int(12 * seg(t, LAPSE0, LAPSE1))


def squat_pose(k):
    return dict(lean=10 + 32 * k, head=-10 - 8 * k, arm_f=40, elb_f=120, arm_b=36, elb_b=120,
                leg_f=10 + 70 * k, leg_b=6 + 70 * k, knee_f=10 + 110 * k, knee_b=8 + 110 * k)


def squatter(c, x, k, col, rim, lo, facing, kg, bar=True):
    hip_y = lerp(STAND, DEEP, k)
    hx = x - 16 * k * facing
    # first pass to find the shoulder (bar position), then draw with the hands locked to the bar
    j = figure(c, hx, hip_y, squat_pose(k), s=S, facing=facing, body=col, rim=rim, light=lo, mode="hip",
               plant={"f": (x + 8 * facing, G), "b": (x - 6 * facing, G)})
    if bar:
        sx, sy = j["sh"]
        r = 8 + 0.18 * kg
        c.drawCircle(sx - 4 * facing, sy - 2, r, P((40, 40, 46))); c.drawCircle(sx - 4 * facing, sy - 2, r, P(INK, stroke=2))
        c.drawCircle(sx - 4 * facing, sy - 2, 4, P((170, 170, 180)))
        if kg >= 20: text(c, f"{kg}", sx - 4 * facing, sy + r + 12, F_CAP, 11, (255, 255, 255), stroke=3)
    return j


def her_k(t):
    if t < 0.5: return 1 - seg(t, 0.0, 0.5)                                # frame 0: drives up out of the hole
    if t >= 11.8: return seg(t, 11.8, 12.46)                               # loop: down again (deepest on the last frame)
    if 7.8 < t < 10.6: return 0.0                                          # spotting him
    sp = 9 if LAPSE0 < t < LAPSE1 else 2.6
    return 0.5 - 0.5 * math.cos((t - 0.5) * sp)


CURL = lambda a: dict(stand(), lean=-2, head=-8, arm_f=8, elb_f=12 + 125 * a, arm_b=8, elb_b=12 + 125 * (1 - a))


# ------------------------------------------------------------------ world
def gym(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((62, 66, 78)))
    for i in range(-2, 9):
        c.drawRect(skia.Rect.MakeLTRB(i * 90 - 30, G - 560, i * 90 + 30, G - 552), P((240, 240, 255), 0.9))
    c.drawRect(skia.Rect.MakeLTRB(-120, G - 340, -20, G - 30), P((150, 180, 205))); c.drawRect(skia.Rect.MakeLTRB(-120, G - 340, -20, G - 30), P((210, 215, 225), stroke=6))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((40, 42, 50)))
    for x in (SX - 48, SX + 48):                                           # squat rack
        c.drawLine(x, G, x, G - 300, P((70, 72, 80), stroke=9))
        c.drawLine(x - 8, G - 205, x + 8, G - 205, P((180, 180, 190), stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(SX - 60, G - 4, SX + 60, G + 2), P((30, 30, 36)))      # platform


def dumbbell(c, x, y, r=6):
    c.drawLine(x - r * 1.6, y, x + r * 1.6, y, P((170, 170, 180), stroke=3))
    for sx in (-1, 1):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x + sx * r * 1.6 - r * 0.45, y - r, r * 0.9, 2 * r), 2, 2), P((70, 70, 80)))


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1500 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1500); c.scale(K, K); c.translate(-CAMX, -G)
    gym(c, t)
    lo = (1, -0.6)
    # him: curls at the mirror until the test, then under the bar in her rack
    if t < 5.8 or t >= 11.8:
        a = 0.5 - 0.5 * math.cos(t * (12 if LAPSE0 < t < LAPSE1 else 4.5))
        jh = figure(c, HX, G, CURL(a), s=S, facing=-1, body=H_BODY, rim=((210, 220, 255), 0.5), light=lo)
        dumbbell(c, *jh["hand_f"]); dumbbell(c, *jh["hand_b"])
    elif t < TURN:                                                         # walks over to the rack
        jh = figure(c, lerp(HX, HSQ, seg(t, 5.8, 6.3)), G, walk(t * 9), s=S, facing=lerp(-1, 1, seg(t, 5.8, 6.0)), body=H_BODY, rim=((210, 220, 255), 0.5), light=lo)
    else:
        if t < 7.0: k = seg(t, TURN, 6.9)                                  # sinks into the squat
        elif t < 9.0: k = 1.0 - 0.03 * abs(math.sin(t * 25))               # stuck at the bottom, shaking
        elif t < 10.0: k = 1 - seg(t, 9.0, 10.0)                           # stands up with her spotting
        else: k = 0.4 * (0.5 - 0.5 * math.cos((t - 10.0) * 3))             # careful practice reps
        jh = squatter(c, HSQ, k, H_BODY, ((210, 220, 255), 0.5), lo, 1, 20)
    # her
    sp_rim = ((255, 220, 170), 0.6)
    if 5.8 <= t < 7.6:                                                     # bar racked, watches him
        je = figure(c, SX, G, hands_on_hips(), s=S, facing=-1, body=S_BODY, rim=sp_rim, light=lo)
    elif 7.6 <= t < 7.95:                                                  # walks behind him to spot
        je = figure(c, lerp(SX, HSQ - 62, seg(t, 7.6, 7.95)), G, walk(t * 9), s=S, facing=lerp(-1, 1, seg(t, 7.65, 7.95)), body=S_BODY, rim=sp_rim, light=lo)
    elif 7.95 <= t < 10.6:                                                 # spotting: hands on the bar
        sx_, sy_ = jh["sh"]
        je = figure(c, HSQ - 62, G, dict(stand(), lean=14, head=10, arm_f=70, elb_f=40, arm_b=60, elb_b=40), s=S, facing=1,
                    body=S_BODY, rim=sp_rim, light=lo, reach={"f": (sx_ - 4, sy_ - 6), "b": (sx_ - 10, sy_ - 4)})
    elif 10.6 <= t < 11.8:                                                 # back to her rack
        je = figure(c, lerp(HSQ - 62, SX, seg(t, 10.6, 11.5)), G, walk(t * 9) if t < 11.5 else stand(), s=S,
                    facing=lerp(1, -1, seg(t, 11.45, 11.7)), body=S_BODY, rim=sp_rim, light=lo)
    else:
        je = squatter(c, SX, her_k(t), S_BODY, sp_rim, lo, -1, her_kg(t) if t < 11.8 else 40)
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "SKIPS LEG DAY", GREY, size=28, a=na)
        chip(c, 780, 720, "TRAINS LEGS", AMBER, size=28, a=na)
    vignette(c, 0.22)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        lab = "SQUAT TEST" if t >= 5.8 else f"WEEK {week(t)}"
        chip(c, 520, 640, lab + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or t >= 5.8 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, "LEG DAYS 0" if t < 7.0 else "STUCK: 20 KG", GREY if t < 7.0 else RED, size=32, pop=1 + 0.3 * (1 - seg(t, 7.0, 7.25)) * (7.0 < t < 7.5))
        chip(c, 780, 545, f"SQUAT {her_kg(t)} KG", AMBER, size=32)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700)
            bubble(c, bx_, 930, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.45], ["sfx", 0.45, "money-coin-drop", -16]]          # plates rattle as she locks out (frame 0)
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", 5.8, "pop-medium-in", -8], ["sfx", 7.0, "cinematic-slam-big", -14], ["sfx", 9.9, "shimmer-medium-bright", -12],
           ["thud", 12.45], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge46_LegDay_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep46_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.4, 10.6, 11.7, 12.2, 12.45])
