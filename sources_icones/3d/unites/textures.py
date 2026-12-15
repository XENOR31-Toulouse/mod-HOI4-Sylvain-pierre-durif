# Assemble les textures cuites de chaque unité en DDS au format des modèles du jeu (DXT5 avec mipmaps).
# Usage : python textures.py <dossier_travail> <dossier_mod> <id> [<id> ...]
import sys, os, io, struct
import numpy as np
from PIL import Image

def save_dxt5(img, path):
    """DDS DXT5 avec chaîne de mipmaps jusqu'à 4x4 (Pillow n'écrit que le niveau principal)."""
    img = img.convert("RGBA")
    levels, w = [], img.width
    while True:
        lv = img if w == img.width else img.resize((w, w * img.height // img.width), Image.LANCZOS)
        b = io.BytesIO(); lv.save(b, "DDS", pixel_format="DXT5")
        data = b.getvalue()
        if not levels:
            header = bytearray(data[:128])
        levels.append(data[128:])
        if w <= 4 or lv.height <= 4:
            break
        w //= 2
    struct.pack_into("<I", header, 8, struct.unpack_from("<I", header, 8)[0] | 0x20000)       # DDSD_MIPMAPCOUNT
    struct.pack_into("<I", header, 28, len(levels))                                          # nombre de niveaux
    struct.pack_into("<I", header, 108, struct.unpack_from("<I", header, 108)[0] | 0x400008)  # COMPLEX | MIPMAP
    with open(path, "wb") as f:
        f.write(bytes(header)); f.writelines(levels)

if __name__ == "__main__":
    work, mod, ids = sys.argv[1], sys.argv[2], sys.argv[3:]
    out = os.path.join(mod, "gfx", "models", "units", "gm_lumiere")
    for name in ids:
        L = lambda k: np.asarray(Image.open(os.path.join(work, f"bake_{name}_{k}.png")).convert("RGB")).astype(np.float32)
        albedo, spec, gloss, ao = L("albedo"), L("spec"), L("gloss"), L("ao")
        occl = 0.45 + 0.55 * (ao[..., :1] / 255.0)
        diff = np.clip(albedo * occl, 0, 255).astype(np.uint8)
        h, w = diff.shape[:2]
        a255 = np.full((h, w, 1), 255, np.uint8)
        save_dxt5(Image.fromarray(np.concatenate([diff, a255], 2), "RGBA"), os.path.join(out, f"{name}_diffuse.dds"))
        z = np.zeros((h, w, 1), np.uint8)
        s = np.concatenate([z, spec[..., 1:2].astype(np.uint8), z, gloss[..., :1].astype(np.uint8)], 2)
        save_dxt5(Image.fromarray(s, "RGBA"), os.path.join(out, f"{name}_specular.dds"))
        n = 64   # normale plate : petite texture suffit
        flat = np.zeros((n, n, 4), np.uint8); flat[..., 0] = 128; flat[..., 1] = 128; flat[..., 3] = 128
        save_dxt5(Image.fromarray(flat, "RGBA"), os.path.join(out, f"{name}_normal.dds"))
        print("textures", name, w, h)
