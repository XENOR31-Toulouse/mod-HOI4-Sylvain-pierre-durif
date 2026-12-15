# Prépare une unité pour HOI4 (fusion, UV, textures cuites, matériau PDX) et exporte son .mesh.
# Usage : blender --background --factory-startup --python exporte.py -- <dossier_travail> <dossier_mod> <id>
import bpy, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "vendor"))
from lib import LOOK  # noqa: E402
import io_pdx_mesh  # noqa: E402,F401
from io_pdx_mesh.pdx_blender import blender_import_export as bie  # noqa: E402

WORK, MOD, NAME = [os.path.abspath(a) if i < 2 else a for i, a in enumerate(sys.argv[sys.argv.index("--") + 1:][:3])]
TEX = 512
REL = "gfx/models/units/gm_lumiere"
OUT = os.path.join(MOD, *REL.split("/"))
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(WORK, NAME + ".blend"))
scene = bpy.context.scene
for o in list(scene.objects):
    if o.type in {"CAMERA", "LIGHT"}:
        bpy.data.objects.remove(o)

# arêtes vives conservées (pièces mécaniques), puis tout en lissé
meshes = [o for o in scene.objects if o.type == "MESH"]
for o in meshes:
    bpy.context.view_layer.objects.active = o
    es = o.modifiers.new("aretes", "EDGE_SPLIT"); es.split_angle = math.radians(35)
    bpy.ops.object.modifier_apply(modifier=es.name)
    for p in o.data.polygons:
        p.use_smooth = True
bpy.ops.object.select_all(action="DESELECT")
for o in meshes:
    o.select_set(True)
unit = meshes[0]
bpy.context.view_layer.objects.active = unit
bpy.ops.object.join()
unit.name = unit.data.name = NAME

bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.mesh.quads_convert_to_tris(quad_method="BEAUTY", ngon_method="BEAUTY")
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.01)
bpy.ops.object.mode_set(mode="OBJECT")

# ---------------------------------------------------------------- cuisson
scene.render.engine = "CYCLES"; scene.cycles.device = "CPU"; scene.cycles.samples = 32
scene.render.bake.margin = 6
if scene.world is None:
    scene.world = bpy.data.worlds.new("w")
scene.world.use_nodes = True

def new_image(name, data):
    img = bpy.data.images.new(name, TEX, TEX, alpha=False, float_buffer=False)
    img.colorspace_settings.name = "Non-Color" if data else "sRGB"
    return img

originals = [slot.material for slot in unit.material_slots]
def bake_pass(img, color_of, kind="EMIT"):
    for i, orig in enumerate(originals):
        m = bpy.data.materials.new(f"bake_{i}"); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*color_of(orig.name.split(".")[0]), 1)
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        tn = nt.nodes.new("ShaderNodeTexImage"); tn.image = img; nt.nodes.active = tn
        unit.material_slots[i].material = m
    bpy.ops.object.bake(type=kind)

unit.select_set(True); bpy.context.view_layer.objects.active = unit
imgs = {}
imgs["albedo"] = new_image("albedo", False); bake_pass(imgs["albedo"], lambda n: LOOK[n][0])
imgs["spec"] = new_image("spec", True); bake_pass(imgs["spec"], lambda n: (0.0, LOOK[n][1], 0.0))
imgs["gloss"] = new_image("gloss", True); bake_pass(imgs["gloss"], lambda n: (LOOK[n][2],) * 3)
imgs["ao"] = new_image("ao", True)
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
scene.cycles.samples = 96
bake_pass(imgs["ao"], lambda n: (1, 1, 1), kind="AO")
for k, img in imgs.items():
    img.filepath_raw = os.path.join(WORK, f"bake_{NAME}_{k}.png"); img.file_format = "PNG"; img.save()

# ---------------------------------------------------------------- matériau PDX unique
mat = bpy.data.materials.new("PDXmat_" + NAME)
mat["shader"] = "PdxMeshAdvanced"
mat.use_nodes = True
nt = mat.node_tree; bsdf = nt.nodes["Principled BSDF"]
def tex_node(filename, data):
    n = nt.nodes.new("ShaderNodeTexImage")
    img = bpy.data.images.new(filename, 4, 4)
    img.filepath = os.path.join(OUT, filename); img.source = "FILE"
    if data: img.colorspace_settings.name = "Non-Color"
    n.image = img
    return n
d = tex_node(f"{NAME}_diffuse.dds", False); nt.links.new(d.outputs["Color"], bsdf.inputs["Base Color"])
s = tex_node(f"{NAME}_specular.dds", True); sep = nt.nodes.new("ShaderNodeSeparateColor")
nt.links.new(s.outputs["Color"], sep.inputs["Color"]); nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
n = tex_node(f"{NAME}_normal.dds", True); nmap = nt.nodes.new("ShaderNodeNormalMap")
nt.links.new(n.outputs["Color"], nmap.inputs["Color"]); nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
unit.data.materials.clear(); unit.data.materials.append(mat)
for p in unit.data.polygons:
    p.material_index = 0

bie.export_meshfile(os.path.join(OUT, NAME + ".mesh"), exp_mesh=True, exp_skel=False, exp_locs=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(WORK, NAME + "_jeu.blend"))
print("EXPORT", NAME, "dim", [round(v, 2) for v in unit.dimensions], "sommets", len(unit.data.vertices),
      "points", sorted(o.name for o in scene.objects if o.type == "EMPTY"))
