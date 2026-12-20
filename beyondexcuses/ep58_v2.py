"""Episode 58 v2 (TikTok: Part 55): "I'LL FIX IT LATER" vs FIXES IT NOW – promised by Part 54 ("the 'I'll fix it later' guy").
Home topic, deliberately different from Part 8 (leaking attic roof, Victim vs Owner): one loose screw in a wall shelf.
Split screen: left his room, right hers, each with a wall shelf (books, photo frame, plant).
Retention-Standard v2.
Frame 0 (climax first): his shelf creaks and tilts, the plant slides – he looks at his phone; she is already tightening the
screw with a screwdriver (FIXED ✓).
Time-lapse WEEK 1 -> WEEK 6: his screw comes out a bit more every week, the shelf tilts more, things slide to the edge;
her plant grows on a level shelf.
TURN 6.4 s: CRASH – his shelf swings down, books, frame and plant hit the floor (pot breaks). He: "...it was ONE screw?!"
Second turn: "5 minutes. Do it now." – he grabs a screwdriver and fixes the shelf (the broken pot stays on the floor).
Loop: whip cut – WEEK 1, the shelf creaks again (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 55                     # TikTok part number (internal episode 58)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # WEEK 1 -> WEEK 6
N_WEEKS = 6
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 8
SX = 336
SH_Y = G - 360                 # shelf top (both rooms)
HP = (18, SH_Y)                # his left bracket = pivot
HL = 120                       # shelf length
SP = (196, SH_Y)               # her shelf left end
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "One loose screw.\nWho actually fixed it?"
CTA = "Part 56 next:\nthe 'it's just a toothache' guy"
END_TXT = "Fix it now. It's 5 minutes."
TALK = [(1.0, "h", "I'll fix it later."), (6.95, "h", "...it was ONE screw?!"), (8.0, "s", "5 minutes. Do it now.")]

PHONE = dict(stand(), lean=6, head=18, arm_f=62, elb_f=118, arm_b=30, elb_b=100)
LOOKUP = dict(stand(), lean=-4, head=-14, arm_f=20, elb_f=30, arm_b=10, elb_b=20)
SHOCK = dict(stand(), lean=-6, head=-8, arm_f=40, elb_f=60, arm_b=30, elb_b=60)
TALK_P = dict(stand(), arm_f=50, elb_f=45)
REACH = dict(stand(), lean=-3, head=-12, arm_b=10, elb_b=20)
IDLE = dict(stand(), arm_f=14, elb_f=24, arm_b=-4, elb_b=14)


def week(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    if t >= TURN: return 6
    return 1 + min(5, int(N_WEEKS * seg(t, LAPSE0, LAPSE1)))


def creak(t):
    """short wobble right after each new week (and at frame 0 / the loop)"""
    if t < 0.5: return 1 - seg(t, 0.0, 0.5)
    if t >= 12.0: return seg(t, 12.0, 12.4)
    if LAPSE0 <= t < LAPSE1:
        u = N_WEEKS * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 2.5)
    return 0.0


def tilt(t):
    """his shelf angle in degrees (positive = right end down)"""
    if t < TURN or t >= LOOP0:
        w = week(t) if LAPSE0 <= t < LOOP0 else 1
        base = 2.5 + 2.2 * (w - 1) + (2.2 * seg(t, LAPSE0, LAPSE1) * 0 if t < LAPSE0 else 0)
        return base + 2.0 * creak(t) * math.sin(t * 38)
    if t < 8.9: return 2.5 + 11 + 58 * min(1, seg(t, TURN, TURN + 0.22) ** 2) - 6 * math.sin(seg(t, TURN + 0.22, TURN + 0.9) * 9) * (1 - seg(t, TURN + 0.22, TURN + 1.1))
    return 71 * (1 - seg(t, 9.0, 9.45) ** 1.5)                                # he lifts it back and screws it in


def slide(t):
    """how far the items have slid along his shelf (0..1)"""
    if t < LAPSE0 or t >= LOOP0: return 0.08 + 0.05 * creak(t)
    return min(1.0, 0.08 + 0.92 * (week(t) - 1) / 5 + 0.04 * creak(t))


def screw_out(t):
    """0 = screw tight .. 1 = fell out (his right bracket)"""
    if t < LAPSE0 or t >= LOOP0: return 0.15
    if t >= TURN: return 1.0 if t < 9.0 else 1 - seg(t, 9.0, 9.5)
    return 0.15 + 0.85 * (week(t) - 1) / 5


def him(t):
    if t < LAPSE0 or t >= LOOP0: return mix(PHONE, LOOKUP, creak(t) if t < 0.9 or t >= LOOP0 else 0.0) if t < 1.0 or t >= LOOP0 else (TALK_P if t < 2.0 else PHONE)
    if t < TURN:
        p = dict(PHONE); p["elb_f"] += 4 * math.sin(t * 9); return p
    if t < 8.8: return mix(PHONE, SHOCK, seg(t, TURN, TURN + 0.2))
    return REACH


def her(t):
    if t < 0.9 or t >= 12.15: return REACH
    if 7.8 < t < 9.2:
        k = seg(t, 7.8, 8.05) * (1 - seg(t, 8.95, 9.2)); return mix(IDLE, TALK_P, k)
    return IDLE


def her_facing(t):
    if 7.8 < t < 9.2: return lerp(1, -1, seg(t, 7.8, 8.05) * (1 - seg(t, 8.95, 9.2)))
    return 1


# ------------------------------------------------------------------ world
def book(c, x, y, w, h, col, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h, w, h), P(col)); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h, w, h), P(INK, stroke=2))
    c.drawLine(-w / 2 + 2, -h + 6, w / 2 - 2, -h + 6, P(WHITE, 0.6, stroke=1.5)); c.restore()


def frame_pic(c, x, y, rot=0.0, cracked=False):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawRect(skia.Rect.MakeXYWH(-13, -30, 26, 30), P((120, 84, 50))); c.drawRect(skia.Rect.MakeXYWH(-9, -26, 18, 22), P((170, 210, 240)))
    c.drawCircle(0, -18, 4, P((255, 214, 170))); c.drawRect(skia.Rect.MakeXYWH(-13, -30, 26, 30), P(INK, stroke=2))
    if cracked:
        c.drawLine(-8, -25, 2, -14, P(INK, stroke=1.5)); c.drawLine(2, -14, -3, -6, P(INK, stroke=1.5)); c.drawLine(2, -14, 8, -18, P(INK, stroke=1.5))
    c.restore()


def plant(c, x, y, grow=0.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot)
    pth = skia.Path(); pth.moveTo(-12, -24); pth.lineTo(12, -24); pth.lineTo(9, 0); pth.lineTo(-9, 0); pth.close()
    c.drawPath(pth, P((210, 120, 80))); c.drawPath(pth, P(INK, stroke=2))
    n = 4 + int(3 * grow); hgt = 22 + 26 * grow
    for i in range(n):
        a = math.radians(-90 + (i - (n - 1) / 2) * 24)
        ex, ey = math.cos(a) * hgt, -24 + math.sin(a) * hgt
        c.drawLine(0, -24, ex * 0.9, ey, P((60, 150, 80), stroke=3))
        c.drawOval(skia.Rect.MakeLTRB(ex - 6, ey - 4, ex + 6, ey + 4), P((80, 180, 100)))
    c.restore()


def broken_pot(c, x, y):
    c.drawOval(skia.Rect.MakeLTRB(x - 22, y - 7, x + 22, y + 2), P((110, 80, 55)))                    # soil
    for dx, r, s in ((-16, 20, 9), (4, -30, 10), (16, 50, 8)):
        c.save(); c.translate(x + dx, y - 3); c.rotate(r)
        c.drawRect(skia.Rect.MakeXYWH(-s / 2, -4, s, 7), P((210, 120, 80))); c.drawRect(skia.Rect.MakeXYWH(-s / 2, -4, s, 7), P(INK, stroke=1.5)); c.restore()
    c.drawLine(x - 2, y - 5, x - 10, y - 22, P((60, 150, 80), stroke=3)); c.drawOval(skia.Rect.MakeLTRB(x - 16, y - 26, x - 4, y - 18), P((80, 180, 100)))


def bracket(c, x, y, swing=0.0, screw=0.0):
    c.save(); c.translate(x, y + 8); c.rotate(swing)
    pth = skia.Path(); pth.moveTo(-4, 0); pth.lineTo(4, 0); pth.lineTo(4, 26); pth.close()
    c.drawPath(pth, P((90, 92, 100))); c.drawPath(pth, P(INK, stroke=2)); c.restore()
    if screw < 0.99:
        out = 10 * screw
        c.drawRect(skia.Rect.MakeXYWH(x - 2 - out * 0.0, y + 18, 4 + out, 3), P((170, 170, 178)))
        c.drawCircle(x + 2 + out, y + 19.5, 3, P((140, 140, 150))); c.drawCircle(x + 2 + out, y + 19.5, 3, P(INK, stroke=1))


ITEMS = [("book", 18, (80, 120, 200)), ("book", 26, (210, 90, 80)), ("book", 34, (240, 190, 80)), ("frame", 60, None), ("plant", 92, None)]
FALL_X = [(-6, 0.0), (6, 0.03), (16, 0.06), (36, 0.02), (62, 0.0)]        # where the items land (offset from HP) + delay


def item_pos(u, ang):
    a = math.radians(ang); return HP[0] + math.cos(a) * u, HP[1] + math.sin(a) * u


def his_shelf(c, t):
    ang = tilt(t)
    falling = TURN <= t < LOOP0
    # brackets: left fixed, right one swings down after the crash
    bracket(c, HP[0] + 6, HP[1])
    sw = 0.0 if not falling else 70 * seg(t, TURN, TURN + 0.25) * (1 - seg(t, 9.0, 9.45))
    bracket(c, HP[0] + HL - 10, HP[1], sw, screw_out(t))
    c.save(); c.translate(*HP); c.rotate(ang)
    c.drawRect(skia.Rect.MakeXYWH(0, 0, HL, 8), P((170, 120, 80))); c.drawRect(skia.Rect.MakeXYWH(0, 0, HL, 8), P(INK, stroke=2))
    if not falling:
        sl = slide(t) * 18
        for kind, u, col in ITEMS:
            uu = min(HL - 10, u + sl * (0.6 + u / 100))
            if kind == "book": book(c, uu, 0, 7, 30 - (u % 10), col, ang * 0.3 * slide(t))
            elif kind == "frame": frame_pic(c, uu, 0, ang * 0.5 * slide(t))
            else: plant(c, uu, 0, 0.0, ang * 0.4)
    c.restore()
    if falling:
        dt0 = t - TURN
        a0 = 13.5
        for (kind, u, col), (fx, dl) in zip(ITEMS, FALL_X):
            x0, y0 = item_pos(min(HL - 10, u + 18 * (0.6 + u / 100)), a0)
            d = max(0.0, dt0 - dl)
            y = min(G, y0 + 0.5 * 2600 * d * d); landed = y >= G
            x = lerp(x0, HP[0] + fx + 20, min(1, d / 0.32))
            if kind == "book":
                bi = [18, 26, 34].index(u); r0 = 10.0 + bi * 0.45
                if t >= r0:                                                    # he puts the books back, one by one
                    k = seg(t, r0, r0 + 0.35); ang2 = tilt(t)
                    tx, ty = item_pos(u, ang2)
                    book(c, lerp(x, tx, k), lerp(y, ty, k) - math.sin(k * math.pi) * 60, 7, 26, col, lerp(90, ang2, k))
                else:
                    book(c, x, y, 7, 26, col, 90 if landed else 160 * min(1, d / 0.32))
            elif kind == "frame": frame_pic(c, x, y, 180 if landed else 220 * min(1, d / 0.32), cracked=landed)
            else:
                if landed: broken_pot(c, x, G)
                else: plant(c, x, y, 0.0, 120 * min(1, d / 0.3))
        if dt0 < 0.6:                                                           # dust puff
            k = seg(dt0, 0.25, 0.6)
            for i in range(6):
                c.drawCircle(HP[0] + 30 + i * 12 - 30 * k + 60 * k * (i / 5), G - 8 - 20 * k, 6 + 14 * k, P((200, 190, 175), 0.5 * (1 - k)))


def her_shelf(c, t):
    bracket(c, SP[0] + 6, SP[1]); bracket(c, SP[0] + HL - 10, SP[1], 0, 0.0)
    c.drawRect(skia.Rect.MakeXYWH(SP[0], SP[1], HL, 8), P((190, 140, 95))); c.drawRect(skia.Rect.MakeXYWH(SP[0], SP[1], HL, 8), P(INK, stroke=2))
    book(c, SP[0] + 18, SP[1], 7, 28, (90, 170, 140)); book(c, SP[0] + 26, SP[1], 7, 24, (200, 120, 190)); book(c, SP[0] + 34, SP[1], 7, 30, (240, 190, 80))
    frame_pic(c, SP[0] + 60, SP[1])
    g = 0.0 if t < LAPSE0 or t >= LOOP0 else (seg(t, LAPSE0, LAPSE1) if t < TURN else 1.0)
    plant(c, SP[0] + 92, SP[1], g)


def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((200, 196, 186)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 24, SPLIT, G - 18), P((175, 150, 120)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((234, 224, 204)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((165, 130, 100)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 24, 700, G - 18), P((190, 165, 130)))
    her_shelf(c, t)


def screwdriver(c, j, t, a=1.0, twist=0.0):
    if a <= 0: return
    x, y = j["hand_f"]
    c.save(); c.translate(x, y); c.rotate(-60)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-4, -2, 16, 8), 3, 3), P((230, 70, 60), a))
    c.drawLine(12, 2, 28, 2, P((170, 170, 178), a, stroke=2.5))
    c.drawLine(28, -1 + twist, 28, 5 - twist, P(INK, a, stroke=1.5)); c.restore()


def phone_in(c, j, a=1.0):
    if a <= 0: return
    x, y = j["hand_f"]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 6, y - 22, 12, 24), 3, 3), P((30, 30, 40), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 4, y - 20, 8, 19), 2, 2), P((120, 160, 220), 0.95 * a))


def _hand(pose):
    surf = skia.Surface(8, 8); j = figure(surf.getCanvas(), 0, G, pose, s=S, facing=1)
    if getattr(lib, "FIG_LOG", None) is not None: lib.FIG_LOG.clear()
    return j["hand_f"]


IDLE_H, SHOCK_H = _hand(IDLE), _hand(SHOCK)


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    his_shelf(c, t)
    fixing = 8.8 <= t < LOOP0
    hx = lerp(HX, 92, seg(t, 8.45, 8.75)) if t < LOOP0 else HX
    k = seg(t, 8.8, 9.05)
    jh = figure(c, hx, G, him(t), s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo,
                reach={"f": (lerp(hx + SHOCK_H[0], HP[0] + HL - 8, k), lerp(SHOCK_H[1], HP[1] + 28, k))} if fixing else None)
    if fixing: screwdriver(c, jh, t, 1.0, 2 * math.sin(t * 30))
    elif t >= 2.0 or t >= LOOP0 or t < 1.0: phone_in(c, jh, 1.0 if not (TURN <= t < 8.8) else 1 - seg(t, TURN, TURN + 0.2))
    c.restore()
    tightening = t < 1.2 or t >= 11.9
    k = seg(t, 0.9, 1.2) if t < 6 else 1 - seg(t, 11.9, 12.15)
    je = figure(c, SX, G, her(t), s=S, facing=her_facing(t), body=S_BODY, rim=((255, 220, 170), 0.6), light=lo,
                reach={"f": (lerp(SP[0] + HL - 8, SX + IDLE_H[0], k), lerp(SP[1] + 28, IDLE_H[1], k))} if tightening else None)
    if tightening and k < 0.5: screwdriver(c, je, t, 1.0, 2 * math.sin(t * 30))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "FIX IT LATER", GREY, size=28, a=na)
        chip(c, 780, 1290, "FIXES IT NOW", AMBER, size=28, a=na)
    vignette(c, 0.24)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 540, 1190, "WEEK 6 · CRASH", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            chip(c, 540, 1190, f"WEEK {week(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        # 20.12.: chips at y 430 sit under hook line 2 and the CTA chip -> hidden while those show
        ca = seg(t, HOOK_OUT - 0.4, HOOK_OUT) * (1 - seg(t, T_END - 1.3, T_END - 1.1))
        if ca > 0.01 and (t < TURN or t >= LOOP0):
            chip(c, 250, 430, "1 LOOSE SCREW" if week(t) == 1 else f"STILL LOOSE · WK {week(t)}", GREY, size=30, a=ca)
            chip(c, 780, 430, "FIXED ✓ 5 MIN", AMBER, size=30, a=ca)
        elif ca > 0.01:
            chip(c, 250, 430, "CRASH · POT BROKEN", RED, size=30, pop=pop, a=ca)
            chip(c, 780, 430, "STILL STANDING ✓", AMBER, size=30, pop=pop, a=ca)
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
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["thud", TURN + 0.3], ["sfx", TURN + 0.35, "shimmer-medium-bright", -14],
           ["sfx", 9.1, "pop-medium-in", -8], ["sfx", 9.5, "tone-ding-high", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8],
           ["sfx", 12.0, "pop-medium-in", -10], ["sfx", 10.35, "pop-small-in", -14], ["sfx", 10.8, "pop-small-in", -14], ["sfx", 11.25, "pop-small-in", -14], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge58_FixItLater_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep58_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.55, 6.9, 7.6, 8.4, 9.2, 10.6, 11.7, 12.3, 12.45])
