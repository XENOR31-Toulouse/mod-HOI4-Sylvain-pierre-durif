# Réimporte chaque .mesh exporté (avec ses DDS) et en fait un rendu de contrôle.
# Usage : blender --background --factory-startup --python verif.py -- <dossier_mod> <dossier_sortie> <id> [...]
import sys, os, bpy
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "vendor"))
import io_pdx_mesh  # noqa
from io_pdx_mesh.pdx_blender import blender_import_export as bie
from lib import render_preview
a = sys.argv[sys.argv.index("--") + 1:]
mod, out, ids = os.path.abspath(a[0]), os.path.abspath(a[1]), a[2:]
for uid in ids:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bie.import_meshfile(os.path.join(mod, "gfx", "models", "units", "gm_lumiere", uid + ".mesh"))
    sc = bpy.context.scene
    ms = [o for o in sc.objects if o.type == "MESH"]
    tex = sorted({os.path.basename(n.image.filepath) + str(tuple(n.image.size)) for o in ms for m in o.data.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image})
    print("VERIF", uid, "sommets", sum(len(o.data.vertices) for o in ms), "points", len([o for o in sc.objects if o.type == "EMPTY"]), tex)
    render_preview(os.path.join(out, f"verif_{uid}.png"), size=(600, 400))
