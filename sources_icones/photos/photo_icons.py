# Icônes de focus à partir de vraies photos : cadre (couches SVG) + photo peinte dans le médaillon.
# Travail à 752x688 (8 fois la taille du jeu), puis réduction à 94x86 par finish_icons.py.
# Usage : python -I photo_icons.py <dossier_photos_choisies> <dossier_travail> [ids...]
import json, math, os, site, subprocess, sys
sys.path.append(site.getusersitepackages())
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
import make_icons as mi
import importlib; SPEC = importlib.import_module(os.environ.get("GM_CHOIX", "choix")).SPEC

PHOTOS, WORK = sys.argv[1], sys.argv[2]
ONLY = set(sys.argv[3:])
V = r"C:\Program Files\VectorCraft\vectorcraft-cli.exe"
P = r"C:\Program Files\ArtCraft\PhotoCraft\photocraft-cli.exe"
K = 2                      # facteur : toile 376x344 rendue en 752x688
CW, CH = 376 * K, 344 * K
for d in ("couches", "peint", "compo", "final"):
    os.makedirs(os.path.join(WORK, d), exist_ok=True)

# ---------------------------------------------------------------- cadres découpés en couches
MASKS = {
    "ring":   ("circle", 110),
    "laurel": ("circle", 94),
    "sun":    ("circle", 104),
    "shield": ("path", mi.SHIELD_IN),
}

def layers(spec):
    kind, inner = spec["frame"], spec.get("inner", "inner")
    back_w = {"swords": mi.back_swords(), "rifles": mi.back_rifles()}.get(spec.get("back"), "")
    back = {"ring": lambda: mi.frame_ring(inner),
            "laurel": lambda: mi.frame_laurel(inner, None, back_w),
            "sun": lambda: mi.frame_sun(inner),
            "shield": lambda: mi.frame_shield(inner)}[kind]()
    shape, val = MASKS[kind]
    if shape == "circle":
        m = f'<circle cx="188" cy="172" r="{val}" fill="#ffffff"/>'
        edge = (f'<circle cx="188" cy="172" r="{val - 1.5}" fill="none" stroke="#000000" stroke-width="10" opacity="0.35"/>'
                f'<circle cx="188" cy="172" r="{val}" fill="none" stroke="{mi.INK}" stroke-width="3.5"/>')
    else:
        m = f'<path d="{val}" fill="#ffffff"/>'
        edge = (f'<path d="{val}" fill="none" stroke="#000000" stroke-width="10" opacity="0.35"/>'
                f'<path d="{val}" fill="none" stroke="{mi.INK}" stroke-width="3.5"/>')
    front = edge + (mi.ribbon(spec["ribbon"]) if spec.get("ribbon") else "") + spec.get("overlay", "")
    return back, m, front

def render_svg(body, path, defs_only=False):
    svgp = path[:-4] + ".svg"
    with open(svgp, "w", encoding="utf-8") as f:
        f.write(mi.svg(body))
    subprocess.run([V, "convert", svgp, path, "--width", str(CW), "--height", str(CH), "--background", "transparent"],
                   check=True, stdout=subprocess.DEVNULL)
    return Image.open(path).convert("RGBA")

# ---------------------------------------------------------------- photo : recadrage, peinture, étalonnage
def photocraft(src, dst, cmds):
    args = [P, "run", src]
    for c, p in cmds:
        args += ["--cmd", c, "--params", json.dumps(p)]
    subprocess.run(args + ["--out", dst], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def prepare_photo(fid, spec, box):
    im = Image.open(os.path.join(PHOTOS, spec["photo"])).convert("RGB")
    if spec.get("flip"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    bw, bh = box[2] - box[0], box[3] - box[1]
    cx, cy, z = spec.get("crop", (0.5, 0.5, 1.0))
    # zone recadrée : même proportion que le médaillon, z = fraction de la plus petite dimension utilisable
    ratio = bw / bh
    h = z * min(im.height, im.width / ratio)
    w = h * ratio
    x0 = min(max(cx * im.width - w / 2, 0), im.width - w)
    y0 = min(max(cy * im.height - h / 2, 0), im.height - h)
    im = im.crop((round(x0), round(y0), round(x0 + w), round(y0 + h))).resize((bw, bh), Image.LANCZOS)
    raw = os.path.join(WORK, "peint", fid + "_brut.png")
    im.save(raw)
    paint = spec.get("paint", 2.0)
    out = os.path.join(WORK, "peint", fid + ".png")
    photocraft(raw, out, [
        ("filter.stylize.oilPaint", {"stylization": paint, "cleanliness": 7, "scale": 1.2, "bristleDetail": 2,
                                      "lighting": False, "angle": -60, "shine": 0}),
        ("image.adjustments.hueSaturation", {"saturation": spec.get("sat", -22)}),
        ("image.adjustments.photoFilter", {"filter": "warming85", "density": spec.get("warm", 28), "preserveLuminosity": True}),
        ("image.adjustments.brightnessContrast", {"brightness": spec.get("bright", 0), "contrast": spec.get("contrast", 18)}),
    ])
    im = Image.open(out).convert("RGB")
    if spec.get("tint"):   # teinte unique (ex. l'Homme Vert en vert, la colombe en or) : sombre -> teinte -> clair
        t = np.array([int(spec["tint"][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
        lum = np.asarray(im.convert("L")).astype(np.float32)[..., None] / 255.0
        dark, light = t * 0.18, np.minimum(t * 0.55 + 140, 255)
        col = np.where(lum < 0.5, dark + (t - dark) * (lum / 0.5), t + (light - t) * ((lum - 0.5) / 0.5))
        im = Image.fromarray(np.clip(col, 0, 255).astype(np.uint8))
    # vignette : bords assombris, comme les médaillons du jeu
    a = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:bh, 0:bw]
    r = np.hypot((xx - bw / 2) / (bw / 2), (yy - bh / 2) / (bh / 2))
    v = np.clip(1.08 - 0.5 * np.clip(r - 0.35, 0, None) ** 1.4, 0.45, 1.0)
    a *= v[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def build(fid, spec):
    back_svg, mask_svg, front_svg = layers(spec)
    back = render_svg(back_svg, os.path.join(WORK, "couches", fid + "_fond.png"))
    mask = render_svg(mask_svg, os.path.join(WORK, "couches", fid + "_masque.png")).getchannel("A")
    front = render_svg(front_svg, os.path.join(WORK, "couches", fid + "_devant.png"))
    box = mask.getbbox()
    photo = prepare_photo(fid, spec, box)
    layer = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    layer.paste(photo, box[:2])
    layer.putalpha(Image.composite(mask, Image.new("L", (CW, CH), 0), mask))
    if spec.get("photo_overlay"):              # image ajoutée par-dessus (ex. rendu Blender détouré)
        ov = Image.open(os.path.join(PHOTOS, spec["photo_overlay"])).convert("RGBA")
        ox, oy, ow = spec["overlay_box"]
        ov = ov.resize((ow * K, round(ov.height * ow * K / ov.width)), Image.LANCZOS)
        tmp = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); tmp.alpha_composite(ov, (ox * K - ov.width // 2, oy * K - ov.height // 2))
        tmp.putalpha(Image.fromarray(np.minimum(np.asarray(tmp.getchannel("A")), np.asarray(mask))))
        layer.alpha_composite(tmp)
    comp = back.copy()
    comp.alpha_composite(layer)
    comp.alpha_composite(front)
    cp = os.path.join(WORK, "compo", fid + ".png")
    comp.save(cp)
    # finition HOI4 (relief, ombre, contour), valeurs doublées par rapport à la toile 376x344
    photocraft(cp, os.path.join(WORK, "final", fid + ".png"), [
        ("filter.noise.addNoise", {"amount": 4, "distribution": "gaussian", "monochromatic": True, "seed": 7}),
        ("filter.gallery.texturizer", {"texture": "canvas", "scaling": 100, "relief": 2, "light": "topLeft"}),
        ("layer.layerStyle.bevelEmboss", {"style": "inner", "technique": "smooth", "depth": 120, "size": 8, "soften": 2, "angle": 120,
                                          "altitude": 38, "highlightOpacity": 55, "shadowOpacity": 55, "useGlobalLight": False}),
        ("layer.layerStyle.stroke", {"size": 8, "position": "outside", "color": "#120c06", "opacity": 100, "add": True}),
        ("layer.layerStyle.dropShadow", {"color": "#000000", "opacity": 70, "angle": 120, "distance": 10, "size": 16,
                                         "useGlobalLight": False, "add": True}),
    ])
    print("ok", fid)

for fid, spec in SPEC.items():
    if ONLY and fid not in ONLY:
        continue
    build(fid, spec)
