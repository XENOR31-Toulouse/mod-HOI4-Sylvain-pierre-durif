# Génère gfx/entities/gm_unites_lumiere.asset : une entité par unité de Lumière, recopiée d'une entité
# française du jeu de base avec notre modèle (sans les animations, propres aux squelettes d'origine).
# Usage : python entites.py <dossier_hoi4> <dossier_mod>
import io, os, re, sys
V, MOD = sys.argv[1], sys.argv[2]
ENT = os.path.join(V, "gfx", "entities")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from familles import IDS, famille  # noqa: E402

# famille -> entité française du jeu servant de modèle (états, effets, sons)
SOURCE = {
    "gm_char_leger": "FRA_light_armor_entity", "gm_char_moyen": "FRA_medium_armor_entity", "gm_char_lourd": "FRA_heavy_armor_entity",
    "gm_chasseur": "FRA_light_plane_entity", "gm_bombardier": "FRA_medium_plane_entity", "gm_bombardier_lourd": "FRA_heavy_plane_entity",
    "gm_cuirasse": "FRA_battleship_entity", "gm_croiseur": "FRA_heavy_cruiser_entity", "gm_porte_avions": "carrier_entity",
}
MAP = {uid: (SOURCE[famille(uid)], uid + "_entity", uid) for uid in IDS}

def strip_comments(t):
    return "\n".join(re.sub(r'#.*$', '', l) if '"' not in l.split('#')[0] or l.count('"') % 2 == 0 else l for l in t.split("\n"))

def find_block(name):
    for f in sorted(os.listdir(ENT)):
        if not f.endswith(".asset"):
            continue
        t = io.open(os.path.join(ENT, f), encoding="utf-8-sig", errors="replace").read()
        m = re.search(r'name\s*=\s*"%s"' % re.escape(name), t)
        if not m:
            continue
        start = t.rfind("entity", 0, m.start())
        start = t.find("{", start)
        depth, i = 0, start
        while True:
            c = t[i]
            if c == "#":
                i = t.find("\n", i); continue
            if c == "{": depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    return t[start:i + 1], f
            i += 1
    raise SystemExit("introuvable : " + name)

out = ["# Unités « de Lumière » du Grand Monarque : modèles faits dans Blender (sources : sources_icones/3d/unites).",
       "# Entités propres aux designs de Lumière (common/scripted_effects/gm_designs_lumiere.txt), d'après les entités",
       "# françaises du jeu de base (v1.20), sans animations. La France républicaine garde ses modèles d'origine.", ""]
meshes = []
for _, (src, dst, model) in MAP.items():
    body, f = find_block(src)
    body = strip_comments(body)
    body = re.sub(r'name\s*=\s*"%s"' % re.escape(src), f'name = "{dst}"', body, count=1)
    body = re.sub(r'pdxmesh\s*=\s*"[^"]+"', f'pdxmesh = "{model}_mesh"', body, count=1)
    body = re.sub(r'\banimation\s*=\s*"[^"]*"', "", body)
    body = re.sub(r'\banimation_(blend_time|speed)\s*=\s*[\d.]+', "", body)
    body = re.sub(r'game_data\s*=\s*\{\s*texture_anim_speed\s*=\s*[\d.]+\s*\}', "", body)
    body = re.sub(r'[ \t]+\n', "\n", body)
    body = re.sub(r'\n{3,}', "\n\n", body)
    out.append(f"# d'après {src} ({f})\nentity = {body}\n")
    meshes.append(model)

# les maillages se déclarent dans un .gfx (objectTypes est refusé dans un .asset)
gfx = ["# Maillages des unités de Lumière (entités dans gm_unites_lumiere.asset).", "objectTypes = {"]
for m in meshes:
    gfx.append(f'\tpdxmesh = {{\n\t\tname = "{m}_mesh"\n\t\tfile = "gfx/models/units/gm_lumiere/{m}.mesh"\n\t}}')
gfx.append("}\n")
io.open(os.path.join(MOD, "gfx", "entities", "gm_unites_lumiere.gfx"), "w", encoding="utf-8", newline="\n").write("\n".join(gfx))
p = os.path.join(MOD, "gfx", "entities", "gm_unites_lumiere.asset")
io.open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out))
s = re.sub(r"#.*", "", "\n".join(out))
print(p, "accolades", s.count("{") - s.count("}"), "entités", len(re.findall(r"^entity = ", "\n".join(out), re.M)))
