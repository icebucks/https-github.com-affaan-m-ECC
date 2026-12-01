"""Episode 41 v2 (TikTok: Part 38): BORROWER vs LENDER – promised by Part 37 ("the sibling who 'borrows' money").
SHAREABLE topic (siblings/friends, episodes.md "Teilbar"). Retention-Standard v2. Amber = the one who keeps track and sets a boundary.
Frame 0 (climax first): KA-CHING – she slaps a $20 bill into his open hand.
Time-lapse WEEK 1 → WEEK 17: every Friday "Pay you back Friday!" – another $20 flies over (HE OWES $20 → $340); she writes each one in a notebook.
TURN 6.4 s: he walks in with a shopping bag: "NEW SNEAKERS $180". She: "My $340?" He: "I'm broke, sis."
Second turn: she opens the notebook – 17 lines, total $340 – and closes it: NO MORE LOANS.
Loop: he holds his hand out again (= frame 0 layout) … she holds up the notebook."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 38                     # TikTok part number (internal episode 41)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # WEEK 1 -> WEEK 17
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
COUNTER_Y = G - 120
HX, SX = 95, 290
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "\"Just 20 till Friday.\"\nHow much does he owe?"
CTA = "Part 39 next:\nthe gym bag that never leaves the car"
END_TXT = "A loan without a date is a gift."
TALK = [(1.0, "h", "Pay you back Friday!"), (6.9, "s", "My $340?"), (7.75, "h", "I'm broke, sis.")]
LOANS = [0.0] + [LAPSE0 + i * (LAPSE1 - LAPSE0) / 16 for i in range(16)]


def owes(t): return 20 * sum(1 for l in LOANS if t >= l + 0.25)
def week(t): return 1 + int(16 * seg(t, LAPSE0, LAPSE1))


HAND_OUT = dict(stand(), lean=6, head=4, arm_f=72, elb_f=18, arm_b=-4, elb_b=12)     # palm up, asking
GIVE = dict(stand(), lean=8, head=4, arm_f=75, elb_f=20, arm_b=6, elb_b=12)
WRITE = dict(stand(), lean=16, head=18, arm_f=50, elb_f=70, arm_b=40, elb_b=80)
NOTE_UP = dict(stand(), lean=-2, head=-6, arm_f=110, elb_f=40, arm_b=100, elb_b=45)


def him(t):
    if t < LAPSE1:
        p = HAND_OUT if any(l - 0.1 <= t < l + 0.35 for l in LOANS) else dict(stand(), lean=2, head=0, arm_f=20, elb_f=40, arm_b=6, elb_b=12)
        return dict(x=HX, p=p, f=1)
    if t < TURN:                                                           # walks out and back in with a shopping bag
        k = seg(t, LAPSE1, 5.6) - seg(t, 5.9, 6.3)
        return dict(x=HX - 160 * k, p=walk(t * 9), f=lerp(1, -1, seg(t, LAPSE1, LAPSE1 + 0.25)) if t < 5.75 else lerp(-1, 1, seg(t, 5.75, 6.0)))
    if t < 9.4: return dict(x=HX, p=dict(stand(), lean=-4, head=-6, arm_f=30, elb_f=60, arm_b=6, elb_b=12) if t < 7.9 else shrug(1.0), f=1)
    if t < 11.6: return dict(x=HX, p=dict(stand(), head=10, arm_f=10, elb_f=20, arm_b=6, elb_b=12), f=1)
    return dict(x=HX, p=HAND_OUT, f=1)


def her(t):
    if t < LAPSE1:
        if any(l - 0.1 <= t < l + 0.3 for l in LOANS): p = GIVE
        else: p = dict(WRITE); p["elb_f"] += 10 * math.sin(t * 20)
        return dict(x=SX, p=p, f=-1)
    if t < 8.9: return dict(x=SX, p=hands_on_hips() if t > TURN + 0.3 else dict(stand(), head=6), f=-1)
    if t < 9.9: return dict(x=SX, p=NOTE_UP, f=-1)                         # shows the notebook
    if t < 11.6: return dict(x=SX, p=arms_crossed(-6), f=-1)
    return dict(x=SX, p=NOTE_UP, f=-1)                                     # loop: holds the notebook up again


# ------------------------------------------------------------------ world
def kitchen(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((222, 232, 236)))
    for i in range(-6, 14): c.drawLine(i * 50, G - 300, i * 50, COUNTER_Y, P((200, 212, 216), stroke=2))
    for j in range(4): c.drawLine(-300, G - 300 + j * 45, 700, G - 300 + j * 45, P((200, 212, 216), stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(150, G - 470, 230, G - 340), P((170, 215, 245))); c.drawRect(skia.Rect.MakeLTRB(150, G - 470, 230, G - 340), P((120, 100, 80), stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(-80, G - 470, -10, G - 330), P((150, 110, 80)))      # door (he leaves/returns)
    c.drawRect(skia.Rect.MakeLTRB(-80, G - 470, -10, G - 330), P(INK, stroke=2))


def counter(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, COUNTER_Y, 700, G + 500), P((110, 120, 140)))
    c.drawRect(skia.Rect.MakeLTRB(-300, COUNTER_Y - 10, 700, COUNTER_Y + 4), P((235, 235, 240)))
    c.drawRect(skia.Rect.MakeLTRB(-300, COUNTER_Y - 10, 700, COUNTER_Y + 4), P(INK, stroke=2))


def bill(c, x, y, rot=0.0, a=1.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawRect(skia.Rect.MakeXYWH(-14, -7, 28, 14), P((150, 200, 130), a)); c.drawRect(skia.Rect.MakeXYWH(-14, -7, 28, 14), P((60, 110, 60), a, stroke=1.5))
    text(c, "$20", 0, 4, F_CAP, 9, (40, 80, 40), a)
    c.restore()


def notebook(c, x, y, open_=0.0):
    w = 30 + 30 * open_
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - 20, w, 40), P((255, 255, 250))); c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y - 20, w, 40), P((60, 90, 160), stroke=3))
    if open_ > 0.5:
        for i in range(8): c.drawLine(x - w / 2 + 4, y - 14 + i * 4, x + w / 2 - 4, y - 14 + i * 4, P((120, 120, 140), stroke=1))
        text(c, "$340", x, y + 16, F_CAP, 9, (200, 60, 60))


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1610 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1610); c.scale(K, K); c.translate(-CAMX, -G)
    kitchen(c, t)
    lo = (1, -0.6)
    e = her(t); je = figure(c, e["x"], G, e["p"], s=S, facing=e["f"], body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    h = him(t); jh = figure(c, h["x"], G, h["p"], s=S, facing=h["f"], body=H_BODY, rim=((210, 220, 255), 0.5), light=lo)
    if TURN - 0.3 <= t < 11.6:                                             # shopping bag
        bx, by = jh["hand_f"] if t < 7.9 else (HX + 40, COUNTER_Y - 30)
        c.drawRect(skia.Rect.MakeXYWH(bx - 16, by - 4, 32, 30), P((240, 90, 70))); c.drawRect(skia.Rect.MakeXYWH(bx - 16, by - 4, 32, 30), P(INK, stroke=2))
        text(c, "SNKRS", bx, by + 14, F_CAP, 8, (255, 255, 255))
    counter(c, t)
    for l in LOANS:                                                        # each $20 flies from her hand to his
        if l - 0.05 <= t < l + 0.3:
            k = seg(t, l - 0.05, l + 0.25)
            (ax, ay), (bx2, by2) = je["hand_f"], jh["hand_f"]
            bill(c, lerp(ax, bx2, k), lerp(ay, by2, k) - 30 * math.sin(math.pi * k), rot=200 * k)
    if t < LAPSE1 or (8.9 <= t < 9.9) or t >= 11.6:
        notebook(c, *je["hand_f"], open_=seg(t, 9.0, 9.2) if 8.9 <= t < 9.9 else 0)
    else:
        notebook(c, SX - 40, COUNTER_Y - 12)
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "BORROWER", GREY, size=28, a=na)
        chip(c, 780, 720, "LENDER", AMBER, size=28, a=na)
    vignette(c, 0.22)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        chip(c, 520, 640, f"WEEK {week(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        o = owes(t)
        chip(c, 250, 545, f"HE OWES ${o}", GREY if t < TURN else RED, size=32, pop=1 + 0.15 * any(l <= t < l + 0.3 for l in LOANS))
        chip(c, 780, 545, "PAID BACK $0", AMBER, size=32)
    if TURN <= t < 8.0:
        a = seg(t, TURN, TURN + 0.1) * (1 - seg(t, 7.7, 8.0))
        chip(c, 300, 860, "NEW SNEAKERS $180", RED, size=36, a=a, pop=1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)))
    if 9.05 <= t < 10.7:
        chip(c, 700, 860, "NO MORE LOANS.", AMBER, size=40, a=seg(t, 9.05, 9.15) * (1 - seg(t, 10.4, 10.7)), pop=1 + 0.3 * (1 - seg(t, 9.05, 9.25)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.1:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 0.9, ts + 1.1))
            hx_, hy_ = heads[who]
            bx_ = clamp(hx_ + 230 if who == "h" else hx_ - 230, 320, 700)
            bubble(c, bx_, 980, txt, a, "speech", tail=(hx_ + (40 if who == "h" else -40), hy_ - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "money-register", -8]]                             # KA-CHING (frame 0)
    ev += [["sfx", l + 0.2, "money-coin-drop", -16] for l in LOANS[1::3]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "data-countup-long", -14], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -8], ["sfx", 9.05, "pop-large-in", -8], ["thud", 9.8], ["sfx", 12.3, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge41_Borrower_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep41_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 5.6, 6.8, 7.4, 8.2, 9.0, 10.0, 11.0, 12.0, 12.45])
