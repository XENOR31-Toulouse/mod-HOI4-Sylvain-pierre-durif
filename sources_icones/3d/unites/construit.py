# Construit les unités « de Lumière », une version par génération (chars, avions, navires), et en fait un aperçu.
# Usage : blender --background --factory-startup --python construit.py -- <dossier_travail> [id ...]
# Ids : <famille>_<génération>, par ex. gm_char_leger_2 (voir GENS en bas du fichier).
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *  # noqa

if __name__ == "__main__" and "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    WORK = os.path.abspath(args[0]); WANT = set(args[1:])
    os.makedirs(WORK, exist_ok=True)

# Dimensions des modèles français du jeu de base (relevées par inspecte_vanilla.py) ; chaque génération les
# multiplie par un facteur (les générations récentes sont un peu plus grandes).
DIMS = {
    "gm_char_leger": (2.82, 5.77, 2.86), "gm_char_moyen": (2.95, 6.37, 3.25), "gm_char_lourd": (2.74, 6.67, 3.24),
    "gm_chasseur": (27.57, 23.60, 6.99), "gm_bombardier": (7.83, 6.00, 1.11), "gm_bombardier_lourd": (28.84, 20.94, 6.78),
    "gm_cuirasse": (1.54, 11.17, 2.71), "gm_croiseur": (1.09, 10.64, 2.24), "gm_porte_avions": (1.56, 8.66, 1.73),
}

# ====================================================================== CHARS
def tank(p):
    L, W, tw, th, hh = p["L"], p["W"], p["tw"], p["th"], p["hh"]
    for s in (-1, 1):
        x = s * (W / 2 - tw / 2)
        box(f"chenille{s}", (tw, L, th), (x, 0, th / 2), "chenille", slope_front=th * 0.55, slope_back=th * 0.45, rot=(0, 180, 0))
        box(f"garde{s}", (tw + 0.06, L * 0.97, 0.06), (x, 0, th + 0.03), "or")
        n = p["wheels"]
        for i in range(n):
            y = -L * 0.36 + i * (L * 0.72 / (n - 1))
            cyl(f"roue{s}{i}", th * 0.30, 0.10, (s * (W / 2 + 0.02), y, th * 0.34), "acier", axis="X", seg=12)
            cyl(f"moyeu{s}{i}", th * 0.13, 0.12, (s * (W / 2 + 0.04), y, th * 0.34), "or", axis="X", seg=10)
        cyl(f"barbotin{s}", th * 0.26, 0.12, (s * (W / 2 + 0.03), -L * 0.46, th * 0.62), "or", axis="X", seg=12)
        if p.get("skirts"):   # jupes latérales des chars récents
            box(f"jupe{s}", (0.06, L * 0.82, th * 0.5), (s * (W / 2 + 0.09), L * 0.02, th * 0.72), "blanc", bevel=0.01)
            box(f"jupe_or{s}", (0.07, L * 0.82, 0.06), (s * (W / 2 + 0.095), L * 0.02, th * 0.5), "or")
    hw = W - 2 * tw + 0.02
    box("caisse", (hw, L * 0.9, th * 0.8), (0, 0, th * 0.55), "blanc")
    ztop = th + hh
    sup = p.get("sup", 0.84)
    box("superstructure", (W * 0.96, L * sup, hh), (0, L * 0.02, th + hh / 2), "blanc",
        slope_front=hh * p.get("glacis", 1.3), slope_back=hh * 0.35, bevel=0.03)
    box("bandeau", (W * 0.97 + 0.03, L * sup * 0.9, 0.07), (0, L * 0.04, th + 0.07), "or")
    emblem("soleil_avant", star(12), hh * 0.85, (0, -L * 0.42 + hh * 0.15, th + hh * 0.45), FRONT @ Matrix.Rotation(math.radians(-50), 3, "X"))
    if p.get("tail"):   # queue de franchissement des chars de 1918
        box("queue", (W * 0.45, L * 0.22, 0.10), (0, L * 0.56, th * 0.75), "or_sombre", rot=(18, 0, 0))
    # tourelle principale
    r, ty, tt = p["tr"], p["ty"], p["tt"]
    tz = ztop + tt / 2
    kind = p.get("turret", "cast")
    if kind == "box":
        box("tourelle", (r * 1.9, r * 2.1, tt), (0, ty, tz), "blanc", top_scale=0.82, bevel=0.03)
    elif kind == "flat":   # tourelle basse et large, très inclinée
        box("tourelle", (r * 2.1, r * 2.5, tt), (0, ty, tz), "blanc", top_scale=0.74, slope_front=tt * 0.9, bevel=0.03)
        box("nuque", (r * 1.6, r * 0.7, tt * 0.75), (0, ty + r * 1.45, tz - tt * 0.05), "blanc", bevel=0.02)
    else:
        cyl("tourelle", r, tt, (0, ty, tz), "blanc", r2=r * 0.84, seg=20)
    cyl("anneau", r * 1.04, 0.09, (0, ty, ztop + 0.05), "or", seg=20)
    cyl("coupole", r * 0.30, tt * 0.45, (r * 0.35, ty + r * 0.25, ztop + tt + tt * 0.2), "or", seg=12)
    sphere("dome", r * 0.30, (r * 0.35, ty + r * 0.25, ztop + tt + tt * 0.42), "or", scale=(1, 1, 0.45))
    box("masque", (r * 0.75, 0.24, tt * 0.7), (0, ty - r * (1.2 if kind == "flat" else 0.98), tz), "or_sombre")
    bl, br = p["bl"], p["br"]
    y0 = ty - r * (1.2 if kind == "flat" else 1.0) - 0.05
    cyl("canon", br, bl, (0, y0 - bl / 2, tz), "acier", axis="Y", r2=br * 0.85, seg=12)
    if p.get("brake", True):
        cyl("frein", br * 1.7, 0.20 + bl * 0.04, (0, y0 - bl + 0.05, tz), "or", axis="Y", seg=12)
    if p.get("evac"):   # évacuateur de fumées à mi-tube
        cyl("evacuateur", br * 1.55, bl * 0.14, (0, y0 - bl * 0.5, tz), "or", axis="Y", seg=12)
    for s, O in ((1, SIDE_R), (-1, SIDE_L)):
        emblem(f"colombe{s}", DOVE, tt * 0.8, (s * (r * (1.0 if kind == "flat" else 0.93) + 0.02), ty, tz), O)
    # tourelle secondaire (char de rupture, super-lourd)
    if p.get("turret2"):
        y2, r2, t2 = p["turret2"]
        cyl("tourelle2", r2, t2, (0, y2, ztop + t2 / 2), "blanc", r2=r2 * 0.85, seg=16)
        cyl("anneau2", r2 * 1.05, 0.07, (0, y2, ztop + 0.04), "or", seg=16)
        sgn = -1 if y2 < ty else 1
        cyl("canon2", br * 0.6, r2 * 2.2, (0, y2 + sgn * r2 * 1.9, ztop + t2 / 2), "acier", axis="Y", seg=10)
    # antenne et fanion
    cyl("antenne", 0.018, 1.3, (-r * 0.55, ty + r * 0.6, ztop + tt + 0.65), "acier", seg=6)
    box("fanion", (0.02, 0.32, 0.18), (-r * 0.55, ty + r * 0.6 + 0.16, ztop + tt + 1.18), "bleu")
    if p.get("hull_gun"):
        cyl("obusier", br * 1.4, 0.9, (W * 0.18, -L * 0.45, th + hh * 0.35), "acier", axis="Y", seg=12)
        cyl("obusier_bague", br * 2.0, 0.14, (W * 0.18, -L * 0.48, th + hh * 0.35), "or", axis="Y", seg=12)
    # points d'attache
    loc("barrel", (0, y0 - bl, tz))
    loc("left_tracks", (W / 2 - tw / 2, L * 0.27, 0)); loc("right_tracks", (-(W / 2 - tw / 2), L * 0.27, 0))
    ex_y = L * 0.40
    if p.get("twin_exhaust"):
        for s, n in ((1, "left_exhaust"), (-1, "right_exhaust")):
            cyl(f"echappement{s}", 0.09, 0.4, (s * W * 0.33, ex_y, ztop - 0.05), "or_sombre", axis="Y", seg=10)
            loc(n, (s * W * 0.33, ex_y + 0.2, ztop - 0.05))
    else:
        cyl("echappement", 0.11, 0.45, (-W * 0.2, ex_y, ztop - 0.02), "or_sombre", axis="Y", seg=10)
        loc("exhaust", (-W * 0.2, ex_y + 0.22, ztop - 0.02))

# ====================================================================== AVIONS
def wing(name, span, chord_root, chord_tip, sweep, y_le, z, thick, mat="blanc"):
    pts = [(-span / 2, y_le + sweep), (0, y_le), (span / 2, y_le + sweep),
           (span / 2, y_le + sweep + chord_tip), (0, y_le + chord_root), (-span / 2, y_le + sweep + chord_tip)]
    return prism(name, pts, thick, mat, Matrix.Translation((0, 0, z)))

def propeller(name, y, x, z, R, blades, length):
    n = blades // 2 if blades % 2 == 0 else blades   # une barre = deux pales (nombre pair)
    for k in range(n):
        box(f"{name}_pale{k}", (R * 0.18, R * 0.05, length), (x, y, z), "acier", rot=(0, k * (180 if blades % 2 == 0 else 360) / n, 0))

def plane(p):
    Lf, R = p["Lf"], p["R"]
    jet = p.get("jet")
    cyl("fuselage", R, Lf * 0.55, (0, -Lf * 0.05, R), "blanc", axis="Y", seg=16)
    cyl("nez", R, Lf * 0.13, (0, -Lf * 0.385, R), "blanc", axis="Y", r2=R * (0.85 if jet else 0.7), seg=16)
    cyl("queue", R * (0.45 if jet else 0.25), Lf * 0.36, (0, Lf * 0.405, R * 1.05), "blanc", axis="Y", r2=R, seg=16)
    box("liseré", (R * 2.05, Lf * 0.5, R * 0.18), (0, -Lf * 0.04, R * 1.0), "or")
    cy = -Lf * p.get("cockpit", 0.12)
    if p.get("bubble"):
        sphere("verriere", R * 0.8, (0, cy, R * 1.75), "verre", scale=(0.75, 1.9, 0.85))
    else:
        sphere("verriere", R * 0.75, (0, cy, R * 1.85), "verre", scale=(0.8, 2.2, 0.7))
    if p.get("glass_nose"):
        sphere("nez_vitre", R * 0.72, (0, -Lf * 0.46, R), "verre", scale=(1, 1.3, 1))
    for i, ty in enumerate(p.get("turrets", [])):   # tourelles dorsales vitrées
        sphere(f"tourelle{i}", R * 0.42, (0, Lf * ty, R * 1.95), "verre", scale=(1, 1.2, 0.8))
        cyl(f"tourelle_or{i}", R * 0.45, R * 0.1, (0, Lf * ty, R * 1.9), "or", seg=12)
    span, cr, ct = p["span"], p["chord"], p["chord"] * p.get("taper", 0.5)
    wy, wz = p.get("wing_y", -Lf * 0.15), R * p.get("wing_z", 0.6)
    sweep = cr * p.get("sweep", 0.25)
    wing("aile", span, cr, ct, sweep, wy, wz, R * 0.35)
    if p.get("biplane"):   # aile supérieure, mâts et haubans
        uz = wz + R * 2.6
        wing("aile_haute", span * 1.04, cr, ct * 1.6, cr * 0.1, wy - cr * 0.15, uz, R * 0.3)
        for s in (-1, 1):
            for f in (0.18, 0.38):
                box(f"mat_aile{s}{f}", (R * 0.12, R * 0.15, uz - wz), (s * span * f, wy + cr * 0.4, (uz + wz) / 2), "or_sombre")
        box("cabane", (R * 0.9, R * 0.15, uz - wz - R * 1.2), (0, wy + cr * 0.4, (uz + wz + R * 1.6) / 2), "or_sombre")
    for s in (-1, 1):
        tip_y = wy + sweep + ct / 2
        box(f"saumon{s}", (span * 0.06, ct * 1.02, R * 0.4), (s * span * 0.47, tip_y, wz), "or")
        emblem(f"cocarde{s}", star(12), span * 0.12, (s * span * 0.32, wy + sweep * 0.64 + cr * 0.3, wz + R * 0.2), FLAT)
        sphere(f"cocarde_bleue{s}", span * 0.025, (s * span * 0.32, wy + sweep * 0.64 + cr * 0.3, wz + R * 0.2), "bleu", scale=(1, 1, 0.3))
    ts = p.get("tail_sweep", 0.1)
    wing("empennage", span * 0.36, cr * 0.5, cr * 0.3, cr * ts, Lf * 0.45, R * 1.4, R * 0.25)
    box("derive", (R * 0.2, cr * 0.55, R * 2.4), (0, Lf * 0.5, R * 2.4), "blanc", slope_front=cr * (0.6 if jet else 0.3))
    emblem("colombe_d", DOVE, R * 1.6, (R * 0.12, Lf * 0.5, R * 2.5), SIDE_R)
    emblem("colombe_g", DOVE, R * 1.6, (-R * 0.12, Lf * 0.5, R * 2.5), SIDE_L)
    if p.get("gear"):   # train fixe
        for s in (-1, 1):
            box(f"jambe{s}", (R * 0.12, R * 0.15, R * 1.3), (s * R * 0.9, wy + cr * 0.2, R * 0.05), "or_sombre", rot=(0, s * 12, 0))
            cyl(f"roue{s}", R * 0.42, R * 0.25, (s * R * 1.05, wy + cr * 0.2, -R * 0.55), "chenille", axis="X", seg=12)
    engines = p.get("engines", [])
    blades = p.get("blades", 3)
    if not engines and not jet:   # monomoteur : hélice dans le nez
        if p.get("radial"):
            cyl("capot_radial", R * 1.12, Lf * 0.07, (0, -Lf * 0.43, R), "or", axis="Y", seg=16)
        cyl("cone_helice", R * 0.55, R * 0.8, (0, -Lf * 0.49, R), "or", axis="Y", r2=0.05, seg=12)
        propeller("helice", -Lf * 0.47, 0, R, R, blades, R * 3.2)
    if jet and not engines:   # chasseur à réaction : entrée d'air dans le nez, tuyère à l'arrière
        cyl("entree_air", R * 0.62, R * 0.25, (0, -Lf * 0.452, R), "chenille", axis="Y", seg=14)
        cyl("tuyere", R * 0.5, R * 0.6, (0, Lf * 0.6, R * 1.05), "or_sombre", axis="Y", seg=14)
    for i, ex in enumerate(engines):
        y_e = wy + sweep * abs(ex) / (span / 2)
        ez = wz - R * (0.45 if jet else 0.1)
        cyl(f"nacelle{i}", R * 0.55, cr * 1.1, (ex, y_e + cr * 0.15, ez), "blanc", axis="Y", r2=R * (0.5 if jet else 0.45), seg=12)
        cyl(f"capot{i}", R * 0.58, cr * 0.18, (ex, y_e - cr * 0.33, ez), "or", axis="Y", seg=12)
        if jet:
            cyl(f"entree{i}", R * 0.42, R * 0.2, (ex, y_e - cr * 0.43, ez), "chenille", axis="Y", seg=12)
        else:
            cyl(f"cone{i}", R * 0.3, R * 0.5, (ex, y_e - cr * 0.48, ez), "or", axis="Y", r2=0.03, seg=10)
            propeller(f"helice{i}", y_e - cr * 0.45, ex, ez, R * 0.8, blades, R * 2.0)
    return engines

def plane_locators(fam, p, engines):
    wy, wz, R, Lf, span = p.get("wing_y", -p["Lf"] * 0.15), p["R"] * p.get("wing_z", 0.6), p["R"], p["Lf"], p["span"]
    if fam == "gm_chasseur":
        loc("gun1", (span * 0.14, wy - 0.1, wz)); loc("gun2", (-span * 0.14, wy - 0.1, wz))
    else:
        loc("bomb", (0, -Lf * 0.05, R * 0.2))
        loc("engine1", (engines[0], wy, wz)); loc("engine2", (engines[-1], wy, wz))

# ====================================================================== NAVIRES
def hull_outline(L, B, n=14):
    def half(u):  # u = -1 à la proue (-Y), +1 à la poupe
        w = 1.0
        if u < -0.35: w = 1 - ((-u - 0.35) / 0.65) ** 1.7
        if u > 0.65:  w *= 1 - 0.45 * ((u - 0.65) / 0.35) ** 2
        return max(w, 0.0) * B / 2
    us = [-1 + 2 * i / (n - 1) for i in range(n)]
    right = [(half(u), u * L / 2) for u in us]
    left = [(-x, y) for x, y in reversed(right)]
    out = []
    for q in right + left:   # retire les doublons à la proue
        if not out or (abs(out[-1][0] - q[0]) > 1e-4 or abs(out[-1][1] - q[1]) > 1e-4):
            out.append(q)
    return out

def ship_hull(L, B, draft, free, deck_mat="pont"):
    o = hull_outline(L, B)
    prism("carene", o, draft, "carene", Matrix.Translation((0, 0, -draft / 2)) @ Matrix.Diagonal((0.97, 1, 1, 1)))
    prism("coque", o, free, "blanc", Matrix.Translation((0, 0, free / 2)))
    prism("liseré", o, free * 0.12, "or", Matrix.Translation((0, 0, free * 0.82)) @ Matrix.Diagonal((1.012, 1.004, 1, 1)))
    prism("pont", o, 0.02, deck_mat, Matrix.Translation((0, 0, free + 0.005)) @ Matrix.Diagonal((0.96, 0.985, 1, 1)))
    return free

def turret(name, y, z, size, guns, forward=True):
    s = -1 if forward else 1
    wide = 1.1 + max(0, guns - 3) * 0.25
    box(name, (size * wide, size * 1.3, size * 0.45), (0, y, z + size * 0.22), "blanc", slope_front=size * 0.2 if forward else 0,
        slope_back=0 if forward else size * 0.2, bevel=size * 0.04)
    box(name + "_toit", (size * (wide - 0.2), size * 1.0, size * 0.05), (0, y, z + size * 0.46), "or")
    for g in range(guns):
        x = (g - (guns - 1) / 2) * size * 0.26
        cyl(f"{name}_tube{g}", size * 0.06, size * 1.3, (x, y + s * size * 1.15, z + size * 0.25), "acier", axis="Y", seg=8)
    return (0, y + s * size * 1.8, z + size * 0.25)

def aa_guns(L, B, free, n):
    """Affûts anti-aériens le long des bordés (générations de guerre)."""
    for i in range(n):
        y = -L * 0.12 + (i // 2) * (L * 0.34 / max(1, n // 2 - 1 if n > 2 else 1))
        s = 1 if i % 2 else -1
        x = s * B * 0.36
        cyl(f"aa{i}", B * 0.07, 0.06, (x, y, free + 0.03), "or", seg=10)
        box(f"aa_bouclier{i}", (B * 0.1, B * 0.06, 0.07), (x, y - B * 0.04, free + 0.08), "blanc")
        for k in (-1, 1):
            cyl(f"aa_tube{i}{k}", 0.01, 0.22, (x + k * 0.025, y - 0.14, free + 0.1), "acier", axis="Y", seg=6, rot=(-25, 0, 0))

def ship_common_locs(L, free, turrets, smoke_y, hits):
    while len(turrets) < 4:   # les entités du jeu attendent turret_01 à turret_04
        turrets = turrets + [turrets[len(turrets) % len(turrets)]]
    for i, (tp, wy) in enumerate(turrets, 1):
        loc(f"turret_{i:02d}", tp); loc(f"turret_{i:02d}_water", (0, wy, 0.15))
    loc("exhaust_smoke", (0, smoke_y, free * 3.0))
    for i, y in enumerate(hits, 1):
        loc(f"damaged_smoke_{i:02d}", (0, y, free + 0.1)); loc(f"hit_effect_locator{i}", (0, y, free + 0.1))
    loc("moving_water_effect_front", (0, -L / 2, 0.01)); loc("moving_water_effect_back", (0, L / 2, 0.01))

def warship(p):
    L, B = p["L"], p["B"]
    free = ship_hull(L, B, p["draft"], p["free"])
    ts = p["tsize"]
    tur = []
    for t in p["turrets"]:
        y, raised, fwd = t[:3]
        guns = t[3] if len(t) > 3 else p["guns"]
        size = ts * (t[4] if len(t) > 4 else 1.0)
        z = free + (size * 0.45 if raised else 0)
        if raised:
            box(f"barbette{len(tur)}", (size * 0.9, size * 0.9, size * 0.45), (0, y, free + size * 0.22), "blanc")
        tur.append((turret(f"tourelle{len(tur)}", y, z, size, guns, fwd), y))
    # château, tour de lumière, cheminées
    sy, sl = p["sup_y"], p["sup_l"]
    box("chateau1", (B * 0.62, sl, ts * 0.5), (0, sy, free + ts * 0.25), "blanc", bevel=0.01)
    box("chateau2", (B * 0.48, sl * 0.7, ts * 0.45), (0, sy - sl * 0.08, free + ts * 0.72), "blanc", bevel=0.01)
    box("passerelle", (B * 0.52, sl * 0.18, ts * 0.12), (0, sy - sl * 0.36, free + ts * 0.98), "or")
    th = p.get("tower", 1.4)
    box("tour", (B * 0.26, B * 0.3, ts * th), (0, sy - sl * 0.15, free + ts * (0.9 + th / 2)), "blanc", top_scale=0.75)
    if p.get("tripod"):   # mât tripode des cuirassés de 1920
        for k, (dx, dy) in enumerate(((0, -0.12), (0.1, 0.1), (-0.1, 0.1))):
            cyl("mat", 0.018, ts * 2.4, (dx, sy - sl * 0.15 + dy, free + ts * 2.6), "or_sombre", seg=6)
        box("mat_hune", (B * 0.22, B * 0.22, ts * 0.25), (0, sy - sl * 0.15, free + ts * 3.8), "blanc")
    else:
        cyl("mat", 0.02, ts * 1.6, (0, sy - sl * 0.15, free + ts * (2.2 + th - 1.4) + ts * 0.8), "or_sombre", seg=6)
    emblem("soleil_tour", star(12), B * 0.55, (0, sy - sl * 0.15 - B * 0.16, free + ts * (0.9 + th * 0.78)), FRONT)
    nf = p.get("funnels", 1)
    for f in range(nf):
        fy = sy + sl * (0.3 + 0.32 * f)
        rf = B * (0.16 if nf == 1 else 0.12)
        cyl(f"cheminee{f}", rf, ts * 1.1, (0, fy, free + ts * 1.0), "blanc", seg=14, rot=(p.get("rake", 0), 0, 0))
        cyl(f"cheminee_or{f}", rf * 1.03, ts * 0.18, (0, fy, free + ts * 1.45), "or", seg=14)
    if p.get("aa"):
        aa_guns(L, B, free, p["aa"])
    for s, O in ((1, SIDE_R), (-1, SIDE_L)):
        emblem(f"colombe{s}", DOVE, p["free"] * 0.85, (s * (B / 2 * 0.93 + 0.01), -L * 0.25, p["free"] * 0.45), O)
    ship_common_locs(L, free, tur, sy + sl * 0.3, [-L * 0.28, sy, L * 0.27])
    return free

def carrier(p):
    L, B = p["L"], p["B"]
    k = L / 8.6
    free = ship_hull(L, B, 0.22, 0.42, deck_mat="blanc")
    box("pont_envol", (B * 1.15, L * 0.98, 0.06), (0, 0, free + 0.08), "pont")
    box("piste_axe", (0.05, L * 0.9, 0.065), (0, 0, free + 0.085), "or")
    for y in (-3.6 * k, 3.6 * k):
        box(f"bord{y}", (B * 1.1, 0.05, 0.065), (0, y, free + 0.085), "or")
    for i in range(p.get("lifts", 0)):   # ascenseurs
        box(f"ascenseur{i}", (B * 0.35, B * 0.35, 0.066), (0, (-1.8 + 2.4 * i) * k, free + 0.085), "or_sombre")
    emblem("soleil_pont", star(12), B * 0.9, (0, -1.6 * k, free + 0.12), FLAT)
    emblem("colombe_pont", DOVE, B * 0.9, (0, 1.6 * k, free + 0.12), FLAT)
    il, ih = p.get("island_l", 1.5), p.get("island_h", 0.55)
    box("ilot", (0.22, il, ih), (B * 0.5, 0.2, free + 0.1 + ih / 2), "blanc", bevel=0.01)
    box("ilot_or", (0.23, il * 1.01, 0.06), (B * 0.5, 0.2, free + 0.1 + ih * 0.95), "or")
    if p.get("bridge"):
        box("ilot_tour", (0.2, il * 0.45, ih * 0.55), (B * 0.5, 0.2 - il * 0.15, free + 0.1 + ih * 1.25), "blanc", bevel=0.01)
    cyl("ilot_cheminee", 0.14, 0.4, (B * 0.5, 0.2 + il * 0.27, free + ih + 0.3), "blanc", seg=12)
    cyl("ilot_mat", 0.015, 0.6, (B * 0.5, 0.2 - il * 0.2, free + ih + 0.4), "or_sombre", seg=6)
    emblem("ilot_soleil", star(12), 0.35, (B * 0.5 + 0.12, -0.2, free + 0.1 + ih * 0.5), SIDE_R)
    if p.get("aa"):
        aa_guns(L * 0.9, B * 1.25, free + 0.1, p["aa"])
    for s, O in ((1, SIDE_R), (-1, SIDE_L)):
        emblem(f"colombe{s}", DOVE, 0.36, (s * (B / 2 * 0.93 + 0.01), -L * 0.25, 0.21), O)
    for i, (y, z) in enumerate([(-3.2, 0.52), (0.76, 0.52), (2.98, 0.52)], 1):
        loc(f"damaged_smoke{i}", (0, y * k, z))
    loc("hit_effect_locator1", (0, -3.2 * k, 0.5)); loc("hit_effect_locator2", (0, 2.7 * k, 0.5))
    loc("explosion_death_locator", (-0.1, 0.9 * k, 0.54)); loc("explosion_death2_locator", (-0.16, -0.77 * k, 0.54))
    for i in range(11):
        loc(f"airplane_locator_{i + 1}", ((-0.3 if i % 2 else 0.3), (-3.6 + i * 0.7) * k, free + 0.15))

# Points d'attache autour du navire (dans l'eau), repris tels quels du jeu
WATER_LOCS = {
    "gm_cuirasse": {f"miss_effect_locator{i+1}": p for i, p in enumerate([(2.82, -3.84, 0), (4.42, 0.29, 0), (3.04, 4.47, 0), (-3.52, -3.83, 0), (-4.52, 0.52, 0), (-3.94, 4.21, 0)])},
    "gm_croiseur": {f"miss_effect_left_{i+1:02d}": p for i, p in enumerate([(2.82, -3.84, 0), (4.42, 0.29, 0), (3.04, 4.47, 0), (-3.52, -3.83, 0), (-4.52, 0.52, 0), (-3.94, 4.21, 0)])},
    "gm_porte_avions": dict({f"miss_effect_locator{i+1}": p for i, p in enumerate([(2.54, -4.03, 0), (2.52, 0.66, 0), (2.13, 3.46, 0), (-1.32, 2.53, 0), (-3.45, -0.07, 0), (-1.26, -2.54, 0)])},
                            front_moving_water_effect=(0, -4.16, 0), back_moving_water_effect=(0, 4.08, 0),
                            **{f"airplane_locator_death2_{i}": p for i, p in zip(range(6, 11), [(-1.76, 0.18, 0.02), (-0.58, 1.1, 0.02), (-1.56, -2.17, 0.02), (-0.89, -2.51, 0.02), (1.28, -2.71, 0.02)])}),
}

# ====================================================================== GÉNÉRATIONS
# id -> (famille, constructeur, paramètres, facteur de taille, libellé). Génération = numéro du type du jeu
# (light_tank_chassis_2 -> gm_char_leger_2) ; 4 = char moderne / super-lourd, avion à réaction ; cuirassé 5 = super-lourd.
T, P, S, C = "tank", "plane", "ship", "carrier"
GENS = {
    # ---- chars légers
    "gm_char_leger_0": ("gm_char_leger", T, dict(L=3.6, W=1.75, tw=0.36, th=0.72, hh=0.78, wheels=6, tr=0.42, ty=-0.05, tt=0.68,
                        bl=0.55, br=0.05, glacis=0.35, sup=0.72, tail=True, brake=False), 0.85, "Char léger de Lumière 1918"),
    "gm_char_leger_1": ("gm_char_leger", T, dict(L=4.2, W=2.1, tw=0.42, th=0.75, hh=0.55, wheels=4, tr=0.55, ty=0.15, tt=0.62, turret="box",
                        bl=1.1, br=0.06, twin_exhaust=True), 0.95, "Char léger de Lumière"),
    "gm_char_leger_2": ("gm_char_leger", T, dict(L=4.5, W=2.25, tw=0.44, th=0.72, hh=0.55, wheels=5, tr=0.62, ty=0.05, tt=0.6,
                        bl=1.6, br=0.065, glacis=1.6), 1.0, "Char léger de Lumière amélioré"),
    "gm_char_leger_3": ("gm_char_leger", T, dict(L=4.9, W=2.4, tw=0.46, th=0.7, hh=0.5, wheels=5, tr=0.72, ty=0.0, tt=0.58, turret="flat",
                        bl=2.3, br=0.07, glacis=2.0, skirts=True, twin_exhaust=True), 1.08, "Char léger de Lumière avancé"),
    # ---- chars moyens (4 = char moderne)
    "gm_char_moyen_0": ("gm_char_moyen", T, dict(L=4.8, W=2.2, tw=0.45, th=0.9, hh=0.8, wheels=6, tr=0.6, ty=0.1, tt=0.7,
                        bl=0.9, br=0.07, glacis=0.6, brake=False), 0.9, "Char moyen de Lumière 1918"),
    "gm_char_moyen_1": ("gm_char_moyen", T, dict(L=5.4, W=2.6, tw=0.50, th=0.85, hh=0.62, wheels=5, tr=0.88, ty=-0.25, tt=0.72,
                        bl=2.1, br=0.085), 1.0, "Char moyen de Lumière"),
    "gm_char_moyen_2": ("gm_char_moyen", T, dict(L=5.8, W=2.8, tw=0.52, th=0.85, hh=0.6, wheels=5, tr=0.95, ty=-0.2, tt=0.72,
                        bl=2.8, br=0.09, glacis=1.8, twin_exhaust=True), 1.05, "Char moyen de Lumière amélioré"),
    "gm_char_moyen_3": ("gm_char_moyen", T, dict(L=6.2, W=3.0, tw=0.55, th=0.8, hh=0.58, wheels=6, tr=1.0, ty=-0.1, tt=0.7, turret="flat",
                        bl=3.4, br=0.095, glacis=2.2, skirts=True, evac=True, twin_exhaust=True), 1.1, "Char moyen de Lumière avancé"),
    "gm_char_moyen_4": ("gm_char_moyen", T, dict(L=6.6, W=3.1, tw=0.55, th=0.75, hh=0.5, wheels=6, tr=1.15, ty=0.1, tt=0.6, turret="flat",
                        bl=4.2, br=0.1, glacis=2.6, skirts=True, evac=True, twin_exhaust=True), 1.15, "Char de Lumière moderne"),
    # ---- chars lourds (4 = super-lourd)
    "gm_char_lourd_0": ("gm_char_lourd", T, dict(L=7.0, W=2.6, tw=0.7, th=1.5, hh=0.7, wheels=9, tr=0.5, ty=-1.4, tt=0.65,
                        bl=0.9, br=0.07, glacis=0.5, sup=0.85, turret2=(1.9, 0.38, 0.5), twin_exhaust=True, brake=False), 1.0, "Char lourd de Lumière 1918"),
    "gm_char_lourd_1": ("gm_char_lourd", T, dict(L=6.4, W=2.5, tw=0.62, th=1.35, hh=0.55, wheels=7, tr=0.58, ty=-0.35, tt=0.70, turret="box",
                        bl=1.0, br=0.07, hull_gun=True, twin_exhaust=True, glacis=0.9, sup=0.88), 1.0, "Char lourd de Lumière"),
    "gm_char_lourd_2": ("gm_char_lourd", T, dict(L=6.6, W=3.0, tw=0.6, th=0.95, hh=0.75, wheels=7, tr=1.0, ty=-0.1, tt=0.85, turret="box",
                        bl=3.0, br=0.1, glacis=1.4, twin_exhaust=True), 1.05, "Char lourd de Lumière amélioré"),
    "gm_char_lourd_3": ("gm_char_lourd", T, dict(L=7.2, W=3.3, tw=0.65, th=0.95, hh=0.7, wheels=8, tr=1.15, ty=0.0, tt=0.85, turret="flat",
                        bl=4.0, br=0.11, glacis=2.0, skirts=True, evac=True, twin_exhaust=True), 1.1, "Char lourd de Lumière avancé"),
    "gm_char_lourd_4": ("gm_char_lourd", T, dict(L=8.5, W=3.6, tw=0.8, th=1.05, hh=0.85, wheels=9, tr=1.25, ty=0.3, tt=0.95, turret="box",
                        bl=4.2, br=0.13, glacis=1.8, skirts=True, turret2=(-2.2, 0.5, 0.55), twin_exhaust=True), 1.25, "Char super-lourd de Lumière"),
    # ---- chasseurs (4 = réaction)
    "gm_chasseur_0": ("gm_chasseur", P, dict(Lf=7.2, R=0.55, span=9.0, chord=1.6, wing_z=0.3, biplane=True, gear=True, blades=2, radial=True,
                      taper=0.9, sweep=0.05, cockpit=0.02), 0.9, "Chasseur Céleste biplan"),
    "gm_chasseur_1": ("gm_chasseur", P, dict(Lf=9.0, R=0.55, span=10.5, chord=2.0, wing_z=0.45), 0.95, "Chasseur Céleste"),
    "gm_chasseur_2": ("gm_chasseur", P, dict(Lf=9.6, R=0.58, span=11.0, chord=2.0, wing_z=0.45, cockpit=0.06, taper=0.55), 1.0, "Chasseur Céleste amélioré"),
    "gm_chasseur_3": ("gm_chasseur", P, dict(Lf=10.2, R=0.6, span=11.4, chord=2.1, wing_z=0.4, blades=4, bubble=True, cockpit=0.05,
                      taper=0.45), 1.03, "Chasseur Céleste avancé"),
    "gm_chasseur_4": ("gm_chasseur", P, dict(Lf=11.0, R=0.6, span=10.0, chord=2.8, wing_z=0.5, jet=True, bubble=True, cockpit=0.22,
                      sweep=0.9, taper=0.4, tail_sweep=0.6, wing_y=-11.0 * 0.05), 1.05, "Chasseur Céleste à réaction"),
    # ---- bombardiers moyens
    "gm_bombardier_0": ("gm_bombardier", P, dict(Lf=12.0, R=0.9, span=18.0, chord=3.0, wing_z=1.8, engines=[-3.2, 3.2], gear=True, blades=2,
                        glass_nose=True, cockpit=0.25, taper=0.8, sweep=0.05), 0.9, "Bombardier de la Justice 1933"),
    "gm_bombardier_1": ("gm_bombardier", P, dict(Lf=14.0, R=0.85, span=19.0, chord=3.0, wing_z=0.9, cockpit=0.30, engines=[-3.4, 3.4]), 0.95, "Bombardier de la Justice"),
    "gm_bombardier_2": ("gm_bombardier", P, dict(Lf=15.0, R=0.9, span=20.0, chord=3.1, wing_z=0.9, cockpit=0.30, engines=[-3.5, 3.5],
                        glass_nose=True, turrets=[0.2]), 1.0, "Bombardier de la Justice amélioré"),
    "gm_bombardier_3": ("gm_bombardier", P, dict(Lf=16.0, R=0.92, span=20.0, chord=3.2, wing_z=0.8, cockpit=0.30, engines=[-3.6, 3.6],
                        glass_nose=True, turrets=[-0.18, 0.22], blades=4), 1.03, "Bombardier de la Justice avancé"),
    "gm_bombardier_4": ("gm_bombardier", P, dict(Lf=17.0, R=0.9, span=19.0, chord=3.6, wing_z=0.9, cockpit=0.33, engines=[-3.8, 3.8],
                        jet=True, sweep=0.8, taper=0.45, tail_sweep=0.5, glass_nose=True), 1.05, "Bombardier de la Justice à réaction"),
    # ---- bombardiers lourds
    "gm_bombardier_lourd_0": ("gm_bombardier_lourd", P, dict(Lf=19.0, R=1.3, span=30.0, chord=4.6, wing_z=1.6, engines=[-10.0, -4.5, 4.5, 10.0],
                              gear=True, blades=2, glass_nose=True, cockpit=0.28, taper=0.8, sweep=0.05), 0.9, "Bombardier lourd de la Justice 1933"),
    "gm_bombardier_lourd_1": ("gm_bombardier_lourd", P, dict(Lf=22.0, R=1.25, span=31.0, chord=4.4, wing_z=0.7, cockpit=0.30,
                              engines=[-11.5, -5.5, 5.5, 11.5]), 0.95, "Bombardier lourd de la Justice"),
    "gm_bombardier_lourd_2": ("gm_bombardier_lourd", P, dict(Lf=23.0, R=1.3, span=32.0, chord=4.4, wing_z=0.7, cockpit=0.30,
                              engines=[-11.8, -5.6, 5.6, 11.8], glass_nose=True, turrets=[-0.15, 0.25]), 1.0, "Bombardier lourd de la Justice amélioré"),
    "gm_bombardier_lourd_3": ("gm_bombardier_lourd", P, dict(Lf=25.0, R=1.35, span=34.0, chord=4.4, wing_z=0.6, cockpit=0.30,
                              engines=[-12.5, -6.0, 6.0, 12.5], glass_nose=True, turrets=[-0.2, 0.05, 0.28], blades=4, taper=0.4), 1.05, "Bombardier lourd de la Justice avancé"),
    "gm_bombardier_lourd_4": ("gm_bombardier_lourd", P, dict(Lf=27.0, R=1.3, span=32.0, chord=5.0, wing_z=0.9, cockpit=0.33,
                              engines=[-11.0, -6.0, 6.0, 11.0], jet=True, sweep=1.0, taper=0.4, tail_sweep=0.6, glass_nose=True), 1.08, "Bombardier lourd de la Justice à réaction"),
    # ---- cuirassés (5 = super-lourd)
    "gm_cuirasse_1": ("gm_cuirasse", S, dict(L=10.0, B=1.5, draft=0.35, free=0.4, tsize=0.48, guns=2, sup_y=0.2, sup_l=2.4, funnels=2, tripod=True,
                      turrets=[(-3.2, False, True), (-2.2, True, True), (3.4, False, False), (2.5, True, False)]), 0.92, "Cuirassé de Lumière 1922"),
    "gm_cuirasse_2": ("gm_cuirasse", S, dict(L=11.0, B=1.55, draft=0.35, free=0.42, tsize=0.55, guns=3, sup_y=0.6, sup_l=2.2,
                      turrets=[(-3.0, False, True), (-1.8, True, True), (3.4, False, False), (2.4, True, False)]), 1.0, "Cuirassé de Lumière"),
    "gm_cuirasse_3": ("gm_cuirasse", S, dict(L=11.4, B=1.6, draft=0.35, free=0.44, tsize=0.6, guns=4, sup_y=0.3, sup_l=2.4, tower=1.9, rake=-8, aa=6,
                      turrets=[(-3.3, False, True), (-2.0, True, True), (3.6, False, False, 3, 0.6)]), 1.03, "Cuirassé de Lumière amélioré"),
    "gm_cuirasse_4": ("gm_cuirasse", S, dict(L=11.8, B=1.65, draft=0.35, free=0.46, tsize=0.62, guns=3, sup_y=0.4, sup_l=2.6, tower=2.0, rake=-12, aa=10,
                      turrets=[(-3.4, False, True), (-2.2, True, True), (3.4, False, False)]), 1.06, "Cuirassé de Lumière avancé"),
    "gm_cuirasse_5": ("gm_cuirasse", S, dict(L=12.6, B=1.85, draft=0.4, free=0.5, tsize=0.7, guns=3, sup_y=0.4, sup_l=2.8, tower=2.2, rake=-12, aa=12,
                      turrets=[(-3.8, False, True), (-2.5, True, True), (3.9, False, False), (2.7, True, False)]), 1.15, "Cuirassé super-lourd de Lumière"),
    # ---- croiseurs
    "gm_croiseur_1": ("gm_croiseur", S, dict(L=10.2, B=1.05, draft=0.2, free=0.32, tsize=0.38, guns=2, sup_y=-0.3, sup_l=2.6, funnels=2, tripod=True,
                      turrets=[(-3.4, False, True), (-2.7, True, True), (3.2, False, False), (2.5, True, False)]), 0.95, "Croiseur de Lumière 1922"),
    "gm_croiseur_2": ("gm_croiseur", S, dict(L=10.6, B=1.10, draft=0.2, free=0.34, tsize=0.42, guns=2, sup_y=-0.2, sup_l=2.4,
                      turrets=[(-3.5, False, True), (-2.8, True, True), (3.0, False, False), (2.3, True, False)]), 1.0, "Croiseur de Lumière"),
    "gm_croiseur_3": ("gm_croiseur", S, dict(L=10.9, B=1.15, draft=0.2, free=0.35, tsize=0.45, guns=3, sup_y=-0.1, sup_l=2.4, tower=1.7, rake=-8, aa=4,
                      turrets=[(-3.5, False, True), (-2.7, True, True), (3.1, False, False)]), 1.03, "Croiseur de Lumière amélioré"),
    "gm_croiseur_4": ("gm_croiseur", S, dict(L=11.2, B=1.2, draft=0.22, free=0.36, tsize=0.46, guns=3, sup_y=0.0, sup_l=2.6, tower=1.8, rake=-12, aa=8,
                      turrets=[(-3.6, False, True), (-2.8, True, True), (3.3, False, False), (2.5, True, False)]), 1.06, "Croiseur de Lumière avancé"),
    # ---- porte-avions
    "gm_porte_avions_1": ("gm_porte_avions", C, dict(L=8.6, B=1.3), 1.0, "Porte-avions cosmique"),
    "gm_porte_avions_2": ("gm_porte_avions", C, dict(L=9.0, B=1.4, island_l=1.7, island_h=0.6, bridge=True, lifts=2, aa=6), 1.05, "Porte-avions cosmique amélioré"),
    "gm_porte_avions_3": ("gm_porte_avions", C, dict(L=9.6, B=1.5, island_l=1.9, island_h=0.65, bridge=True, lifts=3, aa=10), 1.1, "Porte-avions cosmique avancé"),
}

def build(uid):
    fam, kind, p, _, _ = GENS[uid]
    if kind == T: tank(p)
    elif kind == P: plane_locators(fam, p, plane(p))
    elif kind == S: warship(p)
    else: carrier(p)

def save(uid):
    fam, kind, _, k, _ = GENS[uid]
    dims = tuple(d * k for d in DIMS[fam])
    fit(dims, axis=0 if kind == P else 1, extra_locs=WATER_LOCS.get(fam))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, uid + ".blend"))
    render_preview(os.path.join(WORK, f"apercu_{uid}.png"))
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    print("MODELE", uid, "pieces", len(meshes), "sommets", sum(len(o.data.vertices) for o in meshes))

if __name__ == "__main__" and "--" in sys.argv:
    for uid in GENS:
        if WANT and uid not in WANT:
            continue
        reset(); build(uid); save(uid)
    print("CONSTRUCTION TERMINEE")
