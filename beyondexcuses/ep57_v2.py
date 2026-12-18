"""Episode 57 v2 (TikTok: Part 54): "I'LL CALL MOM BACK" vs CALLS NOW – promised by Part 53 ("the 'I'll call Mom back' guy").
Family topic, different from Part 32 (UNREAD texts 1 -> 99, friends book a trip): phone calls from Mom over three weeks,
wall calendars, Mom's birthday.
Split screen: left his living room (calendar on the wall), right hers (calendar, small side table).
Retention-Standard v2.
Frame 0 (climax first): the phone rings "MOM" on both sides – he swipes DECLINE (red flash), she picks up a video call (hearts).
Time-lapse DAY 1 -> DAY 21: Mom calls again and again; he declines every time (NO CALL · 21 DAYS), she picks up (TALKED TODAY ✓).
TURN 6.4 s: both calendars show MOM'S B-DAY. She sings into a video call with a cake; he: "...it's her BIRTHDAY?!"
Second turn: "Call her. Right now." – he calls, his phone turns green, hearts.
Loop: whip cut – DAY 1, the phone rings again (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 54                     # TikTok part number (internal episode 57)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # DAY 1 -> DAY 21
N_RINGS = 7
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 52
SX = 262
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Mom called for 3 weeks.\nWho actually picked up?"
CTA = "Part 55 next:\nthe 'I'll fix it later' guy"
END_TXT = "Call her back. Today."
TALK = [(1.0, "h", "I'll call her back later."), (6.95, "h", "...it's her BIRTHDAY?!"), (8.0, "s", "Call her. Right now.")]

PHONE = dict(stand(), lean=6, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)
TAP = dict(PHONE, elb_f=100, head=20)
VIDEO = dict(stand(), lean=2, head=4, arm_f=88, elb_f=70, arm_b=20, elb_b=40)        # phone held up for a video call
SHOCK = dict(stand(), lean=-6, head=-8, arm_f=40, elb_f=60, arm_b=30, elb_b=60)
TALK_P = dict(stand(), arm_f=50, elb_f=45)


def day(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    if t >= TURN: return 21
    return 1 + min(20, int(21 * seg(t, LAPSE0, LAPSE1)))


def ring_k(t):
    """0..1 pulse right after Mom calls – taps / swipes"""
    if t < 0.4: return 1 - seg(t, 0.0, 0.4)
    if t >= 12.2: return 1.0
    if LAPSE0 <= t < LAPSE1:
        u = N_RINGS * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 3)
    return 0.0


def ringing(t):
    """phone rings (vibration arcs) shortly before each pickup/decline"""
    if t >= LOOP0 + 0.15 or t < 0.3: return True
    if LAPSE0 <= t < LAPSE1:
        u = N_RINGS * seg(t, LAPSE0, LAPSE1); return (u - int(u)) > 0.7
    return False


def bday(t): return TURN <= t < LOOP0


def him(t):
    if t < 0.4 or t >= 12.2: return mix(PHONE, TAP, ring_k(t))
    if t >= LOOP0: return mix(PHONE, TAP, seg(t, 11.95, 12.2))
    if t < TURN:
        p = dict(mix(PHONE, TAP, ring_k(t))); p["elb_f"] += 4 * math.sin(t * 9)
        return p
    if t < 7.4: return mix(PHONE, SHOCK, seg(t, TURN, 6.7))
    if t < 8.9: return mix(SHOCK, PHONE, seg(t, 7.4, 7.7))
    if t < 9.4: return mix(PHONE, TAP, seg(t, 8.9, 9.2))                    # calls Mom
    return mix(TAP, VIDEO, seg(t, 9.4, 9.8))


def her(t):
    """(pose, facing)"""
    if t < 0.4: return mix(VIDEO, TAP, ring_k(t)), 1
    if t >= 12.2: return mix(PHONE, TAP, ring_k(t)), 1
    if t >= LOOP0: return mix(PHONE, TAP, seg(t, 11.95, 12.2)), 1
    if t < TURN:
        k = ring_k(t)
        return mix(VIDEO, TAP, k) if t >= LAPSE0 or t >= 0.4 else mix(PHONE, TAP, k), 1
    if t < 7.8: return VIDEO, 1                                             # sings into the birthday video call
    if t < 9.2:
        k = seg(t, 7.8, 8.05) * (1 - seg(t, 8.95, 9.2))
        return mix(VIDEO, TALK_P, k), lerp(1, -1, k)
    return VIDEO, 1


# ------------------------------------------------------------------ world
def heart(c, x, y, r, col, a):
    if a <= 0: return
    p = skia.Path(); p.moveTo(x, y + r * 0.9)
    p.cubicTo(x - r * 1.6, y - r * 0.2, x - r * 0.7, y - r * 1.3, x, y - r * 0.45)
    p.cubicTo(x + r * 0.7, y - r * 1.3, x + r * 1.6, y - r * 0.2, x, y + r * 0.9)
    c.drawPath(p, P(col, a))


def calendar(c, x, y, t):
    w, h = 64, 72
    c.drawRect(skia.Rect.MakeXYWH(x + 3, y + 4, w, h), P((0, 0, 0), 0.18))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P((250, 248, 240)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, 18), P((215, 80, 70)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(INK, stroke=2.5))
    text(c, "DEC", x + w / 2, y + 14, F_CAP, 12, WHITE)
    flip = ring_k(t) if LAPSE0 <= t < LAPSE1 else 0.0
    text(c, str(day(t)), x + w / 2, y + 52 - 6 * flip, F_CAP, 30, INK)
    if bday(t):
        k = seg(t, TURN, TURN + 0.3)
        c.drawCircle(x + w / 2, y + 42, 26 * (0.6 + 0.4 * k), P(RED, k, stroke=3.5))
        text(c, "MOM'S B-DAY", x + w / 2, y + h + 14, F_CAP, 11, (200, 50, 40), k)


def cake(c, x, t, a):
    if a <= 0: return
    c.drawRect(skia.Rect.MakeLTRB(x - 34, G - 62, x + 34, G - 54), P((150, 110, 80), a))           # side table
    c.drawLine(x - 26, G - 54, x - 26, G, P((120, 85, 60), a, stroke=4)); c.drawLine(x + 26, G - 54, x + 26, G, P((120, 85, 60), a, stroke=4))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 24, G - 92, x + 24, G - 62), 5, 5), P((250, 236, 240), a))
    c.drawRect(skia.Rect.MakeLTRB(x - 24, G - 80, x + 24, G - 74), P((235, 120, 150), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 24, G - 92, x + 24, G - 62), 5, 5), P(INK, a, stroke=2))
    for i in range(3):
        cx = x - 12 + i * 12
        c.drawLine(cx, G - 92, cx, G - 104, P((120, 170, 240), a, stroke=3))
        fl = 1 + 0.25 * math.sin(t * 22 + i * 2)
        c.drawOval(skia.Rect.MakeLTRB(cx - 3, G - 104 - 9 * fl, cx + 3, G - 104), P((255, 200, 80), a))


def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((205, 196, 180)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 24, SPLIT, G - 18), P((175, 150, 120)))                   # skirting board
    calendar(c, 92, G - 382, t)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((232, 222, 200)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((165, 130, 100)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 24, 700, G - 18), P((190, 165, 130)))
    calendar(c, 350, G - 382, t)
    cake(c, 392, t, seg(t, TURN, TURN + 0.25) if bday(t) else 0.0)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def phone_in(c, j, t, state, tap=0.0, rng=False):
    """state: 'ring' | 'decline' | 'call' | 'idle'"""
    x, y = j["hand_f"]
    if rng: x += 1.5 * math.sin(t * 90)
    col = {"ring": (240, 240, 250), "decline": (255, 90, 80), "call": (90, 210, 120), "idle": (120, 160, 220)}[state]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 6, y - 22, 12, 24), 3, 3), P((30, 30, 40)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 4, y - 20, 8, 19), 2, 2), P(col, 0.95))
    if rng:
        for i in (1, 2):
            r = 8 + i * 6 + 2 * math.sin(t * 30)
            c.drawArc(skia.Rect.MakeLTRB(x - r, y - 10 - r, x + r, y - 10 + r), -60, 120, False, P(INK, 0.7, stroke=2))
            c.drawArc(skia.Rect.MakeLTRB(x - r, y - 10 - r, x + r, y - 10 + r), 120, 120, False, P(INK, 0.7, stroke=2))
    if tap > 0.3: c.drawCircle(x, y - 10, 8 + 10 * (1 - tap), P(WHITE, tap * 0.8, stroke=2))


def hearts(c, j, t, a, seed=0):
    if a <= 0: return
    x, y = j["hand_f"]
    for i in range(3):
        u = (t * 0.8 + i / 3 + seed) % 1
        heart(c, x + 8 * math.sin(u * 6 + i * 2), y - 26 - u * 60, 5 + 3 * u, (240, 90, 120), a * (1 - u))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    rng = ringing(t)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    jh = figure(c, HX, G, him(t), s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo)
    if t < TURN or t >= LOOP0:
        st = "decline" if ring_k(t) > 0.3 else ("ring" if rng else "idle")
        phone_in(c, jh, t, st, ring_k(t), rng and ring_k(t) <= 0.3)
    else:
        calling = t >= 9.0
        phone_in(c, jh, t, "call" if calling else "idle", seg(t, 9.0, 9.3) * (1 - seg(t, 9.4, 9.6)))
        hearts(c, jh, t, seg(t, 9.6, 9.9) * (1 - seg(t, 11.3, 11.6)), 0.4)
    c.restore()
    sp, sf = her(t)
    je = figure(c, SX, G, sp, s=S, facing=sf, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    if t < TURN or t >= LOOP0:
        st = "call" if (ring_k(t) > 0.3 or (0.4 <= t < LOOP0 and not rng)) else "ring"
        if t >= LOOP0 and ring_k(t) <= 0.3: st = "ring"
        phone_in(c, je, t, st, ring_k(t), rng and ring_k(t) <= 0.3)
        hearts(c, je, t, 1.0 if (0.3 < t < LOOP0 and not rng) else 0.0)
    else:
        phone_in(c, je, t, "call")
        hearts(c, je, t, 1.0)
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "CALL BACK LATER", GREY, size=28, a=na)
        chip(c, 780, 1290, "CALLS NOW", AMBER, size=28, a=na)
    vignette(c, 0.24)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 540, 1190, "DAY 21 · MOM'S BIRTHDAY", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            lbl = ("MOM CALLING · " if (rng or ring_k(t) > 0.3) else "") + f"DAY {day(t)}" + ("  >>" if lapse > 0.5 else "")
            chip(c, 540, 1190, lbl, AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        if t < TURN or t >= LOOP0:
            chip(c, 250, 545, f"NO CALL · {day(t)} DAYS" if day(t) > 1 else "DECLINED", GREY, size=30)
            chip(c, 780, 545, "TALKED TODAY ✓", AMBER, size=30)
        else:
            chip(c, 250, 545, "FORGOT", RED, size=30, pop=pop)
            chip(c, 780, 545, "B-DAY CALL ✓", AMBER, size=30, pop=pop)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15]]                                  # DECLINE (thud) + pick up (pop)
    ev += [["sfx", LAPSE0 + (i + 1) * (LAPSE1 - LAPSE0) / N_RINGS, "pop-small-in", -14] for i in range(N_RINGS - 1)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "tone-ding-high", -6], ["sfx", TURN + 0.3, "shimmer-medium-bright", -12],
           ["sfx", 9.1, "pop-medium-in", -8], ["sfx", 9.6, "shimmer-medium-bright", -14], ["sfx", LOOP0, "whoosh-medium-soft", -8],
           ["sfx", 12.2, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge57_CallMomBack_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep57_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.2, 10.6, 11.7, 12.3, 12.45])
