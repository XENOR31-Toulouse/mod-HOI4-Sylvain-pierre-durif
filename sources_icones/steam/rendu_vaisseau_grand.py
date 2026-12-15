# Rendu grand format du vaisseau pour la page Steam (ouvre la scène faite par 3d/vaisseau_dore.py).
import bpy, math, os, sys
from mathutils import Vector
out = sys.argv[sys.argv.index("--") + 1]
scene = bpy.context.scene
cam = scene.camera
scene.cycles.samples = 160
for name, w, h, az, el, ortho in [("vaisseau_grand", 1800, 800, -58, 24, 4.4), ("vaisseau_carre", 1000, 1000, -50, 30, 4.6)]:
    a, e = math.radians(az), math.radians(el)
    cam.location = (10 * math.cos(e) * math.cos(a), 10 * math.cos(e) * math.sin(a), 10 * math.sin(e) + 0.2)
    cam.rotation_euler = (Vector((0, 0, 0.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = ortho
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
print("RENDU TERMINE")
