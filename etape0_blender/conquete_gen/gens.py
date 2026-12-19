# Conquête - générateurs. Chaque type = p1 (blocking), p2 (formes), p3 (détails).
# p2/p3 relisent les volumes des passes précédentes (rôles) : les retouches à la main sont gardées.
import math, bmesh
from mathutils import Vector, Matrix, noise
from .core import box, cyl, prism, rbox, perim, link, bnd, objs, bounds

HPI = math.pi / 2


def window(c, rng, pos, ang, det, w=0.9, h=1.1):
    """Fenêtre posée sur une façade (ang = direction vers l'extérieur)."""
    R = lambda *a: rbox(c, "p3_fen", *a)
    R("Sombre", pos, ang, 0.02, 0, 0, 0.06, w - 0.1, h - 0.1)
    for z in (-h / 2, h / 2):
        R("Bois", pos, ang, 0.05, 0, z, 0.12, w + 0.1, 0.12)
    for y in (-w / 2, w / 2):
        R("Bois", pos, ang, 0.05, y, 0, 0.12, 0.12, h)
    R("Pierre", pos, ang, 0.1, 0, -h / 2 - 0.08, 0.24, w + 0.25, 0.1)
    if det >= 3:
        R("Bois", pos, ang, 0.04, 0, 0, 0.06, 0.06, h)
        R("Bois", pos, ang, 0.04, 0, 0, 0.06, w, 0.06)
    if det >= 2 and rng.random() < 0.6:
        for y in (-1, 1):
            R("Bois", pos, ang, 0.06, y * (w / 2 + 0.26), 0, 0.06, 0.45, h)


# ======================= MAISON =======================
def mur(S):
    return {"bois": "Bois", "pierre": "Pierre", "colombage": "Platre"}[S.style]


def maison_p1(S, c, rng):
    w, d, n, a, deb = S.largeur, S.profondeur, S.etages, math.radians(S.pente), S.debord
    soc, H = 0.4, S.etages * S.h_etage
    box(c, "p1_socle", "Pierre", (w + 0.3, d + 0.3, soc), (0, 0, soc / 2), role="socle")
    box(c, "p1_corps", mur(S), (w, d, H), (0, 0, soc + H / 2), role="corps")
    rh, z0 = (d / 2 + deb) * math.tan(a), soc + H - deb * math.tan(a)
    prism(c, "p1_toit", "Toit", w + 2 * deb, d + 2 * deb, rh, (0, 0, z0), role="toit")
    if S.cheminee:
        top = z0 + rh + 0.6
        box(c, "p1_cheminee", "Pierre", (0.8, 0.8, top - soc - H), (w * 0.3, d * 0.2, (soc + H + top) / 2),
            role="cheminee")


def maison_p2(S, p1, c, rng):
    b = bnd(p1, "socle")
    if b:
        mn, mx = b
        box(c, "p2_socle", "Pierre", mx - mn, (mn + mx) / 2, role="socle")
        box(c, "p2_plinthe", "Pierre", (mx.x - mn.x + 0.12, mx.y - mn.y + 0.12, 0.15), ((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z + 0.075))
    b, bt = bnd(p1, "corps"), bnd(p1, "toit")
    if not b:
        return
    mn, mx = b
    w, d, n = mx.x - mn.x, mx.y - mn.y, max(1, S.etages)
    he, cx, cy = (mx.z - mn.z) / n, (mn.x + mx.x) / 2, (mn.y + mx.y) / 2
    jet = 0.15 if S.style == "colombage" else 0.0  # encorbellement des étages (pignons)
    for i in range(n):
        key = "Pierre" if (S.style == "colombage" and i == 0) else mur(S)
        box(c, f"p2_etage{i}", key, (w + 2 * jet * i, d, he), (cx, cy, mn.z + he * (i + 0.5)), role="etage")
    if bt:
        tmn, tmx = bt
        W, hs, rh = tmx.x - tmn.x, (tmx.y - tmn.y) / 2, tmx.z - tmn.z
        a, L, t = math.atan2(rh, hs), math.hypot(hs, rh), 0.2
        ctr = (tmn + tmx) / 2
        prism(c, "p2_pignon", mur(S), w + 2 * jet * (n - 1), d, (d / 2) * math.tan(a), (cx, cy, mx.z))
        for s in (1, -1):
            nrm = Vector((0, s * math.sin(a), math.cos(a)))
            o = box(c, "p2_pan", "Toit", (W, L, t), Vector((ctr.x, ctr.y + s * hs / 2, tmn.z + rh / 2)) + nrm * (t / 2),
                    rot=(-s * a, 0, 0), role="pan")
            o["cq_s"] = s
    b = bnd(p1, "cheminee")
    if b:
        cmn, cmx = b
        box(c, "p2_cheminee", "Pierre", cmx - cmn, (cmn + cmx) / 2, role="cheminee")
        box(c, "p2_chem_cap", "Pierre", (cmx.x - cmn.x + 0.2, cmx.y - cmn.y + 0.2, 0.25), ((cmn.x + cmx.x) / 2, (cmn.y + cmx.y) / 2, cmx.z))
    dx = cx + (w * 0.2 if (w > 6 and S.seed % 2) else 0)
    dh = min(2.4, he - 0.4)
    box(c, "p2_porte", "Bois", (1.3, 0.12, dh), (dx, mn.y - 0.02, mn.z + dh / 2), role="porte")
    for x in (-0.78, 0.78):
        box(c, "p2_jambage", "Pierre", (0.26, 0.24, dh + 0.1), (dx + x, mn.y - 0.06, mn.z + dh / 2))
    box(c, "p2_linteau", "Pierre", (1.85, 0.26, 0.3), (dx, mn.y - 0.06, mn.z + dh + 0.15))
    box(c, "p2_marche", "Pierre", (1.9, 0.6, mn.z), (dx, mn.y - 0.45, mn.z / 2))


def maison_p3(S, p1, p2, c, rng):
    det = S.detail
    pr = bnd(p2, "porte")
    px = (pr[0].x + pr[1].x) / 2 if pr else 1e9
    for i, et in enumerate(sorted(objs(p2, "etage"), key=lambda o: o.location.z)):
        mn, mx = bounds(et)
        w, d, he = mx.x - mn.x, mx.y - mn.y, mx.z - mn.z
        zc, cy = mn.z + he * 0.55, (mn.y + mx.y) / 2
        nx = max(1, int(w / 2.4))
        for k in range(nx):
            x = mn.x + w * (k + 0.5) / nx
            for y, ang in ((mn.y, -HPI), (mx.y, HPI)):
                if not (i == 0 and ang < 0 and abs(x - px) < 1.5):
                    window(c, rng, (x, y, zc), ang, det)
        if d > 3.5:
            for x, ang in ((mn.x, math.pi), (mx.x, 0)):
                window(c, rng, (x, cy, zc), ang, det)
        # habillage des murs selon le style
        bois_etage = S.style == "bois" or (S.style == "colombage" and i > 0)
        if bois_etage:
            for x in (mn.x, mx.x):
                for y in (mn.y, mx.y):
                    box(c, "p3_poteau", "Bois", (0.22, 0.22, he), (x, y, mn.z + he / 2))
        if S.style == "colombage" and i > 0:
            for z in (mn.z + 0.1, mx.z - 0.1):
                for y in (mn.y, mx.y):
                    box(c, "p3_sabliere", "Bois", (w + 0.1, 0.16, 0.2), ((mn.x + mx.x) / 2, y, z))
                for x in (mn.x, mx.x):
                    box(c, "p3_sabliere", "Bois", (0.16, d + 0.1, 0.2), (x, cy, z))
            ln, ag = math.hypot(0.9, he - 0.4), math.atan2(0.9, he - 0.4)
            for y in (mn.y, mx.y):
                for s in (-1, 1):
                    box(c, "p3_croix", "Bois", (0.14, 0.12, ln), ((mn.x + mx.x) / 2 + s * (w / 2 - 0.6), y, mn.z + he / 2), rot=(0, s * ag, 0))
            if det >= 2:
                for x in (mn.x, mx.x):
                    for s in (-1, 1):
                        box(c, "p3_croix", "Bois", (0.12, 0.14, ln), (x, cy + s * (d / 2 - 0.6), mn.z + he / 2), rot=(-s * ag, 0, 0))
        elif S.style == "bois":
            step = {1: 0.9, 2: 0.6, 3: 0.45}[det]
            z = mn.z + step
            while z < mx.z - 0.1:
                for y in (mn.y, mx.y):
                    box(c, "p3_planche", "Bois", (w + 0.04, 0.05, 0.08), ((mn.x + mx.x) / 2, y, z))
                for x in (mn.x, mx.x):
                    box(c, "p3_planche", "Bois", (0.05, d + 0.04, 0.08), (x, cy, z))
                z += step
        else:  # pierre : chaînages d'angle
            z, k = mn.z, 0
            while z < mx.z - 0.2:
                s = 0.55 if k % 2 else 0.38
                for x in (mn.x, mx.x):
                    for y in (mn.y, mx.y):
                        box(c, "p3_chainage", "Pierre", (s, 0.93 - s, 0.42), (x, y, z + 0.22))
                z, k = z + 0.46, k + 1
    # tuiles : rangées légèrement relevées sur chaque pan
    sp = {1: 0.6, 2: 0.42, 3: 0.32}[det]
    for o in objs(p2, "pan"):
        W, L, t = o.dimensions
        s = o.get("cq_s", 1)
        for k in range(int(L / sp)):
            p = o.matrix_world @ Vector((rng.uniform(-0.03, 0.03), -L / 2 + sp * (k + 0.5), t / 2 + 0.03))
            r = o.rotation_euler
            box(c, "p3_tuiles", "Toit", (W + 0.06, sp * 1.15, 0.06), p, rot=(r.x + s * 0.06, 0, rng.uniform(-0.008, 0.008)))
        for x in (-1, 1):  # planches de rive
            box(c, "p3_rive", "Bois", (0.12, L + 0.1, 0.3), o.matrix_world @ Vector((x * (W / 2 + 0.04), 0, 0.05)), rot=tuple(o.rotation_euler))
    bt = bnd(p1, "toit")
    if bt:
        tmn, tmx = bt
        box(c, "p3_faitage", "Toit", (tmx.x - tmn.x + 0.05, 0.36, 0.36), ((tmn.x + tmx.x) / 2, (tmn.y + tmx.y) / 2, tmx.z + 0.12), rot=(math.pi / 4, 0, 0))
    b = bnd(p2, "cheminee")
    if b:
        cmn, cmx = b
        for k in range(1 + (det >= 2)):
            cyl(c, "p3_pot", "Toit", 0.12, 0.1, 0.4, ((cmn.x + cmx.x) / 2 + (k - 0.5) * 0.3 * (det >= 2), (cmn.y + cmx.y) / 2, cmx.z + 0.12), 8)
    b = bnd(p1, "socle")
    if b:
        mn, mx = b
        for _ in range({1: 8, 2: 16, 3: 28}[det]):
            side = rng.randrange(4)
            sx, sz = rng.uniform(0.3, 0.6), rng.uniform(0.18, 0.32)
            z = rng.uniform(mn.z + sz / 2, mx.z - sz / 2)
            if side < 2:
                box(c, "p3_moellon", "Pierre", (sx, 0.12, sz), (rng.uniform(mn.x + 0.3, mx.x - 0.3), (mn.y, mx.y)[side], z))
            else:
                box(c, "p3_moellon", "Pierre", (0.12, sx, sz), ((mn.x, mx.x)[side - 2], rng.uniform(mn.y + 0.3, mx.y - 0.3), z))
    if pr:
        mn, mx = pr
        for k in range(4):
            box(c, "p3_planche_porte", "Bois", (0.28, 0.05, mx.z - mn.z - 0.05), (mn.x + 0.17 + k * 0.32, mn.y - 0.02, (mn.z + mx.z) / 2))
        for z in (mn.z + 0.5, mx.z - 0.5):
            box(c, "p3_penture", "Metal", (0.8, 0.04, 0.08), (mn.x + 0.4, mn.y - 0.06, z))
        box(c, "p3_poignee", "Metal", (0.08, 0.1, 0.18), (mx.x - 0.2, mn.y - 0.08, (mn.z + mx.z) / 2))


# ======================= TOUR =======================
def tour_p1(S, c, rng):
    r, H, seg = S.rayon, S.tour_hauteur, (4 if S.forme == "carree" else 8)
    cyl(c, "p1_base", "Pierre", r * 1.2, r * 1.2, 2.0, (0, 0, 0), seg, role="base")
    cyl(c, "p1_fut", "Pierre", r, r, H, (0, 0, 0), seg, role="fut")
    cyl(c, "p1_couronne", "Pierre", r * 1.2, r * 1.2, 1.6, (0, 0, H), seg, role="couronne")
    if S.toit == "conique":
        cyl(c, "p1_toit", "Toit", r * 1.35, 0, r * 2.4, (0, 0, H + 1.6), seg, role="toit")


def _rad(b):
    mn, mx = b
    return (mx.x - mn.x) / 2, Vector(((mn.x + mx.x) / 2, (mn.y + mx.y) / 2, mn.z)), mx.z - mn.z


def tour_p2(S, p1, c, rng):
    sq = S.forme == "carree"
    seg = 4 if sq else 16
    fb = bnd(p1, "fut")
    if not fb:
        return
    r, o, H = _rad(fb)
    b = bnd(p1, "base")
    if b:
        rb, ob, hb = _rad(b)
        cyl(c, "p2_talus", "Pierre", rb, r, hb, ob, seg, role="base")
    cyl(c, "p2_fut", "Pierre", r, r, H, o, seg, role="fut")
    b = bnd(p1, "couronne")
    if b:
        rc, oc, hc = _rad(b)
        cyl(c, "p2_encorbellement", "Pierre", r, rc, 0.6, oc, seg)
        ring = cyl(c, "p2_couronne", "Pierre", rc, rc, hc - 0.6, oc + Vector((0, 0, 0.6)), seg, role="couronne")
        top = oc.z + hc
        if not bnd(p1, "toit"):
            n = max(8, int((8 if sq else 2 * math.pi) * rc / 1.3))
            for p, a in perim(rc - 0.22, n, sq, 0.5):
                box(c, "p2_merlon", "Pierre", (0.45, 0.75, 1.0), oc + p + Vector((0, 0, hc + 0.5)), rot=(0, 0, a), role="merlon")
    b = bnd(p1, "toit")
    if b:
        rt, ot, ht = _rad(b)
        cyl(c, "p2_toit", "Toit", rt, 0, ht, ot, seg, role="toit")
        cyl(c, "p2_coyau", "Toit", rt * 1.06, rt * 0.85, 0.35, ot - Vector((0, 0, 0.15)), seg)
        cyl(c, "p2_epi", "Metal", 0.07, 0.03, 1.6, ot + Vector((0, 0, ht - 0.2)), 8, role="epi")
    # porche + porte à l'avant (-Y)
    rb = _rad(bnd(p1, "base"))[0] if bnd(p1, "base") else r
    depth = rb - r + 0.6
    box(c, "p2_porche", "Pierre", (2.4, depth, 3.2), (o.x, o.y - r - depth / 2 + 0.3, o.z + 1.6))
    box(c, "p2_porte", "Bois", (1.4, 0.12, 2.5), (o.x, o.y - r - depth + 0.28, o.z + 1.25), role="porte")


def tour_p3(S, p1, p2, c, rng):
    det, sq = S.detail, S.forme == "carree"
    seg = 4 if sq else 16
    fb = bnd(p2, "fut")
    if not fb:
        return
    r, o, H = _rad(fb)
    z = o.z + 3.0
    while z < o.z + H - 2.0:  # bandeaux de pierre
        cyl(c, "p3_bandeau", "Pierre", r + 0.06, r + 0.06, 0.22, (o.x, o.y, z), seg)
        z += 3.5
    n = {1: 4, 2: 8, 3: 12}[det]
    for i in range(n):  # meurtrières en spirale
        p, a = perim(r, 1, sq, i * 0.382)[0]
        zz = o.z + 3.5 + (H - 6) * i / max(1, n - 1)
        rbox(c, "p3_meurtriere", "Sombre", o + p + Vector((0, 0, zz)), a, 0.03, 0, 0, 0.1, 0.16, 0.9)
        rbox(c, "p3_appui", "Pierre", o + p + Vector((0, 0, zz)), a, 0.06, 0, -0.5, 0.16, 0.4, 0.1)
    for i in range({1: 6, 2: 14, 3: 26}[det]):  # pierres en saillie
        p, a = perim(r, 1, sq, rng.random())[0]
        rbox(c, "p3_pierre", "Pierre", o + p + Vector((0, 0, rng.uniform(o.z + 2.5, o.z + H - 1))), a, 0.02, 0, 0,
             0.12, rng.uniform(0.4, 0.7), rng.uniform(0.25, 0.4))
    b = bnd(p2, "couronne")
    if b:
        rc, oc, hc = _rad(b)
        nb = max(8, int((8 if sq else 2 * math.pi) * r / 1.1))
        for p, a in perim(r + 0.15, nb, sq, 0.5):  # corbeaux sous l'encorbellement
            box(c, "p3_corbeau", "Pierre", (0.4, 0.3, 0.5), oc + p - Vector((0, 0, 0.75 - 0.6)), rot=(0, 0, a))
        for p, a in perim(r, 3 if det < 3 else 4, sq, 0.125):
            window(c, rng, oc + p - Vector((0, 0, 2.2)), a, det, 0.8, 1.2)
    tb = bnd(p2, "toit")
    if tb:  # rangées d'essentes sur le cône
        rt, ot, ht = _rad(tb)
        k = {1: 3, 2: 5, 3: 8}[det]
        for i in range(k):
            f0, f1 = i / (k + 1), (i + 1) / (k + 1)
            cyl(c, "p3_essentes", "Toit", rt * (1 - f0) + 0.06, rt * (1 - f1) + 0.02, (f1 - f0) * ht * 0.9, ot + Vector((0, 0, f0 * ht)), seg)
        e = bnd(p2, "epi")
        if e:
            _flag(c, Vector(((e[0].x + e[1].x) / 2, (e[0].y + e[1].y) / 2, e[1].z)), 1.2, 0.6)
    elif b:
        _flag(c, oc + Vector((0, 0, hc)), 4.0, 1.2)
    pr = bnd(p2, "porte")
    if pr:
        mn, mx = pr
        for z in (mn.z + 0.5, mx.z - 0.6):
            box(c, "p3_penture", "Metal", (1.0, 0.04, 0.1), ((mn.x + mx.x) / 2, mn.y - 0.03, z))
        box(c, "p3_arc", "Pierre", (2.0, 0.3, 0.35), ((mn.x + mx.x) / 2, mn.y + 0.06, mx.z + 0.2))


def _flag(c, base, h, s):
    cyl(c, "p3_mat", "Metal", 0.06, 0.05, h, base, 8)
    box(c, "p3_banniere", "Banniere", (0.05, s * 1.5, s), base + Vector((0, s * 0.75, h - s / 2 - 0.1)))


# ======================= ROCHER =======================
def _chisel(rng, sub, k, forme):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    pl = [(Vector((0, 0, -1)), 0.55)] + ([(Vector((0, 0, 1)), 0.55)] if forme == "plat" else [])
    for _ in range(k):
        v = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1) * (0.4 if forme == "bloc" else 1))).normalized()
        pl.append((v, rng.uniform(0.32, 0.68)))
    for v in bm.verts:
        if forme == "pointu" and v.co.z > -0.3:  # effilé vers le haut
            f = 1 - 0.6 * (v.co.z + 0.3) / 1.3
            v.co.x, v.co.y = v.co.x * f, v.co.y * f
        for n, d in pl:
            p = v.co.dot(n)
            if p > d:
                v.co -= n * (p - d)
    return bm


def _place(bm, ctr, half, rng, amp):
    off = Vector((rng.uniform(0, 100), rng.uniform(0, 100), rng.uniform(0, 100)))
    for v in bm.verts:
        q = v.co.copy()
        v.co = ctr + Vector((q.x * half.x, q.y * half.y, q.z * half.z)) + q.normalized() * noise.noise(q * 1.3 + off) * amp


def rocher_p1(S, c, rng):
    w, h = S.roc_taille, S.roc_hauteur
    sc = {"bloc": (1, 0.8, 1), "pointu": (0.7, 0.6, 1.4), "plat": (1.2, 1, 0.5)}[S.forme_roche]
    rocks = [(Vector((0, 0, 0)), 1.0)]
    for i in range(S.amas - 1):
        a = i * 2.4 + rng.uniform(-0.4, 0.4)
        rocks.append((Vector((math.cos(a), math.sin(a), 0)) * w * 0.65, rng.uniform(0.4, 0.6)))
    for p, k in rocks:
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        hx, hy, hz = w / 2 * sc[0] * k, w / 2 * sc[1] * k, h / 2 * sc[2] * k
        bmesh.ops.scale(bm, vec=(hx, hy, hz), verts=bm.verts)
        link(c, "p1_roche", bm, "Roche", "roche", p + Vector((0, 0, hz * 0.5)), (0, 0, rng.uniform(0, 6.3)))


def rocher_p2(S, p1, c, rng):
    for o in objs(p1, "roche"):
        mn, mx = bounds(o)
        half = (mx - mn) / 2
        bm = _chisel(rng, 2 + (S.detail >= 3), 6 + S.detail * 2, S.forme_roche)
        _place(bm, (mn + mx) / 2, half, rng, 0.06 * min(half))
        link(c, "p2_roche", bm, "Roche", "roche")


def rocher_p3(S, p1, p2, c, rng):
    det = S.detail
    for o in objs(p2, "roche"):
        mn, mx = bounds(o)
        size = min(mx - mn)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bm.transform(o.matrix_world)
        for _ in range({1: 4, 2: 8, 3: 14}[det]):  # éclats sur les arêtes
            n = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))).normalized()
            d = max(v.co.dot(n) for v in bm.verts) - rng.uniform(0.04, 0.12) * size
            for v in bm.verts:
                p = v.co.dot(n)
                if p > d:
                    v.co -= n * (p - d)
        o.hide_viewport = True
        new = link(c, "p3_roche", bm, "Roche", "roche")
        new["cq_remplace"] = o.name
        if S.mousse:  # mousse sur les faces tournées vers le ciel
            src = new.data
            mb, vm = bmesh.new(), {}
            for f in src.polygons:
                if f.normal.z > 0.6:
                    vs = []
                    for i in f.vertices:
                        if i not in vm:
                            vm[i] = mb.verts.new(src.vertices[i].co + Vector((0, 0, 0.035)))
                        vs.append(vm[i])
                    mb.faces.new(vs)
            if mb.faces:
                bmesh.ops.solidify(mb, geom=mb.faces[:], thickness=0.03)
                link(c, "p3_mousse", mb, "Mousse")
            else:
                mb.free()
        for _ in range({1: 2, 2: 4, 3: 7}[det]):  # éboulis au pied
            a = rng.uniform(0, 6.3)
            k = rng.uniform(0.12, 0.3) * size
            ctr = (mn + mx) / 2
            p = Vector((ctr.x + math.cos(a) * (mx.x - mn.x) * 0.55, ctr.y + math.sin(a) * (mx.y - mn.y) * 0.55, k * 0.5))
            b2 = _chisel(rng, 1, 6, "bloc")
            _place(b2, p, Vector((k, k * 0.8, k * 0.7)), rng, 0.0)
            link(c, "p3_eboulis", b2, "Roche")


GENS = {
    "maison": (maison_p1, maison_p2, maison_p3, True),
    "tour": (tour_p1, tour_p2, tour_p3, True),
    "rocher": (rocher_p1, rocher_p2, rocher_p3, False),  # dernier champ : chanfreins en passe 4
}
