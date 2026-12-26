"""Episode 65 v2 (TikTok: Part 62): "SAME PASSWORD EVERYWHERE" vs PASSWORD MANAGER – promised by Part 61 ("the 'same password' guy").
Split screen: same wall screen with 6 accounts.  Frame 0: both lock their first account – he with "123456", she with a random key.
Time-lapse ACCOUNT 1 -> 6: he uses the same red key every time, she gets a new colour each time.
TURN 6.4 s: the shop gets hacked on both sides.  His locks pop open one after the other (6 of 6), hers: only the shop (1 of 6).
He: "...ALL of them?!"  She: "One lock. One key."  Second turn: he locks everything again with 6 different keys (9.0 s).  Loop: whip cut.
Fact: attackers try leaked logins on other sites ("credential stuffing"); advice: unique passwords + a password manager
(Canadian Centre for Cyber Security / getcybersafe.gc.ca)."""
import math
import lib
from lib_v2 import *

T_END = 12.5
SHOWN = 62                     # TikTok part number (internal episode 65)
TURN = 6.4
LAPSE0, LAPSE1 = 2.2, 5.2
N = 6
END_T0 = 9.6
LOOP0 = 11.6
G = 1300
S = 1.5
K = 2.2
SPLIT = 168
HX = 44
SX = 222
H_BODY = (196, 202, 216)
S_BODY = (255, 226, 178)
HOOK = "Same shop. Same hack.\nWho loses everything?"
CTA = "Part 63 next:\nthe 'I know the way' guy"
END_TXT = "One lock. One key."
TALK = [(1.0, "h", "Same password. Easy."), (7.35, "h", "...ALL of them?!"), (8.45, "s", "One lock. One key.")]
NAMES = ["SHOP", "MAIL", "BANK", "GAME", "PICS", "CHAT"]
KEYS = [(66, 135, 245), (46, 170, 90), (150, 90, 215), (245, 160, 40), (20, 170, 180), (235, 95, 160)]
SAME = (128, 134, 150)
BAD = (226, 56, 46)

IDLE = dict(stand(), lean=0, head=0, arm_f=14, elb_f=18, arm_b=-12, elb_b=14)
UP = dict(stand(), lean=4, head=-10, arm_b=-8, elb_b=14)                       # front arm driven by reach
SHOCK = dict(stand(), lean=-9, head=-10, arm_f=118, elb_f=112, arm_b=-14, elb_b=20)


def tile(x, i):
    """centre of account i on the wall screen (world)"""
    return x + 62 + 40 * (i % 2), G - 322 + 43 * (i // 2)


def touch(x, i):
    """where the hand presses: lower left corner of the tile, so name and lock stay visible"""
    cx, cy = tile(x, i); return cx - 8 - 12 * (i % 2), cy + 13


def lock_t(i):
    """time at which account i gets locked"""
    return 0.45 if i == 0 else LAPSE0 + (i - 0.45) * (LAPSE1 - LAPSE0) / (N - 1)


def relock_t(i): return 9.35 + i * 0.32


def hack_t(i): return TURN + (0.0 if i == 0 else 0.35 + 0.13 * i)


def count(t):
    if t >= LOOP0: return 1
    return max(1, sum(t >= lock_t(i) - 0.25 for i in range(N)))


def target(x, times, t):
    """hand position while working through the accounts: glides from tile to tile"""
    if t <= times[0]: return touch(x, 0)
    for i in range(N - 1):
        if t < times[i + 1]:
            k = seg(t, times[i + 1] - 0.26, times[i + 1] - 0.04); k = k * k * (3 - 2 * k)
            a, b = touch(x, i), touch(x, i + 1); return lerp(a[0], b[0], k), lerp(a[1], b[1], k)
    return touch(x, N - 1)


def work(t):
    """0..1: hand on the wall screen, both sides (first account, then the time-lapse)"""
    if t >= LOOP0: return seg(t, LOOP0, LOOP0 + 0.35)
    if t < LAPSE0 - 0.1: return 1 - seg(t, 0.8, 1.2)
    return seg(t, LAPSE0 - 0.1, LAPSE0 + 0.2) * (1 - seg(t, LAPSE1, LAPSE1 + 0.35))


def grab(x, pose, k, goal):
    log, lib.FIG_LOG = lib.FIG_LOG, None                        # helper figure must not count in figure_qa
    j = figure(skia.Surface(8, 8).getCanvas(), x, G, pose, s=S, facing=1); lib.FIG_LOG = log
    h = j["hand_f"]; e = k * k * (3 - 2 * k)
    return {"f": (lerp(h[0], goal[0], e), lerp(h[1], goal[1] + 6, e))}


def his(t):
    if t < LAPSE1 + 0.4 or t >= LOOP0: k = work(t); return mix(IDLE, UP, k), k
    if t < TURN + 0.1: return dict(IDLE, head=8 * seg(t, 5.6, 5.9) * math.sin(t * 9), lean=3 * seg(t, 5.6, 5.9) * math.sin(t * 5)), 0.0
    if t < 8.7:
        p = dict(mix(IDLE, SHOCK, seg(t, TURN + 0.1, TURN + 0.4))); p["head"] += 5 * math.sin(t * 13); p["lean"] += 2 * math.sin(t * 9); return p, 0.0
    k = seg(t, 8.95, 9.25) * (1 - seg(t, 11.25, 11.5))
    return mix(mix(SHOCK, IDLE, seg(t, 8.7, 8.95)), UP, k), k


def her(t):
    if t < LAPSE1 + 0.4 or t >= LOOP0: k = work(t); return mix(IDLE, UP, k), k
    k = seg(t, 6.75, 7.05) * (1 - seg(t, 7.9, 8.2))              # she just changes the shop key
    p = dict(mix(IDLE, UP, k)); p["head"] = p.get("head", 0) + 3 * math.sin(t * 4); return p, k


# ------------------------------------------------------------------ world
def room(c, t, x0, x1, x):
    c.drawRect(skia.Rect.MakeLTRB(x0, G - 900, x1, G), P((206, 220, 232)))
    for i in range(10): c.drawLine(x0, G - 880 + i * 90, x1, G - 880 + i * 90, P((192, 208, 222), stroke=2))
    c.drawRect(skia.Rect.MakeLTRB(x0, G, x1, G + 500), P((150, 112, 84))); c.drawRect(skia.Rect.MakeLTRB(x0, G - 14, x1, G), P((240, 240, 236)))
    for i in range(6): c.drawLine(x0, G + 30 + i * 60, x1, G + 30 + i * 60, P((130, 94, 68), stroke=3))
    # low sideboard under the screen
    c.drawRect(skia.Rect.MakeLTRB(x + 44, G - 86, x + 122, G - 8), P((250, 248, 240))); c.drawRect(skia.Rect.MakeLTRB(x + 44, G - 86, x + 122, G - 8), P(INK, stroke=2.5))
    c.drawLine(x + 83, G - 86, x + 83, G - 8, P(INK, stroke=2)); c.drawCircle(x + 78, G - 48, 2.4, P(INK)); c.drawCircle(x + 88, G - 48, 2.4, P(INK))


def padlock(c, x, y, col, opened, sc=1.0, a=1.0):
    """opened 0..1: the shackle jumps up and swings out"""
    c.save(); c.translate(x, y); c.scale(sc, sc)
    c.save(); c.translate(5.5, -1 - 3.5 * opened)
    pth = skia.Path(); pth.moveTo(0, 0); pth.lineTo(0, -5); pth.arcTo(skia.Rect.MakeLTRB(-11, -10.5, 0, 0.5), 0, -180, False); pth.lineTo(-11, 0 if opened < 0.05 else -3.5)
    c.drawPath(pth, P(INK, a, stroke=5)); c.drawPath(pth, P((214, 218, 226), a, stroke=2.6)); c.restore()
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-10, -2, 10, 13), 3, 3); c.drawRRect(r, P(col, a)); c.drawRRect(r, P(INK, a, stroke=1.8))
    c.drawCircle(0, 4, 2.2, P(INK, a)); c.drawLine(0, 4, 0, 9, P(INK, a, stroke=1.8)); c.restore()


def screen(c, x, t, who):
    l, tp, r, b = x + 40, G - 350, x + 124, G - 212
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, tp, r, b), 8, 8), P((34, 42, 62))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(l, tp, r, b), 8, 8), P(INK, stroke=3))
    for i in range(N):
        cx, cy = tile(x, i); born = 0.0 if i == 0 else lock_t(i) - 0.25; vis = (t >= born and t < LOOP0) or i == 0
        box = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - 18, cy - 19, cx + 18, cy + 20), 5, 5)
        if not vis: c.drawRRect(box, P((92, 104, 134), 0.7, stroke=1.6)); continue
        tt = t if t < LOOP0 else t - LOOP0
        op = 1 - seg(tt, lock_t(i) - 0.08, lock_t(i)) if (i == 0 or t < LOOP0) else 0.0
        col = SAME if who == "h" else KEYS[i]; bad = 0.0; bump = max(0.0, 1 - abs(tt - lock_t(i) - 0.05) / 0.12)
        if TURN <= t < LOOP0 and (who == "h" or i == 0):
            bad = seg(t, hack_t(i), hack_t(i) + 0.1); op = back(clamp((t - hack_t(i)) / 0.22)) if bad > 0 else 0.0; bump = max(0.0, 1 - (t - hack_t(i)) / 0.3) if bad > 0 else 0.0
            fix = relock_t(i) if who == "h" else 7.4
            if t >= fix: bad = 0.0; op = 1 - seg(t, fix, fix + 0.08); col = KEYS[i] if who == "h" else (240, 215, 60); bump = max(0.0, 1 - (t - fix) / 0.25)
        k = 1 + 0.16 * bump; shake = 1.6 * math.sin(t * 60 + i) * bad * (1 - seg(t, hack_t(i) + 0.2, hack_t(i) + 0.7))
        scan = 0.5 + 0.5 * math.sin(t * 22) if i == 0 and LAPSE1 <= t < TURN else 0.0       # somebody tries the shop door
        c.save(); c.translate(cx + shake, cy); c.scale(k, k); c.translate(-cx, -cy)
        c.drawRRect(box, P(lerpc((248, 248, 250), (255, 176, 164), max(bad, 0.8 * scan)))); c.drawRRect(box, P(BAD if bad > 0.5 or scan > 0.5 else INK, stroke=3 if bad > 0.5 or scan > 0.5 else 1.8))
        text(c, NAMES[i], cx, cy - 9.5, F_CAP, 9, BAD if bad > 0.5 else INK)
        padlock(c, cx, cy + 5.5, BAD if bad > 0.5 else col, clamp(op, 0, 1.2), 0.92); c.restore()


def to_screen(p): return (470 + (p[0] - 160) * K, 1440 + (p[1] - G) * K)


def back(x):
    x = clamp(x); c1 = 1.70158; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2


def frame(c, t):
    c.save(); c.translate(470, 1440); c.scale(K, K); c.translate(-160, -G)
    lo = (1, -0.6)
    lap = [0.45] + [lock_t(i) for i in range(1, N)]; fixes = [relock_t(i) for i in range(N)]
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500))
    room(c, t, -400, SPLIT, HX); screen(c, HX, t, "h")
    hp, hk = his(t); goal = touch(HX, 0) if t >= LOOP0 or t < 1.5 else target(HX, fixes if t > 8.5 else lap, t)
    jh = figure(c, HX, G, hp, s=S, facing=1, body=H_BODY, rim=((150, 190, 255), 0.5), light=lo, reach=grab(HX, hp, hk, goal) if hk > 0 else None)
    c.restore()
    c.save(); c.clipRect(skia.Rect.MakeLTRB(SPLIT + 4, G - 900, 700, G + 500))
    room(c, t, SPLIT, 700, SX); screen(c, SX, t, "s")
    sp, sk = her(t); goal = touch(SX, 0) if t >= LOOP0 or t < 1.5 or t > TURN else target(SX, lap, t)
    je = figure(c, SX, G, sp, s=S, facing=1, body=S_BODY, rim=((255, 220, 170), 0.6), light=lo, reach=grab(SX, sp, sk, goal) if sk > 0 else None)
    c.restore()
    c.drawRect(skia.Rect.MakeLTRB(SPLIT - 4, G - 900, SPLIT + 4, G + 500), P((20, 20, 30)))
    if TURN <= t < 8.9:                                          # red alarm light over his half
        c.drawRect(skia.Rect.MakeLTRB(-400, G - 900, SPLIT - 4, G + 500), P((230, 40, 30), 0.16 * seg(t, TURN + 0.3, TURN + 0.9) * (0.6 + 0.4 * math.sin(t * 11)) * (1 - seg(t, 8.6, 8.9))))
    c.restore()
    if LOOP0 <= t < LOOP0 + 0.15: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 255, 255), 0.8 * (1 - seg(t, LOOP0, LOOP0 + 0.15))))
    if TURN <= t < TURN + 0.12: c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P((255, 200, 180), 0.5 * (1 - seg(t, TURN, TURN + 0.12))))
    heads = {"h": to_screen(jh["head"]), "s": to_screen(je["head"])}
    na = 1 - seg(t, 0.95, 1.2)
    if na > 0:
        chip(c, 250, 1290, "SAME PASSWORD", GREY, size=28, a=na)
        chip(c, 708, 1290, "PASSWORD MANAGER", AMBER, size=25, a=na)
    vignette(c, 0.22)
    lapse = seg(t, LAPSE0, LAPSE0 + 0.25) * (1 - seg(t, LAPSE1, LAPSE1 + 0.4))
    if t < 9.3 or t >= LOOP0:
        if TURN <= t < 9.3: chip(c, 540, 1190, "THE SHOP GETS HACKED", RED, size=34 + 10 * (1 - seg(t, TURN, TURN + 0.3)))
        else: chip(c, 540, 1190, f"ACCOUNT {count(t)} OF 6" + ("  >>" if lapse > 0.5 else ""), AMBER if lapse > 0.5 else (255, 240, 210), size=34 + 12 * lapse)
    ca = 1 - seg(t, T_END - 1.3, T_END - 1.1) if t < LOOP0 + 0.5 else 1.0
    if t < TURN or t >= LOOP0:
        typed = "123456"[: max(1, min(6, 1 + int((t if t < LOOP0 else t - LOOP0) * 14)))]
        n = count(t)
        chip(c, 250, 545, f"KEY: {typed}" if n == 1 else f"KEY: 123456  x{n}", GREY, size=32, pop=1 + 0.1 * max(0.0, 1 - abs(t - lock_t(n - 1)) / 0.15)); chip(c, 735, 545, "NEW KEY EVERY TIME ✓", AMBER, size=27)
    elif t < 9.3:
        n = sum(t >= hack_t(i) for i in range(N)); last = hack_t(n - 1)
        chip(c, 250, 545, f"{n} OF 6 HACKED", RED, size=36, pop=1 + 0.3 * (1 - seg(t, last, last + 0.2))); chip(c, 735, 545, "1 OF 6 HACKED" if t < 7.4 else "NEW KEY. DONE ✓", AMBER, size=30, pop=1 + 0.2 * (1 - seg(t, 7.4, 7.6)) * (t >= 7.4))
    else:
        n = sum(t >= relock_t(i) for i in range(N))
        chip(c, 250, 545, f"{n} NEW KEY{'S' if n != 1 else ''}" + (" ✓" if n == N else ""), AMBER if n == N else GREY, size=34, a=ca, pop=1 + 0.2 * (1 - seg(t, relock_t(max(0, n - 1)), relock_t(max(0, n - 1)) + 0.2)))
        chip(c, 735, 545, "NEW KEY. DONE ✓", AMBER, size=30, a=ca)
    for ts, who, txt in TALK:
        if ts < t < ts + 1.2:
            a = seg(t, ts, ts + 0.12) * (1 - seg(t, ts + 1.0, ts + 1.2)); hx2, hy2 = heads[who]
            bubble(c, clamp(hx2 + 230 if who == "h" else hx2 - 230, 320, 700), 1040, txt, a, "speech", tail=(hx2 + (40 if who == "h" else -40), hy2 - 50), size=44, pop=1 + 0.15 * (1 - seg(t, ts, ts + 0.2)))
    grain(c, t, 0.03)


def events():
    ev = [["pop", ts] for ts, _, _ in TALK]
    ev += [["sfx", 0.0, "pop-medium-in", -6], ["thud", 0.15]]
    ev += [["sfx", lock_t(i), "pop-small-in", -10] for i in range(N)]
    ev += [["sfx", LAPSE0, "time-clock-fast", -12], ["sfx", 4.4, "riser-2s-soft", -10]]
    ev += [["thud", TURN], ["sfx", TURN, "cinematic-slam-big", -6]] + [["sfx", hack_t(i), "pop-medium-in", -8] for i in range(1, N)] + [["sfx", hack_t(5) + 0.1, "boom-hit-medium", -10]]
    ev += [["sfx", 7.4, "tone-ding-high", -14]] + [["sfx", relock_t(i), "pop-small-in", -10] for i in range(N)] + [["sfx", relock_t(5) + 0.1, "tone-ding-high", -10]]
    ev += [["sfx", LOOP0, "whoosh-medium-soft", -8], ["sfx", 12.05, "pop-medium-in", -10], ["text", END_T0]]
    return ev


if __name__ == "__main__":
    main("Folge65_SamePassword_v2", frame, T_END, events(), TURN, SHOWN, HOOK, CTA, END_T0, END_TXT, "ep65_v2",
         [0.0, 0.5, 1.3, 3.0, 4.6, 6.0, 6.55, 7.0, 7.6, 8.8, 10.0, 11.2, 11.7, 12.3])
