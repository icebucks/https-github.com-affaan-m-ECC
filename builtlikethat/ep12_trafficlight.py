"""Wait, That's Why?! #12 – Why red is always on top of a traffic light (+ Syracuse's green-on-top light).   python3 ep12_trafficlight.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep12_lines import LINES
from voice import narrate

NAME = "BLT12_TrafficLight"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep12")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep12")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

DRIVER = Guy(hair="side", hcol=(70, 50, 36), suit=(70, 96, 140), glasses=True, seed=141)
KID1 = Guy(hair="curly", hcol=(60, 40, 28), suit=(120, 100, 80), tie=None, collar=False, seed=143)
KID2 = Guy(hair="side", hcol=(176, 92, 40), suit=(86, 110, 78), tie=None, collar=False, seed=145)
BR = (150, 108, 58)
STATUE = Guy(skin=(168, 124, 70), hair="curly", hcol=(120, 84, 44), suit=BR, shirt=(160, 116, 64), tie=None, pants=(136, 96, 50), shoes=(112, 78, 40), seed=149, cheek=False)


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


# ------------------------------------------------------------------ layout
LX, LZ = 1.1, 0.35                                      # traffic light pole
TOP, MID, BOT = (LX, 3.26, LZ + 0.15), (LX, 2.95, LZ + 0.15), (LX, 2.64, LZ + 0.15)
SY = 0.12                                               # sidewalk height
D_P = (-0.3, 1.0)                                       # driver / pedestrian
K1, K2 = (-0.55, 1.0), (0.3, 1.3)                       # stone-throwing kids
ST_P = (-0.1, 1.6)                                      # statue
LIGHTC = (([LX + 0.15, 2.95, 2.05], [LX, 2.95, LZ], 40), ([LX + 0.05, 2.95, 1.75], [LX, 2.95, LZ], 40))
STREET = (([0.0, 1.7, 6.0], [0.4, 1.6, -2.0], 50), ([0.25, 1.65, 5.4], [0.4, 1.6, -2.0], 50))
LOOKUP = (([-1.0, 1.0, 3.6], [0.7, 2.4, -0.5], 50), ([-0.85, 1.0, 3.2], [0.7, 2.4, -0.5], 50))
LIGHTL = (([LX - 0.3, 2.95, 3.7], [LX - 0.3, 2.95, LZ], 40), ([LX - 0.28, 2.95, 3.35], [LX - 0.28, 2.95, LZ], 40))
WIDE = (([-0.4, 1.35, 5.4], [0.45, 1.75, -0.5], 50), ([-0.25, 1.35, 4.9], [0.45, 1.75, -0.5], 50))
DRV = (([-0.9, 1.3, 3.9], [0.5, 1.9, -0.3], 50), ([-0.75, 1.3, 3.5], [0.5, 1.9, -0.3], 50))
SIG = lambda **kw: L(**dict(dict(lit="r", cb=0, flip=0, smash=0, irish=False, many=False), **kw))


def chip_in(c, s, y, lt, size=56, delay=0.0, x=540, bg=(30, 30, 40)):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, x, y, size * u, bg=bg)


def ring(c, cam, p, lt, r=0.09, col=YELLOW, a=1.0):
    sx, sy, ppm = cam.project(p)
    u = back(clamp(lt / 0.25))
    if u > 0: c.drawCircle(sx, sy, ppm * r * u * (1 + 0.06 * math.sin(lt * 8)), P(col, 0.95 * a, stroke=9))


def arrow_lbl(c, cam, p, s, lt, col=WHITE, side=1):
    sx, sy, ppm = cam.project(p)
    u = back(clamp(lt / 0.25))
    if u <= 0: return
    x0 = sx + side * ppm * 0.2; x1 = x0 + side * 90
    c.drawLine(x0, sy, x1, sy, P(col, stroke=8))
    c.save(); c.translate(x1 + side * 20, sy); c.scale(u, u)
    text(c, s, side * (skia.Font(F_CAP, 58).measureText(s) / 2), 20, F_CAP, 58, col, 1, stroke=10, scol=(10, 10, 14)); c.restore()


def doc(c, x, y, w, h, title, lines, lt, rot=-4):
    u = back(clamp(lt / 0.3))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 10, -h / 2 + 12, w, h), P((0, 0, 0), 0.25))
    c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P((250, 244, 226))); c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), P(INK, stroke=5))
    text(c, title, 0, -h / 2 + 70, F_CAP, 46, INK)
    for i, s_ in enumerate(lines): text(c, s_, 0, -h / 2 + 140 + i * 58, F_SANS, 40, (60, 50, 40))
    c.restore()


def men12(c, y, lt):
    for i in range(12):
        x = 540 + (i - 5.5) * 84
        u = back(clamp((lt - i * 0.05) / 0.2))
        if u <= 0: continue
        col = (255, 120, 90) if i == 7 else (235, 235, 240)
        c.save(); c.translate(x, y); c.scale(1.25 * u, 1.25 * u)
        c.drawCircle(0, -58, 20, P(col)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-22, -34, 44, 70), 14, 14), P(col))
        c.drawCircle(0, -58, 20, P(INK, stroke=4)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-22, -34, 44, 70), 14, 14), P(INK, stroke=4))
        c.restore()


def stone(c, x0, y0, x1, y1, u, r=14):
    if not (0 < u < 1): return
    x = lerp(x0, x1, u); y = lerp(y0, y1, u) - math.sin(u * math.pi) * 260
    c.drawCircle(x, y, r, P((140, 136, 128))); c.drawCircle(x, y, r, P(INK, stroke=3))


def plaque(c, x, y, lt):
    u = back(clamp(lt / 0.3))
    if u <= 0: return
    c.save(); c.translate(x, y); c.scale(u, u)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-230, -70, 460, 140), 14, 14), P((70, 52, 30)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-218, -58, 436, 116), 10, 10), P((196, 156, 80), stroke=5))
    text(c, "STONE THROWERS", 0, -6, F_CAP, 50, (236, 200, 120)); text(c, "TIPPERARY HILL", 0, 44, F_SANS, 34, (220, 190, 130)); c.restore()


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    ring(c, cam, TOP, lt + 0.3, 0.16, YELLOW)
    if t > wt(0, 11) - 0.05: pop_text(c, "NOT RANDOM", 540, 1220, t - wt(0, 11) + 0.05, 96, WHITE, 0.0, -0.04)


def d_cb(c, lt, d, t, cam):
    put(DRIVER, c, cam, *D_P, t, y=SY, expr="flat", look=(0.6, -0.6), arms=(20, 10, 20, 10))
    if t > wt(1, 2) - 0.1: chip_in(c, "COLORBLIND VIEW", 560, t - wt(1, 2) + 0.1, 50)


def d_same(c, lt, d, t, cam):
    k = 1 if t < wt(1, 8) else 0
    if t > wt(1, 3) - 0.1: arrow_lbl(c, cam, TOP, "RED?", t - wt(1, 3) + 0.1, WHITE, -1)
    if t > wt(1, 5) - 0.1: arrow_lbl(c, cam, BOT, "GREEN?", t - wt(1, 5) + 0.1, WHITE, -1)
    if t > wt(1, 10) - 0.05: pop_text(c, "SAME?!", 540, 420, t - wt(1, 10) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_men(c, lt, d, t, cam):
    men12(c, 760, lt)
    if t > wt(2, 3) - 0.05: pop_text(c, "1 IN 12 MEN", 540, 560, t - wt(2, 3) + 0.05, 100, YELLOW, 0.0, -0.04)


def d_how(c, lt, d, t, cam):
    put(DRIVER, c, cam, *D_P, t, y=SY, expr="worried", look=(0.6, -0.6), arms=(20, 10, 80, 120), sweat=0.5)
    if t > wt(3, 7) - 0.05: pop_text(c, "?", 760, 560, t - wt(3, 7) + 0.05, 160, WHITE, 0.0, 0.1)
    if t > wt(3, 8) - 0.05: pop_text(c, "POSITION!", 540, 1220, t - wt(3, 8) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_pos(c, lt, d, t, cam):
    if t > wt(4, 0) - 0.1: arrow_lbl(c, cam, TOP, "STOP", t - wt(4, 0) + 0.1, (255, 120, 100), -1)
    if t > wt(4, 4) - 0.1: arrow_lbl(c, cam, BOT, "GO", t - wt(4, 4) + 0.1, (120, 230, 140), -1)


def d_rule(c, lt, d, t, cam):
    if t > wt(5, 0) - 0.1: arrow_lbl(c, cam, TOP, "TOP = STOP", t - wt(5, 0) + 0.1, WHITE, -1)
    if t > wt(5, 4) - 0.1: arrow_lbl(c, cam, BOT, "BOTTOM = GO", t - wt(5, 4) + 0.1, WHITE, -1)
    if t > wt(5, 7) - 0.05: pop_text(c, "NO COLOR NEEDED", 540, 420, t - wt(5, 7) + 0.05, 86, YELLOW, 0.0, -0.04)


def d_1920(c, lt, d, t, cam):
    if t > wt(6, 3) - 0.1: chip_in(c, "LATE 1920s", 560, t - wt(6, 3) + 0.1, 56)
    if t > wt(6, 7) - 0.25: doc(c, 540, 820, 520, 260, "THE RULE", ["RED ALWAYS ON TOP"], t - wt(6, 7) + 0.25)


def d_syr(c, lt, d, t, cam):
    if t > wt(7, 2) - 0.05: pop_text(c, "EXCEPT...", 540, 560, t - wt(7, 2) + 0.05, 96, WHITE, 0.0, -0.04)
    if t > wt(7, 6) - 0.1: chip_in(c, "SYRACUSE, NEW YORK", 680, t - wt(7, 6) + 0.1, 54)


FLIP8 = lambda t: clamp((t - wt(8, 3)) / 0.7)


def d_upside(c, lt, d, t, cam):
    if t > wt(8, 4) - 0.05: pop_text(c, "UPSIDE DOWN", 540, 1220, t - wt(8, 4) + 0.05, 100, WHITE, 0.0, -0.04)
    if t > wt(8, 6) - 0.15:
        ring(c, cam, TOP, t - wt(8, 6) + 0.15, 0.16, (120, 230, 140))
        arrow_lbl(c, cam, TOP, "GREEN!", t - wt(8, 6) + 0.15, (120, 230, 140), -1)


def d_irish(c, lt, d, t, cam):
    for G_, (x, z), lk in ((KID1, K1, (0.6, -0.6)), (KID2, K2, (0.5, -0.7))):
        put(G_, c, cam, x, z, t, h=1.45, y=SY, expr="angry", look=lk, arms=(20, 10, 30, 20), brow=8)
    if t > wt(9, 6) - 0.1: arrow_lbl(c, cam, TOP, "BRITISH RED", t - wt(9, 6) + 0.1, (255, 120, 100), -1)
    if t > wt(9, 12) - 0.1: arrow_lbl(c, cam, BOT, "IRISH GREEN", t - wt(9, 12) + 0.1, (120, 230, 140), -1)
    if t > wt(9, 5) - 0.1: pop_text(c, "ABOVE?!", 400, 780, t - wt(9, 11) + 0.05, 90, YELLOW, 0.0, -0.04) if t > wt(9, 11) - 0.05 else None


def d_throw(c, lt, d, t, cam):
    js = []
    for i, (G_, (x, z)) in enumerate(((KID1, K1), (KID2, K2))):
        ph = (t * 1.6 + i * 0.5) % 1
        arm = 170 if ph < 0.25 else 60
        js.append(put(G_, c, cam, x, z, t, h=1.45, y=SY, expr="angry", look=(0.6, -0.6), arms=(20, 10, arm, 30), brow=8))
    tx, ty, _ = cam.project(TOP)
    for i, j in enumerate(js):
        hx, hy = j["hand_r"]
        for k in range(2):
            u = ((t * 1.6 + i * 0.5 + k * 0.5) % 1) * 1.2 - 0.1
            stone(c, hx, hy, tx, ty, u)
    if t > wt(10, 4) - 0.05: pop_text(c, "SMASH!", 540, 1220, t - wt(10, 4) + 0.05, 120, YELLOW, 0.0, -0.06)


SMASH11 = lambda t: 1.0 if (wt(11, 2) <= t < wt(11, 4) or wt(11, 6) <= t < wt(11, 8) + 0.3) else 0.0
FLIP11 = lambda t: clamp((t - wt(11, 13)) / 0.6)


def d_fix(c, lt, d, t, cam):
    for k_, s_, col in ((0, "FIX", WHITE), (2, "SMASH", YELLOW), (4, "FIX", WHITE), (6, "SMASH", YELLOW)):
        if wt(11, k_) - 0.05 < t < wt(11, k_ + 2) - 0.05: pop_text(c, s_, 540, 1220, t - wt(11, k_) + 0.05, 120, col, 0.0, -0.05)
    if t > wt(11, 14) - 0.05: pop_text(c, "FLIPPED!", 540, 1220, t - wt(11, 14) + 0.05, 120, (120, 230, 140), 0.0, -0.05)


def d_statue(c, lt, d, t, cam):
    put(STATUE, c, cam, *ST_P, t, y=SY + 0.25, expr="grin", look=(0.6, -0.6), arms=(20, 10, 160, 40), bob=False, blink=False, shadow=False)
    sx, sy, s = place(cam, ST_P[0], ST_P[1], y=SY, height=1.75)
    c.drawRect(skia.Rect.MakeLTRB(sx - 70 * s, sy - 60 * s, sx + 70 * s, sy + 8 * s), P((150, 146, 138)))
    c.drawRect(skia.Rect.MakeLTRB(sx - 70 * s, sy - 60 * s, sx + 70 * s, sy + 8 * s), P(INK, stroke=4))
    if t > wt(12, 5) - 0.1: chip_in(c, "TIPPERARY HILL", 560, t - wt(12, 5) + 0.1, 54)
    if t > wt(12, 13) - 0.2: plaque(c, 540, 1180, t - wt(12, 13) + 0.2)


def d_end(c, lt, d, t, cam):
    ring(c, cam, TOP, lt, 0.16, YELLOW)
    if t > wt(13, 5) - 0.05: pop_text(c, "TOP = STOP", 540, 1220, t - wt(13, 5) + 0.05, 120, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
CB1 = lambda t: clamp((t - wt(1, 2)) / 0.6)
LIT_ALT = lambda t: "r" if int((t - wt(1, 3)) / 0.9) % 2 == 0 else "g"
LIT4 = lambda t: "r" if t < wt(4, 4) - 0.1 else "g"
LIT5 = lambda t: "r" if t < wt(5, 4) - 0.1 else "g"
SHOTS = [
    S(0.0, "signal", LIGHTC, SIG(), d_hook),
    S(wt(1, 0) - 0.05, "signal", DRV, SIG(cb=CB1), d_cb),
    S(wt(1, 3) - 0.05, "signal", LIGHTL, SIG(cb=1, lit=LIT_ALT), d_same),
    S(wt(2, 0) - 0.05, "signal", STREET, SIG(cb=1, lit="y"), d_men),
    S(wt(3, 0) - 0.05, "signal", close(*D_P, dist=3.6, side=0.4, h=1.2), SIG(cb=1), d_how),
    S(wt(4, 0) - 0.05, "signal", LIGHTL, SIG(lit=LIT4), d_pos),
    S(wt(5, 0) - 0.05, "signal", LIGHTL, SIG(cb=1, lit=LIT5), d_rule),
    S(wt(6, 0) - 0.05, "signal", STREET, SIG(many=True), d_1920),
    S(wt(7, 0) - 0.05, "signal", STREET, SIG(many=True, irish=True), d_syr),
    S(wt(8, 0) - 0.05, "signal", LIGHTL, SIG(irish=True, flip=FLIP8, lit="g"), d_upside),
    S(wt(9, 0) - 0.05, "signal", WIDE, SIG(irish=True), d_irish),
    S(wt(10, 0) - 0.05, "signal", WIDE, SIG(irish=True, smash=lambda t: 1.0 if t > wt(10, 4) else 0.0), d_throw),
    S(wt(11, 0) - 0.05, "signal", LIGHTC, SIG(irish=True, smash=SMASH11, flip=FLIP11, lit=lambda t: "g" if t > wt(11, 13) else "r"), d_fix),
    S(wt(12, 0) - 0.05, "signal", WIDE, SIG(irish=True, flip=1, lit="g"), d_statue),
    S(wt(13, 0) - 0.05, "signal", LIGHTC, SIG(), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY IS RED", "ALWAYS ON TOP?")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=29)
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
    sfx(wt(0, 11), "pop-medium-in", -10)
    sfx(wt(1, 10), "tone-ding-high", -14)
    sfx(wt(2, 3), "data-countup-short", -14)
    sfx(wt(3, 8), "shimmer-medium-bright", -12)
    sfx(wt(4, 0), "pop-small-in", -10)
    sfx(wt(4, 4), "pop-small-in", -10)
    sfx(wt(5, 7), "pop-medium-in", -10)
    sfx(wt(6, 7), "tone-ding-high", -14)
    sfx(wt(7, 6), "cinematic-slam-big", -18)
    sfx(wt(8, 3), "whoosh-fast-medium", -12)
    sfx(wt(10, 4), "cinematic-slam-big", -16)
    for k_ in (2, 6): sfx(wt(11, k_), "pop-medium-in", -10)
    sfx(wt(11, 14), "celebration-popper", -16)
    sfx(wt(12, 13), "shimmer-medium-bright", -12)
    sfx(wt(13, 7), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep12_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep12.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
