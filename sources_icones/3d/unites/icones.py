# Fabrique les icônes d'équipement françaises « de Lumière » à partir des profils Blender.
# Chaque icône reprend la taille et l'emplacement de l'icône d'origine, et garde son chiffre de génération.
# Image utilisée seulement par des icônes françaises : remplacée au même chemin.
# Image partagée avec d'autres pays : nouvelle image, et les icônes françaises redirigées vers elle
# (interface/zzz_gm_lumiere_icones.gfx).
# Usage : python icones.py <dossier_hoi4> <dossier_mod> <dossier_travail>
import io, os, re, sys, collections
import numpy as np
from PIL import Image, ImageFilter, ImageEnhance
from scipy import ndimage
V, MOD, WORK = sys.argv[1:4]

RULES = [("gm_char_leger", r"light_tank"), ("gm_char_lourd", r"heavy_tank"), ("gm_char_moyen", r"medium_tank|main_battle_tank"),
         ("gm_canon_celeste", r"(?<!rocket_)artillery[14]|gw_artillery"),
         ("gm_bombardier_lourd", r"strategic_bomber|heavy_plane|large_airframe"),
         ("gm_bombardier", r"tactical_bomber|early_bomber|medium_plane_1|medium_airframe"),
         ("gm_chasseur", r"fighter|light_plane_|small_airframe|CAS\d|naval_bomber"),
         ("gm_cuirasse", r"battleship|ship_hull_heavy"), ("gm_croiseur", r"heavy_cruiser|ship_hull_cruiser")]

txt = ""
for f in sorted(os.listdir(os.path.join(V, "interface"))):
    if f.endswith(".gfx"):
        txt += io.open(os.path.join(V, "interface", f), encoding="utf-8-sig", errors="replace").read() + "\n"
pairs = re.findall(r'name\s*=\s*"([^"]+)"\s*texturefile\s*=\s*"([^"]+)"', txt, re.S)
users = collections.defaultdict(set)
for n, t in pairs:
    users[t].add(n)
sprites = {}   # sprite FRA -> (uid, texture)
for n, t in pairs:
    if not n.startswith("GFX_FRA_") or "jet" in n:
        continue
    for uid, pat in RULES:
        if re.search(pat, n):
            sprites[n] = (uid, t); break

def marking_rects(arr):
    """Chiffres romains dorés et pierre bleue : amas or/bleu isolés sur fond transparent."""
    r, g, b, al = (arr[..., k].astype(int) for k in range(4))
    gold = (r > 140) & (g > 100) & (b < 150) & (r - b > 50) & (al > 150)
    blue = (b > r + 35) & (b > 120) & (al > 150)
    m = gold | blue
    lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2), structure=np.ones((3, 3)))
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    rects = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        if (m[sl] & (lab[sl] == i)).sum() < 12:
            continue
        y0, y1 = max(sl[0].start - 2, 0), min(sl[0].stop + 2, arr.shape[0])
        x0, x1 = max(sl[1].start - 2, 0), min(sl[1].stop + 2, arr.shape[1])
        op = al[y0:y1, x0:x1] > 100
        warm = (r >= g) & (g >= b) & (r - b > 25)
        other = op & ~m[y0:y1, x0:x1] & (lum[y0:y1, x0:x1] > 70) & ~warm[y0:y1, x0:x1]
        clear = (al[y0:y1, x0:x1] < 30).mean()   # un chiffre flotte dans le vide, pas sur la carlingue
        if other.sum() < 0.2 * max(1, op.sum()) and clear > 0.3:
            rects.append((x0, y0, x1, y1))
    return rects

profiles = {}
def profile(uid):
    if uid not in profiles:
        im = Image.open(os.path.join(WORK, f"profil_{uid}.png")).convert("RGBA")
        profiles[uid] = im.crop(im.getbbox())
    return profiles[uid]

def make(tex, uid):
    van = Image.open(os.path.join(V, tex)).convert("RGBA")
    arr = np.asarray(van)
    rects = marking_rects(arr)
    body = arr[..., 3] > 100
    for x0, y0, x1, y1 in rects:
        body[y0:y1, x0:x1] = False
    ys, xs = np.nonzero(body)
    bx0, bx1, by1 = xs.min(), xs.max() + 1, ys.max() + 1
    pr = profile(uid)
    k = (bx1 - bx0) / pr.width                       # même longueur que l'original
    k = min(k, (by1 - 1) / pr.height)                # sans dépasser le haut de l'image
    small = pr.resize((max(1, round(pr.width * k)), max(1, round(pr.height * k))), Image.LANCZOS)
    small = ImageEnhance.Contrast(small).enhance(1.12)
    small = small.filter(ImageFilter.UnsharpMask(radius=1, percent=60, threshold=2))
    x = bx0 + ((bx1 - bx0) - small.width) // 2; y = by1 - small.height
    layer = Image.new("RGBA", van.size, (0, 0, 0, 0)); layer.alpha_composite(small, (x, y))
    a = layer.getchannel("A").point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MaxFilter(3))
    out = Image.new("RGBA", van.size, (0, 0, 0, 0))
    out.paste(Image.new("RGBA", van.size, (28, 26, 20, 220)), (0, 0), a)
    out.alpha_composite(layer)
    o = np.asarray(out).copy()
    for x0, y0, x1, y1 in rects:                      # chiffre de génération d'origine
        reg = arr[y0:y1, x0:x1]
        keep = reg[..., 3] > 0
        o[y0:y1, x0:x1][keep] = reg[keep]
    return Image.fromarray(o, "RGBA"), len(rects)

by_tex = collections.defaultdict(list)
for n, (uid, t) in sprites.items():
    by_tex[t].append((n, uid))
overrides, report = [], []
for t, lst in sorted(by_tex.items()):
    if not os.path.exists(os.path.join(V, t)):
        continue
    uid = lst[0][1]
    img, nm = make(t, uid)
    exclusive = users[t] <= set(sprites)
    if exclusive:
        dest = t
    else:
        dest = "gfx/interface/technologies/gm_lumiere/" + os.path.basename(t)
        overrides += [(n, dest) for n, _ in lst]
    p = os.path.join(MOD, *dest.split("/")); os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p)
    img.save(os.path.join(WORK, "icones", os.path.basename(t)[:-4] + ".png")) if os.path.isdir(os.path.join(WORK, "icones")) else None
    report.append((t, dest, uid, img.size, nm))

gfx = ["# Icônes d'équipement françaises « de Lumière » dont l'image d'origine est partagée avec d'autres pays.",
       "# Les autres images françaises sont remplacées directement au même chemin (gfx/interface/technologies).", "spriteTypes = {"]
for n, d in sorted(overrides):
    gfx.append(f'\tspriteType = {{\n\t\tname = "{n}"\n\t\ttexturefile = "{d}"\n\t}}')
gfx.append("}\n")
io.open(os.path.join(MOD, "interface", "zzz_gm_lumiere_icones.gfx"), "w", encoding="utf-8", newline="\n").write("\n".join(gfx))
for r in report:
    print(*r)
print(len(report), "images,", len(sprites), "icônes françaises,", len(overrides), "redirigées")
