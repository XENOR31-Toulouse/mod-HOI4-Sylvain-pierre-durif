# Test : importer le mothership vanilla pour voir matériaux, textures et points d'attache.
import sys, os, bpy
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "vendor"))
import io_pdx_mesh
from io_pdx_mesh.pdx_blender import blender_import_export as bie
bpy.ops.wm.read_factory_settings(use_empty=True)
bie.import_meshfile(r"D:/jeux/steamapps/common/Hearts of Iron IV/gfx/models/units/planes/mothership.mesh")
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        print("MESH", o.name, len(o.data.vertices), [round(v, 2) for v in o.dimensions], [ (m.name, m.get("shader")) for m in o.data.materials])
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE": print("   TEX", n.image.filepath if n.image else None)
    else:
        print(o.type, o.name, [round(v, 2) for v in o.location], o.parent.name if o.parent else "")
