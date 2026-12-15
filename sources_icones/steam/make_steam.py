# Images de la page Steam Workshop : vignette 512x512, galerie 1920x1080, bandeaux de section 1000x120.
# Usage : python -I make_steam.py <dossier sources_icones> <dossier sortie>
import json, os, site, subprocess, sys
sys.path.append(site.getusersitepackages())
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]
WORK = os.path.join(OUT, "tmp")
os.makedirs(WORK, exist_ok=True)
PC = r"C:\Program Files\ArtCraft\PhotoCraft\photocraft-cli.exe"
VC = r"C:\Program Files\VectorCraft\vectorcraft-cli.exe"
F = r"C:\Windows\Fonts"
ICON = os.path.join(SRC, "photos", "work", "final")      # 36 icônes peintes d'après photo
ICON2 = os.path.join(SRC, "work", "styled")              # icônes dessinées (gouvernement, état-major)
PHOTO = os.path.join(SRC, "photos", "choisies")
GOLD = [(255, 244, 190), (240, 196, 80), (176, 112, 24), (120, 72, 12)]
INK = (18, 12, 6)

def font(size, style="b"):
    return ImageFont.truetype(os.path.join(F, {"b": "georgiab.ttf", "r": "georgia.ttf", "i": "georgiai.ttf", "z": "georgiaz.ttf"}[style]), size)

def photocraft(src, dst, cmds):
    args = [PC, "run", src]
    for c, p in cmds:
        args += ["--cmd", c, "--params", json.dumps(p)]
    subprocess.run(args + ["--out", dst], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def pc_img(im, name, cmds):
    a, b = os.path.join(WORK, name + "_in.png"), os.path.join(WORK, name + "_out.png")
    im.save(a)
    photocraft(a, b, cmds)
    return Image.open(b).convert("RGBA")

def cover(im, w, h, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = min(max(round(im.width * cx - w / 2), 0), im.width - w)
    y = min(max(round(im.height * cy - h / 2), 0), im.height - h)
    return im.crop((x, y, x + w, y + h))

def vignette(im, strength=0.65):
    w, h = im.size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    k = np.clip(1 - strength * np.clip(d - 0.35, 0, None) ** 1.4, 0, 1)[..., None]
    a = np.asarray(im.convert("RGB")).astype(np.float32) * k
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")

def darken(im, f):
    return Image.fromarray((np.asarray(im.convert("RGB")).astype(np.float32) * f).astype(np.uint8)).convert("RGBA")

def painted_bg(photo, w, h, cx=0.5, cy=0.5, dark=0.7, name="bg"):
    im = cover(Image.open(photo).convert("RGB"), w, h, cx, cy)
    im = pc_img(im, name, [
        ("filter.stylize.oilPaint", {"stylization": 3.0, "cleanliness": 6, "scale": 1.6, "bristleDetail": 2, "lighting": False}),
        ("image.adjustments.hueSaturation", {"saturation": -15}),
        ("image.adjustments.photoFilter", {"filter": "warming85", "density": 22}),
    ])
    return vignette(darken(im, dark))

def flag_bg(w, h):
    p = os.path.join(WORK, f"flag_{w}x{h}.png")
    fw = max(w, round(h * 1640 / 1040))
    subprocess.run([VC, "convert", os.path.join(SRC, "drapeau", "work", "drapeau.svg"), p, "--width", str(fw),
                    "--height", str(round(fw * 1040 / 1640))], check=True, stdout=subprocess.DEVNULL)
    return cover(Image.open(p).convert("RGBA"), w, h)

def gold_text(text, size, style="b", spacing=0, styled=True, max_w=None):
    """Texte doré en relief (dégradé + biseau, contour et ombre PhotoCraft)."""
    f = font(size, style)
    if max_w:   # réduit la taille jusqu'à tenir dans la largeur voulue
        while size > 10 and f.getlength(text) + spacing * len(text) > max_w:
            size -= 2
            f = font(size, style)
    l, t, r, b = f.getbbox(text)
    pad = size // 2
    w, h = r - l + 2 * pad + spacing * len(text), b - t + 2 * pad
    mask = Image.new("L", (w, h))
    d = ImageDraw.Draw(mask)
    if spacing:
        x = pad
        for ch in text:
            d.text((x - l, pad - t), ch, font=f, fill=255)
            x += f.getlength(ch) + spacing
    else:
        d.text((pad - l, pad - t), text, font=f, fill=255)
    grad = np.zeros((h, w, 3), np.float32)
    ys = np.linspace(0, 1, h)[:, None]
    stops = np.linspace(pad / h, 1 - pad / h, len(GOLD))
    for c in range(3):
        grad[..., c] = np.interp(ys, stops, [g[c] for g in GOLD])
    im = Image.fromarray(grad.astype(np.uint8)).convert("RGBA")
    im.putalpha(mask)
    if not styled:
        return im
    k = max(1, size // 40)
    return pc_img(im, "txt", [
        ("layer.layerStyle.bevelEmboss", {"style": "inner", "technique": "smooth", "depth": 140, "size": 2 + k, "soften": 1, "angle": 120,
                                          "altitude": 40, "highlightOpacity": 70, "shadowOpacity": 60, "useGlobalLight": False}),
        ("layer.layerStyle.stroke", {"size": 1 + k, "position": "outside", "color": "#160e05", "opacity": 100, "add": True}),
        ("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": 80, "angle": 120, "distance": 2 + 2 * k, "size": 4 + 3 * k,
                                         "useGlobalLight": False, "add": True}),
    ])

def plain_text(d, xy, text, size, fill=(236, 226, 200), style="r", anchor="la", shadow=True):
    f = font(size, style)
    if shadow:
        d.text((xy[0] + 2, xy[1] + 2), text, font=f, fill=(0, 0, 0, 200), anchor=anchor)
    d.text(xy, text, font=f, fill=fill, anchor=anchor)

def paste_center(base, im, cx, cy):
    base.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))

def panel(base, box, alpha=170):
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", base.size)
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle(box, 18, fill=(14, 12, 22, alpha))
    d.rounded_rectangle(box, 18, outline=(196, 150, 60, 255), width=3)
    d.rounded_rectangle((x0 + 8, y0 + 8, x1 - 8, y1 - 8), 12, outline=(120, 84, 30, 200), width=1)
    base.alpha_composite(lay)

def glow(im, radius, color=(255, 210, 110), strength=1.0):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(radius))
    a = a.point(lambda v: min(255, int(v * strength)))
    g = Image.new("RGBA", im.size, color + (0,))
    g.putalpha(a)
    return g

def icon(fid, w):
    p = os.path.join(ICON, fid + ".png")
    im = Image.open(p if os.path.exists(p) else os.path.join(ICON2, fid + ".png")).convert("RGBA")
    return im.resize((w, round(w * im.height / im.width)), Image.LANCZOS)

def finish(im, name, jpg=True):
    im = pc_img(im, name, [("filter.noise.addNoise", {"amount": 2, "distribution": "gaussian", "monochromatic": True, "seed": 3})])
    p = os.path.join(OUT, name + (".jpg" if jpg else ".png"))
    if jpg:
        im.convert("RGB").save(p, quality=90, optimize=True)
    else:
        im.save(p, optimize=True)
    print(name, im.size, os.path.getsize(p) // 1024, "Ko")

SHIP = Image.open(os.path.join(OUT, "..", "work", "vaisseau_grand.png")).convert("RGBA")
SHIP_SQ = Image.open(os.path.join(OUT, "..", "work", "vaisseau_carre.png")).convert("RGBA")
def clean_alpha(im):   # le débruitage de Cycles laisse un voile presque transparent sur tout le cadre
    a = np.asarray(im.getchannel("A")).astype(np.float32)
    a = np.clip((a - 12) * 255 / 243, 0, 255).astype(np.uint8)
    im.putalpha(Image.fromarray(a))
    return im.crop(im.getbbox())
SHIP, SHIP_SQ = clean_alpha(SHIP), clean_alpha(SHIP_SQ)

def ship(w):
    s = SHIP.resize((w, round(w * SHIP.height / SHIP.width)), Image.LANCZOS)
    out = Image.new("RGBA", (s.width + 200, s.height + 200))
    out.alpha_composite(s, (100, 100))
    halo = glow(out, max(8, w // 30), strength=0.9)   # flou calculé avec une marge : pas de bord net
    halo.alpha_composite(out)
    return halo

BRANCHES = [
    ("Politique", "Politics", ["gm_revelation", "gm_elvita", "gm_droit_divin", "gm_cinquante_engagements", "gm_zero_parrainage",
                               "gm_villeneuve_esclapon", "gm_dernier_pape", "gm_rompre_allies", "gm_sacre"]),
    ("Mystique", "Mysticism", ["gm_aldebaran", "gm_vierge_serres", "gm_nostradamus", "gm_merlin", "gm_telepathie", "gm_agartha"]),
    ("Industrie", "Industry", ["gm_cite_de_lumiere", "gm_societe_elvita", "gm_queyras", "gm_mobilisation_sacree", "gm_toubab_dialaw"]),
    ("Armée", "Army", ["gm_armee_de_la_paix", "gm_flute_de_pan", "gm_vaisseaux_dores", "gm_marche_pacifique",
                        "gm_deesse_quatre_doigts", "gm_hommes_verts"]),
    ("Gouvernement", "Government", ["gm_conseil_des_sages", "gm_ministere_paix", "gm_conscription_sacree", "gm_economie_de_lumiere",
                                    "gm_commerce_equitable", "gm_haute_administration", "gm_mobilisation_economique",
                                    "gm_choix_du_regime", "gm_monarchie_absolue", "gm_republique_cosmique", "gm_cour_de_lumiere",
                                    "gm_referendum_cosmique", "gm_gouvernement_planetaire", "gm_ambassadeurs_lumiere",
                                    "gm_benelux_lumiere", "gm_garanties_paix", "gm_protectorats_lumiere", "gm_conference_paix"]),
    ("État-major", "High Command", ["gm_etat_major", "gm_grande_armee", "gm_fusils_benits", "gm_artillerie_celeste", "gm_chars_lumiere",
                                    "gm_ecole_guerre", "gm_ligne_paix", "gm_divisions_elite", "gm_anges_parachutistes",
                                    "gm_garde_monarque", "gm_escadre_anges", "gm_chasseurs_celestes", "gm_bombardiers_justice",
                                    "gm_bases_aeriennes", "gm_radar_divin", "gm_maitrise_ciel", "gm_jets_cosmiques", "gm_flotte_paix",
                                    "gm_chantiers_navals", "gm_sous_marins", "gm_cuirasses_lumiere", "gm_porte_avions",
                                    "gm_fusiliers_marins", "gm_maitre_oceans"]),
    ("Conquête", "Conquest", ["gm_croisade_paix", "gm_paix_voisins", "gm_paix_albion", "gm_paix_mediterranee", "gm_paix_ours_rouge",
                              "gm_paix_nouveau_monde", "gm_paix_soleil_levant", "gm_paix_universelle", "gm_paix_dans_le_monde",
                              "gm_cap_aldebaran"]),
]
NB_FOCUS = sum(len(b[2]) for b in BRANCHES)

# ------------------------------------------------------------------ vignette 512x512
def thumbnail():
    im = flag_bg(820, 520).crop((154, 0, 666, 520)).resize((512, 512), Image.LANCZOS)
    im = vignette(im, 0.5)
    t1 = gold_text("LE GRAND", 66, spacing=3, max_w=440)
    t2 = gold_text("MONARQUE", 74, spacing=3, max_w=470)
    paste_center(im, t1, 256, 62)
    paste_center(im, t2, 256, 128)
    s = ship(330)
    paste_center(im, s, 256, 340)
    band = Image.new("RGBA", im.size)
    d = ImageDraw.Draw(band)
    d.rectangle((0, 432, 512, 494), fill=(110, 18, 22, 235))
    d.line((0, 432, 512, 432), fill=(220, 170, 70), width=3)
    d.line((0, 494, 512, 494), fill=(220, 170, 70), width=3)
    im.alpha_composite(band)
    paste_center(im, gold_text("LA PAIX MONDIALE", 38, spacing=2, max_w=470), 256, 463)
    finish(im, "thumbnail", jpg=False)

# ------------------------------------------------------------------ 1 : titre
def g_titre():
    W, H = 1920, 1080
    fl = flag_bg(W + 700, round((W + 700) * 1040 / 1640))
    im = fl.crop((20, (fl.height - H) // 2, 20 + W, (fl.height - H) // 2 + H))
    shade = Image.new("RGBA", (W, H))
    a = np.clip(np.linspace(1.0, -0.35, W), 0, 1)[None, :].repeat(H, 0) ** 0.8
    shade.putalpha(Image.fromarray((a * 225).astype(np.uint8)))
    im.alpha_composite(shade)
    im = vignette(im, 0.45)
    paste_center(im, gold_text("LE GRAND MONARQUE", 132, spacing=4, max_w=1160), 640, 250)
    paste_center(im, gold_text("La Paix Mondiale", 86, style="z"), 640, 390)
    d = ImageDraw.Draw(im)
    d.line((250, 470, 1030, 470), fill=(210, 160, 70), width=3)
    plain_text(d, (640, 520), "Sylvain Pierre Durif, Christ cosmique,", 46, anchor="ma")
    plain_text(d, (640, 580), "prend la France. Puis le monde. Pour la paix.", 46, anchor="ma")
    plain_text(d, (640, 670), "The Cosmic Christ takes France. Then the world. For peace.", 34, fill=(200, 190, 165), style="i", anchor="ma")
    plain_text(d, (640, 770), f"{NB_FOCUS} focus  ·  Balance Cosmique  ·  Énergie Cosmique", 32, fill=(232, 196, 110), anchor="ma")
    plain_text(d, (640, 820), "Vaisseau de la Vierge Marie en 3D  ·  Drapeau unique", 32, fill=(232, 196, 110), anchor="ma")
    s = ship(720)
    paste_center(im, s, 1530, 880)
    finish(im, "galerie_1_titre")

# ------------------------------------------------------------------ 2 : arbre de focus
def g_arbre():
    W, H = 1920, 1080
    im = painted_bg(os.path.join(PHOTO, "etoiles_poussiere.jpg"), W, H, dark=0.55, name="bg_arbre")
    paste_center(im, gold_text(f"{NB_FOCUS} focus du Grand Monarque", 78, max_w=1800), W / 2, 78)
    d = ImageDraw.Draw(im)
    plain_text(d, (W / 2, 140), f"{NB_FOCUS} national focuses in {len(BRANCHES)} branches", 30, fill=(205, 195, 170), style="i", anchor="ma")
    panel(im, (40, 190, W - 40, H - 30), 150)
    d = ImageDraw.Draw(im)
    # une ligne par branche, deux pour les branches de plus de 12 focus
    IW, PX, PY, MAXI = 100, 118, 93, 12
    y = 202
    for fr, en, ids in BRANCHES:
        plain_text(d, (80, y + 14), fr, 34, fill=(240, 200, 110), style="b")
        plain_text(d, (80, y + 56), en, 22, fill=(190, 180, 160), style="i")
        lignes = -(-len(ids) // MAXI)
        par_ligne = -(-len(ids) // lignes)
        for i, fid in enumerate(ids):
            im.alpha_composite(icon(fid, IW), (400 + (i % par_ligne) * PX, y + (i // par_ligne) * PY))
        y += lignes * PY
    finish(im, "galerie_2_arbre")

# ------------------------------------------------------------------ 3 : balance cosmique + énergie
def g_balance():
    W, H = 1920, 1080
    im = painted_bg(os.path.join(PHOTO, "gm_revelation.jpg"), W, H, cx=0.6, cy=0.4, dark=0.42, name="bg_balance")
    paste_center(im, gold_text("La Balance Cosmique", 92, max_w=1800), W / 2, 92)
    d = ImageDraw.Draw(im)
    plain_text(d, (W / 2, 168), "The Cosmic Balance: do the French laugh at him, or believe in him?", 32, fill=(210, 200, 175), style="i", anchor="ma")
    panel(im, (60, 230, W - 60, 640), 175)
    # icônes des deux côtés (DDS du mod, agrandies)
    bop = os.path.join(SRC, "..", "grand_monarque", "gfx", "interface", "bop")
    for name, x in [("bop_gm_fou_rire.dds", 190), ("bop_gm_ferveur.dds", W - 190)]:
        ic = Image.open(os.path.join(bop, name)).convert("RGBA").resize((144, 176), Image.LANCZOS)
        paste_center(im, ic, x, 400)
    d = ImageDraw.Draw(im)
    plain_text(d, (190, 500), "Le Fou Rire", 34, fill=(240, 200, 110), style="b", anchor="ma")
    plain_text(d, (190, 545), "Laughter", 26, fill=(190, 180, 160), style="i", anchor="ma")
    plain_text(d, (W - 190, 500), "La Ferveur", 34, fill=(240, 200, 110), style="b", anchor="ma")
    plain_text(d, (W - 190, 545), "Fervour", 26, fill=(190, 180, 160), style="i", anchor="ma")
    x0, x1, yb = 330, W - 330, 330
    segs = [(-1, -0.6, (150, 40, 40), "Fou rire national", "+2 PP/j, +30 % stabilité"),
            (-0.6, -0.2, (170, 90, 50), "Rire moqueur", "+1 PP/j, +15 % stabilité"),
            (-0.2, 0.2, (120, 110, 100), "Perplexité nationale", "+0,5 PP/j, +5 % stabilité"),
            (0.2, 0.6, (60, 110, 190), "Le peuple y croit", "+15 % moral, +25 % recrues"),
            (0.6, 1, (40, 70, 200), "Ferveur cosmique", "+30 % moral, +50 % recrues")]
    def X(v):
        return x0 + (v + 1) / 2 * (x1 - x0)
    for a, b, col, nom, eff in segs:
        d.rectangle((X(a) + 2, yb, X(b) - 2, yb + 56), fill=col + (255,), outline=(230, 190, 100), width=2)
        cx = (X(a) + X(b)) / 2
        plain_text(d, (cx, yb + 72), nom, 24, fill=(245, 235, 210), style="b", anchor="ma")
        e1, e2 = eff.split(", ")
        plain_text(d, (cx, yb + 106), e1, 21, fill=(215, 205, 180), anchor="ma")
        plain_text(d, (cx, yb + 134), e2, 21, fill=(215, 205, 180), anchor="ma")
    cur = X(0.35)
    d.polygon([(cur - 16, yb - 30), (cur + 16, yb - 30), (cur, yb - 4)], fill=(255, 220, 120), outline=INK)
    plain_text(d, (W / 2, 548), "Les focus, les décisions et les entretiens font pencher la balance.", 30, anchor="ma")
    plain_text(d, (W / 2, 592), "Focuses, decisions and interviews tip the balance one way or the other.", 26, fill=(200, 190, 165), style="i", anchor="ma")
    # énergie cosmique
    panel(im, (60, 670, W - 60, H - 40), 175)
    d = ImageDraw.Draw(im)
    paste_center(im, gold_text("Énergie Cosmique  0 – 100", 52, styled=True), 470, 735)
    d = ImageDraw.Draw(im)
    gx0, gx1, gy = 130, 810, 800
    d.rounded_rectangle((gx0, gy, gx1, gy + 44), 22, fill=(20, 18, 30), outline=(220, 180, 90), width=3)
    fill = np.zeros((40, gx1 - gx0 - 8, 4), np.uint8)
    t = np.linspace(0, 1, fill.shape[1])
    for c, (lo, hi) in enumerate([(120, 255), (70, 220), (10, 90)]):
        fill[..., c] = (lo + (hi - lo) * t)[None, :]
    fill[..., 3] = 255
    fill[:, int(fill.shape[1] * 0.72):, 3] = 0
    m = Image.new("L", (fill.shape[1], 40))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, fill.shape[1] - 1, 39), 20, fill=255)
    fi = Image.fromarray(fill)
    fi.putalpha(Image.fromarray(np.minimum(np.asarray(m), fill[..., 3])))
    im.alpha_composite(fi, (gx0 + 4, gy + 2))
    d = ImageDraw.Draw(im)
    plain_text(d, (470, 870), "Se recharge chaque semaine, plus vite quand le peuple y croit.", 26, anchor="ma")
    plain_text(d, (470, 910), "Recharges every week, faster when the people believe.", 23, fill=(200, 190, 165), style="i", anchor="ma")
    plain_text(d, (470, 960), "Elle paie les Miracles · it pays for Miracles", 26, fill=(240, 200, 110), style="b", anchor="ma")
    miracles = [("Convoquer un vaisseau doré", 20), ("Apparition mariale", 25), ("Miracle industriel", 30),
                ("Soumission cosmique", 40), ("Voyage astral vers Aldébaran", 50), ("Hallucination collective", 60)]
    for i, (n, c) in enumerate(miracles):
        y = 720 + i * 52
        d.regular_polygon((1012, y + 18, 9), 4, fill=(240, 200, 110))
        plain_text(d, (1036, y), n, 30, fill=(240, 232, 210))
        plain_text(d, (1800, y), f"{c} énergie", 28, fill=(240, 200, 110), style="b", anchor="ra")
    finish(im, "galerie_3_balance")

# ------------------------------------------------------------------ 4 : vaisseau
def g_vaisseau():
    W, H = 1920, 1080
    im = painted_bg(os.path.join(PHOTO, "etoiles_aldebaran.jpg"), W, H, dark=0.75, name="bg_vaisseau")
    s = ship(1250)
    paste_center(im, s, 720, 600)
    paste_center(im, gold_text("Le Vaisseau de la Vierge Marie", 80, max_w=1800), W / 2, 90)
    d = ImageDraw.Draw(im)
    plain_text(d, (W / 2, 160), "Ship of the Virgin Mary: a unique 3D unit, made in Blender", 32, fill=(210, 200, 175), style="i", anchor="ma")
    panel(im, (1390, 300, 1860, 960), 185)
    d = ImageDraw.Draw(im)
    plain_text(d, (1625, 330), "Escadre dorée", 40, fill=(240, 200, 110), style="b", anchor="ma")
    plain_text(d, (1625, 380), "Golden Squadron", 26, fill=(190, 180, 160), style="i", anchor="ma")
    stats = [("Vitesse", "900 km/h"), ("Portée", "5 000 km"), ("Attaque", "250"), ("Défense", "120"),
             ("Agilité", "90"), ("Fiabilité", "100 %"), ("Détection", "60")]
    for i, (k, v) in enumerate(stats):
        y = 445 + i * 58
        d.line((1430, y + 46, 1820, y + 46), fill=(110, 80, 30), width=1)
        plain_text(d, (1440, y), k, 32, fill=(232, 224, 200))
        plain_text(d, (1810, y), v, 32, fill=(255, 214, 120), style="b", anchor="ra")
    plain_text(d, (1625, 870), "Débloqué par le focus", 26, anchor="ma")
    plain_text(d, (1625, 905), "« Les Vaisseaux Dorés »", 28, fill=(240, 200, 110), style="i", anchor="ma")
    finish(im, "galerie_4_vaisseau")

# ------------------------------------------------------------------ 5 : la paix dans le monde
def g_paix():
    W, H = 1920, 1080
    im = painted_bg(os.path.join(PHOTO, "etoiles_poussiere.jpg"), W, H, dark=0.5, name="bg_paix")
    earth = Image.open(os.path.join(PHOTO, "gm_elvita.jpg")).convert("RGB")
    e = cover(earth, 900, 900)
    arr = np.asarray(e).astype(np.float32)
    lum = arr.mean(2)
    mask = Image.fromarray(((lum > 18) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))
    ee = e.convert("RGBA")
    ee.putalpha(mask)
    ee = ee.resize((560, 560), Image.LANCZOS)
    big = Image.new("RGBA", (760, 760))
    big.alpha_composite(ee, (100, 100))
    paste_center(im, glow(big, 36, color=(120, 170, 255), strength=1.4), W / 2, 560)
    paste_center(im, ee, W / 2, 560)
    ids = next(b[2] for b in BRANCHES if b[1] == "Conquest")
    import math
    for i, fid in enumerate(ids):
        ang = math.radians(-90 + i * 360 / len(ids))
        x, y = W / 2 + 560 * math.cos(ang), 560 + 400 * math.sin(ang)
        paste_center(im, icon(fid, 170), x, y)
    paste_center(im, gold_text("La Paix dans le Monde", 88, max_w=1800), W / 2, 70)
    d = ImageDraw.Draw(im)
    plain_text(d, (W / 2, 1010), "Une décision « Apporter la paix » contre chaque pays. Puis le cosmos.", 32, anchor="ma")
    plain_text(d, (W / 2, 1050), "A \"Bring peace\" decision against every country. Then the cosmos.", 26, fill=(200, 190, 165), style="i", anchor="ma")
    finish(im, "galerie_5_paix")

# ------------------------------------------------------------------ bandeaux de section (description)
def bandeaux():
    for name, fr, en in [("bandeau_presentation", "PRÉSENTATION", "OVERVIEW"),
                         ("bandeau_mecaniques", "MÉCANIQUES", "MECHANICS"),
                         ("bandeau_focus", "L'ARBRE DE FOCUS", "FOCUS TREE"),
                         ("bandeau_vaisseau", "LE VAISSEAU DORÉ", "THE GOLDEN SHIP"),
                         ("bandeau_credits", "CRÉDITS", "CREDITS")]:
        W, H = 1000, 120
        im = vignette(flag_bg(1000, 634).crop((0, 257, 1000, 377)), 0.3)
        im = darken(im, 0.55)
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, W - 1, H - 1), outline=(210, 160, 60), width=3)
        d.line((14, 12, W - 14, 12), fill=(140, 100, 40), width=1)
        d.line((14, H - 12, W - 14, H - 12), fill=(140, 100, 40), width=1)
        t = gold_text(fr, 52, spacing=4)
        paste_center(im, t, W / 2, 52)
        d = ImageDraw.Draw(im)
        plain_text(d, (W / 2, 86), en, 20, fill=(215, 200, 165), style="i", anchor="ma")
        finish(im, name, jpg=False)

for job in (sys.argv[3:] or ["thumbnail", "g_titre", "g_arbre", "g_balance", "g_vaisseau", "g_paix", "bandeaux"]):
    globals()[job]()
