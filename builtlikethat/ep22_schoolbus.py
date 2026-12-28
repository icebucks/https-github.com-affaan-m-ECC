"""Wait, That's Why?! #22 – Why school buses are yellow (it is about the letters).   python3 ep22_schoolbus.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep22_lines import LINES
from voice import narrate

NAME = "BLT22_SchoolBus"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep22")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep22")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

GIRL = Guy(hair="long", hcol=(150, 84, 44), suit=(226, 92, 120), dress=True, collar=False, seed=351)
BOY = Guy(hair="curly", hcol=(52, 38, 32), suit=(72, 150, 210), tie=None, collar=False, seed=353)
CYR = Guy(hair="side", hcol=(120, 112, 104), suit=(92, 78, 64), tie=(150, 50, 44), glasses=True, seed=355)
MAN1 = Guy(hair="bald", hcol=(110, 96, 84), suit=(70, 74, 88), mustache=True, tie=(60, 120, 190), seed=357)
MAN2 = Guy(hair="flat", hcol=(66, 48, 36), suit=(86, 110, 84), tie=(232, 176, 70), seed=359)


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
RED_, GRN, NAVY = (255, 100, 80), (120, 220, 120), (38, 56, 104)
YB = "#f5a800"
FRONT = (([1.0, 1.75, 6.3], [0.08, 1.72, -1], 44), ([0.75, 1.7, 5.7], [0.05, 1.72, -1], 44))
SIGN = (([0.7, 2.2, 5.2], [0.0, 2.3, -1.2], 40), ([0.45, 2.25, 4.75], [0.0, 2.33, -1.2], 40))
ENDC = (([1.1, 1.75, 7.4], [0.42, 1.72, -1], 44), ([0.95, 1.7, 7.0], [0.42, 1.72, -1], 44))
SIGNB = (([-0.7, 2.2, 5.2], [0.0, 2.3, -1.2], 40), ([-0.5, 2.25, 4.75], [0.0, 2.33, -1.2], 40))
CART = (([0.3, 1.6, 9.4], [0.15, 1.3, 0], 43), ([0.2, 1.55, 8.9], [0.15, 1.3, 0], 43))
ROOM = (([0.1, 1.75, 4.6], [0.0, 1.6, -2.4], 46), ([0.0, 1.7, 4.25], [0.0, 1.6, -2.4], 46))
WALL = (([0.35, 2.0, 2.9], [0.0, 2.05, -2.8], 44), ([0.15, 2.05, 2.6], [0.0, 2.1, -2.8], 44))
ROWC = (([1.2, 4.6, 9.0], [0.2, 1.6, -4], 46), ([0.8, 4.2, 8.0], [0.2, 1.6, -4], 46))


def zin(t0, z0=-9.0, z1=0.0, d=1.0):
    return lambda t: lerp(z0, z1, 1 - (1 - clamp((t - t0) / d)) ** 3)


def kids(c, cam, t, e1="smile", e2="smile", z=1.7, x1=-0.36, x2=0.98, up=False, look=(0, -0.2)):
    a = (20, 20, 150 + 14 * math.sin(t * 9), 160) if up else (20, 20, 20, 20)
    put(GIRL, c, cam, x1, z, t, h=1.0, expr=e1, look=look, arms=a); put(BOY, c, cam, x2, z - 0.1, t + 1, h=1.05, expr=e2, look=look, arms=(a[2], a[3], a[0], a[1]) if up else a)


def sign_box(cam, z=-1.22):
    x0, y0, _ = cam.project((-1.06, 2.84, z)); x1, y1, _ = cam.project((1.06, 2.40, z)); return x0, y0, x1, y1


def frame_sign(c, cam, lt, col):
    u = back(clamp(lt / 0.25))
    if u <= 0: return
    x0, y0, x1, y1 = sign_box(cam); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; w, h = (x1 - x0) / 2 + 22, (y1 - y0) / 2 + 26; k = u * (1 + 0.03 * math.sin(lt * 9))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(cx - w * k, cy - h * k, cx + w * k, cy + h * k), 26, 26), P(col, stroke=13))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    kids(c, cam, t, "grin", "grin", up=t > 0.7)
    if t > wt(0, 6) - 0.05: pop_text(c, "NOT CUTE!", 540, 1220, t - wt(0, 6) + 0.05, 124, RED_, 0.0, -4)


def d_letters(c, lt, d, t, cam):
    if t > wt(0, 10) - 0.05: frame_sign(c, cam, t - wt(0, 10) + 0.05, RED_)
    if t > wt(0, 12) - 0.05: pop_text(c, "THE LETTERS!", 540, 1220, t - wt(0, 12) + 0.05, 116, YELLOW, 0.0, -3)


COLS = [(wt(1, 0) - 0.05, "#2c5fa8", None, None), (wt(1, 11) - 0.05, "#2f8a4c", "GREEN", GRN), (wt(1, 12) - 0.05, "#f3f1ea", "WHITE", WHITE), (wt(1, 14) - 0.05, "#c9302a", "RED", RED_)]


def col30(t):
    k = COLS[0][1]
    for ts, h, _, _ in COLS:
        if t >= ts: k = h
    return k


def d_any(c, lt, d, t, cam):
    kids(c, cam, t, "shock" if t > wt(1, 14) else "smile", "shock" if t > wt(1, 14) else "smile")
    if t > wt(1, 2) - 0.1: chip_in(c, "THE 1930s", 260, t - wt(1, 2) + 0.1, 78, bg=NAVY)
    if wt(1, 9) - 0.05 < t < wt(1, 11) - 0.05: pop_text(c, "ANY COLOR", 540, 1220, t - wt(1, 9) + 0.05, 124, YELLOW, 0.0, -3)
    for i, (ts, _, s, col) in enumerate(COLS):
        if s and ts <= t < (COLS[i + 1][0] if i + 1 < len(COLS) else 1e9): pop_text(c, s, 540, 1220, t - ts, 140, col, 0.0, -4 + 3 * i)


def cart_x(t): return lerp(-0.95, -0.35, (t - wt(2, 0)) / 3.3)


def d_cart(c, lt, d, t, cam):
    X = cart_x(t); _, ry, _ = cam.project((X - 0.85, 1.24, 0.5))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, 0, 1300, ry))                      # legs stay hidden behind the cart's side
    for G, dx, e in ((GIRL, -1.35, "smile"), (BOY, -0.45, "open_wide")): put(G, c, cam, X + dx, 0.2, t, h=1.15, y=0.62 + 0.02 * abs(math.sin(t * 6)), expr=e, look=(0.5, 0), arms=(20, 20, 60, 90))
    c.restore()
    if t > wt(2, 8) - 0.1: chip_in(c, "THE SCHOOL \"BUS\"", 300, t - wt(2, 8) + 0.1, 62, bg=NAVY)
    if t > wt(2, 8) + 0.1: pop_text(c, "1 HORSEPOWER", 540, 470, t - wt(2, 8) - 0.1, 104, YELLOW, 0.0, -3)


def d_room(c, lt, d, t, cam):
    put(MAN1, c, cam, -0.78, -0.9, t, expr="flat", look=(0.6, 0), arms=(20, 20, 20, 20)); put(MAN2, c, cam, 0.82, -0.95, t, expr="flat", look=(-0.6, 0), arms=(20, 20, 20, 20))
    put(CYR, c, cam, 0.02, -0.55, t, expr="smile", talk=talk(t), look=(0, 0), arms=(20, 20, 60 + 20 * math.sin(t * 3), 100))
    if t > wt(3, 2) - 0.1: chip_in(c, "1939", 230, t - wt(3, 2) + 0.1, 92, bg=NAVY)
    if t > wt(3, 8) - 0.1: chip_in(c, "PROF. FRANK CYR", 345, t - wt(3, 8) + 0.1, 54)
    if t > wt(3, 12) - 0.05: pop_text(c, "48 STATES. 1 ROOM.", 540, 520, t - wt(3, 12) + 0.05, 92, YELLOW, 0.0, -3)


def d_wall(c, lt, d, t, cam):
    n = int(50 * seg(t, wt(4, 1), wt(4, 4) + 0.2))
    if t > wt(4, 2) - 0.05: pop_text(c, f"{n} COLORS", 540, 1310, t - wt(4, 2) + 0.05, 124, YELLOW, 0.0, -3)


def d_debate(c, lt, d, t, cam):
    k = int(t * 3.4) % 2
    put(MAN1, c, cam, -0.74, -0.7, t, expr="angry", talk=talk(t) if k else 0, look=(0.6, 0), arms=(20, 20, 78 + 14 * math.sin(t * 11), 12)); put(MAN2, c, cam, 0.78, -0.75, t, expr="angry", talk=0 if k else talk(t + 1), look=(-0.6, 0), arms=(78 + 14 * math.sin(t * 10), 12, 20, 20))
    day = 1 + int(6 * seg(t, wt(4, 8), wt(4, 11) + 0.15) + 0.01)
    chip_in(c, f"DAY {day}", 290, lt, 96, bg=(150, 50, 44))


def d_dark(c, lt, d, t, cam):
    e = "worried" if t > wt(5, 8) else "flat"
    kids(c, cam, t, e, e, look=(0.1, -0.1))
    if t > wt(5, 9) - 0.05: pop_text(c, "HALF DARK", 540, 1220, t - wt(5, 9) + 0.05, 130, YELLOW, 0.0, -3)


def d_gone(c, lt, d, t, cam):
    if t > wt(6, 4) - 0.1 and t < wt(6, 8): chip_in(c, "BLACK ON DARK", 360, t - wt(6, 4) + 0.1, 66)
    if t > wt(6, 8) - 0.05: frame_sign(c, cam, t - wt(6, 8) + 0.05, RED_)
    if t > wt(6, 10) - 0.05: pop_text(c, "GONE!", 540, 1220, t - wt(6, 10) + 0.05, 160, RED_, 0.0, -4)


def d_read(c, lt, d, t, cam):
    if t > wt(7, 3) - 0.05: chip_in(c, "BLACK ON YELLOW", 360, t - wt(7, 3) + 0.05, 66)
    if t > wt(7, 5) - 0.05: frame_sign(c, cam, t - wt(7, 5) + 0.05, GRN)
    if t > wt(7, 8) - 0.05: pop_text(c, "READABLE!", 540, 1220, t - wt(7, 8) + 0.05, 132, GRN, 0.0, -3)


def d_eye(c, lt, d, t, cam):
    if card_base(c, lt, 900, 860, 860):
        text(c, "YOUR EYE", 0, -325, F_CAP, 80, INK); k = seg(t, wt(8, 1), wt(8, 3)); on = seg(t, wt(8, 4) - 0.05, wt(8, 4) + 0.15)
        eye = skia.Path(); eye.moveTo(-330, -90); eye.quadTo(0, -330, 330, -90); eye.quadTo(0, 150, -330, -90); eye.close(); c.drawPath(eye, P(WHITE)); c.save(); c.clipPath(eye, True)
        c.drawCircle(0, -92, 118, P((96, 150, 210))); c.drawCircle(0, -92, 56, P((16, 16, 22))); c.drawCircle(-24, -120, 18, P(WHITE)); c.restore(); c.drawPath(eye, P(INK, stroke=11))
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-450, -430, -450 + 450 * k, 430)); c.drawLine(-450, -250, -20, -100, P((245, 168, 0), stroke=30)); c.restore()
        for x, s, col in ((-200, "RED", (232, 70, 56)), (200, "GREEN", (60, 180, 90))):
            c.drawLine(0, 0, x, 160, P((245, 168, 0), on, stroke=14)); r = 92 * (1 + 0.07 * math.sin(t * 14) * on)
            if on > 0: c.drawCircle(x, 215, r + 34, P(col, 0.28 * on))
            c.drawCircle(x, 215, r, P(tuple(int(lerp(190, v, on)) for v in col))); c.drawCircle(x, 215, r, P(INK, stroke=9)); text(c, s, x, 232, F_CAP, 46, WHITE); text(c, "SENSOR", x, 372, F_CAP, 44, INK)
        c.restore()
    if t > wt(8, 10) - 0.05: pop_text(c, "BOTH AT ONCE!", 540, 380, t - wt(8, 10) + 0.05, 106, YELLOW, 0.0, -3)


def d_jump(c, lt, d, t, cam):
    if t > wt(8, 14) - 0.05: pop_text(c, "JUMPS OUT!", 540, 1220, t - wt(8, 14) + 0.05, 128, YELLOW, 0.0, -3)


def d_crazy(c, lt, d, t, cam):
    kids(c, cam, t, "shock", "shock", look=(0, 0))
    if t > wt(9, 3) - 0.05: pop_text(c, "CRAZY PART", 540, 1220, t - wt(9, 3) + 0.05, 124, YELLOW, 0.0, -3)


def d_law(c, lt, d, t, cam):
    if card_base(c, lt, 800, 960, 860):
        text(c, "FEDERAL LAW", 0, -340, F_CAP, 88, INK); c.drawLine(-320, -300, 320, -300, P(INK, stroke=7))
        for i, s in enumerate(("School buses", "must be yellow.")): text(c, s, 0, -160 + i * 90, F_CAP, 72, (70, 70, 84))
        for i in range(4): c.drawLine(-300, 60 + i * 66, 300 - 110 * (i == 3), 60 + i * 66, P((205, 198, 182), stroke=16))
        k = seg(t, wt(9, 11), wt(9, 11) + 0.25)
        if k > 0: c.drawLine(-330, -190, -330 + 660 * k, -190, P(RED_, stroke=16)); c.drawLine(-330, -98, -330 + 660 * k, -98, P(RED_, stroke=16))
        c.restore()
    if t > wt(9, 5) - 0.05:
        k = back(clamp((t - wt(9, 5) + 0.05) / 0.2)); c.save(); c.translate(540, 1130); c.rotate(-9); c.scale(k, k); r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-390, -90, 780, 166), 18, 18); c.drawRRect(r, P((255, 250, 240), 0.95)); c.drawRRect(r, P((200, 40, 36), stroke=13)); text(c, "DOESN'T EXIST", 0, 30, F_CAP, 98, (200, 40, 36)); c.restore()


def d_agree(c, lt, d, t, cam):
    if t > wt(10, 3) - 0.05: pop_text(c, "THEY JUST AGREED", 540, 1250, t - wt(10, 3) + 0.05, 98, GRN, 0.0, -3)


def d_deco(c, lt, d, t, cam):
    if wt(11, 4) - 0.05 < t: pop_text(c, "NOT DECORATION", 540, 1220, t - wt(11, 4) + 0.05, 104, RED_, 0.0, -3)


def d_end(c, lt, d, t, cam):
    kids(c, cam, t, "grin", "grin", up=t > wt(11, 9))
    if t > wt(11, 7) - 0.05: pop_text(c, "KIDS ON BOARD!" if t > wt(11, 9) - 0.05 else "WARNING:", 540, 1220, t - (wt(11, 9) if t > wt(11, 9) - 0.05 else wt(11, 7)) + 0.05, 112, YELLOW, 0.0, -3)


# ------------------------------------------------------------------ shots
DK = 0.82
SHOTS = [
    S(0.0, "busstop", FRONT, L(z=zin(-0.35), col=YB, flash=True), d_hook),
    S(wt(0, 7) - 0.05, "busstop", SIGN, L(col=YB), d_letters),
    S(wt(1, 0) - 0.05, "busstop", FRONT, L(col=col30), d_any),
    S(wt(2, 0) - 0.05, "busstop", CART, L(wagon=True, x=cart_x), d_cart, move="lin"),
    S(wt(3, 0) - 0.05, "colorwall", ROOM, L(n=0), d_room),
    S(wt(4, 0) - 0.05, "colorwall", WALL, L(n=lambda t: 50 * seg(t, wt(4, 1), wt(4, 4) + 0.2)), d_wall),
    S(wt(4, 8) - 0.05, "colorwall", ROOM, L(n=50, sel=lambda t: seg(t, wt(4, 12), wt(4, 12) + 0.45)), d_debate),
    S(wt(5, 0) - 0.05, "busstop", FRONT, L(z=zin(wt(5, 3), -14, 0, 1.6), col=YB, lamp=True, dark=lambda t: DK * seg(t, wt(5, 0), wt(5, 4))), d_dark),
    S(wt(6, 0) - 0.05, "busstop", SIGN, L(col="#1b2336", dark=DK), d_gone),
    S(wt(7, 0) - 0.05, "busstop", SIGNB, L(col=lambda t: YB if t > wt(7, 3) - 0.05 else "#1b2336", dark=DK), d_read),
    S(wt(8, 0) - 0.05, "busstop", FRONT, L(col=YB, dark=DK), d_eye),
    S(wt(8, 12) - 0.05, "busstop", FRONT, L(z=zin(wt(8, 13), -10, 1.6, 0.6), col=YB, dark=DK, lamp=True, flash=True), d_jump),
    S(wt(9, 0) - 0.05, "busstop", FRONT, L(col=YB), d_crazy),
    S(wt(9, 5) - 0.1, "busstop", FRONT, L(col=YB), d_law),
    S(wt(10, 0) - 0.05, "busstop", ROWC, L(row=True), d_agree),
    S(wt(11, 0) - 0.05, "busstop", SIGN, L(col=YB, flash=True), d_deco),
    S(wt(11, 5) - 0.05, "busstop", ENDC, L(col=YB, flash=True, stop=True), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY SCHOOL BUSES", "ARE YELLOW")


def overlay(c, t):
    a = 1 - seg(t, 2.85, 3.05)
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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=73)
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
    for l_, w_, n_, g_ in ((0, 6, "boom-hit-medium", -12), (0, 12, "tone-ding-high", -8), (1, 2, "pop-small-in", -14), (1, 9, "pop-medium-in", -12), (1, 11, "pop-medium-in", -8), (1, 12, "pop-medium-in", -8), (1, 14, "boom-hit-medium", -10),
                           (2, 8, "pop-medium-in", -12), (3, 2, "pop-small-in", -14), (3, 12, "boom-hit-medium", -14), (4, 1, "riser-2s-soft", -16), (4, 4, "tone-ding-high", -10), (4, 8, "time-clock-fast", -14), (4, 12, "shimmer-medium-bright", -10),
                           (5, 9, "cinematic-slam-big", -14), (6, 10, "cinematic-slam-big", -9), (7, 3, "pop-medium-in", -8), (7, 8, "tone-ding-high", -8), (8, 4, "tone-ding-high", -12), (8, 14, "cinematic-slam-big", -10),
                           (9, 3, "pop-medium-in", -12), (9, 5, "boom-hit-medium", -8), (10, 3, "shimmer-medium-bright", -12), (11, 4, "pop-medium-in", -12), (11, 7, "tone-ding-high", -10)):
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
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep22_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep22.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
