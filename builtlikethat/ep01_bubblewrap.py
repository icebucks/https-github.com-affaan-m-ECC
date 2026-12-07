"""Built Like That #1 – Bubble wrap was supposed to be wallpaper.
python3 ep01_bubblewrap.py still|render"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
import blt
from ep01_lines import LINES
from voice import narrate

NAME = "BLT01_BubbleWrap"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
for l in LINES: l["say"] = l.get("say", l["text"]).replace("*", "")
V = narrate(LINES, OUT, "ep01")
WORDS = V["words"]; TOTAL = V["dur"] + 0.6
def wt(line, k=0): return wtime(WORDS, line, k)

AL = Guy(hair="side", hcol=(86, 56, 38), suit=(70, 100, 168), tie=(228, 84, 62), seed=1)
MARC = Guy(hair="curly", hcol=(48, 38, 34), suit=(128, 124, 120), tie=(70, 132, 214), glasses=True, seed=3)
LADY = Guy(hair="long", hcol=(176, 96, 52), suit=(226, 112, 150), dress=True, collar=False, seed=5)
BOSS = Guy(hair="bald", hcol=(128, 116, 106), suit=(42, 46, 60), mustache=True, tie=(40, 92, 176), seed=7)


def talk(t, k=1.0): return k * max(0, math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))


# ------------------------------------------------------------------ sets
def garage(c, t, stacked=0.0):
    VP[:] = [540, 820]
    wall(c, 1180, (198, 204, 214))
    for i in range(16):      # cinder blocks
        y = 1180 - (i + 1) * 74
        for j in range(-1, 9):
            x = j * 150 + (75 if i % 2 else 0)
            c.drawRect(skia.Rect.MakeXYWH(x, y, 150, 74), P((150, 158, 172), 0.35, stroke=3))
    # open garage door with daylight
    fill_grad(c, skia.Rect.MakeXYWH(-60, 340, 520, 840), 340, 1180, (150, 200, 245), (230, 240, 250))
    c.drawRect(skia.Rect.MakeXYWH(-60, 1000, 520, 180), P((140, 180, 110)))
    c.drawPath(poly([(60, 1180), (360, 1180), (300, 1000), (140, 1000)]), P((170, 170, 168)))
    for k in range(5): c.drawRect(skia.Rect.MakeXYWH(-60, 340 + k * 30, 520, 26), P((214, 214, 220)))
    c.drawRect(skia.Rect.MakeXYWH(-60, 330, 520, 850), P((120, 120, 130), stroke=20))
    # shelf + cans
    box3d(c, 600, 520, 420, 22, 0.08, (150, 110, 80))
    for i, col in enumerate(((220, 80, 70), (70, 140, 210), (240, 200, 70), (110, 190, 120))):
        box3d(c, 625 + i * 95, 430, 70, 90, 0.05, col)
    # lamp + light
    c.drawLine(560, -400, 560, 210, P((60, 60, 70), stroke=5))
    c.drawPath(poly([(500, 250), (620, 250), (590, 205), (530, 205)]), P((70, 120, 90)))
    c.drawCircle(560, 252, 16, P((255, 250, 220)))
    light_cone(c, 560, 255, 900, 1300, 0.16)
    floor(c, 1180, (176, 178, 182))
    c.drawOval(skia.Rect.MakeXYWH(250, 1560, 240, 60), P((120, 122, 128), 0.35, blur=8))
    # workbench
    box3d(c, 640, 1100, 460, 40, 0.10, (170, 120, 80))
    c.drawRect(skia.Rect.MakeXYWH(660, 1140, 24, 200), P((120, 84, 56))); c.drawRect(skia.Rect.MakeXYWH(1060, 1140, 24, 200), P((120, 84, 56)))
    if stacked > 0:
        r = rnd(5)
        for i in range(int(14 * stacked)):
            x = 80 + (i % 7) * 140 + r.uniform(-10, 10); yb = 1250 + (i // 7) * 170
            roll(c, x, yb, 58, 230 + r.uniform(-20, 20))


def livingroom(c, t):
    VP[:] = [540, 860]
    fill_grad(c, skia.Rect.MakeXYWH(-400, -400, W + 800, 1600), -400, 1200, (236, 226, 236), (250, 244, 248))
    bubbles(c, (-200, -200, W + 400, 1400), r=34, tint=(250, 200, 230), a=0.9, sheet=False)
    box3d(c, 260, 360, 300, 220, 0.03, (190, 150, 110))
    c.drawRect(skia.Rect.MakeXYWH(282, 382, 256, 176), P((140, 190, 220)))
    c.drawPath(poly([(282, 558), (380, 450), (450, 520), (538, 430), (538, 558)]), P((110, 160, 100)))
    floor(c, 1200, (190, 140, 100), plank=True)
    box3d(c, 140, 1060, 800, 220, 0.12, (110, 150, 140))          # sofa back
    box3d(c, 100, 1240, 880, 130, 0.14, (124, 168, 156))          # seat
    box3d(c, 70, 1150, 90, 230, 0.1, (100, 140, 130)); box3d(c, 920, 1150, 90, 230, 0.1, (100, 140, 130))


def doorstep(c, t, door=1.0):
    VP[:] = [540, 900]
    fill_grad(c, skia.Rect.MakeXYWH(-400, -400, W + 800, 900), -400, 500, (110, 170, 235), (200, 228, 250))
    c.drawRect(skia.Rect.MakeXYWH(-400, 300, W + 800, 1000), P((236, 222, 196)))
    for i in range(30): c.drawLine(-400, 300 + i * 34, W + 400, 300 + i * 34, P((200, 184, 158), 0.7, stroke=3))
    # door frame + door (opens to the inside = dark gap)
    c.drawRect(skia.Rect.MakeXYWH(560, 520, 360, 700), P((250, 250, 245)))
    c.drawRect(skia.Rect.MakeXYWH(580, 540, 320, 680), P((60, 46, 40)))
    dw = 320 * door
    c.drawRect(skia.Rect.MakeXYWH(580, 540, dw, 680), P((70, 120, 160)))
    if door > 0.3:
        for k in range(2): c.drawRect(skia.Rect.MakeXYWH(600, 580 + k * 320, dw - 40, 260), P((60, 104, 140), stroke=8))
        c.drawCircle(580 + dw - 34, 900, 12, P((240, 200, 90)))
    window(c, 90, 600, 340, 360, t, city=False, panes=(2, 2))
    floor(c, 1220, (180, 170, 160))
    box3d(c, 520, 1220, 440, 50, 0.06, (200, 190, 180))
    for x in (80, 300, 1010):
        for dx, dy, rr in ((0, 0, 80), (60, -30, 70), (-50, -20, 60)):
            c.drawCircle(x + dx, 1250 + dy, rr, P((90, 160, 90)))


def greenhouse(c, t, droop=0.0):
    VP[:] = [540, 860]
    fill_grad(c, skia.Rect.MakeXYWH(-400, -400, W + 800, 1600), -400, 1200, (120, 180, 236), (214, 236, 250))
    c.drawRect(skia.Rect.MakeXYWH(-400, 1050, W + 800, 200), P((130, 190, 120)))
    # glass wall panes with bubble sheets
    for i in range(-1, 6):
        for j in range(3):
            x, y = i * 220 + 20, 120 + j * 320
            bubbles(c, (x + 10, y + 10, 200, 300), r=17, tint=(214, 236, 255), a=0.7)
            c.drawRect(skia.Rect.MakeXYWH(x, y, 220, 320), P((250, 250, 250), stroke=12))
    floor(c, 1220, (150, 120, 96))
    box3d(c, 60, 1280, 960, 60, 0.12, (130, 96, 70))
    for i in range(5): plant(c, 160 + i * 190, 1280, 0.9, droop=droop, t=t)


def computer_room(c, t, cabs=3, shiny=0.0):
    VP[:] = [540, 820]
    wall(c, 1150, (214, 222, 230))
    window(c, 80, 220, 920, 480, t, panes=(4, 2), seed=9)
    floor(c, 1150, (200, 206, 214), tiles=True)
    for i in range(cabs):
        computer(c, 70 + i * 330, 1500, 0.95, t + i, shiny=shiny)


def road(c, t, x_truck, bounce=1.0, cargo=None):
    VP[:] = [540, 900]
    fill_grad(c, skia.Rect.MakeXYWH(-2000, -400, 6000, 1500), -400, 1100, (110, 170, 235), (210, 232, 250))
    for i in range(-6, 12):
        x = i * 300
        c.drawCircle(x, 1100, 260, P((120, 180, 110)))
    c.drawRect(skia.Rect.MakeXYWH(-2000, 1080, 6000, 1600), P((120, 176, 110)))
    c.drawRect(skia.Rect.MakeXYWH(-2000, 1300, 6000, 300), P((86, 88, 96)))
    for i in range(-10, 30): c.drawRect(skia.Rect.MakeXYWH(i * 200, 1440, 110, 14), P((240, 240, 230)))
    for bx in range(-2, 12):   # bumps / potholes
        c.drawOval(skia.Rect.MakeXYWH(bx * 420 + 140, 1508, 120, 22), P((60, 60, 66)))
    truck(c, x_truck, 1540, 1.0, t, bounce=bounce, cargo=cargo)


def factory(c, t, grow=1.0):
    VP[:] = [540, 820]
    wall(c, 1150, (200, 208, 220))
    for i in range(4): window(c, 40 + i * 260, 160, 220, 500, t, panes=(2, 4), city=False)
    floor(c, 1150, (180, 184, 190), tiles=True)
    n = int(18 * grow)
    for i in range(n):
        x = 90 + (i % 6) * 180; yb = 1300 + (i // 6) * 190
        roll(c, x, yb, 66, 250)


def globe(c, t):
    fill_grad(c, skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), -400, H, (40, 60, 120), (110, 90, 170))
    r = rnd(2)
    for i in range(80): c.drawCircle(r.uniform(-200, 1280), r.uniform(-300, 2200), r.uniform(1, 3.5), P(WHITE, r.uniform(0.3, 0.9)))
    gx, gy, R = 540, 900, 330
    c.drawCircle(gx, gy, R + 30, P((120, 180, 255), 0.25, blur=30))
    sh = skia.GradientShader.MakeRadial((gx - 120, gy - 140), R * 1.4, [CI((110, 190, 250)), CI((40, 110, 200))])
    c.drawCircle(gx, gy, R, skia.Paint(AntiAlias=True, Shader=sh))
    c.save(); p = skia.Path(); p.addCircle(gx, gy, R); c.clipPath(p, doAntiAlias=True)
    off = (t * 60) % 900
    for k in range(2):
        for (bx, by, br) in ((-200, -120, 120), (-60, 60, 150), (160, -60, 110), (300, 160, 130), (520, -100, 140), (700, 90, 120)):
            x = gx + bx - off + k * 900
            c.drawCircle(x, gy + by, br, P((110, 196, 110)))
            c.drawCircle(x + br * 0.5, gy + by + br * 0.4, br * 0.6, P((110, 196, 110)))
    c.restore()
    for i in range(8):     # parcels orbiting
        a = t * 0.9 + i * math.tau / 8
        x = gx + math.cos(a) * (R + 150); y = gy + math.sin(a) * (R + 90) * 0.6
        if math.sin(a) < 0 and False: continue
        c.save(); c.translate(x, y); c.rotate(math.degrees(a) * 0.2)
        cardboard(c, -45, -38, 90, 76, 0.06)
        c.restore()


# ------------------------------------------------------------------ shots
def s_hook(c, lt, d, t):
    garage(c, t)
    jA = AL.draw(c, 190, 1880, 1.35, t, expr="grin", arms=(18, 10, 100, -12), look=(0.6, 0))
    jM = MARC.draw(c, 890, 1880, 1.35, t, expr="smile", talk=0, arms=(100, -12, 18, 10), look=(-0.6, 0))
    a, b = jA["hand_r"], jM["hand_l"]
    infl = seg(lt, 1.0, 2.2)
    top = min(a[1], b[1]) - 20; sag = 14 * math.sin(lt * 2)
    bubbles(c, (a[0] - 90, top + sag, b[0] - a[0] + 180, 470), r=30, inflate=0.85 + 0.15 * infl)
    for hp in (a, b): c.drawCircle(*hp, 19, P(SKIN)); c.drawCircle(*hp, 19, P(shade(SKIN, 0.75), 0.6, stroke=3))


def s_wallpaper(c, lt, d, t):
    livingroom(c, t)
    AL.draw(c, 540, 1900, 1.55, t, expr="grin", talk=talk(lt, 0.5), arms=(20, 10, 110, -20), look=(0.3, -0.3))
    if lt > 0.5: sparkle(c, 860, 520, 40 * back(clamp((lt - 0.5) / 0.3)))


def s_1957(c, lt, d, t):
    garage(c, t)
    calendar(c, 840, 640, 1.0 + 0.1 * back(clamp(lt / 0.4)), "1957")
    AL.draw(c, 330, 1820, 1.05, t, expr="smile", arms=(14, 10, 14, 10), look=(0.7, -0.5))
    MARC.draw(c, 620, 1840, 1.05, t, expr="smile", arms=(14, 10, 40, 60), look=(0.7, -0.5))


def s_names(c, lt, d, t):
    garage(c, t)
    jA = AL.draw(c, 280, 1900, 1.5, t, expr="grin", arms=(16, 10, 30, 60), look=(0.5, 0))
    jM = MARC.draw(c, 810, 1920, 1.5, t, expr="smile", talk=talk(lt, 0.4) if t > wt(2, 5) else 0, arms=(30, 60, 16, 10), look=(-0.5, 0))
    u1 = back(clamp((t - wt(2, 0)) / 0.25)); u2 = back(clamp((t - wt(2, 3)) / 0.25))
    if u1 > 0: chip(c, "Al Fielding", 280, 640, 46 * u1, bg=(30, 30, 40))
    if u2 > 0: chip(c, "Marc Chavannes", 810, 640, 46 * u2, bg=(30, 30, 40))


def s_seal(c, lt, d, t):
    # close-up: top sheet comes down on bottom sheet, then rows of bubbles inflate
    VP[:] = [540, 600]
    fill_grad(c, skia.Rect.MakeXYWH(-400, -400, W + 800, H + 800), -400, H, (60, 66, 80), (120, 126, 140))
    box3d(c, 40, 1180, 1000, 120, 0.12, (150, 110, 80))      # table
    tb = wt(3, 7) - V["lines"][3]["t0"]
    down = seg(lt, 0.2, 1.3)
    y_top = lerp(520, 980, down)
    x0, w = 120, 840
    c.drawRect(skia.Rect.MakeXYWH(x0, 980, w, 200), P((214, 236, 255), 0.4))
    c.drawRect(skia.Rect.MakeXYWH(x0, y_top, w, 200), P((214, 236, 255), 0.35))
    c.drawRect(skia.Rect.MakeXYWH(x0, y_top, w, 200), P(WHITE, 0.7, stroke=3))
    if lt > 1.3:
        sweep = clamp((lt - tb) / 1.6)
        def rowmask(cx, cy): return False
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, 980, w * max(0.001, sweep), 200))
        bubbles(c, (x0, 980, w, 200), r=34, inflate=1.0, sheet=False)
        c.restore()
        # roller
        rx = x0 + w * sweep
        c.drawRect(skia.Rect.MakeXYWH(rx - 40, 900, 80, 340), P((90, 96, 110)))
        c.drawRect(skia.Rect.MakeXYWH(rx - 40, 900, 30, 340), P((130, 136, 150)))
    # hands pressing at the edges
    for hx in (150, 930):
        c.drawCircle(hx, y_top + 10, 40, P(SKIN)); c.drawCircle(hx, y_top + 10, 40, P(shade(SKIN, 0.75), 0.5, stroke=3))
        c.drawRect(skia.Rect.MakeXYWH(hx - 34, y_top - 400, 68, 400), P((70, 100, 168) if hx < 500 else (128, 124, 120)))


def s_customers(c, lt, d, t):
    doorstep(c, t, door=1 - seg(lt, 0.1, 0.5))
    LADY.draw(c, 740, 1560, 1.0, t, expr="smile", arms=(20, 10, 40, 40), look=(-0.6, 0))
    jA = AL.draw(c, 300, 1860, 1.35, t, expr="grin", talk=talk(lt, 0.6), arms=(20, 10, 60, 30), look=(0.6, 0))
    roll(c, jA["hand_r"][0] + 40, jA["hand_r"][1] + 160, 70, 320)


def s_nobody(c, lt, d, t):
    doorstep(c, t, door=1 - seg(lt, 0.0, 0.01) + seg(lt, d - 0.6, d - 0.35))
    shake = math.sin(lt * 14) * 0.6
    if lt < d - 0.5:
        LADY.draw(c, 720, 1860, 1.6, t, expr="frown" if lt < 0.6 else "angry", arms=(40, 100, 40, 100), look=(shake, 0), tilt=shake * 6)
    else:
        icon_x(c, 740, 900, 120 * back(clamp((lt - (d - 0.5)) / 0.25)))


def s_greenhouse(c, lt, d, t):
    greenhouse(c, t)
    MARC.draw(c, 540, 1960, 1.5, t, expr="grin", talk=talk(lt, 0.5), arms=(110, -20, 20, 10), look=(0, -0.4))


def s_flop(c, lt, d, t):
    greenhouse(c, t, droop=seg(lt, 0.0, 0.6))
    MARC.draw(c, 540, 1960, 1.5, t, expr="sad", arms=(20, 10, 150, 20) if lt > 0.3 else (20, 10, 20, 10), look=(0, 0.6))
    if lt > 0.4: icon_x(c, 860, 600, 90 * back(clamp((lt - 0.4) / 0.25)))


def s_failures(c, lt, d, t):
    garage(c, t, stacked=1.0)
    box3d(c, 200, 1700, 640, 160, 0.06, (205, 156, 98))
    AL.draw(c, 330, 1860, 1.25, t, expr="tired", arms=(10, 10, 10, 10), sit=True, look=(0, 0.6), bob=False)
    MARC.draw(c, 740, 1860, 1.25, t, expr="sad", arms=(10, 10, 10, 10), sit=True, look=(0, 0.6), bob=False)


def s_ibm(c, lt, d, t):
    computer_room(c, t)
    BOSS.draw(c, 720, 1960, 1.5, t, expr="worried", sweat=1.0, arms=(10, 10, 150, 40), look=(-0.6, -0.3))


def s_computer(c, lt, d, t):
    computer_room(c, t, cabs=1)
    VP[:] = [540, 820]
    BOSS.draw(c, 760, 1940, 1.35, t, expr="worried", arms=(40, 90, 40, 90), look=(-0.7, -0.4), sweat=0.8)


def s_truck(c, lt, d, t):
    x = lerp(-100, 260, lt / max(0.1, d))
    def cargo(cc):
        jig = math.sin(t * 31) * 8
        cardboard(cc, x + 140, 1270 + jig - 70, 180, 160, 0.06)
    road(c, t, x - 200, bounce=1.0, cargo=cargo)
    if lt > 0.3:
        text(c, "BUMP!", x + 300, 1150 - 20 * math.sin(lt * 12), F_CAP, 70, YELLOW, clamp((lt - 0.3) / 0.2), stroke=12)


def s_wrap(c, lt, d, t):
    computer_room(c, t, cabs=0)
    VP[:] = [540, 820]
    computer(c, 390, 1560, 1.0, t)
    cover = seg(lt, 0.2, d - 0.2)
    h = 520 * cover
    bubbles(c, (370, 1560 - h, 340, h), r=26, tint=(214, 236, 255))
    AL.draw(c, 190, 1860, 1.1, t, expr="grin", arms=(20, 10, 70 + 20 * math.sin(lt * 6), 30), look=(0.7, -0.2))
    MARC.draw(c, 890, 1860, 1.1, t, expr="smile", arms=(70 + 20 * math.cos(lt * 6), 30, 20, 10), look=(-0.7, -0.2))


def s_arrived(c, lt, d, t):
    computer_room(c, t, cabs=0)
    VP[:] = [540, 820]
    computer(c, 390, 1560, 1.0, t, shiny=1.0)
    for i in range(5):
        a = lt * 3 + i * 1.3
        sparkle(c, 420 + (i * 97) % 300, 1100 - (i * 131) % 480, 26 + 14 * math.sin(a), 0.9)
    BOSS.draw(c, 850, 1940, 1.25, t, expr="grin", arms=(150, 20, 150, 20), look=(-0.6, -0.2))
    tk = wt(12, 4)
    if t > tk: icon_check(c, 560, 760, 110 * back(clamp((t - tk) / 0.25)))


def s_company(c, lt, d, t):
    factory(c, t, grow=0.3 + 0.7 * seg(lt, 0, d))
    u = back(clamp((t - wt(13, 3)) / 0.3))
    if u > 0:
        rrect(c, 540 - 330 * u, 760, 660 * u, 150, 30, (230, 70, 70))
        if u > 0.6: text(c, "SEALED AIR", 540, 860, F_CAP, 84, WHITE, clamp((u - 0.6) / 0.3))
    AL.draw(c, 300, 1940, 1.3, t, expr="grin", arms=(150, 20, 20, 10), look=(0.3, -0.4))
    MARC.draw(c, 780, 1940, 1.3, t, expr="grin", arms=(20, 10, 150, 20), look=(-0.3, -0.4))


def s_world(c, lt, d, t):
    globe(c, t)


def s_pop(c, lt, d, t):
    garage(c, t)
    tp = wt(15, 7)
    popped = lambda x, y: t > tp + (x - 200) / 2200
    jA = AL.draw(c, 190, 1880, 1.35, t, expr="happy_closed" if t > tp else "smile", arms=(18, 10, 100, -12), look=(0.6, 0.3))
    jM = MARC.draw(c, 890, 1880, 1.35, t, expr="grin", arms=(100, -12, 18, 10), look=(-0.6, 0.3))
    a, b = jA["hand_r"], jM["hand_l"]
    bubbles(c, (a[0] - 90, min(a[1], b[1]) - 20, b[0] - a[0] + 180, 470), r=30, pop=popped)
    for hp in (a, b): c.drawCircle(*hp, 19, P(SKIN)); c.drawCircle(*hp, 19, P(shade(SKIN, 0.75), 0.6, stroke=3))
    if t > tp:
        for i in range(4):
            u = clamp((t - tp - i * 0.08) / 0.35)
            if 0 < u < 1: text(c, "POP!", 360 + i * 120, 1300 - i * 50 - 60 * u, F_CAP, 64, YELLOW, 1 - u, stroke=10)


SHOTS = [
    Shot(0.0, s_hook, cam=(1.12, 1.0), focus=((540, 1250), (540, 1150))),
    Shot(wt(0, 8) - 0.05, s_wallpaper, cam=(1.0, 1.1), focus=((540, 1000), (540, 1050))),
    Shot(wt(1, 0) - 0.05, s_1957, cam=(1.05, 1.3), focus=((640, 1000), (780, 860))),
    Shot(wt(2, 0) - 0.05, s_names, cam=(1.0, 1.08), focus=((540, 1150), (540, 1100))),
    Shot(wt(3, 0) - 0.05, s_seal, cam=(1.0, 1.15), focus=((540, 1050), (540, 1080))),
    Shot(wt(4, 0) - 0.05, s_customers, cam=(1.0, 1.08), focus=((540, 1100), (560, 1100))),
    Shot(wt(5, 0) - 0.05, s_nobody, cam=(1.0, 1.1), focus=((700, 1000), (720, 950))),
    Shot(wt(6, 0) - 0.05, s_greenhouse, cam=(1.0, 1.1), focus=((540, 1050), (540, 1100))),
    Shot(wt(7, 0) - 0.05, s_flop, cam=(1.1, 1.2), focus=((540, 1150), (540, 1150))),
    Shot(wt(8, 0) - 0.05, s_failures, cam=(1.2, 1.0), focus=((540, 1250), (540, 1100))),
    Shot(wt(9, 0) - 0.05, s_ibm, cam=(1.0, 1.12), focus=((540, 1150), (600, 1150))),
    Shot(wt(10, 0) - 0.05, s_computer, cam=(1.0, 1.2), focus=((480, 1150), (380, 1150))),
    Shot(wt(10, 6) - 0.05, s_truck, cam=(1.25, 1.25), focus=((140, 1420), (460, 1420))),
    Shot(wt(11, 0) - 0.05, s_wrap, cam=(1.0, 1.1), focus=((540, 1200), (540, 1200))),
    Shot(wt(12, 0) - 0.05, s_arrived, cam=(1.05, 1.15), focus=((560, 1150), (560, 1100))),
    Shot(wt(13, 0) - 0.05, s_company, cam=(1.0, 1.08), focus=((540, 1100), (540, 1050))),
    Shot(wt(14, 0) - 0.05, s_world, cam=(0.95, 1.1), focus=((540, 960), (540, 940))),
    Shot(wt(15, 0) - 0.05, s_pop, cam=(1.0, 1.15), focus=((540, 1250), (540, 1300))),
]
CHUNKS = caption_chunks(WORDS, maxw=2)
HOOK = ("IT WAS SUPPOSED", "TO BE WALLPAPER")


def overlay(c, t):
    a = 1 - seg(t, 3.0, 3.4)
    if a > 0:
        u = back(clamp(t / 0.3))
        c.save(); c.translate(540, 330); c.scale(u, u)
        text(c, HOOK[0], 0, 0, F_CAP, 70, WHITE, a, stroke=14, scol=(10, 10, 14))
        text(c, HOOK[1], 0, 84, F_CAP, 70, YELLOW, a, stroke=14, scol=(10, 10, 14))
        c.restore()
    if t > TOTAL - 2.6:
        a2 = seg(t, TOTAL - 2.6, TOTAL - 2.3)
        text(c, "Follow for more weird origins", 540, 300, F_SANS, 54, WHITE, a2, stroke=9, scol=(10, 10, 14))


FRAME = build_frame(SHOTS, CHUNKS, TOTAL, overlay)


# ------------------------------------------------------------------ sound
def soundtrack(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kanaele", "data"))
    SR = 48000; n = int((TOTAL + 0.5) * SR)
    mix = np.zeros((n, 2))
    v, sr = sf.read(V["wav"], dtype="float32")
    v = resample_poly(v, 320, 147).astype(np.float32) if sr == 22050 else v
    v = v[: n]; mix[: len(v), 0] += v * 0.95; mix[: len(v), 1] += v * 0.95
    import music
    bed = music.render("lofi", 92, TOTAL + 0.5, dict(outro=TOTAL - 1.5), seed=3)
    if music.SR != SR: bed = resample_poly(bed, SR, music.SR, axis=0)
    bed = bed[:n] / max(1e-6, np.abs(bed).max())
    mix[: len(bed)] += bed * 10 ** (-23 / 20)
    sfxd = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kanaele", "data", "assets", "sfx")
    def put(t, name, db):
        x, s2 = sf.read(f"{sfxd}/{name}.flac", dtype="float32")
        if x.ndim == 1: x = np.stack([x, x], 1)
        if s2 != SR: x = resample_poly(x, SR, s2, axis=0)
        i = int(t * SR); x = x[: n - i]
        mix[i:i + len(x)] += x * 10 ** (db / 20)
    put(0.0, "boom-hit-medium", -10)
    for s in SHOTS[1:]: put(max(0, s.t0 - 0.12), "whoosh-fast-medium", -24)
    put(wt(2, 0), "pop-small-in", -14); put(wt(2, 3), "pop-small-in", -14)
    put(wt(3, 7), "riser-1s-soft", -20)
    put(wt(5, 5) + 0.2, "cinematic-slam-big", -18)
    put(wt(7, 1), "data-decrease-short", -14)
    put(wt(12, 4), "tone-ding-high", -12); put(wt(12, 4), "shimmer-medium-bright", -18)
    put(wt(13, 3), "celebration-popper", -16)
    tp = wt(15, 7)
    for i in range(6): put(tp + i * 0.07, "pop-small-in", -10)
    # loudness: normalise to about -14 LUFS-ish (peak-safe)
    pk = np.abs(mix).max(); mix = mix / max(pk, 1e-6) * 0.95
    sf.write(path, mix.astype(np.float32), SR)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "still"
    os.makedirs(OUT, exist_ok=True)
    if cmd == "still":
        ts = [s.t0 + 0.6 for s in SHOTS]
        stills(FRAME, ts, f"{OUT}/../qa/{NAME}_sheet.jpg")
        print("sheet ok", TOTAL)
    elif cmd == "render":
        v = f"{OUT}/{NAME}_v.mp4"; a = f"{OUT}/{NAME}_a.wav"
        render(FRAME, TOTAL, v)
        soundtrack(a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", v, "-i", a, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-shortest", f"{OUT}/{NAME}.mp4"], check=True)
        print("done", f"{OUT}/{NAME}.mp4")
