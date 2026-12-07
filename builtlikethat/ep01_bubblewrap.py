"""Built Like That #1 – Bubble wrap was supposed to be wallpaper.  (3D sets + 2D characters)
python3 ep01_bubblewrap.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep01_lines import LINES
from voice import narrate

NAME = "BLT01_BubbleWrap"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep01")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep01")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

AL = Guy(hair="side", hcol=(86, 56, 38), suit=(70, 100, 168), tie=(228, 84, 62), seed=1)
MARC = Guy(hair="curly", hcol=(48, 38, 34), suit=(128, 124, 120), tie=(70, 132, 214), glasses=True, seed=3)
LADY = Guy(hair="long", hcol=(176, 96, 52), suit=(226, 112, 150), dress=True, collar=False, seed=5)
BOSS = Guy(hair="bald", hcol=(128, 116, 106), suit=(42, 46, 60), mustache=True, tie=(40, 92, 176), seed=7)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, **kw):
    sx, sy, s = place(cam, x, z)
    j = G.draw(c, sx, sy, s, t, **kw); j["s"] = s
    return j


def held_sheet(c, jA, jM, inflate=1.0, pop=None):
    a, b = jA["hand_r"], jM["hand_l"]; s = (jA["s"] + jM["s"]) / 2
    top = min(a[1], b[1]) - 20 * s
    bubbles(c, (a[0] - 66 * s, top, b[0] - a[0] + 132 * s, 350 * s), r=22 * s, inflate=inflate, pop=pop)
    for hp, j in ((a, jA), (b, jM)):
        c.drawCircle(*hp, 15 * j["s"], P(SKIN)); c.drawCircle(*hp, 15 * j["s"], P(OUTL, stroke=4.2 * j["s"]))


# ------------------------------------------------------------------ shots
HOOK_CAMS = (C([0, 1.45, 3.6], [0, 1.25, -1], 50), C([0, 1.42, 3.15], [0, 1.25, -1], 50))


def d_hook(c, lt, d, t, cam):
    jA = put(AL, c, cam, -0.78, -0.5, t, expr="grin", arms=(18, 10, 100, -12), look=(0.6, 0))
    jM = put(MARC, c, cam, 0.78, -0.5, t, expr="smile", arms=(100, -12, 18, 10), look=(-0.6, 0))
    held_sheet(c, jA, jM, inflate=0.85 + 0.15 * seg(lt, 1.0, 2.2))


def d_wallpaper(c, lt, d, t, cam):
    put(AL, c, cam, 0.55, -0.3, t, expr="grin", talk=talk(lt, 0.5), arms=(20, 10, 110, -20), look=(0.3, -0.3))
    if lt > 0.5: sparkle(c, 860, 520, 40 * back(clamp((lt - 0.5) / 0.3)))


def d_1957(c, lt, d, t, cam):
    put(MARC, c, cam, -1.5, -2.4, t, expr="smile", arms=(14, 10, 40, 60), look=(0.8, -0.6))
    put(AL, c, cam, -2.2, -2.2, t, expr="smile", arms=(14, 10, 14, 10), look=(0.8, -0.6))


def d_names(c, lt, d, t, cam):
    jA = put(AL, c, cam, -0.6, -1.2, t, expr="grin", arms=(16, 10, 30, 60), look=(0.5, 0))
    jM = put(MARC, c, cam, 0.6, -1.25, t, expr="smile", talk=talk(lt, 0.4) if t > wt(2, 5) else 0, arms=(30, 60, 16, 10), look=(-0.5, 0))
    u1 = back(clamp((t - wt(2, 0)) / 0.25)); u2 = back(clamp((t - wt(2, 3)) / 0.25))
    if u1 > 0: chip(c, "Al Fielding", jA["head"][0], jA["head"][1] - jA["R"] - 50, 46 * u1, bg=(30, 30, 40))
    if u2 > 0: chip(c, "Marc Chavannes", jM["head"][0], jM["head"][1] - jM["R"] - 50, 46 * u2, bg=(30, 30, 40))


def st_seal(lt, d, t):
    return dict(down=round(seg(lt, 0.15, 1.0), 4), sweep=round(clamp((t - wt(3, 7) + 0.2) / 1.5), 4))


def d_customers(c, lt, d, t, cam):
    put(LADY, c, cam, 0.9, -1.95, t, expr="smile", arms=(20, 10, 40, 40), look=(-0.6, 0)) if lt > 0.35 else None
    jA = put(AL, c, cam, -0.35, 0.45, t, expr="grin", talk=talk(lt, 0.6), arms=(20, 10, 60, 30), look=(0.6, -0.1))
    s = jA["s"]; h = jA["hand_r"]
    roll(c, h[0] + 30 * s, h[1] + 120 * s, 52 * s, 240 * s)


CLOSE_T = None


def st_nobody(lt, d, t):
    return dict(door=round(1 - seg(lt, d - 0.62, d - 0.4), 4))


def d_nobody(c, lt, d, t, cam):
    if lt < d - 0.62:
        shake = math.sin(lt * 14) * 0.6
        put(LADY, c, cam, 0.9, -1.95, t, expr="frown" if lt < 0.6 else "angry", arms=(40, 100, 40, 100), look=(shake, 0), tilt=shake * 6)
    else:
        icon_x(c, 540, 760, 120 * back(clamp((lt - (d - 0.45)) / 0.25)))


def d_greenhouse(c, lt, d, t, cam):
    put(MARC, c, cam, -0.45, -0.3, t, expr="grin", talk=talk(lt, 0.5), arms=(20, 10, 110, -20), look=(0.5, -0.3))


def d_flop(c, lt, d, t, cam):
    put(MARC, c, cam, -0.35, -0.6, t, expr="sad", arms=(20, 10, 150, 20) if lt > 0.3 else (20, 10, 20, 10), look=(0.4, 0.6))
    if lt > 0.4: icon_x(c, 820, 640, 90 * back(clamp((lt - 0.4) / 0.25)))


def d_failures(c, lt, d, t, cam):
    put(AL, c, cam, -0.42, -0.3, t, expr="tired", arms=(10, 10, 10, 10), sit=True, look=(0, 0.6), bob=False)
    put(MARC, c, cam, 0.42, -0.3, t, expr="sad", arms=(10, 10, 10, 10), sit=True, look=(0, 0.6), bob=False)


def d_ibm(c, lt, d, t, cam):
    put(BOSS, c, cam, 0.85, -0.6, t, expr="worried", sweat=1.0, arms=(10, 10, 150, 40), look=(-0.6, -0.3))


def d_computer(c, lt, d, t, cam):
    put(BOSS, c, cam, 0.95, -1.4, t, expr="worried", arms=(40, 90, 40, 90), look=(-0.8, -0.3), sweat=0.8)


TRUCK_X = (-5.5, 0.8)


def st_truck(lt, d, t):
    return dict(x=round(lerp(*TRUCK_X, clamp(lt / d)), 4), bounce=1)


def d_truck(c, lt, d, t, cam):
    if lt > 0.3:
        x = lerp(*TRUCK_X, clamp(lt / d))
        sx, sy, _ = cam.project((x - 0.5, 2.3, -0.6))
        text(c, "BUMP!", sx, sy - 20 * math.sin(lt * 12), F_CAP, 76, YELLOW, clamp((lt - 0.3) / 0.2), stroke=12)


def d_wrap(c, lt, d, t, cam):
    put(AL, c, cam, -0.85, -0.55, t, expr="grin", arms=(20, 10, 70 + 20 * math.sin(lt * 6), 30), look=(0.7, -0.2))
    put(MARC, c, cam, 0.85, -0.55, t, expr="smile", arms=(70 + 20 * math.cos(lt * 6), 30, 20, 10), look=(-0.7, -0.2))


def d_arrived(c, lt, d, t, cam):
    sx, sy, ppm = cam.project((0, 1.0, -1.2))
    for i in range(6):
        a = lt * 3 + i * 1.3
        sparkle(c, sx + ((i * 97) % 340 - 170) * ppm / 330, sy + ((i * 131) % 500 - 260) * ppm / 330, 26 + 14 * math.sin(a), 0.9)
    put(BOSS, c, cam, 0.75, -0.2, t, expr="grin", arms=(150, 20, 150, 20), look=(-0.6, -0.2))
    tk = wt(12, 4)
    if t > tk: icon_check(c, 540, 620, 110 * back(clamp((t - tk) / 0.25)))


def d_company(c, lt, d, t, cam):
    put(AL, c, cam, -0.75, 1.3, t, expr="grin", arms=(150, 20, 20, 10), look=(0.3, -0.4))
    put(MARC, c, cam, 0.75, 1.3, t, expr="grin", arms=(20, 10, 150, 20), look=(-0.3, -0.4))


def d_pop(c, lt, d, t, cam):
    tp = wt(15, 7)
    jA = put(AL, c, cam, -0.78, -0.5, t, expr="happy_closed" if t > tp else "smile", arms=(18, 10, 100, -12), look=(0.6, 0.3))
    jM = put(MARC, c, cam, 0.78, -0.5, t, expr="grin", arms=(100, -12, 18, 10), look=(-0.6, 0.3))
    held_sheet(c, jA, jM, pop=lambda x, y: t > tp + (x - 200) / 2200)
    if t > tp:
        for i in range(4):
            u = clamp((t - tp - i * 0.08) / 0.35)
            if 0 < u < 1: text(c, "POP!", 360 + i * 120, 1150 - i * 50 - 60 * u, F_CAP, 64, YELLOW, 1 - u, stroke=10)


def S(t0, set_, a, b, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*a), C(*b)), state, draw, move)


GARAGE = lambda **kw: (lambda lt, d, t: dict(rolls=0, **kw))
SHOTS = [
    Shot3D(0.0, "garage", HOOK_CAMS, GARAGE(), d_hook),
    S(wt(0, 8) - 0.05, "livingroom", ([0.35, 1.4, 3.3], [0.2, 1.3, -2], 48), ([0.15, 1.4, 2.95], [0.2, 1.3, -2], 48), None, d_wallpaper),
    S(wt(1, 0) - 0.05, "garage", ([-0.6, 1.5, 2.8], [-0.4, 1.5, -3.5], 48), ([-0.15, 1.6, 0.0], [-0.1, 1.6, -3.5], 36), GARAGE(), d_1957),
    S(wt(2, 0) - 0.05, "garage", ([0, 1.5, 2.5], [0, 1.3, -1.5], 48), ([0, 1.5, 2.2], [0, 1.3, -1.5], 48), GARAGE(), d_names),
    S(wt(3, 0) - 0.05, "seal", ([0, 2.7, 2.3], [0, 0, -0.15], 46), ([0.25, 2.15, 1.75], [0.1, 0, -0.1], 46), st_seal),
    S(wt(4, 0) - 0.05, "doorstep", ([0.25, 1.5, 4.8], [0.5, 1.3, -2], 46), ([0.4, 1.5, 4.3], [0.5, 1.3, -2], 46), lambda lt, d, t: dict(door=round(seg(lt, 0.05, 0.5), 4)), d_customers),
    S(wt(5, 0) - 0.05, "doorstep", ([0.9, 1.55, 1.5], [0.9, 1.4, -2], 46), ([0.9, 1.55, 1.15], [0.9, 1.4, -2], 46), st_nobody, d_nobody),
    S(wt(6, 0) - 0.05, "greenhouse", ([0.2, 1.45, 3.0], [0, 1.15, -2], 48), ([0.1, 1.45, 2.6], [0, 1.15, -2], 48), lambda lt, d, t: dict(droop=0), d_greenhouse),
    S(wt(7, 0) - 0.05, "greenhouse", ([0.4, 1.4, 2.2], [0.1, 1.05, -2.2], 46), ([0.35, 1.35, 1.9], [0.1, 1.05, -2.2], 46), lambda lt, d, t: dict(droop=round(seg(lt, 0, 0.7), 4)), d_flop),
    S(wt(8, 0) - 0.05, "garage", ([0, 1.3, 2.7], [0, 0.9, -1.5], 46), ([0, 1.6, 4.3], [0, 1.0, -1.5], 50), GARAGE(rolls=18, bench=[0, 0, -0.75]) if False else (lambda lt, d, t: dict(rolls=18, bench=[0, 0, -0.75])), d_failures),
    S(wt(9, 0) - 0.05, "computer_room", ([0, 1.5, 3.8], [0, 1.2, -2], 48), ([0.2, 1.5, 3.3], [0, 1.2, -2], 48), lambda lt, d, t: dict(cabs=3, hero=False), d_ibm),
    S(wt(10, 0) - 0.05, "computer_room", ([-0.9, 1.6, 1.7], [0, 1.1, -1.2], 46), ([-0.6, 1.5, 1.1], [0, 1.1, -1.2], 46), lambda lt, d, t: dict(cabs=3, hero=True), d_computer),
    S(wt(10, 6) - 0.05, "road", ([-4.4, 1.7, 8.8], [-5.2, 1.1, -0.6], 44), ([1.9, 1.7, 8.8], [1.1, 1.1, -0.6], 44), st_truck, d_truck, move="linear"),
    S(wt(11, 0) - 0.05, "computer_room", ([0, 1.5, 3.6], [0, 1.0, -1.2], 48), ([0, 1.5, 3.25], [0, 1.0, -1.2], 48), lambda lt, d, t: dict(cabs=3, hero=True, wrap=round(seg(lt, 0.15, d - 0.1), 4)), d_wrap),
    S(wt(12, 0) - 0.05, "computer_room", ([0.35, 1.45, 3.3], [0.2, 1.1, -1.2], 46), ([0.25, 1.45, 2.9], [0.2, 1.1, -1.2], 46), lambda lt, d, t: dict(cabs=3, hero=True, crate=round(seg(lt, 0.0, 0.45), 4)), d_arrived),
    S(wt(13, 0) - 0.05, "factory", ([0, 1.8, 6.8], [0, 3.0, -4], 52), ([0, 1.8, 5.8], [0, 3.0, -4], 52),
      lambda lt, d, t: dict(rolls=int(lerp(8, 30, seg(lt, 0, d))), sign=round(back(clamp((t - wt(13, 3)) / 0.35)), 4)), d_company),
    S(wt(14, 0) - 0.05, "globe", ([0, 0.3, 8.2], [0, 0, 0], 40), ([0, 0.1, 6.6], [0, 0, 0], 40)),
    Shot3D(wt(15, 0) - 0.05, "garage", (HOOK_CAMS[1], HOOK_CAMS[0]), GARAGE(), d_pop),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOK = ("IT WAS SUPPOSED", "TO BE WALLPAPER")


def overlay(c, t):
    a = 1 - seg(t, 3.0, 3.4)
    if a > 0:
        u = back(clamp(t / 0.3))
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOK[0], 0, 0, F_CAP, 70, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOK[1], 0, 84, F_CAP, 70, YELLOW, a, stroke=14, scol=(10, 10, 14))
        c.restore()
    if t > TOTAL - 2.6:
        a2 = seg(t, TOTAL - 2.6, TOTAL - 2.3)
        u2 = back(clamp((t - (TOTAL - 2.6)) / 0.3))
        c.save(); c.translate(540, 300); c.scale(u2, u2)
        text(c, "Follow for the next", 0, 0, F_CAP, 54, WHITE, a2, stroke=11, scol=(10, 10, 14))
        text(c, "WAIT, THAT'S WHY?!", 0, 76, F_CAP, 70, YELLOW, a2, stroke=13, scol=(10, 10, 14))
        c.restore()


FRAME = build_frame3d(SHOTS, CHUNKS, TOTAL, FRAMES, overlay)


# ------------------------------------------------------------------ sound
def soundtrack(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    sys.path.insert(0, os.path.join(HERE, "..", "kanaele", "data"))
    SR = 48000; n = int((TOTAL + 0.5) * SR)
    mix = np.zeros((n, 2))
    v, sr = sf.read(V["wav"], dtype="float32")
    v = resample_poly(v, 320, 147).astype(np.float32) if sr == 22050 else v
    v = v[: n]; mix[: len(v), 0] += v * 0.95; mix[: len(v), 1] += v * 0.95
    import music
    bed = music.render("lofi", 92, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=3)
    if music.SR != SR: bed = resample_poly(bed, SR, music.SR, axis=0)
    bed = bed[:n] / max(1e-6, np.abs(bed).max())
    mix[: len(bed)] += bed * 10 ** (-23 / 20)
    sfxd = os.path.join(HERE, "..", "kanaele", "data", "assets", "sfx")
    def sfx(t, name, db):
        x, s2 = sf.read(f"{sfxd}/{name}.flac", dtype="float32")
        if x.ndim == 1: x = np.stack([x, x], 1)
        if s2 != SR: x = resample_poly(x, SR, s2, axis=0)
        i = int(t * SR); x = x[: n - i]
        mix[i:i + len(x)] += x * 10 ** (db / 20)
    sfx(0.0, "boom-hit-medium", -10)
    for s in SHOTS[1:]: sfx(max(0, s.t0 - 0.12), "whoosh-fast-medium", -24)
    sfx(wt(2, 0), "pop-small-in", -14); sfx(wt(2, 3), "pop-small-in", -14)
    sfx(wt(3, 7), "riser-1s-soft", -20)
    sfx(wt(5, 5) + 0.2, "cinematic-slam-big", -18)
    sfx(wt(7, 1), "data-decrease-short", -14)
    sfx(wt(12, 4), "tone-ding-high", -12); sfx(wt(12, 4), "shimmer-medium-bright", -18)
    sfx(wt(13, 3), "celebration-popper", -16)
    tp = wt(15, 7)
    for i in range(6): sfx(tp + i * 0.07, "pop-small-in", -10)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [s.t0 + 0.6 for s in sorted(SHOTS, key=lambda s: s.t0)]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep01_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg")
        print("sheet ok", TOTAL)
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep01.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
