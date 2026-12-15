# Vérification : réimporte le .mesh exporté avec ses textures DDS et en fait un rendu.
import sys, os, math, bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "vendor"))
import io_pdx_mesh  # noqa: E402
from io_pdx_mesh.pdx_blender import blender_import_export as bie  # noqa: E402

mesh, out = sys.argv[sys.argv.index("--") + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bie.import_meshfile(mesh)
scene = bpy.context.scene
for o in scene.objects:
    if o.type == "MESH":
        print("MESH", o.name, len(o.data.vertices), [round(v, 2) for v in o.dimensions], [m.get("shader") for m in o.data.materials])
        for m in o.data.materials:
            for n in m.node_tree.nodes:
                if n.type == "TEX_IMAGE":
                    print("  TEX", os.path.basename(n.image.filepath), n.image.size[:])
    elif o.type == "EMPTY":
        print("LOC", o.name, [round(v, 2) for v in o.location])

world = bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 1.2
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN"))
sun.data.energy = 4; sun.rotation_euler = (math.radians(50), 0, math.radians(30))
scene.collection.objects.link(sun)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam)
cam.data.type = "ORTHO"; cam.data.ortho_scale = 28
cam.location = (40, -30, 25)
cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
scene.camera = cam
scene.render.engine = "CYCLES"; scene.cycles.samples = 32; scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 640, 400
scene.render.filepath = out
bpy.ops.render.render(write_still=True)
print("VERIF TERMINEE")
