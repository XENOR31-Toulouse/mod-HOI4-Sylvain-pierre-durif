# Outils communs pour modéliser les unités « de Lumière » du Grand Monarque (Blender, par script).
# Conventions du jeu : l'avant est vers -Y, Z vers le haut, le sol (ou la ligne de flottaison) à z = 0.
import bpy, bmesh, math
from mathutils import Matrix, Vector

# Couleurs de rendu (Blender) et valeurs pour la cuisson des textures du jeu : (albédo, spéculaire, brillance)
MATS = {
    "blanc":     dict(color=(0.86, 0.84, 0.78), rough=0.45),
    "or":        dict(color=(1.0, 0.68, 0.20), metal=1.0, rough=0.30),
    "or_sombre": dict(color=(0.55, 0.33, 0.08), metal=1.0, rough=0.38),
    "acier":     dict(color=(0.20, 0.20, 0.22), metal=0.6, rough=0.45),
    "chenille":  dict(color=(0.07, 0.07, 0.07), rough=0.8),
    "verre":     dict(color=(0.15, 0.35, 0.90), metal=0.3, rough=0.10, emit=(0.15, 0.40, 1.0), strength=0.3),
    "bleu":      dict(color=(0.08, 0.16, 0.55), rough=0.5),
    "carene":    dict(color=(0.40, 0.07, 0.05), rough=0.6),
    "pont":      dict(color=(0.58, 0.45, 0.30), rough=0.7),
}
LOOK = {
    "blanc":     ((0.86, 0.84, 0.78), 0.35, 0.40),
    "or":        ((1.00, 0.62, 0.12), 0.80, 0.60),
    "or_sombre": ((0.45, 0.25, 0.05), 0.60, 0.45),
    "acier":     ((0.22, 0.22, 0.24), 0.50, 0.40),
    "chenille":  ((0.08, 0.08, 0.08), 0.15, 0.15),
    "verre":     ((0.20, 0.42, 1.00), 0.95, 0.85),
    "bleu":      ((0.10, 0.18, 0.58), 0.30, 0.30),
    "carene":    ((0.42, 0.08, 0.06), 0.20, 0.25),
    "pont":      ((0.60, 0.46, 0.30), 0.10, 0.15),
}

_mats = {}
def M(name):
    if name not in _mats or _mats[name].name not in bpy.data.materials:
        p = MATS[name]
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*p["color"], 1)
        b.inputs["Metallic"].default_value = p.get("metal", 0.0)
        b.inputs["Roughness"].default_value = p.get("rough", 0.5)
        if "emit" in p:
            b.inputs["Emission Color"].default_value = (*p["emit"], 1)
            b.inputs["Emission Strength"].default_value = p["strength"]
        _mats[name] = m
    return _mats[name]

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()

def _obj(name, bm, mat, T=None, bevel=0.0):
    if T is not None:
        bmesh.ops.transform(bm, matrix=T, verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=1, affect="EDGES", profile=0.5, clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(M(mat))
    return o

def at(loc, rot=None):
    """Matrice : rotation (Matrix 3x3 ou 4x4, ou tuple d'angles en degrés XYZ) puis translation."""
    R = Matrix.Identity(4)
    if rot is not None:
        if isinstance(rot, tuple):
            R = (Matrix.Rotation(math.radians(rot[2]), 4, "Z") @ Matrix.Rotation(math.radians(rot[1]), 4, "Y")
                 @ Matrix.Rotation(math.radians(rot[0]), 4, "X"))
        else:
            R = rot.to_4x4()
    return Matrix.Translation(loc) @ R

def box(name, size, loc, mat, slope_front=0.0, slope_back=0.0, top_scale=1.0, rot=None, bevel=0.0):
    """Pavé centré sur loc. slope_front recule l'arête haute avant (glacis), top_scale rétrécit le dessus."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    sx, sy, sz = size
    for v in bm.verts:
        x, y, z = v.co
        if z > 0:
            x *= top_scale
            y = y * top_scale
            if y < 0: y += slope_front / max(sy, 1e-6)
            if y > 0: y -= slope_back / max(sy, 1e-6)
        v.co = Vector((x * sx, y * sy, z * sz))
    return _obj(name, bm, mat, at(loc, rot), bevel)

def cyl(name, r, depth, loc, mat, axis="Z", r2=None, seg=16, rot=None):
    """Cylindre (ou tronc de cône). Axe Y : r à l'arrière (+Y), r2 à l'avant (-Y). Axe X : r à -X, r2 à +X."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r,
                          radius2=r if r2 is None else r2, depth=depth)
    A = {"Z": Matrix.Identity(4), "Y": Matrix.Rotation(math.radians(90), 4, "X"),
         "X": Matrix.Rotation(math.radians(90), 4, "Y")}[axis]
    bmesh.ops.transform(bm, matrix=A, verts=bm.verts)
    return _obj(name, bm, mat, at(loc, rot))

def sphere(name, r, loc, mat, scale=(1, 1, 1), seg=12):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(6, seg // 2), radius=r)
    for v in bm.verts:
        v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    return _obj(name, bm, mat, at(loc))

def prism(name, pts, thick, mat, T):
    """Polygone 2D (x, y) extrudé sur l'épaisseur thick (axe z local, centré), puis placé par T."""
    bm = bmesh.new()
    top = [bm.verts.new((x, y, thick / 2)) for x, y in pts]
    bot = [bm.verts.new((x, y, -thick / 2)) for x, y in pts]
    bm.faces.new(top); bm.faces.new(list(reversed(bot)))
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    return _obj(name, bm, mat, T)

# Silhouettes (taille ~1, tête vers +x, haut vers +y)
DOVE = [(-0.50, 0.00), (-0.30, 0.07), (-0.08, 0.10), (0.02, 0.42), (0.18, 0.62), (0.16, 0.30), (0.28, 0.13),
        (0.40, 0.17), (0.50, 0.11), (0.43, 0.05), (0.30, 0.00), (0.10, -0.08), (-0.20, -0.10), (-0.46, -0.24), (-0.40, -0.06)]
def star(n=12, r1=0.5, r2=0.28):
    return [((r1 if i % 2 == 0 else r2) * math.cos(math.pi * i / n), (r1 if i % 2 == 0 else r2) * math.sin(math.pi * i / n))
            for i in range(2 * n)]
CROSS = [(-0.08, -0.5), (0.08, -0.5), (0.08, 0.15), (0.32, 0.15), (0.32, 0.29), (0.08, 0.29), (0.08, 0.5),
         (-0.08, 0.5), (-0.08, 0.29), (-0.32, 0.29), (-0.32, 0.15), (-0.08, 0.15)]

# Orientations pour coller un emblème : sur un flanc droit (+X) / gauche (-X), tête vers l'avant (-Y), ou à plat
SIDE_R = Matrix(((0, 0, 1), (-1, 0, 0), (0, 1, 0)))
SIDE_L = Matrix(((0, 0, -1), (-1, 0, 0), (0, 1, 0)))
FLAT = Matrix(((0, 1, 0), (-1, 0, 0), (0, 0, 1)))
FRONT = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))   # face vers -Y

def emblem(name, pts, size, loc, orient, mat="or", thick=0.04):
    S = Matrix.Diagonal((size, size, 1, 1))
    return prism(name, pts, thick, mat, Matrix.Translation(loc) @ orient.to_4x4() @ S)

def loc(name, p):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.2
    e.location = p
    bpy.context.scene.collection.objects.link(e)
    return e

def fit(target_dims, axis=1, extra_locs=None):
    """Mise à l'échelle uniforme pour que la dimension `axis` égale celle du modèle du jeu ; pose au sol."""
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    k = target_dims[axis] / (hi[axis] - lo[axis])
    c = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, 0))
    T = Matrix.Diagonal((k, k, k, 1)) @ Matrix.Translation(-c)
    for o in bpy.context.scene.objects:
        if o.type == "MESH":
            o.data.transform(T @ o.matrix_world); o.matrix_world = Matrix.Identity(4)
        elif o.type == "EMPTY":
            o.location = T @ o.location
    for n, p in (extra_locs or {}).items():
        loc(n, p)
    return k

def render_preview(path, azim=-35, elev=28, size=(900, 600)):
    scene = bpy.context.scene
    meshes = [o for o in scene.objects if o.type == "MESH"]
    pts = [o.matrix_world @ v.co for o in meshes for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    ctr = (lo + hi) / 2; ext = (hi - lo).length
    world = bpy.data.worlds.new("w"); scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]; bg.inputs["Color"].default_value = (0.55, 0.6, 0.7, 1); bg.inputs["Strength"].default_value = 0.6
    for kind, rot, e in (("SUN", (50, 10, 30), 4.0), ("SUN", (70, 0, 200), 1.2)):
        L = bpy.data.objects.new(kind, bpy.data.lights.new(kind, kind)); L.data.energy = e
        L.rotation_euler = tuple(math.radians(a) for a in rot); scene.collection.objects.link(L)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam)
    cam.data.type = "ORTHO"; cam.data.ortho_scale = ext * 1.3
    a, el = math.radians(azim), math.radians(elev)
    d = Vector((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el)))
    cam.location = ctr + d * ext * 3
    cam.rotation_euler = (ctr - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.clip_end = ext * 10
    scene.camera = cam
    scene.render.engine = "CYCLES"; scene.cycles.samples = 24; scene.cycles.device = "CPU"
    scene.render.film_transparent = True
    scene.render.resolution_x, scene.render.resolution_y = size
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    for o in (cam,): bpy.data.objects.remove(o)
    for o in [o for o in scene.objects if o.type == "LIGHT"]: bpy.data.objects.remove(o)
