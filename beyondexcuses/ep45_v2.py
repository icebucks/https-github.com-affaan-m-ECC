"""Episode 45 v2 (TikTok: Part 42): ALWAYS ON SPEAKER vs HEADPHONES – promised by Part 41 ("the guy who is always on speaker");

SHAREABLE topic (commuters, everyone knows THAT guy). Train carriage, side view. Retention-Standard v2.
Frame 0 (climax first): BLAST – his phone plays a video on full speaker, sound rings burst out, passengers flinch.
Time-lapse RIDE 1 → RIDE 30: every morning the same; PASSENGERS ANNOYED climbs; she has headphones on (0 annoyed).
TURN 6.4 s: a voice message from his mom plays on speaker for the whole carriage: "Sweetie, don't forget your teddy!" – the carriage laughs.
Second turn: she holds out a spare pair of earbuds – he takes them.
Loop: next ride, he presses play – the first bars ring out (= frame 0 layout)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 42                     # TikTok part number (internal episode 45)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # RIDE 1 -> RIDE 30
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 180
SEAT = G - 66
HX, SX = 70, 290
PASS = [(-90, (150, 150, 165)), (395, (150, 160, 150))]   # background passengers (x, colour)
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same train. Every morning.\nWho's THAT guy?"
CTA = "Part 43 next:\nthe guy who skips leg day"
END_TXT = "Your phone. Your ears. Not ours."
TALK = [(1.0, "h", "This video is hilarious!"), (6.95, "h", "Not on speaker!"), (8.4, "s", "Spare pair?")]


def ride(t): return 1 + int(29 * seg(t, LAPSE0, LAPSE1))
def annoyed(t): return 3 + int(211 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 214


def loud(t):
    """speaker blast strength (sound rings from his phone)"""
    if t < TURN: return 1.0 if t < 0.6 else 0.6 + 0.3 * abs(math.sin(t * 6))
    if t < 7.6: return 1.0
    if t < 11.6: return 0.0
    return seg(t, 12.0, 12.45)


PHONE_SIT = dict(lean=6, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)


def him(t):
    if t < TURN: p = dict(sit(t), **PHONE_SIT); p["head"] += 4 * math.sin(t * 5); return p
    if t < 8.2: return mix(dict(sit(t), **PHONE_SIT), dict(sit(t), lean=-8, head=-10, arm_f=75, elb_f=60, arm_b=40, elb_b=90), seg(t, TURN, TURN + 0.25))   # frozen, phone away
    if t < 9.4: return dict(sit(t), lean=4, head=0, arm_f=70, elb_f=30, arm_b=30, elb_b=100)      # takes the earbuds
    if t < 11.6: return dict(sit(t), lean=0, head=-2, arm_f=40, elb_f=150, arm_b=30, elb_b=150)   # puts them in
    return dict(sit(t), **PHONE_SIT)


def her(t):
    if t < 8.2: return dict(sit(t), lean=4, head=8 + 3 * math.sin(t * 2), arm_f=40, elb_f=100, arm_b=30, elb_b=90)   # reading, headphones on
    if t < 9.4: return dict(sit(t), lean=10, head=0, arm_f=80, elb_f=20, arm_b=30, elb_b=90)                         # holds out earbuds
    return dict(sit(t), lean=4, head=8, arm_f=40, elb_f=100, arm_b=30, elb_b=90)


# ------------------------------------------------------------------ world
def carriage(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((210, 214, 220)))
    for wx in (-120, 60, 240, 420):                                        # windows with landscape rushing by
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(wx, G - 330, wx + 140, G - 210), 14, 14), P((150, 205, 240)))
        off = (t * 420) % 140
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(wx, G - 330, wx + 140, G - 210), 14, 14))
        for k in range(3):
            tx = wx + 160 - off - k * 70
            c.drawLine(tx, G - 210, tx, G - 245, P((100, 80, 60), stroke=4)); c.drawCircle(tx, G - 255, 16, P((90, 150, 90)))
        c.restore()
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(wx, G - 330, wx + 140, G - 210), 14, 14), P((120, 124, 134), stroke=6))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 470, 700, G - 455), P((180, 184, 192)))   # luggage rack
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((90, 92, 104)))
    for x in [HX, SX] + [p[0] for p in PASS]:                              # seats
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 34, SEAT + 2, x + 30, SEAT + 16), 6, 6), P((40, 90, 150)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 40, SEAT - 110, x - 26, SEAT + 16), 6, 6), P((40, 90, 150)))


def passengers(c, t, lo):
    for i, (x, col) in enumerate(PASS):
        glare = seg(t, LAPSE0, LAPSE0 + 0.4) if t < TURN else 0
        laugh = seg(t, TURN + 0.3, TURN + 0.5) * (1 - seg(t, 8.4, 8.8))
        f = -1 if x > HX else 1
        p = dict(sit(t), lean=4 - 10 * laugh * abs(math.sin(t * 12 + i)), head=10 - 14 * glare - 12 * laugh, arm_f=30, elb_f=90, arm_b=25, elb_b=80)
        j = figure(c, x, SEAT, p, s=S * 0.95, facing=f, body=col, rim=((255, 255, 255), 0.2), light=lo, mode="hip")
        hx, hy = j["head"]
        if glare > 0.5 and int(t * 3 + i) % 2 == 0 and t < TURN and x < 330:
            text(c, "!!", hx, hy - 40, F_CAP, 18, (220, 60, 60))
        if laugh > 0.5 and x < 330:                                            # no text under the TikTok buttons
            text(c, "HA", hx + 6 * math.sin(t * 9 + i), hy - 40, F_CAP, 16, (40, 40, 50))


def rings(c, x, y, a):
    if a <= 0: return
    for i in range(3):
        k = ((0 if a >= 1 else 0) + (t_now[0] * 2.5 + i / 3)) % 1
        c.drawArc(skia.Rect.MakeXYWH(x - 14 - 40 * k, y - 14 - 40 * k, 28 + 80 * k, 28 + 80 * k), -50, 100, False, P((255, 120, 80), a * (1 - k), stroke=3))
        c.drawArc(skia.Rect.MakeXYWH(x - 14 - 40 * k, y - 14 - 40 * k, 28 + 80 * k, 28 + 80 * k), 130, 100, False, P((255, 120, 80), a * (1 - k), stroke=3))


t_now = [0.0]


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1500 + (p[1] - G) * K)


def frame(c, t):
    t_now[0] = t
    c.save(); c.translate(470, 1500); c.scale(K, K); c.translate(-CAMX, -G)
    carriage(c, t)
    lo = (1, -0.6)
    passengers(c, t, lo)
    jh = figure(c, HX, SEAT, him(t), s=S, facing=1, body=H_BODY, rim=((210, 220, 255), 0.5), light=lo, mode="hip")
    je = figure(c, SX, SEAT, her(t), s=S, facing=-1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode="hip")
    hx_, hy_ = je["head"]                                                   # her headphones
    c.drawArc(skia.Rect.MakeXYWH(hx_ - 22, hy_ - 26, 44, 40), 180, 180, False, P((40, 40, 50), stroke=5))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(hx_ - 4, hy_ - 6, 10, 16), 4, 4), P((40, 40, 50)))
    if t < 8.2 or t >= 11.6:                                               # his phone
        px, py = jh["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(px - 7, py - 26, 14, 28), 3, 3), P((30, 30, 40)))
        rings(c, px, py - 12, loud(t))
    if 8.2 <= t < 9.4:                                                     # earbud case between their hands
        k = seg(t, 8.6, 9.2); (ax, ay), (bx, by) = je["hand_f"], jh["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(lerp(ax, bx, k) - 7, lerp(ay, by, k) - 5, 14, 10), 4, 4), P((250, 250, 250)))
    if t >= 9.4:                                                           # his new earbuds
        hx2, hy2 = jh["head"]
        c.drawCircle(hx2 - 2, hy2 + 2, 4, P((250, 250, 250))); c.drawCircle(hx2 - 2, hy2 + 2, 4, P(INK, stroke=1.5))
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "ALWAYS ON SPEAKER", GREY, size=28, a=na)
        chip(c, 780, 720, "HEADPHONES", AMBER, size=28, a=na)
    vignette(c, 0.2)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"RIDE {ride(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, f"ANNOYED {annoyed(t)}", GREY if t < TURN else RED, size=32)
        chip(c, 780, 545, "ANNOYED 0", AMBER, size=32)
    if TURN <= t < 8.3:                                                    # mom's voice message on full speaker
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 8.0, 8.3)); pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25))
        chip(c, 470, 860, "VOICE MESSAGE · MOM", (120, 190, 255), size=30, a=a, pop=pop)
        chip(c, 470, 935, "\"Sweetie, don't forget your teddy!\"", (255, 255, 255), size=30, a=a * seg(t, TURN + 0.25, TURN + 0.4))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700)
            bubble(c, bx_, 1040, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "boom-hit-medium", -6], ["sfx", 0.05, "celebration-popper", -12]]      # speaker blast (frame 0)
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "pop-large-in", -8], ["sfx", TURN + 0.35, "celebration-applause-small", -12], ["sfx", 8.9, "pop-small-in", -8],
           ["sfx", 12.0, "boom-hit-medium", -12], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge45_Speaker_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep45_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.6, 9.4, 10.6, 11.7, 12.2, 12.45])
