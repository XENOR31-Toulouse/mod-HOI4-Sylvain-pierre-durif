# Icônes des designs de Lumière : une par génération de chaque unité, au format d'une icône française du jeu prise pour gabarit.
# Écrit gfx/interface/technologies/gm_lumiere/gm_<id>.dds et interface/gm_lumiere_icones.gfx (GFX_gm_<id>_medium).
# Usage : python icones_designs.py <dossier_hoi4> <dossier_mod> <dossier_travail>
import io, os, sys
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage
V, MOD, WORK = sys.argv[1:4]
T = "gfx/interface/technologies/"
GABARITS = {
    "gm_char_leger": "FRA_light_tank_chassis_1", "gm_char_moyen": "FRA_medium_tank_chassis_1", "gm_char_lourd": "FRA_heavy_tank_chassis_1",
    "gm_chasseur": "FRA_light_plane_1", "gm_bombardier": "FRA_medium_plane_1", "gm_bombardier_lourd": "FRA_heavy_plane_1",
    "gm_cuirasse": "FRA_basic_battleship", "gm_croiseur": "FRA_basic_heavy_cruiser", "gm_porte_avions": "FRA_basic_battleship",
}

def body_box(arr):
    """Emprise du véhicule dans l'icône d'origine, sans le chiffre de génération ni la pierre bleue."""
    r, g, b, al = (arr[..., k].astype(int) for k in range(4))
    m = ((r > 140) & (g > 100) & (b < 150) & (r - b > 50) | (b > r + 35) & (b > 120)) & (al > 150)
    body = al > 100
    lab, _ = ndimage.label(ndimage.binary_dilation(m, iterations=2), structure=np.ones((3, 3)))
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if (m[sl] & (lab[sl] == i)).sum() >= 12 and (al[sl] < 30).mean() > 0.3:
            body[sl] = False
    ys, xs = np.nonzero(body)
    return xs.min(), xs.max() + 1, ys.max() + 1

gfx = ["# Icônes des designs de Lumière (créés quand Durif prend le pouvoir).", "spriteTypes = {"]
os.makedirs(os.path.join(MOD, *T.split("/"), "gm_lumiere"), exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from familles import IDS, famille  # noqa: E402
for uid in IDS:
    gab = GABARITS[famille(uid)]
    van = Image.open(os.path.join(V, T + gab + ".dds")).convert("RGBA")
    bx0, bx1, by1 = body_box(np.asarray(van))
    pr = Image.open(os.path.join(WORK, f"profil_{uid}.png")).convert("RGBA"); pr = pr.crop(pr.getbbox())
    k = min((bx1 - bx0) / pr.width, (by1 - 1) / pr.height)
    small = pr.resize((max(1, round(pr.width * k)), max(1, round(pr.height * k))), Image.LANCZOS)
    small = ImageEnhance.Contrast(small).enhance(1.12).filter(ImageFilter.UnsharpMask(radius=1, percent=60, threshold=2))
    layer = Image.new("RGBA", van.size, (0, 0, 0, 0))
    layer.alpha_composite(small, (bx0 + ((bx1 - bx0) - small.width) // 2, by1 - small.height))
    a = layer.getchannel("A").point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", van.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", van.size, (28, 26, 20, 220)), (0, 0), a)
    out.alpha_composite(layer)
    if uid.startswith("gm_char_"):
        # Les gabarits FRA_*_tank_chassis_1 font 173x77, mais les icônes du concepteur de chars font au plus 131x52 :
        # plus hautes, elles allongent chaque ligne de la liste des châssis et poussent la dernière (lance-flammes) hors du cadre.
        out = out.crop(out.getbbox())
        k = min(127 / out.width, 50 / out.height)
        out = out.resize((round(out.width * k), round(out.height * k)), Image.LANCZOS)
        cadre = Image.new("RGBA", (131, 52), (0, 0, 0, 0))
        cadre.alpha_composite(out, ((131 - out.width) // 2, 52 - out.height - 1))
        out = cadre
    rel = f"{T}gm_lumiere/{uid}.dds"
    out.save(os.path.join(MOD, *rel.split("/")))
    out.save(os.path.join(WORK, f"icone_{uid}.png"))
    gfx.append(f'\tspriteType = {{\n\t\tname = "GFX_{uid}_medium"\n\t\ttexturefile = "{rel}"\n\t}}')
    print(uid, out.size)
gfx.append("}\n")
io.open(os.path.join(MOD, "interface", "gm_lumiere_icones.gfx"), "w", encoding="utf-8", newline="\n").write("\n".join(gfx))
