# Réduit le drapeau aux trois tailles de HOI4 (TGA 32 bits, origine en bas à gauche comme le jeu).
import sys, os
from PIL import Image, ImageFilter
src, mod = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGBA")
for sub, size in (("", (82, 52)), ("medium", (41, 26)), ("small", (10, 7))):
    small = im.resize(size, Image.LANCZOS)
    if size[0] >= 41:
        small = small.filter(ImageFilter.UnsharpMask(radius=0.8, percent=50, threshold=1))
    d = os.path.join(mod, "gfx", "flags", sub); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "FRA_neutrality.tga")
    small.save(p, orientation=-1)
    chk = Image.open(p); print(os.path.relpath(p, mod), chk.size, chk.mode, chk.info.get("orientation"))
