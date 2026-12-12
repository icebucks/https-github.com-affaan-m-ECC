"""Episode 52 v2 (TikTok: Part 49): TOO TIRED vs MOVES ANYWAY – promised by Part 48 ("the guy who's 'too tired' for everything").
Sport/energy topic. Split screen: left his living room (couch, TV), right the evening street where she walks 10 minutes. Retention-Standard v2.
Frame 0 (climax first): THUD – he flops onto the couch; next door she steps out into the street and starts walking.
Time-lapse DAY 1 → DAY 14: his ENERGY drops (30 % → 8 %) while pizza boxes pile up; her 10-minute walk every evening (ENERGY 30 % → 90 %).
TURN 6.4 s: DAY 14 – "SLEPT 10 H · ENERGY 5 %" vs "10 MIN WALK · ENERGY 90 %".
Second turn: she stops and waves him out – he gets up, walks out and joins her on the street.
Loop: both walking on the street, his couch empty (≈ frame 0 layout)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 49                     # TikTok part number (internal episode 52)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # DAY 1 -> DAY 14
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 40
SX = 300
SEAT = G - 66
STAND = G - 126
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same 14 evenings.\nWho has more energy?"
CTA = "Part 50 next:\nthe 'I'm on my way' friend"
END_TXT = "Energy isn't found. It's made."
TALK = [(1.0, "h", "Too tired. Tomorrow."), (6.9, "h", "Still... tired."), (8.0, "s", "10 minutes. Come.")]
SLUMP = dict(lean=-16, head=-8, arm_f=30, elb_f=25, arm_b=28, elb_b=25, leg_f=88, leg_b=82, knee_f=88, knee_b=84)


def day(t): return 1 + int(13 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 14
def e_him(t): return 5 if t >= TURN else 30 - int(22 * seg(t, LAPSE0, LAPSE1))
def e_her(t): return 90 if t >= TURN else 30 + int(60 * seg(t, LAPSE0, LAPSE1))
def boxes(t): return 0 if t > 11.5 else int(7 * seg(t, LAPSE0, LAPSE1)) + (1 if t > 1.6 else 0)   # room cleared for the loop


def street_off(t):
    """distance walked (background scroll); she stops 7.5-9.6 to wave him out"""
    return 60 * min(t, 7.5) + 60 * max(0.0, t - 9.6) + 576 * seg(t, LAPSE0, LAPSE1)   # = 1200 at T_END = one scenery period (loop)


WALKD = 1200 / (8 * math.pi)   # 4 full steps per scenery period


def her_pose(t):
    if 7.5 <= t < 9.6:
        if t < 9.0:
            wave = offer() if int(t * 4) % 2 else dict(offer(), arm_f=100, elb_f=10)
            k = seg(t, 7.5, 7.8)
            return mix(walk(street_off(t) / WALKD), wave, k), lerp(1, -1, k)   # turns and waves him out
        return stand(), lerp(-1, 1, seg(t, 9.0, 9.3))
    if 9.6 <= t < 9.9: return mix(stand(), walk(street_off(t) / WALKD), seg(t, 9.6, 9.9)), 1
    return walk(street_off(t) / WALKD), 1


# ------------------------------------------------------------------ world
def room(c, t):
    dark = 0.25 * seg(t, LAPSE0, LAPSE1) * (1 - seg(t, 9.0, 9.6))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P(lerpc((96, 92, 128), (60, 58, 84), dark * 4)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((100, 86, 80)))
    c.drawRect(skia.Rect.MakeLTRB(-40, G - 300, 60, G - 200), P((30, 30, 60))); c.drawRect(skia.Rect.MakeLTRB(-40, G - 300, 60, G - 200), P((150, 120, 90), stroke=6))
    c.drawCircle(20, G - 270, 10, P((240, 240, 220)))                       # moon in the window
    # couch
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 110, G - 30), 10, 10), P((150, 70, 70)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-22, G - 125, 0, G - 30), 8, 8), P((130, 60, 60)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, G - 70, 110, G - 30), 10, 10), P(INK, stroke=3))
    c.drawLine(0, G - 30, 0, G, P(INK, stroke=5)); c.drawLine(100, G - 30, 100, G, P(INK, stroke=5))
    cw = seg(t, LAPSE0 + 0.5, LAPSE1) * (1 - seg(t, 11.3, 11.6))                                        # cobweb grows in the couch corner
    if cw > 0:
        for i in range(4): c.drawLine(-20, G - 125, -20 + 26 * cw * math.cos(i * 0.4), G - 125 + 26 * cw * math.sin(i * 0.4 + 0.3), P((230, 230, 240), 0.7, stroke=1.2))
        c.drawArc(skia.Rect.MakeXYWH(-34, G - 139, 28 * cw, 28 * cw), 0, 90, False, P((230, 230, 240), 0.6, stroke=1.2))
    # TV on a stand next to the split, flickering
    c.drawRect(skia.Rect.MakeLTRB(128, G - 40, 162, G), P((90, 70, 55)))
    tv_on = 0.35 < t < 8.6           # switches on as he lands on the couch, off when he leaves (= frame 0, loop)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(122, G - 92, 164, G - 44), 4, 4), P((25, 25, 32)))
    if tv_on:
        fl = 0.6 + 0.4 * math.sin(t * 23) * math.sin(t * 7)
        c.drawRect(skia.Rect.MakeLTRB(126, G - 88, 160, G - 48), P(lerpc((80, 130, 200), (150, 190, 255), fl)))
        c.drawCircle(143, G - 68, 60, P((120, 170, 255), 0.18 * fl, blur=18))
    # pizza boxes pile up on the floor
    for i in range(boxes(t)):
        c.drawRect(skia.Rect.MakeXYWH(56 + (i % 2) * 3, G - 6 - i * 6, 52, 6), P((205, 160, 100))); c.drawRect(skia.Rect.MakeXYWH(56 + (i % 2) * 3, G - 6 - i * 6, 52, 6), P(INK, stroke=1.2))
    # his door at the split
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 6, G - 230, SPLIT, G), P((150, 110, 80)))


def street(c, t):
    off = street_off(t)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G - 380), P((70, 74, 130)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 380, 700, G - 200), P((240, 150, 110)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 260, 700, G - 200), P((250, 190, 130)))
    for i in range(-1, 8):                                                   # houses (slow parallax)
        x = SPLIT + ((i * 120 - off * 0.4) % 960) - 120
        h = 150 + ((i % 4) * 37) % 70
        c.drawRect(skia.Rect.MakeLTRB(x, G - 40 - h, x + 96, G - 40), P((90, 80, 110)))
        for wx in (x + 18, x + 58):
            c.drawRect(skia.Rect.MakeXYWH(wx, G - 40 - h + 30, 18, 22), P((255, 220, 140), 0.85))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 40, 700, G), P((150, 150, 160)))   # sidewalk
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((70, 72, 80)))
    for i in range(-1, 6):                                                   # paving lines
        x = SPLIT + ((i * 60 - off) % 360)
        c.drawLine(x, G - 40, x - 10, G, P((120, 120, 130), stroke=2))
    for i in range(-1, 4):                                                   # street lamps
        x = SPLIT + ((i * 200 + 60 - off) % 600)
        c.drawLine(x, G - 40, x, G - 300, P((40, 40, 50), stroke=6))
        c.drawCircle(x + 14, G - 300, 9, P((255, 230, 150)))
        c.drawCircle(x + 14, G - 300, 50, P((255, 220, 140), 0.25, blur=20))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    room(c, t); street(c, t)
    lo = (1, -0.6)
    rim_h = ((150, 190, 255), 0.6)
    # him
    jh = None
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    if t < 0.35:                                                             # frame 0: flops onto the couch
        k = seg(t, 0.0, 0.3)
        jh = figure(c, HX, lerp(STAND - 14, SEAT, k), mix(stand(), SLUMP, k), s=S, facing=1, body=H_BODY, rim=rim_h, light=lo, mode="hip")
    elif t < 8.4:
        p = dict(SLUMP); p["head"] += 4 * math.sin(t * 1.3)
        if TURN <= t < 7.6: p = mix(p, dict(sit(t), lean=4, head=12, arm_f=20, elb_f=150, arm_b=14, elb_b=40), seg(t, TURN, TURN + 0.3))   # rubs his eyes
        if t >= 7.6: p = mix(p, dict(sit(t), lean=8, head=4, arm_f=30, elb_f=40, arm_b=20, elb_b=30), seg(t, 7.6, 8.0))
        jh = figure(c, HX, SEAT, p, s=S, facing=1, body=H_BODY, rim=rim_h, light=lo, mode="hip")
    elif t < 8.9:                                                            # gets up
        k = seg(t, 8.4, 8.9)
        jh = figure(c, HX + 5 * k, lerp(SEAT, STAND, k), mix(dict(sit(t), lean=8, head=4, arm_f=30, elb_f=40, arm_b=20, elb_b=30), stand(), k), s=S, facing=1, body=H_BODY, rim=rim_h, light=lo, mode="hip")
    elif t < 9.6:                                                            # walks out through the door
        jh = figure(c, lerp(HX + 5, SPLIT + 20, seg(t, 8.9, 9.6)), G, walk(t * 9), s=S, facing=1, body=H_BODY, rim=rim_h, light=lo)
    c.restore()
    if t >= 9.3:                                                             # ...and joins her on the street
        c.save(); c.clipRect(skia.Rect.MakeLTRB(SPLIT + 4, G - 900, 800, G + 500))
        x = lerp(SPLIT - 20, SX - 100, seg(t, 9.3, 10.2))
        jh = figure(c, x, G, walk(t * 9 if t < 10.2 else street_off(t) / WALKD + 1.6), s=S, facing=1, body=H_BODY, rim=((255, 200, 150), 0.5), light=lo)
        c.restore()
    hp, hf = her_pose(t)
    je = figure(c, SX, G, hp, s=S, facing=hf, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "TOO TIRED", GREY, size=28, a=na)
        chip(c, 760, 720, "MOVES ANYWAY", AMBER, size=28, a=na)
    vignette(c, 0.25)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t >= 11.5:                                                            # DAY 15: his energy is finally climbing (and the chips match frame 0 for the loop)
        a = seg(t, 11.5, 11.7)
        chip(c, 520, 640, "DAY 15", (255, 240, 210), size=34, a=a)
        chip(c, 250, 545, "ENERGY 35%", AMBER, size=32, a=a, pop=1 + 0.3 * (1 - seg(t, 11.5, 11.75)))
        chip(c, 760, 545, "ENERGY 90%", AMBER, size=32, a=a)
    if t < 9.6:
        chip(c, 520, 640, f"DAY {day(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        chip(c, 250, 545, f"ENERGY {e_him(t)}%", GREY if t < TURN else RED, size=32, pop=pop)
        chip(c, 760, 545, f"ENERGY {e_her(t)}%", AMBER, size=32, pop=pop)
    if 0.4 < t < 1.6:                                                        # her walk timer
        chip(c, 760, 880, "WALK 10:00", AMBER, size=30, a=seg(t, 0.4, 0.55) * (1 - seg(t, 1.4, 1.6)))
    if TURN <= t < 7.9:
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 7.6, 7.9)); pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25))
        chip(c, 290, 880, "SLEPT 10 H", RED, size=34, a=a, pop=pop)
        chip(c, 730, 880, "WALKED 10 MIN", AMBER, size=34, a=a, pop=pop)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx_, hy_ = heads[who]
            bx_ = clamp(hx_ + 230 if who == "h" else hx_ - 230, 320, 700)
            bubble(c, bx_, 1010, txt, a, "speech", tail=(hx_ + (40 if who == "h" else -40), hy_ - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.25], ["sfx", 0.3, "pop-medium-in", -8]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -8], ["thud", TURN + 0.3], ["sfx", 8.4, "whoosh-medium-soft", -10], ["sfx", 9.5, "tone-step-1", -8],
           ["thud", 12.42], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge52_TooTired_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep52_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.3, 8.8, 9.5, 10.4, 11.6, 12.45])
