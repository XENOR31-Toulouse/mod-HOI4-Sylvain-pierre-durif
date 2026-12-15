# Planche de contrôle des candidats portraits : une ligne par commissariat, numérotés comme dans index.json.
import json, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(HERE, "work", "portraits", "dl")
index = json.load(open(os.path.join(DL, "index.json"), encoding="utf-8"))
TW, TH = 160, 160
rows = [t for t in sorted(index) if index[t]]
sheet = Image.new("RGB", (60 + 8 * (TW + 6), len(rows) * (TH + 6) + 6), (35, 35, 35))
d = ImageDraw.Draw(sheet)
for r, tag in enumerate(rows):
    y = 6 + r * (TH + 6)
    d.text((8, y + TH // 2 - 6), tag, fill=(255, 220, 120))
    for k, c in enumerate(index[tag][:8]):
        im = Image.open(c["file"]).convert("RGB")
        im.thumbnail((TW, TH))
        x = 60 + k * (TW + 6)
        sheet.paste(im, (x + (TW - im.width) // 2, y + (TH - im.height) // 2))
        d.rectangle((x, y, x + 16, y + 14), fill=(0, 0, 0))
        d.text((x + 4, y + 1), str(k), fill=(255, 255, 255))
out = os.path.join(HERE, "work", "portraits", "planche_candidats.png")
sheet.save(out)
print(out)
