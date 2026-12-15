"""Wait, That's Why?! #9 – Super Glue was rejected twice (Harry Coover, 1942 / Eastman 910, 1958).   python3 ep09_superglue.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep09_lines import LINES
from voice import narrate

NAME = "BLT09_SuperGlue"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep09")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep09")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

HARRY = Guy(hair="side", hcol=(70, 50, 36), suit=(246, 246, 248), tie=(40, 70, 140), glasses=True, seed=91)
FRED = Guy(hair="curly", hcol=(40, 30, 26), suit=(238, 238, 234), tie=None, seed=93)
OWNER = Guy(hair="bald", hcol=(120, 110, 100), suit=(232, 232, 228), tie=(150, 50, 50), mustache=True, glasses=True, seed=95)
HOST = Guy(hair="side", hcol=(30, 26, 24), suit=(40, 44, 60), tie=(200, 60, 60), seed=97)
GLUE = (236, 246, 255)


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
LAB_H = (-0.6, -1.3)
GL_F = (0.9, -1.5)
GL_O = (0.2, -1.4)
GL_H = (-0.9, -1.4)
REFR = (([1.05, 1.42, -1.25], [1.55, 1.12, -2.45], 40), ([1.12, 1.38, -1.45], [1.55, 1.12, -2.45], 40))
LABW = (([0.0, 1.8, 4.6], [0.0, 1.3, -2.0], 50), ([0.0, 1.75, 4.1], [0.0, 1.3, -2.0], 50))
GLW = (([0.2, 1.8, 4.4], [0.2, 1.3, -2.0], 50), ([0.2, 1.75, 3.9], [0.2, 1.3, -2.0], 50))
TV = (([0.0, 2.0, 4.6], [0.0, 2.0, -1.2], 50), ([0.0, 2.05, 4.1], [0.0, 2.1, -1.2], 50))
STORE = (([0.0, 1.5, 3.4], [0.0, 1.3, -2.8], 50), ([0.0, 1.5, 2.9], [0.0, 1.3, -2.8], 50))
TV_H, TV_M = (-0.45, -1.2), (0.45, -1.2)


def chip_in(c, s, y, lt, size=56, delay=0.0):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, 540, y, size * u, bg=(30, 30, 40))


def stamp(c, s, x, y, lt, col=(220, 50, 50)):
    u = clamp(lt / 0.18)
    if u <= 0: return
    k = 1.8 - 0.8 * u
    c.save(); c.translate(x, y); c.rotate(-12); c.scale(k, k)
    w = len(s) * 46 + 60
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -60, w, 120), 14, 14), P(col, u, stroke=12))
    text(c, s, 0, 30, F_CAP, 84, col, u); c.restore()


def crosshair(c, x, y, r, a=1.0):
    c.drawCircle(x, y, r, P((20, 24, 30), 0.9 * a, stroke=14))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        c.drawLine(x + dx * r * 0.2, y + dy * r * 0.2, x + dx * r, y + dy * r, P((20, 24, 30), 0.9 * a, stroke=5))
    c.drawCircle(x, y, r * 1.02, P((180, 220, 255), 0.12 * a))


def beaker_stuck(c, j, lt):
    hx, hy = j["hand_r"]; s = j["s"]
    sh = math.sin(lt * 22) * 8 * s
    c.save(); c.translate(hx + sh, hy)
    c.drawRect(skia.Rect.MakeXYWH(-30 * s, -10 * s, 60 * s, 80 * s), P((220, 240, 255), 0.6))
    c.drawRect(skia.Rect.MakeXYWH(-30 * s, 30 * s, 60 * s, 40 * s), P((120, 200, 140), 0.8))
    c.drawRect(skia.Rect.MakeXYWH(-30 * s, -10 * s, 60 * s, 80 * s), P(INK, stroke=4))
    for k in range(3): c.drawLine(-20 * s + k * 20 * s, -10 * s, -24 * s + k * 22 * s, -40 * s - 10 * k * s, P(GLUE, 0.9, stroke=4))
    c.restore()


def bulb(c, x, y, r, lt):
    u = back(clamp(lt / 0.3))
    if u <= 0: return
    c.save(); c.translate(x, y); c.scale(u, u)
    c.drawCircle(0, 0, r * 2.2, P((255, 240, 150), 0.35, blur=20))
    c.drawCircle(0, 0, r, P((255, 236, 120))); c.drawCircle(0, 0, r, P(INK, stroke=5))
    c.drawRect(skia.Rect.MakeXYWH(-r * 0.45, r * 0.85, r * 0.9, r * 0.5), P((150, 150, 160))); c.restore()


def steam(c, j, lt):
    for k in (-1, 1):
        for i in range(3):
            u = (lt * 1.6 + i / 3) % 1
            x = j["head"][0] + k * j["R"] * (0.9 + 0.3 * u); y = j["head"][1] - j["R"] * (0.6 + 1.2 * u)
            c.drawCircle(x, y, j["R"] * (0.15 + 0.2 * u), P(WHITE, 0.7 * (1 - u)))


def crowbar(c, j, lt):
    hx, hy = j["hand_r"]; s = j["s"]
    a = -0.5 + 0.15 * math.sin(lt * 10)
    c.save(); c.translate(hx, hy); c.rotate(math.degrees(a))
    c.drawLine(0, 0, -260 * s, 0, P((60, 64, 72), stroke=16 * s)); c.drawLine(-260 * s, 0, -290 * s, -30 * s, P((60, 64, 72), stroke=16 * s))
    c.restore()


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    sx, sy, ppm = cam.project((1.6, 1.18, -2.38))
    c.drawCircle(sx, sy, ppm * 0.17 * (1 + 0.06 * math.sin(lt * 8)), P(YELLOW, 0.9, stroke=10))
    stamp(c, "FAILED x2", 540, 1180, t - wt(0, W_TWICE))


def d_1942(c, lt, d, t, cam):
    put(HARRY, c, cam, *LAB_H, t, expr="smile", arms=(20, 10, 60, 90), look=(0.4, 0))
    if t > wt(1, W_SIGHT) - 0.2:
        a = clamp((t - wt(1, W_SIGHT) + 0.2) / 0.3); crosshair(c, 540, 700, 170 * (0.8 + 0.2 * a), a)


def d_sticky(c, lt, d, t, cam):
    j = put(HARRY, c, cam, *LAB_H, t, expr="shock" if t > wt(2, W_EVERY) - 0.2 else "smile", arms=(20, 10, 110, 40), look=(0.6, -0.3), sweat=0.4)
    if t > wt(2, W_EVERY) - 0.4: beaker_stuck(c, j, lt)
    pop_text(c, "STICKS TO EVERYTHING", 540, 560, t - wt(2, W_EVERY), 68, YELLOW, 0.0, -0.04)


def d_rejected(c, lt, d, t, cam):
    put(HARRY, c, cam, *LAB_H, t, expr="sad", arms=(20, 10, 20, 10), look=(0, 0.3))
    stamp(c, "REJECTED", 540, 640, t - wt(3, W_REJ))


def d_later(c, lt, d, t, cam):
    put(HARRY, c, cam, *GL_H, t, expr="smile", arms=(20, 10, 40, 60), look=(0.6, 0))
    put(FRED, c, cam, *GL_F, t, expr="smile", arms=(20, 10, 60, 90), look=(-0.4, 0))
    chip_in(c, "9 YEARS LATER", 430, lt, 56)
    if t > wt(4, W_JET) - 0.1: chip_in(c, "JET COCKPITS", 520, t - wt(4, W_JET) + 0.1, 50)


def d_drop(c, lt, d, t, cam):
    sx, sy, ppm = cam.project((1.6, 1.2, -2.38))
    u = clamp((t - wt(5, W_DROP)) / 0.5)
    if 0 < u < 1: c.drawCircle(sx, lerp(sy - 400, sy - 20, u * u), 16, P(GLUE)); c.drawCircle(sx, lerp(sy - 400, sy - 20, u * u), 16, P(INK, stroke=3))
    chip_in(c, "$$$ INSTRUMENT", 430, t - wt(5, W_INSTR) + 0.1, 50)


def d_shut(c, lt, d, t, cam):
    j = put(FRED, c, cam, *GL_F, t, expr="shock", arms=(70, 40, 70, 40), look=(0.6, 0.3), sweat=0.6, lean=0.3)
    pop_text(c, "GLUED SHUT!", 540, 560, t - wt(6, W_SHUT), 96, (240, 90, 80), 0.0, -0.05)


def d_furious(c, lt, d, t, cam):
    j = put(OWNER, c, cam, *GL_O, t, expr="angry", talk=talk(lt, 0.8), arms=(120, 30, 20, 10), look=(0.3, 0), brow=-7)
    steam(c, j, lt)
    pop_text(c, "FURIOUS", 540, 560, t - wt(7, W_FUR), 110, (240, 90, 80), 0.0, -0.06)


def d_idea(c, lt, d, t, cam):
    j = put(HARRY, c, cam, *GL_H, t, expr="smug" if t > wt(8, W_GRAB) else "flat", arms=(20, 10, 120, 40), look=(0.2, -0.3))
    bulb(c, j["head"][0], j["head"][1] - j["R"] * 1.9, j["R"] * 0.38, t - wt(8, 3))
    for i, (w, s_) in enumerate(((W_HEAT, "NO HEAT"), (W_CLAMP, "NO CLAMPS"))):
        if t > wt(8, w) - 0.1: chip_in(c, s_, 1180 + i * 90, t - wt(8, w) + 0.1, 46)


def d_product(c, lt, d, t, cam):
    j = put(HARRY, c, cam, *GL_H, t, expr="grin", arms=(150, 20, 150, 20), look=(0, -0.3), hop=abs(math.sin(t * 9)) * 10)
    pop_text(c, "THAT'S THE PRODUCT", 540, 560, t - wt(9, W_PROD), 76, YELLOW, 0.0, -0.05)


def d_1958(c, lt, d, t, cam):
    chip_in(c, "1958", 760, lt, 64)


def d_tv(c, lt, d, t, cam):
    put(HARRY, c, cam, *TV_H, t, y=0.3, expr="smile", arms=(20, 10, 150, 20), look=(0.5, -0.4))
    put(HOST, c, cam, *TV_M, t, y=0.3, expr="smile", talk=talk(lt, 0.3), arms=(20, 10, 60, 90), look=(-0.5, 0))
    chip_in(c, "LIVE TV · 1959", 430, lt, 52)


def d_lift(c, lt, d, t, cam):
    k = LIFT(t); js = []
    for G_, P_, e, ar in ((HARRY, TV_H, "grin", (70, -30, 50, -20)), (HOST, TV_M, "shock", (50, -20, 70, -30))):
        js.append((G_, put(G_, c, cam, P_[0], P_[1], t, y=0.3 + k * 0.95, expr=e, arms=ar, look=(0, -0.5), bob=False)))
    hands = [j[h] for _, j in js for h in ("hand_l", "hand_r")]
    x0 = min(h[0] for h in hands) - 40; x1 = max(h[0] for h in hands) + 40; yb = sum(h[1] for h in hands) / 4
    xm = (x0 + x1) / 2; ht = min(j["head"][1] - j["R"] for _, j in js) + 20
    c.drawLine(xm, -10, xm, ht, P((150, 155, 165), stroke=5))
    c.drawLine(x0, yb, x1, yb, P(OUTL, stroke=26)); c.drawLine(x0, yb, x1, yb, P((201, 206, 214), stroke=18))
    for G_, j in js:
        for h in ("hand_l", "hand_r"):
            c.drawCircle(*j[h], 15 * j["s"], P(G_.skin)); c.drawCircle(*j[h], 15 * j["s"], P(OUTL, stroke=4.2 * j["s"]))
    pop_text(c, "ONE DROP!", 540, 520, t - wt(12, W_STAGE), 100, YELLOW, 0.0, -0.05)


def d_super(c, lt, d, t, cam):
    pop_text(c, "SUPER GLUE", 540, 600, t - wt(13, W_SUPER), 110, YELLOW, 0.0, -0.05)


def d_owner(c, lt, d, t, cam):
    put(OWNER, c, cam, *GL_O, t, expr="flat", arms=(20, 10, 60, 90), look=(0.6, 0.2), blink=False)


def d_still(c, lt, d, t, cam):
    j = put(OWNER, c, cam, *GL_O, t, expr="angry", arms=(20, 10, 70, 40), look=(0.6, 0.2), sweat=0.8, brow=-6)
    crowbar(c, j, lt)
    if t > wt(15, W_OPEN) - 0.1: pop_text(c, "STILL STUCK", 540, 560, t - wt(15, W_OPEN) + 0.1, 96, (240, 90, 80), 0.0, -0.05)


# ------------------------------------------------------------------ shots
W_TWICE, W_SIGHT, W_EVERY, W_REJ, W_JET, W_DROP, W_INSTR, W_SHUT, W_FUR, W_HEAT, W_CLAMP, W_GRAB, W_PROD, W_STAGE, W_SUPER, W_OPEN = 5, 9, 9, 3, 11, 4, 12, 1, 6, 5, 7, 10, 6, 12, 4, 5
LIFT = lambda t: clamp((t - wt(12, 7)) / 1.2)
GLS = lambda **kw: L(year="1951", refr=1, prism=0, **kw)
SHOTS = [
    S(0.0, "gluelab", REFR, GLS(), d_hook),
    S(wt(1, 0) - 0.05, "lab", close(*LAB_H, dist=3.4, side=0.3), L(year="1942", mag=False, cup=False), d_1942),
    S(wt(2, 0) - 0.05, "lab", close(*LAB_H, dist=2.8, side=-0.3), L(year="1942", mag=False, cup=False), d_sticky),
    S(wt(3, 0) - 0.05, "lab", close(*LAB_H, dist=3.0, side=0.2), L(year="1942", mag=False, cup=False), d_rejected),
    S(wt(4, 0) - 0.05, "gluelab", GLW, L(year="1951", refr=1, prism=0.5), d_later),
    S(wt(5, 0) - 0.05, "gluelab", REFR, L(year="1951", refr=1, prism=lambda t: 0.5 * (1 - clamp((t - wt(5, W_DROP) - 0.5) / 0.4))), d_drop),
    S(wt(6, 0) - 0.05, "gluelab", close(*GL_F, dist=3.0, side=0.3), GLS(), d_shut),
    S(wt(7, 0) - 0.05, "gluelab", close(*GL_O, dist=2.8, side=-0.3), GLS(), d_furious),
    S(wt(8, 0) - 0.05, "gluelab", close(*GL_H, dist=3.0, side=0.3), GLS(), d_idea),
    S(wt(9, 0) - 0.05, "gluelab", close(*GL_H, dist=3.4, side=-0.2), GLS(), d_product),
    S(wt(10, 0) - 0.05, "store", STORE, L(label="EASTMAN 910", stock=0, color=0, cans=lambda t: clamp((t - wt(10, 0)) / 1.0)), d_1958),
    S(wt(11, 0) - 0.05, "tvstudio", TV, L(lift=0, drop=lambda t: 1 if t > wt(11, 9) else 0), d_tv),
    S(wt(12, 0) - 0.05, "tvstudio", TV, L(lift=3.0, drop=1), d_lift),
    S(wt(13, 0) - 0.05, "store", STORE, L(label="SUPER GLUE", stock=0, color=1, cans=1), d_super),
    S(wt(14, 0) - 0.05, "gluelab", close(*GL_O, dist=3.4, side=0.3), GLS(), d_owner),
    S(wt(15, 0) - 0.05, "gluelab", close(*GL_O, dist=2.7, side=-0.2, h=1.35), GLS(), d_still),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("THIS GLUE", "FAILED TWICE")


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
    sfx(0.0, "boom-hit-medium", -9)
    for s in SHOTS[1:]: sfx(s.t0 - 0.1, "whoosh-fast-medium", -26)
    sfx(wt(0, W_TWICE), "cinematic-slam-big", -18)
    sfx(wt(2, W_EVERY), "pop-medium-in", -10)
    sfx(wt(3, W_REJ), "cinematic-slam-big", -16)
    sfx(wt(5, W_DROP) + 0.45, "pop-small-in", -10)
    sfx(wt(6, W_SHUT), "data-decrease-short", -10)
    sfx(wt(7, W_FUR), "cinematic-slam-big", -20)
    sfx(wt(8, 3), "tone-ding-high", -14)
    sfx(wt(9, W_PROD), "celebration-popper", -14)
    sfx(wt(10, 0), "data-countup-short", -16)
    sfx(wt(12, 7), "riser-2s-soft", -14) if False else None
    sfx(wt(12, W_STAGE), "celebration-popper", -12)
    sfx(wt(13, W_SUPER), "shimmer-medium-bright", -14)
    sfx(wt(15, W_OPEN), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep09_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep09.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
