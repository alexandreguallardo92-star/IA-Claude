# Conquête - lecture des références : texte (mots-clés FR/EN ou JSON) et image (palette + plan de référence).
import bpy, json, re, random

COULEURS = {
    "rouge": (0.7, 0.15, 0.1), "red": (0.7, 0.15, 0.1), "bleu": (0.15, 0.3, 0.75), "blue": (0.15, 0.3, 0.75),
    "vert": (0.2, 0.5, 0.2), "green": (0.2, 0.5, 0.2), "jaune": (0.85, 0.7, 0.2), "yellow": (0.85, 0.7, 0.2),
    "orange": (0.85, 0.45, 0.15), "brun": (0.4, 0.25, 0.15), "marron": (0.4, 0.25, 0.15), "brown": (0.4, 0.25, 0.15),
    "noir": (0.08, 0.08, 0.08), "black": (0.08, 0.08, 0.08), "blanc": (0.9, 0.88, 0.85), "white": (0.9, 0.88, 0.85),
    "gris": (0.5, 0.5, 0.5), "gray": (0.5, 0.5, 0.5), "grey": (0.5, 0.5, 0.5), "violet": (0.45, 0.2, 0.6),
    "purple": (0.45, 0.2, 0.6), "beige": (0.85, 0.78, 0.6), "ocre": (0.75, 0.5, 0.2), "ochre": (0.75, 0.5, 0.2),
    "ardoise": (0.25, 0.28, 0.33), "slate": (0.25, 0.28, 0.33),
}

# Clés acceptées (props du panneau) - aussi utilisées pour le prompt IA
CLES = {
    "maison": "style (bois|pierre|colombage), largeur (m), profondeur (m), etages (1-4), h_etage (m), "
              "pente (degrés 25-60), debord (m), cheminee (true/false)",
    "tour": "forme (ronde|carree), rayon (m), tour_hauteur (m), toit (conique|creneaux)",
    "rocher": "forme_roche (bloc|pointu|plat), roc_taille (m), roc_hauteur (m), amas (1-4), mousse (true/false)",
}


def parse_text(txt):
    s = txt.strip()
    if s.startswith("{"):
        try:
            return json.loads(s)
        except ValueError:
            pass
    t, d = s.lower(), {}
    has = lambda *w: any(x in t for x in w)
    if has("rocher", "rock", "boulder", "caillou", "roche", "falaise", "cliff"):
        d["type"] = "rocher"
    elif has("tour", "tower", "donjon", "keep", "beffroi"):
        d["type"] = "tour"
    elif has("maison", "house", "chaumi", "cottage", "ferme", "farm", "auberge", "inn"):
        d["type"] = "maison"
    if has("colombage", "timber", "tudor"):
        d["style"] = "colombage"
    elif has("bois", "wood", "log"):
        d["style"] = "bois"
    elif has("pierre", "stone"):
        d["style"] = "pierre"
    if has("carr", "square"):
        d["forme"] = "carree"
    elif has("rond", "round", "circul"):
        d["forme"] = "ronde"
    if has("créneau", "creneau", "crenel", "battlement"):
        d["toit"] = "creneaux"
    elif has("conique", "cone", "spire", "pointu", "toit"):
        d["toit"] = "conique"
    if has("pointu", "spike", "aiguille", "pic"):
        d["forme_roche"] = "pointu"
    elif has("plat", "flat", "dalle", "slab"):
        d["forme_roche"] = "plat"
    if has("amas", "cluster", "groupe", "tas"):
        d["amas"] = 3
    if has("sans mousse", "no moss"):
        d["mousse"] = False
    elif has("mousse", "moss"):
        d["mousse"] = True
    if has("sans chemin", "no chimney"):
        d["cheminee"] = False
    m = re.search(r"(\d+)\s*(étages?|etages?|floors?|storeys?|niveaux?)", t)
    if m:
        d["etages"] = int(m.group(1))
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*m\b", t)
    if m:
        d["_hauteur"] = float(m.group(1).replace(",", "."))
    if has("grand", "big", "large", "huge", "énorme", "enorme"):
        d["_echelle"] = 1.3
    elif has("petit", "small", "tiny"):
        d["_echelle"] = 0.75
    for pat, key in ((r"toits?\s+(?:en\s+)?(\w+)", "col_toit"), (r"(\w+)\s+roofs?", "col_toit"),
                     (r"murs?\s+(\w+)", "col_mur"), (r"(\w+)\s+walls?", "col_mur")):
        m = re.search(pat, t)
        if m and m.group(1) in COULEURS:
            d[key] = COULEURS[m.group(1)]
    return d


def apply(p, d):
    """Écrit le dict dans les propriétés du panneau (clés inconnues ignorées)."""
    if "type" in d:
        p.type = d["type"]
    for k, v in d.items():
        if k.startswith("_") or k == "type" or not hasattr(p, k):
            continue
        try:
            setattr(p, k, tuple(v) if isinstance(v, list) else v)
        except (TypeError, ValueError):
            pass
    if "_hauteur" in d:
        if p.type == "tour":
            p.tour_hauteur = d["_hauteur"]
        elif p.type == "rocher":
            p.roc_hauteur = d["_hauteur"]
    e = d.get("_echelle")
    if e:
        p.largeur, p.profondeur, p.rayon, p.roc_taille = p.largeur * e, p.profondeur * e, p.rayon * e, p.roc_taille * e


def load_image(p, path):
    img = bpy.data.images.load(bpy.path.abspath(path), check_existing=True)
    ref = bpy.data.collections.get("CQ_References") or bpy.data.collections.new("CQ_References")
    if ref.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(ref)
    e = bpy.data.objects.get("REF_Image") or bpy.data.objects.new("REF_Image", None)
    if e.name not in ref.objects:
        ref.objects.link(e)
    e.empty_display_type, e.data = 'IMAGE', img
    e.empty_display_size = 12
    e.location, e.rotation_euler = (0, 12, 6), (1.5708, 0, 0)  # derrière le modèle, vue de face (pavé num. 1)
    pal = palette(img)
    if pal:
        p.col_mur = pal[0]
        rest = sorted(pal[1:], key=lambda c: max(c) - min(c), reverse=True)
        if rest:
            p.col_toit = rest[0]
        if len(rest) > 1:
            p.col_accent = rest[1]
    return len(pal)


def palette(img, k=4):
    t = img.copy()
    t.scale(48, 48)
    px = list(t.pixels)
    bpy.data.images.remove(t)
    pts = [tuple(px[i:i + 3]) for i in range(0, len(px), 4) if px[i + 3] > 0.5]
    if not pts:
        return []
    bord = [pts[i] for i in range(0, 48)] + [pts[-i] for i in range(1, 48)]
    bg = tuple(sum(c[j] for c in bord) / len(bord) for j in range(3))
    dist = lambda a, b: sum((a[j] - b[j]) ** 2 for j in range(3))
    pts = [c for c in pts if dist(c, bg) > 0.015] or pts  # retire le fond uni
    rng = random.Random(1)
    cs = rng.sample(pts, min(k, len(pts)))
    for _ in range(8):
        g = [[] for _ in cs]
        for c in pts:
            g[min(range(len(cs)), key=lambda i: dist(c, cs[i]))].append(c)
        cs = [tuple(sum(c[j] for c in gi) / len(gi) for j in range(3)) if gi else cs[i] for i, gi in enumerate(g)]
    order = sorted(range(len(cs)), key=lambda i: -len(g[i]))
    return [cs[i] for i in order if g[i]]


def prompt_ia(p):
    return (
        "Regarde l'image jointe. Elle sert de référence pour mon générateur 3D dans Blender (île Fortnite, "
        "style médiéval-fantastique coloré). Réponds UNIQUEMENT par un objet JSON, sans texte autour.\n"
        f'Clés : "type" ("{p.type}"), {CLES[p.type]}, '
        "col_mur, col_toit, col_accent (listes [r,g,b] entre 0 et 1).\n"
        "Échelle : 1 unité = 1 mètre, un joueur mesure 1,9 m, un étage 3,2 m, une case de construction Fortnite 5,12 m.\n"
        "Estime les proportions à partir de l'image."
    )
