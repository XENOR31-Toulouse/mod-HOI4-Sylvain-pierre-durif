# Portraits des gouverneurs des Commissariats : télécharge en grand les photos choisies, recadre au format
# des portraits de HOI4 (156x210), étalonne légèrement et enregistre en DDS. Ajoute les crédits.
# Usage : python -I make_portraits.py   (après chercher_portraits.py)
import glob, json, os, sys, time, urllib.parse, urllib.request
import site
sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageDraw

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.normpath(os.path.join(HERE, "..", "..", "grand_monarque"))
WORK = os.path.join(HERE, "work", "portraits")
DL = os.path.join(WORK, "dl")
UA = {"User-Agent": "hoi4-mod-icon-builder/1.0 (personal, non-commercial)"}
API = "https://commons.wikimedia.org/w/api.php"
PW, PH = 156, 210

# tag : (candidat, centre x, centre y, hauteur du cadre) en fractions de l'image
CHOIX = {
    "GMA": (4, 0.50, 0.33, 0.52),   # druide gravé
    "GMB": (6, 0.62, 0.42, 0.75),   # nain de jardin à moto
    "GMC": (2, 0.50, 0.45, 0.80),   # caribou
    "GMD": (7, 0.55, 0.42, 0.75),   # Neptune barbu
    "GME": (6, 0.49, 0.37, 0.55),   # pigeon sur la tête d'une statue
    "GMF": (1, 0.50, 0.45, 0.80),   # ours de face
    "GMG": (4, 0.50, 0.45, 0.95),   # chat sphynx
    "GMH": (6, 0.50, 0.35, 0.60),   # grue couronnée
    "GMI": (0, 0.80, 0.55, 0.58),   # yak hirsute
    "GMJ": (1, 0.45, 0.45, 0.95),   # panda hilare
    "GMK": (4, 0.43, 0.42, 0.55),   # moaï
    "GML": (1, 0.565, 0.50, 1.00),   # alien gris de Roswell
    "GMM": (7, 0.45, 0.45, 0.80),   # colibri porte-épée
}


def ouvrir(url):
    for essai in range(6):
        time.sleep(3)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or essai == 5:
                raise
            time.sleep(60 * (essai + 1))


# ---------------------------------------------------------------- fond commun des portraits de HOI4
# Mode de pose sur le fond : ("cle", seuil) détoure par couleur le fond de la photo relié aux bords,
# ("fondu", 0) fond la photo dans le décor par une ellipse, ("gravure", 0) multiplie (papier -> fond).
FOND = {
    "GMA": ("gravure", 0), "GMB": ("cle", 22), "GMC": ("fondu", 0), "GMD": ("fondu", 0), "GME": ("cle", 16),
    "GMF": ("fondu", 0), "GMG": ("fondu", 0), "GMH": ("fondu", 0), "GMI": ("fondu", 0), "GMJ": ("cle", 16),
    "GMK": ("cle", 16), "GML": ("fondu", 0), "GMM": ("fondu", 0),
}
VANILLA = r"D:\jeux\steamapps\common\Hearts of Iron IV\gfx\leaders"


def gabarit_fond():
    """Le dégradé beige commun des portraits du jeu : profil vertical relevé sur les bords de 400 portraits."""
    cache = os.path.join(WORK, "fond_vanilla.png")
    if not os.path.exists(cache):
        fs = [f for f in glob.glob(os.path.join(VANILLA, "*", "*.dds")) if Image.open(f).size == (PW, PH)][:400]
        A = np.stack([np.asarray(Image.open(f).convert("RGB"), dtype=float) for f in fs])
        bords = np.concatenate([A[:, :, 2:9], A[:, :, 147:154]], axis=2)       # (n, H, 14, 3)
        prof = np.median(bords.transpose(1, 0, 2, 3).reshape(PH, -1, 3), axis=1)
        y0 = 160                                     # plus bas, les bords sont souvent des épaules
        for y in range(y0, PH):
            prof[y] = prof[y0] * (1 - 0.20 * (y - y0) / (PH - 1 - y0))
        prof = np.array([prof[max(0, y - 3):y + 4].mean(axis=0) for y in range(PH)])
        fond = np.repeat(prof[:, None, :], PW, axis=1)
        fond[0, :] *= 0.93; fond[:, 0] *= 0.93; fond[:, -1] *= 0.965      # liseré des bords
        Image.fromarray(fond.clip(0, 255).astype(np.uint8)).save(cache)
    return Image.open(cache).convert("RGB")


def ellipse(w, h, cx, cy, rx, ry, f0, f1):
    y, x = np.mgrid[0:h, 0:w]
    r = np.sqrt(((x / w - cx) / rx) ** 2 + ((y / h - cy) / ry) ** 2)
    t = np.clip((f1 - r) / (f1 - f0), 0, 1)
    return t * t * (3 - 2 * t)


def masque_cle(a, seuil):
    """1 = sujet. Fond = couleurs proches de celles des bords (haut et côtés), reliées aux bords."""
    h, w, _ = a.shape
    bord = np.concatenate([a[:6].reshape(-1, 3), a[:, :6].reshape(-1, 3), a[:, -6:].reshape(-1, 3)])
    rng = np.random.default_rng(0)
    c = bord[rng.choice(len(bord), 6, replace=False)]
    for _ in range(12):                                   # k-moyennes sur les couleurs du bord
        lab = np.argmin(((bord[:, None] - c[None]) ** 2).sum(-1), axis=1)
        c = np.array([bord[lab == j].mean(0) if (lab == j).any() else c[j] for j in range(len(c))])
    d = np.sqrt(((a[:, :, None] - c[None, None]) ** 2).sum(-1)).min(-1)
    fondp = d < seuil
    pris = np.zeros_like(fondp)
    pris[:4] = fondp[:4]; pris[:, :4] |= fondp[:, :4]; pris[:, -4:] |= fondp[:, -4:]
    for _ in range(1500):                                 # remplissage depuis les bords
        n = pris.copy()
        n[1:] |= pris[:-1]; n[:-1] |= pris[1:]; n[:, 1:] |= pris[:, :-1]; n[:, :-1] |= pris[:, 1:]
        n &= fondp
        if (n == pris).all():
            break
        pris = n
    m = Image.fromarray(((~pris) * 255).astype(np.uint8))
    m = m.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.6))
    return np.asarray(m, dtype=float) / 255


def sur_fond(p, mode, seuil):
    w, h = p.size
    a = np.asarray(p, dtype=float)
    f = np.asarray(gabarit_fond().resize((w, h), Image.LANCZOS), dtype=float)
    large = ellipse(w, h, 0.5, 0.70, 0.78, 0.95, 0.80, 1.05)[..., None]     # n'adoucit que les coins
    if mode == "gravure":
        out = f * (a / 255) ** 0.9
        al = large
        a = out
    elif mode == "cle":
        al = masque_cle(a, seuil)[..., None] * large
    else:
        al = ellipse(w, h, 0.5, 0.74, 0.64, 0.92, 0.62, 1.02)[..., None]
    return Image.fromarray((a * al + f * (1 - al)).clip(0, 255).astype(np.uint8))


index = json.load(open(os.path.join(DL, "index.json"), encoding="utf-8"))
os.makedirs(os.path.join(WORK, "grand"), exist_ok=True)
out_dir = os.path.join(MOD, "gfx", "leaders", "GM")
os.makedirs(out_dir, exist_ok=True)
ESSAI = set(sys.argv[2:]) if sys.argv[1:2] == ["essai"] else set()   # python make_portraits.py essai GMD GME ...
SEUILS = (10, 16, 22, 30)
essais = []
credits = []
apercu =Image.new("RGB", (len(CHOIX) * (PW * 2 + 8) + 8, PH * 2 + 16), (35, 35, 35))
for i, (tag, (k, cx, cy, hf)) in enumerate(CHOIX.items()):
    c = index[tag][k]
    big = os.path.join(WORK, "grand", f"{tag}_{k}.jpg")
    if not os.path.exists(big):
        d = json.loads(ouvrir(API + "?" + urllib.parse.urlencode(
            {"action": "query", "titles": c["title"], "prop": "imageinfo", "iiprop": "url", "iiurlwidth": 1600, "format": "json"})))
        ii = next(iter(d["query"]["pages"].values()))["imageinfo"][0]
        with open(big, "wb") as f:
            f.write(ouvrir(ii.get("thumburl") or ii["url"]))
    im = Image.open(big).convert("RGB")
    W, H = im.size
    ch = hf * H
    cw = ch * PW / PH
    if cw > W:                       # image trop étroite : on prend toute la largeur
        cw, ch = W, W * PH / PW
    x0 = min(max(cx * W - cw / 2, 0), W - cw)
    y0 = min(max(cy * H - ch / 2, 0), H - ch)
    p = im.crop((round(x0), round(y0), round(x0 + cw), round(y0 + ch))).resize((PW * 2, PH * 2), Image.LANCZOS)
    p = ImageEnhance.Color(p).enhance(0.85)          # un peu désaturé, comme les portraits du jeu
    p = ImageEnhance.Contrast(p).enhance(1.08)
    if ESSAI:                        # planche d'essai : plusieurs seuils de détourage pour ce portrait
        if tag in ESSAI:
            essais.append([sur_fond(p, "cle", s) for s in SEUILS] + [sur_fond(p, "fondu", 0)])
        continue
    p = sur_fond(p, *FOND.get(tag, ("fondu", 0)))
    apercu.paste(p, (8 + i * (PW * 2 + 8), 8))
    small = p.resize((PW, PH), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=0.8, percent=60, threshold=1))
    small.convert("RGBA").save(os.path.join(out_dir, f"Portrait_{tag}.dds"))
    credits.append(f'{c["title"][5:]} | {c["author"]} | {c["licence"]} | {c["page"]} | portrait {tag}')
    print(tag, "ok", c["licence"])
if ESSAI:
    pl = Image.new("RGB", ((len(SEUILS) + 1) * (PW + 6) + 6, len(essais) * (PH + 6) + 6), (35, 35, 35))
    for r, ligne in enumerate(essais):
        for k, im in enumerate(ligne):
            pl.paste(im.resize((PW, PH), Image.LANCZOS), (6 + k * (PW + 6), 6 + r * (PH + 6)))
    pl.save(os.path.join(WORK, "essai_seuils.png"))
    print("essai :", os.path.join(WORK, "essai_seuils.png"), "seuils", SEUILS, "+ fondu")
    sys.exit()
apercu.save(os.path.join(WORK, "apercu_portraits.png"))
json.dump(credits, open(os.path.join(WORK, "credits.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("portraits ecrits dans", out_dir)
