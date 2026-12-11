"""Wait, That's Why?! #5 – the Post-it: a "failed" glue nobody wanted for 12 years.   python3 ep05_postit.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep05_lines import LINES
from voice import narrate

NAME = "BLT05_PostIt"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep05")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep05")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

SPENCER = Guy(hair="side", hcol=(110, 78, 50), suit=(244, 246, 248), tie=(40, 70, 140), glasses=True, seed=41)
ART = Guy(hair="curly", hcol=(150, 110, 60), suit=(70, 110, 170), tie=None, seed=43)
BOSS = Guy(hair="bald", hcol=(120, 110, 100), suit=(60, 62, 72), tie=(190, 50, 50), mustache=True, seed=45)
LADY = Guy(hair="long", hcol=(90, 56, 36), suit=(226, 112, 150), dress=True, collar=False, seed=47)
YEL = (255, 228, 92)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


def put(G, c, cam, x, z, t, h=1.75, hop=0.0, **kw):
    sx, sy, s = place(cam, x, z, height=h)
    j = G.draw(c, sx, sy - hop * s, s, t, **kw); j["s"] = s; j["feet"] = (sx, sy)
    return j


def pop_text(c, s, x, y, lt, size=80, col=YELLOW, delay=0.0, rot=0):
    u = back(clamp((lt - delay) / 0.25))
    if u <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(u, u)
    text(c, s, 0, 0, F_CAP, size, col, 1, stroke=size * 0.16, scol=(10, 10, 14)); c.restore()


def note2d(c, x, y, sz, rot=0.0, txt="", a=1.0, col=YEL):
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawRect(skia.Rect.MakeXYWH(-sz / 2 + sz * 0.05, -sz / 2 + sz * 0.07, sz, sz), P((0, 0, 0), 0.18 * a))
    c.drawRect(skia.Rect.MakeXYWH(-sz / 2, -sz / 2, sz, sz), P(col, a))
    c.drawRect(skia.Rect.MakeXYWH(-sz / 2, -sz / 2, sz, sz * 0.16), P(shade(col, 0.9), a))
    if txt: text(c, txt, 0, sz * 0.12, F_CAP, sz * 0.26, (40, 40, 60), a)
    c.restore()


def held_note(c, j, lt, scale=1.0, txt=""):
    s = j["s"] * scale; hx, hy = j["head"][0], j["head"][1] + j["R"] * 1.55
    note2d(c, hx, hy, 150 * s, math.radians(-4 + 3 * math.sin(lt * 3)), txt)


def hymnal(c, j, lt):
    s = j["s"]; hx, hy = j["head"][0], j["head"][1] + j["R"] * 1.55
    c.save(); c.translate(hx, hy); c.rotate(math.radians(-3 + 2 * math.sin(lt * 2)))
    rrect(c, -130 * s, -80 * s, 260 * s, 160 * s, 8 * s, (140, 36, 36))
    rrect(c, -120 * s, -72 * s, 240 * s, 144 * s, 6 * s, (248, 242, 226))
    c.drawLine(0, -72 * s, 0, 72 * s, P((150, 140, 120), stroke=3 * s))
    for k in range(5):
        for side in (-1, 1): c.drawLine(side * 16 * s, (-50 + k * 24) * s, side * 104 * s, (-50 + k * 24) * s, P((120, 120, 120), stroke=3 * s))
    c.restore()
    return hx, hy


def slips(c, x, y, lt, n=4, s=1.0):
    for i in range(n):
        u = clamp((lt - i * 0.25) / 0.9)
        if u <= 0: continue
        px = x + (i - n / 2) * 40 * s + math.sin(u * 6 + i) * 50 * s; py = y + u * u * 700 * s
        c.save(); c.translate(px, py); c.rotate(math.sin(u * 8 + i) * 0.8)
        c.drawRect(skia.Rect.MakeXYWH(-14 * s, -55 * s, 28 * s, 110 * s), P((250, 250, 246), 1 - u * 0.3))
        c.drawRect(skia.Rect.MakeXYWH(-14 * s, -55 * s, 28 * s, 110 * s), P(OUTL, 1 - u * 0.3, stroke=3 * s))
        c.restore()


def laugh(G, c, cam, x, z, t, side=1, txt=("HA", "HA!"), **kw):
    hop = abs(math.sin(t * 13)) * 12
    j = put(G, c, cam, x, z, t, hop=hop, expr="happy_closed", talk=1, arms=(20, 10, 70, 70) if side > 0 else (70, 70, 20, 10), tilt=math.sin(t * 13) * 4, **kw)
    hx, hy = j["head"]; R = j["R"]
    for k in range(2):
        u = (t * 2.2 + k * 0.5) % 1.0
        text(c, txt[k], hx + side * R * (1.05 + 0.3 * k), hy - R * (0.9 - 0.45 * k) - 30 * u, F_CAP, R * 0.42, YELLOW, 1 - u * 0.6, stroke=R * 0.07)
    return j


def close(x, z, dist=3.0, side=0.25, h=1.3, fov=40, push=0.35, drift=0.12):
    return ([x + side, h + 0.12, z + dist], [x, h, z], fov), ([x + side - drift, h + 0.1, z + dist - push], [x, h, z], fov)


def S(t0, set_, ab, state=None, draw=None, move="ease"):
    return Shot3D(t0, set_, (C(*ab[0]), C(*ab[1])), state, draw, move)


def L(**kw): return lambda lt, d, t: dict(dict(t=t), **kw)
def PEEL(t0, dur=0.8, **kw): return lambda lt, d, t: dict(dict(t=t, peel=round(ease(clamp((t - t0) / dur)), 4)), **kw)


SP = (-1.35, -1.5)          # Spencer in the lab
BOSS_O, SP_O, CO_O = (0.85, -1.5), (-0.85, -1.5), (1.9, -1.9)   # office
ART_C = (-0.8, -1.7)        # Art next to the lectern
T_PEEL = wt(3, 5)
T_FORE = wt(14, 3)
STAND = (0.2, 1.25, -2.5)
STAND_C = (([-0.06, 1.5, 0.35], [-0.1, 1.2, -2.5], 42), ([-0.08, 1.47, 0.0], [-0.1, 1.2, -2.5], 42))
CARD_C = (([0.28, 1.42, -1.25], [0.2, 1.22, -2.5], 42), ([0.26, 1.4, -1.45], [0.2, 1.22, -2.5], 42))
LAB_W = (([0, 1.55, 3.2], [0, 1.15, -2.0], 50), ([0, 1.5, 2.8], [0, 1.15, -2.0], 50))
BOOK = (([0.25, 1.75, -1.35], [0.05, 1.08, -2.2], 38), ([0.2, 1.7, -1.5], [0.05, 1.08, -2.2], 38))
STORE_W = (([0, 1.6, 3.8], [0, 1.3, -2.4], 50), ([0, 1.6, 3.3], [0, 1.3, -2.4], 50))
OFF_W = (([0, 1.6, 3.6], [0, 1.1, -2.2], 52), ([0, 1.55, 3.1], [0, 1.1, -2.2], 52))
SPC = close(*SP, dist=2.9, side=0.3)
BOSSC = close(*BOSS_O, dist=2.9, side=-0.3)
ARTC = close(*ART_C, dist=2.9, side=0.3)


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam): pass


def d_peel(c, lt, d, t, cam):
    if lt > 0.6: pop_text(c, "?!", 760, 620, lt - 0.6, 110, YELLOW, 0, 0.1)


def d_years(c, lt, d, t, cam):
    j = put(BOSS, c, cam, *BOSS_O, t, expr="frown", arms=(60, 80, 60, 80), look=(-0.4, 0), brow=-4)
    y = int(round(lerp(1968, 1980, clamp((lt - 0.2) / 1.6))))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, str(y), 540, 560, 70 * u, bg=(30, 30, 40))
    pop_text(c, "NOPE", j["head"][0] - j["R"] * 1.3, j["head"][1] - j["R"] * 0.6, lt, 70, (240, 90, 80), 0.5, -0.15)


def d_1968(c, lt, d, t, cam):
    put(SPENCER, c, cam, *SP, t, expr="smile", arms=(20, 10, 40, 60), look=(0.6, -0.2))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "1968", 540, 520, 64 * u, bg=(30, 30, 40))


def d_name(c, lt, d, t, cam):
    j = put(SPENCER, c, cam, *SP, t, expr="grin", talk=talk(lt, 0.3), arms=(20, 10, 40, 60), look=(0.3, 0))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "Spencer Silver", j["head"][0], j["head"][1] - j["R"] * 1.35, 46 * u, bg=(30, 30, 40))


def d_strong(c, lt, d, t, cam):
    j = put(SPENCER, c, cam, *SP, t, expr="grin", arms=(150, 160, 150, 160), look=(0.2, -0.3))
    pop_text(c, "SUPER", j["head"][0], j["head"][1] - j["R"] * 1.55, lt, 72, WHITE, 0.15, -0.05)
    pop_text(c, "STRONG!", j["head"][0], j["head"][1] - j["R"] * 1.55 + 80, lt, 84, YELLOW, 0.3, -0.05)


def d_peel2(c, lt, d, t, cam):
    if t > T_PEEL + 0.4: pop_text(c, "PEELS OFF", 540, 560, t - T_PEEL - 0.4, 84, YELLOW, 0, -0.06)


def d_sad(c, lt, d, t, cam):
    j = put(SPENCER, c, cam, *SP, t, expr="worried", arms=(50, 70, 50, 70), look=(0.2, 0.3), sweat=0.6)
    held_note(c, j, lt)


def d_boss(c, lt, d, t, cam):
    put(BOSS, c, cam, *BOSS_O, t, expr="frown", talk=talk(lt, 0.6), arms=(60, 80, 60, 80), look=(-0.5, 0), brow=-5)


def d_boss_laugh(c, lt, d, t, cam):
    laugh(BOSS, c, cam, *BOSS_O, t, side=1)


def d_present(c, lt, d, t, cam):
    j = put(SPENCER, c, cam, *SP_O, t, expr="grin", talk=talk(lt, 0.5), arms=(20, 10, 100, 40), look=(0.6, 0))
    note2d(c, j["hand_r"][0] + 30 * j["s"], j["hand_r"][1] - 40 * j["s"], 120 * j["s"], 0.1)
    put(BOSS, c, cam, *BOSS_O, t, expr="flat", arms=(60, 80, 60, 80), look=(-0.6, 0))
    put(LADY, c, cam, *CO_O, t, expr="tired", arms=(20, 10, 20, 10), look=(-0.6, 0))


def d_nobody(c, lt, d, t, cam):
    j = put(BOSS, c, cam, *BOSS_O, t, expr="tired", arms=(20, 10, 20, 10), look=(0, 0), blink=False)
    for k in range(3):
        u = (lt * 0.9 + k * 0.33) % 1.0
        text(c, "z", j["head"][0] + j["R"] * (0.9 + u * 0.6), j["head"][1] - j["R"] * (0.7 + u * 0.9), F_CAP, j["R"] * (0.3 + 0.2 * u), WHITE, 1 - u, stroke=j["R"] * 0.05)


def d_1974(c, lt, d, t, cam):
    j = put(ART, c, cam, *ART_C, t, expr="happy_closed", talk=talk(lt, 0.8), arms=(50, 70, 50, 70), look=(0.3, -0.2))
    hymnal(c, j, lt)
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "1974", 540, 520, 64 * u, bg=(30, 30, 40))


def music_notes(c, j, lt):
    for k in range(3):
        u = (lt * 0.8 + k * 0.33) % 1.0
        nx, ny, R = j["head"][0] + j["R"] * (0.8 + 0.5 * u), j["head"][1] - j["R"] * (0.4 + 1.0 * u), j["R"]
        for col, w in ((OUTL, 0.07), (YELLOW, 0.035)):
            c.drawOval(skia.Rect.MakeXYWH(nx - R * 0.12, ny - R * 0.08, R * 0.22, R * 0.16), P(col, 1 - u, stroke=R * (w - 0.035) * 2) if col == OUTL else P(col, 1 - u))
            c.drawLine(nx + R * 0.09, ny, nx + R * 0.09, ny - R * 0.38, P(col, 1 - u, stroke=R * w))


def d_art(c, lt, d, t, cam):
    j = put(ART, c, cam, *ART_C, t, expr="happy_closed", talk=talk(lt, 0.9), arms=(50, 70, 50, 70), look=(0.3, -0.2))
    hymnal(c, j, lt); music_notes(c, j, lt)
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "Art Fry", j["head"][0], j["head"][1] - j["R"] * 1.35, 46 * u, bg=(30, 30, 40))


def d_fall(c, lt, d, t, cam):
    j = put(ART, c, cam, *ART_C, t, expr="shock" if lt > 0.5 else "happy_closed", arms=(50, 70, 50, 70), look=(0.1, 0.5))
    hx, hy = hymnal(c, j, lt)
    slips(c, hx, hy, lt, 4, j["s"])


def d_argh(c, lt, d, t, cam):
    j = put(ART, c, cam, *ART_C, t, expr="angry", arms=(50, 70, 50, 70), look=(0, 0.4), brow=-6)
    hx, hy = hymnal(c, j, lt)
    slips(c, hx, hy, lt + 0.5, 3, j["s"])
    pop_text(c, "ARGH!", j["head"][0] + j["R"] * 0.2, j["head"][1] - j["R"] * 1.45, lt, 80, (240, 90, 80), 0.2, 0.08)


def d_idea(c, lt, d, t, cam):
    j = put(ART, c, cam, *ART_C, t, expr="grin", brow=4, arms=(20, 10, 150, 160), look=(0.4, -0.5))
    hx, hy, R = j["head"][0], j["head"][1], j["R"]
    u = back(clamp((lt - 0.2) / 0.3))
    if u > 0:
        bx, by = hx + R * 1.2, hy - R * 1.6
        for k, r in enumerate((0.1, 0.16)): c.drawCircle(hx + R * (0.55 + 0.25 * k), hy - R * (0.95 + 0.25 * k), R * r * u, P(WHITE))
        c.drawOval(skia.Rect.MakeXYWH(bx - R * 0.9 * u, by - R * 0.6 * u, R * 1.8 * u, R * 1.2 * u), P(WHITE))
        c.drawOval(skia.Rect.MakeXYWH(bx - R * 0.9 * u, by - R * 0.6 * u, R * 1.8 * u, R * 1.2 * u), P(OUTL, stroke=4))
        rrect(c, bx - R * 0.25 * u, by - R * 0.3 * u, R * 0.5 * u, R * 0.55 * u, 6, (240, 238, 226))
        text(c, "GLUE", bx, by + R * 0.05 * u, F_CAP, R * 0.16 * u, (40, 70, 140))
    for i in range(3): sparkle(c, hx + (i - 1) * R * 1.1, hy - R * 1.45, 24 + 8 * math.sin(lt * 6 + i), clamp(lt / 0.3), YELLOW)


def d_stick(c, lt, d, t, cam):
    if lt > 0.3: pop_text(c, "STICKS!", 540, 560, lt - 0.3, 96, YELLOW, 0, -0.06)


def d_clean(c, lt, d, t, cam):
    if lt > 0.6: pop_text(c, "NO RIP!", 540, 560, lt - 0.6, 96, (120, 230, 130), 0, -0.06)


def d_why(c, lt, d, t, cam):
    j = put(SPENCER, c, cam, *SP, t, expr="smug", brow=4, arms=(20, 10, 150, 160), look=(0.6, -0.3))
    pop_text(c, "?", j["head"][0] + j["R"] * 1.15, j["head"][1] - j["R"] * 0.8, lt, 110, YELLOW, 0.15)


def d_scrap(c, lt, d, t, cam):
    u = back(clamp((lt - 0.4) / 0.25))
    if u > 0: chip(c, "ONLY SCRAP PAPER", 540, 560, 52 * u, bg=(30, 30, 40))


def d_1977(c, lt, d, t, cam):
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "1977", 540, 780, 64 * u, bg=(30, 30, 40))
    for i, city in enumerate(("DENVER", "TULSA", "TAMPA", "RICHMOND")):
        v = back(clamp((lt - 0.3 - i * 0.18) / 0.25))
        if v > 0: chip(c, city, 300 + (i % 2) * 480, 1180 + (i // 2) * 90, 40 * v, bg=(42, 98, 201))


def d_flop(c, lt, d, t, cam):
    x = lerp(-1.6, 1.8, clamp(lt / 1.6))
    put(LADY, c, cam, x, -0.4, t, expr="flat", walk=t * 1.6, arms=(20, 10, 20, 10), look=(1, 0))
    pop_text(c, "FLOP", 540, 820, lt, 150, (240, 90, 80), 0.4, -0.1)


def d_free(c, lt, d, t, cam):
    j = put(SPENCER, c, cam, -1.25, -1.35, t, expr="grin", talk=talk(lt, 0.4), arms=(20, 10, 100, 40), look=(0.6, 0))
    note2d(c, j["hand_r"][0] + 30 * j["s"], j["hand_r"][1] - 40 * j["s"], 110 * j["s"], 0.1)
    put(ART, c, cam, 1.25, -1.35, t, expr="grin", arms=(100, 40, 20, 10), look=(-0.6, 0))
    k = put(LADY, c, cam, 0.25, -0.1, t, expr="smile", arms=(60, 40, 20, 10), look=(-0.2, -0.2))
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "BOISE, 1978", 540, 760, 60 * u, bg=(30, 30, 40))


def d_90(c, lt, d, t, cam):
    j = put(LADY, c, cam, 0.0, -1.3, t, expr="happy_closed", arms=(150, 20, 150, 20), look=(0, -0.2), hop=abs(math.sin(t * 9)) * 10)
    n = int(round(lerp(0, 90, clamp((lt - 0.2) / 1.0))))
    pop_text(c, f"{n}%", 540, 560, lt, 170, (120, 230, 130), 0.1, -0.05)
    pop_text(c, "WANT IT!", 540, 700, lt, 70, WHITE, 0.9, -0.05)


def d_1980(c, lt, d, t, cam):
    u = back(clamp(lt / 0.25))
    if u > 0: chip(c, "1980", 540, 1010, 64 * u, bg=(30, 30, 40))
    for i in range(6):
        v = clamp((lt - 0.4 - i * 0.12) / 0.3)
        if v > 0: note2d(c, 140 + (i * 167) % 820, 1250 + (i % 2) * 140, 120 * back(v), (i % 3 - 1) * 0.2)


def d_desk(c, lt, d, t, cam):
    put(SPENCER, c, cam, -0.9, -1.4, t, expr="grin", arms=(20, 10, 150, 20), look=(0.5, -0.2))


def d_every(c, lt, d, t, cam):
    if lt > 0.3: pop_text(c, "EVERY DESK", 540, 560, lt - 0.3, 90, YELLOW, 0, -0.06)


def d_boss_end(c, lt, d, t, cam):
    j = put(BOSS, c, cam, *BOSS_O, t, expr="flat", arms=(20, 10, 20, 10), look=(-0.4, 0))


def d_fore(c, lt, d, t, cam):
    j = put(BOSS, c, cam, *BOSS_O, t, expr="flat" if t < T_FORE + 0.3 else "worried", arms=(20, 10, 20, 10), look=(0, -0.6), blink=False)
    if t > T_FORE:
        u = back(clamp((t - T_FORE) / 0.2)); R = j["R"]
        note2d(c, j["head"][0], j["head"][1] - R * 0.55, R * 0.75 * u, -0.12, "TOLD YA" if u > 0.9 else "")
    if lt > 1.2: pop_text(c, "...", j["head"][0] + j["R"] * 1.1, j["head"][1] - j["R"] * 0.9, lt - 1.2, 80, WHITE)


def d_spencer_laugh(c, lt, d, t, cam):
    laugh(SPENCER, c, cam, *SP_O, t, side=1)


# ------------------------------------------------------------------ shots
SHOTS = [
    S(0.0, "gluelab", STAND_C, L(peel=0.22), d_hook),
    S(wt(1, 0) - 0.05, "gluelab", STAND_C, PEEL(wt(1, 1), 0.7), d_peel),
    S(wt(1, 3) - 0.05, "office", BOSSC, L(notes=0), d_years),
    S(wt(2, 0) - 0.05, "gluelab", (([-1.0, 1.7, 2.6], [-1.6, 1.9, -3.3], 46), LAB_W[1]), L(), d_1968),
    S(wt(2, 2) - 0.05, "gluelab", SPC, L(), d_name),
    S(wt(2, 5) - 0.05, "gluelab", close(*SP, dist=3.4, side=0.3, h=1.35), L(), d_strong),
    S(wt(3, 0) - 0.05, "gluelab", CARD_C, PEEL(T_PEEL, 0.8), d_peel2),
    S(wt(4, 0) - 0.05, "office", BOSSC, L(), d_boss),
    S(wt(4, 2) - 0.05, "office", close(*BOSS_O, dist=3.8, side=-0.3), L(), d_boss_laugh),
    S(wt(5, 0) - 0.05, "office", OFF_W, L(), d_present),
    S(wt(5, 7) - 0.05, "office", BOSSC, L(), d_nobody),
    S(wt(6, 0) - 0.05, "church", (([-0.3, 1.6, 2.6], [-0.3, 1.5, -2.0], 48), ([-0.3, 1.55, 2.2], [-0.3, 1.45, -2.0], 48)), L(), d_1974),
    S(wt(6, 6) - 0.05, "church", ARTC, L(), d_art),
    S(wt(7, 0) - 0.05, "church", ARTC, L(), d_fall),
    S(wt(7, 6) - 0.05, "church", close(*ART_C, dist=2.4, side=-0.2), L(), d_argh),
    S(wt(8, 0) - 0.05, "church", ARTC, L(), d_idea),
    S(wt(8, 5) - 0.05, "church", BOOK, L(note=1, peel=0), d_stick),
    S(wt(8, 9) - 0.05, "church", BOOK, PEEL(wt(8, 10), 0.6, note=1), d_clean),
    S(wt(9, 0) - 0.05, "gluelab", SPC, L(stack=1), d_why),
    S(wt(9, 4) - 0.05, "gluelab", (([1.25, 1.65, -0.8], [1.0, 1.05, -2.4], 42), ([1.2, 1.6, -1.05], [1.0, 1.05, -2.4], 42)), L(stack=1), d_scrap),
    S(wt(10, 0) - 0.05, "store", STORE_W, L(label="PRESS 'N PEEL", stock=1, table=False), d_1977),
    S(wt(10, 5) - 0.05, "store", STORE_W, L(label="PRESS 'N PEEL", stock=1, table=False), d_flop),
    S(wt(11, 0) - 0.05, "store", STORE_W, L(label="FREE SAMPLES", stock=0.5, table=True), d_free),
    S(wt(11, 9) - 0.05, "store", close(0.0, -1.3, dist=3.0, side=0.2, h=1.3), L(label="FREE SAMPLES", stock=0.5, table=True), d_90),
    S(wt(12, 0) - 0.05, "store", (([0, 2.75, 2.2], [0, 2.5, -3.3], 50), ([0, 2.1, 3.3], [0, 1.5, -3.3], 50)), L(label="POST-IT NOTES", stock=1, table=False), d_1980),
    S(wt(13, 0) - 0.05, "office", OFF_W, lambda lt, d, t: dict(t=t, notes=round(clamp(lt / 1.2) * 0.6, 3)), d_desk),
    S(wt(13, 5) - 0.05, "office", (([0.1, 1.3, -1.2], [-0.15, 1.1, -2.9], 44), ([0.08, 1.28, -1.45], [-0.15, 1.1, -2.9], 44)), L(notes=1), d_every),
    S(wt(14, 0) - 0.05, "office", BOSSC, L(notes=1), d_boss_end),
    S(wt(14, 3) - 0.1, "office", close(*BOSS_O, dist=2.4, side=-0.25, h=1.45), L(notes=1), d_fore),
]


def d_fore2(c, lt, d, t, cam):
    sx, sy, s = place(cam, *BOSS_O, height=1.75)
    j = BOSS.draw(c, sx, sy, s, t, expr="worried", arms=(20, 10, 20, 10), look=(-0.5, 0)); j["s"] = s
    note2d(c, j["head"][0], j["head"][1] - j["R"] * 0.55, j["R"] * 0.75, -0.12, "TOLD YA")


SHOTS.append(S(TOTAL - 1.3, "office", OFF_W, L(notes=1), lambda c, lt, d, t, cam: (d_fore2(c, lt, d, t, cam), d_spencer_laugh(c, lt, d, t, cam))))
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("NOBODY WANTED THIS", "FOR 12 YEARS")


def overlay(c, t):
    a = 1 - seg(t, 4.6, 4.9)
    if a > 0:
        u = 1.0 + 0.04 * math.sin(t * 6)
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOKTXT[0], 0, 0, F_CAP, 74, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOKTXT[1], 0, 88, F_CAP, 86, YELLOW, a, stroke=14, scol=(10, 10, 14))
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
    bed = music.render("lofi", 96, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=11)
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
    sfx(wt(1, 1), "data-decrease-short", -14)
    sfx(wt(1, 3), "time-clock-fast", -20)
    sfx(wt(2, 6), "riser-1s-soft", -18)
    sfx(T_PEEL, "data-decrease-short", -12)
    sfx(wt(4, 2), "celebration-applause-small", -24)
    sfx(wt(5, 7), "tone-step-1", -18)
    sfx(wt(7, 2), "whoosh-medium-soft", -16)
    sfx(wt(8, 0), "shimmer-medium-bright", -16)
    sfx(wt(8, 5) + 0.3, "pop-medium-in", -12)
    sfx(wt(8, 10), "tone-ding-high", -16)
    sfx(wt(10, 6), "cinematic-slam-big", -16)
    sfx(wt(11, 9), "data-countup-short", -14)
    sfx(wt(12, 0) + 0.4, "celebration-popper", -16)
    for i in range(6): sfx(wt(12, 0) + 0.4 + i * 0.12, "pop-small-in", -14)
    sfx(T_FORE, "pop-large-in", -10)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep05_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=8)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep05.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
