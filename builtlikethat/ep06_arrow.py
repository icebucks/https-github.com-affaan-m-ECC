"""Wait, That's Why?! #6 – the tiny arrow next to your gas gauge (Jim Moylan, Ford, 1986).   python3 ep06_arrow.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep06_lines import LINES
from voice import narrate

NAME = "BLT06_FuelArrow"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep06")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep06")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

JIM = Guy(hair="side", hcol=(92, 64, 42), suit=(156, 134, 102), tie=(60, 90, 150), glasses=True, seed=51)
HONK = Guy(hair="cap", hcol=(40, 90, 170), suit=(200, 64, 60), tie=None, mustache=True, seed=53)
RAIN = (150, 190, 235)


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


def soaked(c, j, t, k=1.0):
    """water dripping from hair, chin and hands"""
    hx, hy, R = j["head"][0], j["head"][1], j["R"]
    for i, (dx, dy) in enumerate(((-0.8, -0.3), (0.85, -0.2), (-0.5, 0.75), (0.45, 0.8), (0.0, 0.95))):
        u = (t * 1.6 + i * 0.37) % 1.0
        c.drawCircle(hx + dx * R, hy + dy * R + u * R * 0.9, R * 0.06, P(RAIN, (1 - u) * k))
    for hand in ("hand_l", "hand_r"):
        if hand in j:
            u = (t * 1.8 + (hand == "hand_r") * 0.5) % 1.0
            c.drawCircle(j[hand][0], j[hand][1] + 20 + u * 60, R * 0.05, P(RAIN, (1 - u) * k))


def honk_lines(c, x, y, lt, R):
    for k in range(3):
        u = (lt * 2.5 + k / 3) % 1.0
        r = R * (0.6 + u * 1.2)
        c.drawArc(skia.Rect.MakeXYWH(x - r, y - r, 2 * r, 2 * r), -40, 80, False, P(YELLOW, 1 - u, stroke=R * 0.07))


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


def close(x, z, dist=3.0, side=0.25, h=1.3, fov=40, push=0.35, drift=0.12):
    return ([x + side, h + 0.12, z + dist], [x, h, z], fov), ([x + side - drift, h + 0.1, z + dist - push], [x, h, z], fov)


def L(**kw): return lambda lt, d, t: dict(dict(t=t), **kw)


# ------------------------------------------------------------------ gas station layout
LANE = 1.7
JIM_OUT = (-1.8, 3.05)            # Jim standing at his (wrong-side) fuel door
T_IN = wt(2, 0) - 0.05             # Jim's car pulls in
T_TURN = wt(5, 0) - 0.05           # ... drives around to turn
def car_in(t, t0, dur=1.6, x0=-7.0, x1=0.0): return x0 + (x1 - x0) * ease(clamp((t - t0) / dur))
def jim_turn(t):
    u = (t - T_TURN) / 2.4
    if u < 0.45: return [lerp(0.0, 8.0, ease(clamp(u / 0.45))), 0]
    return [lerp(8.0, 0.0, ease(clamp((u - 0.55) / 0.45))), 1]
def GAS(**kw):
    def f(lt, d, t):
        s = dict(t=t, rain=1); s.update({k: (v(t) if callable(v) else v) for k, v in kw.items()}); return s
    return f


WIDE = (([0.3, 2.4, 9.8], [0.0, 1.2, 0.5], 50), ([0.3, 2.3, 9.0], [0.0, 1.2, 0.5], 50))
CAP_C = (([-1.35, 1.55, 6.6], [-1.35, 1.0, 1.4], 44), ([-1.35, 1.5, 6.2], [-1.35, 1.0, 1.4], 44))
JIM_C = close(*JIM_OUT, dist=2.9, side=0.3)
DASH = (([0.0, 1.16, 1.15], [0.0, 1.13, -0.1], 40), ([0.0, 1.16, 0.98], [0.0, 1.13, -0.1], 40))
DASH_W = (([0.0, 1.35, 1.7], [0.0, 1.1, -0.1], 46), ([0.0, 1.3, 1.45], [0.0, 1.1, -0.1], 46))
OFF_J = (-0.8, -1.5)


# ------------------------------------------------------------------ draws
def ring(c, cam, lt, side=1, col=YELLOW):
    sx, sy, ppm = cam.project((side * 0.111, 1.062, -0.06))
    r = ppm * 0.065 * (1 + 0.08 * math.sin(lt * 8))
    c.drawCircle(sx, sy, r, P(col, 0.9, stroke=10))


def d_hook(c, lt, d, t, cam): ring(c, cam, lt)


def d_secret(c, lt, d, t, cam):
    ring(c, cam, lt)
    pop_text(c, "SECRET?", 540, 560, lt, 96, YELLOW, wt(1, 7) - wt(1, 0), -0.06)


def d_pullin(c, lt, d, t, cam):
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "APRIL 1986", 540, 520, 60 * u, bg=(30, 30, 40))
    v = back(clamp((lt - 1.4) / 0.25))
    if v > 0: chip(c, "Jim Moylan · Ford designer", 540, 610, 44 * v, bg=(30, 30, 40))


def d_rain(c, lt, d, t, cam):
    pop_text(c, "POURING", 540, 560, lt, 96, (170, 210, 255), 0.3, -0.06)


def d_wrong(c, lt, d, t, cam):
    j = put(JIM, c, cam, *JIM_OUT, t, expr="worried", arms=(20, 10, 40, 60), look=(-0.6, -0.3), sweat=0.3)
    soaked(c, j, t, 0.7)
    if t > wt(4, 6) - 0.1:
        k = clamp((t - wt(4, 6) + 0.1) / 0.4)
        x0, y0, _ = cam.project((-1.1, 0.82, LANE + 0.75)); x1, y1, _ = cam.project((-1.2, 1.2, 0.3))
        c.drawLine(x0, y0, lerp(x0, x1, k), lerp(y0, y1, k), P((240, 80, 70), stroke=10))
        pop_text(c, "WRONG SIDE!", 540, 560, t - wt(4, 6), 92, (240, 90, 80), 0.1, -0.06)


def d_turn(c, lt, d, t, cam):
    pop_text(c, "AROUND", 540, 560, lt, 80, WHITE, 0.4, -0.05)


def d_soaked(c, lt, d, t, cam):
    j = put(JIM, c, cam, *JIM_OUT, t, expr="sad", arms=(20, 10, 20, 10), look=(0, 0.2), blink=False)
    soaked(c, j, t)


def d_honk(c, lt, d, t, cam):
    sx, sy, s = place(cam, 4.1, LANE + 0.55, y=0.35, height=1.55)
    _, door_y, _ = cam.project((4.1, 0.95, LANE + 0.75))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, door_y))
    j = HONK.draw(c, sx, sy, s, t, expr="angry", talk=talk(lt, 1), arms=(20, 10, 110, 40), look=(-0.8, 0), brow=-6)
    c.restore()
    honk_lines(c, j["head"][0] - j["R"] * 1.3, j["head"][1], lt, j["R"])
    pop_text(c, "HONK!", 360, 560, lt, 110, YELLOW, 0.15, -0.1)
    pop_text(c, "HONK!", 700, 680, lt, 90, YELLOW, 0.55, 0.1)


def memo(c, j, lt, scale=1.0, arrow=True):
    s = j["s"] * scale; hx, hy = j["head"][0], j["head"][1] + j["R"] * 1.6
    c.save(); c.translate(hx, hy); c.rotate(math.radians(-3 + 2 * math.sin(lt * 2)))
    rrect(c, -130 * s, -90 * s, 260 * s, 180 * s, 6 * s, (250, 250, 244))
    text(c, "IDEA:", -60 * s, -52 * s, F_CAP, 34 * s, (40, 60, 120))
    c.drawArc(skia.Rect.MakeXYWH(-60 * s, -30 * s, 120 * s, 120 * s), 200, 140, False, P((40, 40, 50), stroke=6 * s))
    c.drawRect(skia.Rect.MakeXYWH(-14 * s, 30 * s, 28 * s, 36 * s), P((40, 40, 50)))
    if arrow:
        c.drawPath(poly([(40 * s, 48 * s), (22 * s, 34 * s), (22 * s, 62 * s)]), P((230, 120, 40)))
    c.restore()


def d_desk(c, lt, d, t, cam):
    j = put(JIM, c, cam, *OFF_J, t, expr="smile", arms=(20, 10, 60, 90), look=(0.4, 0.4))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "APRIL 17, 1986", 540, 520, 56 * u, bg=(30, 30, 40))


def d_memo(c, lt, d, t, cam):
    j = put(JIM, c, cam, *OFF_J, t, expr="grin", talk=talk(lt, 0.3), arms=(50, 70, 50, 70), look=(0.2, 0.2))
    memo(c, j, lt, 1.0, arrow=lt > 0.8)


def d_idea_dash(c, lt, d, t, cam):
    ring(c, cam, lt)
    pop_text(c, "THIS SIDE", 540, 560, lt, 90, YELLOW, 0.6, -0.06)


def d_wait(c, lt, d, t, cam):
    j = put(JIM, c, cam, *OFF_J, t, expr="flat", arms=(20, 10, 20, 10), look=(0.5, -0.2))
    m = int(lerp(1, 7, clamp(lt / 0.8)))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, f"{m} MONTH{'S' if m > 1 else ''} LATER", 540, 520, 56 * u, bg=(30, 30, 40))


def d_yes(c, lt, d, t, cam):
    j = put(JIM, c, cam, *OFF_J, t, expr="happy_closed", arms=(150, 20, 150, 20), look=(0, -0.3), hop=abs(math.sin(t * 9)) * 12)
    pop_text(c, "YES!", j["head"][0], j["head"][1] - j["R"] * 1.5, lt, 120, (120, 230, 130), 0.05, -0.08)


def d_1989(c, lt, d, t, cam):
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "1989", 540, 520, 64 * u, bg=(30, 30, 40))


def d_every(c, lt, d, t, cam):
    for i in range(12):
        v = clamp((lt - 0.1 - i * 0.09) / 0.25)
        if v <= 0: continue
        x = 130 + (i % 4) * 273; y = 1150 + (i // 4) * 150
        r = 52 * back(v)
        c.drawCircle(x, y, r, P((16, 18, 24))); c.drawCircle(x, y, r, P(WHITE, stroke=5))
        dx = 1 if i % 3 else -1
        c.drawPath(poly([(x + dx * r * 0.55, y), (x - dx * r * 0.1, y - r * 0.35), (x - dx * r * 0.1, y + r * 0.35)]), P((255, 179, 71)))
    pop_text(c, "ALMOST EVERY CAR", 540, 560, lt, 76, YELLOW, 0.3, -0.05)


def d_left(c, lt, d, t, cam):
    ring(c, cam, lt, -1)
    pop_text(c, "LEFT", 540, 560, lt, 100, YELLOW, 0.2, -0.05)


def d_left_car(c, lt, d, t, cam):
    pop_text(c, "LEFT!", 540, 560, lt, 100, (120, 230, 130), 0.5, -0.05)


def d_proud(c, lt, d, t, cam):
    j = put(JIM, c, cam, *JIM_OUT, t, expr="grin", arms=(20, 10, 150, 20), look=(0.3, -0.2))
    soaked(c, j, t, 0.8)
    for i in range(4): sparkle(c, j["head"][0] + math.cos(i * 1.57 + lt) * j["R"] * 1.6, j["head"][1] + math.sin(i * 1.57 + lt) * j["R"] * 1.2, 26, clamp(lt / 0.3), YELLOW)


def d_honker_wrong(c, lt, d, t, cam):
    j = put(HONK, c, cam, *JIM_OUT, t, expr="angry", arms=(40, 60, 20, 10), look=(-0.6, -0.3), brow=-6)
    soaked(c, j, t)


def d_never(c, lt, d, t, cam):
    j = put(HONK, c, cam, *JIM_OUT, t, expr="flat", arms=(20, 10, 20, 10), look=(0, 0), blink=False)
    soaked(c, j, t)
    if lt > 0.9: pop_text(c, "...", j["head"][0] + j["R"] * 1.1, j["head"][1] - j["R"] * 0.9, lt - 0.9, 80, WHITE)


# ------------------------------------------------------------------ shots
SHOTS = [
    S(0.0, "dash", DASH, L(side=1, glow=1, fuel=0.12), d_hook),
    S(wt(1, 0) - 0.05, "dash", DASH_W, L(side=1, glow=1, fuel=0.12), d_secret),
    S(wt(2, 0) - 0.05, "gasstation", WIDE, GAS(a=lambda t: [car_in(t, T_IN), 0]), d_pullin),
    S(wt(3, 0) - 0.05, "gasstation", (([1.0, 0.5, 5.0], [0.0, 0.9, 1.7], 44), ([0.9, 0.55, 4.6], [0.0, 0.95, 1.7], 44)), GAS(a=[0.0, 0]), d_rain),
    S(wt(4, 0) - 0.05, "gasstation", CAP_C, GAS(a=lambda t: [0.0, 0, LANE, 0.0]), d_wrong),
    S(wt(5, 0) - 0.05, "gasstation", WIDE, GAS(a=jim_turn), d_turn),
    S(wt(6, 0) - 0.05, "gasstation", JIM_C, GAS(a=[0.0, 1, LANE, 1.0]), d_soaked),
    S(wt(6, 3) - 0.05, "gasstation", (([2.6, 1.6, 5.6], [3.6, 1.3, LANE], 44), ([2.7, 1.55, 5.2], [3.6, 1.3, LANE], 44)), GAS(a=[0.0, 1, LANE, 1.0], b=[4.1, 1]), d_honk),
    S(wt(7, 0) - 0.05, "office", close(*OFF_J, dist=3.6, side=0.4), L(notes=0), d_desk),
    S(wt(7, 6) - 0.05, "office", close(*OFF_J, dist=2.7, side=0.3, h=1.25), L(notes=0), d_memo),
    S(wt(8, 0) - 0.05, "dash", DASH, lambda lt, d, t: dict(t=t, side=1 if lt > 0.5 else 0, glow=1 if lt > 0.5 else 0, fuel=0.12), d_idea_dash),
    S(wt(9, 0) - 0.05, "office", close(*OFF_J, dist=3.0, side=0.3), L(notes=0), d_wait),
    S(wt(9, 3) - 0.05, "office", close(*OFF_J, dist=3.4, side=0.3), L(notes=0), d_yes),
    S(wt(10, 0) - 0.05, "gasstation", WIDE, GAS(rain=0, c=lambda t: [car_in(t, wt(10, 0) - 0.05, 1.2, -3.5), 0, LANE, 0.0]), d_1989),
    S(wt(11, 0) - 0.05, "gasstation", (([0.3, 3.2, 11.5], [0.0, 1.4, 0.5], 52), ([0.3, 3.0, 10.5], [0.0, 1.4, 0.5], 52)), GAS(rain=0, c=[0.0, 0, LANE, 0.0], b=[0.2, 1, -1.7]), d_every),
    S(wt(12, 0) - 0.05, "dash", DASH, L(side=-1, glow=1, fuel=0.12), d_left),
    S(wt(12, 4) - 0.05, "gasstation", (([-0.4, 1.45, -1.9], [-0.45, 0.9, 0.97], 44), ([-0.42, 1.42, -1.6], [-0.45, 0.9, 0.97], 44)), GAS(rain=0, c=lambda t: [0.6, 0, LANE, clamp((t - wt(12, 4)) / 0.5)]), d_left_car),
    S(wt(13, 0) - 0.05, "gasstation", JIM_C, GAS(rain=1, a=[0.0, 1, LANE, 1.0]), d_proud),
    S(wt(14, 0) - 0.05, "gasstation", CAP_C, GAS(rain=1, b=[0.0, 0, LANE, 0.0]), d_honker_wrong),
    S(wt(14, 4) - 0.05, "gasstation", close(*JIM_OUT, dist=2.5, side=-0.2), GAS(rain=1, b=[0.0, 0, LANE, 0.0]), d_never),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("THIS TINY ARROW", "HAS A SECRET")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=13)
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
    # rain bed (filtered noise) while it rains
    rng_ = np.random.default_rng(3)
    def rain_bed(t0, t1, db=-30):
        i0, i1 = int(t0 * SR), min(n, int(t1 * SR))
        if i1 <= i0: return
        nz = rng_.standard_normal((i1 - i0, 2))
        nz = np.cumsum(nz, axis=0); nz -= np.convolve(nz[:, 0], np.ones(200) / 200, "same")[:, None]
        nz /= max(1e-6, np.abs(nz).max())
        env = np.minimum(1, np.minimum(np.arange(i1 - i0), np.arange(i1 - i0)[::-1]) / (0.15 * SR))[:, None]
        mix[i0:i1] += nz * env * 10 ** (db / 20)
    rain_bed(wt(2, 0) - 0.05, wt(7, 0) - 0.05); rain_bed(wt(13, 0) - 0.05, TOTAL + 0.4)
    sfx(0.0, "boom-hit-medium", -9)
    for s in SHOTS[1:]: sfx(s.t0 - 0.1, "whoosh-fast-medium", -26)
    sfx(wt(1, 7), "shimmer-medium-bright", -16)
    sfx(T_IN + 0.2, "whoosh-slow-medium", -16)
    sfx(wt(4, 6), "data-decrease-short", -12)
    sfx(T_TURN, "whoosh-slow-medium", -14)
    for k in range(3): sfx(wt(6, 3) + 0.15 + k * 0.35, "tone-step-1", -8)
    sfx(wt(7, 6) + 0.8, "pop-medium-in", -12)
    sfx(wt(8, 0) + 0.5, "tone-ding-high", -14)
    sfx(wt(9, 0), "time-clock-fast", -16)
    sfx(wt(9, 3), "celebration-popper", -14)
    sfx(wt(11, 0), "data-countup-short", -16)
    for i in range(12): sfx(wt(11, 0) + 0.1 + i * 0.09, "pop-small-in", -18)
    sfx(wt(12, 4) + 0.5, "tone-ding-high", -14)
    sfx(wt(14, 4), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep06_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep06.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
