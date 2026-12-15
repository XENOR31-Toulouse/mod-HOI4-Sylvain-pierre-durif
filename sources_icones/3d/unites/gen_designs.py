# Génère common/scripted_effects/gm_designs_lumiere.txt : pour chaque design français du jeu de base
# (chars, avions, cuirassés, croiseurs, porte-avions, non obsolète), une copie « de Lumière » avec le même
# équipement, nos modèles 3D et nos icônes, sous les mêmes conditions de DLC que l'original.
# Usage : python gen_designs.py <dossier_hoi4> <dossier_mod>
import io, os, re, sys
V, MOD = sys.argv[1], sys.argv[2]
SRC = os.path.join(V, "history", "countries", "FRA - France.txt")

# ---------------------------------------------------------------- lecture du script Paradox
def tokens(t):
    for m in re.finditer(r'"[^"]*"|#[^\n]*|[{}=<>]|[^\s{}=<>"#]+', t):
        s = m.group(0)
        if not s.startswith("#"):
            yield s

def parse(it):
    out = []
    for tok in it:
        if tok == "}":
            return out
        if tok == "{":
            out.append((None, None, parse(it))); continue
        nxt = next(it)
        if nxt in ("=", "<", ">"):
            val = next(it)
            out.append((tok, nxt, parse(it) if val == "{" else val))
        else:   # valeur seule dans une liste
            out.append((None, None, tok))
            if nxt == "}":
                return out
            if nxt == "{":
                out.append((None, None, parse(it)))
            else:
                out.append((None, None, nxt))
    return out

def dump(items, ind=1):
    pad = "\t" * ind; lines = []
    for k, op, v in items:
        if isinstance(v, list):
            inner = dump(v, ind + 1)
            head = f"{pad}{k} {op} {{" if k is not None else f"{pad}{{"
            lines.append(f"{head}\n{inner}\n{pad}}}" if inner else f"{head} }}")
        else:
            lines.append(f"{pad}{k} {op} {v}" if k is not None else f"{pad}{v}")
    return "\n".join(lines)

tree = parse(tokens(io.open(SRC, encoding="utf-8-sig", errors="replace").read()))

# ---------------------------------------------------------------- type d'équipement -> unité de Lumière
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from familles import IDS, unite_pour_type  # noqa: E402

def unit_for(t):
    """Type d'équipement -> modèle de Lumière de la bonne génération (gm_char_leger_2…)."""
    u = unite_pour_type(t)
    return u if u in IDS else None

found = []   # (conditions, bloc)
def walk(items, conds):
    prev = []   # limites des if/else_if précédents du même enchaînement
    for k, op, v in items:
        if k == "create_equipment_variant" and isinstance(v, list):
            found.append((list(conds), v))
        elif k in ("if", "else_if", "else") and isinstance(v, list):
            lim = [x for x in v if x[0] == "limit"]
            body = [x for x in v if x[0] != "limit"]
            if k == "if":
                prev = []
            neg = [("NOT", "=", p) for p in prev]
            mine = lim[0][2] if lim else []
            walk(body, conds + neg + ([("AND", "=", mine)] if mine else []))
            prev = prev + [mine] if mine else prev
        elif isinstance(v, list) and re.match(r"^\d{4}\.\d+\.\d+$", str(k) or ""):
            walk(v, conds)   # bloc daté (début 1939) : les designs apparaîtront quand la technologie sera là
        else:
            if k not in ("if", "else_if", "else"):
                prev = prev if k is None else prev
walk(tree, [])

# Familles du concepteur sans design français aux niveaux supérieurs : on prolonge le meilleur design connu
EXTEND = {"light_tank_chassis": 3, "medium_tank_chassis": 3, "heavy_tank_chassis": 3,
          "small_plane_airframe": 3, "medium_plane_airframe": 3, "large_plane_airframe": 3}
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV"}
extra = []
for fam, top in EXTEND.items():
    best = None
    for conds, v in found:
        d = {k: val for k, _, val in v if k}
        m = re.match(rf"^{fam}_(\d+)$", d.get("type", ""))
        if m and d.get("obsolete") != "yes" and (best is None or int(m.group(1)) >= best[0]):
            best = (int(m.group(1)), conds, v)
    if best:
        for tier in range(best[0] + 1, top + 1):
            nv = [(k, op, (f"{fam}_{tier}" if k == "type" else val)) for k, op, val in best[2] if k != "name"]
            base = {"light_tank": "Char léger de Lumière", "medium_tank": "Char moyen de Lumière", "heavy_tank": "Char lourd de Lumière", "small_plane": "Chasseur Céleste",
                    "medium_plane": "Bombardier de la Justice", "large_plane": "Bombardier lourd de la Justice"}[fam.rsplit("_", 1)[0]]
            extra.append((best[1], [("name", "=", f'"{base} {ROMAN[tier]}"')] + nv, True))
# Sans les extensions de concepteur (chars, avions, navires) : variantes simples des équipements classiques
LEGACY = [("No Step Back", [("light_tank_equipment", "Char léger de Lumière", (1, 2, 3)), ("medium_tank_equipment", "Char moyen de Lumière", (1, 2, 3)),
                            ("heavy_tank_equipment", "Char lourd de Lumière", (1, 2, 3)), ("modern_tank_equipment", "Char de Lumière moderne", (1,)),
                            ("super_heavy_tank_equipment", "Char super-lourd de Lumière", (1,))]),
          ("By Blood Alone", [("fighter_equipment", "Chasseur Céleste", (0, 1, 2, 3)), ("heavy_fighter_equipment", "Chasseur lourd Céleste", (1, 2, 3)),
                              ("CAS_equipment", "Ange d'appui", (1, 2, 3)), ("nav_bomber_equipment", "Bombardier naval de Lumière", (1, 2, 3)),
                              ("tac_bomber_equipment", "Bombardier de la Justice", (0, 1, 2, 3)), ("strat_bomber_equipment", "Bombardier lourd de la Justice", (1, 2, 3)),
                              ("jet_fighter_equipment", "Chasseur Céleste à réaction", (1, 2)), ("jet_tac_bomber_equipment", "Bombardier de la Justice à réaction", (1, 2)),
                              ("jet_strat_bomber_equipment", "Bombardier lourd de la Justice à réaction", (1,))]),
          ("Man the Guns", [("battleship", "Cuirassé de Lumière", (1, 2, 3, 4)), ("heavy_cruiser", "Croiseur de Lumière", (1, 2, 3, 4)),
                            ("carrier", "Porte-avions cosmique", (1, 2, 3, 4)), ("SH_battleship", "Cuirassé super-lourd de Lumière", (1, 2)),
                            ("battle_cruiser", "Croiseur de bataille de Lumière", (1, 2))])]
for dlc, fams in LEGACY:
    cond = [("NOT", "=", [("has_dlc", "=", f'"{dlc}"')])]
    for fam, label, tiers in fams:
        for tier in tiers:
            extra.append((cond, [("name", "=", f'"{label} {ROMAN.get(tier, "0")}"' if tier else f'"{label}"'), ("type", "=", f"{fam}_{tier}")], True))

effects, seen, stats = [], set(), {}
for conds, v in found + [(c, v) for c, v, _ in extra]:
    d = {k: val for k, _, val in v if k}
    t = d.get("type", "")
    uid = unit_for(t)
    if not uid or d.get("obsolete") == "yes":
        continue
    name = d.get("name", '"?"').strip('"')
    new_name = name if ("Lumière" in name or "Céleste" in name or "Justice" in name or "cosmique" in name or "Ange" in name) else f"{name} de Lumière"
    key = (t, new_name)
    if key in seen:
        continue
    seen.add(key)
    body = [(k, op, val) for k, op, val in v if k not in ("name", "icon", "model", "obsolete", "mark_older_equipment_obsolete")]
    body = [("name", "=", f'"{new_name}"')] + body + [("model", "=", f'"{uid}_entity"'), ("icon", "=", f'"GFX_{uid}_medium"'),
                                                       ("mark_older_equipment_obsolete", "=", "yes")]
    blk = [("create_equipment_variant", "=", body)]
    if conds:
        blk = [("if", "=", [("limit", "=", conds)] + blk)]
    effects += blk
    stats[uid] = stats.get(uid, 0) + 1

txt = ("# Designs « de Lumière » : copies des designs français du jeu de base (HOI4 1.20) avec les modèles 3D et\n"
       "# les icônes du Grand Monarque. Généré par sources_icones/3d/unites/gen_designs.py, ne pas modifier à la main.\n"
       "# Un design dont la technologie n'est pas encore connue est créé automatiquement quand elle est recherchée.\n"
       "gm_creer_designs_lumiere = {\n" + dump(effects) + "\n}\n")
p = os.path.join(MOD, "common", "scripted_effects", "gm_designs_lumiere.txt")
os.makedirs(os.path.dirname(p), exist_ok=True)
io.open(p, "w", encoding="utf-8", newline="\n").write(txt)   # sans BOM : le jeu refuse un BOM dans scripted_effects
c = re.sub(r'"[^"]*"', "", txt)
print("designs :", stats, "| total", sum(stats.values()), "| accolades", c.count("{") - c.count("}"))
