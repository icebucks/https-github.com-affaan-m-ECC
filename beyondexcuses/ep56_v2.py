"""Episode 56 v2 (TikTok: Part 53): "I'LL SAVE NEXT MONTH" vs SAVES NOW – promised by Part 52 ("the 'I'll save next month' guy").
Money topic, different from Part 23 (soda $1 vs jar → bike): payday, online orders vs an emergency fund, car breakdown.
Split screen: left his driveway (his car, delivery boxes pile up), right hers (her car, EMERGENCY FUND meter on the wall).
Retention-Standard v2.
Frame 0 (climax first): PAYDAY – he taps BUY and a box drops next to him (thud); she taps SAVE and her meter jumps +$50 (clink).
Time-lapse JAN → DEC: every payday he orders another box, she saves $50 (SAVED $0 vs EMERGENCY FUND $50 → $600).
TURN 6.4 s: both cars break down – REPAIR $500. She pays from her fund; his wallet is empty.
Second turn: "Start with $50. Today." – he taps SAVE, his own fund shows $50.
Loop: whip cut – JAN payday again … BUY / SAVE (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 53                     # TikTok part number (internal episode 56)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # JAN -> DEC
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
HOOK = "Same paycheck. Same year.\nWho has $500 when it counts?"
CTA = "Part 54 next:\nthe 'I'll call Mom back' guy"
END_TXT = "Pay yourself first."
TALK = [(1.0, "h", "I'll save next month."), (6.95, "h", "...$500?!"), (8.0, "s", "Start with $50. Today.")]
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]

PHONE = dict(stand(), lean=6, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)
TAP = dict(PHONE, elb_f=100, head=20)
EMPTY = dict(stand(), lean=4, head=10, arm_f=55, elb_f=30, arm_b=50, elb_b=30)        # empty wallet held out
SHOCK = dict(stand(), lean=-6, head=-8, arm_f=40, elb_f=60, arm_b=30, elb_b=60)
TALK_P = dict(stand(), arm_f=50, elb_f=45)


def month_i(t):
    if t < LAPSE0 or t >= LOOP0: return 0
    if t >= TURN: return 11
    return min(11, int(12 * seg(t, LAPSE0, LAPSE1)))


def payday_k(t):
    """0..1 pulse right after each payday (month change) – taps / drops"""
    if t < 0.4 or t >= 12.2: return 1 - seg(t, 0.0, 0.4) if t < 0.4 else 1.0
    if LAPSE0 <= t < LAPSE1:
        u = 12 * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 3)
    return 0.0


def fund(t):
    if t >= 12.2 or t < LAPSE0: return 50
    if t >= LOOP0: return 0
    if t >= TURN + 0.6: return 100
    return 50 * (month_i(t) + 1)


def his_fund(t): return 50 if 9.4 <= t < LOOP0 else 0


def boxes(t):
    if t >= 12.2 or t < 0.2: return 1
    if t < LAPSE0 or t >= LOOP0: return 1 if t < LOOP0 else 0
    return min(9, 1 + month_i(t)) if t < TURN else 9


def smoke(t): return TURN <= t < LOOP0


def him(t):
    if t < 0.4 or t >= 12.2: return mix(PHONE, TAP, payday_k(t))
    if t >= LOOP0: return mix(PHONE, TAP, seg(t, 11.95, 12.2))
    if t < TURN:
        p = mix(PHONE, TAP, payday_k(t)); p = dict(p); p["elb_f"] += 4 * math.sin(t * 9)
        return p
    if t < 7.4: return mix(PHONE, SHOCK, seg(t, TURN, 6.7))
    if t < 8.9: return mix(SHOCK, EMPTY, seg(t, 7.4, 7.7))                  # turns out his empty wallet
    if t < 9.4: return mix(EMPTY, TAP, seg(t, 8.9, 9.2))                    # taps SAVE
    return mix(TAP, PHONE, seg(t, 9.4, 9.8))


def her(t):
    """(pose, facing)"""
    if t < 0.4 or t >= 12.2: return mix(PHONE, TAP, payday_k(t)), 1
    if t >= LOOP0: return mix(PHONE, TAP, seg(t, 11.95, 12.2)), 1
    if t < TURN: return mix(PHONE, TAP, payday_k(t)), 1
    if t < 7.8: return mix(TAP, PHONE, seg(t, TURN + 0.3, TURN + 0.6)), 1      # pays the repair
    if t < 9.2:
        k = seg(t, 7.8, 8.05) * (1 - seg(t, 8.95, 9.2))
        return mix(PHONE, TALK_P, k), lerp(1, -1, k)
    return PHONE, 1


# ------------------------------------------------------------------ world
def car(c, x0, col, t, smoking, fixed_k=0.0, sc=1.6):
    c.save(); c.translate(x0, G); c.scale(sc, sc); c.translate(-x0, -G)
    w = 170
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 38, G - 92, x0 + 124, G - 54), 14, 14), P(col))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0 + 38, G - 92, x0 + 124, G - 54), 14, 14), P(INK, stroke=3))
    for a, b in ((x0 + 46, x0 + 78), (x0 + 84, x0 + 116)):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(a, G - 86, b, G - 60), 5, 5), P((190, 220, 240)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, G - 62, x0 + w, G - 24), 12, 12), P(col))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x0, G - 62, x0 + w, G - 24), 12, 12), P(INK, stroke=3))
    c.drawCircle(x0 + w - 6, G - 48, 5, P((255, 240, 170)))
    for wx in (x0 + 36, x0 + w - 36):
        c.drawCircle(wx, G - 18, 18, P((40, 40, 46))); c.drawCircle(wx, G - 18, 8, P((170, 176, 186)))
    if smoking:
        a = 1 - fixed_k
        for i in range(5):
            u = (t * 0.9 + i / 5) % 1
            c.drawCircle(x0 + w - 24 + 14 * math.sin(u * 5 + i), G - 64 - u * 120, 10 + 18 * u, P((120, 120, 126), 0.65 * a * (1 - u)))
    c.restore()


def meter(c, x, y, h, amount, a=1.0, top=600):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, 30, h), 8, 8), P((245, 245, 240), a))
    f = clamp(amount / top)
    if f > 0: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + 4, y + h - 4 - (h - 8) * f, x + 26, y + h - 4), 6, 6), P((90, 190, 110), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, 30, h), 8, 8), P(INK, a, stroke=2.5))
    text(c, f"${amount}", x + 15, y + h + 16, F_CAP, 14, INK, a)


def box_pile(c, n, x0, t):
    for i in range(n):
        x = x0 + (i % 3) * 22; y = G - (i // 3) * 18
        drop = 1.0
        if i == n - 1 and payday_k(t) > 0.6 and t < TURN: drop = 1 - (payday_k(t) - 0.6) / 0.4
        yy = y - 40 * (1 - drop)
        c.drawRect(skia.Rect.MakeLTRB(x - 10, yy - 17, x + 10, yy), P((200, 160, 110)))
        c.drawLine(x - 10, yy - 9, x + 10, yy - 9, P((170, 130, 80), stroke=2))
        c.drawRect(skia.Rect.MakeLTRB(x - 10, yy - 17, x + 10, yy), P(INK, stroke=1.5))


def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((205, 196, 180)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((128, 128, 132)))
    c.drawRect(skia.Rect.MakeLTRB(-60, G - 250, 168, G - 230), P((150, 110, 80)))                     # garage beam
    car(c, -150, (110, 130, 170), t, smoke(t))
    if his_fund(t) > 0: meter(c, -30, G - 365, 110, his_fund(t), seg(t, 9.4, 9.6), 600)
    c.save(); c.translate(118, G); c.scale(1.5, 1.5); c.translate(-118, -G); box_pile(c, boxes(t), 112, t); c.restore()
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((232, 222, 200)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((140, 140, 144)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 250, 437, G - 230), P((150, 110, 80)))
    car(c, 168, (210, 90, 80), t, smoke(t) and t < TURN + 1.2, seg(t, TURN + 0.6, TURN + 1.2))
    text(c, "EMERGENCY", 380, G - 390, F_CAP, 11, INK); text(c, "FUND", 380, G - 376, F_CAP, 11, INK)
    meter(c, 365, G - 365, 110, fund(t))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def phone_in(c, j, tap=0.0, col=(120, 180, 255)):
    x, y = j["hand_f"]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 6, y - 22, 12, 24), 3, 3), P((30, 30, 40)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 4, y - 20, 8, 19), 2, 2), P(col, 0.9))
    if tap > 0.3: c.drawCircle(x, y - 10, 8 + 10 * (1 - tap), P(WHITE, tap * 0.8, stroke=2))


def wallet(c, j, a):
    if a <= 0: return
    x, y = j["hand_f"]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 4, y - 22, 40, 28), 4, 4), P((110, 70, 40), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 4, y - 22, 40, 28), 4, 4), P(INK, a, stroke=2))
    text(c, "$0", x + 16, y - 2, F_CAP, 13, (255, 230, 150), a)
    for i in range(3):
        u = (t_glob * 1.2 + i / 3) % 1
        c.drawCircle(x + 26 + i * 4, y - 4 + u * 18, 1.5, P((120, 110, 100), a * (1 - u)))


t_glob = 0.0


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    global t_glob
    t_glob = t
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    jh = figure(c, HX, G, him(t), s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo)
    wa = seg(t, 7.4, 7.7) * (1 - seg(t, 8.8, 9.0)) if TURN <= t < LOOP0 else 0.0
    if wa > 0.3: wallet(c, jh, 1.0)
    else: phone_in(c, jh, payday_k(t) if (t < TURN or t >= LOOP0) else (seg(t, 9.0, 9.3) * (1 - seg(t, 9.4, 9.6))), (255, 150, 120))
    c.restore()
    sp, sf = her(t)
    je = figure(c, SX, G, sp, s=S, facing=sf, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    phone_in(c, je, payday_k(t) if (t < TURN or t >= LOOP0) else (seg(t, TURN, TURN + 0.3) * (1 - seg(t, TURN + 0.5, TURN + 0.7))), (120, 220, 140))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "SAVE NEXT MONTH", GREY, size=28, a=na)
        chip(c, 780, 720, "SAVES NOW", AMBER, size=28, a=na)
    vignette(c, 0.24)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 520, 640, "REPAIR BILL $500", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            lbl = ("PAYDAY · " if payday_k(t) > 0.3 else "") + MONTHS[month_i(t)] + ("  >>" if lapse > 0.5 else "")
            chip(c, 520, 640, lbl, AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        if t < TURN or t >= LOOP0:
            chip(c, 250, 545, "SAVED $0", GREY, size=30)
            chip(c, 780, 545, f"SAVED ${fund(t)}", AMBER, size=30)
        else:
            chip(c, 250, 545, "CAN'T PAY", RED, size=30, pop=pop)
            chip(c, 780, 545, "PAID ✓", AMBER, size=30, pop=pop)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15]]                                  # PAYDAY: BUY (thud) + SAVE (pop)
    ev += [["sfx", LAPSE0 + (i + 1) * (LAPSE1 - LAPSE0) / 12, "pop-small-in", -14] for i in range(11)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "tone-ding-high", -6], ["sfx", TURN + 0.6, "pop-medium-in", -8],
           ["sfx", 9.3, "pop-medium-in", -8], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.2, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge56_SaveNextMonth_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep56_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.2, 10.6, 11.7, 12.3, 12.45])
