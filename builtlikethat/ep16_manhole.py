"""Wait, That's Why?! #16 – Why manhole covers are round (can't fall through their own hole).   python3 ep16_manhole.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep16_lines import LINES
from voice import narrate

NAME = "BLT16_Manhole"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep16")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep16")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

WK = Guy(hair="bald", hcol=(60, 44, 34), suit=(250, 140, 40), shirt=(250, 140, 40), tie=None, collar=False, pants=(60, 70, 96), seed=191)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, h=1.75, y=0.0, hop=0.0, **kw):
    sx, sy, s = place(cam, x, z, y=y, height=h)
    j = G.draw(c, sx, sy - hop * s, s, t, **kw); j["s"] = s; j["feet"] = (sx, sy)
    return j


def pop_text(c, s, x, y, lt, size=80, col=YELLOW, delay=0.0, rot=0):
    u = back(clamp((lt - delay) / 0.25))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    text(c, s, 0, 0, F_CAP, size, col, 1, stroke=size * 0.16, scol=(10, 10, 14)); c.restore()


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


def close(x, z, dist=3.0, side=0.25, h=1.3, fov=40, push=0.35, drift=0.12):
    return ([x + side, h + 0.12, z + dist], [x, h, z], fov), ([x + side - drift, h + 0.1, z + dist - push], [x, h, z], fov)


def L(**kw): return lambda lt, d, t: dict(dict(t=t), **{k: (v(t) if callable(v) else v) for k, v in kw.items()})




def chip_in(c, s, y, lt, size=56, delay=0.0, x=540, bg=(30, 30, 40)):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, x, y, size * u, bg=bg)


def ring(c, cam, p, lt, r=0.09, col=YELLOW, a=1.0):
    sx, sy, ppm = cam.project(p)
    u = back(clamp(lt / 0.25))
    if u > 0: c.drawCircle(sx, sy, ppm * r * u * (1 + 0.06 * math.sin(lt * 8)), P(col, 0.95 * a, stroke=9))


def arrow_lbl(c, cam, p, s, lt, col=WHITE, side=1, size=52, dy=0):
    sx, sy, ppm = cam.project(p); sy += dy
    u = back(clamp(lt / 0.25))
    if u <= 0: return
    w = skia.Font(F_CAP, size).measureText(s)
    x1 = sx + side * 120
    c.drawLine(sx + side * 14, sy, x1, sy, P(col, stroke=7)); c.drawCircle(sx, sy, 10, P(col))
    c.save(); c.translate(x1 + side * (16 + w / 2), sy); c.scale(u, u)
    text(c, s, 0, size * 0.35, F_CAP, size, col, 1, stroke=size * 0.18, scol=(10, 10, 14)); c.restore()


def dots_field(c, x0, x1, y0, y1, n, t, seed, col, a=1.0, r=7, speed=30):
    R = random.Random(seed)
    for i in range(n):
        bx, by, ph = R.random(), R.random(), R.random() * 6.28
        x = x0 + (x1 - x0) * ((bx + 0.02 * math.sin(t * 2 + ph)) % 1)
        y = y0 + (y1 - y0) * ((by + t * speed / max(1, y1 - y0) * 0.1 + 0.03 * math.cos(t * 1.7 + ph)) % 1)
        c.drawCircle(x, y, r, P(col, a))



# ------------------------------------------------------------------ layout
WK_P = (0.75, 0.15)                                        # worker standing next to the hole
HOLE = (0.0, 0.0, 0.0)
HOOKC = (([0.0, 1.25, 0.75], [0.0, 0.0, -0.05], 45), ([0.0, 1.15, 0.65], [0.0, 0.0, -0.05], 45))
STREET = (([0.6, 1.5, 4.6], [0.2, 0.8, -0.3], 50), ([0.5, 1.45, 4.3], [0.2, 0.8, -0.3], 50))
TIPC = (([0.55, 1.0, 1.6], [0.0, 0.25, 0.0], 45), ([0.48, 0.95, 1.45], [0.0, 0.22, 0.0], 45))
SHAFTC = (([0.02, 0.95, 0.08], [0.0, -3.0, 0.0], 60), ([0.02, 0.8, 0.08], [0.0, -3.0, 0.0], 60))
ROLLC = (([0.35, 1.2, 3.6], [0.35, 0.5, 0.6], 60), ([0.3, 1.15, 3.4], [0.35, 0.5, 0.6], 60))
REST = [0, 0.025, 0, 0, math.pi / 2, 0, 0]
SQ = lambda **kw: L(**dict(dict(shape="square", lid=REST), **kw))
RD = lambda **kw: L(**dict(dict(shape="round", lid=REST), **kw))
PI = math.pi


def lid_tip(t):
    """square lid: stand on edge (line 3), turn to the diagonal, slip through (line 4 end)"""
    up = seg(t, wt(3, 0), wt(3, 7)); turn = seg(t, wt(3, 9), wt(3, 16)); drop = clamp((t - wt(4, 16)) / 0.7)
    y = lerp(0.025, 0.33, up) - 3.2 * drop * drop
    return [0, y, 0, PI / 2 * up, PI / 4 * turn, 0, 0]


def lid_fall_shaft(t):
    u = clamp((t - wt(5, 0) + 0.2) / 1.1)
    return [0, 0.3 - 2.6 * u * u, 0, PI / 2, PI / 4, 0.4 * u, 0]


def lid_spin(t):
    k = clamp((t - wt(7, 0) + 0.2) / 0.3)
    return [0, lerp(0.025, 0.36, k), 0, PI / 2 * k, 1.6 * max(0.0, t - wt(7, 0)), 0.25 * math.sin(t * 3) * k, 0]


def lid_drop(t):
    R = random.Random(int(t > wt(9, 10)))
    u = clamp((t - wt(9, 8)) / 0.45)
    return [0, lerp(0.9, 0.025, u * u), 0, 0.5 * (1 - u), 2.2 * (1 - u), 0.3 * (1 - u), 0]


def lid_roll(t):
    u = seg(t, wt(10, 8), wt(10, 13) + 0.5)
    x = lerp(-0.3, 1.1, u)
    return [x, 0.36, 0.6, PI / 2, 0, 0, -(x + 0.3) / 0.36]


def worker(c, cam, t, x=None, z=None, **kw):
    kw.setdefault("expr", "smile"); kw.setdefault("look", (-0.5, 0.3)); kw.setdefault("arms", (20, 20, 20, 20))
    return put(WK, c, cam, x if x is not None else WK_P[0], z if z is not None else WK_P[1], t, **kw)


def card_base(c, lt):
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.5 * clamp(lt / 0.3)))
    u = back(clamp(lt / 0.3))
    if u <= 0: return False
    c.save(); c.translate(540, 900); c.scale(u, u)
    W, H = 900, 900
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 12, -H / 2 + 14, W, H), 40, 40), P((0, 0, 0), 0.25))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 40, 40)
    c.drawRRect(rr, P((246, 242, 232))); c.drawRRect(rr, P(INK, stroke=6))
    return True


def bar(c, ang, L_, col, a=1.0, y0=0.0, scale=1.0):
    c.save(); c.translate(0, y0); c.rotate(math.degrees(ang)); c.scale(scale, scale)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-L_ / 2, -13, L_ / 2, 13), 8, 8), P(col, a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-L_ / 2, -13, L_ / 2, 13), 8, 8), P(INK, a, stroke=4))
    c.restore()


def card_square(c, lt, t):
    """top view: square hole side 300, lid edge-on (bar 319) turns to the diagonal (424) and drops"""
    if not card_base(c, lt): return
    side, Lb = 300, 300 * 1.14                       # bar a bit exaggerated so the overlap reads
    c.drawRect(skia.Rect.MakeLTRB(-side / 2, -side / 2, side / 2, side / 2), P((40, 40, 46)))
    c.drawRect(skia.Rect.MakeLTRB(-side / 2, -side / 2, side / 2, side / 2), P((120, 124, 132), stroke=14))
    ang = PI / 4 * seg(t, wt(4, 3), wt(4, 6))
    drop = clamp((t - wt(4, 16)) / 0.5)
    fits = ang > PI / 4 * 0.9
    if t > wt(4, 3) - 0.2:
        c.drawLine(-side / 2, side / 2 + 60, side / 2, side / 2 + 60, P((60, 100, 170), stroke=6))
        text(c, "SIDE", 0, side / 2 + 110, F_CAP, 42, (60, 100, 170))
    if t > wt(4, 4) - 0.1:
        k = clamp((t - wt(4, 4) + 0.1) / 0.4)
        c.drawLine(-side / 2, -side / 2, -side / 2 + side * k, -side / 2 + side * k, P((40, 140, 70), stroke=6))
        text(c, "CORNER TO CORNER", 0, -side / 2 - 50, F_CAP, 42, (40, 140, 70), k)
    if drop < 1:
        bar(c, ang, Lb, (110, 200, 120) if fits else (230, 90, 70), 1 - drop, scale=1 - 0.6 * drop)
        if drop == 0: text(c, "LID (ON ITS EDGE)", 0, -330, F_CAP, 38, INK)
    c.restore()


def card_circle(c, lt, t):
    if not card_base(c, lt): return
    D, Lb = 300, 300 * 1.14
    c.drawCircle(0, 0, D / 2, P((40, 40, 46))); c.drawCircle(0, 0, D / 2, P((120, 124, 132), stroke=14))
    ang = 1.3 * max(0.0, t - wt(6, 4))
    bar(c, ang, Lb, (230, 90, 70))
    text(c, "LID (ON ITS EDGE)", 0, -330, F_CAP, 38, INK)
    if t > wt(6, 7) - 0.1:
        k = clamp((t - wt(6, 7) + 0.1) / 0.3)
        for a in (ang, ang + PI / 2):
            c.save(); c.rotate(math.degrees(a)); c.drawLine(-D / 2, 0, D / 2, 0, P((40, 140, 70), k, stroke=5)); c.restore()
        text(c, "SAME WIDTH", 0, D / 2 + 110, F_CAP, 50, (40, 140, 70), k)
    c.restore()


def card_quiz(c, lt, t):
    if not card_base(c, lt): return
    text(c, "INTERVIEW QUESTION", 0, -300, F_CAP, 46, (60, 100, 170))
    text(c, "?", 0, 40, F_CAP, 300 + 20 * math.sin(t * 5), (235, 170, 30), stroke=18, scol=INK)
    text(c, "WHY ARE MANHOLE", 0, 260, F_CAP, 52, INK); text(c, "COVERS ROUND?", 0, 330, F_CAP, 52, INK)
    c.restore()


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    ring(c, cam, HOLE, lt + 0.3, 0.4, YELLOW)
    if t > wt(0, 6) - 0.05: pop_text(c, "GENIUS", 540, 1220, t - wt(0, 6) + 0.05, 130, YELLOW, 0.0, -0.05)


def d_heavy(c, lt, d, t, cam):
    worker(c, cam, t, expr="worried", sweat=0.8, arms=(150, 60, 150, 60), look=(-0.6, 0.6))
    if t > wt(1, 1) - 0.1: chip_in(c, "SOLID CAST IRON", 560, t - wt(1, 1) + 0.1, 56)
    if t > wt(1, 7) - 0.05: pop_text(c, "100+ LB", 540, 1220, t - wt(1, 7) + 0.05, 140, YELLOW, 0.0, -0.06)


def d_square(c, lt, d, t, cam):
    worker(c, cam, t, expr="smile", look=(-0.6, 0.5))
    if t > wt(2, 4) - 0.1: chip_in(c, "WHAT IF IT WAS SQUARE?", 560, t - wt(2, 4) + 0.1, 52)


def d_tip(c, lt, d, t, cam):
    if t > wt(3, 0) - 0.1: chip_in(c, "1. TIP IT UP", 560, t - wt(3, 0) + 0.1, 54)
    if t > wt(3, 9) - 0.1: chip_in(c, "2. TURN IT", 650, t - wt(3, 9) + 0.1, 54)
    if t > wt(3, 13) - 0.1: ring(c, cam, HOLE, t - wt(3, 13) + 0.1, 0.45, YELLOW)


def d_card_sq(c, lt, d, t, cam):
    card_square(c, lt, t)
    if t > wt(4, 16) - 0.05: pop_text(c, "IT FITS!", 540, 360, t - wt(4, 16) + 0.05, 120, (255, 110, 90), 0.0, -0.05)


def d_through(c, lt, d, t, cam):
    if t > wt(4, 16) - 0.05: pop_text(c, "SLIPS THROUGH", 540, 1220, t - wt(4, 16) + 0.05, 110, (255, 110, 90), 0.0, -0.05)


def d_shaft(c, lt, d, t, cam):
    sx, sy, ppm = cam.project((0.0, -3.0, 0.0))
    sc = ppm * 0.55 / 506                                   # ~0.55 m tall seen from above
    WK.draw(c, sx, sy + 250 * sc, sc, t, expr="shock", look=(0, -0.9), arms=(160, 40, 160, 40), shadow=False)
    pop_text(c, "LOOK OUT!", 540, 560, lt - 0.2, 120, (255, 110, 90), 0.0, -0.06)


def d_card_c(c, lt, d, t, cam):
    card_circle(c, lt, t)
    if t > wt(6, 2) - 0.05 and t < wt(6, 5): pop_text(c, "NOPE", 540, 360, t - wt(6, 2) + 0.05, 120, (255, 110, 90), 0.0, -0.05)


def d_spin(c, lt, d, t, cam):
    for i, (w, s_) in enumerate(((0, "TILT"), (2, "TURN"), (4, "FLIP"))):
        if t > wt(7, w) - 0.1: chip_in(c, s_, 560 + i * 90, t - wt(7, w) + 0.1, 56)
    if t > wt(7, 8) - 0.05: pop_text(c, "ALWAYS WIDER", 540, 1220, t - wt(7, 8) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_never(c, lt, d, t, cam):
    ring(c, cam, HOLE, lt, 0.4, (120, 230, 140))
    if t > wt(8, 5) - 0.05: pop_text(c, "CAN NEVER FALL IN", 540, 1220, t - wt(8, 5) + 0.05, 96, (140, 255, 170), 0.0, -0.04)


def d_drop(c, lt, d, t, cam):
    if t > wt(9, 0) - 0.1: chip_in(c, "BONUS", 560, t - wt(9, 0) + 0.1, 60, bg=(40, 110, 60))
    if t > wt(9, 5) - 0.1: chip_in(c, "NO LINING UP", 650, t - wt(9, 5) + 0.1, 54)
    if t > wt(9, 14) - 0.05: pop_text(c, "IT FITS!", 540, 1220, t - wt(9, 14) + 0.05, 130, (140, 255, 170), 0.0, -0.05)


def d_roll(c, lt, d, t, cam):
    lx = lid_roll(t)[0]
    worker(c, cam, t, x=lx - 0.45, z=0.6, expr="grin", look=(0.6, 0.2), arms=(80, 20, 80, 20), walk=t * 1.6 if wt(10, 8) < t < wt(10, 13) + 0.5 else None)
    if t > wt(10, 5) - 0.1: chip_in(c, "DON'T LIFT IT...", 300, t - wt(10, 5) + 0.1, 54)
    if t > wt(10, 12) - 0.05: pop_text(c, "ROLL IT", 540, 1220, t - wt(10, 12) + 0.05, 130, YELLOW, 0.0, -0.05)


def d_quiz(c, lt, d, t, cam):
    card_quiz(c, lt, t)
    if t > wt(11, 3) - 0.1: chip_in(c, "MICROSOFT", 360, t - wt(11, 3) + 0.1, 60, bg=(40, 70, 120))


def d_end(c, lt, d, t, cam):
    step = seg(t, wt(12, 3), wt(12, 6))
    worker(c, cam, t, x=lerp(-0.9, 0.0, step), z=0.0, expr="grin", look=(0.3, 0.2), walk=t * 1.6 if 0 < step < 1 else None)
    if t > wt(12, 9) - 0.1: ring(c, cam, HOLE, t - wt(12, 9) + 0.1, 0.42, YELLOW)
    if t > wt(12, 12) - 0.05: pop_text(c, "CAN'T FALL IN", 540, 1220, t - wt(12, 12) + 0.05, 110, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
SHOTS = [
    S(0.0, "manhole", HOOKC, RD(), d_hook),
    S(wt(1, 0) - 0.05, "manhole", STREET, RD(), d_heavy),
    S(wt(2, 0) - 0.05, "manhole", STREET, SQ(), d_square),
    S(wt(3, 0) - 0.05, "manhole", TIPC, SQ(lid=lid_tip, cones=False), d_tip),
    S(wt(4, 0) - 0.05, "manhole", TIPC, SQ(lid=lid_tip, cones=False), d_card_sq),
    S(wt(4, 14) - 0.05, "manhole", TIPC, SQ(lid=lid_tip, cones=False), d_through),
    S(wt(5, 0) - 0.05, "manhole", SHAFTC, SQ(lid=lid_fall_shaft), d_shaft),
    S(wt(6, 0) - 0.05, "manhole", HOOKC, RD(), d_card_c),
    S(wt(7, 0) - 0.05, "manhole", TIPC, RD(lid=lid_spin, cones=False), d_spin),
    S(wt(8, 0) - 0.05, "manhole", HOOKC, RD(), d_never),
    S(wt(9, 0) - 0.05, "manhole", TIPC, RD(lid=lid_drop, cones=False), d_drop),
    S(wt(10, 0) - 0.05, "manhole", ROLLC, RD(lid=lid_roll, cones=False), d_roll),
    S(wt(11, 0) - 0.05, "manhole", STREET, RD(), d_quiz),
    S(wt(12, 0) - 0.05, "manhole", STREET, RD(cones=False), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY IS IT", "ROUND?")


def overlay(c, t):
    a = 1 - seg(t, 5.3, 5.6)
    if a > 0:
        u = 1.0 + 0.04 * math.sin(t * 6)
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOKTXT[0], 0, 0, F_CAP, 80, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOKTXT[1], 0, 90, F_CAP, 86, YELLOW, a, stroke=14, scol=(10, 10, 14))
        c.restore()
    if t > TOTAL - 2.4:
        a2 = seg(t, TOTAL - 2.4, TOTAL - 2.1)
        u2 = back(clamp((t - (TOTAL - 2.4)) / 0.3))
        c.save(); c.translate(540, 300); c.scale(u2, u2)
        text(c, "Follow for the next", 0, 0, F_CAP, 54, WHITE, a2, stroke=11, scol=(10, 10, 14))
        text(c, "WAIT, THAT'S WHY?!", 0, 76, F_CAP, 70, YELLOW, a2, stroke=13, scol=(10, 10, 14))
        c.restore()


FRAME = build_frame3d(SHOTS, CHUNKS, TOTAL, FRAMES, overlay)


def soundtrack(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    sys.path.insert(0, os.path.join(HERE, "..", "kanaele", "data"))
    SR = 48000; n = int((TOTAL + 0.5) * SR)
    mix = np.zeros((n, 2))
    v, sr = sf.read(V["wav"], dtype="float32")
    if sr != SR:
        g = np.gcd(SR, sr); v = resample_poly(v, SR // g, sr // g).astype(np.float32)
    v = v[: n]; mix[: len(v), 0] += v * 0.95; mix[: len(v), 1] += v * 0.95
    import music
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=43)
    if music.SR != SR: bed = resample_poly(bed, SR, music.SR, axis=0)
    bed = bed[:n] / max(1e-6, np.abs(bed).max())
    mix[: len(bed)] += bed * 10 ** (-22 / 20)
    sfxd = os.path.join(HERE, "..", "kanaele", "data", "assets", "sfx")
    def sfx(t, name, db):
        x, s2 = sf.read(f"{sfxd}/{name}.flac", dtype="float32")
        if x.ndim == 1: x = np.stack([x, x], 1)
        if s2 != SR: x = resample_poly(x, SR, s2, axis=0)
        i = int(max(0, t) * SR); x = x[: n - i]
        mix[i:i + len(x)] += x * 10 ** (db / 20)
    sfx(0.0, "boom-hit-medium", -9)
    for s_ in SHOTS[1:]: sfx(s_.t0 - 0.1, "whoosh-fast-medium", -26)
    sfx(wt(0, 6), "pop-medium-in", -10)
    sfx(wt(1, 7), "cinematic-slam-big", -16)
    sfx(wt(2, 4), "pop-small-in", -10)
    sfx(wt(3, 0), "pop-small-in", -12)
    sfx(wt(3, 9), "pop-small-in", -12)
    sfx(wt(4, 16), "riser-2s-soft", -16)
    sfx(wt(5, 0), "cinematic-slam-big", -10)
    sfx(wt(6, 7), "tone-ding-high", -12)
    sfx(wt(7, 8), "pop-medium-in", -12)
    sfx(wt(8, 5), "shimmer-medium-bright", -12)
    sfx(wt(9, 8) + 0.45, "boom-hit-medium", -12)
    sfx(wt(9, 14), "tone-ding-high", -12)
    sfx(wt(10, 12), "pop-medium-in", -12)
    sfx(wt(11, 3), "pop-medium-in", -12)
    sfx(wt(12, 12), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        if len(sys.argv) > 2: ts = [float(x) for x in sys.argv[2:]]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep16_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep16.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
