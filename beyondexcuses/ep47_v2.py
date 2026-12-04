"""Episode 47 v2 (TikTok: Part 44): NEVER SPLITS THE BILL vs PAYS HER SHARE – promised by Part 43 ("the friend who never splits the bill").
SHAREABLE topic (friends, episodes.md "Teilbar"). Restaurant table, side view. Retention-Standard v2.
Frame 0 (climax first): THUD – the bill folder lands on the table; he jumps up: "Bathroom!"
Time-lapse DINNER 1 → DINNER 10: every time the bill comes he disappears to the bathroom; she pays (HE PAID $0, SHE PAID $0 → $312).
TURN 6.4 s: dinner 11 – she slides the bill over: "YOUR TURN: $64". He opens his wallet … moths fly out.
Second turn: "Tap your phone." – he pays: PAID $64.
Loop: next dinner – the bill lands again, THUD (= frame 0), and this time he reaches for it."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 44                     # TikTok part number (internal episode 47)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # DINNER 1 -> DINNER 10
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
SEAT = G - 66
TABLE_Y = G - 95
HX, SX = 70, 300
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "10 dinners. Same friends.\nWho paid?"
CTA = "Part 45 next:\nthe 'I'll drink water tomorrow' guy"
END_TXT = "Split the bill. Keep the friends."
TALK = [(1.0, "h", "Bathroom! Be right back!"), (6.95, "h", "My card's... at home?"), (8.3, "s", "Tap your phone.")]
BILLS = [0.0] + [LAPSE0 + i * (LAPSE1 - LAPSE0) / 9 for i in range(9)]


def dinner(t): return 1 + int(9 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 11
def she_paid(t): return min(312, 31 * sum(1 for b in BILLS if t >= b + 0.3) + (2 if t > LAPSE1 else 0))


def gone(t):
    """0 = seated, 1 = away in the bathroom (he leaves whenever a bill lands)"""
    if t >= TURN: return 0.0
    for b in BILLS:
        if b <= t < b + 0.9:
            st = -0.2 if b == 0 else b + 0.02                                 # frame 0: he is already getting up
            return seg(t, st, b + 0.3) * (1 - seg(t, b + 0.55, b + 0.85))
    return 0.0


EAT = lambda ph: dict(sit(0), lean=6, head=6, arm_f=50, elb_f=95 + 15 * math.sin(ph), arm_b=30, elb_b=60)


def him(t):
    if t < TURN:
        g = gone(t)
        if g > 0.02:                                                       # stands up and turns away to the bathroom
            return dict(x=HX - 40 * g, y=lerp(SEAT, G - 126, g), p=mix(EAT(t * 4), walk(t * 10), g), f=lerp(1, -1, g), hip=True)
        return dict(x=HX, y=SEAT, p=EAT(t * 4), f=1, hip=True)
    if t < 8.2:                                                            # opens the wallet: moths
        return dict(x=HX, y=SEAT, p=dict(sit(0), lean=10, head=12, arm_f=60, elb_f=70, arm_b=55, elb_b=75), f=1, hip=True)
    if t < 9.4:                                                            # taps his phone on the card reader
        return dict(x=HX, y=SEAT, p=dict(sit(0), lean=12, head=6, arm_f=78, elb_f=30, arm_b=30, elb_b=60), f=1, hip=True)
    if t < 11.9: return dict(x=HX, y=SEAT, p=EAT(t * 4), f=1, hip=True)
    return dict(x=HX, y=SEAT, p=dict(sit(0), lean=14, head=10, arm_f=80, elb_f=25, arm_b=30, elb_b=60), f=1, hip=True)   # loop: reaches for the bill


def her(t):
    if t < LAPSE1:
        pays = any(b + 0.3 <= t < b + 0.8 for b in BILLS)
        p = dict(sit(0), lean=10, head=6, arm_f=75, elb_f=30, arm_b=30, elb_b=60) if pays else EAT(t * 4 + 2)
        return p
    if TURN - 0.2 <= t < 7.6: return dict(sit(0), lean=12, head=4, arm_f=80, elb_f=20, arm_b=30, elb_b=60)   # slides the bill over
    if 8.2 <= t < 9.4: return dict(sit(0), lean=4, head=4, arm_f=60, elb_f=60, arm_b=30, elb_b=60)
    return EAT(t * 4 + 2)


# ------------------------------------------------------------------ world
def restaurant(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((120, 70, 50)))
    for i in range(10):
        lx = -100 + i * 60
        c.drawLine(lx, G - 430, lx, G - 390, P((60, 40, 30), stroke=2)); c.drawCircle(lx, G - 382, 8, P((255, 210, 130)))
        c.drawCircle(lx, G - 382, 26, P((255, 190, 110), 0.25, blur=10))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((90, 60, 45)))
    c.drawRect(skia.Rect.MakeLTRB(-260, G - 260, -170, G), P((70, 45, 35))); text(c, "WC", -215, G - 270, F_CAP, 16, (240, 220, 190))   # bathroom door
    for x, d in ((HX, -1), (SX, 1)):                                       # chairs
        c.drawRect(skia.Rect.MakeLTRB(x - 26, SEAT + 4, x + 26, SEAT + 12), P((140, 95, 60)))
        c.drawLine(x + 26 * d, SEAT + 12, x + 26 * d, SEAT - 90, P((140, 95, 60), stroke=7))
        c.drawLine(x - 20, SEAT + 12, x - 20, G, P((110, 75, 50), stroke=5)); c.drawLine(x + 20, SEAT + 12, x + 20, G, P((110, 75, 50), stroke=5))


def bill(c, x, y, a=1.0):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 16, y - 5, 32, 6), 2, 2), P((30, 30, 35), a))
    c.drawRect(skia.Rect.MakeXYWH(x - 8, y - 9, 16, 5), P((255, 255, 250), a))


def table(c, t):
    c.drawRect(skia.Rect.MakeLTRB(110, TABLE_Y, 260, TABLE_Y + 10), P((240, 235, 225))); c.drawRect(skia.Rect.MakeLTRB(110, TABLE_Y, 260, TABLE_Y + 10), P(INK, stroke=2))
    c.drawLine(185, TABLE_Y + 10, 185, G, P((90, 60, 40), stroke=8))
    for x in (135, 235):
        c.drawOval(skia.Rect.MakeLTRB(x - 14, TABLE_Y - 6, x + 14, TABLE_Y + 1), P((255, 255, 255))); c.drawOval(skia.Rect.MakeLTRB(x - 14, TABLE_Y - 6, x + 14, TABLE_Y + 1), P(INK, stroke=1.5))
    # the bill folder: drops onto the middle; with her when she pays; slides to him at the turn
    for b in BILLS + [12.15]:
        if b <= t < b + 0.75 or (b == 12.15 and t >= b):
            k = seg(t, b - 0.12 if b > 0 else -0.1, b + 0.05)
            bill(c, 185, lerp(TABLE_Y - 90, TABLE_Y, k))
    if TURN - 0.2 <= t < 9.4:
        bill(c, lerp(205, 150, seg(t, TURN - 0.2, TURN + 0.3)), TABLE_Y)


def moths(c, x, y, t):
    if not (TURN + 0.25 <= t < 8.4): return
    k = t - (TURN + 0.25)
    for i in range(4):
        mx = x + 30 * math.sin(k * 3 + i * 1.7) + 8 * i
        my = y - 40 * k - 12 * i + 6 * math.sin(k * 9 + i)
        w = 6 * abs(math.sin(k * 18 + i))
        c.drawOval(skia.Rect.MakeXYWH(mx - w - 2, my - 3, w + 2, 6), P((200, 190, 170))); c.drawOval(skia.Rect.MakeXYWH(mx, my - 3, w + 2, 6), P((200, 190, 170)))
        c.drawCircle(mx, my, 1.6, P(INK))


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1500 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1500); c.scale(K, K); c.translate(-CAMX, -G)
    restaurant(c, t)
    lo = (1, -0.6)
    h = him(t)
    jh = figure(c, h["x"], h["y"], h["p"], s=S, facing=h["f"], body=H_BODY, rim=((210, 220, 255), 0.5), light=lo, mode="hip" if h["hip"] else "feet")
    je = figure(c, SX, SEAT, her(t), s=S, facing=-1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode="hip")
    table(c, t)
    if TURN <= t < 8.2:                                                    # his open wallet
        wx, wy = jh["hand_f"]
        c.drawRect(skia.Rect.MakeXYWH(wx - 10, wy - 8, 20, 12), P((110, 70, 40))); c.drawRect(skia.Rect.MakeXYWH(wx - 10, wy - 8, 20, 12), P(INK, stroke=1.5))
        moths(c, wx, wy - 8, t)
    if 8.2 <= t < 9.4:                                                     # phone on the card reader
        wx, wy = jh["hand_f"]
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(wx - 6, wy - 20, 12, 22), 3, 3), P((30, 30, 40)))
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "NEVER SPLITS THE BILL", GREY, size=26, a=na)
        chip(c, 780, 720, "PAYS HER SHARE", AMBER, size=26, a=na)
    vignette(c, 0.22)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"DINNER {dinner(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        paid_him = 64 if t >= 9.0 else 0
        chip(c, 250, 545, f"HE PAID ${paid_him}", GREY if t < TURN else (RED if t < 9.0 else AMBER), size=32)
        chip(c, 780, 545, f"SHE PAID ${she_paid(t)}", AMBER, size=32)
    if TURN <= t < 8.2:
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 7.9, 8.2)); pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25))
        chip(c, 470, 860, "YOUR TURN: $64", AMBER, size=36, a=a, pop=pop)
        if t > TURN + 0.3: chip(c, 470, 935, "WALLET: EMPTY", RED, size=34, a=a)
    if 9.0 <= t < 9.6:
        chip(c, 470, 860, "PAID $64", AMBER, size=40, a=seg(t, 9.0, 9.1) * (1 - seg(t, 9.4, 9.6)), pop=1 + 0.3 * (1 - seg(t, 9.0, 9.2)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700)
            bubble(c, bx_, 1020, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["thud", 0.05]]                                                  # bill folder lands (frame 0)
    ev += [["sfx", b + 0.3, "money-register", -16] for b in BILLS[1::3]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "whoosh-fast-medium", -10], ["sfx", TURN + 0.3, "shimmer-long-sparkle", -16], ["sfx", 9.0, "money-register", -8],
           ["thud", 12.2], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge47_SplitBill_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep47_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.6, 9.2, 10.4, 11.6, 12.2, 12.45])
