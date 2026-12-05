"""Episode 48 v2 (TikTok: Part 45): "I'LL DRINK WATER TOMORROW" vs DRINKS NOW – promised by Part 44 ("the 'I'll drink water tomorrow' guy").
Health topic (shareable: office colleagues). Two desks side by side, side view. Retention-Standard v2.
Frame 0 (climax first): THUD – she sets her refilled water bottle down; he slurps his 3rd coffee.
Time-lapse 9 AM → 3 PM: his water bottle stays full (WATER 0), coffee cups pile up; she refills every hour (BOTTLES 1 → 4).
TURN 6.4 s: 3 PM CRASH – he slumps, head in his hands ("HEADACHE · TIRED · FOGGY").
Second turn: she slides her bottle over – he drinks.
Loop: next morning, 9 AM – THUD, his own refilled bottle hits his desk (= frame 0 motion)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 45                     # TikTok part number (internal episode 48)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # 9 AM -> 3 PM
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 175
SEAT = G - 66
DESK_Y = G - 92
HX, SX = 30, 250
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same office. Same day.\nWho crashes at 3 PM?"
CTA = "Part 46 next:\nthe friend who spoils every show"
END_TXT = "Water first. Then decide you're tired."
TALK = [(1.0, "h", "Water? Tomorrow."), (6.9, "h", "My head... pounding."), (8.3, "s", "Drink. Then coffee.")]


def clock(t):
    if t >= 11.6: return "9:00 AM"
    m = int(360 * seg(t, LAPSE0, LAPSE1))
    h = 9 + m // 60
    return f"{h if h <= 12 else h - 12}:{m % 60:02d} {'AM' if h < 12 else 'PM'}"


def bottles(t): return 1 + int(3 * seg(t, LAPSE0, LAPSE1))
def cups(t): return 1 + int(4 * seg(t, LAPSE0, LAPSE1))


TYPE = dict(sit(0), lean=14, head=12, arm_f=60, elb_f=60, arm_b=52, elb_b=66)
DRINK = dict(sit(0), lean=-6, head=-14, arm_f=70, elb_f=140, arm_b=40, elb_b=70)
SET_DOWN = dict(sit(0), lean=12, head=6, arm_f=70, elb_f=30, arm_b=40, elb_b=70)
SLUMP = dict(sit(0), lean=34, head=24, arm_f=60, elb_f=150, arm_b=55, elb_b=150)


def typing(t, sp=14):
    p = dict(TYPE); p["elb_f"] += 8 * math.sin(t * sp); p["elb_b"] += 8 * math.sin(t * sp + 1.5); return p


def him(t):
    if t >= 11.6: return mix(DRINK, SET_DOWN, seg(t, 12.1, 12.45))        # loop: next morning, sets his own bottle down
    if t < TURN:
        sip = math.sin(t * (5 if LAPSE0 < t < LAPSE1 else 2)) > 0.6         # sips coffee now and then
        return mix(typing(t), DRINK, 1.0 if sip else 0.0) if True else None
    if t < 8.4: return mix(typing(t), SLUMP, seg(t, TURN, TURN + 0.35))
    if t < 9.0: return mix(SLUMP, SET_DOWN, seg(t, 8.4, 8.7))
    if t < 10.6: return DRINK                                              # drinks the water
    return typing(t)


def her(t):
    if t < 0.4: return mix(SET_DOWN, TYPE, seg(t, 0.15, 0.4))
    if t >= 11.6: return typing(t)
    if 8.0 <= t < 8.9: return dict(sit(0), lean=10, head=2, arm_f=80, elb_f=18, arm_b=40, elb_b=70)   # slides her bottle over
    sip = (LAPSE0 < t < LAPSE1 and math.sin(t * 7) > 0.7) or (1.2 < t < 1.8)
    return DRINK if sip else typing(t, 20 if LAPSE0 < t < LAPSE1 else 14)


# ------------------------------------------------------------------ world
def office(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((222, 226, 230)))
    c.drawRect(skia.Rect.MakeLTRB(60, G - 420, 330, G - 260), P((170, 210, 240)))      # big window
    sun = seg(t, LAPSE0, LAPSE1) if t < 11.6 else 0
    c.drawCircle(lerp(120, 300, sun), G - 400 + 60 * sun, 18, P((255, 220, 120)))
    c.drawRect(skia.Rect.MakeLTRB(60, G - 420, 330, G - 260), P((150, 155, 165), stroke=6))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((150, 140, 130)))
    for x in (HX, SX):                                                    # office chairs
        c.drawRect(skia.Rect.MakeLTRB(x - 26, SEAT + 4, x + 26, SEAT + 12), P((50, 50, 60)))
        c.drawLine(x - 26, SEAT + 12, x - 26, SEAT - 90, P((50, 50, 60), stroke=7))
        c.drawLine(x, SEAT + 12, x, G - 8, P((80, 80, 90), stroke=5)); c.drawLine(x - 18, G - 4, x + 18, G - 4, P((80, 80, 90), stroke=5))


def bottle(c, x, y, fill=1.0, a=1.0, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-6, -34, 12, 34), 4, 4), P((210, 235, 250), 0.6 * a))
    c.drawRect(skia.Rect.MakeXYWH(-6, -34 * fill, 12, 34 * fill), P((90, 170, 230), 0.8 * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-6, -34, 12, 34), 4, 4), P(INK, a, stroke=1.5))
    c.drawRect(skia.Rect.MakeXYWH(-4, -40, 8, 6), P((60, 60, 70), a))
    c.restore()


def cup(c, x, y):
    c.drawRect(skia.Rect.MakeXYWH(x - 5, y - 14, 10, 14), P((250, 245, 235))); c.drawRect(skia.Rect.MakeXYWH(x - 5, y - 14, 10, 14), P(INK, stroke=1.2))
    c.drawRect(skia.Rect.MakeXYWH(x - 6, y - 16, 12, 3), P((140, 90, 60)))


def desks(c, t):
    for x in (HX, SX):
        c.drawRect(skia.Rect.MakeLTRB(x + 30, DESK_Y, x + 150, DESK_Y + 8), P((200, 175, 140))); c.drawRect(skia.Rect.MakeLTRB(x + 30, DESK_Y, x + 150, DESK_Y + 8), P(INK, stroke=2))
        c.drawLine(x + 145, DESK_Y + 8, x + 145, G, P((150, 130, 100), stroke=6))
        c.drawRect(skia.Rect.MakeLTRB(x + 105, DESK_Y - 70, x + 112, DESK_Y), P((40, 40, 48)))           # monitor (side view)
        c.drawRect(skia.Rect.MakeLTRB(x + 100, DESK_Y - 4, x + 120, DESK_Y), P((40, 40, 48)))
    # his untouched water bottle + coffee cups
    if not (9.0 <= t < 10.6) and t < 11.6: bottle(c, HX + 80, DESK_Y, 1.0)
    for i in range(cups(t) if t < 11.6 else 0): cup(c, HX + 50 + i * 9, DESK_Y)
    # her bottle (refilled each hour), slides to him at the second turn
    if t < 8.0: bottle(c, SX + 70, DESK_Y, 0.4 + 0.6 * abs(math.cos(t * 1.5)))
    elif t < 9.0: bottle(c, lerp(SX + 70, HX + 95, seg(t, 8.2, 8.8)), DESK_Y, 0.9)
    else: bottle(c, SX + 70, DESK_Y, 1.0) if t >= 11.6 else None


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1500 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1500); c.scale(K, K); c.translate(-CAMX, -G)
    office(c, t)
    lo = (1, -0.6)
    jh = figure(c, HX, SEAT, him(t), s=S, facing=1, body=H_BODY, rim=((210, 220, 255), 0.5), light=lo, mode="hip")
    je = figure(c, SX, SEAT, her(t), s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode="hip")
    desks(c, t)
    hx_, hy_ = jh["hand_f"]
    if 9.0 <= t < 10.6: bottle(c, hx_, hy_ + 10, 1 - seg(t, 9.0, 10.4), tilt=-120)        # he drinks her bottle
    elif t >= 11.6: bottle(c, hx_, hy_ + 12, 1.0, tilt=0)                                  # loop: his own bottle, refilled
    elif t < TURN and abs(him(t)["elb_f"] - DRINK["elb_f"]) < 5: cup(c, hx_, hy_ + 6)        # coffee sip
    ex, ey = je["hand_f"]
    if t < 0.4: bottle(c, ex, ey + 12, 1.0)
    if TURN + 0.3 <= t < 8.4:                                              # headache lines
        hx2, hy2 = jh["head"]
        for i in range(5):
            a = i * 1.25 + t * 3
            c.drawLine(hx2 + 20 * math.cos(a), hy2 + 20 * math.sin(a), hx2 + 30 * math.cos(a), hy2 + 30 * math.sin(a), P((220, 70, 70), stroke=3))
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "WATER TOMORROW", GREY, size=28, a=na)
        chip(c, 780, 720, "DRINKS NOW", AMBER, size=28, a=na)
    vignette(c, 0.2)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= 11.6:
        chip(c, 520, 640, clock(t) + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
    if t < 9.6:
        chip(c, 250, 545, f"COFFEES {cups(t)} · WATER 0", GREY if t < TURN else RED, size=30)
        chip(c, 780, 545, f"WATER BOTTLES {bottles(t)}", AMBER, size=30)
    if TURN <= t < 8.3:
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 8.0, 8.3))
        chip(c, 300, 860, "HEADACHE · TIRED · FOGGY", RED, size=32, a=a, pop=1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230, 320, 700)
            bubble(c, bx_, 960, txt, a, "speech", tail=(hx2 + 40, hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.2]]                                                  # bottle down (frame 0)
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "cinematic-slam-big", -14], ["sfx", 8.2, "whoosh-fast-medium", -10], ["sfx", 10.4, "shimmer-medium-bright", -12],
           ["sfx", 11.6, "whoosh-medium-soft", -10], ["thud", 12.42], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge48_Water_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep48_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.5, 9.6, 10.8, 11.7, 12.2, 12.45])
