"""Profilbild für Built Like That: Kopf von Al auf Gelb -> out/avatar.png (1024x1024)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blt import *
from PIL import Image
S = 1024
surf = skia.Surface(S, S); c = surf.getCanvas()
c.drawRect(skia.Rect.MakeWH(S, S), skia.Paint(Shader=skia.GradientShader.MakeRadial((S / 2, S / 2), S * 0.7, [CI((255, 226, 90)), CI((250, 180, 40))])))
bubbles(c, (0, 0, S, S), r=40, tint=(255, 255, 255), a=0.35, sheet=False)
AL = Guy(hair="side", hcol=(86, 56, 38), suit=(70, 100, 168), tie=(228, 84, 62), seed=1)
AL.draw(c, S / 2, S * 1.26, 2.05, 0.0, expr="grin", arms=(10, 10, 10, 10), look=(0.2, -0.1), blink=False, shadow=False, bob=False)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "avatar.png")
Image.fromarray(surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[:, :, :3]).save(out)
print(out)
