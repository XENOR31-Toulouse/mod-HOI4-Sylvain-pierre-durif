# Planches de choix : une ligne par focus, ses 4 photos candidates numérotées.
# Usage : python -I planche_candidats.py <dossier_telechargements> <dossier_sortie>
import json, os, site, sys
sys.path.append(site.getusersitepackages())
from PIL import Image, ImageDraw

dl, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
index = json.load(open(os.path.join(dl, "index.json"), encoding="utf-8"))
ids = list(index)
CELL, LAB, ROWS = 170, 190, 9
for page in range(0, len(ids), ROWS):
    chunk = ids[page:page + ROWS]
    sheet = Image.new("RGB", (LAB + 4 * (CELL + 6), len(chunk) * (CELL + 6)), (40, 40, 40))
    d = ImageDraw.Draw(sheet)
    for r, fid in enumerate(chunk):
        y = r * (CELL + 6)
        d.text((6, y + CELL // 2 - 6), fid.replace("gm_", ""), fill=(240, 220, 160))
        for k, c in enumerate(index[fid]):
            try:
                im = Image.open(c["file"]).convert("RGB")
            except Exception:
                continue
            im.thumbnail((CELL, CELL))
            x = LAB + k * (CELL + 6)
            sheet.paste(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
            d.rectangle((x, y, x + 14, y + 14), fill=(0, 0, 0))
            d.text((x + 4, y + 2), str(k), fill=(255, 255, 0))
    sheet.save(os.path.join(out, f"candidats_{page // ROWS + 1}.png"))
print("planches ecrites")
