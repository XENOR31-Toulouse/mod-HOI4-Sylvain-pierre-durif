# Inspecte les modèles du jeu de base : dimensions, matériaux, textures, points d'attache.
import sys, os, bpy
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "vendor"))
import io_pdx_mesh
from io_pdx_mesh.pdx_blender import blender_import_export as bie
V = r"D:/jeux/steamapps/common/Hearts of Iron IV/gfx/models/units/"
for rel in ["tanks/FRA_tank_light.mesh", "tanks/FRA_tank_medium.mesh", "tanks/FRA_tank_heavy.mesh",
            "planes/FRA_plane_light.mesh", "planes/FRA_plane_medium.mesh", "planes/FRA_plane_heavy.mesh",
            "ships/richelieu_battleship.mesh", "ships/algerie_heavy_cruiser.mesh", "ships/generic_carrier.mesh",
            "../buildings/artillery.mesh"]:
    p = V + rel
    if not os.path.exists(p):
        print("##### ABSENT", rel); continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        bie.import_meshfile(p)
    except Exception as e:
        print("##### ERREUR", rel, e); continue
    print("#####", rel)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            mats = [(m.name, m.get("shader")) for m in o.data.materials]
            tex = sorted({os.path.basename(n.image.filepath) for m in o.data.materials for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image})
            print("  MESH", o.name, len(o.data.vertices), "dim", [round(v, 2) for v in o.dimensions], "bbox_z", round(min((o.matrix_world @ v.co).z for v in o.data.vertices), 2), mats, tex, "parent", o.parent.type if o.parent else None)
        elif o.type == "EMPTY":
            print("  LOC", o.name, [round(v, 2) for v in o.matrix_world.translation], "parent", o.parent.name if o.parent else "")
        elif o.type == "ARMATURE":
            print("  SKEL", o.name, len(o.data.bones), [b.name for b in o.data.bones][:12])
