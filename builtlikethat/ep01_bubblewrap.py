"""Wait, That's Why?! #1 – Bubble wrap was supposed to be wallpaper.  v2 (viral cut: Kokoro voice, conflict hook,
~32 shots, laughers as antagonists, callback ending).   python3 ep01_bubblewrap.py still|render"""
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
WORDS = V["words"]; TOTAL = V["dur"] + 0.5
def wt(line, k=0): return wtime(WORDS, line, k)

AL = Guy(hair="side", hcol=(86, 56, 38), suit=(70, 100, 168), tie=(228, 84, 62), seed=1)
MARC = Guy(hair="curly", hcol=(48, 38, 34), suit=(128, 124, 120), tie=(70, 132, 214), glasses=True, seed=3)
LADY = Guy(hair="long", hcol=(176, 96, 52), suit=(226, 112, 150), dress=True, collar=False, seed=5)
BOSS = Guy(hair="bald", hcol=(128, 116, 106), suit=(42, 46, 60), mustache=True, tie=(40, 92, 176), seed=7)
SHOP = Guy(hair="flat", hcol=(60, 50, 44), suit=(150, 96, 60), tie=(240, 200, 80), mustache=True, seed=9)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, hop=0.0, **kw):
    sx, sy, s = place(cam, x, z)
    j = G.draw(c, sx, sy - hop * s, s, t, **kw); j["s"] = s
    return j


def laugh(G, c, cam, x, z, t, side=1, **kw):
    hop = abs(math.sin(t * 13)) * 14
    j = put(G, c, cam, x, z, t, hop=hop, expr="happy_closed", talk=1, arms=(20, 10, 70, 70) if side > 0 else (70, 70, 20, 10), tilt=math.sin(t * 13) * 4, **kw)
    hx, hy = j["head"]; R = j["R"]
    for k, (dx, dy) in enumerate(((1.05, -0.9), (1.35, -0.45))):
        u = (t * 2.2 + k * 0.5) % 1.0
        text(c, "HA!" if k else "HA", hx + side * R * dx, hy + R * dy - 30 * u, F_CAP, R * 0.42, YELLOW, 1 - u * 0.6, stroke=R * 0.07)
    return j


def held_sheet(c, jA, jM, inflate=1.0, pop=None):
    a, b = jA["hand_r"], jM["hand_l"]; s = (jA["s"] + jM["s"]) / 2
    top = min(a[1], b[1]) - 20 * s
    bubbles(c, (a[0] - 66 * s, top, b[0] - a[0] + 132 * s, 350 * s), r=22 * s, inflate=inflate, pop=pop)
    for hp, j in ((a, jA), (b, jM)):
        c.drawCircle(*hp, 15 * j["s"], P(SKIN)); c.drawCircle(*hp, 15 * j["s"], P(OUTL, stroke=4.2 * j["s"]))


def close(x, z, dist=3.6, side=0.25, h=1.3, fov=40, push=0.35, drift=0.12):
    """camera pair for a close-up of a character standing at (x, z)"""
    return ([x + side, h + 0.12, z + dist], [x, h, z], fov), ([x + side - drift, h + 0.1, z + dist - push], [x, h, z], fov)


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


def W(a, b): return (a, b)


# ------------------------------------------------------------------ livingroom (hook + callback)
POS = dict(AL=(-0.42, -1.0), MARC=(0.42, -1.0), BOSS=(-0.92, 1.9), LADY=(0.92, 1.9))
HOOK = W(([0, 2.05, 5.6], [0, 1.0, -3], 54), ([0, 2.0, 5.25], [0, 1.0, -3], 54))


def d_hook(c, lt, d, t, cam):
    put(AL, c, cam, *POS["AL"], t, expr="grin", arms=(20, 10, 115, -25), look=(0.3, -0.3))
    put(MARC, c, cam, *POS["MARC"], t, expr="grin", arms=(115, -25, 20, 10), look=(-0.3, -0.3))
    laugh(BOSS, c, cam, *POS["BOSS"], t, side=-1)
    laugh(LADY, c, cam, *POS["LADY"], t, side=1)


def d_al_present(c, lt, d, t, cam):
    put(MARC, c, cam, *POS["MARC"], t, expr="smile", arms=(20, 10, 20, 10), look=(-0.6, 0))
    put(AL, c, cam, *POS["AL"], t, expr="grin", talk=talk(lt, 0.6), arms=(20, 10, 110, -20), look=(0.4, -0.2))


def d_lady_laugh(c, lt, d, t, cam):
    laugh(LADY, c, cam, *POS["LADY"], t, side=1)


def d_boss_laugh(c, lt, d, t, cam):
    laugh(BOSS, c, cam, *POS["BOSS"], t, side=-1)


def d_sheepish(c, lt, d, t, cam):
    put(BOSS, c, cam, -0.5, 0.3, t, expr="worried", arms=(20, 10, 20, 10), look=(0.6, 0.3), sweat=0.8)
    put(LADY, c, cam, 0.5, 0.3, t, expr="worried", arms=(20, 10, 20, 10), look=(-0.6, 0.3))


def d_pop(c, lt, d, t, cam):
    tp = wt(16, 6)
    jB = put(BOSS, c, cam, -0.75, 0.3, t, expr="happy_closed" if t > tp else "grin", arms=(18, 10, 100, -12), look=(0.6, 0.3))
    jL = put(LADY, c, cam, 0.75, 0.3, t, expr="happy_closed" if t > tp else "grin", arms=(100, -12, 18, 10), look=(-0.6, 0.3))
    held_sheet(c, jB, jL, pop=lambda x, y: t > tp + (x - 200) / 1800)
    if t > tp:
        for i in range(5):
            u = clamp((t - tp - i * 0.07) / 0.35)
            if 0 < u < 1: text(c, "POP!", 300 + i * 120, 1150 - (i % 2) * 60 - 60 * u, F_CAP, 66, YELLOW, 1 - u, stroke=10)


# ------------------------------------------------------------------ flash-forward
def st_factory(sign_t=None, rolls=(20, 30)):
    def f(lt, d, t):
        return dict(rolls=int(lerp(*rolls, seg(lt, 0, d))), sign=round(back(clamp((t - (sign_t if sign_t is not None else -9)) / 0.35)), 4) if sign_t is not None else 1)
    return f


def d_billions(c, lt, d, t, cam):
    u = back(clamp(lt / 0.3))
    n = int(5_390_000_000 * ease(clamp(lt / 1.2)))
    c.save(); c.translate(540, 1080); c.scale(u, u)
    rrect(c, -400, -120, 800, 240, 40, (40, 160, 90))
    text(c, f"${n:,}", 0, 10, F_CAP, 88, WHITE, 1, stroke=10, scol=(20, 80, 40))
    text(c, "IN SALES PER YEAR", 0, 82, F_SANS, 40, (220, 255, 225))
    c.restore()


# ------------------------------------------------------------------ garage
def d_1957(c, lt, d, t, cam):
    put(MARC, c, cam, -1.5, -2.4, t, expr="smile", arms=(14, 10, 40, 60), look=(0.8, -0.6))
    put(AL, c, cam, -2.2, -2.2, t, expr="smile", arms=(14, 10, 14, 10), look=(0.8, -0.6))


def d_names(c, lt, d, t, cam):
    jA = put(AL, c, cam, -0.6, -1.2, t, expr="grin", arms=(16, 10, 30, 60), look=(0.5, 0))
    jM = put(MARC, c, cam, 0.6, -1.25, t, expr="smile", talk=talk(lt, 0.4) if t > wt(4, 3) else 0, arms=(30, 60, 16, 10), look=(-0.5, 0))
    u1 = back(clamp((t - wt(4, 0)) / 0.25)); u2 = back(clamp((t - wt(4, 3)) / 0.25))
    if u1 > 0: chip(c, "Al Fielding", jA["head"][0], jA["head"][1] - jA["R"] - 50, 46 * u1, bg=(30, 30, 40))
    if u2 > 0: chip(c, "Marc Chavannes", jM["head"][0], jM["head"][1] - jM["R"] - 50, 46 * u2, bg=(30, 30, 40))


def d_idea(c, lt, d, t, cam):
    j = put(AL, c, cam, -0.6, -1.2, t, expr="grin", talk=talk(lt, 0.3), arms=(16, 10, 150, 30), look=(0.3, -0.7))
    hx, hy = j["head"]; R = j["R"]
    u = back(clamp(lt / 0.3))
    if u > 0:
        c.drawCircle(hx + R * 1.1, hy - R * 1.15, R * 0.42 * u, P((255, 226, 90)))
        c.drawCircle(hx + R * 1.1, hy - R * 1.15, R * 0.42 * u, P(OUTL, stroke=R * 0.04))
        for k in range(8):
            a = k * math.tau / 8
            c.drawLine(hx + R * 1.1 + math.cos(a) * R * 0.55 * u, hy - R * 1.15 + math.sin(a) * R * 0.55 * u,
                       hx + R * 1.1 + math.cos(a) * R * 0.75 * u, hy - R * 1.15 + math.sin(a) * R * 0.75 * u, P((255, 226, 90), stroke=R * 0.05))


def d_again(c, lt, d, t, cam):
    put(AL, c, cam, -0.6, -1.2, t, expr="angry", brow=-6, arms=(40, 100, 160, 10), look=(0.5, 0))
    put(MARC, c, cam, 0.6, -1.25, t, expr="angry", brow=-6, arms=(160, 10, 40, 100), look=(-0.5, 0))


def d_tired(c, lt, d, t, cam):
    put(AL, c, cam, -0.42, -0.3, t, expr="tired", arms=(10, 10, 10, 10), sit=True, look=(0, 0.6), bob=False)


def d_failures(c, lt, d, t, cam):
    put(AL, c, cam, -0.42, -0.3, t, expr="tired", arms=(10, 10, 10, 10), sit=True, look=(0, 0.6), bob=False)
    put(MARC, c, cam, 0.42, -0.3, t, expr="sad", arms=(10, 10, 10, 10), sit=True, look=(0, 0.6), bob=False)


# ------------------------------------------------------------------ sealing
def st_seal(lt, d, t):
    return dict(down=round(seg(t, wt(5, 1), wt(5, 5)), 4), sweep=round(clamp((t - wt(5, 7) + 0.1) / 1.6), 4))


def st_curtains(lt, d, t):
    return dict(down=round(seg(lt, 0.0, d), 4), sweep=0)


# ------------------------------------------------------------------ doorstep
def d_sell(c, lt, d, t, cam):
    if lt > 0.25: put(LADY, c, cam, 0.9, -1.95, t, expr="smile", arms=(20, 10, 40, 40), look=(-0.6, 0))
    jA = put(AL, c, cam, -0.35, 0.45, t, expr="grin", talk=talk(lt, 0.6), arms=(20, 10, 60, 30), look=(0.6, -0.1))
    s = jA["s"]; h = jA["hand_r"]
    roll(c, h[0] + 30 * s, h[1] + 120 * s, 52 * s, 240 * s)


def st_nobody(lt, d, t):
    return dict(door=round(1 - seg(t, wt(7, 5) - 0.1, wt(7, 5) + 0.12), 4))


def d_nobody(c, lt, d, t, cam):
    tc = wt(7, 5) - 0.1
    if t < tc:
        shake = math.sin(lt * 14) * 0.6
        put(LADY, c, cam, 0.9, -1.95, t, expr="frown" if lt < 0.5 else "angry", arms=(40, 100, 40, 100), look=(shake, 0), tilt=shake * 6)
    else:
        icon_x(c, 540, 760, 120 * back(clamp((t - tc - 0.15) / 0.25)))


# ------------------------------------------------------------------ greenhouse
def d_greenhouse(c, lt, d, t, cam):
    put(MARC, c, cam, -0.45, -0.3, t, expr="grin", talk=talk(lt, 0.5), arms=(20, 10, 110, -20), look=(0.5, -0.3))


def d_flop(c, lt, d, t, cam):
    put(MARC, c, cam, 0.0, -0.6, t, expr="sad", arms=(20, 10, 150, 20) if lt > 0.25 else (20, 10, 20, 10), look=(0.4, 0.6))
    if lt > 0.3: icon_x(c, 850, 560, 90 * back(clamp((lt - 0.3) / 0.25)))


# ------------------------------------------------------------------ computer
def d_ibm(c, lt, d, t, cam):
    put(BOSS, c, cam, 0.4, 0.3, t, expr="worried", sweat=1.0, arms=(10, 10, 150, 40), look=(-0.6, -0.3))


TRUCK_X = (-5.5, 0.8)


def st_truck(lt, d, t):
    return dict(x=round(lerp(*TRUCK_X, clamp(lt / d)), 4), bounce=1)


def d_truck(c, lt, d, t, cam):
    if lt > 0.2:
        x = lerp(*TRUCK_X, clamp(lt / d))
        sx, sy, _ = cam.project((x - 0.5, 2.3, -0.6))
        text(c, "BUMP!", sx, sy - 20 * math.sin(lt * 12), F_CAP, 76, YELLOW, clamp((lt - 0.2) / 0.2), stroke=12)


def d_wrap(c, lt, d, t, cam):
    put(AL, c, cam, -0.85, -0.55, t, expr="grin", arms=(20, 10, 70 + 20 * math.sin(lt * 6), 30), look=(0.7, -0.2))
    put(MARC, c, cam, 0.85, -0.55, t, expr="smile", arms=(70 + 20 * math.cos(lt * 6), 30, 20, 10), look=(-0.7, -0.2))


def d_arrived(c, lt, d, t, cam):
    sx, sy, ppm = cam.project((0, 1.0, -1.2))
    for i in range(6):
        a = lt * 3 + i * 1.3
        sparkle(c, sx + ((i * 97) % 340 - 170) * ppm / 330, sy + ((i * 131) % 500 - 260) * ppm / 330, 26 + 14 * math.sin(a), 0.9)
    put(BOSS, c, cam, 0.45, -0.2, t, expr="grin", arms=(150, 20, 150, 20), look=(-0.6, -0.2))


def d_cheer(c, lt, d, t, cam):
    put(BOSS, c, cam, 0.75, -0.2, t, hop=abs(math.sin(lt * 9)) * 18, expr="happy_closed", talk=0.8, arms=(160, 10, 160, 10), look=(0, -0.2))
    icon_check(c, 540, 600, 110 * back(clamp(lt / 0.25)))


SHOTS = [
    # L0 hook
    S(0.0, "livingroom", HOOK, None, d_hook),
    S(wt(0, 3) - 0.05, "seal", W(([1.7, 1.35, 2.5], [0, 0.3, -0.1], 46), ([1.4, 1.2, 2.2], [0, 0.25, -0.1], 46)), st_curtains),
    S(wt(0, 7) - 0.05, "livingroom", close(*POS["AL"], dist=3.4, side=0.5), None, d_al_present),
    # L1 laughed
    S(wt(1, 0) - 0.05, "livingroom", close(*POS["LADY"], dist=3.2, side=-0.4), None, d_lady_laugh),
    S(wt(1, 1) + 0.15, "livingroom", close(*POS["BOSS"], dist=3.0, side=0.4), None, d_boss_laugh),
    # L2 billions (flash-forward)
    S(wt(2, 0) - 0.05, "factory", W(([0, 1.8, 6.8], [0, 3.0, -4], 52), ([0, 1.8, 6.0], [0, 3.2, -4], 52)), st_factory(sign_t=wt(2, 1))),
    S(wt(2, 4) - 0.05, "factory", W(([0, 4.2, 1.0], [0, 5.2, -7.6], 44), ([0, 4.6, 0.0], [0, 5.5, -7.6], 40)), st_factory(), d_billions),
    # L3 1957
    S(wt(3, 0) - 0.05, "garage", W(([-0.6, 1.5, 2.8], [-0.4, 1.5, -3.5], 48), ([-0.4, 1.55, 1.6], [-0.2, 1.55, -3.5], 44)), lambda lt, d, t: dict(rolls=0), d_1957),
    S(wt(3, 5) - 0.05, "garage", W(([-0.15, 1.6, 0.6], [-0.1, 1.6, -3.5], 38), ([-0.12, 1.58, -0.2], [-0.1, 1.58, -3.5], 34)), lambda lt, d, t: dict(rolls=0)),
    # L4 names + idea
    S(wt(4, 0) - 0.05, "garage", W(([0, 1.5, 2.5], [0, 1.3, -1.5], 48), ([0, 1.5, 2.2], [0, 1.3, -1.5], 48)), lambda lt, d, t: dict(rolls=0), d_names),
    S(wt(4, 5) - 0.05, "garage", close(-0.6, -1.2, dist=3.3, side=0.4), lambda lt, d, t: dict(rolls=0), d_idea),
    # L5 sealing
    S(wt(5, 0) - 0.05, "seal", W(([-1.8, 1.5, 2.5], [0, 0.3, 0], 46), ([-1.45, 1.35, 2.1], [0, 0.25, 0], 46)), st_seal),
    S(wt(5, 7) - 0.05, "seal", W(([-2.4, 0.95, 2.0], [0, 0.05, -0.1], 42), ([-2.1, 0.8, 1.7], [0.2, 0.05, -0.1], 42)), st_seal),
    # L6/L7 selling
    S(wt(6, 0) - 0.05, "doorstep", W(([0.25, 1.5, 4.8], [0.5, 1.3, -2], 46), ([0.4, 1.5, 4.4], [0.5, 1.3, -2], 46)), lambda lt, d, t: dict(door=round(seg(lt, 0.0, 0.4), 4)), d_sell),
    S(wt(7, 0) - 0.05, "doorstep", W(([0.9, 1.55, 1.5], [0.9, 1.4, -2], 46), ([0.9, 1.55, 1.2], [0.9, 1.4, -2], 46)), st_nobody, d_nobody),
    # L8/L9 greenhouse
    S(wt(8, 0) - 0.05, "garage", close(0.0, -1.2, dist=3.4, side=0.0, h=1.25, fov=48), lambda lt, d, t: dict(rolls=3), d_again),
    S(wt(8, 4) - 0.05, "greenhouse", W(([0.2, 1.45, 3.0], [0, 1.15, -2], 48), ([0.1, 1.45, 2.6], [0, 1.15, -2], 48)), lambda lt, d, t: dict(droop=0), d_greenhouse),
    S(wt(9, 0) - 0.05, "greenhouse", W(([0.4, 1.4, 2.2], [0.1, 1.05, -2.2], 46), ([0.35, 1.35, 1.9], [0.1, 1.05, -2.2], 46)), lambda lt, d, t: dict(droop=round(seg(lt, 0, 0.6), 4)), d_flop),
    # L10 failures
    S(wt(10, 0) - 0.05, "garage", close(-0.42, -0.3, dist=2.9, side=0.3, h=0.95, fov=42), lambda lt, d, t: dict(rolls=18, bench=[0, 0, -0.75]), d_tired),
    S(wt(10, 2) - 0.05, "garage", W(([0, 1.3, 2.7], [0, 0.9, -1.5], 46), ([0, 1.6, 4.3], [0, 1.0, -1.5], 50)), lambda lt, d, t: dict(rolls=18, bench=[0, 0, -0.75]), d_failures),
    # L11/L12 IBM
    S(wt(11, 0) - 0.05, "computer_room", W(([0, 1.5, 3.8], [0, 1.2, -2], 48), ([0.2, 1.5, 3.3], [0, 1.2, -2], 48)), lambda lt, d, t: dict(cabs=3, hero=False), d_ibm),
    S(wt(12, 0) - 0.05, "computer_room", W(([-0.9, 1.6, 1.7], [0, 1.1, -1.2], 46), ([-0.6, 1.5, 1.1], [0, 1.1, -1.2], 46)), lambda lt, d, t: dict(cabs=3, hero=True)),
    S(wt(12, 6) - 0.05, "road", W(([-4.4, 1.7, 8.8], [-5.2, 1.1, -0.6], 44), ([1.9, 1.7, 8.8], [1.1, 1.1, -0.6], 44)), st_truck, d_truck, move="linear"),
    # L13 wrap
    S(wt(13, 0) - 0.05, "computer_room", W(([0, 1.5, 3.6], [0, 1.0, -1.2], 48), ([0, 1.5, 3.25], [0, 1.0, -1.2], 48)), lambda lt, d, t: dict(cabs=3, hero=True, wrap=round(seg(t, wt(13, 0), wt(13, 6)), 4)), d_wrap),
    S(wt(13, 6) - 0.05, "computer_room", W(([0.5, 1.4, 1.4], [0, 1.1, -1.2], 40), ([0.3, 1.35, 1.1], [0, 1.1, -1.2], 40)), lambda lt, d, t: dict(cabs=3, hero=True, wrap=1)),
    # L14 arrived
    S(wt(14, 0) - 0.05, "computer_room", W(([0.35, 1.45, 3.3], [0.2, 1.1, -1.2], 46), ([0.25, 1.45, 2.9], [0.2, 1.1, -1.2], 46)), lambda lt, d, t: dict(cabs=3, hero=True, crate=round(seg(lt, 0.0, 0.4), 4)), d_arrived),
    S(wt(14, 4) - 0.05, "computer_room", close(0.75, -0.2, dist=3.4, side=-0.4), lambda lt, d, t: dict(cabs=3, hero=True, crate=1), d_cheer),
    # L15 world
    S(wt(15, 0) - 0.05, "globe", W(([0, 0.3, 8.2], [0, 0, 0], 40), ([0, 0.1, 6.6], [0, 0, 0], 40))),
    S(wt(15, 4) - 0.05, "factory", W(([1.8, 1.6, 1.6], [0, 0.9, -2.2], 42), ([1.4, 1.5, 1.2], [0, 0.9, -2.2], 42)), st_factory()),
    # L16 callback
    S(wt(16, 0) - 0.05, "livingroom", W(([0, 1.45, 3.9], [0, 1.3, 0.3], 44), ([0, 1.43, 3.6], [0, 1.3, 0.3], 44)), None, d_sheepish),
    S(wt(16, 5) - 0.05, "livingroom", W(([0, 1.43, 4.2], [0, 1.4, -3], 50), HOOK[0]), None, d_pop),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("IT WAS SUPPOSED", "TO BE WALLPAPER")


def overlay(c, t):
    a = 1 - seg(t, 4.2, 4.5)
    if a > 0:
        u = 1.0 + 0.04 * math.sin(t * 6)          # on screen from frame 0, gentle pulse
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOKTXT[0], 0, 0, F_CAP, 70, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOKTXT[1], 0, 84, F_CAP, 74, YELLOW, a, stroke=14, scol=(10, 10, 14))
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
    if sr != SR:
        g = np.gcd(SR, sr); v = resample_poly(v, SR // g, sr // g).astype(np.float32)
    v = v[: n]; mix[: len(v), 0] += v * 0.95; mix[: len(v), 1] += v * 0.95
    import music
    bed = music.render("lofi", 96, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=3)
    if music.SR != SR: bed = resample_poly(bed, SR, music.SR, axis=0)
    bed = bed[:n] / max(1e-6, np.abs(bed).max())
    mix[: len(bed)] += bed * 10 ** (-22 / 20)
    sfxd = os.path.join(HERE, "..", "kanaele", "data", "assets", "sfx")
    def sfx(t, name, db):
        x, s2 = sf.read(f"{sfxd}/{name}.flac", dtype="float32")
        if x.ndim == 1: x = np.stack([x, x], 1)
        if s2 != SR: x = resample_poly(x, SR, s2, axis=0)
        i = int(t * SR); x = x[: n - i]
        mix[i:i + len(x)] += x * 10 ** (db / 20)
    sfx(0.0, "boom-hit-medium", -9)
    for s in SHOTS[1:]: sfx(max(0, s.t0 - 0.1), "whoosh-fast-medium", -26)
    sfx(wt(1, 1), "celebration-applause-small", -20)
    sfx(wt(2, 4), "money-register", -12); sfx(wt(2, 4) + 0.1, "data-countup-medium", -20)
    sfx(wt(4, 0), "pop-small-in", -14); sfx(wt(4, 3), "pop-small-in", -14); sfx(wt(4, 5), "tone-ding-high", -18)
    sfx(wt(5, 7), "riser-1s-soft", -20)
    sfx(wt(7, 5) - 0.1, "cinematic-slam-big", -16)
    sfx(wt(9, 1), "data-decrease-short", -14)
    sfx(wt(12, 6), "boom-hit-medium", -18)
    sfx(wt(14, 4), "tone-ding-high", -12); sfx(wt(14, 4), "shimmer-medium-bright", -18)
    sfx(wt(15, 0), "shimmer-long-sparkle", -22)
    tp = wt(16, 6)
    for i in range(7): sfx(tp + i * 0.065, "pop-small-in", -9)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep01_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=8)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep01.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
