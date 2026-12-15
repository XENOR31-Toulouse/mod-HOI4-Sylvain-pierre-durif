# Fabrique les DDS du vaisseau doré à partir des rendus Blender.
import sys, os
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
work, mod = sys.argv[1], sys.argv[2]

def fit(src, size):
    im = Image.open(os.path.join(work, src)).convert("RGBA")
    im = im.crop(im.getbbox())
    w, h = size
    r = min(w / im.width, h / im.height) * 0.96
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1, percent=60, threshold=2))
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.alpha_composite(im, ((w - im.width) // 2, (h - im.height) // 2))
    return out

def silhouette(im):
    # deuxième image des pions : version claire, comme le jeu
    g = ImageOps.grayscale(im.convert("RGB"))
    g = ImageEnhance.Brightness(ImageEnhance.Contrast(g).enhance(0.6)).enhance(1.6)
    out = Image.merge("RGBA", (g, g, g, im.getchannel("A")))
    return out

def two_frames(im):
    w, h = im.size
    out = Image.new("RGBA", (w * 2, h), (0, 0, 0, 0))
    out.alpha_composite(im, (0, 0)); out.alpha_composite(silhouette(im), (w, 0))
    return out

def save(im, rel):
    p = os.path.join(mod, rel); os.makedirs(os.path.dirname(p), exist_ok=True)
    im.save(p); print(rel, im.size)

eq = fit("rendu_equipement.png", (146, 54))
save(eq, "gfx/interface/technologies/gm_vaisseau_dore_equipment.dds")
save(two_frames(fit("rendu_pion.png", (76, 42))), "gfx/interface/counters/divisions_large/unit_gm_vaisseau_dore_icon.dds")
save(two_frames(fit("rendu_texticon.png", (30, 12))), "gfx/texticons/gm_vaisseau_dore_icon_small.dds")

planche = Image.new("RGBA", (420, 90), (58, 56, 46, 255))
planche.alpha_composite(eq, (8, 8))
planche.alpha_composite(two_frames(fit("rendu_pion.png", (76, 42))), (170, 14))
planche.alpha_composite(two_frames(fit("rendu_texticon.png", (30, 12))), (340, 30))
planche.resize((840, 180), Image.LANCZOS).save(os.path.join(work, "planche_vaisseau.png"))
