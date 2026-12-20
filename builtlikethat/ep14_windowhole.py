"""Wait, That's Why?! #14 – Why airplane windows have a tiny hole (breather hole: pressure backup + no fog).   python3 ep14_windowhole.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep14_lines import LINES
from voice import narrate

NAME = "BLT14_WindowHole"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep14")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep14")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

PAX = Guy(hair="curly", hcol=(52, 36, 28), suit=(88, 140, 200), tie=None, collar=False, pants=(60, 64, 80), seed=171)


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
WIN = (0.0, 1.3, -1.07)                                 # hero window, middle pane centre
HOLE = (0.0, 1.13, -1.068)
OUTER = (0.0, 1.3, -1.11)
PAX_P = (0.8, -0.45)
HOLEC = (([0.0, 1.22, -0.42], [0.0, 1.2, -1.068], 40), ([0.0, 1.21, -0.52], [0.0, 1.19, -1.068], 40))
WINC = (([0.0, 1.28, -0.1], [0.0, 1.29, -1.07], 40), ([0.02, 1.28, -0.22], [0.0, 1.29, -1.07], 40))
WINA = (([0.6, 1.38, -0.42], [0.0, 1.3, -1.08], 40), ([0.5, 1.36, -0.5], [0.0, 1.3, -1.08], 40))
CABM = (([0.55, 1.45, 2.0], [0.4, 1.2, -1.0], 45), ([0.45, 1.45, 1.75], [0.4, 1.2, -1.0], 45))
CABW = (([0.5, 1.55, 2.8], [0.35, 1.25, -1.0], 50), ([0.4, 1.5, 2.4], [0.35, 1.25, -1.0], 50))
SKYC = (([4.0, 0.9, 9.5], [0.0, 0.0, 0.0], 45), ([2.6, 1.1, 8.2], [0.0, 0.0, 0.0], 45))
CAB = lambda **kw: L(**dict(dict(fog=0, shade=0), **kw))
PANE_X = {"in": -230, "mid": 0, "out": 230}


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


def pane(c, x, top, bot, w, col, a=1.0, glow=0.0, hole=False, crack=0.0):
    if glow > 0: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2 - 14, top - 14, x + w / 2 + 14, bot + 14), 20, 20), P((255, 170, 60), 0.45 * glow))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - w / 2, top, x + w / 2, bot), w / 2, w / 2)
    c.drawRRect(rr, P(col, a)); c.drawRRect(rr, P(INK, a, stroke=5))
    if hole:
        hy = bot - 90
        c.drawRect(skia.Rect.MakeLTRB(x - w / 2 - 3, hy - 9, x + w / 2 + 3, hy + 9), P((246, 242, 232)))
        c.drawLine(x - w / 2, hy - 9, x + w / 2, hy - 9, P(INK, stroke=4)); c.drawLine(x - w / 2, hy + 9, x + w / 2, hy + 9, P(INK, stroke=4))
    if crack > 0:
        k = clamp(crack)
        for i, (dx, dy) in enumerate(((-1, -1.4), (1, -1), (-0.6, 0.9), (0.8, 1.5), (0, -2))):
            c.drawLine(x, (top + bot) / 2, x + dx * 18 * k, (top + bot) / 2 + dy * 120 * k, P(INK, stroke=4))


def xsec(c, lt, t, ph):
    """cross-section card: CABIN | inner | middle (hole) | gap | outer | OUTSIDE.  ph: dict of phase times"""
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.5 * clamp(lt / 0.3)))
    u = back(clamp(lt / 0.3))
    if u <= 0: return
    c.save(); c.translate(540, 880); c.scale(u, u)
    W, H = 940, 880; top, bot = -330, 330
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 40, 40)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 12, -H / 2 + 14, W, H), 40, 40), P((0, 0, 0), 0.25))
    c.drawRRect(rr, P((246, 242, 232))); c.drawRRect(rr, P(INK, stroke=6))
    c.save(); c.clipRRect(rr, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeLTRB(-W / 2, -H / 2, PANE_X["in"] - 20, H / 2), P((255, 236, 200), 0.6))      # warm cabin
    c.drawRect(skia.Rect.MakeLTRB(PANE_X["out"] + 20, -H / 2, W / 2, H / 2), P((190, 220, 255), 0.7))     # cold sky
    c.restore()
    text(c, "CABIN", -360, -360, F_CAP, 40, (150, 100, 40)); text(c, "OUTSIDE", 360, -360, F_CAP, 40, (60, 100, 170))
    # air: dense in the cabin, thin outside, gap fills through the hole
    dots_field(c, -W / 2 + 20, PANE_X["in"] - 26, top, bot, 40, t, 3, (240, 150, 60), 0.75)
    dots_field(c, PANE_X["in"] + 20, PANE_X["mid"] - 20, top, bot, 26, t, 5, (240, 150, 60), 0.75)
    dots_field(c, PANE_X["out"] + 26, W / 2 - 20, top, bot, 6, t, 9, (90, 140, 220), 0.7)
    gap = clamp((t - ph.get("flow", 1e9)) / 2.0) if "flow" in ph else (1.0 if ph.get("gapfull") else 0.0)
    if gap > 0: dots_field(c, PANE_X["mid"] + 20, PANE_X["out"] - 20, top, bot, int(4 + 22 * gap), t, 11, (240, 150, 60), 0.75)
    if "flow" in ph and t > ph["flow"]:
        hy = bot - 90
        for i in range(4):
            k = ((t - ph["flow"]) * 1.4 + i / 4) % 1
            c.drawCircle(lerp(-60, 70, k), hy + 6 * math.sin(k * 9), 8, P((240, 150, 60)))
    vis = {k: clamp((t - ph.get("pop_" + k, -1)) / 0.2) for k in ("in", "mid", "out")}
    pane(c, PANE_X["in"], top + 40, bot - 40, 22, (230, 236, 244), vis["in"])
    pane(c, PANE_X["mid"], top, bot, 40, (200, 228, 250), vis["mid"], hole=vis["mid"] > 0.5, glow=ph.get("midglow", 0))
    pane(c, PANE_X["out"], top, bot, 44, (190, 222, 250), vis["out"], glow=ph.get("outglow", 0))
    for k, lbl, dy in (("in", "INNER · PLASTIC", 0), ("mid", "MIDDLE", 0), ("out", "OUTER", 0)):
        if vis[k] > 0.5: text(c, lbl, PANE_X[k], bot + 62 + dy, F_CAP, 34 if k == "in" else 40, INK, vis[k])
    if ph.get("holering") and t > ph["holering"]:
        k = back(clamp((t - ph["holering"]) / 0.25)); c.drawCircle(0, bot - 90, 46 * k, P((235, 170, 30), stroke=8))
    def arr(x, y, dx, col, a=1.0, w=12):
        c.drawLine(x, y, x + dx, y, P(col, a, stroke=w)); s_ = 1 if dx > 0 else -1
        p = skia.Path(); p.moveTo(x + dx + s_ * 18, y); p.lineTo(x + dx - s_ * 6, y - 16); p.lineTo(x + dx - s_ * 6, y + 16); p.close(); c.drawPath(p, P(col, a))
    if ph.get("push") and t > ph["push"]:
        k = clamp((t - ph["push"]) / 0.3); w = 6 * math.sin(t * 10)
        for y in (-200, -60, 80, 220): arr(PANE_X["in"] - 150, y, (90 + w) * k, (220, 90, 40), k)
    if ph.get("same") and t > ph["same"]:
        k = clamp((t - ph["same"]) / 0.3)
        for y in (-150, 120):
            arr(-130, y, 90 * k, (220, 90, 40), k); arr(130, y, -90 * k, (220, 90, 40), k)
        text(c, "=", 0, -250, F_CAP, 120, (40, 140, 70), k, stroke=12, scol=WHITE)
    if ph.get("load") and t > ph["load"]:
        k = clamp((t - ph["load"]) / 0.3); w = 6 * math.sin(t * 10)
        for y in (-220, -80, 60, 200): arr(PANE_X["mid"] + 40, y, (140 + w) * k, (220, 90, 40), k, 16)
    if ph.get("wait") and t > ph["wait"]:
        k = clamp((t - ph["wait"]) / 0.3)
        for i in range(3):
            z = ((t - ph["wait"]) * 0.8 + i / 3) % 1
            text(c, "z", -40 - 30 * z - i * 6, -200 - 120 * z, F_CAP, 40 + 20 * z, (90, 100, 130), k * (1 - z))
    c.restore()


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    ring(c, cam, HOLE, lt + 0.3, 0.02, YELLOW)
    if t > wt(0, 10) - 0.05: pop_text(c, "ON PURPOSE", 540, 1220, t - wt(0, 10) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_three(c, lt, d, t, cam):
    if t > wt(1, 5) - 0.05: pop_text(c, "1 PANE?", 540, 560, t - wt(1, 5) + 0.05, 100, WHITE, 0.0, -0.04)
    if t > wt(1, 10) - 0.25:
        for i, (z, lbl) in enumerate(((-1.03, "1"), (-1.07, "2"), (-1.11, "3"))):
            arrow_lbl(c, cam, (0.12, 1.5, z), lbl, t - wt(1, 10) + 0.25 - i * 0.12, YELLOW, 1, 64, dy=-i * 70)
    if t > wt(1, 10) - 0.05: pop_text(c, "3 PANES!", 540, 1220, t - wt(1, 10) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_inner(c, lt, d, t, cam):
    tap = t > wt(2, 8) - 0.2
    put(PAX, c, cam, *PAX_P, t, y=0.0, expr="smile" if not tap else "grin", sit=True, bob=False, look=(-0.9, -0.3),
        arms=(150 if tap else 20, 40 if tap else 10, 10, 10))
    if t > wt(2, 1) - 0.1: ring(c, cam, (0.0, 1.3, -1.03), t - wt(2, 1) + 0.1, 0.27, YELLOW); chip_in(c, "INNER PANE = PLASTIC", 560, t - wt(2, 1) + 0.1, 52)
    if t > wt(2, 9) - 0.05: pop_text(c, "SCRATCH GUARD", 540, 1220, t - wt(2, 9) + 0.05, 96, YELLOW, 0.0, -0.04)


PH3 = lambda: dict(pop_in=wt(3, 0) - 0.3, pop_out=wt(3, 3), pop_mid=wt(3, 7), holering=wt(3, 11))
PH_ALL = lambda **kw: dict(dict(pop_in=-9, pop_out=-9, pop_mid=-9), **kw)


def d_x3(c, lt, d, t, cam): xsec(c, lt, t, PH3())


def d_sky(c, lt, d, t, cam):
    if t > wt(4, 2) - 0.1: chip_in(c, "CRUISING HEIGHT", 560, t - wt(4, 2) + 0.1, 54)
    if t > wt(4, 10) - 0.05: pop_text(c, "AIR TOO THIN", 540, 1220, t - wt(4, 10) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_x5(c, lt, d, t, cam):
    xsec(c, lt, t, PH_ALL(push=wt(5, 8)))
    if t > wt(5, 4) - 0.1: chip_in(c, "PRESSURIZED CABIN", 300, t - wt(5, 4) + 0.1, 50)
    if t > wt(5, 13) - 0.05: pop_text(c, "PUSH!", 540, 1440, t - wt(5, 13) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_x6(c, lt, d, t, cam):
    xsec(c, lt, t, PH_ALL(flow=wt(6, 2), holering=wt(6, 1)))
    if t > wt(6, 8) - 0.05: pop_text(c, "AIR GETS IN THE GAP", 540, 1440, t - wt(6, 8) + 0.05, 80, YELLOW, 0.0, -0.04)


def d_x7(c, lt, d, t, cam):
    xsec(c, lt, t, PH_ALL(gapfull=True, same=wt(7, 4)))
    if t > wt(7, 12) - 0.05: pop_text(c, "SAME PRESSURE", 540, 1440, t - wt(7, 12) + 0.05, 96, YELLOW, 0.0, -0.04)


def d_x8(c, lt, d, t, cam):
    og = clamp((t - wt(8, 4)) / 0.3)
    xsec(c, lt, t, PH_ALL(gapfull=True, load=wt(8, 4), outglow=og, wait=wt(8, 11)))
    if t > wt(8, 5) - 0.1: chip_in(c, "OUTER: ALL THE LOAD", 300, t - wt(8, 5) + 0.1, 50, bg=(150, 70, 30))
    if t > wt(8, 12) - 0.05: pop_text(c, "MIDDLE: WAITS...", 540, 1440, t - wt(8, 12) + 0.05, 90, YELLOW, 0.0, -0.04)


def d_fail(c, lt, d, t, cam):
    if t > wt(9, 2) - 0.1: chip_in(c, "THE BACKUP", 560, t - wt(9, 2) + 0.1, 56)
    if t > wt(9, 8) - 0.05:
        k = clamp((t - wt(9, 8) + 0.05) / 0.25); sx, sy, ppm = cam.project(OUTER)
        for dx, dy in ((-0.06, -0.12), (0.07, -0.09), (-0.05, 0.1), (0.06, 0.14), (0.0, -0.2), (0.1, 0.02)):
            c.drawLine(sx, sy, sx + dx * ppm * k, sy + dy * ppm * k, P(WHITE, 0.95, stroke=5)); c.drawLine(sx, sy, sx + dx * ppm * k, sy + dy * ppm * k, P(INK, 0.8, stroke=2))
        pop_text(c, "OUTER FAILS", 540, 1220, t - wt(9, 8) + 0.05, 96, (255, 110, 90), 0.0, -0.04) if t < wt(9, 10) else None
    if t > wt(9, 10) - 0.15:
        ring(c, cam, WIN, t - wt(9, 10) + 0.15, 0.2, (120, 230, 140))
        pop_text(c, "MIDDLE TAKES OVER", 540, 1220, t - wt(9, 10) + 0.05, 84, (140, 255, 170), 0.0, -0.04)


FOG10 = lambda t: clamp((t - wt(10, 1)) / 1.2) * (1 - clamp((t - wt(10, 9)) / 1.6))


def d_fog(c, lt, d, t, cam):
    if wt(10, 1) < t < wt(10, 8): chip_in(c, "NO HOLE → FOG", 560, t - wt(10, 1), 54, bg=(110, 60, 60))
    if t > wt(10, 8):
        chip_in(c, "HOLE → MOISTURE OUT ✓", 560, t - wt(10, 8), 50, bg=(40, 110, 60))
        sx, sy, ppm = cam.project(HOLE)
        for i in range(6):
            k = ((t - wt(10, 8)) * 0.9 + i / 6) % 1
            c.drawCircle(sx + math.sin(k * 7 + i) * 18, sy + 20 - k * 140, 6 + 6 * k, P((235, 245, 255), 0.8 * (1 - k)))
    if t > wt(10, 15) - 0.05: pop_text(c, "NO FOG. NO FROST.", 540, 1220, t - wt(10, 15) + 0.05, 90, YELLOW, 0.0, -0.04)


def d_view(c, lt, d, t, cam):
    put(PAX, c, cam, *PAX_P, t, y=0.0, expr="grin", sit=True, bob=False, look=(-0.9, -0.3), arms=(10, 10, 20, 10))
    if t > wt(11, 7) - 0.1: ring(c, cam, WIN, t - wt(11, 7) + 0.1, 0.3, YELLOW)
    if t > wt(11, 9) - 0.05: pop_text(c, "35,000 FT", 540, 560, t - wt(11, 9) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_end(c, lt, d, t, cam):
    ring(c, cam, HOLE, lt, 0.02, YELLOW)
    if t > wt(12, 3) - 0.05: pop_text(c, "FIND THE HOLE", 540, 1220, t - wt(12, 3) + 0.05, 110, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
SHOTS = [
    S(0.0, "cabin", HOLEC, CAB(), d_hook),
    S(wt(1, 0) - 0.05, "cabin", WINA, CAB(), d_three),
    S(wt(2, 0) - 0.05, "cabin", CABM, CAB(), d_inner),
    S(wt(3, 0) - 0.05, "cabin", CABW, CAB(), d_x3),
    S(wt(4, 0) - 0.05, "sky", SKYC, L(), d_sky),
    S(wt(5, 0) - 0.05, "cabin", CABW, CAB(), d_x5),
    S(wt(6, 0) - 0.05, "cabin", CABM, CAB(), d_x6),
    S(wt(7, 0) - 0.05, "cabin", CABW, CAB(), d_x7),
    S(wt(8, 0) - 0.05, "cabin", CABM, CAB(), d_x8),
    S(wt(9, 0) - 0.05, "cabin", WINA, CAB(), d_fail),
    S(wt(10, 0) - 0.05, "cabin", WINC, CAB(fog=FOG10), d_fog),
    S(wt(11, 0) - 0.05, "cabin", CABW, CAB(), d_view),
    S(wt(12, 0) - 0.05, "cabin", HOLEC, CAB(), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY IS THERE", "A HOLE IN IT?")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=37)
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
    sfx(wt(0, 10), "pop-medium-in", -10)
    sfx(wt(1, 10), "tone-ding-high", -12)
    sfx(wt(2, 9), "pop-medium-in", -12)
    sfx(wt(3, 11), "shimmer-medium-bright", -12)
    sfx(wt(4, 10), "pop-medium-in", -12)
    sfx(wt(5, 13), "cinematic-slam-big", -18)
    sfx(wt(6, 8), "pop-small-in", -10)
    sfx(wt(7, 12), "tone-ding-high", -12)
    sfx(wt(8, 12), "pop-medium-in", -12)
    sfx(wt(9, 8), "cinematic-slam-big", -16)
    sfx(wt(9, 12), "shimmer-medium-bright", -12)
    sfx(wt(10, 15), "pop-medium-in", -10)
    sfx(wt(11, 9), "data-countup-short", -14)
    sfx(wt(12, 3), "cinematic-slam-big", -18)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep14_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep14.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
