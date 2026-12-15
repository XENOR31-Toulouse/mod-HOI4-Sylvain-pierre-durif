# Cherche sur Wikimedia Commons des candidats « débiles » pour les portraits des gouverneurs des Commissariats.
# Usage : python -I chercher_portraits.py [tags...]   -> work/portraits/dl/<TAG>/k.jpg + index.json + planche
import json, os, sys, time, urllib.error, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
DL = os.path.join(HERE, "work", "portraits", "dl")
ONLY = set(sys.argv[1:])
UA = {"User-Agent": "hoi4-mod-icon-builder/1.0 (personal, non-commercial)"}
API = "https://commons.wikimedia.org/w/api.php"
N = 8

# Catégories de secours dans l'ordre ; la première qui donne assez d'images gagne.
SUJETS = {
    "GMA": "Category:Druids in art|Category:Druids",                                   # l'Archidruide de Stonehenge
    "GMB": "Category:Garden gnomes|Category:Garden gnomes in Germany",                 # Frère Siegfried : un nain de jardin
    "GMC": "Category:Rangifer tarandus tarandus|Category:Rangifer tarandus",           # le Grand Chaman des Aurores : un renne
    "GMD": "Category:Statues of Neptune|Category:Statues of Poseidon",                 # Poséidon de Cadix
    "GME": "Category:Birds on statues|Category:Pigeons on statues|Category:Columba livia on statues",  # le Pontife : un pigeon sur une statue
    "GMF": "Category:Ursus arctos arctos|Category:Ursus arctos",                       # le Starets Cosmique : un ours
    "GMG": "Category:Sphynx (cat)|Category:Sphynx cats",                               # le Pharaon d'Orion : un chat sphynx
    "GMH": "Category:Balearica regulorum|Category:Balearica pavonina",                 # le Messager : une grue couronnée
    "GMI": "Category:Bos grunniens|Category:Yaks",                                     # le Roi du Monde : un yak
    "GMJ": "Category:Ailuropoda melanoleuca|Category:Giant pandas",                    # l'Empereur de Jade : un panda
    "GMK": "Category:Moai|Category:Moai of Easter Island",                             # le Gardien du Continent Perdu : un moaï
    "GML": "Category:International UFO Museum and Research Center|Category:Alien costumes",  # le Petit Homme Gris
    "GMM": "Category:Ensifera ensifera|Category:Trochilidae",                          # le Colibri : le colibri porte-épée
}


def ouvrir(url, timeout=60):
    for essai in range(8):
        time.sleep(3)
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout).read()
            if b"too many requests" in data[:200].lower():
                raise urllib.error.HTTPError(url, 429, "limite", None, None)
            return data
        except urllib.error.HTTPError as e:
            if e.code != 429 or essai == 7:
                raise
            print(f"  limite Wikimedia, pause {60 * (essai + 1)} s", flush=True)
            time.sleep(60 * (essai + 1))


def get(params):
    return json.loads(ouvrir(API + "?" + urllib.parse.urlencode({**params, "format": "json"})))


os.makedirs(DL, exist_ok=True)
ip = os.path.join(DL, "index.json")
index = json.load(open(ip, encoding="utf-8")) if os.path.exists(ip) else {}
for tag, q in SUJETS.items():
    if ONLY and tag not in ONLY:
        continue
    if not ONLY and index.get(tag):
        continue
    pages = []
    for cat in q.split("|"):
        res = get({"action": "query", "generator": "categorymembers", "gcmtitle": cat, "gcmtype": "file",
                   "gcmlimit": 50, "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 400})
        pages = [p for p in res.get("query", {}).get("pages", {}).values()
                 if p.get("imageinfo", [{}])[0].get("mime") in ("image/jpeg", "image/png")
                 and p["imageinfo"][0].get("width", 0) >= 500 and "thumburl" in p["imageinfo"][0]]
        if len(pages) >= 4:
            break
    pages.sort(key=lambda p: -p["imageinfo"][0]["width"])
    cands = []
    os.makedirs(os.path.join(DL, tag), exist_ok=True)
    for k, p in enumerate(pages[:N]):
        ii = p["imageinfo"][0]
        md = ii.get("extmetadata", {})
        c = {"title": p["title"], "thumb": ii["thumburl"], "page": ii.get("descriptionurl", ""),
             "author": md.get("Artist", {}).get("value", ""), "licence": md.get("LicenseShortName", {}).get("value", ""),
             "file": os.path.join(DL, tag, f"{k}.jpg")}
        with open(c["file"], "wb") as f:
            f.write(ouvrir(c["thumb"]))
        cands.append(c)
    index[tag] = cands
    json.dump(index, open(ip, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(tag, len(cands), [c["title"][5:50] for c in cands], flush=True)
print("RECHERCHE TERMINEE")
