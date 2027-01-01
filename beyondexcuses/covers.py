"""Titelbilder (TikTok-Cover) für alle Folgen: Szene + große Schrift im 3:4-Rasterbereich.
python3 covers.py            -> covers/Cover_<N>.jpg + covers/sheet.jpg"""
import os, sys, importlib
os.environ.setdefault("VID_LANG", "en")
import lib
from lib import *
from PIL import Image

EPS = {  # num: (module, scene time, negative, positive)
    1: ("ep1", 8.0, "PLANNER", "DOER"),
    2: ("ep2", 12.5, "OVERTHINKER", "DOER"),
    3: ("ep3", 10.0, "EGO", "HUMILITY"),
    4: ("ep4", 13.6, "EXCUSES", "DISCIPLINE"),
    5: ("ep5", 14.5, "ENVY", "CONTENTMENT"),
    6: ("ep6", 12.4, "COMFORT ZONE", "GROWTH"),
    7: ("ep7", 13.0, "PEOPLE PLEASER", "BOUNDARIES"),
    8: ("ep8", 14.2, "IMPATIENCE", "PATIENCE"),
    9: ("ep9", 13.2, "SCROLLER", "LEARNER"),
    10: ("ep10", 13.2, "GRUDGE", "LETTING GO"),
    11: ("ep11", 12.4, "VICTIM", "OWNER", "ONLY 1|FIXES", 8),   # optional 5th: thumbnail words (≤ 3, "|" = line break)
    12: ("ep12", 8.4, "VICTIM", "OWNER", "HE TURNED|AROUND", 9),   # optional 6th: part number shown on TikTok
    13: ("ep13", 12.2, "PERFECTIONIST", "FINISHER", "3 WEEKS|0 SOLD", 10),
    14: ("ep14", 7.2, "PEOPLE PLEASER", "BOUNDARIES", "NONE|WERE HIS", 11),
    15: ("ep15", 13.1, "TALKER", "WALKER", "SHE'S|ALREADY UP", 12, 400),   # 7th field: scene shift (summit below the title band)
    16: ("ep16", 10.25, "FEAR", "COURAGE", "10 M|BACK DOWN", 13, 260),
    17: ("ep17", 9.85, "COMPARER", "OWN PATH", "3 LOOKS|1 FALL", 14, 230),
    18: ("ep18", 13.1, "EXCUSE CLOCK", "EARLY RISER", "3 SNOOZES|0 KM", 15, 150, 56),   # 8th field: scene x-shift
    19: ("ep19", 12.2, "LONE WOLF", "TEAM PLAYER", "ROLLED BACK|TWICE", 16, 60, 30),
    20: ("ep20", 12.0, "BLAMER", "LEARNER", "180|NOT 250", 17, 80, 0),
    21: ("ep21", 4.2, "QUITTER", "FINISHER", "MILE 20|SAT DOWN", 18, 80, 0),
    22: ("ep22", 8.9, "WAITER", "BUILDER", "3 MONTHS|WAITING", 19, 80, 0),
    23: ("ep23", 9.0, "DISTRACTED", "FOCUSED", "2 HOURS|PAGE 1", 20, 80, 0),
    24: ("ep24", 10.4, "CONSUMER", "CREATOR", "$0|VS $400", 21, 80, 0),
    25: ("ep25", 10.4, "IDEA HOARDER", "SHIPPER", "100 IDEAS|0 DONE", 22, 80, 0),
}
# Retention v2 (22.11.): same cover style, but the words are the open question (never the result) and the scene is taken
# BEFORE the turn. Output covers/Cover_<N>_v2.jpg:  python3 covers.py v2
EPS_V2 = {
    23: ("ep23_v2", 3.0, "DISTRACTED", "FOCUSED", "2 HOURS.|WHO FINISHES?", 20, 10, 0),
    24: ("ep24_v2", 3.4, "CONSUMER", "CREATOR", "SAME $500.|WHO WINS?", 21, 80, 0),
    25: ("ep25_v2", 3.9, "IDEA HOARDER", "SHIPPER", "30 DAYS.|WHO SHIPS?", 22, 80, 0),
    26: ("ep26_v2", 3.6, "SPENDER", "SAVER", "SAME $1.|WHO WINS?", 23, 80, 0),
    27: ("ep27_v2", 3.6, "DAY 1 HERO", "DAILY 1%", "100 DAYS.|WHO LIFTS MORE?", 24, 80, 0),
    28: ("ep28_v2", 3.6, "SPECTATOR", "PLAYER", "60 DAYS.|WHO CAN SHOOT?", 25, 80, 0),
    29: ("ep29_v2", 3.6, "SODA", "WATER", "30 DAYS.|WHO HAS ENERGY?", 26, 80, 0),
    30: ("ep30_v2", 3.2, "ALWAYS LATE", "ALWAYS EARLY", "MOVIE AT 8.|WHO MAKES IT?", 27, 80, 0),
    31: ("ep31_v2", 3.9, "PHONE AT DINNER", "PRESENT", "DINNER FOR 2.|WHO'S THERE?", 28, 80, 0),
    32: ("ep32_v2", 4.4, "GYM SELFIE", "ACTUAL SET", "30 DAYS.|WHO CHANGED?", 29, 80, 0),
    33: ("ep33_v2", 4.6, "DISHES TOMORROW", "DISHES NOW", "7 DAYS.|WHO RUNS OUT?", 30, 80, 0),
    34: ("ep34_v2", 3.6, "ALL-OUT START", "STEADY PACE", "SAME 5K.|WHO WINS?", 31, 80, 0),
    35: ("ep35_v2", 4.4, "I'LL TEXT BACK", "REPLIES", "SAME CHAT.|WHO'S LEFT OUT?", 32, 80, 0),
    36: ("ep36_v2", 3.0, "ONE MORE REP", "GOOD FORM", "8 WEEKS.|WHO DOES 10?", 33, 80, 0),
    37: ("ep37_v2", 4.6, "STARTS MONDAY", "STARTS TODAY", "8 WEEKS.|WHO STARTED?", 34, 80, 0),
    38: ("ep38_v2", 4.6, "NO TIME", "20 MIN A DAY", "30 DAYS.|WHO HAD NO TIME?", 35, 80, 0),
    39: ("ep39_v2", 4.6, "PROJECT GHOST", "CARRIER", "SAME GRADE.|WHO DID THE WORK?", 36, 80, 0),
    40: ("ep40_v2", 4.6, "START AT 11", "STARTS NOW", "DUE AT MIDNIGHT.|WHO MAKES IT?", 37, 80, 0),
    41: ("ep41_v2", 4.6, "BORROWER", "LENDER", "\"JUST 20.\"|HOW MUCH NOW?", 38, 80, 0),
    42: ("ep42_v2", 4.6, "BAG IN THE CAR", "GOES IN", "SAME GYM.|WHO WENT IN?", 39, 80, 0),
    43: ("ep43_v2", 4.6, "ALWAYS CANCELS", "SHOWS UP", "9 DINNERS.|WHO'S IN THE PHOTO?", 40, 80, 0),
    44: ("ep44_v2", 3.0, "STRETCH LATER", "STRETCHES NOW", "42 DAYS.|WHO TOUCHES THEIR TOES?", 41, 80, 0),
    45: ("ep45_v2", 4.6, "ON SPEAKER", "HEADPHONES", "SAME TRAIN.|WHO'S THAT GUY?", 42, 80, 0),
    46: ("ep46_v2", 4.6, "SKIPS LEG DAY", "TRAINS LEGS", "12 WEEKS.|WHO CAN SQUAT?", 43, 80, 0),
    47: ("ep47_v2", 4.6, "NEVER SPLITS", "PAYS HER SHARE", "10 DINNERS.|WHO PAID?", 44, 80, 0),
    48: ("ep48_v2", 4.6, "WATER TOMORROW", "DRINKS NOW", "SAME DAY.|WHO CRASHES AT 3?", 45, 80, 0),
    49: ("ep49_v2", 4.6, "SPOILS EVERYTHING", "KEEPS IT QUIET", "SAME SHOW.|WHO RUINS IT?", 46, 80, 0),
    50: ("ep50_v2", 4.6, "ONE MORE EPISODE", "GOES TO BED", "SAME ALARM.|WHO WAKES UP FINE?", 47, 80, 0),
    51: ("ep51_v2", 5.7, "TAKES WITHOUT ASKING", "ASKS FIRST", "20 DAYS.|WHERE ARE HER HOODIES?", 48, 80, 0),
    52: ("ep52_v2", 4.6, "TOO TIRED", "MOVES ANYWAY", "14 EVENINGS.|WHO HAS ENERGY?", 49, 80, 0),
    53: ("ep53_v2", 4.6, "'ON MY WAY'", "ACTUALLY LEAVES", "75 MINUTES.|WHO SHOWS UP?", 50, 80, 0),
    54: ("ep54_v2", 4.6, "I'LL START MONDAY", "STARTS TODAY", "8 MONDAYS.|WHO ACTUALLY STARTED?", 51, 80, 0),
    55: ("ep55_v2", 4.6, "JUST 1 MINUTE", "PHONE IN DRAWER", "'JUST 1 MINUTE' = 3 HOURS.|WHO'S DONE BY 6?", 52, 80, 0),
    56: ("ep56_v2", 5.6, "SPENDS IT", "SAVES $50", "12 PAYDAYS.|WHO HAS $500?", 53, 80, 0),
    57: ("ep57_v2", 4.6, "CALL BACK LATER", "CALLS NOW", "21 DAYS. NO CALL.|WHO PICKED UP?", 54, 80, 0),
    58: ("ep58_v2", 6.55, "FIX IT LATER", "FIXES IT NOW", "1 LOOSE SCREW.|WHO FIXED IT?", 55, 80, 0),
    59: ("ep59_v2", 6.55, "JUST A TOOTHACHE", "GOES TO THE DENTIST", "SAME TOOTHACHE.|WHO GOT THE ROOT CANAL?", 56, 80, 0),
    60: ("ep60_v2", 6.55, "BACK IT UP LATER", "BACKS UP NOW", "SAME COFFEE SPILL.|WHO LOST EVERY PHOTO?", 57, 80, 0),
    61: ("ep61_v2", 6.75, "MY PASSPORT IS FINE", "CHECKS IT NOW", "SAME TRIP.|WHO GOT STOPPED AT THE GATE?", 58, 80, 0),
    62: ("ep62_v2", 6.75, "I'LL READ IT LATER", "READS THE FINE PRINT", "SAME FREE TRIAL.|WHO PAID $600?", 59, 80, 0),
    63: ("ep63_v2", 6.9, "I DON'T NEED SUNSCREEN", "PUTS IT ON", "SAME BEACH. SAME SUN.|WHO CAN'T SIT DOWN?", 60, 80, 0),
    64: ("ep64_v2", 7.2, "THE SMOKE ALARM'S FINE", "TESTS IT", "SAME TOAST. SAME SMOKE.|WHO GOT WARNED?", 61, 78, 0),
    65: ("ep65_v2", 7.75, "SAME PASSWORD", "PASSWORD MANAGER", "SAME SHOP. SAME HACK.|WHO LOSES EVERYTHING?", 62, 74, 0),
    66: ("ep66_v2", 7.5, "I KNOW THE WAY", "CHECKS THE MAP", "SAME TRAIL. SAME SUMMIT.|WHO GETS THERE?", 63, 80, 0),
    67: ("ep67_v2", 7.5, "NO INSTRUCTIONS", "READS THE MANUAL", "SAME SHELF. SAME BOX.|WHICH ONE HOLDS?", 64, 80, 0),
    68: ("ep68_v2", 7.5, "TAPES THE LIGHT", "CHECKS IT", "SAME CAR. SAME LIGHT.|WHO GETS HOME?", 65, 80, 0),
    69: ("ep69_v2", 7.5, "\"I'LL REMEMBER\"", "WRITES A LIST", "SAME SHOP. 6 THINGS.|WHO FORGOT THE MILK?", 66, 80, 0),
    70: ("ep70_v2", 7.4, "\"IT WON'T RAIN\"", "TAKES AN UMBRELLA", "SAME BUS STOP. SAME CLOUD.|WHO STAYS DRY?", 67, 80, 0),
    71: ("ep71_v2", 7.5, "\"I'M NOT LOST\"", "ASKS FOR DIRECTIONS", "SAME STREET. SAME PIZZA.|WHO EATS FIRST?", 68, 80, 0),
}


def fit(s, maxw, size):
    while size > 40 and skia.Font(F_CAP, size).measureText(s) > maxw: size -= 4
    return size


def cover(num, out):
    mod, t, neg, pos = EPS[num][:4]
    thumb = EPS[num][4] if len(EPS[num]) > 4 else None
    shown = EPS[num][5] if len(EPS[num]) > 5 else num        # TikTok numbering can differ from the file number
    m = importlib.import_module(mod)
    m.COVER = True                                           # episodes that support it drop their speech bubbles
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(skia.ColorBLACK)
    lib.NOW = t
    dy = EPS[num][6] if len(EPS[num]) > 6 else 190
    dx = EPS[num][7] if len(EPS[num]) > 7 else 0
    c.save(); c.translate(dx, dy); m.frame(c, t); c.restore()
    if dx > 0:   # fill the strip the x-shift uncovers with the background column next to it
        import numpy as np
        arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
        arr[:, :dx + 4] = arr[:, dx + 4:dx + 5]
        c.drawImage(skia.Image.fromarray(np.ascontiguousarray(arr), colorType=skia.kRGBA_8888_ColorType), 0, 0)
    # calm dark band for the title; fades into the scene below
    c.drawRect(skia.Rect.MakeWH(W, 860), P((14, 16, 26), 0.93))
    sh = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 860), (0, 1120)], [C((14, 16, 26), 0.93), C((14, 16, 26), 0.0)]))
    c.drawRect(skia.Rect.MakeXYWH(0, 860, W, 260), sh)
    # episode badge
    text(c, "MINDSET SERIES", 540, 330, F_SANS, 34, AMBER, 1.0, spacing=6, stroke=6)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(440, 370, 200, 110), 26, 26), P(AMBER))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(440, 370, 200, 110), 26, 26), P(INK, stroke=6))
    text(c, f"#{shown}", 540, 452, F_CAP, 80, INK, 1.0)
    if thumb:   # thumbnail words (different from the title, same promise): white line + amber line
        l1, l2 = thumb.split("|")
        text(c, l1, 540, 660, F_CAP, fit(l1, 940, 150), (245, 246, 250), 1.0, stroke=20)
        text(c, l2, 540, 830, F_CAP, fit(l2, 940, 150), AMBER, 1.0, stroke=20)
    else:       # matchup
        s1 = fit(neg, 940, 118); s2 = fit(pos, 940, 118)
        text(c, neg, 540, 640, F_CAP, s1, (235, 236, 242), 1.0, stroke=18)
        text(c, "vs", 540, 735, F_CAP, 64, (255, 255, 255), 0.9, stroke=12)
        text(c, pos, 540, 850, F_CAP, s2, AMBER, 1.0, stroke=18)
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]
    Image.fromarray(arr).save(out, quality=92)
    return out


if __name__ == "__main__" and sys.argv[1:2] == ["v2"]:
    d = os.path.dirname(os.path.abspath(__file__))
    EPS.update(EPS_V2)
    files = [cover(n, f"{d}/covers/Cover_{n:02d}_v2.jpg") for n in EPS_V2]
    th = [Image.open(f).crop((0, 240, 1080, 1680)).resize((300, 400)) for f in files[::-1]]
    sheet = Image.new("RGB", (3 * 304, 404), (255, 255, 255))
    for i, im in enumerate(th): sheet.paste(im, (i * 304, 0))
    sheet.save(f"{d}/covers/raster_vorschau_v2.jpg", quality=88)
    sys.exit()

if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]] or list(EPS)
    d = os.path.dirname(os.path.abspath(__file__))
    files = [cover(n, f"{d}/covers/Cover_{n:02d}.jpg") for n in nums]
    # profile grid preview: TikTok shows covers cropped to 3:4 (y 240..1680)
    allf = [f"{d}/covers/Cover_{n:02d}.jpg" for n in sorted(EPS, reverse=True) if os.path.exists(f"{d}/covers/Cover_{n:02d}.jpg")]   # newest first, like the profile
    th = [Image.open(f).crop((0, 240, 1080, 1680)).resize((300, 400)) for f in allf]
    cols = 3; rows = (len(th) + 2) // 3
    sheet = Image.new("RGB", (cols * 304, rows * 404), (255, 255, 255))
    for i, im in enumerate(th): sheet.paste(im, ((i % cols) * 304, (i // cols) * 404))
    sheet.save(f"{d}/covers/raster_vorschau.jpg", quality=88)
