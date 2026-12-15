# Rend les drapeaux des Commissariats (work/svg -> work/*.png via VectorCraft) puis les exporte
# aux trois tailles de HOI4 (TGA 32 bits, origine en bas à gauche comme le jeu).
import glob, os, subprocess
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", "..", "grand_monarque"))
WORK = os.path.join(HERE, "work")
V = r"C:\Program Files\VectorCraft\vectorcraft-cli.exe"

for svg in sorted(glob.glob(os.path.join(WORK, "svg", "*.svg"))):
    tag = os.path.splitext(os.path.basename(svg))[0]
    png = os.path.join(WORK, tag + ".png")
    subprocess.run([V, "convert", svg, png, "--width", "1640", "--height", "1040", "--background", "transparent"],
                   check=True, stdout=subprocess.DEVNULL)
    im = Image.open(png).convert("RGBA")
    for sub, size in (("", (82, 52)), ("medium", (41, 26)), ("small", (10, 7))):
        small = im.resize(size, Image.LANCZOS)
        if size[0] >= 41:
            small = small.filter(ImageFilter.UnsharpMask(radius=0.8, percent=50, threshold=1))
        d = os.path.join(MOD, "gfx", "flags", sub)
        os.makedirs(d, exist_ok=True)
        small.save(os.path.join(d, tag + ".tga"), orientation=-1)
    print(tag, "ok")
