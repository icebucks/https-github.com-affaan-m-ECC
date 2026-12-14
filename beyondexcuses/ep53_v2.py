"""Episode 53 v2 (TikTok: Part 50): "ON MY WAY" (STILL HOME) vs ACTUALLY LEAVES – promised by Part 49 ("the 'I'm on my way' friend").
SHAREABLE topic (friends, everyone knows one). Split screen: left his bedroom (bathrobe, phone), right the café where she waits. Retention-Standard v2.
Frame 0 (climax first): BZZT – he sends "On my way!" from his bed; across the split her phone lights up at the café table.
Time-lapse 7:00 PM → 8:15 PM: his "ON MY WAY" texts 1 → 4 (still in the bathrobe); her coffees 1 → 4, WAITING 0 → 75 MIN.
TURN 6.4 s: 8:15 PM – she stands up, leaves money on the table and walks out (WAITED 75 MIN vs STILL HOME).
Second turn: he finally jumps up and runs into the café – empty table, a note: "WAS HERE. 75 MIN." – "...I'm here?"
Loop: whip cut – next Friday 7:00 PM, same bed, same phone … BZZT (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 50                     # TikTok part number (internal episode 53)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # 7:00 PM -> 8:15 PM
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 40
SX = 330
BED_Y = G - 60
CHAIR_Y = G - 64
TABLE_X = 262
H_BODY = (170, 196, 232)       # bathrobe blue
S_BODY = (255, 226, 178)
HOOK = "Same plan. 7 PM.\nWho actually shows up?"
CTA = "Part 51 next:\nthe 'I'll start Monday' guy"
END_TXT = "\"On my way\" means you left."
TALK = [(1.0, "h", "On my way!"), (6.95, "s", "I'm out."), (9.1, "h", "...I'm here?")]

PHONE_SIT = dict(sit(0), lean=8, head=18, arm_f=60, elb_f=95, arm_b=40, elb_b=80)
TAP = dict(PHONE_SIT, elb_f=110, head=20)
LAZY = dict(sit(0), lean=-14, head=6, arm_f=70, elb_f=100, arm_b=-20, elb_b=30)
HER_SIT = dict(sit(0), lean=6, head=8, arm_f=50, elb_f=60, arm_b=30, elb_b=70)


def clock(t):
    if t >= LOOP0: return "FRI 7:00 PM"
    if t >= TURN: return "8:15 PM"
    m = int(75 * seg(t, LAPSE0, LAPSE1))
    return f"{7 + m // 60}:{m % 60:02d} PM"


def texts(t): return 1 + int(3 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 4
def cups(t): return 1 if (t < LAPSE0 or t >= LOOP0) else 1 + int(3 * seg(t, LAPSE0, LAPSE1))
def waited(t): return int(75 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 75


def taps(t):
    """phone send moments: frame 0, one per text during the lapse, and the loop ending (= frame 0)"""
    if t < 0.3 or t > 12.25: return True
    return any(LAPSE0 + 0.35 + i * 0.9 <= t < LAPSE0 + 0.5 + i * 0.9 for i in range(3))


def him(t):
    """(x, y, pose, mode, facing)"""
    if t >= LOOP0:
        return (HX, BED_Y, TAP if taps(t) else PHONE_SIT, "hip", 1)
    if t < TURN:
        lapse = seg(t, LAPSE0, LAPSE0 + 0.4) * (1 - seg(t, LAPSE1 - 0.2, LAPSE1))
        p = mix(PHONE_SIT, LAZY, 0.6 * lapse)
        return (HX, BED_Y, TAP if taps(t) else p, "hip", 1)
    if t < 7.6: return (HX, BED_Y, dict(PHONE_SIT, head=24), "hip", 1)       # reads "I'm out."
    if t < 8.0:
        k = seg(t, 7.6, 8.0)                                                  # jumps up
        return (HX + 10 * k, lerp(BED_Y, G - 126, k), mix(PHONE_SIT, stand(), k), "hip", 1)
    if t < 9.0: return (lerp(HX + 10, TABLE_X - 40, seg(t, 8.0, 9.0)), G, run(t * 12), "feet", 1)   # runs to the café
    if t < 9.3: return (TABLE_X - 40, G, mix(run(t * 12), stand(), seg(t, 9.0, 9.3)), "feet", 1)
    return (TABLE_X - 40, G, dict(stand(), arm_f=60, elb_f=30, arm_b=-50, elb_b=30, head=-4), "feet", 1)   # shrugs at the empty table


def her(t):
    """(x, y, pose, mode, facing, visible)"""
    if t < TURN or t >= LOOP0:
        p = HER_SIT
        if LAPSE0 < t < LAPSE1: p = dict(HER_SIT, head=8 + 10 * abs(math.sin(t * 2.2)), arm_f=50 + 25 * abs(math.sin(t * 2.2)))   # checks the door
        return (SX, CHAIR_Y, p, "hip", -1, True)
    if t < 7.1:
        k = seg(t, TURN, 6.9)                                                # stands up, leaves money
        return (SX, lerp(CHAIR_Y, G - 126, k), mix(HER_SIT, offer(), k), "hip", -1, True)
    if t < 8.4: return (lerp(SX, 480, seg(t, 7.3, 8.4)), G, walk(t * 9), "feet", lerp(-1, 1, seg(t, 7.1, 7.4)), True)
    return (480, G, stand(), "feet", 1, False)


# ------------------------------------------------------------------ world
def rooms(c, t):
    # his bedroom
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((74, 70, 104)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((90, 76, 72)))
    c.drawRect(skia.Rect.MakeLTRB(-40, G - 330, 40, G - 230), P((30, 34, 70))); c.drawRect(skia.Rect.MakeLTRB(-40, G - 330, 40, G - 230), P((130, 100, 70), stroke=5))
    c.drawCircle(15, G - 305, 9, P((240, 240, 210)))
    bx = HX
    c.drawRect(skia.Rect.MakeLTRB(bx - 50, BED_Y + 10, bx + 110, BED_Y + 34), P((230, 230, 240)))
    c.drawRect(skia.Rect.MakeLTRB(bx - 50, BED_Y + 10, bx + 110, BED_Y + 34), P(INK, stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(bx - 60, BED_Y - 60, bx - 48, G), P((120, 90, 70)))
    c.drawLine(bx + 105, BED_Y + 34, bx + 105, G, P(INK, stroke=5))
    # clothes still on the chair (he never got dressed)
    c.drawRect(skia.Rect.MakeLTRB(118, G - 64, 152, G - 58), P((120, 90, 70))); c.drawLine(122, G - 58, 122, G, P(INK, stroke=3)); c.drawLine(148, G - 58, 148, G, P(INK, stroke=3))
    c.drawLine(150, G - 58, 150, G - 110, P(INK, stroke=3))
    if t < 7.7 or t >= LOOP0:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(120, G - 80, 150, G - 62), 4, 4), P((80, 110, 170)))     # jeans
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(126, G - 96, 148, G - 80), 4, 4), P((230, 120, 90)))     # shirt
    # café
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((238, 214, 178)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 120, 700, G), P((150, 100, 70)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((120, 84, 60)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT + 60, G - 360, SPLIT + 200, G - 200), P((120, 160, 200)))      # window: evening darkens
    dusk = seg(t, LAPSE0, LAPSE1) * (1 - seg(t, LOOP0, LOOP0 + 0.1))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT + 60, G - 360, SPLIT + 200, G - 200), P((40, 40, 80), 0.7 * dusk))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT + 60, G - 360, SPLIT + 200, G - 200), P((110, 80, 55), stroke=6))
    # wall clock
    cx, cy = 400, G - 330
    c.drawCircle(cx, cy, 30, P((250, 248, 240))); c.drawCircle(cx, cy, 30, P(INK, stroke=4))
    m = 75 * seg(t, LAPSE0, LAPSE1) if t < TURN else 75
    if t >= LOOP0: m = 0
    am = math.radians(m * 6 - 90); ah = math.radians((7 + m / 60) * 30 - 90)
    c.drawLine(cx, cy, cx + 22 * math.cos(am), cy + 22 * math.sin(am), P(INK, stroke=3))
    c.drawLine(cx, cy, cx + 14 * math.cos(ah), cy + 14 * math.sin(ah), P(INK, stroke=4))
    # table + chair
    c.drawRect(skia.Rect.MakeLTRB(TABLE_X - 44, G - 82, TABLE_X + 44, G - 74), P((110, 74, 50)))
    c.drawLine(TABLE_X, G - 74, TABLE_X, G, P(INK, stroke=5)); c.drawLine(TABLE_X - 20, G, TABLE_X + 20, G, P(INK, stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(SX - 8, CHAIR_Y + 2, SX + 34, CHAIR_Y + 8), P((110, 74, 50)))
    c.drawLine(SX + 32, CHAIR_Y + 8, SX + 32, CHAIR_Y - 60, P(INK, stroke=4)); c.drawLine(SX - 4, CHAIR_Y + 8, SX - 4, G, P(INK, stroke=4)); c.drawLine(SX + 30, CHAIR_Y + 8, SX + 30, G, P(INK, stroke=4))
    # coffee cups pile up
    for i in range(cups(t)):
        x = TABLE_X + 26 - i * 14
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 6, G - 96, x + 6, G - 82), 2, 2), P((250, 250, 250)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 6, G - 96, x + 6, G - 82), 2, 2), P(INK, stroke=1.5))
    if TURN + 0.5 <= t < LOOP0:                                              # money + note on the empty table
        c.drawRect(skia.Rect.MakeLTRB(TABLE_X - 30, G - 86, TABLE_X - 8, G - 82), P((120, 190, 120)))
        c.drawRect(skia.Rect.MakeLTRB(TABLE_X - 6, G - 90, TABLE_X + 10, G - 82), P((255, 240, 140)))
    # café door on the right
    c.drawRect(skia.Rect.MakeLTRB(470, G - 230, 530, G), P((140, 96, 62))); c.drawRect(skia.Rect.MakeLTRB(470, G - 230, 530, G), P(INK, stroke=3))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def phone(c, j, glow):
    hx, hy = j["hand_f"]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(hx - 5, hy - 14, hx + 5, hy + 2), 2, 2), P((30, 30, 36)))
    if glow > 0: c.drawCircle(hx, hy - 6, 26, P((150, 200, 255), 0.4 * glow, blur=10))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save()
    if t < 8.0: c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    hx, hy, hp, hm, hf = him(t)
    jh = figure(c, hx, hy, hp, s=S, facing=hf, body=H_BODY, rim=((150, 190, 255), 0.6), light=lo, mode=hm)
    if t < 7.8 or t >= LOOP0: phone(c, jh, 1.0 if taps(t) else 0.5)
    c.restore()
    sx_, sy_, sp_, sm_, sf_, sv_ = her(t)
    je = figure(c, sx_, sy_, sp_, s=S, facing=sf_, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode=sm_) if sv_ else {"head": (480, G - 120)}
    if sv_ and (t < 0.9 or t >= 12.25): phone(c, je, 1.0)                     # her phone buzzes (frame 0 / loop)
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "ON MY WAY (STILL HOME)", GREY, size=26, a=na)
        chip(c, 780, 720, "ACTUALLY LEAVES", AMBER, size=28, a=na)
    vignette(c, 0.26)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        chip(c, 520, 640, clock(t) + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or TURN <= t < 9.6 else (255, 240, 210), size=34 + 16 * lapse)
    if t < 9.6:
        pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
        chip(c, 250, 545, f"'ON MY WAY' x{texts(t)}" if t < TURN else "STILL HOME", GREY if t < TURN else RED, size=32, pop=pop)
        chip(c, 780, 545, f"WAITING {waited(t)} MIN" if t < TURN else "WAITED 75 MIN", AMBER, size=32, pop=pop)
    if t < 0.9 or t >= 12.0:                                                 # the text arriving on her side
        a = 1 - seg(t, 0.6, 0.9) if t < 0.9 else seg(t, 12.0, 12.1)
        chip(c, 780, 900, "HIM: ON MY WAY!", (120, 190, 255), size=30, a=a, pop=1 + 0.2 * (1 - seg(t, 0.0, 0.2)) if t < 0.9 else 1.0)
    if 8.9 <= t < 9.6:
        a = seg(t, 8.9, 9.05) * (1 - seg(t, 9.45, 9.6))
        chip(c, 540, 800, "NOTE: WAS HERE. 75 MIN.", (255, 240, 140), size=30, a=a, pop=1 + 0.2 * (1 - seg(t, 8.9, 9.1)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["sfx", 0.1, "tone-step-1", -8]]                 # BZZT – text sent (frame 0)
    ev += [["sfx", LAPSE0 + 0.35 + i * 0.9, "pop-small-in", -12] for i in range(3)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -6], ["thud", TURN + 0.4], ["sfx", 7.3, "whoosh-medium-soft", -10],
           ["sfx", 7.6, "whoosh-fast-medium", -8], ["sfx", 8.95, "data-decrease-short", -10],
           ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.3, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge53_OnMyWay_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep53_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.2, 10.6, 11.7, 12.2, 12.45])
