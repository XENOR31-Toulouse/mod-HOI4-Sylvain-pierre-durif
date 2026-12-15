# Familles d'unités de Lumière et leurs générations (sans Blender : lu par les scripts Python du mod).
# id d'un modèle = <famille>_<génération> ; les paramètres 3D sont dans construit.py (GENS).
import re

FAMILLES = {
    "gm_char_leger": [0, 1, 2, 3],
    "gm_char_moyen": [0, 1, 2, 3, 4],          # 4 = char moderne
    "gm_char_lourd": [0, 1, 2, 3, 4],          # 4 = char super-lourd
    "gm_chasseur": [0, 1, 2, 3, 4],            # 4 = réaction
    "gm_bombardier": [0, 1, 2, 3, 4],
    "gm_bombardier_lourd": [0, 1, 2, 3, 4],
    "gm_cuirasse": [1, 2, 3, 4, 5],            # 5 = super-lourd
    "gm_croiseur": [1, 2, 3, 4],
    "gm_porte_avions": [1, 2, 3],
}
IDS = [f"{f}_{g}" for f, gs in FAMILLES.items() for g in gs]

def famille(uid):
    return uid.rsplit("_", 1)[0]

def _tier(t):
    m = re.search(r"_(\d+)$", t)
    return int(m.group(1)) if m else None

def _clamp(fam, n):
    gs = FAMILLES[fam]
    n = min(max(n, gs[0]), gs[-1])
    return f"{fam}_{n}"

def unite_pour_type(t):
    """Type ou archétype d'équipement du jeu -> id du modèle de Lumière (None si non couvert).
    Sans numéro (archétype), renvoie la famille seule."""
    if re.search(r"amphibious|land_cruiser|scout|mothership|transport|supersonic|intercontinental|submarine|^convoy", t):
        return None
    n = _tier(t)
    rules = [
        (r"^modern_tank", "gm_char_moyen", 4), (r"^super_heavy_tank", "gm_char_lourd", 4),
        (r"^light_tank", "gm_char_leger", None), (r"^medium_tank", "gm_char_moyen", None), (r"^heavy_tank", "gm_char_lourd", None),
        (r"^jet_fighter", "gm_chasseur", 4), (r"^jet_tac_bomber", "gm_bombardier", 4), (r"^jet_strat_bomber", "gm_bombardier_lourd", 4),
        (r"^(cv_)?small_plane|^fighter_equipment|^heavy_fighter|^cv_fighter|^CAS_equipment|^cv_CAS|^nav_bomber|^cv_nav_bomber", "gm_chasseur", None),
        (r"^medium_plane|^tac_bomber", "gm_bombardier", None), (r"^large_plane|^strat_bomber", "gm_bombardier_lourd", None),
        (r"^ship_hull_super_heavy|^SH_battleship", "gm_cuirasse", 5),
        (r"^battle_cruiser", "gm_cuirasse", {1: 1, 2: 3}),
        (r"^ship_hull_heavy|^battleship", "gm_cuirasse", None),
        (r"^ship_hull_cruiser|^heavy_cruiser|^light_cruiser", "gm_croiseur", None),
        (r"^ship_hull_carrier_conversion", "gm_porte_avions", 1),
        (r"^ship_hull_carrier", "gm_porte_avions", None),
        (r"^carrier", "gm_porte_avions", {1: 1, 2: 1, 3: 2, 4: 3}),
    ]
    for pat, fam, fixed in rules:
        if re.search(pat, t):
            if isinstance(fixed, int):
                return f"{fam}_{fixed}"
            if n is None:
                return fam
            if isinstance(fixed, dict):
                return f"{fam}_{fixed.get(n, max(fixed.values()))}"
            return _clamp(fam, n)
    return None
