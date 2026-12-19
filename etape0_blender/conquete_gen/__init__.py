bl_info = {
    "name": "Conquête - Générateur de modèles UEFN",
    "author": "Conquête",
    "version": (0, 1, 0),
    "blender": (4, 2, 0),
    "location": "Vue 3D > barre latérale (N) > Conquête",
    "description": "Génère maisons, tours, rochers... en 4 passes, prêts pour UEFN (FBX, LOD, collisions)",
    "category": "Add Mesh",
}

import os, random
import bpy
from bpy.props import (StringProperty, EnumProperty, IntProperty, FloatProperty, BoolProperty,
                       FloatVectorProperty, PointerProperty)
from types import SimpleNamespace
from . import core, gens, spec

TYPES = [("maison", "Maison", ""), ("tour", "Tour", ""), ("rocher", "Rocher", "")]
CHAMPS = {
    "maison": ("style", "largeur", "profondeur", "etages", "h_etage", "pente", "debord", "cheminee"),
    "tour": ("forme", "rayon", "tour_hauteur", "toit"),
    "rocher": ("forme_roche", "roc_taille", "roc_hauteur", "amas", "mousse"),
}


def col(name, c):
    return FloatVectorProperty(name=name, subtype='COLOR', size=3, min=0, max=1, default=c)


class CQ_Props(bpy.types.PropertyGroup):
    ref_texte: StringProperty(name="Texte", description="Ex : maison colombage 2 étages toit rouge, ou JSON")
    ref_image: StringProperty(name="Image", subtype='FILE_PATH')
    type: EnumProperty(name="Type", items=TYPES)
    nom: StringProperty(name="Nom", description="Vide = automatique (SM_Type_Style_A)")
    seed: IntProperty(name="Graine", default=0, min=0)
    detail: IntProperty(name="Niveau de détail", default=2, min=1, max=3)
    style: EnumProperty(name="Style", items=[("colombage", "Colombage", ""), ("bois", "Bois", ""), ("pierre", "Pierre", "")])
    largeur: FloatProperty(name="Largeur", default=7.68, min=2, unit='LENGTH')
    profondeur: FloatProperty(name="Profondeur", default=5.12, min=2, unit='LENGTH')
    etages: IntProperty(name="Étages", default=2, min=1, max=4)
    h_etage: FloatProperty(name="Hauteur d'étage", default=3.2, min=2.4, unit='LENGTH')
    pente: FloatProperty(name="Pente du toit (°)", default=42, min=20, max=65)
    debord: FloatProperty(name="Débord du toit", default=0.5, min=0.1, max=1.5, unit='LENGTH')
    cheminee: BoolProperty(name="Cheminée", default=True)
    forme: EnumProperty(name="Forme", items=[("ronde", "Ronde", ""), ("carree", "Carrée", "")])
    rayon: FloatProperty(name="Rayon", default=3.0, min=1, unit='LENGTH')
    tour_hauteur: FloatProperty(name="Hauteur", default=14.0, min=5, unit='LENGTH')
    toit: EnumProperty(name="Sommet", items=[("conique", "Toit conique", ""), ("creneaux", "Créneaux", "")])
    forme_roche: EnumProperty(name="Forme", items=[("bloc", "Bloc", ""), ("pointu", "Pointu", ""), ("plat", "Plat", "")])
    roc_taille: FloatProperty(name="Taille", default=3.0, min=0.3, unit='LENGTH')
    roc_hauteur: FloatProperty(name="Hauteur", default=2.2, min=0.2, unit='LENGTH')
    amas: IntProperty(name="Nombre de blocs", default=1, min=1, max=4)
    mousse: BoolProperty(name="Mousse", default=True)
    col_mur: col("Teinte murs / roche", (1, 1, 1))
    col_toit: col("Teinte toit / bannière", (1, 1, 1))
    col_accent: col("Teinte bois", (1, 1, 1))
    export_dir: StringProperty(name="Dossier", subtype='DIR_PATH', default="//export_fbx/")
    lods: BoolProperty(name="LOD1 + LOD2", default=True)


def P(ctx):
    return ctx.scene.cq


def nom_modele(p):
    if p.nom.strip():
        n = p.nom.strip().replace(" ", "_")
        return n if n.startswith("SM_") else "SM_" + n
    var = {"maison": p.style, "tour": p.forme, "rocher": p.forme_roche}[p.type]
    return f"SM_{p.type.capitalize()}_{var.capitalize()}_{chr(65 + p.seed % 26)}"


def spec_of(p):
    keys = set(sum(CHAMPS.values(), ())) | {"seed", "detail"}
    d = {k: getattr(p, k) for k in keys}
    d.update(col_mur=tuple(p.col_mur), col_toit=tuple(p.col_toit), col_accent=tuple(p.col_accent))
    return SimpleNamespace(**d)


def run_pass(p, n):
    S, G = spec_of(p), gens.GENS[p.type]
    root = core.root_coll(nom_modele(p))
    core.clear_from(root, n)
    for k in range(1, n + 1):
        if core.pass_coll(root, k, False):
            continue
        c, rng = core.pass_coll(root, k), random.Random(S.seed * 7919 + k)
        p1, p2 = core.pass_coll(root, 1, False), core.pass_coll(root, 2, False)
        if k == 1:
            G[0](S, c, rng)
        elif k == 2:
            G[1](S, p1, c, rng)
        elif k == 3:
            G[2](S, p1, p2, c, rng)
        else:
            core.finish(S, root, p1, [p2, core.pass_coll(root, 3, False)], c, bevel=G[3], lods=p.lods)
    core.show(root, n)
    return root


class CQ_OT_analyser(bpy.types.Operator):
    """Lit le texte (mots-clés ou JSON) et l'image (palette + image de référence)"""
    bl_idname, bl_label, bl_options = "cq.analyser", "Analyser la référence", {'REGISTER', 'UNDO'}

    def execute(self, ctx):
        p = P(ctx)
        msg = []
        if p.ref_texte.strip():
            d = spec.parse_text(p.ref_texte)
            spec.apply(p, d)
            msg.append(f"{len(d)} réglages lus")
        if p.ref_image.strip():
            try:
                msg.append(f"{spec.load_image(p, p.ref_image)} couleurs extraites")
            except RuntimeError as e:
                self.report({'ERROR'}, f"Image illisible : {e}")
                return {'CANCELLED'}
        self.report({'INFO'}, ", ".join(msg) or "Rien à analyser")
        return {'FINISHED'}


class CQ_OT_prompt(bpy.types.Operator):
    """Copie un prompt à donner à ChatGPT avec l'image : il renvoie un JSON à coller dans 'Texte'"""
    bl_idname, bl_label = "cq.prompt", "Copier le prompt IA"

    def execute(self, ctx):
        ctx.window_manager.clipboard = spec.prompt_ia(P(ctx))
        self.report({'INFO'}, "Prompt copié : colle-le dans ChatGPT avec l'image, puis colle le JSON dans 'Texte'")
        return {'FINISHED'}


class CQ_OT_passe(bpy.types.Operator):
    """Lance la passe (refait cette passe et efface les suivantes ; les précédentes sont gardées)"""
    bl_idname, bl_label, bl_options = "cq.passe", "Passe", {'REGISTER', 'UNDO'}
    n: IntProperty(default=1, min=1, max=4)

    def execute(self, ctx):
        if ctx.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        root = run_pass(P(ctx), self.n)
        self.report({'INFO'}, f"{root.name} : passe {self.n} faite")
        return {'FINISHED'}


class CQ_OT_variante(bpy.types.Operator):
    """Nouvelle graine, refait la dernière passe faite"""
    bl_idname, bl_label, bl_options = "cq.variante", "Variante", {'REGISTER', 'UNDO'}

    def execute(self, ctx):
        p = P(ctx)
        old = bpy.data.collections.get(nom_modele(p))
        last = max(core.done_passes(old)) if old else 1
        p.seed += 1
        run_pass(p, last)
        return {'FINISHED'}


class CQ_OT_exporter(bpy.types.Operator):
    """Exporte le modèle final (FBX + collisions UCX, LOD à part) pour UEFN"""
    bl_idname, bl_label = "cq.exporter", "Exporter FBX"

    def execute(self, ctx):
        p = P(ctx)
        if ctx.mode != 'OBJECT':
            bpy.ops.object.mode_set(mode='OBJECT')
        root = bpy.data.collections.get(nom_modele(p))
        if not root or 4 not in core.done_passes(root):
            root = run_pass(p, 4)
        d = p.export_dir
        folder = bpy.path.abspath(d) if (bpy.data.filepath or not d.startswith("//")) else \
            os.path.join(os.path.expanduser("~"), "Conquete_export")
        files = core.export(root, folder, p.lods)
        self.report({'INFO'}, f"{len(files)} fichier(s) dans {folder}")
        return {'FINISHED'}


class CQ_PT_panel(bpy.types.Panel):
    bl_label, bl_space_type, bl_region_type, bl_category = "Conquête", 'VIEW_3D', 'UI', "Conquête"

    def draw(self, ctx):
        p, L = P(ctx), self.layout
        b = L.box()
        b.label(text="1. Référence", icon='IMAGE_DATA')
        b.prop(p, "ref_texte")
        b.prop(p, "ref_image")
        r = b.row()
        r.operator("cq.analyser", icon='VIEWZOOM')
        r.operator("cq.prompt", icon='COPYDOWN')
        b = L.box()
        b.label(text="2. Réglages", icon='PREFERENCES')
        b.prop(p, "type")
        b.prop(p, "nom")
        b.label(text=nom_modele(p), icon='OBJECT_DATA')
        r = b.row()
        r.prop(p, "seed")
        r.prop(p, "detail")
        for k in CHAMPS[p.type]:
            b.prop(p, k)
        c = b.column(align=True)
        for k in ("col_mur", "col_toit", "col_accent"):
            c.prop(p, k)
        b = L.box()
        b.label(text="3. Passes", icon='MOD_BUILD')
        root = bpy.data.collections.get(nom_modele(p))
        done = core.done_passes(root) if root else []
        g = b.grid_flow(columns=2, align=True)
        for n, t in ((1, "1 Blocking"), (2, "2 Formes"), (3, "3 Détails"), (4, "4 Finitions")):
            g.operator("cq.passe", text=t, icon='CHECKMARK' if n in done else 'BLANK1').n = n
        b.operator("cq.variante", icon='FILE_REFRESH')
        if 4 in done:
            sm = bpy.data.objects.get(root.name)
            if sm:
                b.label(text=f"{sm.get('cq_tris', 0)} triangles (LOD0)", icon='MESH_DATA')
        b = L.box()
        b.label(text="4. Export UEFN", icon='EXPORT')
        b.prop(p, "export_dir")
        b.prop(p, "lods")
        b.operator("cq.exporter", icon='EXPORT')


CLASSES = (CQ_Props, CQ_OT_analyser, CQ_OT_prompt, CQ_OT_passe, CQ_OT_variante, CQ_OT_exporter, CQ_PT_panel)


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    bpy.types.Scene.cq = PointerProperty(type=CQ_Props)


def unregister():
    del bpy.types.Scene.cq
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)
