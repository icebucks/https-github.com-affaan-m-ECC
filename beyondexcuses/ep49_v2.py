"""Episode 49 v2 (TikTok: Part 46): SPOILS EVERY SHOW vs KEEPS IT QUIET – promised by Part 45 ("the friend who spoils every show").
SHAREABLE topic (roommates/couples/friends). Couch, TV on the right, side view. Retention-Standard v2.
Frame 0 (climax first): POP – he points at the TV: "He dies!" – her popcorn flies out of the bowl.
Time-lapse EPISODE 1 → EPISODE 10: every episode another spoiler (SPOILERS 1 → 23); she has seen it all too and never says a word (SPOILERS 0).
TURN 6.4 s: the finale – she pauses, takes the remote and leaves: MOVIE NIGHT: CANCELLED. He sits alone, TV off.
Second turn: she comes back with a fresh bowl, hands it to him: "Eat. Don't talk." – he nods, mouth full.
Loop: she presses play – popcorn hops in the bowl, the TV flashes (= frame 0 layout)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 46                     # TikTok part number (internal episode 49)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # EPISODE 1 -> 10
END_T0 = 9.6
G = 1300
S = 1.5
K = 2.2
CAMX = 185
SEAT = G - 70
HX, SX = 48, 205
TV = (318, 372)                # TV screen x range (on a stand, right)
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same show. Same couch.\nWho ruins it?"
CTA = "Part 47 next:\nthe 'one more episode' guy"
END_TXT = "Some things are better unsaid."
TALK = [(1.0, "h", "Wait till he dies!"), (6.9, "h", "Wait, where are you going?"), (8.6, "s", "Eat. Don't talk.")]
SPOILS = [0.0] + [LAPSE0 + 0.1 + i * (LAPSE1 - LAPSE0 - 0.2) / 8 for i in range(9)]


def episode(t): return 1 + int(9 * seg(t, LAPSE0, LAPSE1)) if t < TURN else 10
def spoilers(t): return min(23, sum(1 for s0 in SPOILS if t >= s0) + (13 if t > LAPSE1 else int(13 * seg(t, LAPSE0, LAPSE1))))


POINT = dict(sit(0), lean=-4, head=-4, arm_f=95, elb_f=10, arm_b=30, elb_b=60)
WATCH_H = dict(sit(0), lean=4, head=2, arm_f=30, elb_f=60, arm_b=25, elb_b=70)
HOLD_BOWL = dict(sit(0), lean=6, head=6, arm_f=40, elb_f=70, arm_b=34, elb_b=74)
FACEPALM = dict(sit(0), lean=10, head=10, arm_f=40, elb_f=150, arm_b=34, elb_b=74)


def him(t):
    if t >= 11.6: return dict(WATCH_H, elb_f=60 + 10 * math.sin(t * 8))
    if t < TURN:
        pt = any(s0 - 0.05 <= t < s0 + 0.35 for s0 in SPOILS)
        return POINT if pt else WATCH_H
    if t < 9.4: return mix(WATCH_H, dict(sit(0), lean=-6, head=-6, arm_f=20, elb_f=40, arm_b=20, elb_b=40), seg(t, TURN, TURN + 0.3))
    if t < 10.0: return dict(sit(0), lean=6, head=4, arm_f=60, elb_f=40, arm_b=50, elb_b=45)     # takes the bowl
    return dict(sit(0), lean=4, head=8 * abs(math.sin(t * 3)), arm_f=40, elb_f=70 + 40 * abs(math.sin(t * 4)), arm_b=34, elb_b=74)   # eats, nods


def her_state(t):
    """(x, y, pose, facing, hip)"""
    if t < TURN:
        pt = any(s0 + 0.05 <= t < s0 + 0.5 for s0 in SPOILS[1:])
        return (SX, SEAT, FACEPALM if pt else HOLD_BOWL, 1, True)
    if t < 6.9:                                                            # stands up with the remote
        k = seg(t, TURN, 6.9)
        return (SX + 10 * k, lerp(SEAT, G - 126, k), mix(HOLD_BOWL, stand(), k), 1, True)
    if t < 7.8: return (lerp(SX + 10, 280, seg(t, 6.9, 7.7)), G, walk(t * 9), 1, False)   # leaves (behind the TV, right)
    if t < 8.2: return (280, G, stand(), lerp(1, -1, seg(t, 7.8, 8.1)), False)
    if t < 9.0: return (lerp(280, SX + 30, seg(t, 8.2, 8.9)), G, walk(t * 9), -1, False)     # comes back with a bowl
    if t < 10.0: return (SX + 30, G, offer(), -1, False)
    if t < 10.6:
        k = seg(t, 10.0, 10.5)
        return (lerp(SX + 30, SX, k), lerp(G - 126, SEAT, k), mix(stand(), HOLD_BOWL, k), lerp(-1, 1, seg(t, 10.0, 10.3)), True)
    if t < 11.6: return (SX, SEAT, HOLD_BOWL, 1, True)
    return (SX, SEAT, dict(HOLD_BOWL, arm_f=70, elb_f=30) if t < 12.0 else HOLD_BOWL, 1, True)   # presses play


# ------------------------------------------------------------------ world
def living(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, 700, G), P((70, 66, 96)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, 700, G + 500), P((96, 82, 76)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(20, G - 70, 240, G - 30), 12, 12), P((70, 110, 150)))      # couch
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, G - 130, 26, G - 30), 10, 10), P((60, 96, 135)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(20, G - 70, 240, G - 30), 12, 12), P(INK, stroke=3))
    c.drawLine(30, G - 30, 30, G, P(INK, stroke=5)); c.drawLine(230, G - 30, 230, G, P(INK, stroke=5))
    # TV
    on = not (TURN + 0.1 <= t < 11.65)
    c.drawRect(skia.Rect.MakeLTRB(330, G - 40, 360, G), P((50, 50, 60)))
    c.drawRect(skia.Rect.MakeLTRB(TV[0], G - 200, TV[1], G - 40), P((20, 20, 26)))
    if on:
        fl = 1.0 if (t < 0.3 or t > 12.2) else 0.5 + 0.3 * abs(math.sin(t * 4))
        c.drawRect(skia.Rect.MakeLTRB(TV[0] + 3, G - 196, TV[1] - 3, G - 44), P((120, 170, 230), 0.4 + 0.5 * fl))
        c.drawCircle((TV[0] + TV[1]) / 2, G - 120, 90, P((150, 190, 255), 0.25 * fl, blur=30))


def bowl(c, x, y, burst=0.0, t=0.0):
    pth = skia.Path(); pth.addArc(skia.Rect.MakeXYWH(x - 18, y - 16, 36, 24), 0, 180)
    c.drawPath(pth, P((220, 60, 60))); c.drawPath(pth, P(INK, stroke=2))
    for i in range(6):
        px = x - 12 + i * 5; py = y - 6 - 3 * (i % 2)
        if burst > 0:
            px += 30 * math.sin(i * 2.1) * burst; py -= 60 * burst - 40 * burst * burst * (1 + (i % 3) * 0.3)
        c.drawCircle(px, py, 4, P((255, 245, 210))); c.drawCircle(px, py, 4, P((200, 180, 120), stroke=1))


def to_screen(p): return (470 + (p[0] - CAMX) * K, 1500 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1500); c.scale(K, K); c.translate(-CAMX, -G)
    living(c, t)
    lo = (1, -0.6)
    jh = figure(c, HX, SEAT, him(t), s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.6), light=lo, mode="hip")
    x, y, p, f, hip = her_state(t)
    je = figure(c, x, y, p, s=S, facing=f, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, mode="hip" if hip else "feet")
    ex, ey = je["hand_f"]
    burst = (1 - seg(t, 0.0, 0.6)) if t < 0.6 else (seg(t, 12.1, 12.46) if t > 12.1 else 0)
    if t < TURN: bowl(c, ex, ey + 6, burst, t)
    elif 8.2 <= t < 10.0: bowl(c, ex, ey + 6)
    elif t >= 10.0 and t < 11.6: bowl(c, *jh["hand_f"]) if t < 11.6 else None
    elif t >= 11.6: bowl(c, ex, ey + 6, burst, t)
    if TURN <= t < 7.8:                                                    # remote in her hand
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(ex - 4, ey - 10, 8, 16), 2, 2), P((40, 40, 50)))
    c.restore()
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 720, "SPOILS EVERY SHOW", GREY, size=28, a=na)
        chip(c, 780, 720, "KEEPS IT QUIET", AMBER, size=28, a=na)
    vignette(c, 0.28)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6:
        lab = "FINALE" if t >= 5.4 else f"EPISODE {episode(t)}"
        chip(c, 520, 640, lab + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 or t >= 5.4 else (255, 240, 210), size=34 + 16 * lapse)
        chip(c, 250, 545, f"SPOILERS {spoilers(t)}", GREY if t < TURN else RED, size=32)
        chip(c, 780, 545, "SPOILERS 0", AMBER, size=32)
    for s0 in SPOILS[1:]:
        if s0 <= t < s0 + 0.3:
            chip(c, 300, 860, ["\"She's the killer!\"", "\"They break up!\"", "\"It was a dream!\"", "\"He comes back!\""][SPOILS.index(s0) % 4],
                 (120, 190, 255), size=30, a=seg(t, s0, s0 + 0.05) * (1 - seg(t, s0 + 0.22, s0 + 0.3)))
    if TURN + 0.2 <= t < 8.2:
        a = seg(t, TURN + 0.2, TURN + 0.3) * (1 - seg(t, 7.9, 8.2))
        chip(c, 470, 860, "MOVIE NIGHT: CANCELLED", RED, size=36, a=a, pop=1 + 0.3 * (1 - seg(t, TURN + 0.2, TURN + 0.45)))
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bx_ = clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700)
            bubble(c, bx_, 980, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "celebration-popper", -8], ["sfx", 0.05, "pop-large-in", -8]]     # POP – popcorn flies (frame 0)
    ev += [["sfx", s0, "pop-small-in", -12] for s0 in SPOILS[1:]]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["sfx", TURN, "tone-step-1", -8], ["thud", TURN + 0.15], ["sfx", 8.6, "pop-medium-in", -8],
           ["sfx", 12.1, "celebration-popper", -12], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge49_Spoiler_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep49_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.9, 7.6, 8.6, 9.4, 10.4, 11.4, 12.2, 12.45])
