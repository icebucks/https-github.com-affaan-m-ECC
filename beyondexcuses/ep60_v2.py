"""Episode 60 v2 (TikTok: Part 57): "I'LL BACK IT UP LATER" vs BACKS UP NOW – promised by Part 56 ("the 'I'll back it up
later' guy").  Tech topic (no earlier backup/laptop-photos episode – checked with grep).
Split screen: left his room, right hers – both at a standing desk with a laptop, a coffee cup on the desk; she has a small
external drive plugged in.  Wall calendars (MONTH) above head height, chips on y 545 (under hook line 2 / the CTA).
Retention-Standard v2.
Frame 0 (climax first): his laptop pops up "BACK UP?" and he clicks LATER; her drive blinks green (BACKED UP ✓).
Time-lapse MONTH 1 -> MONTH 12: photo count climbs 400 -> 4,800 on both screens, his backup popup gets dismissed every month.
TURN 6.4 s: the SAME accident in both rooms – the cup tips over, coffee floods the laptop, screens die (sparks).
He: "...ALL my photos?!" – she lifts her drive: 4,800 PHOTOS · SAFE ✓.  She: "Back it up. Today."
Second turn: he takes out his phone and starts a backup (progress chip -> BACKED UP ✓).
Loop: whip cut – MONTH 1, his popup again (= frame 0)."""
import math
from lib_v2 import *

T_END = 12.5
SHOWN = 57                     # TikTok part number (internal episode 60)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2      # MONTH 1 -> MONTH 12
N_M = 12
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 10
SX = 240
DY = G - 190                   # desk top
HR = L["head"] * S * 1.3
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same coffee spill.\nWho lost every photo?"
CTA = "Part 58 next:\nthe 'my passport is fine' guy"
END_TXT = "Back it up. Today."
TALK = [(1.0, "h", "I'll back it up later."), (6.95, "h", "...ALL my photos?!"), (8.0, "s", "Back it up. Today.")]

TYPE = dict(stand(), lean=4, head=8)
SHOCK = dict(stand(), lean=-6, head=-8, arm_f=30, elb_f=60, arm_b=30, elb_b=60)
PHONE = dict(stand(), lean=4, head=16, arm_f=62, elb_f=118, arm_b=10, elb_b=20)
HOLD = dict(stand(), lean=-2, head=2)


def month(t):
    if t < LAPSE0 or t >= LOOP0: return 1
    if t >= LAPSE1: return N_M
    return 1 + min(N_M - 1, int(N_M * seg(t, LAPSE0, LAPSE1)))


def tick(t):
    """pulse right after each new month; also frame 0 and the loop"""
    if t < 0.6: return 1 - seg(t, 0.0, 0.6)
    if t >= 12.0: return seg(t, 12.0, 12.4)
    if LAPSE0 <= t < LAPSE1:
        u = N_M * seg(t, LAPSE0, LAPSE1); f = u - int(u)
        return max(0.0, 1 - f * 2.0)
    return 0.0


def photos(t): return 400 * month(t)


def dead(t): return TURN <= t < LOOP0


def _hands(pose):
    surf = skia.Surface(8, 8); j = figure(surf.getCanvas(), 0, G, pose, s=S, facing=1)
    if getattr(lib, "FIG_LOG", None) is not None: lib.FIG_LOG.clear()
    return j["hand_f"], j["hand_b"]


SHOCK_F, SHOCK_B = _hands(SHOCK)
HOLD_F, _ = _hands(HOLD)


def keys(x0, t, ph):
    """typing hands on the keyboard (world points)"""
    kx = x0 + 62
    return ((kx + 4 + 3 * math.sin(t * 17 + ph), DY - 6 - 2.5 * abs(math.sin(t * 9 + ph))),
            (kx - 6 + 3 * math.sin(t * 15 + ph + 1.3), DY - 6 - 2.5 * abs(math.sin(t * 8 + ph + 0.7))))


def his(t):
    """(pose, reach)"""
    kf, kb = keys(HX, t, 0.0)
    if t < TURN or t >= LOOP0: return TYPE, {"f": kf, "b": kb}
    k = seg(t, TURN, TURN + 0.25)
    if t < TURN + 0.25:
        sf = (HX + SHOCK_F[0], SHOCK_F[1]); sb = (HX + SHOCK_B[0], SHOCK_B[1])
        return mix(TYPE, SHOCK, k), {"f": (lerp(kf[0], sf[0], k), lerp(kf[1], sf[1], k)), "b": (lerp(kb[0], sb[0], k), lerp(kb[1], sb[1], k))}
    if t < 8.9: return SHOCK, None
    return mix(SHOCK, PHONE, seg(t, 8.9, 9.25)), None


DRIVE = (SX + 40, DY - 4)          # drive centre on the desk


def her(t):
    """(pose, reach, drive position or None if on the desk)"""
    kf, kb = keys(SX, t, 2.0)
    up = (SX + 46, G - 228)        # drive held up at chest height, in front of her
    if t < TURN or t >= LOOP0: return TYPE, {"f": kf, "b": kb}, None
    if t < 7.0:                    # shocked too, hands stay at the keyboard (smaller reaction)
        return mix(TYPE, HOLD, seg(t, TURN, TURN + 0.3)), {"f": kf, "b": kb}, None
    if t < 7.3:                    # reach down to the drive
        k = seg(t, 7.0, 7.3); return HOLD, {"f": (lerp(kf[0], DRIVE[0], k), lerp(kf[1], DRIVE[1] - 4, k)), "b": kb}, None
    if t < 7.65:                   # lift it
        k = seg(t, 7.3, 7.65); p = (lerp(DRIVE[0], up[0], k), lerp(DRIVE[1] - 4, up[1], k)); return HOLD, {"f": p, "b": kb}, p
    if t < 11.0:
        bob = 3 * math.sin((t - 7.65) * 4)
        p = (up[0], up[1] + bob); return HOLD, {"f": p, "b": kb}, p
    if t < 11.35:                  # put it back
        k = seg(t, 11.0, 11.35); p = (lerp(up[0], DRIVE[0], k), lerp(up[1], DRIVE[1] - 4, k)); return HOLD, {"f": p, "b": kb}, p
    k = seg(t, 11.35, 11.6)
    return mix(HOLD, TYPE, k), {"f": (lerp(DRIVE[0], kf[0], k), lerp(DRIVE[1] - 4, kf[1], k)), "b": kb}, None


def backup_pct(t): return int(100 * seg(t, 9.1, 10.9)) if 9.1 <= t < LOOP0 else 0


# ------------------------------------------------------------------ world
def calendar(c, x, y, t):
    w, h = 64, 72
    c.drawRect(skia.Rect.MakeXYWH(x + 3, y + 4, w, h), P((0, 0, 0), 0.18))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P((250, 248, 240)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, 18), P((70, 120, 215)))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(INK, stroke=2.5))
    text(c, "MONTH", x + w / 2, y + 14, F_CAP, 12, WHITE)
    text(c, str(month(t)), x + w / 2, y + 52 - 6 * tick(t), F_CAP, 30, INK)


def rooms(c, t):
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 900, SPLIT, G), P((205, 200, 192)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G, SPLIT, G + 500), P((150, 120, 96)))
    c.drawRect(skia.Rect.MakeLTRB(-300, G - 24, SPLIT, G - 18), P((175, 150, 120)))
    calendar(c, 96, G - 380, t)
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 900, 700, G), P((232, 226, 210)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G, 700, G + 500), P((165, 130, 100)))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT, G - 24, 700, G - 18), P((190, 165, 130)))
    calendar(c, 300, G - 380, t)


def desk(c, x0):
    a, b = x0 + 30, x0 + 142
    for lx in (a + 6, b - 10):
        c.drawRect(skia.Rect.MakeLTRB(lx, DY, lx + 5, G), P((90, 70, 55)))
    c.drawRect(skia.Rect.MakeLTRB(a, DY, b, DY + 7), P((150, 112, 80))); c.drawRect(skia.Rect.MakeLTRB(a, DY, b, DY + 7), P(INK, stroke=2))


PH_COLS = [(250, 190, 120), (140, 200, 240), (180, 230, 160), (240, 160, 190), (200, 180, 250), (250, 225, 140)]


def laptop(c, x0, t, popup):
    bx0, bx1 = x0 + 52, x0 + 122
    sx0, sx1, sy0, sy1 = x0 + 72, x0 + 122, DY - 50, DY - 7
    c.drawRect(skia.Rect.MakeLTRB(bx0, DY - 4, bx1, DY), P((170, 176, 190))); c.drawRect(skia.Rect.MakeLTRB(bx0, DY - 4, bx1, DY), P(INK, stroke=1.6))
    c.drawRect(skia.Rect.MakeLTRB(sx0 - 2, sy0 - 2, sx1 + 2, sy1 + 2), P((60, 64, 78))); c.drawRect(skia.Rect.MakeLTRB(sx0 - 2, sy0 - 2, sx1 + 2, sy1 + 2), P(INK, stroke=1.6))
    if dead(t):
        c.drawRect(skia.Rect.MakeLTRB(sx0, sy0, sx1, sy1), P((8, 8, 12)))
        u = seg(t, TURN, TURN + 0.6)
        for i, dx in enumerate((0.55, 0.72, 0.88)):              # coffee splashed up the screen
            x = lerp(sx0, sx1, dx); h = (12 + 8 * i) * u
            c.drawLine(x, sy1, x, sy1 - h, P((130, 85, 45), 0.9, stroke=3))
        if t < TURN + 0.6:                                     # sparks
            for i in range(5):
                ang = i * 1.3 + t * 9
                r = 6 + 24 * seg(t, TURN, TURN + 0.6)
                cx, cy = (sx0 + sx1) / 2, sy1 - 2
                c.drawLine(cx + r * 0.4 * math.cos(ang), cy - r * 0.4 * abs(math.sin(ang)), cx + r * math.cos(ang), cy - r * abs(math.sin(ang)),
                           P((255, 220, 80), 1 - seg(t, TURN + 0.3, TURN + 0.6), stroke=2.4))
        return
    c.drawRect(skia.Rect.MakeLTRB(sx0, sy0, sx1, sy1), P((235, 240, 250)))
    n = min(12, month(t))                                      # photo grid grows
    for i in range(n):
        cx, cy = sx0 + 3 + (i % 4) * 11.8, sy0 + 3 + (i // 4) * 13.5
        c.drawRect(skia.Rect.MakeXYWH(cx, cy, 10, 11.5), P(PH_COLS[i % len(PH_COLS)]))
    if popup > 0:
        r = skia.Rect.MakeLTRB(sx0 + 5, sy0 + 9, sx1 - 5, sy1 - 7)
        c.drawRect(r, P(WHITE, popup)); c.drawRect(r, P(INK, popup, stroke=1.4))
        c.drawRect(skia.Rect.MakeLTRB(sx0 + 9, sy1 - 18, sx1 - 9, sy1 - 11), P((230, 80, 70), popup))


def cup(c, x0, t):
    """coffee cup right of the laptop; tips onto it at TURN, puddle spreads"""
    cx, by = x0 + 134, DY
    if dead(t):
        rot = -90 * seg(t, TURN - 0.25, TURN)
    elif TURN - 0.5 <= t < TURN:
        rot = -90 * seg(t, TURN - 0.25, TURN) + 8 * math.sin((t - TURN + 0.5) * 40) * (1 - seg(t, TURN - 0.25, TURN))
    else:
        rot = 0.0
    if dead(t):
        w = 10 + 60 * seg(t, TURN, TURN + 0.5)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 8 - w, by - 7, cx + 4, by + 2), 4, 4), P((110, 70, 40), 0.95))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 8 - w, by - 7, cx + 4, by + 2), 4, 4), P((60, 35, 20), 0.8, stroke=1.4))
        for i, dx in enumerate((10, 26, 44)):                 # drips over the desk edge
            if w > dx:
                ln = 6 + 40 * seg(t, TURN + 0.15 + 0.1 * i, TURN + 0.9 + 0.1 * i)
                c.drawLine(cx - dx, by, cx - dx, by + 7 + ln, P((110, 70, 40), 0.95, stroke=3.4))
        if t < TURN + 0.4:
            for i in range(4):
                u = seg(t, TURN, TURN + 0.4); ang = math.radians(200 + i * 25)
                c.drawCircle(cx - 20 + 34 * u * math.cos(ang), by - 8 - 30 * u * abs(math.sin(ang)) + 40 * u * u, 3.2, P((110, 70, 40), 1 - u))
    c.save(); c.translate(cx - 6, by); c.rotate(rot); c.scale(1.8, 1.8)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-6, -16, 6, 0), 2, 2), P(WHITE)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-6, -16, 6, 0), 2, 2), P(INK, stroke=1.6))
    c.drawArc(skia.Rect.MakeLTRB(4, -12, 11, -4), -90, 180, False, P(INK, stroke=1.6))
    if t < TURN - 0.1 or t >= LOOP0:
        for i in range(2):                                    # steam
            u = ((t * 0.8 + i * 0.5) % 1)
            c.drawLine(-2 + 4 * i, -18 - 10 * u, -2 + 4 * i + 2 * math.sin(u * 6), -24 - 10 * u, P(WHITE, 0.6 * (1 - u), stroke=1.4))
    c.restore()


def drive(c, p, t):
    x, y = p
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 11, y - 8, 22, 15), 3, 3), P((50, 54, 66)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 11, y - 8, 22, 15), 3, 3), P(INK, stroke=1.6))
    blink = 0.5 + 0.5 * abs(math.sin(t * 5))
    c.drawCircle(x + 5, y - 2, 2.8, P((90, 230, 120), blink))


def phone_in(c, j, t, pct):
    x, y = j["hand_f"]
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 7, y - 26, 14, 28), 3, 3), P((30, 30, 40)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 5, y - 24, 10, 23), 2, 2), P((235, 240, 250)))
    c.drawRect(skia.Rect.MakeXYWH(x - 4, y - 10, 8 * pct / 100, 3), P((90, 210, 120)))
    if pct >= 100:
        p = skia.Path(); p.moveTo(x - 3, y - 18); p.lineTo(x - 0.5, y - 15.5); p.lineTo(x + 3.5, y - 20.5)
        c.drawPath(p, P((60, 170, 90), stroke=1.8))


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    rooms(c, t)
    lo = (1, -0.6)
    # popup on his laptop: frame 0, every new month (dismissed with LATER), the loop
    pop_a = tick(t) if (t < TURN or t >= LOOP0) else 0.0
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    desk(c, HX); laptop(c, HX, t, pop_a); cup(c, HX, t)
    hp, hr = his(t)
    jh = figure(c, HX, G, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, reach=hr)
    if 8.9 <= t < LOOP0: phone_in(c, jh, t, backup_pct(t))
    c.restore()
    desk(c, SX); laptop(c, SX, t, 0.0); cup(c, SX, t)
    sp, sr, dp = her(t)
    # cable from laptop to the drive while it sits on the desk
    je = figure(c, SX, G, sp, s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, reach=sr)
    if dp is None:
        c.drawLine(DRIVE[0] + 8, DRIVE[1], SX + 54, DY - 2, P(INK, stroke=1.4)); drive(c, DRIVE, t)
    if dp is not None:
        drive(c, (dp[0], dp[1] - 7), t)
        if t > 7.65:                                          # glow rings: data safe
            for i in range(2):
                u = ((t - 7.65) * 0.9 + i / 2) % 1
                r = 12 + 26 * u
                c.drawCircle(dp[0], dp[1] - 7, r, P((90, 230, 120), 0.7 * (1 - u), stroke=2.4))
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 235, 210), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "BACK IT UP LATER", GREY, size=28, a=na)
        chip(c, 780, 1290, "BACKS UP NOW", AMBER, size=28, a=na)
    if pop_a > 0.05:                                          # what the popup says, next to his laptop
        lx, ly = to_screen((HX + 97, DY - 66))
        chip(c, lx, ly, "BACK UP? → LATER", RED, size=26, a=min(1.0, pop_a * 1.6))
    vignette(c, 0.24)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.6 or t >= LOOP0:
        if TURN <= t < 9.6:
            chip(c, 540, 1190, "MONTH 12 · COFFEE CRASH", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else:
            chip(c, 540, 1190, f"MONTH {month(t)}" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 16 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    pop = 1 + 0.3 * (1 - seg(t, TURN, TURN + 0.25)) * (TURN < t < TURN + 0.5)
    if t < TURN or t >= LOOP0:
        chip(c, 250, 545, f"{photos(t):,} PHOTOS · NO BACKUP", GREY, size=30)
        chip(c, 780, 545, "BACKED UP ✓", AMBER, size=30)
    elif t < 9.0:
        chip(c, 250, 545, "ALL PHOTOS · GONE", RED, size=30, pop=pop)
        chip(c, 780, 545, "4,800 PHOTOS · SAFE ✓", AMBER, size=30, pop=pop)
    else:
        b = backup_pct(t)
        chip(c, 250, 545, "PHONE: BACKED UP ✓" if b >= 100 else f"PHONE BACKUP · {b}%", AMBER if b >= 100 else GREY, size=30,
             a=ca, pop=1 + 0.25 * (1 - seg(t, 10.9, 11.15)) * (10.9 <= t < 11.15))
        chip(c, 780, 545, "4,800 PHOTOS · SAFE ✓", AMBER, size=30, a=ca)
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
    ev += [["sfx", LAPSE0 + (i + 1) * (LAPSE1 - LAPSE0) / N_M, "pop-small-in", -16] for i in range(0, N_M - 1, 2)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -10], ["sfx", LAPSE0, "riser-2s-soft", -12]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6], ["sfx", TURN + 0.3, "shimmer-medium-bright", -14],
           ["sfx", 7.7, "tone-ding-high", -10], ["sfx", 9.0, "pop-medium-in", -8], ["sfx", 10.9, "tone-ding-high", -10],
           ["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.0, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge60_BackItUpLater_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep60_v2",
         [0.0, 0.3, 1.3, 3.0, 4.6, 6.0, 6.3, 6.55, 6.9, 7.5, 8.4, 9.2, 10.6, 11.2, 11.7, 12.3])
