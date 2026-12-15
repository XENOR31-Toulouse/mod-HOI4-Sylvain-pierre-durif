# Génère gfx/interface/equipmentdesigner/graphic_db/zz_gm_lumiere_icons.txt : dans les concepteurs de chars et
# d'avions, la France de Durif (drapeau gm_monarque_au_pouvoir) voit nos icônes et modèles de Lumière en premier choix.
# Les choix français habituels restent dans la liste.
# Usage : python gen_concepteur.py <dossier_hoi4> <dossier_mod>
import io, os, re, sys
V, MOD = sys.argv[1], sys.argv[2]
G = os.path.join(V, "gfx", "interface", "equipmentdesigner", "graphic_db")

def keys(fname):
    t = io.open(os.path.join(G, fname), encoding="utf-8-sig", errors="replace").read()
    return set(re.findall(r"^\t(\w+) = \{", t, re.M))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from familles import FAMILLES, unite_pour_type  # noqa: E402

def ids_for(k):
    """Clé du concepteur -> modèles de Lumière : la génération du type, ou toute la famille pour un archétype."""
    u = unite_pour_type(k)
    if not u:
        return []
    if u in FAMILLES:   # archétype sans numéro : toutes les générations, la plus récente en tête de liste
        return [f"{u}_{g}" for g in FAMILLES[u]]
    return [u]

out = ["# Look de Lumière dans les concepteurs de chars et d'avions, seulement quand Durif règne.",
       "# Généré par sources_icones/3d/unites/gen_concepteur.py. Chargé après les fichiers 00_ du jeu ;",
       "# le poids élevé place nos choix en tête de liste (donc choisis par défaut pour un nouveau design).",
       "FRA = {"]
n = 0
for k in sorted(keys("00_tank_icons.txt") | keys("00_plane_icons.txt")):
    us = ids_for(k)
    if not us:
        continue
    icons = " ".join(f"GFX_{u}_medium" for u in us)
    models = " ".join(f"{u}_entity" for u in us)
    out.append(f"\t{k} = {{\n\t\tpool = {{\n\t\t\tlimit = {{ has_country_flag = gm_monarque_au_pouvoir }}\n\t\t\tweight = 100\n"
               f"\t\t\ticons = {{ {icons} }}\n\t\t\tmodels = {{ {models} }}\n\t\t}}\n\t}}")
    n += 1
out.append("}\n")
p = os.path.join(MOD, "gfx", "interface", "equipmentdesigner", "graphic_db", "zz_gm_lumiere_icons.txt")
os.makedirs(os.path.dirname(p), exist_ok=True)
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
s = "\n".join(out)
print(p, "| types :", n, "| accolades", s.count("{") - s.count("}"))
