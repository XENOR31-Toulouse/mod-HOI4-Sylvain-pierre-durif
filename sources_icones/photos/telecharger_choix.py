# Télécharge en grand (1280 px) les photos choisies sur les planches.
# Usage : python -I telecharger_choix.py <dossier_telechargements> <dossier_choisies>
import json, os, sys, time, urllib.error, urllib.request

DL, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "hoi4-mod-icon-builder/1.0 (personal, non-commercial)"}
CHOIX = {   # focus : numéro du candidat sur la planche
    "gm_revelation": 3, "gm_elvita": 0, "gm_droit_divin": 0, "gm_cinquante_engagements": 1, "gm_zero_parrainage": 2,
    "gm_villeneuve_esclapon": 0, "gm_dernier_pape": 2, "gm_rompre_allies": 0, "gm_sacre": 3, "gm_aldebaran": 1,
    "gm_vierge_serres": 3, "gm_nostradamus": 1, "gm_merlin": 0, "gm_telepathie": 3, "gm_agartha": 0,
    "gm_cite_de_lumiere": 1, "gm_societe_elvita": 1, "gm_queyras": 3, "gm_mobilisation_sacree": 0, "gm_toubab_dialaw": 1,
    "gm_armee_de_la_paix": 2, "gm_flute_de_pan": 0, "gm_marche_pacifique": 2, "gm_deesse_quatre_doigts": 0,
    "gm_hommes_verts": 2, "gm_croisade_paix": 1, "gm_paix_voisins": 3, "gm_paix_albion": 1, "gm_paix_mediterranee": 0,
    "gm_paix_ours_rouge": 0, "gm_paix_nouveau_monde": 2, "gm_paix_soleil_levant": 0, "gm_paix_universelle": 2,
    "gm_paix_dans_le_monde": 0,
}
EXTRA = [("etoiles_poussiere", "gm_aldebaran", 2), ("etoiles_aldebaran", "gm_aldebaran", 0)]

index = json.load(open(os.path.join(DL, "index.json"), encoding="utf-8"))

def ouvrir(url):
    for essai in range(6):
        time.sleep(3)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or essai == 5:
                raise
            print("  pause", 60 * (essai + 1), "s", flush=True)
            time.sleep(60 * (essai + 1))

jobs = [(fid, fid, k) for fid, k in CHOIX.items()] + EXTRA
for name, fid, k in jobs:
    dst = os.path.join(OUT, name + ".jpg")
    if os.path.exists(dst):
        continue
    c = index[fid][k]
    thumb = c["thumb"].split("?")[0]
    if c["w"] > 1280:
        url = thumb.replace("/330px-", "/1280px-")
    else:   # image plus petite que 1280 px : on prend l'original
        url = thumb.replace("/thumb/", "/").rsplit("/", 1)[0]
    data = ouvrir(url)
    with open(dst, "wb") as f:
        f.write(data)
    print(name, len(data) // 1024, "Ko", flush=True)
print("TELECHARGEMENT TERMINE")
