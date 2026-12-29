"""Wait, That's Why?! #23 – Why a ball drops on New Year's Eve (time balls for ships).   python3 ep23_balldrop.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep23_lines import LINES
from voice import narrate

NAME = "BLT23_BallDrop"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep23")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep23")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

LAD = Guy(hair="flat", hcol=(80, 52, 36), suit=(120, 76, 60), tie=(60, 90, 60), seed=361)
GENT = Guy(hair="side", hcol=(120, 112, 104), suit=(60, 62, 78), mustache=True, tie=(170, 60, 50), seed=363)
WOMAN = Guy(hair="long", hcol=(168, 78, 44), suit=(70, 140, 130), dress=True, collar=False, seed=365)
KID = Guy(hair="curly", hcol=(52, 38, 32), suit=(224, 74, 80), tie=None, collar=False, seed=367)
CAP = Guy(hair="cap", hcol=(120, 96, 70), suit=(150, 120, 80), tie=None, seed=369)
SAILOR = Guy(hair="cap", hcol=(245, 245, 245), suit=(44, 74, 130), tie=(200, 60, 60), seed=371)
MATE = Guy(hair="flat", hcol=(196, 120, 50), suit=(230, 230, 235), tie=(44, 74, 130), seed=373)
CAPTAIN = Guy(hair="cap", hcol=(36, 48, 84), suit=(36, 48, 84), mustache=True, tie=(226, 180, 74), seed=375)
OCHS = Guy(hair="side", hcol=(96, 84, 76), suit=(74, 66, 90), mustache=True, tie=(170, 60, 50), seed=377)
PALMER = Guy(hair="side", hcol=(70, 48, 36), suit=(92, 110, 96), tie=(232, 176, 70), glasses=True, seed=379)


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
RED_, GRN, NAVY, GOLD = (255, 100, 80), (120, 220, 120), (38, 56, 104), (255, 214, 110)
NY = (([0.35, 2.3, 7.4], [0.05, 4.3, -14], 58), ([0.1, 2.3, 6.7], [0.02, 4.4, -14], 58))
NYB = (([-0.4, 2.3, 7.2], [-0.05, 4.3, -14], 58), ([-0.15, 2.3, 6.8], [-0.02, 4.3, -14], 58))
BALLC = (([1.5, 8.6, -6.6], [0.0, 8.35, -14], 40), ([0.7, 8.7, -7.4], [0.0, 8.35, -14], 40))
DECK = (([0.35, 1.75, 5.2], [0.25, 1.75, -6], 50), ([0.2, 1.72, 4.7], [0.25, 1.75, -6], 50))
TOWER = (([1.0, 2.2, -1.2], [1.35, 5.0, -15], 50), ([1.15, 2.4, -2.4], [1.5, 5.2, -15], 50))
SHIPC = (([-2.6, 1.2, -4.6], [-2.9, 1.1, -17], 46), ([-2.7, 1.2, -5.6], [-2.9, 1.1, -17], 46))


def fw(c, x, y, u, col, R=230, seed=1):
    """one firework: rises for u < 0.25, then bursts"""
    if not 0 < u < 1: return
    if u < 0.25: v = u / 0.25; c.drawLine(x, lerp(1300, y, v) + 60, x, lerp(1300, y, v), P(GOLD, 0.8, stroke=7)); return
    v = (u - 0.25) / 0.75; r = R * (1 - (1 - v) ** 3); rnd = random.Random(seed)
    for i in range(22):
        an = i * 2 * math.pi / 22; q = r * (0.75 + 0.25 * rnd.random()); px, py = x + q * math.cos(an), y + q * math.sin(an) + 90 * v * v
        c.drawLine(x + (px - x) * 0.72, y + (py - y) * 0.72, px, py, P(col, 0.95 * (1 - v ** 3), stroke=8)); c.drawCircle(px, py, 8, P(WHITE, 1 - v ** 3))


FC = [(255, 110, 120), (120, 210, 255), (255, 214, 110), (160, 240, 150), (230, 150, 255)]


def fireworks(c, t, n=5, y0=360, y1=760):
    for i in range(n): per = 1.5; u = (t / per + i / n) % 1; k = int(t / per + i / n); r = random.Random(i * 31 + k * 7); fw(c, 130 + 820 * r.random(), lerp(y0, y1, r.random()), u, FC[(i + k) % 5], 170 + 90 * r.random(), i + k)


def confetti(c, t, n=70, a=1.0):
    r = random.Random(8)
    for i in range(n): x, v, ph = r.random() * 1080, 260 + 260 * r.random(), r.random() * 9; y = (r.random() * 2000 + t * v) % 2000 - 40; c.save(); c.translate(x + 26 * math.sin(t * 3 + ph), y); c.rotate(t * 200 + ph * 60); c.drawRect(skia.Rect.MakeXYWH(-9, -6, 18, 12), P(FC[i % 5], a)); c.restore()


def crowd(c, cam, t, expr="grin", up=True, look=(0, -0.7), dx=0.0):
    """back row first; heads look up at the ball"""
    for i, (G, x, z, h) in enumerate(((LAD, -1.0, 0.4, 1.7), (GENT, 1.15, 0.3, 1.75), (WOMAN, -0.05, 0.6, 1.62), (KID, -0.62, 2.0, 1.2), (CAP, 0.66, 1.7, 1.55))):
        a = 150 + 16 * math.sin(t * 9 + i * 1.7); ar = ((a, 15, 20, 20) if i % 2 else (20, 20, a, 15)) if up else (20, 20, 20, 20)
        put(G, c, cam, x + dx, z, t + i, h=h, expr=expr if isinstance(expr, str) else expr[i], look=look, arms=ar, hop=(14 * abs(math.sin(t * 6 + i)) if up else 0))


def glowball(c, cam, b, a=1.0):
    x, y, ppm = cam.project((0, 9.6 - 2.6 * b, -14)); r = ppm * 2.5
    sh = skia.GradientShader.MakeRadial((x, y), r, [skia.Color(255, 224, 140, int(150 * a)), skia.Color(255, 200, 110, 0)]); c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Shader=sh)); return x, y, ppm


def watch(c, x, y, R, sec, a=1.0):
    """pocket watch"""
    c.drawCircle(x, y - R * 1.22, R * 0.2, P(INK, a, stroke=R * 0.12)); c.drawRect(skia.Rect.MakeXYWH(x - R * 0.12, y - R * 1.14, R * 0.24, R * 0.2), P((206, 160, 60), a)); c.drawCircle(x, y, R, P((226, 180, 74), a)); c.drawCircle(x, y, R, P(INK, a, stroke=R * 0.07)); c.drawCircle(x, y, R * 0.82, P((255, 251, 240), a)); c.drawCircle(x, y, R * 0.82, P(INK, a, stroke=R * 0.04))
    for i in range(12): an = i * math.pi / 6; k = 0.6 if i % 3 == 0 else 0.68; c.drawLine(x + R * k * math.sin(an), y - R * k * math.cos(an), x + R * 0.76 * math.sin(an), y - R * 0.76 * math.cos(an), P(INK, a, stroke=R * (0.07 if i % 3 == 0 else 0.035)))
    for an, ln, w, col in ((math.radians(24 + sec * 0.1), 0.42, 0.09, INK), (math.radians(288 + sec), 0.62, 0.06, INK), (math.radians(sec * 6), 0.7, 0.03, (214, 50, 42))): c.drawLine(x, y, x + R * ln * math.sin(an), y - R * ln * math.cos(an), P(col, a, stroke=R * w))
    c.drawCircle(x, y, R * 0.07, P(INK, a))


# ------------------------------------------------------------------ draws
def hb(t): return ease(clamp((t + 0.2) / 2.4))


def d_hook(c, lt, d, t, cam):
    glowball(c, cam, hb(t)); confetti(c, t, 60); crowd(c, cam, t)
    if t > wt(0, 9) - 0.05: pop_text(c, "NOT FOR A PARTY!", 540, 1080, t - wt(0, 9) + 0.05, 104, RED_, 0.0, -4)


def d_lost(c, lt, d, t, cam):
    j = put(SAILOR, c, cam, -0.42, 1.0, t, h=1.7, expr="worried", look=(0.7 * math.sin(t * 3), -0.1), arms=(20, 20, 118, 60)); put(MATE, c, cam, 0.72, 0.7, t, h=1.62, expr="shock", look=(-0.6 * math.sin(t * 3), 0), arms=(112, 15, 20, 20))
    if t > wt(0, 18) - 0.05: pop_text(c, "LOST AT SEA", 540, 420, t - wt(0, 18) + 0.05, 122, YELLOW, 0.0, -3)


def d_exact(c, lt, d, t, cam):
    put(CAPTAIN, c, cam, -0.12, 1.1, t, h=1.75, expr="smile", look=(0.5, 0.5), arms=(20, 20, 62, 100))
    chip_in(c, "THE 1800s", 270, lt - 0.3, 78, bg=NAVY); u = back(clamp((t - wt(1, 6)) / 0.3))
    if u > 0: watch(c, 800, 1120, 190 * u, t * 10)
    if t > wt(1, 8) - 0.05: pop_text(c, "WHERE ARE WE?" if t > wt(1, 11) - 0.05 else "THE EXACT TIME", 540, 430, t - (wt(1, 11) if t > wt(1, 11) - 0.05 else wt(1, 8)) + 0.05, 110, YELLOW, 0.0, -3)


def d_mile(c, lt, d, t, cam):
    if card_base(c, lt, 920, 1000, 860):
        watch(c, -230, -260, 130, 0); off = seg(t, wt(2, 5), wt(2, 7)); text(c, "4 SECONDS", 150, -290, F_CAP, 78, (200, 50, 42), max(off, 0.0)); text(c, "WRONG", 150, -205, F_CAP, 78, (200, 50, 42), off)
        r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-410, -70, 410, 440), 26, 26); c.save(); c.clipRRect(r, True); c.drawRect(skia.Rect.MakeLTRB(-410, -70, 410, 440), P((120, 190, 226)))
        for i in range(7): c.drawLine(-410, -20 + i * 74, 410, -20 + i * 74, P((255, 255, 255), 0.35, stroke=3)); c.drawLine(-350 + i * 118, -70, -350 + i * 118, 440, P((255, 255, 255), 0.35, stroke=3))
        isl = skia.Path(); isl.moveTo(410, -70); isl.lineTo(250, -70); isl.quadTo(190, 20, 290, 70); isl.quadTo(330, 130, 410, 130); isl.close(); c.drawPath(isl, P((240, 214, 150))); c.drawPath(isl, P(INK, stroke=5)); k = seg(t, wt(2, 8), wt(2, 13))
        def dash(x1, y1, col, v): pt = P(col, stroke=12); pt.setPathEffect(skia.DashPathEffect.Make([26, 18], 0)); c.drawLine(-330, 370, -330 + (x1 + 330) * v, 370 + (y1 - 370) * v, pt)
        dash(230, 40, (40, 150, 80), 1.0); dash(300, 300, (214, 50, 42), k); x, y = lerp(-330, 300, k), lerp(370, 300, k)
        for q, (rx, ry) in enumerate(((300, 330), (345, 285), (250, 300))): p = skia.Path(); p.moveTo(rx - 34, ry + 26); p.lineTo(rx - 6, ry - 40); p.lineTo(rx + 32, ry + 26); p.close(); c.drawPath(p, P((112, 116, 130))); c.drawPath(p, P(INK, stroke=5))
        h = skia.Path(); h.moveTo(x - 52, y - 4); h.lineTo(x + 52, y - 4); h.lineTo(x + 34, y + 28); h.lineTo(x - 36, y + 28); h.close(); c.drawPath(h, P((110, 66, 40))); c.drawPath(h, P(INK, stroke=5)); c.drawLine(x, y - 4, x, y - 82, P(INK, stroke=6)); s = skia.Path(); s.moveTo(x + 5, y - 80); s.lineTo(x + 48, y - 18); s.lineTo(x + 5, y - 18); s.close(); c.drawPath(s, P(WHITE)); c.drawPath(s, P(INK, stroke=5)); c.restore(); c.drawRRect(r, P(INK, stroke=7)); c.restore()
    if t > wt(2, 13) - 0.05: pop_text(c, "1 MILE OFF!", 540, 290, t - wt(2, 13) + 0.05, 124, RED_, 0.0, -4)


def tb(t): return ease(clamp((t - wt(3, 10) - 0.02) / 0.45)) ** 1.6


def d_tower(c, lt, d, t, cam):
    if t > wt(3, 5) - 0.1 and t < wt(3, 10):
        x, y, ppm = cam.project((2.2, 9.0, -15)); c.drawCircle(x, y, ppm * 1.15 * back(clamp((t - wt(3, 5) + 0.1) / 0.25)), P(YELLOW, stroke=12))
    if t > wt(3, 10) - 0.05: pop_text(c, "DROP!", 330, 560, t - wt(3, 10) + 0.05, 132, RED_, 0.0, -5)
    if t > wt(3, 14) - 0.05: pop_text(c, "SAME TIME. EVERY DAY.", 540, 1230, t - wt(3, 14) + 0.05, 78, YELLOW, 0.0, -3)


def d_set(c, lt, d, t, cam):
    j = put(CAPTAIN, c, cam, -0.42, 1.1, t, h=1.75, expr="grin" if t > wt(4, 3) else "smile", look=(0.7, -0.5), arms=(20, 20, 112, 30)); h, s = j["hand_r"], j["s"]
    c.save(); c.translate(*h); c.rotate(-24); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-120 * s, -17 * s, 0, 17 * s), 6, 6), P((206, 160, 60))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-120 * s, -17 * s, 0, 17 * s), 6, 6), P(INK, stroke=6)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, -24 * s, 110 * s, 24 * s), 6, 6), P((120, 74, 40))); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(0, -24 * s, 110 * s, 24 * s), 6, 6), P(INK, stroke=6)); c.restore()
    u = back(clamp((t - wt(4, 4)) / 0.3))
    if u > 0: watch(c, 820, 1150, 170 * u, 0 if t > wt(4, 7) else 200 * (wt(4, 7) - t))
    if t > wt(4, 7) - 0.05: pop_text(c, "CLOCK SET!", 540, 230, t - wt(4, 7) + 0.05, 122, GRN, 0.0, -3)


def d_fire(c, lt, d, t, cam):
    fireworks(c, t, 6); crowd(c, cam, t)
    if t > wt(5, 3) - 0.1: chip_in(c, "NEW YORK, EARLY 1900s", 250, t - wt(5, 3) + 0.1, 58, bg=NAVY)
    if t > wt(5, 11) - 0.05: pop_text(c, "FIREWORKS!", 540, 1060, t - wt(5, 11) + 0.05, 124, YELLOW, 0.0, -3)


def d_ash(c, lt, d, t, cam):
    fireworks(c, t, 3, 330, 560); ban = t > wt(6, 11) - 0.05; crowd(c, cam, t, "shock" if not ban else "sad", up=False, look=(0, -0.8 if not ban else 0.2)); r = random.Random(5)
    for i in range(64):                                                    # embers raining down
        x, v, ph = r.random() * 1080, 420 + 300 * r.random(), r.random() * 7; y = (r.random() * 1700 + t * v) % 1700 + 100; q = 6 + 6 * r.random(); c.drawLine(x, y - 46, x, y, P((255, 150, 60), 0.4, stroke=q)); c.drawCircle(x + 6 * math.sin(t * 9 + ph), y, q, P((255, 120, 40))); c.drawCircle(x, y, q * 0.5, P((255, 230, 150)))
    if t > wt(6, 2) - 0.05 and not ban: pop_text(c, "HOT ASHES!", 540, 1060, t - wt(6, 2) + 0.05, 122, RED_, 0.0, -4)
    if ban:
        u = clamp((t - wt(6, 11) + 0.05) / 0.16); z = (1 + 0.9 * (1 - u)) * back(u); c.save(); c.translate(540, 700); c.rotate(-10); c.scale(z, z); q = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-330, -100, 660, 186), 20, 20); c.drawRRect(q, P((255, 250, 240), 0.95)); c.drawRRect(q, P((200, 40, 36), stroke=14)); text(c, "BANNED", 0, 44, F_CAP, 146, (200, 40, 36)); c.restore()


def d_idea(c, lt, d, t, cam):
    on = t > wt(7, 11) - 0.1
    put(OCHS, c, cam, -0.56, 2.2, t, h=1.72, expr="worried" if not on else "smile", talk=talk(t) if not on else 0, look=(0.6, 0), arms=(20, 20, 60, 100)); put(PALMER, c, cam, 0.56, 2.1, t, h=1.72, expr="flat" if not on else "grin", look=(-0.6, 0) if not on else (0, -0.6), arms=(20, 20, 20, 20) if not on else (20, 20, 150, 20))
    if t > wt(7, 1) - 0.1: chip_in(c, "THE NEW YORK TIMES", 250, t - wt(7, 1) + 0.1, 62)
    if not on and t > wt(7, 6) - 0.05: pop_text(c, "WE NEED A SHOW!", 540, 1330, t - wt(7, 6) + 0.05, 92, YELLOW, 0.0, -3)
    if on:
        u = back(clamp((t - wt(7, 11) + 0.1) / 0.3)); c.save(); c.translate(560, 590); c.scale(u, u)
        for q, (x, y, r) in enumerate(((150, 300, 20), (120, 245, 32))): c.drawCircle(x, y, r, P(WHITE)); c.drawCircle(x, y, r, P(INK, stroke=6))
        o = skia.Rect.MakeLTRB(-330, -200, 330, 200); c.drawOval(o, P(WHITE)); c.drawOval(o, P(INK, stroke=8)); v = ease(seg(t, wt(7, 14), wt(7, 16) + 0.2)); tw = skia.Path(); tw.moveTo(-62, 160); tw.lineTo(62, 160); tw.lineTo(46, 40); tw.lineTo(-46, 40); tw.close(); c.drawPath(tw, P((214, 160, 120))); c.drawPath(tw, P(INK, stroke=7)); c.drawLine(0, 40, 0, -165, P(INK, stroke=8)); by = lerp(-120, 0, v); c.drawCircle(0, by, 40, P((214, 50, 42))); c.drawCircle(0, by, 40, P(INK, stroke=7)); c.restore()
    if t > wt(7, 15) - 0.05: pop_text(c, "TIME BALL!", 540, 1330, t - wt(7, 15) + 0.05, 120, YELLOW, 0.0, -3)


def d_build(c, lt, d, t, cam):
    if t > wt(8, 12) - 0.2: glowball(c, cam, 0.48, seg(t, wt(8, 11), wt(8, 13)))
    if wt(8, 4) - 0.05 < t < wt(8, 7) - 0.05: pop_text(c, "IRON + WOOD", 540, 1290, t - wt(8, 4) + 0.05, 116, WHITE, 0.0, -3)
    if wt(8, 7) - 0.05 < t < wt(8, 10) - 0.05: pop_text(c, "700 POUNDS", 540, 1290, t - wt(8, 7) + 0.05, 130, YELLOW, 0.0, 3)
    if t > wt(8, 10) - 0.05: pop_text(c, f"{int(round(100 * seg(t, wt(8, 10), wt(8, 13) + 0.1)))} LIGHT BULBS", 540, 1290, t - wt(8, 10) + 0.05, 112, GOLD, 0.0, -3)


def nyb(t): return ease(clamp((t - wt(9, 2)) / (wt(9, 10) + 0.15 - wt(9, 2))))


def d_mid(c, lt, d, t, cam):
    dn = t > wt(9, 10) + 0.1; glowball(c, cam, nyb(t))
    if dn: confetti(c, t, 80)
    crowd(c, cam, t, "grin" if dn else "open_wide", up=dn)
    if t < wt(9, 5): chip_in(c, "DECEMBER 31, 1907", 270, lt, 66, bg=NAVY)
    if dn: pop_text(c, "THE FIRST DROP!", 540, 1060, t - wt(9, 10) - 0.1, 104, YELLOW, 0.0, -3)


def d_war(c, lt, d, t, cam):
    crowd(c, cam, t, "sad", up=False, look=(0, -0.5)); x, y, ppm = cam.project((0, 9.6, -14)); u = back(clamp((t - wt(10, 5) + 0.05) / 0.25))
    if u > 0:
        pt = P((230, 230, 240), 0.8, stroke=7); pt.setPathEffect(skia.DashPathEffect.Make([20, 14], t * 30 % 34)); c.drawCircle(x, y, ppm * 1.05 * u, pt); pop_text(c, "1942 + 1943", 540, 330, t - wt(10, 5) + 0.05, 116, WHITE, 0.0, -3)
    if t > wt(10, 8) - 0.05: pop_text(c, "NO LIGHTS. NO BALL.", 540, 1060, t - wt(10, 8) + 0.05, 88, RED_, 0.0, -3)


def d_end(c, lt, d, t, cam):
    b = ease(clamp(lt / max(0.1, d - 0.3))); x, y, ppm = glowball(c, cam, b); confetti(c, t, 60); crowd(c, cam, t)
    if t > wt(11, 10) - 0.05: pop_text(c, "A SHIP'S CLOCK!", 540, 1060, t - wt(11, 10) + 0.05, 108, YELLOW, 0.0, -3)


# ------------------------------------------------------------------ shots
SHOTS = [
    S(0.0, "timessq", NY, L(b=hb, ads=True, yr="2027"), d_hook),
    S(wt(0, 10) - 0.05, "harbor", DECK, L(storm=0.8, tower=False, ship=False), d_lost),
    S(wt(1, 0) - 0.05, "harbor", DECK, L(tower=False, ship=True, sx=lambda t: -3.2 + 0.25 * (t - wt(1, 0))), d_exact),
    S(wt(2, 0) - 0.05, "harbor", SHIPC, L(deck=False, tower=False), d_mile),
    S(wt(3, 0) - 0.05, "harbor", TOWER, L(deck=False, b=tb, sx=lambda t: -2.6 + 0.2 * (t - wt(3, 0))), d_tower),
    S(wt(4, 0) - 0.05, "harbor", DECK, L(b=1, ship=False), d_set),
    S(wt(5, 0) - 0.05, "timessq", NY, L(ball=False), d_fire),
    S(wt(6, 0) - 0.05, "timessq", NYB, L(ball=False), d_ash),
    S(wt(7, 0) - 0.05, "timessq", NY, L(ball=False), d_idea),
    S(wt(8, 0) - 0.05, "timessq", BALLC, L(b=0.48, spin=0.6, nb=lambda t: 100 * seg(t, wt(8, 10), wt(8, 13) + 0.1), lit=lambda t: seg(t, wt(8, 10), wt(8, 12))), d_build),
    S(wt(9, 0) - 0.05, "timessq", NYB, L(b=nyb, yr=lambda t: "1908" if t > wt(9, 10) + 0.1 else ""), d_mid),
    S(wt(10, 0) - 0.05, "timessq", NY, L(ball=False, dim=lambda t: seg(t, wt(10, 3), wt(10, 5) + 0.2)), d_war),
    S(wt(11, 0) - 0.05, "timessq", NYB, L(ads=True, yr="2027", b=lambda t: ease(clamp((t - wt(11, 0) + 0.05) / (TOTAL - wt(11, 0) - 0.3)))), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY A BALL DROPS", "ON NEW YEAR'S")


def overlay(c, t):
    a = 1 - seg(t, 2.95, 3.15)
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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=79)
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
    for l_, w_, n_, g_ in ((0, 9, "boom-hit-medium", -12), (0, 18, "pop-medium-in", -10), (1, 6, "pop-small-in", -12), (1, 8, "time-clock-fast", -14), (2, 5, "pop-medium-in", -12), (2, 13, "cinematic-slam-big", -10),
                           (3, 5, "pop-small-in", -12), (3, 10, "whoosh-medium-soft", -8), (3, 14, "boom-hit-medium", -14), (4, 4, "pop-small-in", -12), (4, 7, "tone-ding-high", -8), (5, 3, "pop-small-in", -14), (5, 6, "boom-hit-medium", -14), (5, 11, "boom-hit-medium", -9),
                           (6, 2, "pop-medium-in", -12), (6, 11, "cinematic-slam-big", -8), (7, 6, "pop-medium-in", -12), (7, 11, "tone-ding-high", -10), (7, 15, "shimmer-medium-bright", -12),
                           (8, 4, "pop-medium-in", -12), (8, 7, "boom-hit-medium", -10), (8, 10, "shimmer-medium-bright", -8), (9, 3, "riser-2s-soft", -12), (9, 10, "cinematic-slam-big", -8), (10, 5, "boom-hit-medium", -10), (10, 8, "pop-medium-in", -12), (11, 10, "tone-ding-high", -8)):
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
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep23_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep23.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
