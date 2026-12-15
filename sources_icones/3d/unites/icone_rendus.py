# Rend chaque unité de profil (avant vers la droite, comme les icônes d'équipement du jeu), fond transparent.
# Usage : blender --background --factory-startup --python icone_rendus.py -- <dossier_travail> <id> [...]
import bpy, math, os, sys
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
WORK, IDS = os.path.abspath(a[0]), a[1:]
for uid in IDS:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, uid + ".blend"))
    sc = bpy.context.scene
    for o in [o for o in sc.objects if o.type in {"CAMERA", "LIGHT", "EMPTY"}]:
        bpy.data.objects.remove(o)
    for o in sc.objects:   # mâts, antennes et fanions : trop hauts pour le format des icônes
        if o.type == "MESH" and o.name.split(".")[0] in ("mat", "mat_hune", "antenne", "fanion", "ilot_mat"):
            o.hide_render = True
    ms = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
    pts = [o.matrix_world @ v.co for o in ms for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (lo + hi) / 2; L = hi.y - lo.y
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.75, 0.78, 0.85, 1); bg.inputs["Strength"].default_value = 0.35
    for rot, e in (((40, 0, -110), 4.0), ((65, 0, 120), 0.8)):
        s = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); s.data.energy = e
        s.rotation_euler = tuple(math.radians(v) for v in rot); sc.collection.objects.link(s)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = L * 1.08; cam.data.clip_end = L * 20
    el, az = math.radians(7 if uid.startswith(("gm_cuirasse", "gm_croiseur")) else 14), math.radians(-90 + 8)    # caméra côté -X : l'avant (-Y) apparaît à droite
    d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    cam.location = ctr + d * L * 4
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam
    sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.device = "CPU"
    sc.render.film_transparent = True
    RW = 1200 if uid.startswith(("gm_cuirasse", "gm_croiseur")) else 640
    sc.render.resolution_x, sc.render.resolution_y = RW, int(RW * 0.62)
    # traits sombres sur les arêtes, comme le dessin des icônes du jeu
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = "ABSOLUTE"; sc.render.line_thickness = 1.0
    ls = bpy.context.view_layer.freestyle_settings.linesets[0]
    ls.select_by_visibility = True; ls.select_crease = True; ls.select_silhouette = True; ls.select_border = True
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("trait")
    ls.linestyle.color = (0.10, 0.09, 0.07); ls.linestyle.thickness = 2.2
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.render.filepath = os.path.join(WORK, f"profil_{uid}.png")
    bpy.ops.render.render(write_still=True)
    print("PROFIL", uid)
