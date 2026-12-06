"""Episode 50 v2 (TikTok: Part 47): "ONE MORE EPISODE" vs GOES TO BED – promised by Part 46 ("the 'one more episode' guy").
Sleep/discipline topic (shareable: everyone has binged). Split screen: left his bed with a laptop, right her bed. Retention-Standard v2.
Frame 0 (climax first): CLICK – "NEXT EPISODE ▶" pops on his laptop, he hits it, the screen flashes.
Time-lapse 11 PM → 3 AM: EPISODES 1 → 7 on his side; her lamp goes off at 11, SLEEP 0 → 4 H (blanket, Zzz).
TURN 6.4 s: 7:00 AM – both alarms. She sits up fresh and stretches (SLEEP 8 H); he slaps snooze, pillow over the head (SLEEP 4 H).
Second turn: she heads out for a run; he drags himself up like a zombie.
Loop: whip cut – 11 PM, "NEXT EPISODE ▶" pops again … and this time he closes the laptop."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 47                     # TikTok part number (internal episode 50)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # 11 PM -> 3 AM
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 40
SX = 300
BED_Y = G - 60
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same night. Same alarm.\nWho wakes up fine?"
CTA = "Part 48 next:\nthe roommate who 'borrows' your hoodie"
END_TXT = "The next episode can wait. Your morning can't."
TALK = [(1.0, "h", "Just one more."), (6.9, "h", "Five more minutes..."), (8.3, "s", "Morning! Run?")]


def clock(t):
    if t >= LOOP0: return "11:00 PM"
    if t >= TURN: return "7:00 AM"
    m = int(240 * seg(t, LAPSE0, LAPSE1))
    h = 11 + m // 60
    return f"{h if h <= 12 else h - 12}:{m % 60:02d} {'PM' if h < 12 else 'AM'}"


def episodes(t): return 1 + int(6 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 7
def her_sleep(t): return int(4 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 8


LAPTOP_SIT = dict(sit(0), lean=10, head=16, arm_f=55, elb_f=70, arm_b=50, elb_b=75)
CLICK = dict(sit(0), lean=16, head=14, arm_f=70, elb_f=30, arm_b=50, elb_b=75)
STRETCH = dict(stand(), lean=-6, head=-14, arm_f=165, elb_f=12, arm_b=-165, elb_b=12)


def him(t):
    """(x, y, pose, mode, visible)"""
    if t >= LOOP0:
        k = seg(t, 12.0, 12.45)
        return (HX, BED_Y, mix(LAPTOP_SIT, CLICK, k), "hip", True)
    if t < TURN:
        clk = (t < 0.35) or any(LAPSE0 + i * 0.43 <= t < LAPSE0 + i * 0.43 + 0.15 for i in range(7))
        return (HX, BED_Y, CLICK if clk else dict(LAPTOP_SIT, head=16 + 6 * seg(t, LAPSE0, LAPSE1)), "hip", True)
    if t < 9.4: return (HX, BED_Y, None, "hip", False)                     # under the blanket, pillow over the head
    k = seg(t, 9.4, 10.2)                                                  # drags himself up like a zombie
    return (lerp(HX, HX + 60, k), lerp(BED_Y, G - 126, min(1, k * 1.5)) if k < 0.66 else G - 126,
            mix(sit(0), dict(slump(), arm_f=80, elb_f=10, arm_b=75, elb_b=10), k), "hip", True)


def her(t):
    if t < 1.8 or t >= LOOP0: return (SX, BED_Y, dict(sit(0), lean=4, head=14, arm_f=50, elb_f=80, arm_b=46, elb_b=84), "hip", True)   # reading
    if t < TURN: return (SX, BED_Y, None, "hip", False)                     # asleep under the blanket
    if t < 7.2:
        k = seg(t, TURN, 6.9)                                              # sits up, stands, stretches
        return (SX, lerp(BED_Y, G - 126, k), mix(sit(0), STRETCH, k), "hip", True)
    if t < 8.2: return (SX, G - 126, STRETCH, "hip", True)
    if t < 9.4: return (SX, G, offer(), "feet", True)
    return (lerp(SX, 420, seg(t, 9.6, 11.0)), G, run(t * 12), "feet", True)   # out for a run


# ------------------------------------------------------------------ world
def rooms(c, t):
    day = seg(t, TURN - 0.1, TURN + 0.2) * (1 - seg(t, LOOP0, LOOP0 + 0.1))
    for x0, x1 in ((-300, SPLIT), (SPLIT, 700)):
        c.drawRect(skia.Rect.MakeLTRB(x0, G - 900, x1, G), P(lerpc((44, 42, 70), (240, 226, 196), day)))
        c.drawRect(skia.Rect.MakeLTRB(x0, G, x1, G + 500), P(lerpc((70, 60, 58), (180, 150, 115), day)))
    for wx in (-40, 220):                                                 # windows: moon → sun
        c.drawRect(skia.Rect.MakeLTRB(wx, G - 330, wx + 80, G - 230), P(lerpc((20, 22, 50), (160, 210, 240), day)))
        c.drawRect(skia.Rect.MakeLTRB(wx, G - 330, wx + 80, G - 230), P((130, 100, 70), stroke=5))
        if day < 0.5: c.drawCircle(wx + 55, G - 305, 9, P((240, 240, 210)))
        else: c.drawCircle(wx + 55, G - 305, 11, P((255, 220, 120)))
    for bx in (HX, SX):                                                   # beds
        c.drawRect(skia.Rect.MakeLTRB(bx - 50, BED_Y + 10, bx + 110, BED_Y + 34), P((230, 230, 240)))
        c.drawRect(skia.Rect.MakeLTRB(bx - 50, BED_Y + 10, bx + 110, BED_Y + 34), P(INK, stroke=2))
        c.drawRect(skia.Rect.MakeLTRB(bx - 60, BED_Y - 60, bx - 48, G), P((120, 90, 70)))
        c.drawLine(bx + 105, BED_Y + 34, bx + 105, G, P(INK, stroke=5))
    lamp = (1 - seg(t, 1.7, 1.85)) if t < TURN else (1.0 if t >= LOOP0 else 0)                      # her bedside lamp
    c.drawCircle(SX - 75, BED_Y - 60, 10, P((255, 220, 140), 0.3 + 0.7 * lamp))
    if lamp > 0: c.drawCircle(SX - 75, BED_Y - 60, 50, P((255, 210, 120), 0.3 * lamp, blur=16))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))


def blanket_lump(c, x, col, t, pillow=False):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 30, BED_Y - 24, x + 105, BED_Y + 12), 16, 16), P((90, 120, 190)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 30, BED_Y - 24, x + 105, BED_Y + 12), 16, 16), P(INK, stroke=2.5))
    c.drawCircle(x - 30, BED_Y - 18, 14, P(col)); c.drawCircle(x - 30, BED_Y - 18, 14, P(INK, stroke=2.5))
    if pillow:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 54, BED_Y - 42, x - 6, BED_Y - 22), 8, 8), P((245, 245, 250)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - 54, BED_Y - 42, x - 6, BED_Y - 22), 8, 8), P(INK, stroke=2))


def laptop(c, x, y, glow):
    c.drawRect(skia.Rect.MakeLTRB(x - 20, y - 4, x + 20, y), P((60, 60, 70)))
    c.drawLine(x + 20, y - 2, x + 10, y - 34, P((60, 60, 70), stroke=4))
    if glow > 0: c.drawCircle(x + 6, y - 20, 40, P((150, 190, 255), 0.35 * glow, blur=14))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    hx, hy, hp, hm, hv = him(t)
    if hv: jh = figure(c, hx, hy, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.6), light=lo, mode=hm)
    else:
        blanket_lump(c, HX + 10, H_BODY, t, pillow=True); jh = {"head": (HX - 20, BED_Y - 18), "hand_f": (HX, BED_Y)}
    if t < TURN or t >= LOOP0:
        flash = 1.0 if t < 0.25 or t > 12.3 else 0.6 + 0.3 * abs(math.sin(t * 5))
        laptop(c, HX + 60, BED_Y - 6, flash)
    sx_, sy_, sp_, sm_, sv_ = her(t)
    if sv_: je = figure(c, sx_, sy_, sp_, s=S, facing=-1 if (t < TURN or t >= LOOP0) else 1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode=sm_)
    else:
        blanket_lump(c, SX + 10, S_BODY, t); je = {"head": (SX - 20, BED_Y - 18)}
        for i in range(3):
            k = ((t * 0.8 + i * 0.33) % 1)
            text(c, "z", SX - 30 - 18 * k, BED_Y - 40 - 50 * k, F_CAP, 14 + 10 * k, (230, 230, 255), 1 - k)
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "ONE MORE EPISODE", GREY, size=28, a=na)
        chip(c, 760, 720, "GOES TO BED", AMBER, size=28, a=na)
    vignette(c, 0.28)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        chip(c, 520, 640, clock(t) + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or TURN <= t < 9.6 else (255, 240, 210), size=34 + 16 * lapse)
    if t < 9.6:
        chip(c, 250, 545, f"EPISODES {episodes(t)}" if t < TURN else "HIS SLEEP 4 H", GREY if t < TURN else RED, size=32,
             pop=1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5))
        chip(c, 760, 545, f"HER SLEEP {her_sleep(t)} H", AMBER, size=32)
    if t < 0.9 or t >= 12.0:                                               # the autoplay pop-up
        a = 1 - seg(t, 0.6, 0.9) if t < 0.9 else seg(t, 12.0, 12.1)
        chip(c, 300, 900, "NEXT EPISODE IN 5 >", (120, 190, 255), size=32, a=a, pop=1 + 0.2 * (1 - seg(t, 0.0, 0.2)) if t < 0.9 else 1.0)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["sfx", 0.05, "whoosh-fast-medium", -10]]     # CLICK next episode (frame 0)
    ev += [["sfx", LAPSE0 + i * 0.43, "pop-small-in", -14] for i in range(7)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-ding-high", -4], ["sfx", TURN + 0.3, "tone-ding-high", -6], ["sfx", TURN + 0.6, "tone-ding-high", -8],
           ["thud", 7.0], ["sfx", 9.6, "whoosh-fast-medium", -10], ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.3, "pop-medium-in", -10],
           ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge50_OneMoreEp_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep50_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.4, 9.8, 10.6, 11.7, 12.2, 12.45])
