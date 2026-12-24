"""Episode 63 v2 (TikTok: Part 60): "I DON'T NEED SUNSCREEN" vs PUTS IT ON – promised by Part 59 ("the 'I don't need
sunscreen' guy").  Summer/beach topic (no earlier sunscreen episode – checked with grep).
Split screen: same beach, same sun on both sides (big sun top centre), each on a towel.  Sign "HOUR 1 → 4" on a post.
Frame 0 (climax first): he waves the bottle away ("SUNSCREEN? → NAH"), she squeezes SPF 50 on her arm.
Time-lapse HOUR 1 -> 4: sun moves, his skin slowly turns pink, she reapplies every hour (white squirt + "REAPPLIED ✓").
TURN 6.4 s: EVENING – he is lobster red with a white sunglasses mark, heat waves, "OUCH" (burn meter).  She: normal skin.
He: "...why does it BURN?!"  She: "Put it on. Today."
Second turn: he grabs the bottle and rubs it on (SPF 50: ON ✓) – motion instead of a still ending.
Loop: whip cut to HOUR 1 (= frame 0).  Chips on y 545, nothing readable right of screen x ~900."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 60                     # TikTok part number (internal episode 63)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
HOURS = 4
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 60
SX = 250
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
BURN = (236, 96, 78)
HOOK = "Same beach. Same sun.\nWho can't sit down?"
CTA = "Part 61 next:\nthe 'smoke alarm's fine' guy"
END_TXT = "Put it on. Today."
TALK = [(1.0, "h", "I don't need sunscreen."), (6.95, "h", "...why does it BURN?!"), (8.0, "s", "Put it on. Today.")]

RELAX = dict(stand(), lean=-4, head=-6, arm_f=40, elb_f=100, arm_b=-10, elb_b=20)     # drink in front hand
WAVE = dict(stand(), lean=-2, head=-4, arm_f=70, elb_f=40, arm_b=-10, elb_b=20)       # "nah" wave
APPLY = dict(stand(), lean=6, head=14, arm_f=50, elb_f=95, arm_b=40, elb_b=70)        # bottle over the other arm
STIFF = dict(stand(), lean=0, head=-2, arm_f=24, elb_f=6, arm_b=-24, elb_b=6)         # burnt: arms away from body
RUB = dict(stand(), lean=8, head=16, arm_f=55, elb_f=100, arm_b=35, elb_b=75)


def hour(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    if t >= LAPSE1: return HOURS
    return 1 + min(HOURS - 1, int(HOURS * seg(t, LAPSE0, LAPSE1)))


def tick(t):
    if t < 0.6: return 1 - seg(t, 0.0, 0.6)
    if t >= 12.0: return seg(t, 12.0, 12.4)
    if LAPSE0 <= t < LAPSE1:
        u = HOURS * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 2.0)
    return 0.0


def burn(t):
    """0..1 how red he is"""
    if t >= LOOP0: return 0.0
    if t < LAPSE0: return 0.0
    if t < TURN: return 0.3 * seg(t, LAPSE0, LAPSE1)
    return 0.3 + 0.7 * seg(t, TURN, TURN + 0.35)


def sun_pos(t):
    u = seg(t, LAPSE0, LAPSE1) if t < LOOP0 else 0.0
    if TURN <= t < LOOP0: u = 1.15
    return (lerp(130, 175, u), G - 640 + 60 * u * u)


def his(t):
    if t >= LOOP0: return RELAX if t > LOOP0 + 0.4 else mix(RUB, RELAX, seg(t, LOOP0, LOOP0 + 0.4))
    if t < 1.0: return mix(RELAX, WAVE, seg(t, 0.15, 0.4) * (1 - seg(t, 0.7, 1.0)))
    if t < TURN: return RELAX
    if t < 8.9:
        p = dict(mix(RELAX, STIFF, seg(t, TURN, TURN + 0.25)))
        k = seg(t, 6.9, 7.1) * (1 - seg(t, 8.5, 8.9))
        p["head"] = p.get("head", 0) + 7 * k * math.sin(t * 15); p["lean"] = p["lean"] + 3 * k * math.sin(t * 9)
        return p
    p = dict(mix(STIFF, RUB, seg(t, 8.9, 9.2)))
    k = seg(t, 9.2, 9.4)
    p["elb_b"] = p["elb_b"] + 18 * k * math.sin(t * 11); p["arm_b"] = p["arm_b"] + 8 * k * math.sin(t * 11)
    return p


def her(t):
    tt = t if t < LOOP0 else t - LOOP0
    if t < LAPSE0 or t >= LOOP0:
        return mix(RELAX, APPLY, seg(tt, 0.0, 0.3) * (1 - seg(tt, 1.6, 1.9)))
    if t < LAPSE1 + 0.3:
        u = HOURS * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return mix(RELAX, APPLY, max(0.0, 1 - abs(f - 0.3) * 3))
    if t < TURN: return RELAX
    return mix(RELAX, dict(stand(), lean=-2, head=2, arm_f=80, elb_f=60), seg(t, TURN, TURN + 0.3) * (1 - seg(t, 11.3, LOOP0)))


def squirt(t):
    """0..1 squirt pulse when she reapplies"""
    tt = t if t < LOOP0 else t - LOOP0
    if t < LAPSE0 or t >= LOOP0: return max(0.0, 1 - abs(tt - 0.5) * 3)
    if t < LAPSE1:
        u = HOURS * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - abs(f - 0.3) * 5)
    return 0.0


def applied(t): return 10.4 <= t < LOOP0


# ------------------------------------------------------------------ world
def beach(c, t):
    ev = seg(t, TURN, TURN + 0.4) if t < LOOP0 else 0.0
    sky0 = lerpc((120, 190, 240), (250, 150, 110), ev); sky1 = lerpc((200, 230, 250), (255, 210, 160), ev)
    for i in range(12):
        y0 = G - 900 + i * 50
        c.drawRect(skia.Rect.MakeLTRB(-300, y0, 700, y0 + 51), P(lerpc(sky0, sky1, i / 11)))
    sx, sy = sun_pos(t)
    for k in range(10):
        a = k / 10 * 2 * math.pi + t * 0.4
        c.drawLine(sx + 52 * math.cos(a), sy + 52 * math.sin(a), sx + 74 * math.cos(a), sy + 74 * math.sin(a), P((255, 210, 80), 0.8, stroke=5))
    c.drawCircle(sx, sy, 42, P((255, 214, 90))); c.drawCircle(sx, sy, 42, P((240, 160, 40), stroke=3))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 300, 700, G - 210), P(lerpc((70, 150, 210), (90, 110, 170), ev)))
    for i in range(14):
        x = -280 + i * 70 + 20 * math.sin(t * 1.5 + i)
        c.drawLine(x, G - 260 + 6 * math.sin(i), x + 30, G - 260 + 6 * math.sin(i), P(WHITE, 0.6, stroke=3))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 210, 700, G + 500), P((240, 214, 160)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((226, 196, 140)))


def towel(c, x, col):
    c.drawRect(skia.Rect.MakeLTRB(x - 40, G - 6, x + 70, G + 6), P(col)); c.drawRect(skia.Rect.MakeLTRB(x - 40, G - 6, x + 70, G + 6), P(INK, stroke=1.6))
    for k in range(4): c.drawRect(skia.Rect.MakeLTRB(x - 30 + k * 26, G - 6, x - 20 + k * 26, G + 6), P(WHITE, 0.7))


def sign(c, x, t):
    Y = G - 395
    c.drawRect(skia.Rect.MakeLTRB(x + 28, Y + 40, x + 34, G), P((150, 110, 70)))
    w, h = 64, 54
    c.drawRect(skia.Rect.MakeXYWH(x, Y, w, h), P((250, 248, 240))); c.drawRect(skia.Rect.MakeXYWH(x, Y, w, h), P(INK, stroke=2.5))
    c.drawRect(skia.Rect.MakeXYWH(x, Y, w, 16), P((240, 140, 50)))
    if TURN <= t < LOOP0:
        text(c, "TIME", x + w / 2, Y + 12, F_CAP, 11, WHITE); text(c, "EVENING", x + w / 2, Y + 40, F_CAP, 13, INK)
    else:
        text(c, "HOUR", x + w / 2, Y + 12, F_CAP, 11, WHITE)
        text(c, str(hour(t)), x + w / 2, Y + 46 - 5 * tick(t), F_CAP, 26, INK)


def bottle(c, p, a=1.0, squeeze=0.0):
    x, y = p
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 6, y - 24, 12, 24), 3, 3), P((250, 190, 60), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 6, y - 24, 12, 24), 3, 3), P(INK, a, stroke=1.5))
    c.drawRect(skia.Rect.MakeXYWH(x - 3, y - 29, 6, 5), P((240, 110, 40), a))
    c.drawRect(skia.Rect.MakeXYWH(x - 5, y - 16, 10, 7), P(WHITE, a))
    if squeeze > 0:
        for i in range(3):
            c.drawCircle(x + 4 + i * 5, y - 32 - i * 4 + 6 * (1 - squeeze), 2.4 * squeeze, P(WHITE, a))


def drink(c, p):
    x, y = p
    c.drawRect(skia.Rect.MakeXYWH(x - 5, y - 18, 10, 18), P((120, 200, 230), 0.9)); c.drawRect(skia.Rect.MakeXYWH(x - 5, y - 18, 10, 18), P(INK, stroke=1.4))
    c.drawLine(x + 2, y - 18, x + 6, y - 28, P((230, 70, 90), stroke=2))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def back(x):
    x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def inset(c, cx, cy, t0, t, ok):
    if t < t0: return
    a = seg(t, t0, t0 + 0.25) * (1 - seg(t, 9.55, 9.8))
    if a <= 0: return
    sc = 0.6 + 0.4 * back(clamp((t - t0) / 0.3))
    c.save(); c.translate(cx, cy); c.scale(sc, sc)
    W, H = 300, 190
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 8, -H / 2 + 10, W, H), 16, 16), P((0, 0, 0), 0.25 * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 16, 16), P((248, 246, 240), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 16, 16), P(INK, a, stroke=4))
    text(c, "SUNBURN", 0, -H / 2 + 36, F_CAP, 24, (110, 110, 120), a)
    k = clamp((t - t0 - 0.15) / 0.5)
    bw = 240 * (0.95 if not ok else 0.05) * k
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-120, -18, 240, 34), 10, 10), P((230, 230, 232), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-120, -18, max(8, bw), 34), 10, 10), P((60, 170, 90) if ok else (225, 60, 45), a))
    text(c, "NONE" if ok else "SEVERE", 0, 64, F_CAP, 46, (40, 150, 80) if ok else (220, 50, 40), a * clamp(k * 2))
    c.restore()


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    beach(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    sign(c, -36, t); towel(c, HX, (230, 90, 90))
    b = burn(t)
    jh = figure(c, HX, G, his(t), s=S, facing=1, body=lerpc(H_BODY, BURN, b), rim=((150, 190, 255), 0.5 * (1 - b)), light=lo)
    hx, hy = jh["head"]; hr = L["head"] * S
    if b > 0.5 and t < LOOP0:                                   # white sunglasses mark + heat waves
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - hr * 0.2, hy - hr * 0.35, hx + hr * 1.05, hy + hr * 0.05), 4, 4), P((250, 246, 236), seg(t, TURN, TURN + 0.3)))
        for i in range(3):
            u = ((t * 1.2 + i / 3) % 1)
            x0 = hx - 30 + i * 30; y0 = hy - 30 - 40 * u
            pth = skia.Path(); pth.moveTo(x0, y0)
            for k in range(1, 6): pth.lineTo(x0 + (4 if k % 2 else -4), y0 - k * 5)
            c.drawPath(pth, P((255, 120, 80), 0.8 * (1 - u), stroke=2.4))
    if 8.9 <= t < LOOP0: bottle(c, jh["hand_f"], 1.0, max(0.0, 1 - abs(t - 9.3) * 3))
    else: drink(c, jh["hand_f"])
    c.restore()
    sign(c, 178, t); towel(c, SX, (90, 150, 230))
    je = figure(c, SX, G, her(t), s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo)
    bottle(c, je["hand_f"], 1.0, squirt(t))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 200, 180), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "I DON'T NEED SUNSCREEN", GREY, size=26, a=na)
        chip(c, 735, 1290, "PUTS IT ON", AMBER, size=28, a=na)
    pop_a = tick(t) if (t < LAPSE0 or t >= LOOP0) else 0.0
    if pop_a > 0.05:
        lx, ly = to_screen((HX + 70, G - 300))
        chip(c, lx, ly, "SUNSCREEN? → NAH", RED, size=26, a=min(1.0, pop_a * 1.6))
    sq = squirt(t)
    if LAPSE0 <= t < LAPSE1 and sq > 0.05:
        lx, ly = to_screen((SX + 40, G - 300))
        chip(c, min(lx, 760), ly, "REAPPLIED ✓", AMBER, size=26, a=min(1.0, sq * 1.6))
    vignette(c, 0.22)
    inset(c, 295, 780, TURN, t, False)
    inset(c, 735, 780, TURN + 0.15, t, True)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 540, 1190, "EVENING · AFTER THE BEACH", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            chip(c, 540, 1190, f"HOUR {hour(t)} IN THE SUN" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0:
        chip(c, 250, 545, "NO SUNSCREEN", GREY, size=30)
        chip(c, 735, 545, "SPF 50 ✓", AMBER, size=30)
    elif t < 8.9:
        chip(c, 250, 545, "SUNBURN · CAN'T SIT DOWN", RED, size=30, pop=pop)
        chip(c, 735, 545, "NO BURN ✓", AMBER, size=30, pop=pop)
    else:
        chip(c, 250, 545, "SPF 50: ON ✓" if applied(t) else "OK... PUTTING IT ON", AMBER if applied(t) else GREY, size=30, a=ca,
             pop=1 + 0.25 * (1 - seg(t, 10.4, 10.65)) * (10.4 <= t < 10.65))
        chip(c, 735, 545, "NO BURN ✓", AMBER, size=30, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15], ["sfx", 0.5, "pop-small-in", -12]]
    ev += [["sfx", LAPSE0 + (i + 0.3) * (LAPSE1 - LAPSE0) / HOURS, "pop-small-in", -14] for i in range(HOURS)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.2, "boom-hit-medium", -10], ["sfx", TURN + 0.35, "tone-ding-high", -12],
           ["sfx", 9.2, "pop-small-in", -10], ["sfx", 10.4, "tone-ding-high", -10],
           ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.0, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge63_Sunscreen_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep63_v2",
         [0.0, 0.4, 1.3, 3.0, 4.6, 6.0, 6.55, 6.9, 8.0, 9.4, 10.2, 10.6, 11.7, 12.3])
