# Récupère auteur et licence des photos Wikimedia utilisées par les icônes, et écrit les crédits
# en BBCode Steam (credits_steam.txt) et en texte simple (credits.txt).
# Usage : python -I credits.py <dossier photos> <dossier sortie>
import html, json, os, re, sys, time, urllib.parse, urllib.request

PHOTOS, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, PHOTOS)
UA = {"User-Agent": "hoi4-mod-icon-builder/1.0 (personal, non-commercial)"}
src = open(os.path.join(PHOTOS, "telecharger_choix.py"), encoding="utf-8").read()
CHOIX = eval(re.search(r"CHOIX = (\{.*?\n\})", src, re.S).group(1))
EXTRA = eval(re.search(r"EXTRA = (\[.*?\])", src).group(1))
index = json.load(open(os.path.join(PHOTOS, "dl", "index.json"), encoding="utf-8"))
used = {}
for fid, k in CHOIX.items():
    used.setdefault(index[fid][k]["title"], []).append(fid)
for _, fid, k in EXTRA:
    used.setdefault(index[fid][k]["title"], []).append("gm_vaisseaux_dores / gm_cap_aldebaran (fond)")

def texte(v):
    v = re.sub(r"<[^>]+>", "", html.unescape(v or "")).strip()
    return re.sub(r"\s+", " ", v)

meta = {}
titles = list(used)
for i in range(0, len(titles), 40):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "extmetadata|url",
                                "titles": "|".join(titles[i:i + 40])})
    time.sleep(3)
    r = json.loads(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers=UA), timeout=90).read())
    for p in r["query"]["pages"].values():
        ii = p.get("imageinfo", [{}])[0]
        m = ii.get("extmetadata", {})
        meta[p["title"]] = dict(auteur=texte(m.get("Artist", {}).get("value")) or "inconnu",
                                licence=texte(m.get("LicenseShortName", {}).get("value")) or "?",
                                page=ii.get("descriptionurl", ""))

lignes_bb, lignes = [], []
for t in sorted(used):
    m = meta.get(t, dict(auteur="?", licence="?", page="https://commons.wikimedia.org/wiki/" + t.replace(" ", "_")))
    nom = t[5:]
    auteur = m["auteur"][:80]
    lignes_bb.append(f"[*][url={m['page']}]{nom}[/url] : {auteur} ({m['licence']})")
    lignes.append(f"{nom} | {auteur} | {m['licence']} | {m['page']} | {', '.join(used[t])}")
with open(os.path.join(OUT, "credits_steam.txt"), "w", encoding="utf-8") as f:
    f.write("[list]\n" + "\n".join(lignes_bb) + "\n[/list]\n")
with open(os.path.join(OUT, "credits.txt"), "w", encoding="utf-8") as f:
    f.write("Photos Wikimedia Commons utilisées pour les icônes de focus (fichier | auteur | licence | page | focus)\n\n" + "\n".join(lignes) + "\n")
court = sorted({f"{meta[t]['auteur'][:60]} ({meta[t]['licence']})" for t in used if t in meta})
with open(os.path.join(OUT, "credits_court.txt"), "w", encoding="utf-8") as f:
    f.write(", ".join(court) + "\n")
print(len(lignes), "photos ;", sorted({meta[t]["licence"] for t in meta}))
