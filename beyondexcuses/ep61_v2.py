"""Episode 61 v2 (TikTok: Part 58): "MY PASSPORT IS FINE" vs CHECKS IT NOW – promised by Part 57 ("the 'my passport is
fine' guy").  Travel topic (no earlier passport/flight episode – checked with grep).
Split screen: left his room, right hers – each with a suitcase on the floor and a wall calendar ("TRIP IN" countdown) above
head height.  Chips on y 545 (under hook line 2 / the CTA), nothing readable in the right TikTok button column (x >= 990).
Retention-Standard v2.
Frame 0 (climax first): he flips his passport shut without looking ("It's fine"); she opens hers and checks the date.
Time-lapse 90 DAYS -> 1 DAY: both suitcases fill up; she got a NEW passport in the first days (RENEWED ✓).
TURN 6.4 s: TRIP DAY – check-in.  His passport gets a red EXPIRED stamp, hers a green VALID stamp (passport insets).
He: "...it EXPIRED?!"  She: "Check it. Today."
Second turn: he grabs a pen and circles a date on his calendar: RENEW (motion instead of a still ending).
Loop: whip cut – 90 DAYS, passport flip again (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 58                     # TikTok part number (internal episode 61)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
DAYS = [90, 75, 60, 45, 30, 14, 7, 1]
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 52
SX = 240
HR = L["head"] * S * 1.3
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same trip.\nWho got stopped at the gate?"
CTA = "Part 59 next:\nthe 'I'll read it later' guy"
END_TXT = "Check it. Today."
TALK = [(1.0, "h", "My passport is fine."), (6.95, "h", "...it EXPIRED?!"), (8.0, "s", "Check it. Today.")]

HOLDP = dict(stand(), lean=2, head=10, arm_f=55, elb_f=95, arm_b=-6, elb_b=12)        # passport in front of the chest
PACK_A = dict(stand(), lean=14, head=16, arm_f=40, elb_f=20, arm_b=30, elb_b=20)      # bending to the suitcase
PACK_B = dict(stand(), lean=6, head=8, arm_f=20, elb_f=30, arm_b=10, elb_b=30)
SHOCK = dict(stand(), lean=-6, head=-8, arm_f=60, elb_f=95, arm_b=30, elb_b=60)
SHOW = dict(stand(), lean=-2, head=4, arm_f=95, elb_f=40, arm_b=-6, elb_b=12)         # holds passport up, proud
REACHP = dict(stand(), lean=-4, head=-14, arm_b=-6, elb_b=12)                          # front arm driven by reach (pen)


def nday(t):
    if t < LAPSE0 or t >= LOOP0: return 0
    if t >= LAPSE1: return len(DAYS) - 1
    return min(len(DAYS) - 1, int(len(DAYS) * seg(t, LAPSE0, LAPSE1)))


def days(t): return DAYS[nday(t)]


def tick(t):
    if t < 0.5: return 1 - seg(t, 0.0, 0.5)
    if t >= 12.0: return seg(t, 12.0, 12.4)
    if LAPSE0 <= t < LAPSE1:
        u = len(DAYS) * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 2.5)
    return 0.0


def fill(t):
    """suitcase fill 0..1"""
    if t < LAPSE0 or t >= LOOP0: return 0.1
    return 0.1 + 0.9 * nday(t) / (len(DAYS) - 1)


def pack(t):
    """0..1 packing swing during the time-lapse (starts/ends at 0 so poses never jump)"""
    if LAPSE0 <= t < LAPSE1 + 0.6:
        k = seg(t, LAPSE0, LAPSE0 + 0.3) * (1 - seg(t, LAPSE1 + 0.2, LAPSE1 + 0.6))
        return k * (0.5 - 0.5 * math.cos((t - LAPSE0) * 2 * math.pi / 0.75))
    return 0.0


def _hand(pose):
    surf = skia.Surface(8, 8); j = figure(surf.getCanvas(), 0, G, pose, s=S, facing=1)
    if getattr(lib, "FIG_LOG", None) is not None: lib.FIG_LOG.clear()
    return j["hand_f"]


SHOCK_H = _hand(SHOCK)
CAL_H = (84, G - 330)                  # his calendar top-left
CIRC_C = (CAL_H[0] + 32, CAL_H[1] + 46)


def pen_path(t):
    """world point of the pen tip: shock hand -> calendar -> circle -> back off"""
    s0 = (HX + SHOCK_H[0], SHOCK_H[1])
    if t < 9.1: k = seg(t, 8.8, 9.1); return (lerp(s0[0], CIRC_C[0] + 18, k), lerp(s0[1], CIRC_C[1], k))
    if t < 10.4:
        a = 2 * math.pi * seg(t, 9.1, 10.4)
        return (CIRC_C[0] + 18 * math.cos(a), CIRC_C[1] + 14 * math.sin(a))
    k = seg(t, 10.4, 10.8); return (lerp(CIRC_C[0] + 18, s0[0], k), lerp(CIRC_C[1], s0[1], k))


def him(t):
    """(pose, reach)"""
    if t < TURN or t >= LOOP0:
        p = pack(t)
        base = HOLDP if p == 0 else mix(HOLDP, mix(PACK_B, PACK_A, p), seg(t, LAPSE0, LAPSE0 + 0.3) * (1 - seg(t, LAPSE1 + 0.2, LAPSE1 + 0.6)))
        return base, None
    if t < 8.8:
        p = dict(mix(HOLDP, SHOCK, seg(t, TURN, TURN + 0.2)))
        k = seg(t, 6.9, 7.1) * (1 - seg(t, 8.5, 8.8))                 # disbelieving head shake + arm wobble
        p["head"] = p.get("head", 0) + 9 * k * math.sin(t * 14); p["arm_b"] = p["arm_b"] + 14 * k * math.sin(t * 7)
        p["lean"] = p["lean"] + 4 * k * math.sin(t * 7)
        return p, None
    if t < 10.8: return REACHP, {"f": pen_path(t)}
    return mix(REACHP, SHOCK, seg(t, 10.8, 11.0)), None


def her(t):
    if t < TURN or t >= LOOP0:
        p = pack(t)
        return HOLDP if p == 0 else mix(HOLDP, mix(PACK_B, PACK_A, p), seg(t, LAPSE0, LAPSE0 + 0.3) * (1 - seg(t, LAPSE1 + 0.2, LAPSE1 + 0.6)))
    return mix(HOLDP, SHOW, seg(t, TURN, TURN + 0.3) * (1 - seg(t, 11.3, LOOP0)))


# ------------------------------------------------------------------ world
def calendar(c, x, y, t, circ=0.0):
    w, h = 64, 72
    c.drawRect(skia.Rect.MakeXYWH(x + 3, y + 4, w, h), P((0, 0, 0), 0.18))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P((250, 248, 240)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, 18), P((60, 150, 120)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(INK, stroke=2.5))
    if TURN <= t < LOOP0:
        text(c, "TRIP", x + w / 2, y + 14, F_CAP, 12, WHITE); text(c, "TODAY", x + w / 2, y + 50, F_CAP, 15, INK)
    else:
        text(c, "TRIP IN", x + w / 2, y + 14, F_CAP, 11, WHITE)
        text(c, str(days(t)), x + w / 2, y + 46 - 6 * tick(t), F_CAP, 26, INK)
        text(c, "DAYS" if days(t) != 1 else "DAY", x + w / 2, y + 64, F_CAP, 10, INK)
    if circ > 0:
        p = skia.Path(); p.addArc(skia.Rect.MakeLTRB(x + 6, y + 24, x + w - 6, y + h + 2), -90, 360 * circ)
        c.drawPath(p, P((220, 50, 40), stroke=3.2))
        if circ >= 1: text(c, "RENEW!", x + w / 2, y - 8, F_CAP, 14, (220, 50, 40))


def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((205, 200, 192)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 24, SPLIT, G - 18), P((175, 150, 120)))
    circ = seg(t, 9.1, 10.4) if 9.1 <= t < LOOP0 else 0.0
    calendar(c, CAL_H[0], CAL_H[1], t, circ)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((232, 226, 210)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((165, 130, 100)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 24, SPLIT + 532, G - 18), P((190, 165, 130)))
    calendar(c, 262, G - 330, t)


CLOTH = [(90, 140, 210), (230, 120, 90), (240, 210, 90), (120, 190, 130), (200, 150, 220), (250, 250, 245)]


def suitcase(c, x, t, col, f):
    """open suitcase on the floor, clothes stack grows with f"""
    w, h = 74, 30
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, G - h, x + w, G), 5, 5), P(col))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x, G - h, x + w, G), 5, 5), P(INK, stroke=2.2))
    n = int(1 + 6 * f)
    for i in range(n):
        y0 = G - h + 4 - i * 6
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + 6 + (i % 2) * 3, y0 - 6, x + w - 6 - (i % 3) * 3, y0), 2, 2), P(CLOTH[i % len(CLOTH)]))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + 6 + (i % 2) * 3, y0 - 6, x + w - 6 - (i % 3) * 3, y0), 2, 2), P(INK, 0.6, stroke=1.2))
    # lid standing open behind
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + 2, G - h - 46, x + w - 2, G - h - 2), 5, 5), P(col, 0.9))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x + 2, G - h - 46, x + w - 2, G - h - 2), 5, 5), P(INK, stroke=2.2))
    c.drawRect(skia.Rect.MakeLTRB(x + w / 2 - 9, G - h - 52, x + w / 2 + 9, G - h - 46), P(INK))


def passport(c, j, col, a=1.0, flip=0.0, new=False):
    x, y = j["hand_f"]
    w = 15 * (1 - 0.6 * abs(math.sin(flip)))
    r = skia.Rect.MakeLTRB(x - w / 2, y - 20, x + w / 2, y + 1)
    c.drawRRect(skia.RRect.MakeRectXY(r, 2, 2), P(col, a)); c.drawRRect(skia.RRect.MakeRectXY(r, 2, 2), P(INK, a, stroke=1.4))
    c.drawCircle(x, y - 11, 3.2 * w / 15, P((235, 200, 100), a, stroke=1.2))
    if new:
        u = (NOW_T[0] * 1.3) % 1
        c.drawLine(x - w / 2 + 2 + u * (w - 4), y - 19, x - w / 2 + 2 + u * (w - 4) - 4, y, P(WHITE, 0.6 * a, stroke=2))


NOW_T = [0.0]


def inset(c, cx, cy, t0, t, ok):
    """screen-space close-up of the open passport with a stamp"""
    if t < t0: return
    u = seg(t, t0, t0 + 0.25); a = u * (1 - seg(t, 9.55, 9.8))
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(0.6 + 0.4 * back(clamp((t - t0) / 0.3)), 0.6 + 0.4 * back(clamp((t - t0) / 0.3)))
    W, H = 300, 190
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 8, -H / 2 + 10, W, H), 16, 16), P((0, 0, 0), 0.25 * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 16, 16), P((248, 244, 232), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 16, 16), P(INK, a, stroke=4))
    c.drawRect(skia.Rect.MakeXYWH(-W / 2 + 20, -H / 2 + 24, 70, 86), P((200, 205, 215), a))
    for i in range(4): c.drawRect(skia.Rect.MakeXYWH(-W / 2 + 104, -H / 2 + 30 + i * 22, 150 - i * 20, 9), P((180, 180, 190), a))
    text(c, "PASSPORT", 0, H / 2 - 22, F_CAP, 20, (120, 120, 130), a)
    k = back(clamp((t - t0 - 0.2) / 0.25))
    if k > 0:
        col = (60, 170, 90) if ok else (220, 50, 40)
        c.save(); c.rotate(-12); c.scale(2.2 - 1.2 * k, 2.2 - 1.2 * k)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-120, -36, 120, 36), 10, 10), P(col, a * 0.95, stroke=7))
        text(c, "VALID ✓" if ok else "EXPIRED", 0, 18, F_CAP, 48, col, a * 0.95)
        c.restore()
    c.restore()


def back(x):
    x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    NOW_T[0] = t
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    suitcase(c, HX + 26, t, (60, 70, 96), fill(t))
    hp, hr = him(t)
    jh = figure(c, HX, G, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, reach=hr)
    if 8.8 <= t < 10.9:                                          # red pen
        x, y = jh["hand_f"]; c.drawLine(x, y, x - 4, y + 12, P((220, 50, 40), stroke=3.5))
    else:
        flip = (math.pi * seg(t, 0.15, 0.7)) if t < 1.0 else (math.pi * seg(t, 12.05, 12.45) if t >= 12.0 else 0.0)
        passport(c, jh, (150, 40, 50), 1.0 if pack(t) < 0.3 else 0.0, flip)
    c.restore()
    suitcase(c, SX + 30, t, (210, 120, 70), fill(t))
    jp = her(t)
    je = figure(c, SX, G, jp, s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    passport(c, je, (40, 60, 120), 1.0 if pack(t) < 0.3 else 0.0, 0.0, new=t >= 1.3 and not (t >= LOOP0))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 225, 225), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "MY PASSPORT IS FINE", GREY, size=28, a=na)
        chip(c, 780, 1290, "CHECKS IT NOW", AMBER, size=28, a=na)
    vignette(c, 0.24)
    inset(c, 270, 780, TURN, t, False)
    inset(c, 735, 780, TURN + 0.15, t, True)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 540, 1190, "TRIP DAY · CHECK-IN", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            d_ = days(t)
            chip(c, 540, 1190, f"{d_} DAY{'S' if d_ != 1 else ''} TO GO" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0:
        chip(c, 250, 545, "NEVER CHECKED", GREY, size=30)
        chip(c, 780, 545, "CHECKING DATE…" if (t < 1.3 or t >= LOOP0) else "RENEWED ✓", AMBER, size=30)
    elif t < 8.8:
        chip(c, 250, 545, "EXPIRED · NO FLIGHT", RED, size=30, pop=pop)
        chip(c, 780, 545, "BOARDING ✓", AMBER, size=30, pop=pop)
    else:
        chip(c, 250, 545, "RENEWAL: CIRCLED ✓" if t >= 10.4 else "NEXT TIME...", AMBER if t >= 10.4 else GREY, size=30, a=ca,
             pop=1 + 0.25 * (1 - seg(t, 10.4, 10.65)) * (10.4 <= t < 10.65))
        chip(c, 780, 545, "BOARDING ✓", AMBER, size=30, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15]]
    ev += [["sfx", LAPSE0 + (i + 1) * (LAPSE1 - LAPSE0) / len(DAYS), "pop-small-in", -14] for i in range(len(DAYS) - 1)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.2, "boom-hit-medium", -10], ["sfx", TURN + 0.35, "tone-ding-high", -12],
           ["sfx", 9.1, "pop-small-in", -10], ["sfx", 10.4, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8],
           ["sfx", 12.0, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge61_PassportFine_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep61_v2",
         [0.0, 0.4, 1.3, 3.0, 4.6, 6.0, 6.55, 6.9, 8.0, 9.0, 9.8, 10.6, 11.7, 12.3])
