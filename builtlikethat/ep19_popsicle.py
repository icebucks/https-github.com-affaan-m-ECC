"""Wait, That's Why?! #19 – The Popsicle was an accident by an 11-year-old (Frank Epperson, 1905).   python3 ep19_popsicle.py still|render"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from blt3d import Cam as C, Shot3D, place, make_job, render_backgrounds, build_frame3d
from ep19_lines import LINES
from voice import narrate

NAME = "BLT19_Popsicle"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FRAMES = os.path.join(OUT, "frames_ep19")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep19")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

BOY = Guy(hair="side", hcol=(150, 92, 46), suit=(92, 140, 190), tie=None, seed=301)
DAD = Guy(hair="side", hcol=(120, 78, 44), suit=(92, 140, 190), mustache=True, tie=(150, 50, 50), seed=303)
KID1 = Guy(hair="curly", hcol=(150, 92, 46), suit=(238, 176, 60), tie=None, seed=305)
KID2 = Guy(hair="long", hcol=(176, 110, 52), suit=(226, 112, 150), dress=True, collar=False, seed=307)
CROWD = [Guy(hair="flat", hcol=(60, 50, 44), suit=(150, 96, 60), tie=(240, 200, 80), seed=309), Guy(hair="long", hcol=(176, 96, 52), suit=(110, 170, 230), dress=True, collar=False, seed=311),
         Guy(hair="cap", hcol=(200, 70, 60), suit=(90, 140, 90), tie=None, seed=313), Guy(hair="curly", hcol=(48, 38, 34), suit=(238, 130, 90), tie=None, seed=315)]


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
CUP = (0.02, 0.72, -0.98)
PINK = (242, 80, 106)
HOOKC = (([0.35, 1.0, -0.2], [0.02, 0.78, -0.98], 45), ([0.25, 0.95, -0.35], [0.02, 0.8, -0.98], 45))
PORCHW = (([0.5, 1.35, 2.3], [0.35, 0.95, -1.2], 48), ([0.45, 1.3, 2.0], [0.35, 0.95, -1.2], 48))
STIRC = (([-0.3, 1.25, 1.6], [-0.3, 0.85, -1.0], 44), ([-0.27, 1.2, 1.35], [-0.27, 0.85, -1.0], 44))
BOYW = (([-0.2, 1.35, 2.6], [-0.25, 0.95, -1.1], 46), ([-0.22, 1.3, 2.3], [-0.25, 0.92, -1.1], 46))
FAMW = (([0.1, 1.4, 3.3], [0.1, 0.95, -1.0], 46), ([0.12, 1.35, 3.0], [0.1, 0.95, -1.0], 46))
YEARC = (([0.35, 1.2, 1.4], [0.15, 0.85, -1.1], 46), ([0.3, 1.15, 1.1], [0.12, 0.82, -1.1], 46))
LEAVEC = (([0.75, 1.25, 1.5], [0.9, 0.95, -1.3], 50), ([0.4, 1.05, 0.7], [0.3, 0.8, -1.1], 50))
NIGHTC = (([-0.3, 0.95, 0.35], [0.1, 0.95, -1.2], 50), ([-0.15, 0.9, -0.05], [0.05, 0.8, -1.05], 50))
ICEC = (([0.25, 0.98, -0.25], [0.02, 0.74, -0.98], 42), ([0.12, 0.92, -0.35], [0.02, 0.78, -0.98], 42))
LICKC = (([-0.55, 1.15, 0.9], [-0.6, 0.95, -1.0], 44), ([-0.58, 1.12, 0.7], [-0.6, 0.98, -1.0], 44))
STANDW = (([0.0, 1.5, 3.0], [0.0, 1.25, -1.6], 50), ([0.1, 1.45, 2.5], [0.05, 1.2, -1.6], 50))
STANDC = (([0.35, 1.5, 0.0], [0.05, 1.1, -1.55], 44), ([-0.1, 1.45, -0.1], [-0.05, 1.1, -1.55], 44))
KH = 1.32                                               # child height


def pop2d(c, p, s, rot=0, col=PINK, bite=0):
    c.save(); c.translate(*p); c.rotate(rot); c.scale(s, s)
    st = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-7, -30, 7, 34), 6, 6); c.drawRRect(st, P((226, 189, 133))); c.drawRRect(st, P(INK, stroke=4))
    b = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-28, -122, 28, -24), 24, 24); c.drawRRect(b, P(col)); c.drawRRect(b, P(INK, stroke=5))
    c.drawLine(-12, -100, -12, -50, P((255, 255, 255), 0.55, stroke=7))
    c.restore()


def frost2d(c, t, a):
    dots_field(c, 0, 1080, 0, 1500, 60, t, 5, (225, 240, 255), 0.75 * a, r=5, speed=60)


def kids(c, cam, t, pops=False, cheer=False, talk_=0.0, x0=0.0, z=-1.0):
    for i, (G, x) in enumerate(((KID1, -0.3), (KID2, 0.32))):
        j = put(G, c, cam, x0 + x, z + 0.05 * i, t, h=1.22 + 0.1 * i, expr="grin", look=(-0.4 if i else 0.4, -0.3), talk=talk(t + i * 0.13) * talk_,
                arms=(20, 20, 150, 50) if pops or cheer and int(t * 3 + i) % 2 else (20, 20, 20, 20))
        if pops: pop2d(c, j["hand_r"], 0.75 * j["s"], 8, PINK if i else (255, 154, 60))


# ------------------------------------------------------------------ draws
def d_hook(c, lt, d, t, cam):
    if t < wt(0, 6): ring(c, cam, CUP, lt + 0.3, 0.16, YELLOW)
    if t > wt(0, 7) - 0.05: pop_text(c, "INVENTED!", 540, 1220, t - wt(0, 7) + 0.05, 130, YELLOW, 0.0, -0.05)


def d_1905(c, lt, d, t, cam):
    put(BOY, c, cam, -0.68, -0.9, t, h=KH, expr="grin", look=(0.5, 0.1), arms=(20, 20, 60, 70))
    if t > wt(1, 1) - 0.1: chip_in(c, "1905", 560, t - wt(1, 1) + 0.1, 72)
    if t > wt(1, 5) - 0.1: chip_in(c, "NEAR SAN FRANCISCO", 655, t - wt(1, 5) + 0.1, 52)


def d_mix(c, lt, d, t, cam):
    put(BOY, c, cam, -0.66, -0.95, t, h=KH, expr="smile", look=(0.7, 0.5), arms=(20, 20, 70 + 8 * math.sin(t * 7), 60))
    if t > wt(2, 0) - 0.1: chip_in(c, "FRANK · AGE 11", 315, t - wt(2, 0) + 0.1, 58, bg=(31, 58, 104))
    if t > wt(2, 3) - 0.1: chip_in(c, "SODA POWDER", 405, t - wt(2, 3) + 0.1, 52)
    if t > wt(2, 6) - 0.1: chip_in(c, "+ WATER", 490, t - wt(2, 6) + 0.1, 52)
    if t > wt(2, 10) - 0.05: pop_text(c, "+ A STICK", 540, 1220, t - wt(2, 10) + 0.05, 120, YELLOW, 0.0, -0.05)


def d_bed(c, lt, d, t, cam):
    u = seg(t, wt(3, 1), wt(3, 6))
    if u < 1: put(BOY, c, cam, lerp(0.6, 2.3, u), lerp(-1.3, -1.9, u), t, h=KH, expr="smile", look=(0.6, 0), walk=t * 1.8, arms=(20, 20, 20, 20))
    if wt(3, 4) - 0.1 < t: chip_in(c, "GOODNIGHT!", 560, t - wt(3, 4) + 0.1, 58, bg=(31, 58, 104))
    if t > wt(3, 6): ring(c, cam, CUP, t - wt(3, 6), 0.17, YELLOW)
    if t > wt(3, 11) - 0.05: pop_text(c, "FORGOTTEN", 540, 1220, t - wt(3, 11) + 0.05, 120, (255, 110, 90), 0.0, -0.05)


def d_night(c, lt, d, t, cam):
    frost2d(c, t, seg(t, wt(4, 2), wt(4, 5)))
    if t > wt(4, 5) - 0.05: pop_text(c, "FREEZING", 540, 1220, t - wt(4, 5) + 0.05, 130, (150, 210, 255), 0.0, -0.05)


def d_ice(c, lt, d, t, cam):
    if t > wt(5, 2) - 0.1 and t < wt(5, 11): chip_in(c, "NEXT MORNING", 560, t - wt(5, 2) + 0.1, 56)
    if wt(5, 10) - 0.05 < t < wt(5, 11): pop_text(c, "SOLID ICE", 540, 1220, t - wt(5, 10) + 0.05, 130, (150, 210, 255), 0.0, -0.05)
    if t > wt(5, 13) - 0.05: pop_text(c, "WITH A HANDLE", 540, 1220, t - wt(5, 13) + 0.05, 110, YELLOW, 0.0, -0.05)


def d_lick(c, lt, d, t, cam):
    lk = t > wt(6, 4)
    j = put(BOY, c, cam, -0.6, -1.0, t, h=KH, expr="grin" if t > wt(6, 8) else "smile", look=(0.35, 0.1), arms=(20, 20, 50, 130) if lk else (20, 20, 70, 80))
    pop2d(c, j["hand_r"], 0.8 * j["s"], -14 + (6 * math.sin(t * 9) if lk else 0))
    if t > wt(6, 9) - 0.05: pop_text(c, "DELICIOUS!", 540, 400, t - wt(6, 9) + 0.05, 124, YELLOW, 0.0, -0.05)


def d_years(c, lt, d, t, cam):
    y = 1905 + int(round(18 * seg(t, wt(7, 2), wt(7, 7))))
    chip_in(c, str(y), 560, lt, 96, bg=(31, 58, 104))
    if wt(7, 2) - 0.05 < t < wt(7, 4): pop_text(c, "NOTHING.", 540, 1220, t - wt(7, 2) + 0.05, 130, (255, 110, 90), 0.0, -0.05)
    if t > wt(7, 6) - 0.05: pop_text(c, "ALMOST 20 YEARS", 540, 1220, t - wt(7, 6) + 0.05, 100, YELLOW, 0.0, -0.05)


def d_dad(c, lt, d, t, cam):
    put(DAD, c, cam, 0.62, -1.3, t, h=1.75, expr="smile", look=(-0.5, 0.4), arms=(60, 60, 20, 20))
    if t > wt(8, 4) - 0.2: kids(c, cam, t, pops=t > wt(8, 8), x0=-0.28, z=-0.7)
    if t > wt(8, 1) - 0.1: chip_in(c, "FRANK, ALL GROWN UP", 560, t - wt(8, 1) + 0.1, 50, bg=(31, 58, 104))
    if t > wt(8, 11) - 0.05: pop_text(c, "YUM!", 540, 1220, t - wt(8, 11) + 0.05, 130, YELLOW, 0.0, -0.05)


def d_epsicle(c, lt, d, t, cam):
    if card_base(c, lt, 900, 760):
        pop2d(c, (0, 230), 2.6, 4 * math.sin(t * 2))
        k = back(clamp((t - wt(9, 4) + 0.05) / 0.3))
        if k > 0:
            c.save(); c.translate(0, -230); c.scale(k, k); text(c, "EPSICLE", 0, 0, F_CAP, 130, (60, 100, 170)); c.restore()
            text(c, "EPPERSON + ICICLE", 0, -160, F_CAP, 44, (120, 120, 130), seg(t, wt(9, 4) + 0.3, wt(9, 4) + 0.6))
        if t > wt(9, 7): c.drawLine(-310, -270, -310 + 620 * seg(t, wt(9, 7), wt(9, 8)), -270, P((220, 50, 40), stroke=16))
        c.restore()
    if t > wt(9, 9) - 0.05: pop_text(c, "NOPE.", 540, 400, t - wt(9, 9) + 0.05, 130, (255, 110, 90), 0.0, -0.05)


def d_pops(c, lt, d, t, cam):
    put(DAD, c, cam, 0.62, -1.3, t, h=1.75, expr="grin", look=(-0.5, 0.4), arms=(20, 20, 20, 20))
    kids(c, cam, t, cheer=True, talk_=1.0, x0=-0.28, z=-0.7)
    if t > wt(10, 1) - 0.1: chip_in(c, "DAD = POP", 560, t - wt(10, 1) + 0.1, 62, bg=(150, 60, 100))
    if t > wt(10, 7) - 0.05: pop_text(c, "POP'S 'SICLE", 540, 1220, t - wt(10, 7) + 0.05, 124, YELLOW, 0.0, -0.05)


def d_patent(c, lt, d, t, cam):
    put(DAD, c, cam, 0.0, -1.1, t, h=1.75, expr="grin", look=(0, 0), arms=(120, 40, 120, 40))
    lab = [x for x in ((2, "1924", (30, 30, 40)), (4, "PATENTED", (40, 110, 60)), (6, "RIGHTS SOLD", (31, 58, 104))) if t > wt(11, x[0]) - 0.1]
    if lab: chip_in(c, lab[-1][1], 280, t - wt(11, lab[-1][0]) + 0.1, 72, bg=lab[-1][2])
    k = seg(t, wt(11, 9), wt(11, 12))
    for i, (x, z) in enumerate(((-0.66, -0.75), (0.66, -0.7))):
        if k > i / 2:
            j = put(CROWD[i + 2 if i == 0 else 1], c, cam, x, z, t, h=1.6, expr="grin", look=(-0.3 * x, -0.2), arms=(150, 50, 20, 20) if i else (20, 20, 150, 50))
            pop2d(c, j["hand_l" if i else "hand_r"], 0.8 * j["s"], 6, ((255, 154, 60), (122, 199, 79))[i])
    if t > wt(11, 12) - 0.05: pop_text(c, "EVERYWHERE!", 540, 1220, t - wt(11, 12) + 0.05, 124, YELLOW, 0.0, -0.05)


def d_end(c, lt, d, t, cam):
    ring(c, cam, CUP, lt, 0.16, YELLOW)
    if t > wt(12, 9) - 0.3: pop_text(c, "ONE DIRTY CUP", 540, 1220, t - wt(12, 9) + 0.3, 112, YELLOW, 0.0, -0.05)


# ------------------------------------------------------------------ shots
SHOTS = [
    S(0.0, "porch", HOOKC, L(frozen=True, frost=0.8, pull=lambda t: 0.75 * seg(t, wt(0, 6), wt(0, 8)), spin=lambda t: 0.6 * math.sin(t * 1.5)), d_hook),
    S(wt(1, 0) - 0.05, "porch", BOYW, L(stir=0.5), d_1905),
    S(wt(2, 0) - 0.05, "porch", STIRC, L(stir=lambda t: t * 7), d_mix),
    S(wt(3, 0) - 0.05, "porch", LEAVEC, L(stir=0.5, night=lambda t: 0.75 * seg(t, wt(3, 0) - 0.3, wt(3, 6))), d_bed),
    S(wt(4, 0) - 0.05, "porch", NIGHTC, L(stir=0.5, night=1.0, win=lambda t: 0.9 * (1 - seg(t, wt(4, 1), wt(4, 2))), frozen=lambda t: t > wt(4, 5),
                                          frost=lambda t: seg(t, wt(4, 2), wt(4, 5) + 0.3)), d_night),
    S(wt(5, 0) - 0.05, "porch", ICEC, L(frozen=True, frost=1.0, pull=lambda t: 0.7 * seg(t, wt(5, 11), wt(5, 13) + 0.2)), d_ice),
    S(wt(6, 0) - 0.05, "porch", LICKC, L(frozen=False, empty=True, frost=0.8, notin=True), d_lick),
    S(wt(7, 0) - 0.05, "porch", YEARC, L(empty=True, notin=True, night=lambda t: 0.4 - 0.4 * math.cos((t - wt(7, 2)) * 7) if wt(7, 2) < t < wt(7, 7) else 0.0), d_years),
    S(wt(8, 0) - 0.05, "porch", FAMW, L(empty=True), d_dad),
    S(wt(9, 0) - 0.05, "porch", FAMW, L(empty=True), d_epsicle),
    S(wt(10, 0) - 0.05, "porch", FAMW, L(empty=True), d_pops),
    S(wt(11, 0) - 0.05, "popstand", STANDW, L(n=12), d_patent),
    S(wt(12, 0) - 0.05, "porch", HOOKC, L(frozen=True, frost=0.8, pull=0.0, spin=lambda t: 0.6 * math.sin(t * 1.5)), d_end),
]


CHUNKS = caption_chunks(WORDS, maxw=2)
HOOKTXT = ("INVENTED BY", "AN 11-YEAR-OLD")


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
    bed = music.render("lofi", 100, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=61)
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
    for l_, w_, n_, g_ in ((0, 7, "pop-medium-in", -10), (1, 1, "pop-small-in", -14), (2, 10, "pop-medium-in", -12), (3, 11, "pop-medium-in", -12), (4, 2, "riser-2s-soft", -16),
                           (4, 5, "shimmer-medium-bright", -12), (5, 10, "cinematic-slam-big", -14), (5, 13, "pop-medium-in", -10), (6, 9, "tone-ding-high", -12), (7, 2, "boom-hit-medium", -14),
                           (7, 4, "time-clock-fast", -14), (8, 11, "tone-ding-high", -14), (9, 4, "pop-medium-in", -12), (9, 9, "boom-hit-medium", -14), (10, 7, "cinematic-slam-big", -14),
                           (11, 4, "pop-small-in", -12), (11, 6, "pop-small-in", -12), (11, 12, "tone-ding-high", -10), (12, 9, "cinematic-slam-big", -18)):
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
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES, only=only), f"{OUT}/job_ep19_still.json")
        stills(FRAME, [round(t * FPS) / FPS for t in ts], f"{HERE}/qa/{NAME}_sheet.jpg", cols=7)
        print("sheet ok", TOTAL, len(SHOTS), "shots")
    elif cmd == "render":
        render_backgrounds(make_job(SHOTS, TOTAL, FRAMES), f"{OUT}/job_ep19.json")
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
