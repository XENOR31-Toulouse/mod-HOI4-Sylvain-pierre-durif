# Assemble les textures cuites en DDS au format des avions du jeu.
import sys, os
import numpy as np
from PIL import Image
work, mod = sys.argv[1], sys.argv[2]
out = os.path.join(mod, "gfx", "models", "units", "planes")
L = lambda n: np.asarray(Image.open(os.path.join(work, f"bake_{n}.png")).convert("RGB")).astype(np.float32)
albedo, spec, gloss, ao = L("albedo"), L("spec"), L("gloss"), L("ao")
occl = 0.45 + 0.55 * (ao[..., :1] / 255.0)
diff = np.clip(albedo * occl, 0, 255).astype(np.uint8)
h, w = diff.shape[:2]
a255 = np.full((h, w, 1), 255, np.uint8)
Image.fromarray(np.concatenate([diff, a255], 2), "RGBA").save(os.path.join(out, "gm_vaisseau_dore_diffuse.dds"))
z = np.zeros((h, w, 1), np.uint8)
s = np.concatenate([z, spec[..., 1:2].astype(np.uint8), z, gloss[..., :1].astype(np.uint8)], 2)
Image.fromarray(s, "RGBA").save(os.path.join(out, "gm_vaisseau_dore_specular.dds"))
flat = np.concatenate([np.full((h, w, 2), 128, np.uint8), z, np.full((h, w, 1), 128, np.uint8)], 2)
Image.fromarray(flat, "RGBA").save(os.path.join(out, "gm_vaisseau_dore_normal.dds"))
Image.fromarray(diff).save(os.path.join(work, "apercu_diffuse.png"))
print("textures ok", w, h)
