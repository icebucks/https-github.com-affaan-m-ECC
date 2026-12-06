"""Episode 51 v2 (TikTok: Part 48): BORROWS WITHOUT ASKING vs ASKS FIRST – promised by Part 47 ("the roommate who 'borrows' your hoodie").
SHAREABLE topic (roommates/siblings). Hallway with her wardrobe, side view. Retention-Standard v2.
Frame 0 (climax first): CLACK – her wardrobe door swings open: an empty hanger swings – he walks off in her pink hoodie.
Time-lapse DAY 1 → DAY 20: every few days another hoodie vanishes (TAKEN WITHOUT ASKING 1 → 6); when she needs his umbrella she asks (ASKED FIRST).
TURN 6.4 s: first snow, she opens her wardrobe – 6 empty hangers (HOODIES LEFT: 0); he walks in wearing her last one.
Second turn: she holds out her hand – he takes it off and hands it back; she sticks a note on the wardrobe: ASK FIRST.
Loop: the wardrobe door swings open again – this time full (= frame 0 motion)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 48                     # TikTok part number (internal episode 51)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # DAY 1 -> DAY 20
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
WARD = (250, 370)              # wardrobe x range
SX = 215
H_BODY = (196, 202, 216)
HOODIE = (250, 140, 175)
S_BODY = (255, 226, 178)
HOOK = "Same flat. 20 days.\nWhere are her hoodies?"
CTA = "Part 49 next:\nthe guy who's 'too tired' for everything"
END_TXT = "Borrowing is asking. Taking is taking."
TALK = [(1.0, "h", "She won't notice."), (6.95, "h", "Oh... this one's yours?"), (8.3, "s", "Ask first. Always.")]
TAKES = [0.0] + [LAPSE0 + 0.2 + i * (LAPSE1 - LAPSE0 - 0.4) / 4 for i in range(5)]
ASKS = [LAPSE0 + 0.75, LAPSE0 + 2.0]


def day(t): return 1 + int(19 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 21
def taken(t):
    if t >= 9.2: return 0
    return min(6, sum(1 for t0 in TAKES if t >= t0 + 0.2))


def door_open(t):
    o = 0.0
    for t0 in TAKES:
        o = max(o, seg(t, t0 - 0.15, t0) * (1 - seg(t, t0 + 0.35, t0 + 0.5)) if t0 > 0 else (1 - seg(t, 0.35, 0.55)))
    o = max(o, seg(t, TURN - 0.2, TURN) * (1 - seg(t, 10.4, 10.6)))
    o = max(o, seg(t, 12.1, 12.35))
    return o


def him(t):
    """(x, pose, facing, hoodie)"""
    if t < 0.5:                                                            # frame 0: already at the wardrobe, walks off with the hoodie
        k = seg(t, 0.05, 0.5)
        return (lerp(WARD[0] - 40, 20, k), walk(t * 11), lerp(0.3, -1, seg(t, 0.0, 0.2)), True)
    for t0 in TAKES[1:]:
        if t0 - 0.25 <= t < t0 + 0.35:                                     # walks to the wardrobe, grabs one, walks back
            k = (t - (t0 - 0.25)) / 0.6
            x = lerp(20, WARD[0] - 40, math.sin(math.pi * k))
            return (x, walk(t * 11), lerp(1, -1, seg(k, 0.4, 0.6)), True)
    if t < TURN: return (20, dict(stand(), head=4, arm_f=10, elb_f=40, arm_b=6, elb_b=12), lerp(-1, 1, seg(t, 0.5, 0.75)) if t < 1.0 else 1, True)
    if t < 7.0: return (lerp(-60, 110, seg(t, TURN - 0.1, 7.0)), walk(t * 9), 1, True)   # walks in wearing her last hoodie
    if t < 8.6: return (110, shrug(1.0) if t > 7.3 else stand(), 1, True)
    if t < 9.2: return (110, dict(stand(), lean=8, head=6, arm_f=150, elb_f=60, arm_b=150, elb_b=60), 1, t < 8.95)   # pulls it off over his head
    if t < 9.8: return (110, offer(), 1, False)                            # hands it back
    return (110, dict(stand(), head=6, arm_f=10, elb_f=30, arm_b=6, elb_b=12), 1, False)


def her(t):
    if t < TURN:
        ask = any(a0 <= t < a0 + 0.5 for a0 in ASKS)
        return (SX, offer() if ask else dict(stand(), head=10, arm_f=40, elb_f=100, arm_b=30, elb_b=90), -1)   # reading / asking
    if t < 7.6: return (lerp(SX, WARD[0] - 35, seg(t, TURN - 0.3, TURN)), dict(stand(), lean=-2, head=-6, arm_f=80, elb_f=20, arm_b=6, elb_b=10), lerp(-1, 1, seg(t, TURN - 0.3, TURN)))   # opens the wardrobe
    if t < 9.8: return (WARD[0] - 35, mix(stand(), offer(), seg(t, 7.6, 7.9)) if t < 9.2 else dict(stand(), arm_f=70, elb_f=30, arm_b=6, elb_b=10), lerp(1, -1, seg(t, 7.6, 7.9)))
    if t < 10.6: return (WARD[0] - 35, dict(stand(), lean=-2, head=-6, arm_f=100, elb_f=20, arm_b=6, elb_b=10), lerp(-1, 1, seg(t, 9.8, 10.1)))  # sticks the note on
    return (lerp(WARD[0] - 35, SX, seg(t, 10.6, 11.0)), dict(stand(), head=10, arm_f=40, elb_f=100, arm_b=30, elb_b=90), lerp(1, -1, seg(t, 10.6, 10.9)))


# ------------------------------------------------------------------ world
def hall(c, t):
    snow = seg(t, TURN - 0.3, TURN)
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((232, 224, 210)))
    c.drawRect(skia.Rect.MakeLTRB(60, G - 330, 170, G - 220), P(lerpc((170, 210, 240), (200, 210, 225), snow)))   # window
    if snow > 0:
        for i in range(14):
            fx = 62 + (i * 37 + t * 20) % 106; fy = G - 330 + ((i * 53 + t * 60) % 108)
            c.drawCircle(fx, fy, 2.5, P((255, 255, 255), snow))
    c.drawRect(skia.Rect.MakeLTRB(60, G - 330, 170, G - 220), P((130, 100, 70), stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((160, 120, 90)))
    c.drawRect(skia.Rect.MakeLTRB(-120, G - 260, -40, G), P((150, 110, 80))); c.drawRect(skia.Rect.MakeLTRB(-120, G - 260, -40, G), P(INK, stroke=3))   # his door


def wardrobe(c, t):
    x0, x1 = WARD
    c.drawRect(skia.Rect.MakeLTRB(x0, G - 300, x1, G), P((120, 85, 60))); c.drawRect(skia.Rect.MakeLTRB(x0, G - 300, x1, G), P(INK, stroke=3))
    o = door_open(t)
    if o > 0.02:
        c.drawRect(skia.Rect.MakeLTRB(x0 + 6, G - 294, x1 - 6, G - 6), P((70, 50, 38)))
        c.drawLine(x0 + 10, G - 260, x1 - 10, G - 260, P((180, 180, 190), stroke=3))
        left = 6 - taken(t)
        for i in range(6):                                                 # hangers (swinging when empty)
            hx = x0 + 18 + i * 17
            sw = 4 * math.sin(t * 10 + i) if i >= left else 0
            c.drawLine(hx, G - 260, hx + sw, G - 248, P((200, 200, 210), stroke=2))
            c.drawLine(hx - 7 + sw, G - 244, hx + 7 + sw, G - 244, P((200, 200, 210), stroke=2))
            if i < left:
                col = [(250, 140, 175), (120, 170, 230), (140, 200, 150), (240, 200, 110), (200, 150, 230), (250, 160, 120)][i]
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(hx - 7, G - 246, 14, 46), 4, 4), P(col))
        dw = (x1 - x0) * (1 - 0.85 * o)                                    # the door
        c.drawRect(skia.Rect.MakeLTRB(x0, G - 300, x0 + dw, G), P((150, 110, 80))); c.drawRect(skia.Rect.MakeLTRB(x0, G - 300, x0 + dw, G), P(INK, stroke=3))
    else:
        c.drawLine((x0 + x1) / 2, G - 300, (x0 + x1) / 2, G, P(INK, stroke=2))
        c.drawCircle((x0 + x1) / 2 - 8, G - 150, 3, P((220, 200, 140))); c.drawCircle((x0 + x1) / 2 + 8, G - 150, 3, P((220, 200, 140)))
    if 10.4 <= t:                                                          # the note
        c.drawRect(skia.Rect.MakeXYWH(x0 + 24, G - 230, 40, 30), P((255, 230, 90))); text(c, "ASK", x0 + 44, G - 216, F_CAP, 10, INK); text(c, "FIRST", x0 + 44, G - 204, F_CAP, 10, INK)


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1500 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1500); c.scale(K, K); c.translate(-CAMX, -G)
    hall(c, t)
    wardrobe(c, t)
    lo = (1, -0.6)
    hx, hp, hf, hood = him(t)
    jh = figure(c, hx, G, hp, s=S, facing=hf, body=HOODIE if hood else H_BODY, rim=((210, 220, 255), 0.5), light=lo)
    sx, sp, sf = her(t)
    je = figure(c, sx, G, sp, s=S, facing=sf, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    if 9.2 <= t < 9.8:                                                     # the hoodie between their hands
        k = seg(t, 9.25, 9.7); (ax, ay), (bx, by) = jh["hand_f"], je["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(lerp(ax, bx, k) - 10, lerp(ay, by, k) - 8, 20, 16), 4, 4), P(HOODIE))
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "BORROWS WITHOUT ASKING", GREY, size=26, a=na)
        chip(c, 780, 720, "ASKS FIRST", AMBER, size=26, a=na)
    vignette(c, 0.2)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"DAY {day(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, f"TAKEN {taken(t)} HOODIES" if t < 9.2 else "TAKEN 0", GREY if t < TURN else RED, size=30)
        chip(c, 780, 545, f"ASKED FIRST {sum(1 for a0 in ASKS if t >= a0)}/{sum(1 for a0 in ASKS if t >= a0)}", AMBER, size=30)
    for a0 in ASKS:
        if a0 <= t < a0 + 0.45:
            chip(c, 560, 860, "\"Can I borrow your umbrella?\"", AMBER, size=28, a=seg(t, a0, a0 + 0.05) * (1 - seg(t, a0 + 0.35, a0 + 0.45)))
    if TURN + 0.1 <= t < 8.2:
        a = seg(t, TURN + 0.1, TURN + 0.2) * (1 - seg(t, 7.9, 8.2))
        chip(c, 640, 860, "HOODIES LEFT: 0", RED, size=36, a=a, pop=1 + 0.3 * (1 - seg(t, TURN + 0.1, TURN + 0.35)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700)
            bubble(c, bx_, 980, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.0], ["sfx", 0.05, "tone-step-2", -10]]                 # CLACK – wardrobe door + hanger (frame 0)
    ev += [["sfx", t0, "whoosh-fast-medium", -14] for t0 in TAKES[1:]]
    ev += [["sfx", a0, "pop-small-in", -10] for a0 in ASKS]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -8], ["thud", TURN + 0.1], ["sfx", 9.4, "whoosh-medium-soft", -10], ["sfx", 10.4, "pop-medium-in", -8],
           ["thud", 12.2], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge51_Hoodie_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep51_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.6, 9.4, 10.6, 11.6, 12.2, 12.45])
