"""Wait, That's Why?! #18 – Why crackers have holes (docking: steam vents).   python3 ep18_crackers.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep18_lines import LINES
from voice import narrate

NAME = "BLT18_Crackers"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep18")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep18")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

# no characters in this episode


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
PLATE = (-2.6, 0.99, -0.85)
CRK = (0.0, 1.05, -0.95)
PLATEC = (([-2.5, 1.7, -0.35], [-2.6, 0.99, -0.85], 40), ([-2.56, 1.6, -0.42], [-2.6, 0.99, -0.85], 40))
OVENW = (([0.0, 1.5, 1.0], [0.0, 1.15, -0.9], 45), ([0.0, 1.45, 0.75], [0.0, 1.12, -0.9], 45))
OVENC = (([0.15, 1.55, 0.25], [0.0, 1.05, -0.95], 42), ([0.08, 1.5, 0.1], [0.0, 1.05, -0.95], 42))
OVENL = (([-0.25, 1.3, 0.05], [0.0, 1.07, -0.95], 42), ([0.25, 1.3, 0.05], [0.0, 1.07, -0.95], 42))
BELT = (([3.0, 1.55, 0.35], [3.3, 1.0, -0.8], 42), ([3.15, 1.5, 0.2], [3.3, 1.0, -0.8], 42))
DOCKC = (([3.45, 1.35, -0.05], [3.25, 1.03, -0.8], 40), ([3.4, 1.32, -0.15], [3.25, 1.03, -0.8], 40))
BOWLC = (([-1.85, 1.55, -0.4], [-1.95, 1.02, -0.95], 40), ([-1.9, 1.5, -0.46], [-1.95, 1.02, -0.95], 40))


def roll(t): return 0.22 * t


def d_hook(c, lt, d, t, cam):
    ring(c, cam, PLATE, lt + 0.3, 0.2, YELLOW)
    if t > wt(0, 7) - 0.05: pop_text(c, "NOT DECORATION", 540, 1220, t - wt(0, 7) + 0.05, 100, YELLOW, 0.0, -0.05)


def d_pillow(c, lt, d, t, cam):
    chip_in(c, "NO HOLES", 560, lt, 58, bg=(170, 60, 50))
    if t > wt(1, 9) - 0.05: pop_text(c, "PILLOW!", 540, 1220, t - wt(1, 9) + 0.05, 140, (255, 110, 90), 0.0, -0.05)


def d_dough(c, lt, d, t, cam):
    for i, (w, s_) in enumerate(((7, "FLOUR"), (8, "WATER"), (12, "A LITTLE FAT"))):
        if t > wt(2, w) - 0.1: chip_in(c, s_, 560 + i * 90, t - wt(2, w) + 0.1, 56)
    if t > wt(2, 4) - 0.05: pop_text(c, "THIN SHEET", 540, 1220, t - wt(2, 4) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_steam(c, lt, d, t, cam):
    if t > wt(3, 2) - 0.1: chip_in(c, "HOT OVEN", 560, t - wt(3, 2) + 0.1, 56, bg=(190, 80, 30))
    if t > wt(3, 5) - 0.1: chip_in(c, "WATER → STEAM", 650, t - wt(3, 5) + 0.1, 56)
    if t > wt(3, 9) - 0.05: pop_text(c, "STEAM!", 540, 1220, t - wt(3, 9) + 0.05, 130, WHITE, 0.0, -0.05)


def d_bubbles(c, lt, d, t, cam):
    if t > wt(4, 2) - 0.1: chip_in(c, "NEEDS SPACE", 560, t - wt(4, 2) + 0.1, 56)
    if t > wt(4, 6) - 0.1:
        sx, sy, ppm = cam.project(CRK)
        for k in range(3):
            u = ((t * 1.4 + k / 3) % 1)
            y = sy - 40 - 140 * u
            c.drawLine(sx - 120 + k * 120, y + 50, sx - 120 + k * 120, y, P((255, 110, 90), 1 - u, stroke=10))
            pth = skia.Path(); pth.moveTo(sx - 150 + k * 120, y + 10); pth.lineTo(sx - 120 + k * 120, y - 25); pth.lineTo(sx - 90 + k * 120, y + 10); pth.close()
            c.drawPath(pth, P((255, 110, 90), 1 - u))
    if t > wt(4, 12) - 0.05: pop_text(c, "BIG BUBBLES", 540, 1220, t - wt(4, 12) + 0.05, 110, (255, 110, 90), 0.0, -0.05)


def d_bad(c, lt, d, t, cam):
    for i, (w, s_) in enumerate(((5, "LUMPY"), (6, "HOLLOW"), (8, "BURNT"))):
        if t > wt(5, w) - 0.1: chip_in(c, s_, 560 + i * 90, t - wt(5, w) + 0.1, 60, bg=(170, 60, 50))
    if t > wt(5, 11) - 0.05: pop_text(c, "YUCK", 540, 1220, t - wt(5, 11) + 0.05, 130, (255, 110, 90), 0.0, -0.05)


def d_docker(c, lt, d, t, cam):
    if t > wt(6, 1) - 0.1: chip_in(c, "BEFORE BAKING", 560, t - wt(6, 1) + 0.1, 56)
    if t > wt(6, 7) - 0.05: pop_text(c, "DOCKER", 540, 1220, t - wt(6, 7) + 0.05, 130, YELLOW, 0.0, -0.05)


def d_pins(c, lt, d, t, cam):
    arrow_lbl(c, cam, (3.3, 1.1, -0.7), "PINS", lt, YELLOW, side=-1, size=56)
    if t > wt(6, 12) - 0.1: chip_in(c, "HOLES PUNCHED", 560, t - wt(6, 12) + 0.1, 56, bg=(40, 110, 60))


def d_vent(c, lt, d, t, cam):
    if t > wt(7, 5) - 0.1: chip_in(c, "TINY CHIMNEY", 560, t - wt(7, 5) + 0.1, 56)
    if t > wt(7, 9) - 0.05: pop_text(c, "STEAM ESCAPES", 540, 1220, t - wt(7, 9) + 0.05, 104, WHITE, 0.0, -0.05)


def d_good(c, lt, d, t, cam):
    for i, (w, s_) in enumerate(((3, "FLAT"), (5, "EVEN"), (9, "CRISPY"))):
        if t > wt(8, w) - 0.1: chip_in(c, s_, 560 + i * 90, t - wt(8, w) + 0.1, 60, bg=(40, 110, 60))
    if t > wt(8, 9) - 0.05: pop_text(c, "PERFECT", 540, 1220, t - wt(8, 9) + 0.05, 130, (140, 255, 170), 0.0, -0.05)


def d_oyster(c, lt, d, t, cam):
    if t > wt(9, 2) - 0.1: chip_in(c, "OYSTER CRACKERS", 560, t - wt(9, 2) + 0.1, 56)
    if t > wt(9, 5) - 0.1: chip_in(c, "NO HOLES", 650, t - wt(9, 5) + 0.1, 56, bg=(170, 60, 50))
    if t > wt(9, 11) - 0.05: pop_text(c, "PUFFED UP", 540, 1220, t - wt(9, 11) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_end(c, lt, d, t, cam):
    ring(c, cam, PLATE, lt, 0.2, YELLOW)
    if t > wt(10, 11) - 0.05: pop_text(c, "STEAM VENTS", 540, 1220, t - wt(10, 11) + 0.05, 120, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
SHOTS = [
    S(0.0, "bakery", PLATEC, L(roll=roll), d_hook),
    S(wt(1, 0) - 0.05, "bakery", OVENC, L(heat=1.0, puff=lambda t: seg(t, wt(1, 3), wt(1, 9) + 0.3), burn=0, roll=roll), d_pillow),
    S(wt(2, 0) - 0.05, "bakery", BELT, L(roll=roll), d_dough),
    S(wt(3, 0) - 0.05, "bakery", OVENW, L(heat=lambda t: seg(t, wt(3, 0), wt(3, 4)), puff=lambda t: 0.15 * seg(t, wt(3, 7), wt(3, 9) + 0.3), roll=roll,
                                         vent=0), d_steam),
    S(wt(4, 0) - 0.05, "bakery", OVENL, L(heat=1.0, puff=lambda t: lerp(0.15, 1.0, seg(t, wt(4, 6), wt(4, 12) + 0.3)), roll=roll), d_bubbles),
    S(wt(5, 0) - 0.05, "bakery", OVENC, L(heat=0.7, puff=1.0, burn=lambda t: 1.0 if t > wt(5, 8) else 0.0, roll=roll), d_bad),
    S(wt(6, 0) - 0.05, "bakery", BELT, L(roll=roll), d_docker),
    S(wt(6, 8) - 0.05, "bakery", DOCKC, L(roll=roll), d_pins),
    S(wt(7, 0) - 0.05, "bakery", OVENL, L(heat=1.0, holes=True, puff=lambda t: 1.0, vent=lambda t: seg(t, wt(7, 7), wt(7, 9)), roll=roll), d_vent),
    S(wt(8, 0) - 0.05, "bakery", OVENC, L(heat=lambda t: 1 - seg(t, wt(8, 6), wt(8, 9)), holes=True, puff=1.0, vent=lambda t: 1 - seg(t, wt(8, 4), wt(8, 9)), roll=roll), d_good),
    S(wt(9, 0) - 0.05, "bakery", BOWLC, L(roll=roll), d_oyster),
    S(wt(10, 0) - 0.05, "bakery", PLATEC, L(roll=roll), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY THE", "HOLES?")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=53)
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
    sfx(wt(0, 7), "pop-medium-in", -10)
    sfx(wt(1, 5), "riser-2s-soft", -16)
    sfx(wt(1, 9), "cinematic-slam-big", -14)
    sfx(wt(2, 4), "pop-small-in", -12)
    sfx(wt(3, 9), "shimmer-medium-bright", -14)
    sfx(wt(4, 12), "boom-hit-medium", -12)
    sfx(wt(5, 11), "pop-medium-in", -12)
    sfx(wt(6, 7), "cinematic-slam-big", -16)
    sfx(wt(7, 9), "shimmer-medium-bright", -12)
    sfx(wt(8, 9), "tone-ding-high", -12)
    sfx(wt(9, 11), "pop-medium-in", -12)
    sfx(wt(10, 11), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        if len(sys.argv) > 2: ts = [float(x) for x in sys.argv[2:]]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep18_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep18.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
