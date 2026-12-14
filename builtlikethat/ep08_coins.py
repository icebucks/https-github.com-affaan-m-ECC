"""Wait, That's Why?! #8 – why coins have ridges (clipping, Newton at the Royal Mint 1696).   python3 ep08_coins.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep08_lines import LINES
from voice import narrate

NAME = "BLT08_CoinRidges"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep08")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep08")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

JACK = Guy(hair="cap", hcol=(60, 70, 60), suit=(70, 96, 70), tie=None, mustache=True, seed=81)
NEWTON = Guy(hair="long", hcol=(236, 234, 226), suit=(130, 40, 54), tie=None, seed=83)
BAKER = Guy(hair="bald", hcol=(120, 110, 100), suit=(244, 240, 232), tie=None, mustache=True, seed=85)
SILVER = (214, 220, 228)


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
C0 = (0.0, 1.15, 0.0)
EDGE = (([0.5, 1.45, 3.6], [0.2, 1.2, 0.0], 40), ([0.45, 1.4, 3.1], [0.2, 1.2, 0.0], 40))
FULL = (([0.0, 1.2, 5.4], [0.0, 1.15, 0.0], 40), ([0.0, 1.2, 4.9], [0.0, 1.15, 0.0], 40))
RIM = (([1.0, 1.3, 2.6], [0.75, 1.15, 0.0], 40), ([0.95, 1.28, 2.3], [0.75, 1.15, 0.0], 40))
PAIR = (([0.0, 1.2, 12.2], [0.0, 1.05, 0.0], 40), ([0.0, 1.2, 11.6], [0.0, 1.05, 0.0], 40))
STREET = (([0.2, 1.9, 6.2], [0.0, 1.5, -2.5], 50), ([0.2, 1.85, 5.6], [0.0, 1.5, -2.5], 50))
JACK_P = (-0.3, -0.9)
BAKER_P = (-1.6, -1.1)
NEWT_P = (0.9, -1.2)
KIT_J = (0.0, -1.6)


def COIN(**kw):
    def f(lt, d, t):
        s = dict(t=t, face="old", ridges=0); s.update({k: (v(t) if callable(v) else v) for k, v in kw.items()}); return s
    return f


def ramp(t0, t1, a=0.0, b=1.0): return lambda t: lerp(a, b, clamp((t - t0) / (t1 - t0)))


def chip_in(c, s, y, lt, size=56, delay=0.0):
    u = back(clamp((lt - delay) / 0.25))
    if u > 0: chip(c, s, 540, y, size * u, bg=(30, 30, 40))


def knife(c, x, y, s=1.0, ang=-0.5):
    c.save(); c.translate(x, y); c.rotate(math.degrees(ang))
    c.drawPath(poly([(0, 0), (220 * s, -22 * s), (230 * s, 0), (220 * s, 14 * s)]), P((205, 212, 222)))
    c.drawPath(poly([(0, 0), (220 * s, -22 * s), (230 * s, 0), (220 * s, 14 * s)]), P(INK, stroke=4))
    rrect(c, 226 * s, -16 * s, 150 * s, 32 * s, 12 * s, (120, 76, 44))
    c.restore()


def silver_pile(c, x, y, r, lt):
    for k in range(9):
        a = k * 0.7; rr = r * (0.3 + 0.08 * k)
        c.drawOval(skia.Rect.MakeXYWH(x - rr + math.sin(a) * r * 0.3, y - rr * 0.35 - k * r * 0.06, rr * 2, rr * 0.7), P(shade(SILVER, 0.8 + 0.04 * (k % 3))))
    for k in range(3): sparkle(c, x + math.cos(lt * 2 + k * 2) * r * 0.7, y - r * 0.5 + math.sin(lt * 3 + k) * r * 0.3, 22, 0.9, WHITE)


def apple(c, x, y, r):
    c.drawCircle(x, y, r, P((214, 52, 48))); c.drawCircle(x - r * 0.35, y - r * 0.35, r * 0.25, P((255, 140, 130), 0.8))
    c.drawLine(x, y - r, x + r * 0.15, y - r * 1.45, P((90, 60, 30), stroke=r * 0.16))
    c.drawOval(skia.Rect.MakeXYWH(x + r * 0.15, y - r * 1.45, r * 0.6, r * 0.3), P((80, 160, 70)))


def finger(c, x, y, r):
    c.drawLine(x + r * 3, y + r * 6, x, y, P(shade(SKIN, 0.88), stroke=r * 1.9))
    c.drawLine(x + r * 3, y + r * 6, x, y, P(SKIN, stroke=r * 1.6))
    c.drawOval(skia.Rect.MakeXYWH(x - r * 0.4, y - r * 0.5, r * 0.7, r * 0.6), P((255, 236, 226)))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam): pass


def d_count(c, lt, d, t, cam):
    n = int(119 * clamp(lt / 1.4))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, f"{n} RIDGES", 540, 760, 64 * u, bg=(30, 30, 40))
    pop_text(c, "CROOKS!", 540, 600, t - wt(1, W_CROOKS), 110, (240, 90, 80), 0.0, -0.06)


def d_silver(c, lt, d, t, cam):
    chip_in(c, "1690s", 760, lt, 64)
    pop_text(c, "REAL SILVER", 540, 600, t - wt(2, W_SILVER), 96, WHITE, 0.0, -0.05)


def d_shave(c, lt, d, t, cam):
    xc = 1.0 - CLIP3(t) * 0.24
    sx, sy, ppm = cam.project((xc, 1.15 + 0.35 - 0.7 * ((t * 1.4) % 1.0), 0.1))
    knife(c, sx - 10, sy, ppm / 240, -0.35)
    pop_text(c, "SHAVE...", 540, 600, lt, 96, YELLOW, 0.4, -0.05)


def d_spend(c, lt, d, t, cam):
    put(BAKER, c, cam, *BAKER_P, t, expr="smile", arms=(20, 10, 70, 60), look=(0.6, 0))
    j = put(JACK, c, cam, *JACK_P, t, expr="smug", arms=(20, 10, 80, 30), look=(-0.6, 0))
    hx, hy = j["hand_r"] if "hand_r" in j else j["hand_l"]
    c.drawCircle(hx - 30, hy - 10, j["R"] * 0.22, P(SILVER)); c.drawCircle(hx - 30, hy - 10, j["R"] * 0.22, P(INK, stroke=3))
    pop_text(c, "LIKE NOTHING", 540, 560, t - wt(4, W_HAPP) + 0.4, 80, WHITE, 0.0, -0.05)
    pop_text(c, "HAPPENED", 540, 650, t - wt(4, W_HAPP), 88, YELLOW, 0.0, -0.05)


def d_rich(c, lt, d, t, cam):
    j = put(JACK, c, cam, *JACK_P, t, expr="grin", arms=(30, 70, 30, 70), look=(0, 0.4))
    hx = (j["hand_l"][0] + j["hand_r"][0]) / 2; hy = (j["hand_l"][1] + j["hand_r"][1]) / 2
    silver_pile(c, hx, hy - j["R"] * 0.1, j["R"] * 0.7 * clamp(0.3 + lt / 1.5), lt)
    pop_text(c, "RICH!", 540, 560, t - wt(5, W_RICH), 120, YELLOW, 0.0, -0.06)


def d_clipping(c, lt, d, t, cam):
    pop_text(c, "CLIPPING", 540, 600, t - wt(6, W_CLIP), 110, (240, 90, 80), 0.0, -0.05)


def d_trust(c, lt, d, t, cam):
    put(BAKER, c, cam, *BAKER_P, t, expr="angry", arms=(100, 30, 20, 10), look=(0.6, 0), brow=-5, talk=talk(lt, 0.4))
    put(JACK, c, cam, *JACK_P, t, expr="worried", arms=(20, 10, 60, 40), look=(-0.6, 0), sweat=0.5)
    pop_text(c, "NO THANKS!", 540, 600, lt, 96, (240, 90, 80), 0.5, -0.05)


def d_mint(c, lt, d, t, cam):
    put(NEWTON, c, cam, *NEWT_P, t, expr="smile", arms=(20, 10, 40, 60), look=(-0.4, 0))
    chip_in(c, "1696", 430, lt, 64)
    if t > wt(8, W_NEWT) - 0.1: chip_in(c, "Isaac Newton · Royal Mint", 530, t - wt(8, W_NEWT) + 0.1, 46)


def d_gravity(c, lt, d, t, cam):
    j = put(NEWTON, c, cam, *NEWT_P, t, expr="shock" if lt > 0.75 else "smile", arms=(20, 10, 20, 10), look=(0, -0.6))
    hx, hy, R = j["head"][0], j["head"][1], j["R"]
    u = clamp(lt / 0.75)
    ay = lerp(-200, hy - R * 1.15, u * u) if lt < 0.75 else hy - R * 1.15 - 120 * math.sin(clamp((lt - 0.75) / 0.5) * math.pi) * (lt < 1.25)
    ax = hx + (0 if lt < 0.75 else 160 * clamp((lt - 0.75) / 0.5))
    if lt < 1.4: apple(c, ax, ay, R * 0.28)
    pop_text(c, "GRAVITY GUY", 540, 600, t - wt(9, W_GRAV), 92, YELLOW, 0.0, -0.05)


def d_edges(c, lt, d, t, cam):
    pop_text(c, "MARKED EDGES", 540, 600, t - wt(10, W_EDGES), 86, YELLOW, 0.0, -0.05)


def d_busted(c, lt, d, t, cam):
    xc = 1.0 - CLIP11(t) * 0.24
    if CLIP11(t) > 0.2:
        sx, sy, ppm = cam.project((xc, 1.15, 0.06))
        c.drawCircle(sx, sy, ppm * 0.5, P((240, 80, 70), 0.9, stroke=12))
    pop_text(c, "BUSTED!", 540, 600, t - wt(11, W_SEE), 110, (240, 90, 80), 0.0, -0.06)


def d_chase(c, lt, d, t, cam):
    k = clamp(lt / 1.8)
    put(JACK, c, cam, lerp(-1.4, 2.6, k), -0.8, t, expr="shock", arms=(150, 20, 150, 20), look=(0.8, 0), walk=t * 3, hop=abs(math.sin(t * 12)) * 12)
    put(NEWTON, c, cam, lerp(-3.4, 1.2, k), -0.9, t, expr="angry", arms=(110, 20, 20, 10), look=(0.8, 0), walk=t * 3, brow=-6)
    pop_text(c, "GOTCHA!", 540, 600, t - wt(12, W_HIMSELF), 100, YELLOW, 0.0, -0.06)


def d_nosilver(c, lt, d, t, cam):
    chip_in(c, "NO SILVER SINCE 1965", 760, lt, 52, 0.2)


def d_pair(c, lt, d, t, cam):
    x1, y1, p1 = cam.project((-1.05 + 0.85 * 0.9, 1.0, 0.1))
    finger(c, x1 + 10, y1, p1 * 0.11)
    if t > wt(14, W_DIME) - 0.1:
        u = back(clamp((t - wt(14, W_DIME) + 0.1) / 0.25))
        a0, b0, _ = cam.project((-1.05, 2.1, 0)); chip(c, "DIME: RIDGES", a0, b0 - 30, 44 * u, bg=(30, 30, 40))
    if t > wt(14, W_PENNY) - 0.1:
        u = back(clamp((t - wt(14, W_PENNY) + 0.1) / 0.25))
        a1, b1, _ = cam.project((1.05, 2.1, 0)); chip(c, "PENNY: SMOOTH", a1, b1 - 30, 44 * u, bg=(30, 30, 40))
    pop_text(c, "FEEL IT", 540, 600, lt, 90, YELLOW, 0.3, -0.05)


def d_clipper(c, lt, d, t, cam):
    j = put(JACK, c, cam, *KIT_J, t, expr="smug", arms=(30, 70, 30, 70), look=(0.3, 0.5))
    hx, hy = j["hand_l"]; c.drawCircle(hx, hy - 10, j["R"] * 0.2, P((200, 206, 214))); c.drawCircle(hx, hy - 10, j["R"] * 0.2, P(INK, stroke=3))
    knife(c, j["hand_r"][0], j["hand_r"][1], j["s"] * 0.45, math.pi - 0.25 + 0.12 * math.sin(t * 9))


def d_bad(c, lt, d, t, cam):
    j = put(JACK, c, cam, *KIT_J, t, expr="sad" if t > wt(16, W_SILV2) else "flat", arms=(30, 70, 20, 10), look=(0, 0.3), blink=False)
    hx, hy = j["hand_l"]
    # clad quarter: copper stripe on the shaved edge
    c.drawCircle(hx, hy - 10, j["R"] * 0.24, P((200, 206, 214))); c.drawCircle(hx, hy - 10, j["R"] * 0.24, P(INK, stroke=3))
    c.drawRect(skia.Rect.MakeXYWH(hx + j["R"] * 0.12, hy - 10 - j["R"] * 0.24, j["R"] * 0.08, j["R"] * 0.48), P((200, 110, 60)))
    if t > wt(16, W_SILV2) - 0.1: pop_text(c, "NOT SILVER", 540, 600, t - wt(16, W_SILV2) + 0.1, 100, (240, 90, 80), 0.0, -0.05)
    elif lt > 0.2: pop_text(c, "BAD NEWS, BUDDY", 540, 600, lt - 0.2, 74, WHITE, 0.0, -0.04)


# ------------------------------------------------------------------ shots
W_CROOKS, W_SILVER, W_HAPP, W_RICH, W_CLIP, W_NEWT, W_GRAV, W_EDGES, W_SEE, W_HIMSELF, W_DIME, W_PENNY, W_SILV2 = 8, 9, 7, 7, 3, 10, 2, 8, 7, 6, 10, 13, 5
CLIP3 = ramp(wt(3, 0), wt(4, 0) - 0.2)
CLIP11 = ramp(wt(11, 2), wt(11, 6))
SHOTS = [
    S(0.0, "coin", EDGE, COIN(face="new", ridges=1, spin=ramp(0.0, wt(1, 0), 1.2, 0.75)), d_hook),
    S(wt(1, 0) - 0.05, "coin", FULL, COIN(face="new", ridges=lambda t: clamp((t - wt(1, 0)) / 1.4), spin=0.25), d_count),
    S(wt(2, 0) - 0.05, "coin", FULL, COIN(spin=ramp(wt(2, 0), wt(3, 0), -0.3, 0.2)), d_silver),
    S(wt(3, 0) - 0.05, "coin", RIM, COIN(clip=CLIP3, shave=1, spin=0.0), d_shave),
    S(wt(4, 0) - 0.05, "oldtown", STREET, L(label="BAKERY", stall=True), d_spend),
    S(wt(5, 0) - 0.05, "oldtown", close(*JACK_P, dist=2.8, side=0.3), L(label="BAKERY", stall=True), d_rich),
    S(wt(6, 0) - 0.05, "coin", FULL, COIN(clip=1, spin=ramp(wt(6, 0), wt(7, 0), -0.5, 0.5)), d_clipping),
    S(wt(7, 0) - 0.05, "oldtown", close(-0.95, -1.0, dist=4.8, side=-0.2), L(label="BAKERY", stall=True), d_trust),
    S(wt(8, 0) - 0.05, "oldtown", (([1.3, 1.8, 4.8], [1.2, 1.7, -2.6], 48), ([1.3, 1.75, 4.3], [1.2, 1.7, -2.6], 48)), L(label="ROYAL MINT", stall=False), d_mint),
    S(wt(9, 0) - 0.05, "oldtown", close(*NEWT_P, dist=2.8, side=-0.3), L(label="ROYAL MINT", stall=False), d_gravity),
    S(wt(10, 0) - 0.05, "coin", FULL, COIN(ridges=ramp(wt(10, 0), wt(11, 0) - 0.3), spin=0.15), d_edges),
    S(wt(11, 0) - 0.05, "coin", RIM, COIN(ridges=1, clip=CLIP11, shave=0, spin=0.0), d_busted),
    S(wt(12, 0) - 0.05, "oldtown", STREET, L(label="ROYAL MINT", stall=False), d_chase),
    S(wt(13, 0) - 0.05, "coin", FULL, COIN(face="new", ridges=1, spin=ramp(wt(13, 0), wt(14, 0), 0.6, -0.2)), d_nosilver),
    S(wt(14, 0) - 0.05, "coin", PAIR, COIN(face="new", ridges=1, pair=1, spin=0.0), d_pair),
    S(wt(15, 0) - 0.05, "kitchen", close(*KIT_J, dist=3.2, side=0.3), L(on=0), d_clipper),
    S(wt(16, 0) - 0.05, "kitchen", close(*KIT_J, dist=2.6, side=-0.2, h=1.35), L(on=0), d_bad),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY DO COINS", "HAVE RIDGES?")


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
    sfx(wt(1, 0), "data-countup-short", -16)
    sfx(wt(1, W_CROOKS), "cinematic-slam-big", -20)
    sfx(wt(2, W_SILVER), "shimmer-medium-bright", -14)
    for k in range(4): sfx(wt(3, 0) + 0.2 + k * 0.4, "pop-small-in", -16)
    sfx(wt(5, W_RICH), "celebration-popper", -14)
    sfx(wt(6, W_CLIP), "data-decrease-short", -12)
    sfx(wt(8, W_NEWT), "tone-ding-high", -14)
    sfx(wt(9, 0) + 0.7, "pop-medium-in", -8)
    sfx(wt(10, W_EDGES), "shimmer-medium-bright", -14)
    sfx(wt(11, W_SEE), "cinematic-slam-big", -18)
    sfx(wt(12, 0), "whoosh-slow-medium", -14)
    sfx(wt(14, W_DIME), "tone-step-1", -12)
    sfx(wt(16, W_SILV2), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep08_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep08.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
