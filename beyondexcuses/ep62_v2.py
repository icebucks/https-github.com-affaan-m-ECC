"""Episode 62 v2 (TikTok: Part 59): "I'LL READ IT LATER" vs READS THE FINE PRINT – promised by Part 58 ("the 'I'll read it
later' guy").  Money/subscription topic (no earlier fine-print / subscription episode – checked with grep).
Split screen: two rooms with standing desks + laptops (same layout family as ep60), wall calendar MONTH 1 -> 12.
Frame 0 (climax first): both sign up for the same "FREE TRIAL". He clicks I AGREE without reading (chip "TERMS? → I AGREE"),
her screen scrolls the terms, one red line ("$49.99/MO AFTER 7 DAYS") gets highlighted and she cancels in time.
Time-lapse MONTH 1 -> 12: every month a receipt gets pinned on his wall + chip "CHARGED −$49.99" next to his laptop.
TURN 6.4: bank statements (screen insets): his "12 × $49.99 = −$599.88", hers "$0.00 ✓".  He: "...I agreed to THAT?!"
She: "Read it. Today."  Second turn: he scrolls the terms with a magnifying glass and hits CANCEL (SUBSCRIPTION: CANCELLED ✓).
Loop: whip cut back to MONTH 1 / FREE TRIAL.  Chips on y 545, nothing readable right of screen x ~900."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 59                     # TikTok part number (internal episode 62)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
N_M = 12
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 10
SX = 222
DY = G - 190
HR = L["head"] * S * 1.3
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same free trial.\nWho paid $600?"
CTA = "Part 60 next:\nthe 'I don't need sunscreen' guy"
END_TXT = "Read it. Today."
TALK = [(1.0, "h", "I'll read it later."), (6.95, "h", "...I agreed to THAT?!"), (8.0, "s", "Read it. Today.")]

TYPE = dict(stand(), lean=4, head=8)
SHOCK = dict(stand(), lean=-6, head=-8, arm_f=30, elb_f=60, arm_b=30, elb_b=60)
LOOK = dict(stand(), lean=10, head=14)


def month(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    if t >= LAPSE1: return N_M
    return 1 + min(N_M - 1, int(N_M * seg(t, LAPSE0, LAPSE1)))


def tick(t):
    if t < 0.6: return 1 - seg(t, 0.0, 0.6)
    if t >= 12.0: return seg(t, 12.0, 12.4)
    if LAPSE0 <= t < LAPSE1:
        u = N_M * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 2.0)
    return 0.0


def _hands(pose):
    surf = skia.Surface(8, 8); j = figure(surf.getCanvas(), 0, G, pose, s=S, facing=1)
    if getattr(lib, "FIG_LOG", None) is not None: lib.FIG_LOG.clear()
    return j["hand_f"], j["hand_b"]


SHOCK_F, SHOCK_B = _hands(SHOCK)


def keys(x0, t, ph):
    kx = x0 + 62
    return ((kx + 4 + 3 * math.sin(t * 17 + ph), DY - 6 - 2.5 * abs(math.sin(t * 9 + ph))),
            (kx - 6 + 3 * math.sin(t * 15 + ph + 1.3), DY - 6 - 2.5 * abs(math.sin(t * 8 + ph + 0.7))))


def mag_pt(t):
    """magnifier hand (world): slides along under the screen, then taps CANCEL at 10.4"""
    x = HX + 70 + 18 * seg(t, 9.2, 10.2) + 3 * math.sin(t * 5) * (t < 10.2)
    y = DY - 14 - 6 * seg(t, 10.2, 10.4) + 6 * seg(t, 10.45, 10.6)
    return (x, y)


def his(t):
    kf, kb = keys(HX, t, 0.0)
    if t < TURN or t >= LOOP0: return TYPE, {"f": kf, "b": kb}
    k = seg(t, TURN, TURN + 0.25)
    sf = (HX + SHOCK_F[0], SHOCK_F[1]); sb = (HX + SHOCK_B[0], SHOCK_B[1])
    if t < TURN + 0.25:
        return mix(TYPE, SHOCK, k), {"f": (lerp(kf[0], sf[0], k), lerp(kf[1], sf[1], k)), "b": (lerp(kb[0], sb[0], k), lerp(kb[1], sb[1], k))}
    if t < 8.9:
        w = 4 * math.sin(t * 13) * seg(t, 6.9, 7.1) * (1 - seg(t, 8.5, 8.9))
        p = dict(SHOCK); p["head"] = p["head"] + 2 * w
        return p, {"f": (sf[0] + w, sf[1]), "b": (sb[0], sb[1] - w)}
    k = seg(t, 8.9, 9.2); m = mag_pt(t)
    return mix(SHOCK, LOOK, k), {"f": (lerp(sf[0], m[0], k), lerp(sf[1], m[1], k)), "b": (lerp(sb[0], kb[0], k), lerp(sb[1], kb[1], k))}


def her(t):
    kf, kb = keys(SX, t, 2.0)
    if TURN <= t < LOOP0:
        return mix(TYPE, dict(stand(), lean=-2, head=2), seg(t, TURN, TURN + 0.3)), {"f": kf, "b": kb}
    return TYPE, {"f": kf, "b": kb}


def cancelled(t): return 10.4 <= t < LOOP0


# ------------------------------------------------------------------ world
def calendar(c, x, y, t):
    w, h = 64, 72
    c.drawRect(skia.Rect.MakeXYWH(x + 3, y + 4, w, h), P((0, 0, 0), 0.18))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P((250, 248, 240)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, 18), P((70, 120, 215)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(INK, stroke=2.5))
    text(c, "MONTH", x + w / 2, y + 14, F_CAP, 12, WHITE)
    text(c, str(month(t)), x + w / 2, y + 52 - 6 * tick(t), F_CAP, 30, INK)


def receipts(c, t):
    """one receipt per month pinned on his wall (left of the calendar)"""
    n = month(t) if (t < LOOP0) else 0
    if t < LAPSE0: n = 0
    for i in range(n):
        x = -34 + (i % 4) * 30 + (i // 4) * 4; y = G - 392 + (i // 4) * 40 + 3 * math.sin(i * 1.7)
        rot = 6 * math.sin(i * 2.3)
        c.save(); c.translate(x, y); c.rotate(rot)
        c.drawRect(skia.Rect.MakeXYWH(-11, 0, 22, 32), P((252, 250, 244))); c.drawRect(skia.Rect.MakeXYWH(-11, 0, 22, 32), P(INK, stroke=1.4))
        for k in range(3): c.drawRect(skia.Rect.MakeXYWH(-7, 7 + k * 5, 14 - 3 * k, 2), P((170, 170, 176)))
        c.drawRect(skia.Rect.MakeXYWH(-7, 24, 14, 4), P((220, 60, 50)))
        c.drawCircle(0, 2, 2.6, P((220, 60, 50)))
        c.restore()


def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((205, 200, 192)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 24, SPLIT, G - 18), P((175, 150, 120)))
    calendar(c, 96, G - 380, t)
    receipts(c, t)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((232, 226, 210)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((165, 130, 100)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 24, 700, G - 18), P((190, 165, 130)))
    calendar(c, 262, G - 380, t)


def desk(c, x0):
    a, b = x0 + 30, x0 + 142
    for lx in (a + 6, b - 10):
        c.drawRect(skia.Rect.MakeLTRB(lx, DY, lx + 5, G), P((90, 70, 55)))
    c.drawRect(skia.Rect.MakeLTRB(a, DY, b, DY + 7), P((150, 112, 80))); c.drawRect(skia.Rect.MakeLTRB(a, DY, b, DY + 7), P(INK, stroke=2))


def laptop(c, x0, t, mode):
    """mode: 'his' or 'hers' – the trial sign-up screen"""
    bx0, bx1 = x0 + 52, x0 + 122
    sx0, sx1, sy0, sy1 = x0 + 72, x0 + 122, DY - 50, DY - 7
    c.drawRect(skia.Rect.MakeLTRB(bx0, DY - 4, bx1, DY), P((170, 176, 190))); c.drawRect(skia.Rect.MakeLTRB(bx0, DY - 4, bx1, DY), P(INK, stroke=1.6))
    c.drawRect(skia.Rect.MakeLTRB(sx0 - 2, sy0 - 2, sx1 + 2, sy1 + 2), P((60, 64, 78))); c.drawRect(skia.Rect.MakeLTRB(sx0 - 2, sy0 - 2, sx1 + 2, sy1 + 2), P(INK, stroke=1.6))
    c.drawRect(skia.Rect.MakeLTRB(sx0, sy0, sx1, sy1), P((240, 244, 250)))
    c.drawRect(skia.Rect.MakeLTRB(sx0, sy0, sx1, sy0 + 8), P((120, 90, 220)))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(sx0, sy0 + 8, sx1, sy1))
    scroll = 0.0
    if mode == "hers" and (t < 1.6 or t >= LOOP0): scroll = 22 * seg(t % LOOP0 if t < LOOP0 else t - LOOP0, 0.2, 1.4)
    elif mode == "hers": scroll = 22
    if mode == "his" and 9.2 <= t < LOOP0: scroll = 22 * seg(t, 9.2, 10.2)
    for k in range(9):                                       # terms text lines
        y = sy0 + 11 + k * 4.2 - scroll
        red = (k == 6)
        c.drawRect(skia.Rect.MakeXYWH(sx0 + 4, y, 40 - (k * 7) % 13, 1.8), P((220, 60, 50) if red else (160, 164, 176)))
        if red and ((mode == "hers" and (t >= 1.0 or t < LOOP0 and t >= 1.0)) or (mode == "his" and 10.0 <= t < LOOP0)):
            c.drawRect(skia.Rect.MakeXYWH(sx0 + 2, y - 1.6, 46, 5), P((255, 220, 60), 0.55))
    c.restore()
    # button row
    if mode == "his":
        if cancelled(t): lab, col = "CANCELLED", (60, 170, 90)
        elif 9.2 <= t < LOOP0: lab, col = "CANCEL", (220, 60, 50)
        else: lab, col = "I AGREE", (120, 90, 220)
    else:
        lab, col = ("CANCELLED", (60, 170, 90)) if (1.3 <= t < LOOP0 or t >= LOOP0 + 1.3) else ("I AGREE", (120, 90, 220))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(sx0 + 8, sy1 - 9, sx1 - 8, sy1 - 2), 2, 2), P(col))


def magnifier(c, p):
    x, y = p
    cx, cy = x + 12, y - 26
    c.drawLine(x, y, cx - 5, cy + 5, P((90, 60, 40), stroke=4))
    c.drawCircle(cx, cy, 10, P((200, 230, 255), 0.35)); c.drawCircle(cx, cy, 10, P(INK, stroke=2.6))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def inset(c, cx, cy, t0, t, ok):
    if t < t0: return
    u = seg(t, t0, t0 + 0.25); a = u * (1 - seg(t, 9.55, 9.8))
    if a <= 0: return
    sc = 0.6 + 0.4 * back(clamp((t - t0) / 0.3))
    c.save(); c.translate(cx, cy); c.scale(sc, sc)
    W, H = 300, 210
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 8, -H / 2 + 10, W, H), 16, 16), P((0, 0, 0), 0.25 * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 16, 16), P((248, 246, 240), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 16, 16), P(INK, a, stroke=4))
    text(c, "BANK STATEMENT", 0, -H / 2 + 36, F_CAP, 24, (110, 110, 120), a)
    k = back(clamp((t - t0 - 0.2) / 0.25))
    if ok:
        text(c, "TRIAL: CANCELLED", 0, -10, F_CAP, 26, (60, 60, 70), a)
        c.save(); c.scale(k, k); text(c, "$0.00", 0, 62, F_CAP, 64, (40, 150, 80), a); c.restore()
    else:
        text(c, "12 × $49.99", 0, -10, F_CAP, 30, (60, 60, 70), a)
        c.save(); c.scale(k, k); text(c, "-$599.88", 0, 62, F_CAP, 64, (220, 50, 40), a); c.restore()
    c.restore()


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    desk(c, HX); laptop(c, HX, t, "his")
    hp, hr = his(t)
    jh = figure(c, HX, G, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, reach=hr)
    if 9.0 <= t < LOOP0: magnifier(c, jh["hand_f"])
    c.restore()
    desk(c, SX); laptop(c, SX, t, "hers")
    sp, sr = her(t)
    je = figure(c, SX, G, sp, s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, reach=sr)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 225, 225), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "I'LL READ IT LATER", GREY, size=28, a=na)
        chip(c, 735, 1290, "READS THE FINE PRINT", AMBER, size=28, a=na)
    pop_a = tick(t) if (t < TURN or t >= LOOP0) else 0.0
    if pop_a > 0.05:
        lx, ly = to_screen((HX + 97, DY - 66))
        chip(c, lx, ly, "TERMS? → I AGREE" if (t < LAPSE0 or t >= LOOP0) else "CHARGED -$49.99", RED, size=26, a=min(1.0, pop_a * 1.6))
    vignette(c, 0.24)
    inset(c, 295, 780, TURN, t, False)
    inset(c, 735, 780, TURN + 0.15, t, True)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 540, 1190, "MONTH 12 · BANK STATEMENT", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            chip(c, 540, 1190, f"MONTH {month(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0:
        m = month(t) if t < LOOP0 else 1
        chip(c, 250, 545, "FREE TRIAL" if m == 1 else f"PAID: ${49.99 * m:,.2f}", GREY, size=30)
        chip(c, 760, 545, "READING TERMS…" if (t < 1.3 or t >= LOOP0) else "CANCELLED IN TIME ✓", AMBER, size=30)
    elif t < 8.9:
        chip(c, 250, 545, "-$599.88 · NEVER USED IT", RED, size=30, pop=pop)
        chip(c, 760, 545, "$0 · CANCELLED ✓", AMBER, size=30, pop=pop)
    else:
        chip(c, 250, 545, "SUBSCRIPTION: CANCELLED ✓" if cancelled(t) else "READING THE TERMS…", AMBER if cancelled(t) else GREY, size=30, a=ca,
             pop=1 + 0.25 * (1 - seg(t, 10.4, 10.65)) * (10.4 <= t < 10.65))
        chip(c, 760, 545, "$0 · CANCELLED ✓", AMBER, size=30, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2))
            hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1020, txt, a, "speech",
                   tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15], ["sfx", 1.3, "tone-ding-high", -14]]
    ev += [["sfx", LAPSE0 + i * (LAPSE1 - LAPSE0) / N_M, "pop-small-in", -15] for i in range(0, N_M, 2)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.2, "boom-hit-medium", -10], ["sfx", TURN + 0.35, "tone-ding-high", -12],
           ["sfx", 9.2, "whoosh-medium-soft", -12], ["sfx", 10.4, "tone-ding-high", -10],
           ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.0, "pop-medium-in", -10], ["text", END_T0]]
    return ev


def back(x):
    x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


if __name__ == "__main__":
    main("Folge62_ReadItLater_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep62_v2",
         [0.0, 0.4, 1.3, 3.0, 4.6, 6.0, 6.55, 6.9, 8.0, 9.4, 10.2, 10.6, 11.7, 12.3])
