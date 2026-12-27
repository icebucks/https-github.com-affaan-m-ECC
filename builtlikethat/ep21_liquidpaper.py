"""Wait, That's Why?! #21 – Liquid Paper: fired over her own invention (Bette Nesmith Graham).   python3 ep21_liquidpaper.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep21_lines import LINES
from voice import narrate

NAME = "BLT21_LiquidPaper"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep21")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep21")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

BETTE = Guy(hair="long", hcol=(92, 56, 36), suit=(206, 74, 92), dress=True, collar=False, seed=331)
BOSS = Guy(hair="bald", hcol=(110, 96, 84), suit=(70, 74, 88), mustache=True, tie=(40, 90, 60), seed=333)
PAINTER = Guy(hair="cap", hcol=(238, 238, 232), suit=(236, 236, 230), tie=None, seed=335)
SON = Guy(hair="flat", hcol=(80, 52, 36), suit=(86, 146, 96), tie=None, seed=337)
SEC1 = Guy(hair="long", hcol=(222, 178, 96), suit=(92, 150, 200), dress=True, collar=False, seed=339)
SEC2 = Guy(hair="long", hcol=(168, 78, 44), suit=(232, 176, 70), dress=True, collar=False, glasses=True, seed=341)
SUIT = Guy(hair="side", hcol=(60, 52, 48), suit=(38, 56, 104), tie=(200, 200, 210), glasses=True, seed=343)
GIL = Guy(hair="side", hcol=(150, 146, 142), suit=(58, 62, 72), tie=(60, 120, 190), seed=345)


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



def card_base(c, lt, W=900, H=900, cy=900):
    c.drawRect(skia.Rect.MakeWH(1080, 1920), P((10, 14, 20), 0.5 * clamp(lt / 0.3)))
    u = back(clamp(lt / 0.3))
    if u <= 0: return False
    c.save(); c.translate(540, cy); c.scale(u, u)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2 + 12, -H / 2 + 14, W, H), 40, 40), P((0, 0, 0), 0.25))
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-W / 2, -H / 2, W, H), 40, 40)
    c.drawRRect(rr, P((246, 242, 232))); c.drawRRect(rr, P(INK, stroke=6))
    return True


# ------------------------------------------------------------------ layout
RED_, GRN, NAVY = (255, 100, 80), (120, 220, 120), (31, 58, 104)
DESK = (([0.08, 1.55, 3.7], [0.02, 1.2, -1.0], 47), ([0.0, 1.47, 3.4], [0.02, 1.17, -1.0], 47))
DESKR = (([-0.25, 1.5, 3.3], [-0.02, 1.17, -1.0], 47), ([-0.1, 1.47, 3.05], [-0.02, 1.17, -1.0], 47))
PAGE = (([0.28, 1.36, -0.3], [0.2, 1.22, -1.3], 46), ([0.22, 1.33, -0.42], [0.2, 1.22, -1.3], 46))
BOT = (([-0.1, 0.98, -0.3], [-0.3, 0.88, -0.95], 38), ([-0.28, 0.96, -0.4], [-0.32, 0.88, -0.95], 38))
BANKC = (([0.2, 1.7, 3.6], [0.0, 1.65, -2.0], 46), ([0.1, 1.7, 3.2], [0.0, 1.7, -2.0], 46))
KIT = (([-0.1, 1.55, 1.5], [-0.22, 1.2, -2.5], 44), ([-0.15, 1.5, 1.2], [-0.2, 1.2, -2.5], 44))
GAR = (([1.6, 1.6, 0.8], [1.6, 1.15, -3.0], 48), ([1.65, 1.55, 0.5], [1.65, 1.15, -3.0], 48))
LINEC = (([0.6, 2.0, 1.4], [0.0, 0.8, -2.2], 50), ([0.2, 1.75, 1.0], [0.0, 0.85, -2.2], 50))
BR = 6


def bills(c, t, a=1.0, n=16, seed=3):
    R = random.Random(seed)
    for i in range(n):
        x = R.random() * 1080; v = 420 + 260 * R.random(); y = (R.random() * 2100 + t * v) % 2100 - 90
        c.save(); c.translate(x + 40 * math.sin(t * 2 + i), y); c.rotate(25 * math.sin(t * 2.4 + i * 1.7)); c.scale(1, 0.55 + 0.45 * abs(math.cos(t * 3 + i)))
        r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-62, -31, 124, 62), 8, 8); c.drawRRect(r, P((120, 190, 120), a)); c.drawRRect(r, P((38, 92, 52), a, stroke=5)); c.drawCircle(0, 0, 18, P((38, 92, 52), a, stroke=4)); text(c, "$", 0, 11, F_CAP, 30, (38, 92, 52), a); c.restore()


def stamp(c, s, t0, t, y=1200, size=130, w=620):
    if t < t0: return
    k = back(clamp((t - t0) / 0.2)); z = 1 + 0.8 * (1 - clamp((t - t0) / 0.15))
    c.save(); c.translate(540, y); c.rotate(-8); c.scale(k * z, k * z); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2, -88, w, 160), 18, 18)
    c.drawRRect(r, P((255, 250, 240), 0.93)); c.drawRRect(r, P((200, 40, 36), stroke=12)); text(c, s, 0, 36, F_CAP, size, (200, 40, 36)); c.restore()


def bottle2d(c, p, s):
    c.save(); c.translate(*p); c.scale(s, s); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-9, -62, 9, -22), 5, 5), P((24, 26, 30)))
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-22, -24, 22, 26), 9, 9); c.drawRRect(r, P(WHITE)); c.drawRRect(r, P(INK, stroke=5)); c.drawRect(skia.Rect.MakeLTRB(-20, -8, 20, 12), P((47, 111, 176))); c.restore()


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    put(BETTE, c, cam, -0.6, -0.3, t, h=1.62, expr="shock" if t > 0.6 else "worried", look=(0.6, -0.1), arms=(20, 20, 30, 110))
    put(BOSS, c, cam, 0.62, -0.35, t, h=1.78, expr="angry", brow=BR, look=(-0.6, 0.1), arms=(80 + 4 * math.sin(t * 14), 5, 20, 20), talk=talk(t))
    stamp(c, "FIRED", wt(0, 3) - 0.05, t, y=1250)


def d_million(c, lt, d, t, cam):
    bills(c, t, a=min(1, lt * 4))
    v = 47.5 * ease(seg(t, wt(1, 0), wt(1, 6)))
    k = back(clamp(lt / 0.25)); c.save(); c.translate(540, 1230); c.scale(k, k); text(c, f"${v:.1f} MILLION", 0, 80, F_CAP, 118, YELLOW, 1, stroke=20, scol=(10, 10, 14)); c.restore()


def d_types(c, lt, d, t, cam):
    put(BETTE, c, cam, -0.62, -0.5, t, h=1.62, expr="flat", look=(0.6, 0.3), arms=(20, 20, 60 + 8 * math.sin(t * 22), 50 + 8 * math.sin(t * 19)))
    if t > wt(2, 2) - 0.1: chip_in(c, "THE 1950s", 400, t - wt(2, 2) + 0.1, 72, bg=NAVY)
    if t > wt(2, 4) - 0.1: chip_in(c, "BETTE NESMITH · SECRETARY", 500, t - wt(2, 4) + 0.1, 46)


def d_typo(c, lt, d, t, cam):
    x, y, ppm = cam.project((0.15, 1.109, -1.32)); u = back(clamp((t - wt(2, 10) + 0.05) / 0.25))
    if u > 0: c.drawOval(skia.Rect.MakeXYWH(x - 0.15 * ppm * u, y - 0.045 * ppm * u, 0.3 * ppm * u, 0.09 * ppm * u), P(RED_, stroke=10))
    if t > wt(2, 10) - 0.05: pop_text(c, "1 TYPO", 540, 250, t - wt(2, 10) + 0.05, 130, RED_, 0.0, -4)
    if t > wt(2, 11) - 0.05: pop_text(c, "= START OVER", 540, 395, t - wt(2, 11) + 0.05, 104, YELLOW, 0.0, -3)


def painter(c, cam, t, up):
    j = put(PAINTER, c, cam, 0.62, -0.9, t, h=1.7, expr="smile", look=(-0.5, -0.4), arms=(lerp(30, 118, up) + 6 * math.sin(t * 8) * up, lerp(40, 30, up), 20, 20)); h = j["hand_l"]; s = j["s"]
    c.save(); c.translate(*h); c.rotate(-25 + 8 * math.sin(t * 8) * up); c.drawLine(0, 20 * s, 0, -70 * s, P(INK, stroke=16 * s)); c.drawLine(0, 20 * s, 0, -70 * s, P((205, 150, 90), stroke=9 * s))
    r = skia.Rect.MakeLTRB(-17 * s, -112 * s, 17 * s, -68 * s); c.drawRect(r, P((242, 193, 78) if t > wt(3, 17) + 0.35 else (39, 74, 126))); c.drawRect(r, P(INK, stroke=4 * s)); c.restore()


def d_paint1(c, lt, d, t, cam):
    painter(c, cam, t, 0.0 if t < wt(3, 9) else 0.3)
    put(BETTE, c, cam, -0.62, -0.75, t, h=1.62, expr="flat" if t < wt(3, 9) else "shock", look=(0.4, -0.5), arms=(20, 20, 20, 20))
    if t > wt(3, 3) - 0.1: chip_in(c, "AT HER BANK", 230, t - wt(3, 3) + 0.1, 60, bg=NAVY)
    if t > wt(3, 9) - 0.05: pop_text(c, "OOPS!", 540, 1270, t - wt(3, 9) + 0.05, 130, RED_, 0.0, -4)


def d_paint2(c, lt, d, t, cam):
    painter(c, cam, t, 1.0); put(BETTE, c, cam, -0.62, -0.75, t, h=1.62, expr="grin" if t > wt(3, 17) else "shock", look=(0.4, -0.5), arms=(20, 20, 40, 120) if t > wt(3, 17) else (20, 20, 20, 20))
    if t > wt(3, 17) - 0.05: pop_text(c, "JUST PAINT OVER IT", 540, 1270, t - wt(3, 17) + 0.05, 92, YELLOW, 0.0, -3)


def d_kitchen(c, lt, d, t, cam):
    put(BETTE, c, cam, -0.68, -1.9, t, h=1.62, expr="smile", look=(0.6, 0.2), arms=(20, 20, 70, 30))
    if t > wt(4, 3) - 0.1: chip_in(c, "WHITE PAINT", 420, t - wt(4, 3) + 0.1, 62)
    if t > wt(4, 7) - 0.05: pop_text(c, "IN HER KITCHEN", 540, 1270, t - wt(4, 7) + 0.05, 106, YELLOW, 0.0, -3)


def d_polish(c, lt, d, t, cam):
    if t > wt(4, 12) - 0.05: pop_text(c, "NAIL POLISH BOTTLE", 540, 420, t - wt(4, 12) + 0.05, 88, YELLOW, 0.0, -3)


def d_dab(c, lt, d, t, cam):
    if t > wt(5, 4) - 0.05:
        x, y, ppm = cam.project((0.163, 1.109, -1.32))
        for k in range(10): a = k * 0.628 + t; r1 = 150 + 30 * math.sin(t * 6 + k); c.drawLine(x + r1 * 1.5 * math.cos(a), y + r1 * math.sin(a), x + (r1 + 46) * 1.5 * math.cos(a), y + (r1 + 46) * math.sin(a), P(YELLOW, 0.9, stroke=9))
        pop_text(c, "GONE!", 540, 270, t - wt(5, 4) + 0.05, 150, GRN, 0.0, -4)


def d_want(c, lt, d, t, cam):
    j = put(BETTE, c, cam, 0.0, -0.9, t, h=1.62, expr="grin", look=(0, 0), arms=(20, 20, 40, 130)); bottle2d(c, j["hand_r"], j["s"] * 1.3)
    put(SEC1, c, cam, -0.66, -0.2, t, h=1.6, expr="shock", look=(0.6, 0.1), arms=(20, 20, 75 + 8 * math.sin(t * 9), 20)); put(SEC2, c, cam, 0.68, -0.2, t, h=1.6, expr="shock", look=(-0.6, 0.1), arms=(75 + 8 * math.sin(t * 8), 20, 20, 20))
    if t > wt(6, 3) - 0.05: pop_text(c, "ME TOO!", 540, 400, t - wt(6, 3) + 0.05, 130, YELLOW, 0.0, -4)


def d_son(c, lt, d, t, cam):
    j = put(SON, c, cam, 1.22, -2.0, t, h=1.5, expr="tired" if t > wt(6, 15) else "smile", look=(0.5, 0.3), arms=(20, 20, 70 + 14 * math.sin(t * 9), 40)); bottle2d(c, j["hand_r"], j["s"] * 1.1)
    if t > wt(6, 7) - 0.1: chip_in(c, "HER SON", 420, t - wt(6, 7) + 0.1, 60, bg=NAVY)
    if t > wt(6, 15) - 0.05: pop_text(c, "$1 AN HOUR", 540, 1270, t - wt(6, 15) + 0.05, 124, YELLOW, 0.0, -3)


def d_ibm(c, lt, d, t, cam):
    n = t > wt(7, 7) - 0.05
    j = put(BETTE, c, cam, -0.6, -0.4, t, h=1.62, expr="sad" if n else "grin", look=(0.6, -0.1), arms=(20, 20, 75, 30)); bottle2d(c, j["hand_r"], j["s"] * 1.3)
    put(SUIT, c, cam, 0.62, -0.4, t, h=1.8, expr="smug" if not n else "flat", look=(-0.6, 0.2), arms=(20, 20, 20, 20) if not n else (60 + 14 * math.sin(t * 16), 80, 20, 20))
    if t > wt(7, 4) - 0.1: chip_in(c, "IBM", 420, t - wt(7, 4) + 0.1, 84, x=770, bg=NAVY)
    if n: pop_text(c, "NO.", 540, 1250, t - wt(7, 7) + 0.05, 190, RED_, 0.0, -4)


def d_job(c, lt, d, t, cam):
    put(BETTE, c, cam, -0.6, -0.3, t, h=1.62, expr="shock" if t > wt(8, 5) - 0.1 else "worried", look=(0.6, -0.1), arms=(20, 20, 30, 110)); put(BOSS, c, cam, 0.62, -0.35, t, h=1.78, expr="angry", brow=BR, look=(-0.6, 0.1), arms=(80 + 4 * math.sin(t * 14), 5, 20, 20), talk=talk(t))
    stamp(c, "FIRED", wt(8, 5) - 0.05, t, y=1250)


def d_allin(c, lt, d, t, cam):
    j = put(BETTE, c, cam, 1.28, -2.0, t, h=1.66, expr="grin", look=(0.2, -0.1), arms=(60, 100, 40, 135)); bottle2d(c, j["hand_r"], j["s"] * 1.2)
    if t > wt(9, 3) - 0.05: pop_text(c, "ALL IN!", 540, 1270, t - wt(9, 3) + 0.05, 150, YELLOW, 0.0, -4)


def d_25(c, lt, d, t, cam):
    if t > wt(10, 1) - 0.1: chip_in(c, "1975", 330, t - wt(10, 1) + 0.1, 84, bg=NAVY)
    if t > wt(10, 5) - 0.1:
        v = int(25e6 * ease(seg(t, wt(10, 5) - 0.1, wt(10, 6) + 0.3))); k = back(clamp((t - wt(10, 5) + 0.1) / 0.25))
        c.save(); c.translate(540, 1230); c.scale(k, k); text(c, f"{v:,}", 0, 0, F_CAP, 142, YELLOW, 1, stroke=22, scol=(10, 10, 14)); c.restore()
    if t > wt(10, 9) - 0.1: chip_in(c, "BOTTLES A YEAR", 1300, t - wt(10, 9) + 0.1, 56)


def d_gillette(c, lt, d, t, cam):
    bills(c, t, a=min(1, lt * 4), n=12, seed=8)
    j = put(BETTE, c, cam, -0.58, -0.4, t, h=1.62, expr="grin", look=(0.5, 0), arms=(40, 130, 60, 40)); put(GIL, c, cam, 0.6, -0.4, t, h=1.78, expr="grin", look=(-0.5, 0), arms=(60, 40, 20, 20))
    if t > wt(11, 1) - 0.1: chip_in(c, "GILLETTE · 1979", 400, t - wt(11, 1) + 0.1, 62, bg=NAVY)
    if t > wt(11, 4) - 0.05: pop_text(c, "SOLD!", 540, 1260, t - wt(11, 4) + 0.05, 160, GRN, 0.0, -4)


def d_label(c, lt, d, t, cam):
    if t > wt(11, 9) - 0.05: pop_text(c, "LIQUID PAPER", 540, 420, t - wt(11, 9) + 0.05, 124, YELLOW, 0.0, -3)


def d_end(c, lt, d, t, cam):
    if t > wt(12, 2) - 0.05 and t < wt(12, 5): pop_text(c, "ERASE", 540, 640, t - wt(12, 2) + 0.05, 120, RED_, 0.0, -3); c.drawLine(330, 602, 330 + 420 * seg(t, wt(12, 2) + 0.2, wt(12, 2) + 0.45), 588, P(WHITE, stroke=16))
    if t > wt(12, 7) - 0.05: pop_text(c, "PAINT OVER IT", 540, 640, t - wt(12, 7) + 0.05, 108, YELLOW, 0.0, -3)


# ------------------------------------------------------------------ shots
def rub(a, b): return lambda t: 1.0 if a < t < b else 0.0


SHOTS = [
    S(0.0, "typedesk", DESK, L(page=0), d_hook),
    S(wt(1, 0) - 0.05, "typedesk", BOT, L(lab=0), d_million),
    S(wt(2, 0) - 0.05, "typedesk", DESKR, L(page=0, type=1, bot=False), d_types),
    S(wt(2, 8) - 0.05, "typedesk", PAGE, L(page=0, bot=False, type=lambda t: 1 if t < wt(2, 10) else 0), d_typo),
    S(wt(3, 0) - 0.05, "bankwindow", BANKC, L(sign=0), d_paint1),
    S(wt(3, 14) - 0.05, "bankwindow", BANKC, L(sign=lambda t: 0 if t < wt(3, 16) else 1 if t < wt(3, 17) + 0.35 else 2), d_paint2),
    S(wt(4, 0) - 0.05, "kitchen", KIT, L(blend=True), d_kitchen),
    S(wt(4, 8) - 0.05, "typedesk", BOT, L(lab=0, lift=lambda t: 0.16 * (1 - seg(t, wt(4, 13), wt(4, 14)))), d_polish),
    S(wt(5, 0) - 0.05, "typedesk", PAGE, L(page=lambda t: 0 if t < wt(5, 2) + 0.1 else 1 if t < wt(5, 4) - 0.05 else 2, dab=lambda t: seg(t, wt(5, 0), wt(5, 2)) * (1 - seg(t, wt(5, 3), wt(5, 4) + 0.1)), rub=rub(wt(5, 2), wt(5, 3))), d_dab),
    S(wt(6, 0) - 0.05, "typedesk", DESK, L(page=2, bot=False), d_want),
    S(wt(6, 6) - 0.05, "garage", GAR, L(calendar=False, bottles=lambda t: int(8 + 16 * seg(t, wt(6, 6), wt(6, 17)))), d_son),
    S(wt(7, 0) - 0.05, "typedesk", DESKR, L(page=2, bot=False), d_ibm),
    S(wt(8, 0) - 0.05, "typedesk", DESK, L(page=2), d_job),
    S(wt(9, 0) - 0.05, "garage", GAR, L(calendar=False, bottles=24), d_allin),
    S(wt(10, 0) - 0.05, "bottleline", LINEC, L(), d_25),
    S(wt(11, 0) - 0.05, "typedesk", DESK, L(page=2, lab=1), d_gillette),
    S(wt(11, 5) - 0.05, "typedesk", BOT, L(lab=1), d_label),
    S(wt(12, 0) - 0.05, "typedesk", PAGE, L(page=lambda t: 0 if t < wt(12, 6) else 1 if t < wt(12, 7) + 0.15 else 2, lab=1, dab=lambda t: seg(t, wt(12, 4), wt(12, 6)) * (1 - seg(t, wt(12, 7), wt(12, 8) + 0.1)), rub=rub(wt(12, 6), wt(12, 7))), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("FIRED FOR THIS.", "SOLD IT FOR $47M")


def overlay(c, t):
    a = 1 - seg(t, 4.9, 5.2)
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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=71)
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
    for l_, w_, n_, g_ in ((0, 3, "cinematic-slam-big", -8), (1, 6, "tone-ding-high", -8), (2, 2, "pop-small-in", -14), (2, 10, "boom-hit-medium", -10), (2, 11, "pop-medium-in", -12),
                           (3, 9, "pop-medium-in", -10), (3, 17, "shimmer-medium-bright", -12), (4, 3, "pop-small-in", -14), (4, 7, "pop-medium-in", -12), (4, 12, "pop-medium-in", -12), (5, 2, "whoosh-medium-soft", -10),
                           (5, 4, "tone-ding-high", -8), (6, 3, "pop-medium-in", -10), (6, 15, "pop-medium-in", -12), (7, 4, "pop-small-in", -12), (7, 7, "boom-hit-medium", -8), (8, 5, "cinematic-slam-big", -8),
                           (9, 3, "riser-2s-soft", -14), (10, 5, "time-clock-fast", -14), (10, 7, "tone-ding-high", -10), (11, 4, "cinematic-slam-big", -12), (11, 9, "shimmer-medium-bright", -10), (12, 7, "tone-ding-high", -10)):
        sfx(wt(l_, w_), n_, g_)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [0.0] + [s.t0 + 0.45 for s in sorted(SHOTS, key=lambda s: s.t0)][1:]
        if len(sys.argv) > 2: ts = [float(x) for x in sys.argv[2:]]
        only = {int(round(t * FPS)) for t in ts}
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep21_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep21.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
