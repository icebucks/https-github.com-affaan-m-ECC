"""Built Like That – toolkit for cartoon story explainers (1080x1920, 30 fps).
Big-head cartoon characters, one-point-perspective sets, word-by-word captions, shot list synced to the narration."""
import math, os, re, subprocess, json
import numpy as np
import skia

W, H, FPS = 1080, 1920, 30
_HERE = os.path.dirname(os.path.abspath(__file__))
_POP = "/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf"
F_CAP = skia.Typeface.MakeFromFile(_POP if os.path.exists(_POP) else os.path.join(_HERE, "..", "beyondexcuses", "fonts", "Poppins-Bold.ttf"))
F_SANS = skia.Typeface.MakeFromFile("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf")
INK = (28, 26, 34)
WHITE = (250, 250, 246)
YELLOW = (255, 214, 64)
OUTL = (34, 30, 40)
SKIN = (255, 214, 178)
SKIN2 = (226, 170, 128)
SKIN3 = (150, 98, 70)


# ------------------------------------------------------------------ basics
def C(rgb, a=1.0): return skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a)
def CI(rgb, a=1.0): return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(255 * max(0, min(1, a))))


def P(rgb, a=1.0, stroke=0, blur=0, cap=True):
    p = skia.Paint(AntiAlias=True, Color4f=C(rgb, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(stroke)
        if cap: p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def lerp(a, b, u): return a + (b - a) * u
def lerpc(c1, c2, u): return tuple(lerp(x, y, u) for x, y in zip(c1, c2))
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def back(x):   # overshoot ease
    x = clamp(x); s = 1.7; x -= 1; return x * x * ((s + 1) * x + s) + 1
def shade(rgb, k): return tuple(clamp(v * k, 0, 255) if k < 1 else v + (255 - v) * (k - 1) for v in rgb)


def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    if close: p.close()
    return p


def grad_v(y0, y1, c0, c1, a=1.0):
    return skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [CI(c0, a), CI(c1, a)])


def fill_grad(c, path_or_rect, y0, y1, c0, c1, a=1.0):
    p = skia.Paint(AntiAlias=True, Shader=grad_v(y0, y1, c0, c1, a))
    if isinstance(path_or_rect, skia.Path): c.drawPath(path_or_rect, p)
    else: c.drawRect(path_or_rect, p)


def rrect(c, x, y, w, h, r, col, a=1.0, top=None):
    """rounded box with a soft top-light gradient (top colour = lighter)"""
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r)
    p = skia.Paint(AntiAlias=True, Shader=grad_v(y, y + h, top or shade(col, 1.12), col, a))
    c.drawRRect(rr, p)


def text(c, s, x, y, tf, size, rgb, a=1.0, align="center", stroke=0, scol=INK, spacing=0):
    f = skia.Font(tf, size)
    w = f.measureText(s) + spacing * max(0, len(s) - 1)
    x0 = x - w / 2 if align == "center" else (x - w if align == "right" else x)
    def draw(p):
        if spacing:
            xx = x0
            for ch in s:
                c.drawString(ch, xx, y, f, p); xx += f.measureText(ch) + spacing
        else: c.drawString(s, x0, y, f, p)
    if stroke:
        sp = P(scol, a, stroke=stroke); draw(sp)
    draw(P(rgb, a))
    return w


def soft_shadow(c, x, y, w, h=None, a=0.35):
    h = h or w * 0.18
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2, y - h / 2, w, h), P((0, 0, 0), a, blur=max(2, h * 0.35)))


def vignette(c, amt=0.45):
    sh = skia.GradientShader.MakeRadial((W / 2, H / 2), H * 0.72, [CI((0, 0, 0), 0), CI((0, 0, 0), amt)], [0.55, 1.0])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=sh))


def light_cone(c, x, y, w, h, a=0.12, col=(255, 244, 210)):
    path = poly([(x - 30, y), (x + 30, y), (x + w / 2, y + h), (x - w / 2, y + h)])
    p = skia.Paint(AntiAlias=True, Shader=grad_v(y, y + h, col, col, 1.0))
    p.setShader(skia.GradientShader.MakeLinear([(0, y), (0, y + h)], [CI(col, a), CI(col, 0)]))
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
    c.drawPath(path, p)


def rnd(seed):
    return np.random.default_rng(seed)


# ------------------------------------------------------------------ perspective
VP = [540, 760]      # vanishing point (set per scene)


def toward(p, k):
    """point moved toward the vanishing point by k (0 = front plane, 1 = vanishing point)"""
    return (p[0] + (VP[0] - p[0]) * k, p[1] + (VP[1] - p[1]) * k)


def box3d(c, x, y, w, h, d, col, a=1.0, top=None, side=None, outline=True):
    """box whose front face is the rect (x, y, w, h); depth d in 'k' units * 1000 (0.1 = shallow)"""
    k = d
    A, B, Cc, D = (x, y), (x + w, y), (x + w, y + h), (x, y + h)
    A2, B2, C2, D2 = toward(A, k), toward(B, k), toward(Cc, k), toward(D, k)
    topc = top or shade(col, 1.18); sidec = side or shade(col, 0.78)
    # top face (if box is below the vanishing point) or bottom (above)
    if y > VP[1]: c.drawPath(poly([A, B, B2, A2]), P(topc, a))
    elif y + h < VP[1]: c.drawPath(poly([D, Cc, C2, D2]), P(shade(col, 0.6), a))
    if x + w < VP[0]: c.drawPath(poly([B, Cc, C2, B2]), P(sidec, a))
    elif x > VP[0]: c.drawPath(poly([A, D, D2, A2]), P(sidec, a))
    p = skia.Paint(AntiAlias=True, Shader=grad_v(y, y + h, shade(col, 1.06), shade(col, 0.92), a))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), p)
    if outline:
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(shade(col, 0.6), 0.35 * a, stroke=2))


# ------------------------------------------------------------------ sets
def floor(c, y0, col, plank=None, tiles=False, lines=14):
    fill_grad(c, skia.Rect.MakeXYWH(-400, y0, W + 800, H - y0 + 400), y0, H, shade(col, 0.86), shade(col, 1.08))
    lc = shade(col, 0.72)
    if plank or tiles:
        for i in range(-lines, lines + 1):
            xb = 540 + i * 170
            k = (y0 - VP[1]) / (H + 300 - VP[1])
            xt = VP[0] + (xb - VP[0]) * k
            c.drawLine(xt, y0, xb, H + 300, P(lc, 0.45, stroke=3))
        if tiles:
            yy = y0; step = 18
            while yy < H + 300:
                c.drawLine(-400, yy, W + 400, yy, P(lc, 0.4, stroke=3)); step *= 1.32; yy += step
    c.drawRect(skia.Rect.MakeXYWH(-400, y0 - 6, W + 800, 14), P(shade(col, 0.55), 0.55))   # skirting shadow


def wall(c, y1, col, stripes=0, col2=None):
    fill_grad(c, skia.Rect.MakeXYWH(-400, -400, W + 800, y1 + 400), -400, y1, shade(col, 0.82), shade(col, 1.04))
    if stripes:
        for i in range(-6, 16):
            x = i * stripes
            c.drawRect(skia.Rect.MakeXYWH(x, -400, stripes * 0.5, y1 + 400), P(col2 or shade(col, 0.94), 0.5))


def window(c, x, y, w, h, t=0.0, night=False, city=True, seed=3, frame=(236, 238, 242), panes=(2, 2), snow=False):
    sky = ((40, 52, 96), (88, 96, 150)) if night else ((120, 176, 236), (206, 230, 250))
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    fill_grad(c, skia.Rect.MakeXYWH(x, y, w, h), y, y + h, *sky)
    if city:
        r = rnd(seed); xx = x - 20
        while xx < x + w:
            bw = r.uniform(70, 150); bh = r.uniform(0.35, 0.85) * h
            col = (70, 86, 128) if night else (150, 170, 200)
            c.drawRect(skia.Rect.MakeXYWH(xx, y + h - bh, bw, bh), P(shade(col, r.uniform(0.85, 1.1))))
            for wy in np.arange(y + h - bh + 16, y + h - 10, 26):
                for wx in np.arange(xx + 12, xx + bw - 14, 24):
                    if r.random() < (0.45 if night else 0.8):
                        c.drawRect(skia.Rect.MakeXYWH(wx, wy, 10, 13), P((255, 226, 140) if night else (226, 238, 250), 0.85))
            xx += bw + r.uniform(4, 20)
    else:
        for i in range(3):   # clouds
            cx = x + ((i * 260 + t * 14) % (w + 300)) - 150; cy = y + 60 + i * 70
            for dx, rr in ((0, 40), (40, 52), (90, 38)):
                c.drawCircle(cx + dx, cy, rr, P((255, 255, 255), 0.85))
    c.restore()
    fw = 16
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(shade(frame, 0.7), 1, stroke=fw + 6))
    c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(frame, 1, stroke=fw))
    for i in range(1, panes[0]): c.drawLine(x + w * i / panes[0], y, x + w * i / panes[0], y + h, P(frame, 1, stroke=fw * 0.7))
    for i in range(1, panes[1]): c.drawLine(x, y + h * i / panes[1], x + w, y + h * i / panes[1], P(frame, 1, stroke=fw * 0.7))
    # glass sheen
    c.save(); c.clipRect(skia.Rect.MakeXYWH(x, y, w, h))
    c.drawPath(poly([(x + w * 0.1, y + h), (x + w * 0.35, y), (x + w * 0.48, y), (x + w * 0.23, y + h)]), P((255, 255, 255), 0.10))
    c.restore()


# ------------------------------------------------------------------ character
def _limb(c, a, b, cc, col, w):
    p = skia.Path(); p.moveTo(*a); p.quadTo(*b, *cc) if False else None
    c.drawLine(*a, *b, P(col, 1, stroke=w)); c.drawLine(*b, *cc, P(col, 1, stroke=w))


def _arm_pts(S, a, e, side, L):
    ar = math.radians(a); er = math.radians(a + e)
    E = (S[0] + side * L * math.sin(ar), S[1] + L * math.cos(ar))
    Hh = (E[0] + side * L * math.sin(er), E[1] + L * math.cos(er))
    return E, Hh


class Guy:
    """frontal big-head cartoon person.  draw(c, x, y_feet, ...) returns joints (hands, head)."""
    def __init__(self, skin=SKIN, hair="side", hcol=(70, 48, 36), suit=(60, 72, 110), shirt=WHITE, tie=(200, 60, 60),
                 pants=None, glasses=False, mustache=False, shoes=(40, 34, 36), seed=1, dress=False, collar=True, cheek=True):
        self.skin, self.hair, self.hcol, self.suit, self.shirt, self.tie = skin, hair, hcol, suit, shirt, tie
        self.pants = pants or shade(suit, 0.75); self.glasses, self.mustache, self.shoes = glasses, mustache, shoes
        self.seed, self.dress, self.collar, self.cheek = seed, dress, collar, cheek

    def draw(self, c, x, y, s=1.0, t=0.0, expr="smile", talk=0.0, look=(0, 0), arms=(10, 10, 10, 10), walk=None,
             brow=0.0, blink=True, sweat=0.0, hold=None, lean=0.0, sit=False, tilt=0.0, bob=True, shadow=True):
        R = 128 * s; ow = 4.2 * s
        by = math.sin(t * 2.2 + self.seed) * 3 * s if bob else 0
        hipy = y - 150 * s; shy = y - 268 * s + by
        hx = x + lean * 40 * s; hy = shy - R * 0.86
        if shadow: soft_shadow(c, x, y + 4 * s, 170 * s, 30 * s, 0.35)
        # ---- legs
        if sit:
            for side in (-1, 1):
                hp = (x + side * 22 * s, hipy); kn = (x + side * 30 * s, hipy + 10 * s - 0 * s); ft = (x + side * 34 * s, y)
                kn = (x + side * 26 * s + 0, hipy + 4 * s)
                k1 = (x + side * 30 * s, hipy + 70 * s); k2 = (x + side * 32 * s, y - 8 * s)
                for col, w in ((OUTL, 19 * s + 2 * ow), (self.pants, 19 * s)):
                    c.drawLine(*hp, *k1, P(col, stroke=w)); c.drawLine(*k1, *k2, P(col, stroke=w))
                r_ = skia.Rect.MakeXYWH(x + side * 32 * s - 22 * s + side * 8 * s, y - 16 * s, 44 * s, 20 * s)
                c.drawOval(r_, P(self.shoes)); c.drawOval(r_, P(OUTL, stroke=ow))
        else:
            ph = walk if walk is not None else None
            for side in (-1, 1):
                sw = math.sin(ph * 2 * math.pi + (0 if side < 0 else math.pi)) if ph is not None else 0
                lift = max(0, sw) * 18 * s if ph is not None else 0
                hp = (x + side * 22 * s, hipy)
                ft = (x + side * 26 * s + sw * 26 * s, y - lift)
                kn = (lerp(hp[0], ft[0], 0.5) + side * 3 * s, lerp(hp[1], ft[1], 0.5) - lift * 0.3)
                for col, w in ((OUTL, 19 * s + 2 * ow), (self.pants, 19 * s)):
                    c.drawLine(*hp, *kn, P(col, stroke=w)); c.drawLine(*kn, *ft, P(col, stroke=w))
                r_ = skia.Rect.MakeXYWH(ft[0] - 22 * s + side * 8 * s, ft[1] - 15 * s, 44 * s, 20 * s)
                c.drawOval(r_, P(self.shoes)); c.drawOval(r_, P(OUTL, stroke=ow))
        # ---- arms behind? (drawn after torso so hands are in front)
        # ---- torso
        tx = x + lean * 20 * s
        if self.dress:
            body = poly([(tx - 48 * s, shy), (tx + 48 * s, shy), (tx + 78 * s, hipy + 40 * s), (tx - 78 * s, hipy + 40 * s)])
            fill_grad(c, body, shy, hipy + 40 * s, shade(self.suit, 1.12), shade(self.suit, 0.9))
        else:
            rr = skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(tx - 54 * s, shy - 4 * s, tx + 54 * s, hipy + 14 * s), 34 * s, 34 * s)
            c.drawRRect(rr, P(OUTL, stroke=2 * ow))
            c.drawRRect(rr, skia.Paint(AntiAlias=True, Shader=grad_v(shy, hipy, shade(self.suit, 1.14), shade(self.suit, 0.9))))
            if self.collar:
                c.drawPath(poly([(tx - 22 * s, shy - 2 * s), (tx + 22 * s, shy - 2 * s), (tx, shy + 56 * s)]), P(self.shirt))
                if self.tie:
                    c.drawPath(poly([(tx - 7 * s, shy + 4 * s), (tx + 7 * s, shy + 4 * s), (tx + 10 * s, shy + 60 * s), (tx, shy + 72 * s), (tx - 10 * s, shy + 60 * s)]), P(self.tie))
                for side in (-1, 1):   # lapels
                    c.drawPath(poly([(tx + side * 22 * s, shy - 2 * s), (tx + side * 34 * s, shy + 10 * s), (tx + side * 6 * s, shy + 70 * s)]), P(shade(self.suit, 0.82)))
        # ---- arms
        joints = {}; late = []
        L = 66 * s
        for side, (a, e) in ((-1, arms[0:2]), (1, arms[2:4])):
            S = (tx + side * 48 * s, shy + 14 * s)
            E, Hh = _arm_pts(S, a, e, side, L)
            sleeve = shade(self.suit, 0.95)
            def arm(S=S, E=E, Hh=Hh, sleeve=sleeve, ow=ow):   # bind ow: the open-mouth code below reuses the name
                c.drawLine(*S, *E, P(OUTL, stroke=20 * s + 2 * ow)); c.drawLine(*E, *Hh, P(OUTL, stroke=18 * s + 2 * ow))
                c.drawLine(*S, *E, P(sleeve, stroke=20 * s)); c.drawLine(*E, *Hh, P(sleeve, stroke=18 * s))
                c.drawCircle(*Hh, 15 * s, P(self.skin)); c.drawCircle(*Hh, 15 * s, P(OUTL, stroke=ow))
            if a > 95 or Hh[1] < shy - 20 * s: late.append(arm)
            else: arm()
            joints["hand_l" if side < 0 else "hand_r"] = Hh
        # ---- head
        c.save()
        if tilt: c.rotate(tilt, hx, hy + R * 0.8)
        hc = self.hcol
        if self.hair == "long":
            c.drawPath(poly([(hx - R * 1.02, hy - R * 0.2), (hx + R * 1.02, hy - R * 0.2), (hx + R * 1.08, hy + R * 1.05), (hx - R * 1.08, hy + R * 1.05)]), P(shade(hc, 0.9)))
        for side in (-1, 1):   # ears
            c.drawCircle(hx + side * R * 0.97, hy + R * 0.08, R * 0.17, P(shade(self.skin, 0.93)))
            c.drawCircle(hx + side * R * 0.97, hy + R * 0.08, R * 0.17, P(OUTL, stroke=ow))
        sh = skia.GradientShader.MakeRadial((hx - R * 0.35, hy - R * 0.4), R * 1.5, [CI(shade(self.skin, 1.08)), CI(self.skin), CI(shade(self.skin, 0.86))], [0, 0.5, 1])
        c.drawCircle(hx, hy, R, skia.Paint(AntiAlias=True, Shader=sh))
        c.drawCircle(hx, hy, R, P(OUTL, stroke=ow * 1.3))
        self._hair(c, hx, hy, R)
        # eyes
        ex = R * 0.36; ey = hy - R * 0.02; er = R * 0.235
        bl = blink and ((t * 0.37 + self.seed * 0.29) % 1.0) < 0.045
        lx, ly = look
        for side in (-1, 1):
            cx = hx + side * ex
            if bl or expr in ("happy_closed",):
                c.drawArc(skia.Rect.MakeXYWH(cx - er * 0.8, ey - er * 0.3, er * 1.6, er * 0.9), 200, 140, False, P(INK, stroke=5 * s))
                continue
            eh = er * (1.18 if expr in ("shock", "open_wide") else 1.0)
            c.drawOval(skia.Rect.MakeXYWH(cx - er, ey - eh, 2 * er, 2 * eh), P(WHITE))
            c.drawOval(skia.Rect.MakeXYWH(cx - er, ey - eh, 2 * er, 2 * eh), P(INK, 0.9, stroke=3.2 * s))
            pr = R * (0.085 if expr == "shock" else 0.11)
            px = cx + lx * er * 0.42; py = ey + ly * er * 0.42
            c.drawCircle(px, py, pr, P(INK)); c.drawCircle(px - pr * 0.35, py - pr * 0.4, pr * 0.32, P(WHITE))
            if expr in ("sad", "tired"):     # heavy lids
                c.drawRect(skia.Rect.MakeXYWH(cx - er - 2, ey - eh - 2, 2 * er + 4, eh * 0.85), P(shade(self.skin, 0.95)))
                c.drawLine(cx - er, ey - eh * 0.2, cx + er, ey - eh * 0.2, P(INK, stroke=3.5 * s))
        if self.glasses:
            for side in (-1, 1):
                c.drawCircle(hx + side * ex, ey, er * 1.25, P(INK, stroke=5 * s))
            c.drawLine(hx - ex + er * 1.25, ey, hx + ex - er * 1.25, ey, P(INK, stroke=5 * s))
        # brows
        bang = {"angry": 16, "sad": -16, "worried": -14, "shock": -4, "smug": 6}.get(expr, 0) + brow
        braise = {"shock": 0.16, "worried": 0.06, "open_wide": 0.12}.get(expr, 0)
        for side in (-1, 1):
            bx = hx + side * ex; byy = ey - er - R * (0.13 + braise)
            ang = -math.radians(bang) * side          # angry = inner ends down (was inverted until ep20)
            dx = math.cos(ang) * R * 0.17; dy = math.sin(ang) * R * 0.17
            c.drawLine(bx - dx, byy - dy, bx + dx, byy + dy, P(shade(hc, 0.85) if self.hair != "bald" else (90, 70, 60), stroke=7 * s))
        # nose
        c.drawArc(skia.Rect.MakeXYWH(hx - R * 0.07, hy + R * 0.12, R * 0.14, R * 0.14), 10, 160, False, P(shade(self.skin, 0.7), stroke=3.5 * s))
        if self.cheek:
            for side in (-1, 1):
                c.drawCircle(hx + side * R * 0.55, hy + R * 0.32, R * 0.11, P((255, 140, 130), 0.28, blur=R * 0.04))
        # mouth
        mx, my = hx, hy + R * 0.48
        op = clamp(talk)
        if self.mustache:
            pass
        if expr in ("grin", "happy_closed") or (expr == "smile" and op > 0.05):
            w = R * 0.36; hgt = R * (0.2 + 0.12 * op)
            m = skia.Path(); m.moveTo(mx - w, my - hgt * 0.15); m.quadTo(mx, my - hgt * 0.35, mx + w, my - hgt * 0.15)
            m.quadTo(mx + w * 0.7, my + hgt * 1.3, mx, my + hgt * 1.2); m.quadTo(mx - w * 0.7, my + hgt * 1.3, mx - w, my - hgt * 0.15); m.close()
            c.drawPath(m, P((110, 30, 40)))
            c.save(); c.clipPath(m, doAntiAlias=True)
            c.drawRect(skia.Rect.MakeXYWH(mx - w, my - hgt * 0.4, 2 * w, hgt * 0.42), P(WHITE))
            c.drawCircle(mx, my + hgt * 1.25, w * 0.5, P((230, 100, 110)))
            c.restore()
            c.drawPath(m, P(INK, stroke=3.5 * s))
        elif expr in ("shock", "open_wide") or op > 0.05:
            ow = R * (0.13 + 0.06 * op if expr not in ("shock", "open_wide") else 0.17)
            oh = R * (0.08 + 0.17 * op if expr not in ("shock", "open_wide") else 0.26)
            c.drawOval(skia.Rect.MakeXYWH(mx - ow, my - oh * 0.4, 2 * ow, 2 * oh), P((110, 30, 40)))
            c.drawOval(skia.Rect.MakeXYWH(mx - ow * 0.6, my + oh * 0.7, ow * 1.2, oh * 0.8), P((230, 100, 110)))
            c.drawOval(skia.Rect.MakeXYWH(mx - ow, my - oh * 0.4, 2 * ow, 2 * oh), P(INK, stroke=3.5 * s))
        elif expr in ("frown", "sad", "angry", "worried"):
            c.drawArc(skia.Rect.MakeXYWH(mx - R * 0.22, my + R * 0.02, R * 0.44, R * 0.3), 200, 140, False, P(INK, stroke=5 * s))
        elif expr in ("flat", "tired"):
            c.drawLine(mx - R * 0.16, my + R * 0.06, mx + R * 0.16, my + R * 0.06, P(INK, stroke=5 * s))
        elif expr == "smug":
            m = skia.Path(); m.moveTo(mx - R * 0.2, my + R * 0.05); m.quadTo(mx + R * 0.05, my + R * 0.16, mx + R * 0.24, my - R * 0.04)
            c.drawPath(m, P(INK, stroke=5 * s))
        else:   # smile
            c.drawArc(skia.Rect.MakeXYWH(mx - R * 0.26, my - R * 0.18, R * 0.52, R * 0.32), 20, 140, False, P(INK, stroke=5 * s))
        if self.mustache:
            m = skia.Path(); m.moveTo(mx, my - R * 0.06)
            m.quadTo(mx - R * 0.2, my - R * 0.2, mx - R * 0.3, my - R * 0.0); m.quadTo(mx - R * 0.15, my - R * 0.02, mx, my - R * 0.02)
            m.quadTo(mx + R * 0.15, my - R * 0.02, mx + R * 0.3, my - R * 0.0); m.quadTo(mx + R * 0.2, my - R * 0.2, mx, my - R * 0.06)
            c.drawPath(m, P(shade(hc, 0.8)))
        if sweat > 0:
            sx, sy = hx + R * 0.8, hy - R * 0.45 + (t * 60 % 40) * s
            d = skia.Path(); d.moveTo(sx, sy - 22 * s); d.quadTo(sx + 14 * s, sy + 6 * s, sx, sy + 10 * s); d.quadTo(sx - 14 * s, sy + 6 * s, sx, sy - 22 * s)
            c.drawPath(d, P((140, 200, 255), sweat))
        c.restore()
        for f in late: f()
        joints.update(head=(hx, hy), R=R, shoulder_y=shy, chest=(tx, shy + 50 * s), hip=(x, hipy))
        return joints

    def _hair(self, c, hx, hy, R):
        hc = self.hcol; st = self.hair
        if st == "side":
            p = skia.Path(); p.moveTo(hx - R * 1.0, hy - R * 0.05)
            p.cubicTo(hx - R * 1.1, hy - R * 1.25, hx + R * 1.1, hy - R * 1.3, hx + R * 1.0, hy - R * 0.1)
            p.quadTo(hx + R * 0.82, hy - R * 0.55, hx + R * 0.35, hy - R * 0.62)
            p.quadTo(hx - R * 0.2, hy - R * 0.4, hx - R * 0.55, hy - R * 0.62)
            p.quadTo(hx - R * 0.86, hy - R * 0.5, hx - R * 1.0, hy - R * 0.05); p.close()
            c.drawPath(p, P(hc)); c.drawPath(p, P(OUTL, stroke=R * 0.035))
        elif st == "curly":
            for i in range(11):
                a = math.radians(200 + i * 14)
                c.drawCircle(hx + math.cos(a) * R * 0.92, hy + math.sin(a) * R * 0.9, R * 0.26, P(hc))
            c.drawCircle(hx, hy - R * 0.72, R * 0.4, P(hc))
        elif st == "bald":
            for side in (-1, 1):
                c.drawArc(skia.Rect.MakeXYWH(hx - R * 1.02, hy - R * 0.9, R * 2.04, R * 1.8), 160 if side < 0 else -20, 40 if side < 0 else 40, False, P(hc, stroke=R * 0.14))
        elif st in ("long", "bob"):
            p = skia.Path(); p.moveTo(hx - R * 1.05, hy + R * 0.3)
            p.cubicTo(hx - R * 1.2, hy - R * 1.3, hx + R * 1.2, hy - R * 1.3, hx + R * 1.05, hy + R * 0.3)
            p.quadTo(hx + R * 0.8, hy - R * 0.3, hx + R * 0.2, hy - R * 0.55); p.quadTo(hx - R * 0.5, hy - R * 0.6, hx - R * 1.05, hy + R * 0.3); p.close()
            c.drawPath(p, P(hc))
        elif st == "helmet":
            c.drawArc(skia.Rect.MakeXYWH(hx - R * 1.0, hy - R * 1.08, R * 2.0, R * 1.5), 180, 180, True, P((255, 196, 40)))
            c.drawRect(skia.Rect.MakeXYWH(hx - R * 1.12, hy - R * 0.36, R * 2.24, R * 0.12), P((230, 170, 30)))
            c.drawRect(skia.Rect.MakeXYWH(hx - R * 0.08, hy - R * 1.05, R * 0.16, R * 0.7), P((255, 220, 110)))
        elif st == "flat":
            c.drawPath(poly([(hx - R * 0.95, hy - R * 0.3), (hx - R * 0.8, hy - R * 1.02), (hx + R * 0.8, hy - R * 1.02), (hx + R * 0.95, hy - R * 0.3), (hx + R * 0.7, hy - R * 0.62), (hx - R * 0.7, hy - R * 0.62)]), P(hc))
        elif st == "cap":
            c.drawArc(skia.Rect.MakeXYWH(hx - R * 0.98, hy - R * 1.05, R * 1.96, R * 1.4), 180, 180, True, P(hc))
            c.drawRect(skia.Rect.MakeXYWH(hx - R * 0.2, hy - R * 0.4, R * 1.3, R * 0.14), P(shade(hc, 0.8)))


# ------------------------------------------------------------------ props
def bubbles(c, rect, t=0.0, inflate=1.0, a=1.0, r=None, tint=(214, 236, 255), sheet=True, pop=None, seed=0):
    """bubble-wrap sheet in rect (x, y, w, h). inflate 0..1 (row-wise sweep if <1 is handled by caller)"""
    x, y, w, h = rect
    r = r or max(10, min(w, h) / 9)
    if sheet:
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P(tint, 0.30 * a))
        c.drawRect(skia.Rect.MakeXYWH(x, y, w, h), P((255, 255, 255), 0.55 * a, stroke=3))
    step = r * 2.35; row = 0
    yy = y + step * 0.55
    while yy < y + h - r * 0.6:
        xx = x + step * (0.55 + (0.5 if row % 2 else 0))
        while xx < x + w - r * 0.6:
            rr = r * clamp(inflate)
            if pop is not None and pop(xx, yy): rr = r * 0.35
            if rr > 1:
                c.drawCircle(xx, yy, rr, P(tint, 0.42 * a))
                c.drawCircle(xx, yy, rr, P((255, 255, 255), 0.75 * a, stroke=max(1.5, r * 0.12)))
                c.drawCircle(xx - rr * 0.35, yy - rr * 0.38, rr * 0.22, P((255, 255, 255), 0.95 * a))
            xx += step
        yy += step * 0.88; row += 1


def roll(c, x, y, r, length, a=1.0, tint=(214, 236, 255)):
    """standing roll of bubble wrap, bottom centre at (x, y)"""
    top = y - length
    c.drawRect(skia.Rect.MakeXYWH(x - r, top, 2 * r, length), P(tint, 0.55 * a))
    bubbles(c, (x - r, top, 2 * r, length), r=r * 0.16, a=a * 0.9, tint=tint, sheet=False)
    for side in (-1, 1): c.drawLine(x + side * r, top, x + side * r, y, P((255, 255, 255), 0.7 * a, stroke=3))
    c.drawOval(skia.Rect.MakeXYWH(x - r, top - r * 0.3, 2 * r, r * 0.6), P(shade(tint, 1.06), a))
    for k in (0.75, 0.5, 0.25):
        c.drawOval(skia.Rect.MakeXYWH(x - r * k, top - r * 0.3 * k, 2 * r * k, r * 0.6 * k), P((180, 200, 225), 0.8 * a, stroke=2.5))
    c.drawOval(skia.Rect.MakeXYWH(x - r * 0.12, top - r * 0.04, r * 0.24, r * 0.08), P((150, 160, 180), a))


def cardboard(c, x, y, w, h, d=0.08, a=1.0, open_=0.0, label=None):
    col = (205, 156, 98)
    box3d(c, x, y, w, h, d, col, a)
    c.drawRect(skia.Rect.MakeXYWH(x + w / 2 - w * 0.07, y, w * 0.14, h * 0.45), P((230, 200, 150), 0.9 * a))
    if label: text(c, label, x + w / 2, y + h * 0.75, F_SANS, h * 0.16, (110, 70, 40), a)
    if open_ > 0:
        for side in (-1, 1):
            ang = open_ * 120
            px = x if side < 0 else x + w
            c.save(); c.translate(px, y); c.rotate(-ang * side)
            c.drawRect(skia.Rect.MakeXYWH(0 if side < 0 else -w / 2, -6, w / 2, 12) if False else skia.Rect.MakeXYWH(0 if side < 0 else -w / 2, -h * 0.02, w / 2 * side * side, h * 0.05), P(shade(col, 0.9), a))
            c.restore()


def computer(c, x, y, s=1.0, t=0.0, a=1.0, shiny=0.0):
    """1960-style mainframe cabinet: bottom-left at (x, y)"""
    w, h = 300 * s, 520 * s
    box3d(c, x, y - h, w, h, 0.10, (172, 182, 196), a)
    c.drawRect(skia.Rect.MakeXYWH(x + 18 * s, y - h + 20 * s, w - 36 * s, 60 * s), P((60, 70, 90), a))
    for i in range(10):
        on = (math.sin(t * 7 + i * 1.7) > 0.2)
        c.drawCircle(x + 38 * s + i * 25 * s, y - h + 50 * s, 6 * s, P((255, 90, 70) if i % 3 == 0 else (120, 230, 140), a * (1 if on else 0.35)))
    for k, cy in enumerate((y - h + 180 * s, y - h + 330 * s)):
        for side in (-1, 1):
            cx = x + w / 2 + side * 70 * s
            c.drawCircle(cx, cy, 58 * s, P((48, 52, 62), a)); c.drawCircle(cx, cy, 52 * s, P((92, 72, 56), a))
            c.save(); c.rotate(t * 90 * (1 if k == 0 else -1), cx, cy)
            for j in range(3):
                c.drawLine(cx, cy, cx + 44 * s * math.cos(j * 2.09), cy + 44 * s * math.sin(j * 2.09), P((60, 50, 42), a, stroke=5 * s))
            c.restore(); c.drawCircle(cx, cy, 12 * s, P((200, 200, 210), a))
    c.drawRect(skia.Rect.MakeXYWH(x + 20 * s, y - 110 * s, w - 40 * s, 80 * s), P((150, 160, 176), a))
    for i in range(6): c.drawLine(x + 30 * s, y - 100 * s + i * 12 * s, x + w - 30 * s, y - 100 * s + i * 12 * s, P((120, 128, 142), a, stroke=3 * s))
    if shiny > 0:
        c.drawPath(poly([(x + 40 * s, y), (x + 120 * s, y - h), (x + 170 * s, y - h), (x + 90 * s, y)]), P((255, 255, 255), 0.22 * shiny))


def truck(c, x, y, s=1.0, t=0.0, bounce=0.0, a=1.0, cargo=None):
    """side view truck, rear-left wheel contact at (x, y); drives right"""
    jig = math.sin(t * 23) * bounce * 10 * s
    c.save(); c.translate(0, jig)
    box3d(c, x, y - 300 * s, 430 * s, 230 * s, 0.03, (236, 236, 232), a)
    c.drawRect(skia.Rect.MakeXYWH(x + 440 * s, y - 230 * s, 170 * s, 160 * s), P((230, 80, 70), a))
    c.drawPath(poly([(x + 470 * s, y - 220 * s), (x + 560 * s, y - 220 * s), (x + 600 * s, y - 150 * s), (x + 470 * s, y - 150 * s)]), P((170, 214, 245), a))
    c.drawRect(skia.Rect.MakeXYWH(x - 10 * s, y - 80 * s, 630 * s, 22 * s), P((70, 70, 80), a))
    if cargo: cargo(c)
    c.restore()
    for wx in (x + 80 * s, x + 340 * s, x + 520 * s):
        c.drawCircle(wx, y - 34 * s, 40 * s, P((34, 34, 40), a)); c.drawCircle(wx, y - 34 * s, 16 * s, P((180, 180, 190), a))
        c.save(); c.rotate(t * 600, wx, y - 34 * s); c.drawLine(wx - 14 * s, y - 34 * s, wx + 14 * s, y - 34 * s, P((90, 90, 100), a, stroke=4 * s)); c.restore()


def plant(c, x, y, s=1.0, droop=0.0, t=0.0, a=1.0):
    c.drawPath(poly([(x - 42 * s, y - 70 * s), (x + 42 * s, y - 70 * s), (x + 32 * s, y), (x - 32 * s, y)]), P((200, 110, 70), a))
    c.drawRect(skia.Rect.MakeXYWH(x - 48 * s, y - 84 * s, 96 * s, 18 * s), P((214, 124, 80), a))
    green = lerpc((90, 180, 90), (150, 140, 80), droop)
    for i, ang in enumerate((-40, -15, 10, 35)):
        ang2 = ang + droop * (60 if ang > 0 else -60) + math.sin(t * 2 + i) * 3
        r = math.radians(ang2)
        L = 120 * s * (1 - 0.15 * droop)
        ex = x + math.sin(r) * L; ey = y - 84 * s - math.cos(r) * L
        c.drawLine(x, y - 84 * s, ex, ey, P(shade(green, 0.8), a, stroke=6 * s))
        c.save(); c.rotate(ang2, ex, ey)
        c.drawOval(skia.Rect.MakeXYWH(ex - 22 * s, ey - 40 * s, 44 * s, 70 * s), P(green, a)); c.restore()


def calendar(c, x, y, s, year, a=1.0):
    c.drawRect(skia.Rect.MakeXYWH(x - 110 * s, y, 220 * s, 250 * s), P(WHITE, a))
    c.drawRect(skia.Rect.MakeXYWH(x - 110 * s, y, 220 * s, 62 * s), P((214, 64, 60), a))
    for i in range(5): c.drawCircle(x - 80 * s + i * 40 * s, y + 6 * s, 7 * s, P((60, 60, 70), a))
    text(c, year, x, y + 175 * s, F_SANS, 92 * s, INK, a)
    c.drawRect(skia.Rect.MakeXYWH(x - 110 * s, y, 220 * s, 250 * s), P((0, 0, 0), 0.15 * a, stroke=3))


def icon_check(c, x, y, r, a=1.0, col=(70, 200, 110)):
    c.drawCircle(x, y, r, P(col, a)); c.drawCircle(x, y, r, P(WHITE, a, stroke=r * 0.1))
    c.drawPath(poly([(x - r * 0.45, y), (x - r * 0.1, y + r * 0.35), (x + r * 0.5, y - r * 0.35)], close=False), P(WHITE, a, stroke=r * 0.2))


def icon_x(c, x, y, r, a=1.0, col=(230, 70, 70)):
    c.drawCircle(x, y, r, P(col, a)); c.drawCircle(x, y, r, P(WHITE, a, stroke=r * 0.1))
    for d in (1, -1): c.drawLine(x - r * 0.4, y - r * 0.4 * d, x + r * 0.4, y + r * 0.4 * d, P(WHITE, a, stroke=r * 0.2))


def sparkle(c, x, y, r, a=1.0, col=(255, 255, 255)):
    p = skia.Path(); p.moveTo(x, y - r); p.quadTo(x, y, x + r, y); p.quadTo(x, y, x, y + r); p.quadTo(x, y, x - r, y); p.quadTo(x, y, x, y - r)
    c.drawPath(p, P(col, a))


def chip(c, s, x, y, size=40, col=WHITE, bg=INK, a=1.0):
    f = skia.Font(F_SANS, size); w = f.measureText(s) + size * 1.1
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2, y - size * 1.05, w, size * 1.5), size * 0.4, size * 0.4), P(bg, 0.85 * a))
    text(c, s, x, y, F_SANS, size, col, a)


# ------------------------------------------------------------------ captions + shots
def caption_chunks(words, maxw=2):
    """group narration words into on-screen chunks (<= maxw words, break at punctuation)"""
    out = []; cur = []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or re.search(r"[.,!?…]$", w["w"].replace("*", "")):
            out.append(cur); cur = []
    if cur: out.append(cur)
    res = []
    for i, ch in enumerate(out):
        t0 = ch[0]["t0"] - 0.04
        t1 = out[i + 1][0]["t0"] - 0.04 if i + 1 < len(out) else ch[-1]["t1"] + 0.5
        t1 = min(t1, ch[-1]["t1"] + 0.55)
        res.append(dict(t0=t0, t1=t1, words=ch))
    return res


def draw_caption(c, chunks, t, y=1450, size=84):
    for ch in chunks:
        if ch["t0"] <= t < ch["t1"]:
            u = clamp((t - ch["t0"]) / 0.09)
            sc = 0.82 + 0.18 * back(u)
            toks = [(w["w"].replace("*", ""), "*" in w["w"]) for w in ch["words"]]
            f = skia.Font(F_CAP, size); sp = f.measureText(" ")
            widths = [f.measureText(s) for s, _ in toks]
            total = sum(widths) + sp * (len(toks) - 1)
            fs = min(1.0, 860 / max(1, total))
            c.save(); c.translate(540, y); c.scale(sc * fs, sc * fs)
            x = -total / 2
            for (s, hi), wd in zip(toks, widths):
                col = YELLOW if hi else WHITE
                text(c, s, x, 0, F_CAP, size, col, 1.0, align="left", stroke=16, scol=(10, 10, 14))
                x += wd + sp
            c.restore()


def wtime(words, line, k=0):
    """start time of word k of narration line `line` (k may be negative)"""
    ws = [w for w in words if w["line"] == line]
    return ws[k]["t0"]


class Shot:
    def __init__(self, t0, fn, cam=(1.0, 1.08), focus=((540, 960), (540, 960)), **kw):
        self.t0, self.fn, self.cam, self.focus, self.kw = t0, fn, cam, focus, kw


def build_frame(shots, chunks, total, overlay=None):
    shots = sorted(shots, key=lambda s: s.t0)
    ends = [s.t0 for s in shots[1:]] + [total]

    def frame(c, t):
        idx = 0
        for i, s in enumerate(shots):
            if t >= s.t0: idx = i
        s = shots[idx]; d = ends[idx] - s.t0; lt = t - s.t0; u = clamp(lt / max(0.1, d))
        z = lerp(s.cam[0], s.cam[1], ease(u) * 0.7 + u * 0.3)
        fx = lerp(s.focus[0][0], s.focus[1][0], ease(u)); fy = lerp(s.focus[0][1], s.focus[1][1], ease(u))
        c.save()
        c.translate(540, 960); c.scale(z, z); c.translate(-fx, -fy)
        s.fn(c, lt, d, t, **s.kw)
        c.restore()
        vignette(c, 0.38)
        if overlay: overlay(c, t)
        draw_caption(c, chunks, t)
    return frame


def render(frame_fn, t_end, out, t0=0.0, sub=1):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    tmp = out[:-4] + ".part.mp4"
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for f in range(int(round(t0 * FPS)), int(t_end * FPS)):
        acc = None
        for k in range(sub):
            t = (f + (k - (sub - 1) / 2) / sub * 0.5) / FPS if sub > 1 else f / FPS
            c.clear(skia.ColorBLACK); frame_fn(c, max(0.0, t))
            arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
            acc = arr.astype(np.uint16) if acc is None else acc + arr
        ff.stdin.write(((acc // sub) if sub > 1 else acc).astype(np.uint8).tobytes())
    ff.stdin.close()
    if ff.wait() == 0: os.replace(tmp, out)


def stills(frame_fn, ts, path, cols=4):
    from PIL import Image, ImageDraw
    ims = []
    for tt in ts:
        surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.ColorBLACK); frame_fn(c, tt)
        im = Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]).resize((324, 576))
        ImageDraw.Draw(im).text((8, 8), f"{tt:.2f}", fill=(255, 255, 0))
        ims.append(im)
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (324 * cols, 576 * rows))
    for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 324, (i // cols) * 576))
    sheet.save(path, quality=85)
