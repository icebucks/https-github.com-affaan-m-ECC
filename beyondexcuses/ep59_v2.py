"""Episode 59 v2 (TikTok: Part 56): "IT'S JUST A TOOTHACHE" vs GOES TO THE DENTIST – promised by Part 55 ("the 'it's just a
toothache' guy").  Health topic (no earlier dentist/tooth episode – checked with grep).
Split screen: left his room, right hers (wall calendar above head height, chips on y 430).
Retention-Standard v2.
Frame 0 (climax first): he holds his throbbing cheek and swallows a painkiller; she books the dentist on the phone (BOOKED ✓).
Time-lapse WEEK 1 -> WEEK 5: his painkiller count climbs, the pain bolts and the swollen cheek grow; she had a quick filling in
week 1 and eats ice cream with no pain.
TURN 6.4 s: emergency – his cheek balloons, head bandage, ROOT CANAL. He: "...it's a ROOT CANAL?!"
Second turn: "Book it. Today." – he calls the dentist (phone turns green).
Loop: whip cut – WEEK 1, he grabs his cheek again (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 56                     # TikTok part number (internal episode 59)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # WEEK 1 -> WEEK 5
N_WEEKS = 5
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 52
SX = 262
HR = L["head"] * S * 1.3
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same toothache.\nWho got the root canal?"
CTA = "Part 57 next:\nthe 'I'll back it up later' guy"
END_TXT = "Book it. Today."
TALK = [(1.0, "h", "It's just a toothache."), (6.95, "h", "...a ROOT CANAL?!"), (8.0, "s", "Book it. Today.")]

PHONE = dict(stand(), lean=6, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)
CALL = dict(stand(), lean=2, head=4, arm_f=88, elb_f=150, arm_b=10, elb_b=20)          # phone at the ear
CHEEK = dict(stand(), lean=4, head=10, arm_b=12, elb_b=24)                             # hand on the cheek (reach)
SHOCK = dict(stand(), lean=-6, head=-8, arm_b=30, elb_b=60)
TALK_P = dict(stand(), arm_f=50, elb_f=45)
EAT = dict(stand(), arm_b=-4, elb_b=14)


def week(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    if t >= TURN: return 5
    return 1 + min(4, int(N_WEEKS * seg(t, LAPSE0, LAPSE1)))


def tick(t):
    """pulse right after each new week (pill + wince); also frame 0 and the loop"""
    if t < 0.5: return 1 - seg(t, 0.0, 0.5)
    if t >= 12.0: return seg(t, 12.0, 12.4)
    if LAPSE0 <= t < LAPSE1:
        u = N_WEEKS * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 2.5)
    return 0.0


def pills(t): return 2 if (t < LAPSE0 or t >= LOOP0) else 2 + 6 * (week(t) - 1)


def pain(t):
    """0..1 size of pain bolts / swelling"""
    if t < LAPSE0 or t >= LOOP0: return 0.25
    if t >= TURN: return 1.0 if t < 9.6 else 1.0
    return 0.25 + 0.55 * (week(t) - 1) / 4


def swell(t):
    if t < LAPSE0 or t >= LOOP0: return 0.0
    if t >= TURN: return 0.6 + 0.4 * seg(t, TURN, TURN + 0.25)
    return 0.45 * (week(t) - 1) / 4


def _head(pose):
    surf = skia.Surface(8, 8); j = figure(surf.getCanvas(), 0, G, pose, s=S, facing=1)
    if getattr(lib, "FIG_LOG", None) is not None: lib.FIG_LOG.clear()
    return j["head"], j["hand_f"]


HEAD_C, _ = _head(CHEEK)
HEAD_S, _ = _head(SHOCK)
_, CALL_H = _head(CALL)
HEAD_E, EAT_H = _head(EAT)


def bite(t):
    """0..1 ice cream to the mouth (she takes bites) – starts and ends at 0 so the reach never jumps"""
    for a, b in ((1.5, 6.5), (9.4, 11.4)):
        if a <= t < b: return 0.5 - 0.5 * math.cos(2 * math.pi * (t - a) / 1.0)
    return 0.0


def his_reach(t, hx):
    """hand on the cheek (most of the time) -> phone at the ear for the call"""
    if 8.9 <= t < LOOP0: return None
    hc = HEAD_S if TURN <= t < 8.9 else HEAD_C
    return {"f": (hx + hc[0] + HR * 0.55, hc[1] + HR * 0.45)}


def him(t):
    if TURN <= t < 8.9: return mix(CHEEK, SHOCK, seg(t, TURN, TURN + 0.2))
    if 8.9 <= t < LOOP0: return mix(SHOCK, CALL, seg(t, 8.9, 9.25))
    return CHEEK


def her(t):
    """(pose, facing)"""
    if t < 1.2 or t >= 12.0: return CALL, 1
    if 7.8 < t < 9.2:
        k = seg(t, 7.8, 8.05) * (1 - seg(t, 8.95, 9.2)); return mix(EAT, TALK_P, k), lerp(1, -1, k)
    return mix(CALL, EAT, seg(t, 1.2, 1.5)), 1


# ------------------------------------------------------------------ world
def calendar(c, x, y, t, mark):
    w, h = 64, 72
    c.drawRect(skia.Rect.MakeXYWH(x + 3, y + 4, w, h), P((0, 0, 0), 0.18))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P((250, 248, 240)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, 18), P((215, 80, 70)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(INK, stroke=2.5))
    text(c, "WEEK", x + w / 2, y + 14, F_CAP, 12, WHITE)
    text(c, str(week(t)), x + w / 2, y + 52 - 6 * tick(t), F_CAP, 30, INK)
    if mark:   # 20.12.: two short lines, kept left of the TikTok button column (screen x < 990)
        text(c, "DENTIST", x + w / 2, y + h + 16, F_CAP, 12, (40, 140, 70))
        text(c, "DONE", x + w / 2, y + h + 31, F_CAP, 12, (40, 140, 70))


def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((205, 200, 192)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 24, SPLIT, G - 18), P((175, 150, 120)))
    calendar(c, 96, G - 368, t, False)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((232, 226, 210)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((165, 130, 100)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 24, 700, G - 18), P((190, 165, 130)))
    calendar(c, 300, G - 368, t, 1.3 <= t < LOOP0)


def bolt(c, x, y, s, a):
    p = skia.Path(); p.moveTo(x, y); p.lineTo(x + 6 * s, y + 7 * s); p.lineTo(x + 2 * s, y + 9 * s); p.lineTo(x + 9 * s, y + 18 * s)
    c.drawPath(p, P((230, 50, 40), a, stroke=3.2 * max(0.6, s / 1.6)))


def face_fx(c, j, t, body, sw, pn, band):
    hx, hy = j["head"]
    if sw > 0:
        cx, cy = hx + HR * 0.55, hy + HR * 0.38; rx, ry = HR * (0.28 + 0.38 * sw), HR * (0.24 + 0.34 * sw)
        r = skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)
        col = (min(255, body[0] + 20), max(0, body[1] - 40), max(0, body[2] - 50))
        c.drawOval(r, P(col)); c.drawOval(r, P(INK, stroke=2.4))
    if band > 0:
        c.drawOval(skia.Rect.MakeLTRB(hx - HR * 0.55, hy - HR * 1.12, hx + HR * 0.55, hy + HR * 1.12), P(WHITE, band, stroke=7))
        c.drawOval(skia.Rect.MakeLTRB(hx - HR * 0.55, hy - HR * 1.12, hx + HR * 0.55, hy + HR * 1.12), P(INK, band * 0.5, stroke=1.2))
        for d in (-1, 1): c.drawOval(skia.Rect.MakeXYWH(hx + d * 9 - 6, hy - HR * 1.32, 12, 9), P(WHITE, band)); c.drawOval(skia.Rect.MakeXYWH(hx + d * 9 - 6, hy - HR * 1.32, 12, 9), P(INK, band, stroke=1.5))
    if pn > 0:
        pulse = 0.85 + 0.25 * abs(math.sin(t * 7))
        s = (1.0 + 1.4 * pn) * pulse
        for k, (dx, dy) in enumerate(((1.15, 0.0), (1.3, 0.55), (0.95, -0.45))):
            if k < 1 + int(pn * 2.2): bolt(c, hx + HR * dx, hy + HR * dy - 6, s, 0.9)


def pill(c, j, t, a):
    if a <= 0: return
    hx, hy = j["head"]
    x, y = hx + HR * 0.75, hy + HR * 0.55 - 14 * a
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 7, y - 3.5, 14, 7), 3.5, 3.5), P(WHITE, a)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 7, y - 3.5, 14, 7), 3.5, 3.5), P(INK, a, stroke=1.5))
    c.drawRect(skia.Rect.MakeXYWH(x, y - 3, 7, 6), P((230, 90, 90), a))


def phone_in(c, j, col, a=1.0):
    if a <= 0: return
    x, y = j["hand_f"]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 6, y - 22, 12, 24), 3, 3), P((30, 30, 40), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 4, y - 20, 8, 19), 2, 2), P(col, 0.95 * a))


def icecream(c, j, t, a):
    if a <= 0: return
    x, y = j["hand_f"]
    p = skia.Path(); p.moveTo(x - 7, y - 6); p.lineTo(x + 7, y - 6); p.lineTo(x, y + 12); p.close()
    c.drawPath(p, P((225, 175, 110), a)); c.drawPath(p, P(INK, a, stroke=1.6))
    c.drawCircle(x, y - 11, 8, P((250, 200, 220), a)); c.drawCircle(x, y - 11, 8, P(INK, a, stroke=1.6))
    c.drawCircle(x + 3, y - 19, 6, P((250, 240, 225), a)); c.drawCircle(x + 3, y - 19, 6, P(INK, a, stroke=1.6))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    jh = figure(c, HX, G, him(t), s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, reach=his_reach(t, HX))
    band = seg(t, TURN, TURN + 0.2) if TURN <= t < LOOP0 else 0.0
    face_fx(c, jh, t, H_BODY, swell(t), pain(t) * (1 if t < 9.6 or t >= LOOP0 else 0.6), band)
    pill(c, jh, t, tick(t) if (t < TURN or t >= LOOP0) else 0.0)
    if 8.9 <= t < LOOP0:
        phone_in(c, jh, (90, 210, 120), seg(t, 8.9, 9.1))
        if t > 9.3:
            x, y = jh["hand_f"]
            for i in range(3):
                u = ((t - 9.3) * 1.2 + i / 3) % 1
                r = 10 + 34 * u
                c.drawArc(skia.Rect.MakeLTRB(x - r, y - 10 - r, x + r, y - 10 + r), -50, 100, False, P((90, 210, 120), 0.9 * (1 - u), stroke=3))
    c.restore()
    sp, sf = her(t)
    k = bite(t)
    rch = {"f": (SX + lerp(EAT_H[0], HEAD_E[0] + HR * 0.75, k), lerp(EAT_H[1], HEAD_E[1] + HR * 0.75, k))} if k > 0 else None
    je = figure(c, SX, G, sp, s=S, facing=sf, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, reach=rch)
    if t < 1.3 or t >= 12.0: phone_in(c, je, (90, 210, 120))
    else: icecream(c, je, t, seg(t, 1.3, 1.5))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 230, 230), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "JUST A TOOTHACHE", GREY, size=28, a=na)
        chip(c, 780, 1290, "GOES TO THE DENTIST", AMBER, size=28, a=na)
    vignette(c, 0.24)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 540, 1190, "WEEK 5 · EMERGENCY", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            chip(c, 540, 1190, f"WEEK {week(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        if t < TURN or t >= LOOP0:
            chip(c, 250, 545, f"PAINKILLERS · {pills(t)}", GREY, size=30)
            chip(c, 780, 545, "BOOKED ✓" if t < 1.3 or t >= LOOP0 else "QUICK FILLING ✓", AMBER, size=30)
        else:
            chip(c, 250, 545, "ROOT CANAL", RED, size=30, pop=pop)
            chip(c, 780, 545, "NO PAIN ✓", AMBER, size=30, pop=pop)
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
    ev += [["sfx", LAPSE0 + (i + 1) * (LAPSE1 - LAPSE0) / N_WEEKS, "pop-small-in", -14] for i in range(N_WEEKS - 1)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.3, "shimmer-medium-bright", -14],
           ["sfx", 9.0, "pop-medium-in", -8], ["sfx", 9.4, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8],
           ["sfx", 12.0, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge59_Toothache_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep59_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.55, 6.9, 7.6, 8.4, 9.2, 10.6, 11.7, 12.3, 12.45])
