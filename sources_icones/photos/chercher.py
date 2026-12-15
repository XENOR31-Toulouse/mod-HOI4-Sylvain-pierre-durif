# Cherche des photos sur Wikimedia Commons pour chaque focus et télécharge des vignettes candidates.
# Usage : python -I chercher.py <dossier_telechargements> [ids...]
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

DL = sys.argv[1]
ONLY = set(sys.argv[2:])
UA = {"User-Agent": "hoi4-mod-icon-builder/1.0 (personal, non-commercial)"}
API = "https://commons.wikimedia.org/w/api.php"

SUJETS = {
    "gm_revelation": "crepuscular rays sun clouds",
    "gm_elvita": "The Blue Marble Earth",
    "gm_droit_divin": "Category:Crowns in the Louvre|Category:Crown jewels of France|Category:Crowns of France",
    "gm_cinquante_engagements": "Category:Scrolls|Category:Manuscripts on parchment|Category:Charters",
    "gm_zero_parrainage": "Category:Ballot boxes in France",
    "gm_villeneuve_esclapon": "Category:Castles in Var|Category:Château de Grimaud|Category:Medieval castles in Provence-Alpes-Côte d'Azur",
    "gm_dernier_pape": "Category:Papal tiaras",
    "gm_rompre_allies": "Category:Chains|Category:Broken chain|Category:Chain links",
    "gm_sacre": "Category:Reims Cathedral|Category:West facade of Reims Cathedral|Category:Exterior of Reims Cathedral",
    "gm_aldebaran": "Category:Aldebaran",
    "gm_vierge_serres": "Category:Statues of Our Lady of Lourdes",
    "gm_nostradamus": "Category:Portraits of Nostradamus|Category:César de Nostredame|Category:Nostradamus in art",
    "gm_merlin": "Category:Merlin in art|Category:Merlin (wizard)|Category:Brocéliande",
    "gm_telepathie": "Category:Phrenology|Category:Phrenological busts|Category:Phrenological heads",
    "gm_agartha": "Category:Grotte de Clamouse|Category:Aven Armand|Category:Grotte des Demoiselles",
    "gm_cite_de_lumiere": "Category:Avenue des Champs-Élysées at night|Category:Paris at night|Category:Night views of Paris",
    "gm_societe_elvita": "Category:Arc de Triomphe de l'Étoile - exterior|Category:Arc de Triomphe (Paris)|Category:Arc de Triomphe de l'Étoile at night",
    "gm_queyras": "Category:Fort Queyras",
    "gm_mobilisation_sacree": "Category:Assembly lines",
    "gm_toubab_dialaw": "Category:Toubab Dialaw",
    "gm_armee_de_la_paix": "Category:Adrian helmets",
    "gm_flute_de_pan": "Category:Pan flutes",
    "gm_marche_pacifique": "Category:Columba livia in flight",
    "gm_deesse_quatre_doigts": "Category:Lake Titicaca",
    "gm_hommes_verts": "Category:Green Man|Category:Foliate heads|Category:Green men in architecture",
    "gm_croisade_paix": "Category:Terrestrial globes",
    "gm_paix_voisins": "Category:Doves of peace|Category:White pigeons|Category:Peace doves",
    "gm_paix_albion": "Category:White Cliffs of Dover",
    "gm_paix_mediterranee": "Category:Parthenon",
    "gm_paix_ours_rouge": "Category:Saint Basil's Cathedral",
    "gm_paix_nouveau_monde": "Category:Statue of Liberty",
    "gm_paix_soleil_levant": "Category:Mount Fuji",
    "gm_paix_universelle": "Category:Earthrise",
    "gm_paix_dans_le_monde": "Category:White pigeons|Category:Doves of peace|Category:White Columba livia",
    "gm_cap_aldebaran": "Category:Milky Way",
}

def ouvrir(url, timeout=60):
    """Requête polie : attente entre requêtes, et longue pause si Wikimedia demande de ralentir."""
    for essai in range(8):
        time.sleep(4)
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
            if b"too many requests" in data[:200].lower():
                raise urllib.error.HTTPError(url, 429, "limite", None, None)
            return data
        except urllib.error.HTTPError as e:
            if e.code != 429 or essai == 7:
                raise
            pause = 60 * (essai + 1)
            print(f"  limite Wikimedia, pause {pause} s", flush=True)
            time.sleep(pause)

def get(params):
    for essai in range(8):
        d = json.loads(ouvrir(API + "?" + urllib.parse.urlencode({**params, "format": "json"})))
        if "error" not in d:
            return d
        pause = 45 * (essai + 1)
        print(f"  recherche occupee ({d['error'].get('code')}), pause {pause} s", flush=True)
        time.sleep(pause)
    raise RuntimeError("recherche Wikimedia indisponible")

def fetch(url, path):
    data = ouvrir(url)
    with open(path, "wb") as f:
        f.write(data)

ip = os.path.join(DL, "index.json")
index = json.load(open(ip, encoding="utf-8")) if os.path.exists(ip) else {}
for fid, q in SUJETS.items():
    if ONLY and fid not in ONLY:
        continue
    if index.get(fid) and all(os.path.exists(c.get("file", "")) for c in index[fid]):
        continue
    if q.startswith("Category:"):   # lecture de catégorie : ne passe pas par le moteur de recherche saturé
        res = {}
        for cat in q.split("|"):     # catégories de secours, dans l'ordre
            res = get({"action": "query", "generator": "categorymembers", "gcmtitle": cat, "gcmtype": "file",
                       "gcmlimit": 30, "prop": "imageinfo", "iiprop": "url|size|mime", "iiurlwidth": 330})
            if any(pg.get("imageinfo", [{}])[0].get("width", 0) >= 600 for pg in res.get("query", {}).get("pages", {}).values()):
                break
        for p in res.get("query", {}).get("pages", {}).values():   # les plus grandes images d'abord
            p["index"] = -p.get("imageinfo", [{}])[0].get("width", 0)
    else:
        res = get({"action": "query", "generator": "search", "gsrsearch": f"{q} filetype:bitmap", "gsrnamespace": 6,
                   "gsrlimit": 6, "prop": "imageinfo", "iiprop": "url|size|mime", "iiurlwidth": 330})
    pages = sorted(res.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    cands = []
    for p in pages:
        ii = p.get("imageinfo", [{}])[0]
        if ii.get("mime") not in ("image/jpeg", "image/png") or ii.get("width", 0) < 600 or "thumburl" not in ii:
            continue
        cands.append({"title": p["title"], "thumb": ii["thumburl"], "w": ii["width"], "h": ii["height"]})
    os.makedirs(os.path.join(DL, fid), exist_ok=True)
    for k, c in enumerate(cands[:4]):
        ext = ".png" if c["thumb"].lower().endswith(".png") else ".jpg"
        c["file"] = os.path.join(DL, fid, f"{k}{ext}")
        fetch(c["thumb"], c["file"])
    index[fid] = cands[:4]
    json.dump(index, open(ip, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(fid, len(cands[:4]), [c["title"][5:60] for c in cands[:4]], flush=True)
print("RECHERCHE TERMINEE", flush=True)
