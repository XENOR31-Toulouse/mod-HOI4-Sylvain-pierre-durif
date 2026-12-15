# Vaisseau doré de la Vierge Marie — construit et rendu par script.
# Usage : blender --background --factory-startup --python vaisseau_dore.py -- <dossier_sortie>
import bpy, bmesh, math, sys, os
from mathutils import Vector

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else os.path.dirname(__file__)
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- matériaux
def mat(name, color, metal=0.0, rough=0.5, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metal
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = strength
    return m

GOLD = mat("or", (1.0, 0.70, 0.22), metal=1.0, rough=0.32)
GOLD_DARK = mat("or_sombre", (0.55, 0.32, 0.08), metal=1.0, rough=0.35)
GLASS = mat("coupole", (0.15, 0.4, 0.95), metal=0.3, rough=0.08, emit=(0.2, 0.5, 1.0), strength=0.35)
LIGHT = mat("feux", (1.0, 0.95, 0.8), emit=(1.0, 0.85, 0.5), strength=4.0)
STAR = mat("etoiles", (1.0, 0.78, 0.25), metal=1.0, rough=0.25, emit=(1.0, 0.7, 0.2), strength=0.6)

def assign(obj, m):
    obj.data.materials.clear()
    obj.data.materials.append(m)

def smooth(obj, levels=2):
    for p in obj.data.polygons:
        p.use_smooth = True
    if levels:
        mod = obj.modifiers.new("subsurf", "SUBSURF")
        mod.levels = levels
        mod.render_levels = levels

parts = []

# ---------------------------------------------------------------- coque en lentille, allongée (300 m !)
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.0)
hull = bpy.context.object; hull.name = "coque"
hull.scale = (1.7, 1.0, 0.25)
assign(hull, GOLD); smooth(hull, 1); parts.append(hull)

# rainures concentriques sur le dessus de la coque
for k, (rr, zz) in enumerate([(0.82, 0.16), (0.62, 0.205)]):
    bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=0.018, major_segments=64, minor_segments=8, location=(0, 0, zz))
    gr = bpy.context.object; gr.name = f"rainure_{k}"
    gr.scale = (1.7, 1.0, 1.0)
    assign(gr, GOLD_DARK); parts.append(gr)

# anneau du bord
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.045, major_segments=64, minor_segments=12)
rim = bpy.context.object; rim.name = "bord"
rim.scale = (1.7, 1.0, 1.0)
assign(rim, GOLD_DARK); smooth(rim, 1); parts.append(rim)

# second étage, plus petit
bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=1.0, location=(0, 0, 0.12))
deck = bpy.context.object; deck.name = "etage"
deck.scale = (1.05, 0.62, 0.16)
assign(deck, GOLD); smooth(deck, 1); parts.append(deck)

# renflement inférieur (réacteur)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1.0, location=(0, 0, -0.12))
belly = bpy.context.object; belly.name = "ventre"
belly.scale = (0.55, 0.42, 0.18)
assign(belly, GOLD_DARK); smooth(belly, 1); parts.append(belly)

bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.22, depth=0.06, location=(0, 0, -0.27))
core = bpy.context.object; core.name = "reacteur"
assign(core, LIGHT); parts.append(core)

# coupole de verre bleu
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.36, location=(0, 0, 0.24))
dome = bpy.context.object; dome.name = "coupole"
dome.scale = (1.0, 1.0, 0.8)
assign(dome, GLASS); smooth(dome, 1); parts.append(dome)

# feux du pourtour
for i in range(18):
    a = 2 * math.pi * i / 18
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=6, radius=0.05,
                                         location=(1.7 * 1.02 * math.cos(a), 1.02 * math.sin(a), 0.0))
    l = bpy.context.object; l.name = f"feu_{i}"
    assign(l, LIGHT); parts.append(l)

# ---------------------------------------------------------------- couronne de douze étoiles (Apocalypse 12)
def star_mesh(name, r_out=0.09, r_in=0.04, depth=0.025):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    top, bot = [], []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        r = r_out if k % 2 == 0 else r_in
        top.append(bm.verts.new((r * math.cos(a), depth, r * math.sin(a))))
        bot.append(bm.verts.new((r * math.cos(a), -depth, r * math.sin(a))))
    ct = bm.verts.new((0, depth * 1.8, 0)); cb = bm.verts.new((0, -depth * 1.8, 0))
    for k in range(10):
        n = (k + 1) % 10
        bm.faces.new((ct, top[k], top[n]))
        bm.faces.new((cb, bot[n], bot[k]))
        bm.faces.new((top[k], bot[k], bot[n], top[n]))
    bm.normal_update(); bm.to_mesh(me); bm.free()
    return me

CROWN_Z, CROWN_R = 0.66, 0.46
for i in range(12):
    a = 2 * math.pi * i / 12
    ob = bpy.data.objects.new(f"etoile_{i}", star_mesh(f"etoile_{i}"))
    scene.collection.objects.link(ob)
    ob.location = (CROWN_R * math.cos(a), CROWN_R * math.sin(a), CROWN_Z)
    ob.rotation_euler = (0, 0, a + math.pi / 2)
    assign(ob, STAR); parts.append(ob)

bpy.ops.mesh.primitive_torus_add(major_radius=CROWN_R, minor_radius=0.012, major_segments=64, minor_segments=8,
                                 location=(0, 0, CROWN_Z))
halo = bpy.context.object; halo.name = "aureole"
assign(halo, STAR); parts.append(halo)

# ---------------------------------------------------------------- points d'attache pour le jeu (tirs, explosions)
for name, loc in [("gun1", (1.6, 0.35, 0.0)), ("gun2", (1.6, -0.35, 0.0)), ("engine1", (0, 0, -0.27)),
                  ("bomb", (0, 0, -0.3))]:
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.1
    e.location = loc
    scene.collection.objects.link(e)

# ---------------------------------------------------------------- lumière et rendu
world = bpy.data.worlds.new("monde"); scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.25, 0.22, 0.18, 1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.8

def light(kind, loc, energy, size=None, color=(1, 1, 1)):
    d = bpy.data.lights.new(kind, kind)
    d.energy = energy; d.color = color
    if size is not None:
        d.size = size
    o = bpy.data.objects.new(kind, d)
    o.location = loc
    scene.collection.objects.link(o)
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

light("AREA", (3, -4, 5), 900, size=4)
light("AREA", (-5, 3, 2), 300, size=6, color=(0.7, 0.8, 1.0))
light("AREA", (0, 5, -3), 150, size=5, color=(1.0, 0.8, 0.6))

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 96
scene.cycles.use_denoising = True
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Punchy"

cam_data = bpy.data.cameras.new("camera"); cam_data.type = "ORTHO"
cam = bpy.data.objects.new("camera", cam_data); scene.collection.objects.link(cam)
scene.camera = cam

def shoot(name, w, h, azimuth, elevation, ortho):
    r = 10
    az, el = math.radians(azimuth), math.radians(elevation)
    cam.location = (r * math.cos(el) * math.cos(az), r * math.cos(el) * math.sin(az), r * math.sin(el) + 0.2)
    cam.rotation_euler = (Vector((0, 0, 0.2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam_data.ortho_scale = ortho
    scene.render.resolution_x, scene.render.resolution_y = w, h
    scene.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)

# icône d'équipement (146x54, rendue x4) et pion d'escadrille (76x42, x4)
shoot("rendu_equipement", 584, 216, -70, 14, 4.15)
shoot("rendu_pion", 304, 168, -60, 22, 4.0)
shoot("rendu_texticon", 240, 96, -80, 10, 4.0)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "vaisseau_dore.blend"))
print("RENDU TERMINE")
