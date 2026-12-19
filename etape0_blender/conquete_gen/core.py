# Conquête - outils communs : primitives, matériaux, passes, finitions, export.
import bpy, bmesh, math
from mathutils import Vector, Matrix

TEX = 2.0  # 1 répétition de texture = 2 m (densité de texel constante sur tous les modèles)

# Matériaux partagés par TOUS les modèles (mêmes noms -> réutilisés dans UEFN)
MATS = {
    "Pierre": (0.55, 0.53, 0.50), "Bois": (0.42, 0.28, 0.16), "Platre": (0.88, 0.83, 0.72),
    "Toit": (0.70, 0.22, 0.15), "Roche": (0.50, 0.50, 0.48), "Mousse": (0.30, 0.45, 0.18),
    "Metal": (0.30, 0.30, 0.32), "Sombre": (0.05, 0.04, 0.04), "Banniere": (0.15, 0.30, 0.80),
}
PASSES = {1: "P1_Blocking", 2: "P2_Formes", 3: "P3_Details", 4: "P4_Final"}


def mat(key):
    name = "M_CQ_" + key
    m = bpy.data.materials.get(name)
    if m is None:
        m = bpy.data.materials.new(name)
        try:
            m.use_nodes = True
        except Exception:
            pass
        c = MATS[key]
        m.diffuse_color = (*c, 1)
        bsdf = m.node_tree.nodes.get("Principled BSDF") if m.node_tree else None
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*c, 1)
            bsdf.inputs["Roughness"].default_value = 0.85
    return m


# ---------- primitives (le maillage est cuit à la bonne taille, échelle objet = 1) ----------
def link(c, name, bm, key, role=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(key))
    o = bpy.data.objects.new(name, me)
    o.location, o.rotation_euler = loc, rot
    o["cq_mat"] = key
    if role:
        o["cq_role"] = role
    c.objects.link(o)
    return o


def box(c, name, key, size, loc, rot=(0, 0, 0), role=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    return link(c, name, bm, key, role, loc, rot)


def cyl(c, name, key, r1, r2, h, loc, seg=16, role=None, rot=(0, 0, 0)):
    """Cylindre/cône posé sur loc. seg=4 -> pavé carré de demi-côté r."""
    k = math.sqrt(2) if seg == 4 else 1.0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg,
                          radius1=r1 * k, radius2=r2 * k, depth=h)
    bmesh.ops.translate(bm, vec=(0, 0, h / 2), verts=bm.verts)
    if seg == 4:
        bmesh.ops.rotate(bm, cent=(0, 0, 0), matrix=Matrix.Rotation(math.pi / 4, 3, 'Z'), verts=bm.verts)
    return link(c, name, bm, key, role, loc, rot)


def poly(c, name, key, verts, faces, loc=(0, 0, 0), role=None):
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in verts]
    for f in faces:
        bm.faces.new([vs[i] for i in f])
    return link(c, name, bm, key, role, loc)


def prism(c, name, key, w, d, h, loc, role=None):
    """Volume de toit à deux pans, faîtage le long de X."""
    v = [(-w/2, -d/2, 0), (w/2, -d/2, 0), (w/2, d/2, 0), (-w/2, d/2, 0), (-w/2, 0, h), (w/2, 0, h)]
    return poly(c, name, key, v, [(0, 1, 2, 3), (0, 1, 5, 4), (3, 2, 5, 4), (0, 3, 4), (1, 2, 5)], loc, role)


def rbox(c, name, key, origin, ang, lx, ly, lz, sx, sy, sz, rx=0.0):
    """Boîte dans un repère tourné de 'ang' autour de Z (x local = vers l'extérieur)."""
    p = Vector(origin) + Matrix.Rotation(ang, 3, 'Z') @ Vector((lx, ly, lz))
    return box(c, name, key, (sx, sy, sz), p, (0, rx, ang) if rx else (0, 0, ang))


def perim(r, n, square, off=0.0):
    """n points (position, angle vers l'extérieur) sur un cercle ou un carré de demi-côté r."""
    out = []
    for i in range(n):
        t = ((i + off) / n) % 1.0
        if not square:
            a = 2 * math.pi * t
            out.append((Vector((r * math.cos(a), r * math.sin(a), 0)), a))
        else:
            s, f = int(t * 4) % 4, t * 4 - int(t * 4)
            u = -r + 2 * r * f
            out.append(([Vector((r, u, 0)), Vector((-u, r, 0)), Vector((-r, -u, 0)), Vector((u, -r, 0))][s],
                        s * math.pi / 2))
    return out


# ---------- lecture des passes précédentes (respecte les retouches à la main) ----------
def bounds(o):
    pts = [o.matrix_world @ Vector(b) for b in o.bound_box]
    return (Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))),
            Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts))))


def objs(c, role):
    return [o for o in c.objects if o.get("cq_role") == role] if c else []


def bnd(c, role):
    l = objs(c, role)
    return bounds(l[0]) if l else None


# ---------- collections de passes ----------
def root_coll(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def pass_coll(root, n, create=True):
    name = f"{root.name}.{PASSES[n]}"
    c = bpy.data.collections.get(name)
    if c is None and create:
        c = bpy.data.collections.new(name)
        root.children.link(c)
    return c


def remove_coll(c):
    for o in list(c.objects):
        me = o.data
        bpy.data.objects.remove(o)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.collections.remove(c)


def clear_from(root, n):
    for k in range(n, 5):
        c = pass_coll(root, k, False)
        if c:
            remove_coll(c)
    p2 = pass_coll(root, 2, False)
    if p2 and n <= 3:
        for o in p2.objects:
            o.hide_viewport = False


def show(root, n):
    vis = {1: (1,), 2: (2,), 3: (2, 3), 4: (4,)}[n]
    for k in range(1, 5):
        c = pass_coll(root, k, False)
        if c:
            c.hide_viewport = k not in vis


def done_passes(root):
    return [k for k in range(1, 5) if pass_coll(root, k, False)]


# ---------- passe 4 : finitions ----------
def finish(S, root, p1, srcs, out, bevel=True, lods=True):
    name = root.name
    tint = {"Platre": S.col_mur, "Pierre": S.col_mur, "Toit": S.col_toit, "Bois": S.col_accent,
            "Roche": S.col_mur, "Banniere": S.col_toit}
    replaced = {o.get("cq_remplace") for c in srcs for o in c.objects if o.get("cq_remplace")}
    mats, bm, tmp = [], bmesh.new(), bpy.data.meshes.new("cq_tmp")
    for c in srcs:
        for o in c.objects:
            if o.type != 'MESH' or o.name in replaced:
                continue
            t = bmesh.new()
            t.from_mesh(o.data)
            t.transform(o.matrix_world)
            dims = o.dimensions
            if bevel and min(dims) > 0.3:  # chanfrein seulement sur les grosses pièces (budget polygones)
                edges = [e for e in t.edges if e.is_manifold and e.calc_face_angle(0) > math.radians(30)]
                if edges:
                    bmesh.ops.bevel(t, geom=edges, offset=min(0.04, min(dims) * 0.08), offset_type='OFFSET',
                                    segments=1, profile=0.5, affect='EDGES', clamp_overlap=True)
            col = t.loops.layers.color.new("Col")
            rgb = tint.get(o.get("cq_mat"), (1, 1, 1))
            m = o.data.materials[0] if o.data.materials else mat("Pierre")
            if m not in mats:
                mats.append(m)
            mi = mats.index(m)
            for f in t.faces:
                f.material_index = mi
                for l in f.loops:
                    l[col] = (*rgb, 1)
            t.to_mesh(tmp)
            t.free()
            bm.from_mesh(tmp)  # ajoute à la suite
    bpy.data.meshes.remove(tmp)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001)
    uv = bm.loops.layers.uv.verify()  # UV projetées en boîte, espace monde -> textures tuilables partagées
    for f in bm.faces:
        f.smooth = False
        n = f.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for l in f.loops:
            co = l.vert.co
            u, v = ((co.y * (1 if n.x > 0 else -1), co.z), (co.x * (-1 if n.y > 0 else 1), co.z), (co.x, co.y))[ax]
            l[uv].uv = (u / TEX, v / TEX)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    tris = sum(len(f.verts) - 2 for f in bm.faces)
    bm.free()
    for m in mats:
        me.materials.append(m)
    sm = bpy.data.objects.new(name, me)
    sm["cq_tris"] = tris
    out.objects.link(sm)
    # collisions simples : enveloppes convexes des volumes du blocking
    for i, o in enumerate(o for o in p1.objects if o.type == 'MESH'):
        b = bmesh.new()
        for v in o.data.vertices:
            b.verts.new(o.matrix_world @ v.co)
        r = bmesh.ops.convex_hull(b, input=b.verts[:])
        junk = [g for g in r["geom_interior"] + r["geom_unused"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.delete(b, geom=junk, context='VERTS')
        cm = bpy.data.meshes.new(f"UCX_{name}_{i:02d}")
        b.to_mesh(cm)
        b.free()
        co = bpy.data.objects.new(cm.name, cm)
        co.display_type = 'WIRE'
        out.objects.link(co)
    if lods:
        dg = bpy.context.evaluated_depsgraph_get()
        for k, ratio in ((1, 0.5), (2, 0.2)):
            md = sm.modifiers.new("dec", 'DECIMATE')
            md.ratio = ratio
            dg.update()
            lm = bpy.data.meshes.new_from_object(sm.evaluated_get(dg))
            sm.modifiers.remove(md)
            lm.name = f"{name}_LOD{k}"
            lo = bpy.data.objects.new(lm.name, lm)
            lo.location.x = (k * 1.6) * max(sm.dimensions.x, 3)  # rangés à côté pour comparer
            lo["cq_lod"] = k
            out.objects.link(lo)
    return sm


def export(root, folder, lods=True):
    import os
    c = pass_coll(root, 4, False)
    os.makedirs(folder, exist_ok=True)
    c.hide_viewport = False
    vl = bpy.context.view_layer
    groups = [[o for o in c.objects if not o.get("cq_lod")]]
    if lods:
        groups += [[o] for o in c.objects if o.get("cq_lod")]
    files = []
    for g in groups:
        for o in vl.objects:
            o.select_set(False)
        for o in g:
            o.select_set(True)
        loc = [tuple(o.location) for o in g]
        for o in g:
            o.location = (0, 0, 0) if o.get("cq_lod") else o.location
        fn = os.path.join(folder, (g[0].name if g[0].get("cq_lod") else root.name) + ".fbx")
        bpy.ops.export_scene.fbx(filepath=fn, use_selection=True, object_types={'MESH'},
                                 apply_scale_options='FBX_SCALE_UNITS', mesh_smooth_type='FACE',
                                 add_leaf_bones=False, bake_anim=False, colors_type='SRGB',
                                 use_mesh_modifiers=True)
        for o, l in zip(g, loc):
            o.location = l
        files.append(fn)
    return files
