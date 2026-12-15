# Réduit les icônes stylées à 94x86, les enregistre en DDS et fait une planche de contrôle.
import sys, os
from PIL import Image
src, dst, sheet = sys.argv[1:4]
size = tuple(int(v) for v in sys.argv[4].split("x")) if len(sys.argv) > 4 else (94, 86)
names = sorted(f[:-4] for f in os.listdir(src) if f.endswith(".png"))
cols = 9
rows = (len(names) + cols - 1) // cols
planche = Image.new("RGBA", (cols * (size[0] + 10), rows * (size[1] + 10)), (58, 56, 46, 255))
for i, n in enumerate(names):
    im = Image.open(os.path.join(src, n + ".png")).convert("RGBA").resize(size, Image.LANCZOS)
    im.save(os.path.join(dst, n + ".dds"))
    planche.alpha_composite(im, ((i % cols) * (size[0] + 10) + 5, (i // cols) * (size[1] + 10) + 5))
planche.resize((planche.width * 2, planche.height * 2), Image.LANCZOS).save(sheet)
print(len(names), "icônes DDS écrites")
