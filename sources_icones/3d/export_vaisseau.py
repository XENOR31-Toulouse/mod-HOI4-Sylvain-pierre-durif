# Prépare le vaisseau doré pour HOI4 (fusion, échelle, UV, textures cuites) et exporte le .mesh.
# Usage : blender --background --factory-startup --python export_vaisseau.py -- <dossier_travail> <dossier_mod>
import bpy, math, os, sys
from mathutils import Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
WORK, MOD = sys.argv[sys.argv.index("--") + 1:][:2]
sys.path.insert(0, os.path.join(HERE, "vendor"))
import io_pdx_mesh  # noqa: E402  (copie patchée, voir vendor/LISEZMOI.txt)
from io_pdx_mesh.pdx_blender import blender_import_export as bie  # noqa: E402

NAME = "gm_vaisseau_dore"
TEX = 512
bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, "vaisseau_dore.blend"))
scene = bpy.context.scene

# Valeurs par matériau : couleur (albédo), puis spéculaire (vert) et brillance (alpha) comme les textures du jeu
LOOK = {
    "or":         ((1.00, 0.60, 0.10), 0.80, 0.60),
    "or_sombre":  ((0.42, 0.22, 0.03), 0.60, 0.45),
    "coupole":    ((0.22, 0.48, 1.00), 0.95, 0.85),
    "feux":       ((1.00, 0.96, 0.78), 0.20, 0.20),
    "etoiles":    ((1.00, 0.75, 0.15), 0.85, 0.65),
}

# ---------------------------------------------------------------- nettoyage et fusion
for o in list(scene.objects):
    if o.type in {"CAMERA", "LIGHT"}:
        bpy.data.objects.remove(o)

meshes = [o for o in scene.objects if o.type == "MESH"]
for o in meshes:
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)
    # allègement : le jeu affiche des dizaines d'avions à la fois
    if len(o.data.vertices) > 600:
        dec = o.modifiers.new("allegement", "DECIMATE")
        dec.ratio = 600 / len(o.data.vertices)
        bpy.ops.object.modifier_apply(modifier=dec.name)

bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
ship = meshes[0]
bpy.context.view_layer.objects.active = ship
bpy.ops.object.join()
ship.name = ship.data.name = NAME

# Le long axe du vaisseau dans l'axe de vol (Y), à la taille d'un avion du jeu (le mothership fait ~22 unités)
XFORM = Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Scale(6.5, 4)
ship.matrix_world = XFORM @ ship.matrix_world
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for e in [o for o in scene.objects if o.type == "EMPTY"]:
    e.matrix_world = XFORM @ e.matrix_world
    e.scale = (1, 1, 1)

# ---------------------------------------------------------------- UV
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.quads_convert_to_tris(quad_method="BEAUTY", ngon_method="BEAUTY")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- cuisson
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 64
scene.render.bake.margin = 6

def new_image(name, data):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return img

originals = [slot.material for slot in ship.material_slots]

def bake_pass(img, color_of, kind="EMIT"):
    """Remplace chaque matériau par une émission de la couleur voulue et cuit dans img."""
    temp = []
    for i, orig in enumerate(originals):
        m = bpy.data.materials.new(f"bake_{i}")
        m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color_of(orig.name.split(".")[0]), 1)
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img
        nt.nodes.active = tn
        ship.material_slots[i].material = m
        temp.append(m)
    bpy.ops.object.bake(type=kind)
    return temp

ship.select_set(True); bpy.context.view_layer.objects.active = ship
albedo = new_image("albedo", False)
bake_pass(albedo, lambda n: LOOK[n][0])
spec = new_image("spec", True)
bake_pass(spec, lambda n: (0.0, LOOK[n][1], 0.0))
gloss = new_image("gloss", True)
bake_pass(gloss, lambda n: (LOOK[n][2],) * 3)
ao = new_image("ao", True)
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
scene.cycles.samples = 128
bake_pass(ao, lambda n: (1, 1, 1), kind="AO")

for img in (albedo, spec, gloss, ao):
    img.filepath_raw = os.path.join(WORK, f"bake_{img.name}.png")
    img.file_format = "PNG"
    img.save()

# ---------------------------------------------------------------- matériau PDX unique
mat = bpy.data.materials.new("PDXmat_" + NAME)
mat["shader"] = "PdxMeshAdvanced"   # comme les avions du jeu
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes["Principled BSDF"]

def tex_node(filename, data):
    n = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.new(filename, 4, 4)
    img.filepath = os.path.join(MOD, "gfx", "models", "units", "planes", filename)
    img.source = "FILE"
    if data:
        img.colorspace_settings.name = "Non-Color"
    n.image = img
    return n

d = tex_node(f"{NAME}_diffuse.dds", False)
nt.links.new(d.outputs["Color"], bsdf.inputs["Base Color"])
s = tex_node(f"{NAME}_specular.dds", True)
sep = nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(s.outputs["Color"], sep.inputs["Color"])
nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
n = tex_node(f"{NAME}_normal.dds", True)
nmap = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(n.outputs["Color"], nmap.inputs["Color"])
nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

ship.data.materials.clear()
ship.data.materials.append(mat)
for p in ship.data.polygons:
    p.material_index = 0
    p.use_smooth = True

# ---------------------------------------------------------------- export
out_dir = os.path.join(MOD, "gfx", "models", "units", "planes")
os.makedirs(out_dir, exist_ok=True)
bie.export_meshfile(os.path.join(out_dir, NAME + ".mesh"), exp_mesh=True, exp_skel=False, exp_locs=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, "vaisseau_dore_jeu.blend"))
print("DIMENSIONS", [round(v, 2) for v in ship.dimensions], "SOMMETS", len(ship.data.vertices))
print("EXPORT TERMINE")
