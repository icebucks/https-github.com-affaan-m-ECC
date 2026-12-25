"""Episode 64 v2 (TikTok: Part 61): "THE SMOKE ALARM'S FINE" vs TESTS IT – promised by Part 60 ("the 'smoke alarm's fine' guy").
Split screen: same kitchen, same toaster, a smoke alarm on the wall above it.  Light tone: burnt toast, nobody gets hurt.
Frame 0 (climax first): his alarm chirps (low battery) -> he pulls the battery out; she presses TEST (BEEP).
Time-lapse MONTH 1 -> 6: she tests every month, his alarm hangs open with a cobweb.
TURN 6.4 s: the toast burns on both sides.  Hers beeps at once, only a little smoke.  His stays silent, the smoke fills the room.
He: "...why didn't it BEEP?!"  She: "Test it. Monthly."
Second turn: he puts the battery back and tests it (10.4 s).  Loop: whip cut to month 1.
Facts: NFPA recommends testing at least once a month; missing/disconnected batteries are the most common reason for failure."""
import math
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 61                     # TikTok part number (internal episode 64)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
MONTHS = 6
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 44
SX = 222
AX, AY = 78, G - 322            # alarm relative to the figure
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same toast. Same smoke.\nWho got warned?"
CTA = "Part 62 next:\nthe 'same password' guy"
END_TXT = "Test it. Monthly."
TALK = [(1.0, "h", "The smoke alarm's fine."), (6.95, "h", "...why didn't it BEEP?!"), (8.0, "s", "Test it. Monthly.")]

IDLE = dict(stand(), lean=0, head=0, arm_f=14, elb_f=18, arm_b=-12, elb_b=14)
UP = dict(stand(), lean=4, head=-14, arm_b=-8, elb_b=14)                       # front arm driven by reach
COUGH = dict(stand(), lean=12, head=16, arm_f=60, elb_f=120, arm_b=-14, elb_b=20)


def month(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    if t >= LAPSE1: return MONTHS
    return 1 + min(MONTHS - 1, int(MONTHS * seg(t, LAPSE0, LAPSE1)))


def pulse(t):
    """0..1: she presses TEST (once at the start, then every month)"""
    tt = t if t < LOOP0 else t - LOOP0
    if t < LAPSE0 or t >= LOOP0: return 1 - seg(tt, 1.0, 1.4)
    if t < LAPSE1:
        u = MONTHS * seg(t, LAPSE0, LAPSE1); return max(0.0, 1 - abs((u - int(u)) - 0.45) * 2.6)
    return 0.0


def hand(j): return j["hand_f"]


def grab(x, pose, k):
    """blend the front hand from its idle place to the alarm; returns the reach target"""
    log, lib.FIG_LOG = lib.FIG_LOG, None                        # helper figure must not count in figure_qa
    j = figure(skia.Surface(8, 8).getCanvas(), x, G, pose, s=S, facing=1); lib.FIG_LOG = log
    h = j["hand_f"]; e = k * k * (3 - 2 * k)
    return {"f": (lerp(h[0], x + AX, e), lerp(h[1], AY + 8, e))}


def his(t):
    """(pose, reach amount)"""
    if t >= LOOP0: return mix(IDLE, UP, seg(t, LOOP0, LOOP0 + 0.35)), seg(t, LOOP0, LOOP0 + 0.35)
    if t < 1.5: k = 1 - seg(t, 0.75, 1.2); return mix(IDLE, UP, k), k
    if t < TURN: return dict(IDLE, head=8 * seg(t, LAPSE1, 5.5) * math.sin(t * 9), lean=3 * seg(t, LAPSE1, 5.5) * math.sin(t * 5)), 0.0
    if t < 8.9:
        p = dict(mix(IDLE, COUGH, seg(t, TURN + 0.1, TURN + 0.4)))
        p["lean"] += 5 * abs(math.sin(t * 7)); p["head"] += 6 * math.sin(t * 14)
        return p, 0.0
    k = seg(t, 8.95, 9.4) * (1 - seg(t, 11.2, 11.5))
    return mix(mix(COUGH, IDLE, seg(t, 8.9, 9.1)), UP, k), k


def her(t):
    if TURN <= t < LOOP0:
        p = dict(mix(IDLE, dict(IDLE, arm_f=70, elb_f=30), seg(t, TURN, TURN + 0.3) * (1 - seg(t, 7.6, 7.9)))); p["head"] = p.get("head", 0) + 3 * math.sin(t * 5)
        return p, 0.0
    k = pulse(t); return mix(IDLE, UP, k), k


def his_battery(t): return t < 0.55 or 10.0 <= t or t >= LOOP0


def beeping(t, who):
    if who == "s": return pulse(t) > 0.8 or TURN <= t < 8.4
    return 10.4 <= t < 11.1


def smoke(t, who):
    """0..1 amount of smoke"""
    if t < LAPSE1 or t >= LOOP0: return 0.0
    if t < TURN: return 0.32 * seg(t, LAPSE1, TURN)              # first wisps build up to the turn
    if who == "s": return 0.35 * (1 - seg(t, 7.4, 8.6))
    return max(0.32, seg(t, TURN - 0.1, TURN + 0.8)) * (1 - seg(t, 9.0, 10.6))


# ------------------------------------------------------------------ world
def kitchen(c, t, x0, x1, x):
    c.drawRect(skia.Rect.MakeLTRB(x0, G - 900, x1, G - 170), P((238, 226, 200)))
    for i in range(9): c.drawLine(x0, G - 860 + i * 80, x1, G - 860 + i * 80, P((226, 212, 184), stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(x0, G - 170, x1, G), P((214, 200, 172))); c.drawRect(skia.Rect.MakeLTRB(x0, G, x1, G + 500), P((168, 128, 92)))
    for i in range(6): c.drawLine(x0, G + 30 + i * 60, x1, G + 30 + i * 60, P((146, 108, 76), stroke=3))
    # window: daylight blinks through the months, evening at the turn
    u = MONTHS * seg(t, LAPSE0, LAPSE1); d = 0.5 - 0.5 * math.cos(u * 2 * math.pi) if LAPSE0 <= t < LAPSE1 else 0.0
    if TURN <= t < LOOP0: d = 0.8
    wx = x - 52
    c.drawRect(skia.Rect.MakeXYWH(wx, G - 470, 66, 86), P(lerpc((150, 206, 244), (40, 52, 96), d))); c.drawRect(skia.Rect.MakeXYWH(wx, G - 470, 66, 86), P((250, 248, 240), stroke=7))
    c.drawLine(wx + 33, G - 470, wx + 33, G - 384, P((250, 248, 240), stroke=4)); c.drawLine(wx, G - 427, wx + 66, G - 427, P((250, 248, 240), stroke=4))
    # counter + toaster
    cx = x + 40
    c.drawRect(skia.Rect.MakeLTRB(cx, G - 142, x1, G), P((250, 248, 240))); c.drawRect(skia.Rect.MakeLTRB(cx, G - 142, x1, G), P(INK, stroke=2.5))
    c.drawRect(skia.Rect.MakeLTRB(cx - 5, G - 152, x1, G - 140), P((150, 104, 66))); c.drawRect(skia.Rect.MakeLTRB(cx - 5, G - 152, x1, G - 140), P(INK, stroke=2.5))
    tx = x + AX
    burnt = TURN - 0.1 <= t < LOOP0
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(tx - 13, G - 200, 26, 22), 5, 5), P((52, 38, 30) if burnt else (226, 176, 112)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(tx - 13, G - 200, 26, 22), 5, 5), P(INK, stroke=2))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(tx - 22, G - 187, 44, 35), 8, 8), P((210, 70, 62))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(tx - 22, G - 187, 44, 35), 8, 8), P(INK, stroke=2.5))


def alarm(c, x, t, who):
    ax, ay = x + AX, AY; on = beeping(t, who); bat = who == "s" or his_battery(t)
    c.drawCircle(ax, ay, 17, P((250, 250, 248))); c.drawCircle(ax, ay, 17, P(INK, stroke=2.5)); c.drawCircle(ax, ay, 10, P((214, 216, 222), stroke=2))
    low = who == "h" and bat and (t < 0.55 or t >= LOOP0)
    led = (230, 50, 40) if on or (low and int(t * 8) % 2 == 0) else ((70, 190, 90) if bat and not low else (90, 90, 96))
    c.drawCircle(ax, ay, 4, P(led))
    if not bat:                                                 # open lid + empty battery slot + cobweb
        c.drawRect(skia.Rect.MakeXYWH(ax - 8, ay + 12, 16, 9), P((60, 60, 66))); c.drawRect(skia.Rect.MakeXYWH(ax - 8, ay + 21, 16, 7), P((236, 236, 236))); c.drawRect(skia.Rect.MakeXYWH(ax - 8, ay + 21, 16, 7), P(INK, stroke=1.5))
        w = seg(t, LAPSE0 + 0.5, LAPSE1)
        if w > 0:
            for k in range(5): a = math.radians(200 + k * 28); c.drawLine(ax - 10, ay - 12, ax - 10 + 30 * w * math.cos(a), ay - 12 + 30 * w * math.sin(a), P((150, 150, 156), 0.8, stroke=1.2))
            for r in (12, 22): c.drawArc(skia.Rect.MakeXYWH(ax - 10 - r * w, ay - 12 - r * w, 2 * r * w, 2 * r * w), 200, 112, False, P((150, 150, 156), 0.8, stroke=1.2))
    if on:
        for k in range(3):
            u = (t * 2.2 + k / 3) % 1; r = 20 + 26 * u
            c.drawCircle(ax, ay, r, P((230, 50, 40), 0.9 * (1 - u), stroke=3))


def battery(c, p, a=1.0):
    x, y = p
    c.drawRect(skia.Rect.MakeXYWH(x - 6, y - 16, 12, 18), P((40, 44, 56), a)); c.drawRect(skia.Rect.MakeXYWH(x - 6, y - 16, 12, 6), P((240, 180, 60), a)); c.drawRect(skia.Rect.MakeXYWH(x - 3, y - 19, 6, 3), P((190, 190, 196), a))


def draw_smoke(c, t, x, k, x0, x1):
    if k <= 0: return
    tx = x + AX
    for i in range(14):
        u = (t * 0.7 + i / 14) % 1
        c.drawCircle(tx + 12 * math.sin(i * 2.1 + t * 2) * (0.4 + u), G - 200 - 190 * u, 7 + 20 * u, P((90, 90, 98), 0.55 * min(1, k * 1.4) * (1 - u)))
    if k > 0.4:                                                 # layer that sinks from the ceiling
        q = (k - 0.4) / 0.6; bottom = lerp(G - 420, G - 215, q)
        c.drawRect(skia.Rect.MakeLTRB(x0, G - 900, x1, bottom), P((110, 110, 118), 0.42 * q))
        for i in range(9): c.drawCircle(x0 + (i + 0.5) * (x1 - x0) / 9 + 8 * math.sin(t * 1.6 + i), bottom + 5 * math.sin(t * 2 + i * 1.7), 24, P((110, 110, 118), 0.42 * q))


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
    text(c, "SMOKE ALARM", 0, -H / 2 + 36, F_CAP, 24, (110, 110, 120), a)
    k = clamp((t - t0 - 0.15) / 0.3)
    pth = skia.Path(); pth.moveTo(-120, 0)                        # sound wave: spikes vs flat line
    for i in range(1, 49):
        x = -120 + i * 5; pth.lineTo(x, (26 * math.sin(i * 1.9 + t * 30) * (0.4 + 0.6 * abs(math.sin(t * 9)))) if ok else 0)
    c.drawPath(pth, P((60, 170, 90) if ok else (225, 60, 45), a * k, stroke=6))
    text(c, "BEEP!" if ok else "SILENT", 0, 72, F_CAP, 50, (40, 150, 80) if ok else (220, 50, 40), a * k)
    c.restore()


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    lo = (1, -0.6); R1 = 372
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    kitchen(c, t, -400, SPLIT, HX); alarm(c, HX, t, "h")
    hp, hk = his(t)
    jh = figure(c, HX, G, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, reach=grab(HX, hp, hk) if hk > 0 else None)
    if 0.55 <= t < 2.0: battery(c, jh["hand_f"], 1 - seg(t, 1.7, 2.0))
    elif 8.95 <= t < 10.0: battery(c, jh["hand_f"], seg(t, 8.95, 9.1))
    draw_smoke(c, t, HX, smoke(t, "h"), -90, SPLIT)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(SPLIT + 4, G - 900, 700, G + 500))
    kitchen(c, t, SPLIT, 700, SX); alarm(c, SX, t, "s")
    sp, sk = her(t)
    je = figure(c, SX, G, sp, s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, reach=grab(SX, sp, sk) if sk > 0 else None)
    draw_smoke(c, t, SX, smoke(t, "s"), SPLIT, R1)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 200, 180), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "THE SMOKE ALARM'S FINE", GREY, size=26, a=na)
        chip(c, 735, 1290, "TESTS IT", AMBER, size=28, a=na)
    first = 1 - seg(t, 1.0, 1.3) if t < LAPSE0 else (seg(t, 12.0, 12.3) if t >= LOOP0 else 0.0)
    if first > 0.05:
        chip(c, 270, 640, "CHIRP... → BATTERY OUT", RED, size=26, a=first); chip(c, 760, 640, "BEEP ✓", AMBER, size=28, a=first)
    elif LAPSE0 <= t < LAPSE1 and pulse(t) > 0.4: chip(c, 760, 640, "TESTED ✓", AMBER, size=28, a=min(1.0, pulse(t) * 1.4))
    vignette(c, 0.22)
    inset(c, 250, 700, TURN, t, False)
    inset(c, 725, 700, TURN + 0.15, t, True)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6: chip(c, 540, 1190, "THE TOAST BURNS", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else: chip(c, 540, 1190, f"MONTH {month(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0:
        chip(c, 250, 545, "NO BATTERY" if 0.55 <= t < LOOP0 else "LOW BATTERY", GREY, size=30); chip(c, 715, 545, "TESTS MONTHLY ✓", AMBER, size=28)
    elif t < 8.9:
        chip(c, 250, 545, "NO WARNING", RED, size=30, pop=pop); chip(c, 735, 545, "WARNED ✓", AMBER, size=30, pop=pop)
    else:
        done = 10.4 <= t < LOOP0
        chip(c, 250, 545, "TESTED: BEEP ✓" if done else "BATTERY BACK IN...", AMBER if done else GREY, size=30, a=ca, pop=1 + 0.25 * (1 - seg(t, 10.4, 10.65)) * (10.4 <= t < 10.65))
        chip(c, 735, 545, "WARNED ✓", AMBER, size=30, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2)); hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15], ["sfx", 0.55, "pop-small-in", -10], ["sfx", 0.3, "tone-ding-high", -14]]
    ev += [["sfx", LAPSE0 + (i + 0.45) * (LAPSE1 - LAPSE0) / MONTHS, "tone-ding-high", -18] for i in range(MONTHS)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.2, "boom-hit-medium", -10]] + [["sfx", TURN + 0.3 + k * 0.3, "tone-ding-high", -12] for k in range(4)]
    ev += [["sfx", 10.0, "pop-small-in", -10], ["sfx", 10.4, "tone-ding-high", -10], ["sfx", 10.7, "tone-ding-high", -12],
           ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.0, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge64_SmokeAlarm_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep64_v2",
         [0.0, 0.4, 1.3, 3.0, 4.6, 6.0, 6.55, 7.2, 8.2, 9.5, 10.2, 10.6, 11.7, 12.3])
