"""Episode 42 v2 (TikTok: Part 39): GYM BAG IN THE CAR vs GOES IN – promised by Part 38 ("the gym bag that never leaves the car").
Sport/discipline topic (shareable: everybody knows one). Retention-Standard v2.
Frame 0 (climax first): THUD – she shoulders her gym bag and pushes the gym door open; he sits in his parked car, scrolling.
Time-lapse DAY 1 → DAY 30: every day he parks in front of the gym … and stays in the car (VISITS 0); she goes in (VISITS 1 → 30).
The bag on his back seat starts to stink (green lines, flies).
TURN 6.4 s: he finally turns around to the bag – "BAG UNOPENED: 30 DAYS".
Second turn: she comes out and waves him in; he gets out, grabs the bag and walks to the door.
Loop: the door pushes open again – THUD (= frame 0 motion)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 39                     # TikTok part number (internal episode 42)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # DAY 1 -> DAY 30
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
CAR = (-150, 172)              # car x range (front = right, towards the gym)
CAR_Y = G - 28                 # car body bottom (wheels below)
DOOR = (290, 345)              # gym door x range
HX = 45                        # his hip in the driver seat; the car faces LEFT, so the back seat (bag) is next to the gym
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same gym. 30 days.\nWho actually went in?"
CTA = "Part 40 next:\nthe friend who always cancels"
END_TXT = "The hardest rep is walking in."
TALK = [(1.0, "h", "Tomorrow. For sure."), (6.85, "h", "What's that smell?"), (8.3, "s", "Just walk in.")]


def day(t): return 1 + int(29 * seg(t, LAPSE0, LAPSE1))
def visits(t): return 1 + int(29 * seg(t, LAPSE0, LAPSE1))
def stink(t): return seg(t, 3.0, LAPSE1)


PHONE_CAR = dict(lean=6, head=18, arm_f=60, elb_f=118, arm_b=30, elb_b=100, leg_f=84, leg_b=80, knee_f=34, knee_b=30)   # driver: legs forward to the pedals
CARRY = dict(stand(), lean=4, head=0, arm_f=8, elb_f=14, arm_b=-6, elb_b=12)            # bag in one hand, hanging


def her_state(t):
    """returns (x, pose, facing, visible); t < 0 = DAY 31 (loop), she walks up to the door again"""
    if t < 0: return (lerp(170, DOOR[0] - 30, (t + 0.9) / 0.9), walk(t * 9), 1, 1)
    if t < 0.9: return (lerp(DOOR[0] - 30, DOOR[0] + 20, seg(t, 0.0, 0.8)), walk(t * 9), 1, 1 - seg(t, 0.6, 0.9))
    if t < LAPSE1:                                                         # each day: walks in fast (time-lapse)
        ph = ((t - 0.9) * (6 if t > LAPSE0 else 1.2)) % 1
        return (lerp(170, DOOR[0] + 20, ph), walk(t * 14), 1, 1 - seg(ph, 0.8, 1.0))
    if t < 7.9: return (0, stand(), 1, 0)
    if t < 9.4:                                                            # comes out and waves him in
        return (lerp(DOOR[0] + 20, DOOR[0] - 30, seg(t, 7.9, 8.2)), dict(stand(), lean=0, head=-4, arm_f=150, elb_f=30 + 20 * math.sin(t * 12), arm_b=6, elb_b=10), -1, seg(t, 7.9, 8.05))
    if t < 11.4: return (DOOR[0] - 30, hands_on_hips(), -1, 1)
    return (lerp(DOOR[0] - 30, DOOR[0] + 20, seg(t, 11.5, 12.3)), walk(t * 9), lerp(-1, 1, seg(t, 11.4, 11.6)), 1 - seg(t, 12.1, 12.45))


# ------------------------------------------------------------------ world
def lot(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((150, 200, 235)))
    c.drawRect(skia.Rect.MakeLTRB(180, G - 400, 700, G), P((90, 96, 110)))                 # gym building
    c.drawRect(skia.Rect.MakeLTRB(180, G - 400, 700, G - 392), P((60, 64, 76)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(250, G - 370, 390, G - 320), 8, 8), P((30, 30, 40)))
    text(c, "GYM", 320, G - 333, F_CAP, 30, (255, 90, 80))
    op = max(seg(t, 0.0, 0.15) * (1 - seg(t, 0.6, 0.9)), seg(t, 7.85, 8.0) * (1 - seg(t, 8.2, 8.4)), seg(t, 11.9, 12.05))
    c.drawRect(skia.Rect.MakeLTRB(DOOR[0], G - 230, DOOR[1], G), P((255, 230, 160) if op > 0 else (40, 44, 52)))
    c.drawRect(skia.Rect.MakeLTRB(DOOR[0], G - 230, DOOR[0] + (DOOR[1] - DOOR[0]) * (1 - 0.8 * op), G), P((120, 130, 150)))
    c.drawRect(skia.Rect.MakeLTRB(DOOR[0], G - 230, DOOR[1], G), P(INK, stroke=3))
    for wx in (400, 470):
        c.drawRect(skia.Rect.MakeLTRB(wx, G - 290, wx + 50, G - 180), P((170, 210, 240)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((70, 72, 80)))
    for i in range(-4, 10): c.drawLine(i * 120, G + 30, i * 120 + 60, G + 30, P((240, 240, 240), stroke=5))


def car_back(c, t):
    x0, x1 = CAR
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 55, CAR_Y - 200, x1 - 40, CAR_Y - 90), 20, 20), P((40, 50, 70)))   # cabin (dark glass)


def bag(c, x, y, a=1.0):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 22, y - 14, 44, 24), 8, 8), P((40, 120, 200), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 22, y - 14, 44, 24), 8, 8), P(INK, a, stroke=2))
    c.drawLine(x - 10, y - 14, x - 6, y - 24, P(INK, a, stroke=2)); c.drawLine(x + 10, y - 14, x + 6, y - 24, P(INK, a, stroke=2))


def car_front(c, t):
    x0, x1 = CAR
    body = skia.Path()
    body.addRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, CAR_Y - 95, x1, CAR_Y), 20, 20))
    c.drawPath(body, P((200, 60, 60))); c.drawPath(body, P(INK, stroke=3))
    c.drawLine(x0 + 55, CAR_Y - 95, x0 + 80, CAR_Y - 200, P((200, 60, 60), stroke=9))      # pillars + roof
    c.drawLine(x1 - 40, CAR_Y - 95, x1 - 75, CAR_Y - 200, P((200, 60, 60), stroke=9))
    c.drawLine(x0 + 80, CAR_Y - 200, x1 - 75, CAR_Y - 200, P((200, 60, 60), stroke=11))
    c.drawLine(70, CAR_Y - 200, 70, CAR_Y - 95, P((200, 60, 60), stroke=7))                  # B-pillar (back seat | front seat)
    for wx in (x0 + 60, x1 - 55):
        c.drawCircle(wx, CAR_Y + 2, 28, P((30, 30, 34))); c.drawCircle(wx, CAR_Y + 2, 11, P((170, 170, 180)))


def frame_day31(c, t):
    """loop: a white whip cut to DAY 31 – the car is empty (he is already inside), she walks up to the door = frame 0 layout"""
    tt = t - 12.5
    c.save(); c.translate(470, 1610); c.scale(K, K); c.translate(-CAMX, -G)
    lot(c, 0.0)
    car_back(c, 0.0); car_front(c, 0.0)
    hx_, hp, hf, ha = her_state(tt)
    je = figure(c, hx_, G, hp, s=S, facing=hf, body=S_BODY, rim=((255, 220, 170), 0.6), light=(1, -0.6))
    bag(c, je["hand_b"][0] - 4, je["hand_b"][1] - 40)
    c.restore()
    vignette(c, 0.2)
    chip(c, 520, 640, "DAY 31", (255, 240, 210), size=34)
    if t < 11.75: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, 11.6, 11.75))))
    grain(c, t, 0.03)


def frame(c, t):
    if t >= 11.6: return frame_day31(c, t)
    c.save(); c.translate(470, 1610); c.scale(K, K); c.translate(-CAMX, -G)
    lot(c, t)
    lo = (1, -0.6)
    car_back(c, t)
    # bag on the back seat (stink grows)
    if t < 9.0:
        bag(c, 115, CAR_Y - 108)
        s = stink(t) + (0.3 if t > TURN else 0)
        for i in range(int(4 * min(1, s))):
            k = ((t * 0.7 + i * 0.25) % 1)
            c.drawLine(105 + i * 8, CAR_Y - 126 - 30 * k, 111 + i * 8 + 4 * math.sin(t * 6 + i), CAR_Y - 138 - 30 * k, P((120, 200, 90), (1 - k) * min(1, s), stroke=3))
        for i in range(int(3 * min(1, s))):
            a = t * 5 + i * 2
            c.drawCircle(115 + 30 * math.cos(a), CAR_Y - 145 + 12 * math.sin(a * 1.3), 3, P(INK))
    # him: in the driver seat until 9.0, then out with the bag
    if t < 9.0:
        if t < TURN: p = dict(PHONE_CAR); p["elb_f"] += 6 * math.sin(t * 11); f = -1
        elif t < 8.4: p = mix(dict(PHONE_CAR), dict(PHONE_CAR, lean=-22, head=-24, arm_f=40, elb_f=40, arm_b=-50, elb_b=70), seg(t, TURN, TURN + 0.3)); f = -1   # twists back towards the bag
        else: p = mix(dict(PHONE_CAR, lean=-22, head=-24, arm_f=40, elb_f=40, arm_b=-50, elb_b=70), dict(PHONE_CAR, lean=-4, head=-4, arm_f=20, elb_f=40), seg(t, 8.4, 8.7)); f = -1
        jh = figure(c, HX, CAR_Y - 48, p, s=S, facing=f, body=H_BODY, rim=((210, 220, 255), 0.5), light=lo, mode="hip")
        car_front(c, t)
        if t < TURN + 0.2:
            px, py = jh["hand_f"]
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 6, py - 22, 12, 24), 3, 3), P((30, 30, 40)))
            c.drawCircle(px, py - 10, 30, P((120, 190, 255), 0.3, blur=12))
    else:
        car_front(c, t)
        k = seg(t, 9.6, 11.9)
        x = lerp(185, DOOR[0] - 70, k)
        jh = figure(c, x, G, walk(t * 9) if 9.6 < t < 11.9 else CARRY, s=S, facing=1, body=H_BODY, rim=((210, 220, 255), 0.5), light=lo)
        bag(c, jh["hand_f"][0], jh["hand_f"][1] + 10)
    hx_, hp, hf, ha = her_state(t)
    je = None
    if ha > 0:
        c.saveLayerAlpha(None, int(255 * ha))
        je = figure(c, hx_, G, hp, s=S, facing=hf, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
        if t < LAPSE1 or t >= 11.4: bag(c, je["hand_b"][0] - 4, je["hand_b"][1] - 40)    # bag over her shoulder
        c.restore()
    c.restore()
    to_s = lambda p: (470 + (p[0] - CAMX) * K, 1610 + (p[1] - G) * K)
    heads = {"h": to_s(jh["head"]), "s": to_s(je["head"]) if je else (760, 1100)}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "BAG STAYS IN THE CAR", GREY, size=28, a=na)
        chip(c, 780, 720, "GOES IN", AMBER, size=28, a=na)
    vignette(c, 0.2)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"DAY {day(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, "HIS VISITS 0", GREY if t < TURN else RED, size=32)
        chip(c, 780, 545, f"HER VISITS {visits(t)}", AMBER, size=32)
    if TURN <= t < 8.2:
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 7.9, 8.2))
        chip(c, 330, 860, "BAG UNOPENED: 30 DAYS", RED, size=34, a=a, pop=1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700)
            bubble(c, bx_, 1000, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.1]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -8], ["sfx", 7.9, "whoosh-medium-soft", -10], ["sfx", 9.0, "pop-small-in", -8],
           ["sfx", 11.55, "whoosh-medium-soft", -8], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge42_GymBag_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep42_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.2, 10.4, 11.4, 12.0, 12.45])
