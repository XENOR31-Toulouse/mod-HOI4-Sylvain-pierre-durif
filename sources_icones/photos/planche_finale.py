# Planche des icônes finales : grande taille (moitié) et taille réelle du jeu (94x86, agrandie x2).
import os, site, sys
sys.path.append(site.getusersitepackages())
from PIL import Image
work, out = sys.argv[1], sys.argv[2]
ids = sys.argv[3:] or sorted(f[:-4] for f in os.listdir(os.path.join(work, "final")) if f.endswith(".png"))
cols = 6
rows = (len(ids) + cols - 1) // cols
big = Image.new("RGBA", (cols * 200, rows * 184), (58, 56, 46, 255))
small = Image.new("RGBA", (cols * 104, rows * 96), (58, 56, 46, 255))
for i, fid in enumerate(ids):
    im = Image.open(os.path.join(work, "final", fid + ".png")).convert("RGBA")
    big.alpha_composite(im.resize((188, 172), Image.LANCZOS), ((i % cols) * 200 + 6, (i // cols) * 184 + 6))
    small.alpha_composite(im.resize((94, 86), Image.LANCZOS), ((i % cols) * 104 + 5, (i // cols) * 96 + 5))
big.save(out + "_grand.png")
small.resize((small.width * 2, small.height * 2), Image.NEAREST).save(out + "_jeu.png")
