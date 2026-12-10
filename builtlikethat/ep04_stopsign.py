"""Wait, That's Why?! #4 – why stop signs have 8 sides (and used to be yellow).   python3 ep04_stopsign.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep04_lines import LINES
from voice import narrate

NAME = "BLT04_StopSign"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep04")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep04")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

GARY = Guy(hair="cap", hcol=(200, 70, 60), suit=(230, 140, 60), tie=None, mustache=True, seed=31)
ENG1 = Guy(hair="bald", hcol=(128, 116, 106), suit=(70, 80, 100), mustache=True, tie=(180, 60, 60), seed=33)
ENG2 = Guy(hair="curly", hcol=(48, 38, 34), suit=(128, 124, 120), tie=(70, 132, 214), glasses=True, seed=35)
LU_X = 10.0                       # sign line-up centre (world x)
LU = {"circle": LU_X - 1.7, "oct": LU_X - 0.57, "diamond": LU_X + 0.56, "rect": LU_X + 1.69}
SIGN = (2.05, 2.0, 2.1)           # stop sign face centre


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, h=1.75, y=0.0, hop=0.0, **kw):
    sx, sy, s = place(cam, x, z, y=y, height=h)
    j = G.draw(c, sx, sy - hop * s, s, t, **kw); j["s"] = s
    return j


def pop_text(c, s, x, y, lt, size=80, col=YELLOW, delay=0.0, rot=0):
    u = back(clamp((lt - delay) / 0.25))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    text(c, s, 0, 0, F_CAP, size, col, 1, stroke=size * 0.16, scol=(10, 10, 14)); c.restore()


def driver(c, cam, gz, t, expr="grin", **kw):
    """Gary sitting in his open car (car centre z = gz, facing -z); clipped at the door line"""
    _, door_y, _ = cam.project((0.45, 0.98, gz + 0.55))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, door_y))
    j = put(GARY, c, cam, 0.42, gz + 0.5, t, h=1.55, y=0.3, expr=expr, **kw)
    c.restore(); return j


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


def X(**kw): return lambda lt, d, t: dict(dict(t=t), **kw)


def sign_close(x, y=2.0, z=0.0, dist=1.6, side=0.15, fov=40, push=0.25):
    return (([x + side, y + 0.05, z + dist], [x, y, z], fov), ([x + side * 0.6, y + 0.04, z + dist - push], [x, y, z], fov))


# ------------------------------------------------------------------ car paths
T_CH = wt(2, 0) - 0.05
def gz_chaos(t): return lerp(9.0, -9.0, clamp((t - T_CH) / 2.4))
def ox_chaos(t): return lerp(-14.0, 12.0, clamp((t - T_CH - 0.3) / 2.4))
T_ZOOM = wt(3, 0) - 0.05
def gz_zoom(t): return lerp(9.0, -14.0, clamp((t - T_ZOOM) / 1.6))
T_END = wt(14, 0) - 0.05
def gz_end(t):
    u = t - T_END
    if t < wt(14, 4) - 0.2: return lerp(8.0, 3.3, ease(clamp(u / 1.0)))
    return lerp(3.3, 2.35, ease(clamp((t - wt(14, 4) + 0.2) / 0.35)))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam): pass


def d_years(c, lt, d, t, cam):
    u = back(clamp((lt - 0.1) / 0.25))
    if u > 0: chip(c, "1924 – 1954", 540, 1120, 62 * u, bg=(30, 30, 40))


def d_count8(c, lt, d, t, cam):
    sx, sy, ppm = cam.project(SIGN)
    n = int(clamp((t - wt(1, 3)) / 1.1) * 8.999)
    for k in range(n):
        a = -math.pi / 2 + (k + 0.5) * math.pi / 4
        pop_text(c, str(k + 1), sx + math.cos(a) * 0.56 * ppm, sy + math.sin(a) * 0.56 * ppm + 20, 1, 70, WHITE)


def d_chaos(c, lt, d, t, cam):
    gz = gz_chaos(t)
    if gz < 8.5: driver(c, cam, gz, t, expr="happy_closed", arms=(20, 10, 160, 10))
    if 0.7 < lt < 2.2: pop_text(c, "HONK!", 300, 620, lt - 0.7, 90, YELLOW, 0, -0.15)
    if 1.0 < lt: pop_text(c, "!!", 760, 560, lt - 1.0, 110, (240, 80, 70))


def d_gary(c, lt, d, t, cam):
    j = driver(c, cam, 4.0, t, expr="grin", arms=(20, 10, 70, 30), look=(-0.3, 0))
    if t > wt(2, 6) - 0.1:
        u = back(clamp((t - wt(2, 6) + 0.1) / 0.25)); chip(c, "GARY", j["head"][0], j["head"][1] - j["R"] * 1.35, 56 * u, bg=(30, 30, 40))


def d_zoom(c, lt, d, t, cam):
    gz = gz_zoom(t)
    if gz < 8.5: driver(c, cam, gz, t, expr="happy_closed", arms=(20, 10, 160, 10))
    if lt > 0.3: pop_text(c, "ZOOM!", 540, 600, lt - 0.3, 110, YELLOW, 0, -0.1)


def engineers(c, cam, t, lt, point=False):
    put(ENG1, c, cam, LU_X - 1.25, 2.6, t, expr="smile", talk=talk(lt, 0.5), arms=(20, 10, 100, -10) if point else (20, 10, 40, 60), look=(0.6, -0.3))
    put(ENG2, c, cam, LU_X + 1.25, 2.6, t, expr="smile", arms=(40, 60, 20, 10), look=(-0.6, -0.3))


def d_1923(c, lt, d, t, cam):
    engineers(c, cam, t, lt)
    u = back(clamp((lt - 0.2) / 0.25))
    if u > 0: chip(c, "1923", 540, 520, 70 * u, bg=(30, 30, 40))


def d_rule(c, lt, d, t, cam):
    engineers(c, cam, t, lt, point=True)
    u = clamp((t - wt(5, 1)) / 1.4)
    if u > 0:
        x0, x1, y = 170, 910, 560
        rrect(c, x0, y - 22, (x1 - x0), 44, 22, (60, 60, 70), 0.85)
        rrect(c, x0, y - 22, (x1 - x0) * u, 44, 22, lerpc((90, 200, 110), (230, 70, 60), u))
        text(c, "CORNERS", x0 + 10, y - 40, F_CAP, 40, WHITE, 1, align="left", stroke=6)
        text(c, "DANGER", x1 - 10, y - 40, F_CAP, 40, (240, 90, 80), 1, align="right", stroke=6)


def label(c, s, lt, col=WHITE, delay=0.15):
    pop_text(c, s, 540, 1270, lt, 84, col, delay)


def d_circle(c, lt, d, t, cam): label(c, "RAILROAD", lt, YELLOW)
def d_oct(c, lt, d, t, cam): label(c, "STOP", lt, (240, 90, 80))
def d_diamond(c, lt, d, t, cam): label(c, "CAREFUL", lt, YELLOW)
def d_rect(c, lt, d, t, cam): label(c, "INFO", lt, WHITE)


def d_bonus(c, lt, d, t, cam):
    sx, sy, ppm = cam.project(SIGN)
    if lt > 0.3: sparkle(c, sx + 0.45 * ppm, sy - 0.45 * ppm, 34, clamp((lt - 0.3) / 0.2), YELLOW)


def d_behind(c, lt, d, t, cam):
    sx, sy, ppm = cam.project(SIGN)
    u = clamp((lt - 0.3) / 0.4); r = 0.5 * ppm
    if u > 0:
        pts = [(sx + math.cos(math.pi / 8 + k * math.pi / 4) * r, sy + math.sin(math.pi / 8 + k * math.pi / 4) * r) for k in range(8)]
        c.drawPath(poly(pts), P(YELLOW, u, stroke=12))
        pop_text(c, "STILL A STOP", 540, 1120, lt - 0.5, 78, YELLOW)


def d_why(c, lt, d, t, cam):
    j = put(ENG2, c, cam, LU_X + 0.5, 1.7, t, expr="worried", arms=(70, 90, 70, 90), look=(-0.4, -0.2))
    pop_text(c, "?", j["head"][0] + j["R"] * 1.1, j["head"][1] - j["R"] * 0.9, lt, 120, YELLOW, 0.1)


def d_fade(c, lt, d, t, cam):
    sx, sy, ppm = cam.project((LU["oct"], 2.0, 0.0))
    k = clamp(lt / 1.2)
    c.drawCircle(sx, sy, 0.62 * ppm, P((255, 240, 225), 0.75 * k))
    c.drawCircle(860, 330, 80, P((255, 215, 90), 0.9));
    for i in range(10):
        a = i * math.pi / 5 + lt; c.drawLine(860 + math.cos(a) * 100, 330 + math.sin(a) * 100, 860 + math.cos(a) * 140, 330 + math.sin(a) * 140, P((255, 215, 90), stroke=10))
    if lt > 0.4: pop_text(c, "FADED", 540, 1120, lt - 0.4, 84, (255, 200, 190))


def d_night(c, lt, d, t, cam):
    c.drawRect(skia.Rect.MakeWH(W, H), P((12, 18, 48), 0.78 * clamp(lt / 0.3)))
    c.drawCircle(820, 300, 55, P((240, 240, 220), 0.9))
    pop_text(c, "INVISIBLE AT NIGHT", 540, 1120, lt - 0.2, 66, (170, 190, 255))


def d_30y(c, lt, d, t, cam):
    y = int(lerp(1924, 1954, clamp(lt / max(0.5, d - 0.3))))
    rrect(c, 360, 420, 360, 150, 24, (250, 250, 245), 0.95)
    text(c, str(y), 540, 530, F_CAP, 110, (30, 30, 40))


def d_1954(c, lt, d, t, cam):
    sx, sy, ppm = cam.project(SIGN)
    for i in range(6):
        a = lt * 2 + i * 1.05
        sparkle(c, sx + math.cos(a) * 0.6 * ppm, sy + math.sin(a) * 0.6 * ppm, 30, clamp(lt / 0.3), WHITE)
    u = back(clamp((lt - 0.1) / 0.25))
    if u > 0: chip(c, "1954", 540, 1120, 70 * u, bg=(30, 30, 40))


def d_red(c, lt, d, t, cam):
    if lt > 0.2: pop_text(c, "RED!", 540, 560, lt - 0.2, 120, (240, 80, 70))


def d_message(c, lt, d, t, cam):
    for i, k in enumerate(("circle", "oct", "diamond", "rect")):
        sx, sy, ppm = cam.project((LU[k], 2.0, 0.0))
        if lt > 0.15 + i * 0.15: sparkle(c, sx + 0.35 * ppm, sy - 0.35 * ppm, 26, 1.0, YELLOW)


def d_stops(c, lt, d, t, cam):
    gz = gz_end(t)
    driver(c, cam, gz, t, expr="grin", arms=(20, 10, 70, 30), look=(0.4, -0.2))


def d_mostly(c, lt, d, t, cam):
    gz = gz_end(t)
    j = driver(c, cam, gz, t, expr="smug" if t > wt(14, 4) + 0.2 else "grin", arms=(20, 10, 70, 30), look=(0.4, -0.2))
    if t > wt(14, 4) + 0.15: pop_text(c, "...", 820, 560, t - wt(14, 4) - 0.15, 110, WHITE)


# ------------------------------------------------------------------ shots
def ST(**kw): return X(**kw)
SIGN_C = sign_close(SIGN[0], SIGN[1], SIGN[2], dist=2.0)
LU_WIDE = (([LU_X, 2.5, 8.8], [LU_X, 1.3, 0], 46), ([LU_X, 2.45, 8.2], [LU_X, 1.3, 0], 46))
CROSS = (([3.4, 2.6, 9.5], [0.4, 0.6, -1.0], 48), ([3.0, 2.5, 8.8], [0.4, 0.6, -1.0], 48))
BEHIND_CAR = (([0.6, 1.6, 9.0], [0.6, 1.0, -3], 50), ([0.6, 1.6, 8.6], [0.6, 1.0, -3], 50))
SHOTS = [
    S(0.0, "crossroad", SIGN_C, ST(red=0, gary=99, other=99), d_hook),
    S(wt(1, 0) - 0.05, "crossroad", sign_close(LU["oct"], dist=2.2), ST(red=0), d_years),
    S(wt(1, 3) - 0.05, "crossroad", sign_close(SIGN[0], SIGN[1], SIGN[2], dist=2.9, side=-0.2), ST(red=0), d_count8),
    S(T_CH, "crossroad", CROSS, lambda lt, d, t: dict(t=t, stop=False, gary=round(gz_chaos(t), 3), other=round(ox_chaos(t), 3), bump=1), d_chaos, move="linear"),
    S(wt(2, 5) - 0.05, "crossroad", (([0.6, 1.75, 6.8], [0.45, 1.25, 4.0], 42), ([0.62, 1.72, 6.5], [0.45, 1.25, 4.0], 42)), X(stop=False, gary=4.0, other=99), d_gary),
    S(T_ZOOM, "crossroad", (([-1.6, 0.6, 1.4], [0.8, 0.7, 2.0], 52), ([-1.6, 0.6, 1.4], [0.8, 0.7, -3.0], 52)), lambda lt, d, t: dict(t=t, stop=False, gary=round(gz_zoom(t), 3), other=99, bump=1), d_zoom, move="linear"),
    S(wt(4, 0) - 0.05, "crossroad", LU_WIDE, ST(red=0), d_1923),
    S(wt(5, 0) - 0.05, "crossroad", (([LU_X, 2.4, 7.8], [LU_X, 1.3, 0], 46), ([LU_X, 2.4, 7.2], [LU_X, 1.3, 0], 46)), ST(red=0), d_rule),
    S(wt(6, 0) - 0.05, "crossroad", sign_close(LU["circle"], dist=1.9), ST(red=0), d_circle),
    S(wt(6, 4) - 0.05, "crossroad", sign_close(LU["oct"], dist=1.9), ST(red=0), d_oct),
    S(wt(7, 0) - 0.05, "crossroad", sign_close(LU["diamond"], dist=1.9), ST(red=0), d_diamond),
    S(wt(7, 5) - 0.05, "crossroad", sign_close(LU["rect"], dist=1.9), ST(red=0), d_rect),
    S(wt(8, 0) - 0.05, "crossroad", (([3.2, 1.9, 5.5], [2.05, 1.7, 2.1], 44), ([3.0, 1.9, 5.0], [2.05, 1.7, 2.1], 44)), ST(red=0), d_bonus),
    S(wt(8, 7) - 0.05, "crossroad", (([2.6, 2.0, -1.0], [2.05, 1.95, 2.1], 44), ([2.4, 2.0, -0.6], [2.05, 1.95, 2.1], 44)), ST(red=0, other=-6), d_behind),
    S(wt(9, 0) - 0.05, "crossroad", (([LU_X + 0.7, 1.55, 4.6], [LU_X + 0.5, 1.4, 1.7], 40), ([LU_X + 0.65, 1.55, 4.3], [LU_X + 0.5, 1.4, 1.7], 40)), ST(red=0), d_why),
    S(wt(9, 4) - 0.05, "crossroad", sign_close(LU["oct"], dist=2.0), ST(red=1), d_fade),
    S(wt(9, 9) - 0.1, "crossroad", sign_close(LU["oct"], dist=2.4, side=-0.2), ST(red=1), d_night),
    S(wt(10, 0) - 0.05, "crossroad", (([3.5, 1.8, 6.0], [2.05, 1.6, 2.1], 46), ([3.1, 1.8, 5.2], [2.05, 1.6, 2.1], 46)), ST(red=0), d_30y),
    S(wt(11, 0) - 0.05, "crossroad", SIGN_C, ST(red=1), d_1954),
    S(wt(12, 0) - 0.05, "crossroad", CROSS, ST(red=1, gary=99), d_red),
    S(wt(13, 0) - 0.05, "crossroad", LU_WIDE, ST(red=1), d_message),
    S(T_END, "crossroad", BEHIND_CAR, lambda lt, d, t: dict(t=t, red=1, gary=round(gz_end(t), 3), other=99, brake=clamp((t - T_END - 0.7) / 0.3)), d_stops),
    S(wt(14, 4) - 0.25, "crossroad", (([0.9, 1.7, -3.6], [0.8, 1.05, 2.4], 48), ([0.9, 1.65, -3.3], [0.8, 1.05, 2.4], 48)), lambda lt, d, t: dict(t=t, red=1, gary=round(gz_end(t), 3), other=99, brake=1), d_mostly),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("THIS WAS NORMAL", "FOR 30 YEARS")


def overlay(c, t):
    a = 1 - seg(t, 2.6, 2.9)
    if a > 0:
        u = 1.0 + 0.04 * math.sin(t * 6)
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOKTXT[0], 0, 0, F_CAP, 76, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOKTXT[1], 0, 88, F_CAP, 82, YELLOW, a, stroke=14, scol=(10, 10, 14))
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
    bed = music.render("lofi", 102, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=9)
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
    for s in SHOTS[1:]: sfx(s.t0 - 0.1, "whoosh-fast-medium", -26)
    for k in range(8): sfx(wt(1, 3) + k * 0.137, "pop-small-in", -18)
    sfx(T_CH + 0.7, "cinematic-slam-big", -20)
    sfx(T_ZOOM, "riser-1s-soft", -16)
    sfx(wt(4, 2), "pop-small-in", -14)
    sfx(wt(5, 1), "data-countup-medium", -18)
    for k in range(4): sfx(wt(6 if k < 2 else 7, (0, 4, 0, 5)[k]) + 0.1, "tone-ding-high", -20)
    sfx(wt(8, 7), "shimmer-medium-bright", -18)
    sfx(wt(9, 4), "data-decrease-short", -14)
    sfx(wt(10, 0), "data-countup-long", -20)
    sfx(wt(11, 0), "shimmer-long-sparkle", -18)
    sfx(wt(12, 4), "cinematic-slam-big", -16)
    sfx(wt(14, 4) - 0.2, "boom-hit-medium", -16)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep04_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=8)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep04.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
