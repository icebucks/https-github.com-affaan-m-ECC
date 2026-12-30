"""Wait, That's Why?! #24 – Why champagne wears a wire cage.   python3 ep24_champagne.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep24_lines import LINES
from voice import narrate

NAME = "BLT24_Champagne"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep24")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep24")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

HOST = Guy(hair="side", hcol=(60, 42, 34), suit=(52, 70, 128), tie=(226, 180, 74), seed=381)
GUEST = Guy(hair="long", hcol=(178, 88, 48), suit=(200, 62, 92), dress=True, collar=False, seed=383)
WORK = Guy(hair="cap", hcol=(110, 88, 66), suit=(120, 104, 84), tie=None, mustache=True, seed=385)
MATE = Guy(hair="flat", hcol=(70, 50, 38), suit=(92, 104, 88), tie=None, seed=387)
JACQ = Guy(hair="side", hcol=(80, 60, 46), suit=(70, 48, 74), mustache=True, tie=(200, 60, 60), seed=389)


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
WIDE = (([0.35, 2.9, 9.7], [0.0, 2.75, 0], 50), ([0.05, 2.95, 9.0], [0.0, 2.8, 0], 50))
WIDE2 = (([-0.5, 2.9, 9.4], [0.0, 2.75, 0], 50), ([-0.2, 2.95, 8.9], [0.0, 2.8, 0], 50))
CLOSE = (([0.7, 5.0, 5.0], [0.0, 4.72, 0], 42), ([0.4, 4.95, 4.5], [0.0, 4.75, 0], 42))
CLOSE2 = (([-0.8, 5.3, 4.8], [0.0, 4.68, 0], 42), ([-0.5, 5.15, 4.4], [0.0, 4.7, 0], 42))
AIM = (([0.1, 1.75, 6.3], [0.0, 1.5, 0], 50), ([0.0, 1.75, 5.9], [0.0, 1.5, 0], 50))
KEY = (([0.95, 4.35, 3.7], [0.05, 4.35, 0], 42), ([0.8, 4.3, 3.3], [0.08, 4.3, 0], 42))
CELL = (([0.2, 2.1, 6.4], [0, 1.95, -6], 54), ([0.0, 2.05, 5.7], [0, 1.95, -6], 54))
TOPY = 4.7


def burst(c, x, y, u, R=200, seed=1, glass=(70, 150, 100)):
    """bottle explosion: flash, foam, shards"""
    if not 0 < u < 1: return
    r = random.Random(seed); k = 1 - (1 - u) ** 3
    if u < 0.25: c.drawCircle(x, y, R * (0.3 + 2.2 * u), P((255, 250, 220), 0.9 * (1 - u * 4)))
    for i in range(16): an = r.random() * 6.28; q = R * k * (0.4 + 0.7 * r.random()); c.drawCircle(x + q * math.cos(an), y + q * math.sin(an) + 120 * u * u, R * 0.13 * (1 - 0.6 * u), P((255, 250, 235), 0.95 * (1 - u)))
    for i in range(18):
        an = r.random() * 6.28; q = R * k * (0.7 + 0.8 * r.random()); z = R * (0.08 + 0.1 * r.random()); c.save(); c.translate(x + q * math.cos(an), y + q * math.sin(an) + 260 * u * u); c.rotate(500 * u * r.random() + 90 * i); p = skia.Path(); p.moveTo(-z, z * 0.6); p.lineTo(z, z * 0.3); p.lineTo(0, -z); p.close(); c.drawPath(p, P(glass, 1 - u ** 3)); c.drawPath(p, P(INK, 1 - u ** 3, stroke=4)); c.restore()


def cork2(c, x, y, r, rot, a=1.0):
    c.save(); c.translate(x, y); c.rotate(rot); p = skia.Path(); p.moveTo(-r * 0.55, r); p.lineTo(r * 0.55, r); p.lineTo(r * 0.5, 0); p.lineTo(r * 0.85, -r * 0.15); p.lineTo(r * 0.85, -r * 0.7); p.quadTo(0, -r * 1.3, -r * 0.85, -r * 0.7); p.lineTo(-r * 0.85, -r * 0.15); p.lineTo(-r * 0.5, 0); p.close(); c.drawPath(p, P((222, 174, 116), a)); c.drawPath(p, P(INK, a, stroke=max(4, r * 0.09)))
    q = random.Random(4)
    for i in range(12): c.drawCircle(r * (q.random() - 0.5) * 0.9, r * (q.random() * 1.6 - 0.75), r * 0.05, P((150, 100, 56), a))
    c.restore()


def crack(c, x, y, u):
    r = random.Random(7)
    for i in range(15):
        an = i * 6.283 / 15 + 0.25 * r.random(); L = 1300 * u * (0.6 + 0.5 * r.random()); px, py = x, y; p = skia.Path(); p.moveTo(x, y)
        for k in range(1, 7): q = L * k / 6; a2 = an + 0.16 * (r.random() - 0.5); p.lineTo(x + q * math.cos(a2), y + q * math.sin(a2))
        c.drawPath(p, P(INK, 0.5, stroke=11)); c.drawPath(p, P(WHITE, 0.95, stroke=6))
    for R in (120, 230, 380): p = skia.Path(); [(p.moveTo if i == 0 else p.lineTo)(x + R * u * (0.85 + 0.3 * r.random()) * math.cos(i * 6.283 / 13), y + R * u * (0.85 + 0.3 * r.random()) * math.sin(i * 6.283 / 13)) for i in range(13)]; p.close(); c.drawPath(p, P(WHITE, 0.8, stroke=5))


def maskon(c, j, u, t):
    """iron cage mask in front of the head"""
    x, y = j["feet"]; s = j["s"]; R = 128 * s; hy = y - 378 * s + math.sin(t * 2.2) * 0; hy -= (1 - u) * 300 * s; col = (108, 114, 126)
    r = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(x - R * 1.0, hy - R * 0.62, x + R * 1.0, hy + R * 0.98), R * 0.4, R * 0.4); a = clamp(u * 3)
    for q in (-0.6, -0.2, 0.2, 0.6):
        for w, k in ((13, INK), (7, col)): c.drawLine(x + q * R, hy - R * 0.6, x + q * R, hy + R * 0.95, P(k, a, stroke=w * s * 1.6))
    for q in (-0.2, 0.28, 0.7):
        for w, k in ((13, INK), (7, col)): c.drawLine(x - R, hy + q * R, x + R, hy + q * R, P(k, a, stroke=w * s * 1.6))
    c.drawRRect(r, P(INK, a, stroke=26 * s)); c.drawRRect(r, P(col, a, stroke=15 * s))


def rat(c, x, y, s, f, t):
    """cartoon mouse, f = 1 looks right"""
    c.save(); c.translate(x, y); c.scale(f * s, s); g = (150, 146, 156); p = skia.Path(); p.moveTo(-80, 10); p.cubicTo(-150, 0, -140, -70, -190, -50 + 8 * math.sin(t * 6)); c.drawPath(p, P(INK, stroke=15)); c.drawPath(p, P((236, 160, 160), stroke=8))
    b = skia.Rect.MakeLTRB(-95, -62, 60, 44); c.drawOval(b, P(g)); c.drawOval(b, P(INK, stroke=7)); hb = 5 * math.sin(t * 22); h = skia.Path(); h.moveTo(20, -58 + hb); h.quadTo(90, -84 + hb, 138, -14 + hb); h.quadTo(90, 32 + hb, 24, 22 + hb); h.close()
    c.drawCircle(38, -70 + hb, 30, P(g)); c.drawCircle(38, -70 + hb, 30, P(INK, stroke=7)); c.drawCircle(38, -70 + hb, 16, P((240, 170, 170))); c.drawPath(h, P(g)); c.drawPath(h, P(INK, stroke=7)); c.drawCircle(138, -14 + hb, 10, P((240, 130, 130))); c.drawCircle(138, -14 + hb, 10, P(INK, stroke=4)); c.drawCircle(84, -34 + hb, 9, P(INK)); c.drawCircle(87, -37 + hb, 3, P(WHITE)); c.drawRect(skia.Rect.MakeXYWH(104, 10 + hb, 14, 15), P(WHITE)); c.drawRect(skia.Rect.MakeXYWH(104, 10 + hb, 14, 15), P(INK, stroke=4))
    for q in (-50, 18): c.drawOval(skia.Rect.MakeXYWH(q, 34, 34, 16), P((240, 170, 170))); c.drawOval(skia.Rect.MakeXYWH(q, 34, 34, 16), P(INK, stroke=5))
    c.restore()


def bott(c, x, y, rot, s=1.0):
    """small bottle, neck up at rot = 0, held at its base"""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); p = skia.Path(); p.moveTo(-42, 60); p.lineTo(42, 60); p.lineTo(42, -70); p.cubicTo(42, -120, 16, -130, 15, -190); p.lineTo(-15, -190); p.cubicTo(-16, -130, -42, -120, -42, -70); p.close(); c.drawPath(p, P((34, 100, 62))); c.drawPath(p, P(INK, stroke=8)); q = skia.Rect.MakeLTRB(-42, -50, 42, 20); c.drawRect(q, P((247, 238, 214))); c.drawRect(q, P(INK, stroke=5)); f = skia.Rect.MakeLTRB(-17, -196, 17, -140); c.drawRect(f, P((227, 182, 74))); c.drawRect(f, P(INK, stroke=6)); c.restore()


def pair(c, cam, t, ex="grin", l1=(0.7, -0.4), l2=(-0.7, -0.4), a1=(20, 20, 20, 20), a2=(20, 20, 20, 20), hop=0):
    put(HOST, c, cam, -1.62, 0.9, t, h=1.95, expr=ex, look=l1, arms=a1, hop=hop); put(GUEST, c, cam, 1.62, 0.8, t, h=1.85, expr=ex, look=l2, arms=a2, hop=hop)


# ------------------------------------------------------------------ draws
F0 = wt(0, 17) - 0.05                                                     # cork leaves the bottle


def d_hook(c, lt, d, t, cam):
    pair(c, cam, t, "worried", a1=(20, 20, 60, 100), a2=(60, 100, 20, 20)); x, y, ppm = cam.project((0, TOPY, 0))
    if t > wt(0, 6) - 0.05: c.drawOval(skia.Rect.MakeLTRB(x - ppm * 0.95, y - ppm * 0.95, x + ppm * 0.95, y + ppm * 0.95), P(YELLOW, stroke=13 * back(clamp((t - wt(0, 6) + 0.05) / 0.2))))


def d_cannon(c, lt, d, t, cam):
    if t > F0:
        u = t - F0; x, y, ppm = cam.project((0, 4.5, 0)); r = random.Random(3)
        for i in range(40): a = -math.pi / 2 + (r.random() - 0.5) * 1.1; q = (180 + 900 * r.random()) * u * 2.4; c.drawCircle(x + q * math.cos(a), y + q * math.sin(a) + 900 * u * u, 10 + 22 * r.random(), P((255, 252, 238), max(0, 1 - u * 1.1)))
        pop_text(c, "CANNON!", 540, 1190, u, 146, RED_, 0.0, -5)


def d_tire(c, lt, d, t, cam):
    if card_base(c, lt, 920, 1000, 860):
        k = ease(seg(t, wt(1, 5), wt(1, 9))); text(c, "PRESSURE INSIDE", 0, -390, F_CAP, 62, INK)
        for q, (x, v, col, nm, lb) in enumerate(((-215, 1.0, (110, 160, 210), "CAR TIRE", "~30 PSI"), (215, 1 + 2 * k, (226, 80, 60), "BOTTLE", "~90 PSI"))):
            h = 165 * v * ease(clamp((lt - 0.15) / 0.35)); r = skia.Rect.MakeLTRB(x - 85, 255 - h, x + 85, 255); c.drawRect(r, P(col)); c.drawRect(r, P(INK, stroke=8)); text(c, nm, x, 420, F_CAP, 50, INK)
            if q == 0 or k > 0.9: text(c, lb, x, 255 - h - 24, F_CAP, 50, INK)
        c.drawLine(-400, 255, 400, 255, P(INK, stroke=9)); c.drawCircle(-215, 312, 44, P((44, 46, 54))); c.drawCircle(-215, 312, 21, P((206, 210, 220))); c.drawCircle(-215, 312, 21, P(INK, stroke=5)); bott(c, 215, 336, 0, 0.36); c.restore()
    if t > wt(1, 6) - 0.05: pop_text(c, "3x", 480, 640, t - wt(1, 6) + 0.05, 170, RED_, 0.0, -6)


G0 = wt(2, 3) - 0.05


def d_speed(c, lt, d, t, cam):
    g = wt(2, 13); pair(c, cam, t, "shock", a1=(118, 15, 20, 20), a2=(20, 20, 118, 15)); x, y, ppm = cam.project((0, 5.0, 0)); u = clamp((t - G0) / (g - G0))
    if t > G0 and t < g: q = u ** 2.2; r = lerp(46, 300, q); X, Y = lerp(x, 540, u) + 180 * math.sin(u * 3.1), lerp(y, 820, q) - 330 * math.sin(u * 3.14); cork2(c, X, Y, r, 700 * u)
    if wt(2, 6) - 0.05 < t < wt(2, 13): pop_text(c, "50 MPH", 540, 1290, t - wt(2, 6) + 0.05, 150, YELLOW, 0.0, -4)
    if t >= g:
        v = t - g; c.drawRect(skia.Rect.MakeLTRB(0, 0, 1080, 1920), P(WHITE, 0.8 * (1 - clamp(v / 0.2)))); crack(c, 540, 820, clamp(v / 0.12)); cork2(c, 540, 820 + 700 * max(0, v - 0.45) ** 2, 300, 700 + 20 * v); pop_text(c, "CRACK!", 540, 1300, v, 150, WHITE, 0.05, 4)


def d_blow(c, lt, d, t, cam):
    b = t > wt(3, 11) - 0.05
    put(WORK, c, cam, -0.62, 1.5, t, h=1.72, expr="shock" if b else "flat", look=(0.8, 0) if b else (0.4, 0), arms=(112, 15, 112, 15) if b else (20, 20, 20, 20), hop=30 * abs(math.sin(t * 14)) if b else 0)
    if t < wt(3, 8): chip_in(c, "200 YEARS AGO", 290, lt, 74, bg=NAVY)
    for i, (x, y, z) in enumerate(((2.9, 1.6, -2.6), (-2.9, 2.75, -6.0), (2.9, 2.75, -3.4), (-2.9, 1.6, -3.2), (2.9, 0.5, -2.2))):
        X, Y, ppm = cam.project((x, y, z)); burst(c, X, Y, (t - wt(3, 11) - 0.32 * i) / 0.75, 300, i + 2)
    if b: pop_text(c, "BOOM!", 540, 520, t - wt(3, 11) + 0.05, 160, RED_, 0.0, -5)


def d_mask(c, lt, d, t, cam):
    u = back(clamp((t - wt(4, 4) + 0.1) / 0.3)); j = put(WORK, c, cam, -0.72, 1.6, t, h=1.72, expr="flat", look=(0.4, 0), bob=False); k = put(MATE, c, cam, 0.72, 1.3, t, h=1.66, expr="worried", look=(-0.4, 0), bob=False)
    if u > 0: maskon(c, j, u, t); maskon(c, k, u, t + 1); pop_text(c, "IRON MASKS", 540, 460, t - wt(4, 5) + 0.1, 126, YELLOW, 0.0, -3)


def d_glass(c, lt, d, t, cam):
    if wt(5, 4) - 0.05 < t < wt(5, 7): pop_text(c, "STRONGER GLASS!", 540, 420, t - wt(5, 4) + 0.05, 104, GRN, 0.0, -3)
    if t > wt(5, 10) - 0.05: pop_text(c, "LET ME OUT!", 540, 420, t - wt(5, 10) + 0.05, 124, RED_, 0.0, -4)


def d_string(c, lt, d, t, cam):
    e = wt(6, 12); u = ease(clamp((t - wt(6, 9) + 0.25) / 0.5))
    if u > 0: x, y, ppm = cam.project((0, 4.04, 0)); rat(c, lerp(-200, x - 235, u), y - 26, 1.25, 1, t); rat(c, lerp(1280, x + 235, u), y - 26, 1.2, -1, t + 0.4)
    if wt(6, 6) - 0.05 < t < wt(6, 9): pop_text(c, "STRING?", 540, 420, t - wt(6, 6) + 0.05, 130, YELLOW, 0.0, -3)
    if t > e: pop_text(c, "SNAP!", 540, 420, t - e, 150, RED_, 0.0, -5)


def d_cut(c, lt, d, t, cam):
    if t > wt(7, 8) - 0.05: pop_text(c, "IT CUTS IN!", 540, 420, t - wt(7, 8) + 0.05, 130, RED_, 0.0, -4)


def d_1844(c, lt, d, t, cam):
    j = put(JACQ, c, cam, -0.25, 2.0, t, h=1.75, expr="smile" if t < wt(8, 8) else "grin", look=(0.5, 0), arms=(20, 20, 118, 15)); h, s = j["hand_r"], j["s"]; r = 74 * s
    o = skia.Rect.MakeLTRB(h[0] - r, h[1] - r * 1.6, h[0] + r, h[1] + r * 0.4); c.drawOval(o, P((210, 60, 54))); c.drawOval(o, P(INK, stroke=8)); c.drawOval(o.makeInset(r * 0.32, r * 0.32), P((242, 193, 78))); c.drawOval(o.makeInset(r * 0.32, r * 0.32), P(INK, stroke=5)); sparkle(c, h[0] + r, h[1] - r * 1.5, 40, t) if t > wt(8, 8) else None
    chip_in(c, "1844", 290, t - wt(8, 1), 110, bg=NAVY)


def d_plate(c, lt, d, t, cam):
    if t > wt(8, 13) - 0.02: pop_text(c, "METAL PLATE!", 540, 420, t - wt(8, 13) + 0.02, 122, YELLOW, 0.0, -3)


def d_hold(c, lt, d, t, cam):
    for w, y, z, nm, sd in ((1, 4.4, 0.4, "WIRE", 1), (6, 4.98, 0.3, "PLATE", -1), (9, 4.75, 0.3, "CORK", 1)):
        u = back(clamp((t - wt(9, w)) / 0.25))
        if u > 0 and t < wt(9, 12):
            x, Y, ppm = cam.project((z * sd, y, 0.1)); X = 540 + sd * 370; YY = Y + (130 if w == 1 else -130); c.drawLine(X, YY, lerp(X, x, u), lerp(YY, Y, u), P(INK, stroke=17)); c.drawLine(X, YY, lerp(X, x, u), lerp(YY, Y, u), P(YELLOW, stroke=9)); chip_in(c, nm, YY + 18, t - wt(9, w), 62, x=X, bg=NAVY)
    if t > wt(9, 12) - 0.05: pop_text(c, "IT HOLDS!", 540, 420, t - wt(9, 12) + 0.05, 140, GRN, 0.0, -3)


def turns(t): return 6 * clamp((t - wt(10, 4) + 0.15) / (wt(10, 8) + 0.25 - wt(10, 4)))


def d_turn(c, lt, d, t, cam):
    n = turns(t)
    if n > 0 and t < wt(10, 10): pop_text(c, f"{max(1, int(math.ceil(n - 0.02)))} / 6", 540, 330, t - wt(10, 4) + 0.15, 170, YELLOW, 0.0, 0)


def d_why(c, lt, d, t, cam):
    a = (62, 110, 62, 110); put(HOST, c, cam, -1.35, 1.6, t, h=1.95, expr="worried", look=(0.2, -0.6), arms=a); put(GUEST, c, cam, 1.35, 1.5, t, h=1.85, expr="flat", look=(-0.2, -0.6), arms=a)
    pop_text(c, "WHY 6?", 540, 330, lt, 150, YELLOW, 0.05, -3)
    if t > wt(10, 13) - 0.05: pop_text(c, "NO PROOF!", 540, 1230, t - wt(10, 13) + 0.05, 130, RED_, 0.0, -4)


def d_aim(c, lt, d, t, cam):
    ok = t < wt(11, 10) - 0.05; k = ease(clamp((t - wt(11, 10) + 0.05) / 0.35)); j = put(HOST, c, cam, -0.78, 0.0, t, h=1.8, expr="smile" if ok else "worried", look=(0.4, -0.3) if ok else (0.7, 0), arms=(20, 20, 74, 14), bob=False); put(GUEST, c, cam, 0.86, 0.0, t, h=1.7, expr="smile" if ok else "shock", look=(-0.7, 0), arms=(20, 20, 20, 20) if ok else (20, 20, 118, 15), bob=False)
    h, s = j["hand_r"], j["s"]; rot = lerp(-4, 66, k); bott(c, h[0], h[1], rot, 1.15 * s); c.drawCircle(h[0], h[1], 17 * s, P(HOST.skin)); c.drawCircle(h[0], h[1], 17 * s, P(INK, stroke=6)); an = math.radians(rot); tx, ty = h[0] + 226 * s * math.sin(an), h[1] - 226 * s * math.cos(an); cork2(c, tx, ty, 24 * s, rot)
    if ok: v = back(clamp((t - wt(11, 5) + 0.1) / 0.25)); X, Y = tx, lerp(ty - 260 * s, ty - 14 * s, v); c.drawCircle(X, Y, 24 * s, P(HOST.skin, v)); c.drawCircle(X, Y, 24 * s, P(INK, v, stroke=6))
    if t < wt(11, 5): chip_in(c, "AT MIDNIGHT", 290, lt, 84, bg=NAVY)
    if ok and t > wt(11, 5) - 0.05: pop_text(c, "HAND ON THE CORK!", 540, 330, t - wt(11, 5) + 0.05, 98, GRN, 0.0, -3)
    if not ok: pop_text(c, "NOT AT A FACE!", 540, 560, t - wt(11, 10) + 0.05, 116, RED_, 0.0, -3); u = back(clamp((t - wt(11, 13)) / 0.2)); x, y = 560, 760; q = 90 * u; [c.drawLine(x - q, y - f * q, x + q, y + f * q, P(col, stroke=w)) for w, col in ((52, INK), (34, (230, 60, 50))) for f in (1, -1)] if u > 0 else None


def d_end(c, lt, d, t, cam):
    pair(c, cam, t, "grin", a1=(20, 20, 60, 100), a2=(60, 100, 20, 20))
    if t > wt(11, 19) - 0.05: pop_text(c, "STILL A CANNON!", 540, 1230, t - wt(11, 19) + 0.05, 106, RED_, 0.0, -3)


# ------------------------------------------------------------------ shots
def flyc(t): return 9 * max(0, t - F0)
def wig(a): return lambda t: 0.1 + 0.16 * abs(math.sin((t - a) * 7))


SHOTS = [
    S(0.0, "champ", WIDE, L(shk=0.5, tw=0.4), d_hook),
    S(wt(0, 9) - 0.05, "champ", CLOSE, L(cage=0, plate=0, shk=lambda t: 1.4 if t < F0 else 0, fly=lambda t: flyc(t) if t > F0 else 0.12 * seg(t, wt(0, 12), F0), roll=lambda t: 5 * max(0, t - F0)), d_cannon),
    S(wt(1, 0) - 0.05, "champ", WIDE2, L(), d_tire),
    S(wt(2, 0) - 0.05, "champ", WIDE, L(cage=0, plate=0, shk=lambda t: 1.2 if t < G0 else 0, fly=lambda t: 0 if t < G0 else 40), d_speed),
    S(wt(3, 0) - 0.05, "champ", CELL, L(cell=1, bot=False), d_blow),
    S(wt(4, 0) - 0.05, "champ", CELL, L(cell=1, bot=False), d_mask),
    S(wt(5, 0) - 0.05, "champ", CLOSE2, L(cell=1, cage=0, plate=0, shk=lambda t: 1.0 if t > wt(5, 5) else 0, fly=lambda t: 0 if t < wt(5, 7) else wig(wt(5, 7))(t)), d_glass),
    S(wt(6, 0) - 0.05, "champ", CLOSE, L(cell=1, cage=0, plate=0, str=lambda t: 1 if t < wt(6, 12) else 0.5, shk=0.4, fly=lambda t: 11 * max(0, t - wt(6, 12)), roll=lambda t: 5 * max(0, t - wt(6, 12))), d_string),
    S(wt(7, 0) - 0.05, "champ", CLOSE2, L(cell=1, cage=1, plate=0, lift=lambda t: -0.14 * seg(t, wt(7, 8), wt(7, 12)), cut=lambda t: seg(t, wt(7, 8), wt(7, 12)), fly=lambda t: 0.08 * seg(t, wt(7, 8), wt(7, 12)), shk=0.5), d_cut),
    S(wt(8, 0) - 0.05, "champ", CELL, L(cell=1, bot=False), d_1844),
    S(wt(8, 11) - 0.05, "champ", CLOSE, L(cell=1, cage=0, plate=1, pl=lambda t: 1.0 * (1 - ease(clamp((t - wt(8, 11)) / (wt(8, 13) - wt(8, 11)))))), d_plate),
    S(wt(9, 0) - 0.05, "champ", CLOSE, L(cell=1, shk=lambda t: 1.2 if t < wt(9, 10) else 0), d_hold),
    S(wt(10, 0) - 0.05, "champ", KEY, L(tw=lambda t: math.pi * turns(t)), d_turn),
    S(wt(10, 9) - 0.05, "champ", WIDE2, L(), d_why),
    S(wt(11, 0) - 0.05, "champ", AIM, L(bot=False), d_aim),
    S(wt(11, 16) - 0.05, "champ", WIDE, L(shk=0.5, tw=0.4), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("WHY CHAMPAGNE", "WEARS A CAGE")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=83)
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
    for l_, w_, n_, g_ in ((0, 8, "pop-medium-in", -10), (0, 17, "cinematic-slam-big", -8), (1, 6, "boom-hit-medium", -10), (2, 3, "whoosh-medium-soft", -8), (2, 6, "pop-medium-in", -12), (2, 13, "cinematic-slam-big", -7),
                           (3, 1, "pop-small-in", -14), (3, 11, "cinematic-slam-big", -8), (3, 12, "boom-hit-medium", -10), (3, 13, "boom-hit-medium", -12), (4, 4, "whoosh-medium-soft", -10), (4, 5, "boom-hit-medium", -12), (5, 4, "tone-ding-high", -10), (5, 10, "pop-medium-in", -12),
                           (6, 6, "pop-medium-in", -12), (6, 9, "whoosh-medium-soft", -12), (6, 12, "boom-hit-medium", -8), (7, 8, "whoosh-medium-soft", -10), (7, 12, "pop-medium-in", -12), (8, 1, "pop-small-in", -12), (8, 8, "shimmer-medium-bright", -12), (8, 13, "boom-hit-medium", -9),
                           (9, 1, "pop-small-in", -10), (9, 6, "pop-small-in", -10), (9, 9, "pop-small-in", -10), (9, 12, "tone-ding-high", -8), (10, 4, "time-clock-fast", -12), (10, 9, "pop-medium-in", -12), (10, 13, "pop-medium-in", -12), (11, 5, "pop-medium-in", -12), (11, 10, "boom-hit-medium", -10), (11, 19, "cinematic-slam-big", -9)):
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
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep24_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep24.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
