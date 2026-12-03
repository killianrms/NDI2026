"""Salle 2014 "Toucher une comete" : construction par etapes (voir ETAPES).

Chaque etape est une fonction ; ETAT conserve les objets partages entre etapes.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
import kit as K  # noqa: E402

ETAT = {}
PAL = K.Palette()
SPEC = K.SalleSpec(palette=PAL)
CY = 1.0                       # position en Y de la comete
SOCLE = (4.6, 3.0, 0.34)
ATTERRISSAGE = Vector((0.58, CY - 0.08, 0))   # point d'atterrissage (petit lobe)
# comete 67P : 0,6 m par km. Grand lobe 4,1 x 3,3 x 1,8 km, petit lobe 2,6 x 2,3 x 1,8 km
ECHELLE = 0.60
CORPS = Vector((-0.48, CY, 1.24))
TETE = Vector((0.54, CY - 0.04, 2.22))
COU_A, COU_B = Vector((-0.02, CY, 1.50)), Vector((0.44, CY - 0.02, 1.96))
ROSETTA = Vector((-1.55, 2.29, 3.12))


# ---------------------------------------------------------------- architecture

def etape_architecture():
    m = K.construire_salle(SPEC)
    ETAT["m"] = m
    y = SPEC.profondeur / 2 - 0.012
    # inscriptions du mur du fond
    K.texte("Annee", "2014", 1.65, (0.25, y - 0.03, 5.22), K.mat_simple(
        "Annee_lum", (0.9, 0.85, 0.75), 0.5, emission=(1.0, 0.86, 0.64), force=0.9), relief=0.045)
    for nom, x, corps in (("Titre", -4.45, "Toucher\nune comète"), ("Mission", 4.80, "Rosetta\net Philae")):
        K.texte(nom, corps, 0.60, (x, y + 0.001, 5.22), m["texte"], relief=0.012)
        K.boite(nom + "_trait", (2.7, 0.02, 0.018), (x, y, 4.50), m["lisere"], col="Textes")
    # pilastres : rythme et relief sur le mur du fond et les murs lateraux
    for i, x in enumerate((-6.72, -2.40, 2.90, 6.72)):
        K.boite(f"Pilastre_fond_{i}", (0.22, 0.14, SPEC.hauteur - 0.2), (x, y - 0.055, (SPEC.hauteur - 0.2) / 2 + 0.1),
                m["mur"], 0.012, col="Architecture")
    for i, (x, yy) in enumerate(((-6.975, -4.6), (-6.975, 0.0), (-6.975, 2.95), (6.975, -4.6), (6.975, -0.6), (6.975, 3.9))):
        K.boite(f"Pilastre_cote_{i}", (0.05, 0.24, SPEC.hauteur - 0.2), (x, yy, (SPEC.hauteur - 0.2) / 2),
                m["mur"], 0.012, col="Architecture")
    # signaletique de la salle suivante
    p0, p1, ph = SPEC.porte
    x = SPEC.largeur / 2 - 0.003
    K.texte("Suite", "2015  →", 0.40, (x, (p0 + p1) / 2, ph + 0.42), m["texte"],
            rot=(math.pi / 2, 0, -math.pi / 2))
    # mains courantes (appui continu le long des deux murs lateraux)
    K.main_courante("MC_gauche", (-7, -6.5, 0), (-7, 2.9, 0), (1, 0, 0), m)
    K.main_courante("MC_droite", (7, -6.5, 0), (7, 4.4, 0), (-1, 0, 0), m)


def etape_trajectoire():
    """Grand schema mural a gauche : l'orbite de depart et celle de la comete."""
    m = ETAT["m"]
    x = -SPEC.largeur / 2
    yc, zc = 5.45, 2.65
    K.boite("Schema_fond", (0.05, 4.15, 3.1), (x + 0.025, yc, zc), m["panneau"], 0.01)
    trait = K.mat_simple("Schema_trait", (0.02, 0.02, 0.02), 0.5, emission=(0.35, 0.55, 0.85), force=0.9)
    X = x + 0.056

    def ellipse(nom, cy, cz, a, b, ang, mat, r=0.008, t0=0.0, t1=2 * math.pi):
        pts = []
        for i in range(121):
            t = t0 + (t1 - t0) * i / 120
            u, v = a * math.cos(t), b * math.sin(t)
            pts.append((X, cy + u * math.cos(ang) - v * math.sin(ang),
                        cz + u * math.sin(ang) + v * math.cos(ang)))
        K.tube(nom, pts, r, mat)

    ellipse("Orbite_Terre", yc - 0.35, zc, 0.55, 0.50, 0, trait)
    ellipse("Orbite_comete", yc + 0.20, zc, 1.75, 0.90, 0.18, trait)
    ellipse("Trajet", yc - 0.05, zc - 0.05, 1.30, 0.72, 0.10, m["lisere"], 0.016, -2.75, 0.75)
    soleil = K.mat_simple("Soleil", (0.8, 0.4, 0.1), 0.5, emission=(1.0, 0.55, 0.15), force=1.4)
    for nom, p, r, mat in (("Soleil", (X, yc - 0.35, zc), 0.13, soleil),
                           ("Depart", (X, yc - 1.22, zc - 0.34), 0.075, m["texte"]),
                           ("Arrivee", (X, yc + 0.87, zc + 0.49), 0.095, m["lisere"])):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        me = bpy.data.meshes.new(nom)
        bm.to_mesh(me)
        bm.free()
        for f in me.polygons:
            f.use_smooth = True
        me.materials.append(mat)
        ob = bpy.data.objects.new("Schema_" + nom, me)
        ob.location = p
        ob.scale.x = 0.5
        K.lier(ob)
    rot = (math.pi / 2, 0, math.pi / 2)
    K.texte("Schema_2004", "2004\ndépart", 0.30, (X, yc - 1.30, zc - 1.05), m["texte"], rot=rot)
    K.texte("Schema_2014", "2014\narrivée", 0.30, (X, yc + 1.25, zc + 1.02), m["texte"], rot=rot)


def etape_socle():
    m = ETAT["m"]
    K.socle("Socle", SOCLE, (0, CY, 0), m)
    K.texte("Socle_texte", "PHILAE  ·  COMÈTE 67P/TCHOURIOUMOV-GUÉRASSIMENKO", 0.118,
            (0, CY - SOCLE[1] / 2 - 0.004, 0.20), m["texte"])


# ---------------------------------------------------------------- comete

def _lobe(bm, centre, dims, rot, graine, facettes):
    """Lobe aux dimensions exactes (m), irregulier puis taille par des plans (falaises)."""
    r = bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0)
    vs = r["verts"]
    dec = Vector((graine * 3.1, graine * 1.7, graine * 5.3))
    pts = []
    for v in vs:
        d = v.co.normalized()
        k = 1.0 + 0.20 * noise.noise(d * 1.2 + dec) + 0.12 * (noise.voronoi(d * 1.8 + dec)[0][0] - 0.45)
        # lobe un peu "carre" : ni boule ni oeuf
        q = Vector([math.copysign(abs(c) ** 0.82, c) for c in d])
        pts.append(q * k)
    lo = Vector([min(p[a] for p in pts) for a in range(3)])
    hi = Vector([max(p[a] for p in pts) for a in range(3)])
    pts = [Vector([(p[a] - (hi[a] + lo[a]) / 2) / (hi[a] - lo[a]) * 2 for a in range(3)]) for p in pts]
    for direction, h in facettes:          # plans exprimes dans le lobe normalise
        n = Vector(direction).normalized()
        for p in pts:
            exces = p.dot(n) - h
            if exces > 0:
                p -= n * exces * 0.90
    mat = Matrix.Translation(centre) @ Matrix.Rotation(rot[2], 4, "Z") @ \
        Matrix.Rotation(rot[1], 4, "Y") @ Matrix.Rotation(rot[0], 4, "X")
    for v, p in zip(vs, pts):
        v.co = mat @ Vector([p[a] * dims[a] / 2 for a in range(3)])


def _cou(bm):
    """Isthme lisse, pince en son milieu."""
    axe = COU_B - COU_A
    q = axe.to_track_quat("Z", "Y")
    r = bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    for v in r["verts"]:
        d = v.co.normalized()
        t = d.z
        pince = 0.74 + 0.30 * t * t
        local = Vector((d.x * 0.40 * pince, d.y * 0.43 * pince, t * (axe.length / 2 + 0.17)))
        v.co = q @ local + (COU_A + COU_B) / 2


def _dist_cou(p):
    axe = COU_B - COU_A
    t = max(0.0, min(1.0, (p - COU_A).dot(axe) / axe.length_squared))
    return (p - COU_A - axe * t).length


def _lisse(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def mat_roche(nom, albedo, tuile=1.5):
    """Surface cometaire tres sombre : couleur moyenne = albedo (lineaire), projection en
    coordonnees monde, poussiere lisse et relief a plusieurs echelles."""
    m, nt, b = K.principled(nom)
    li = nt.links
    geo = nt.nodes.new("ShaderNodeNewGeometry")

    def tex(asset, carte, t, coul=False):
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1 / t,) * 3
        li.new(geo.outputs["Position"], mp.inputs["Vector"])
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = K.image(asset, carte, coul)
        n.projection = "BOX"
        n.projection_blend = 0.3
        li.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n.outputs["Color"]

    def bruit(echelle, detail, rug=0.6):
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = echelle
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rug
        li.new(geo.outputs["Position"], n.inputs["Vector"])
        return n.outputs["Fac"]

    def plage(entree, a, b_, c, d):
        n = nt.nodes.new("ShaderNodeMapRange")
        n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = a, b_
        n.inputs["To Min"].default_value, n.inputs["To Max"].default_value = c, d
        li.new(entree, n.inputs["Value"])
        return n.outputs["Result"]

    bw = nt.nodes.new("ShaderNodeRGBToBW")
    li.new(tex("dark_rock", "diff", tuile, True), bw.inputs["Color"])
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    li.new(plage(bruit(1.9, 8, 0.65), 0.35, 0.68, 0.72, 1.30), mul.inputs[0])
    li.new(plage(bw.outputs["Val"], 0.004, 0.025, 0.72, 1.30), mul.inputs[1])
    teinte = nt.nodes.new("ShaderNodeVectorMath")
    teinte.operation = "SCALE"
    teinte.inputs[0].default_value = (albedo * 1.03, albedo, albedo * 0.97)
    li.new(mul.outputs["Value"], teinte.inputs["Scale"])
    li.new(teinte.outputs["Vector"], b.inputs["Base Color"])
    li.new(plage(tex("dark_rock", "rough", tuile), 0.0, 1.0, 0.55, 0.95), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35

    def relief(hauteur, distance, precedent):
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.85
        bp.inputs["Distance"].default_value = distance
        li.new(hauteur, bp.inputs["Height"])
        if precedent:
            li.new(precedent.outputs["Normal"], bp.inputs["Normal"])
        return bp

    n1 = relief(tex("rock_boulder_dry", "disp", 1.2), 0.05, None)
    n2 = relief(tex("dark_rock", "disp", 0.45), 0.022, n1)
    n3 = relief(bruit(42, 3), 0.010, n2)
    li.new(n3.outputs["Normal"], b.inputs["Normal"])
    return m


def etape_comete():
    rng = random.Random(2014)
    bm = bmesh.new()
    E = ECHELLE
    _lobe(bm, CORPS, (4.1 * E, 3.3 * E, 1.8 * E), (0.04, -0.10, 0.10), 1,
          (((0.05, -0.15, 1.0), 0.74), ((-0.5, -0.8, 0.35), 0.82), ((-1.0, -0.2, -0.45), 0.86),
           ((0.15, -0.65, -0.75), 0.80), ((0.75, -0.3, 0.6), 0.80), ((-0.65, 0.1, 0.75), 0.84)))
    _lobe(bm, TETE, (2.6 * E, 2.3 * E, 1.8 * E), (-0.05, 0.16, -0.22), 5,
          (((0.0, 0.0, 1.0), 0.80), ((0.85, -0.5, 0.2), 0.80), ((0.2, -0.85, -0.45), 0.78),
           ((-0.75, -0.1, -0.65), 0.78), ((0.7, 0.1, -0.7), 0.84)))
    _cou(bm)
    me = bpy.data.meshes.new("Comete_base")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("Comete", me)
    K.lier(ob, "Comete")
    mod = ob.modifiers.new("remesh", "REMESH")
    mod.mode = "VOXEL"
    mod.voxel_size = 0.015
    dg = bpy.context.evaluated_depsgraph_get()
    nouveau = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = nouveau
    bpy.data.meshes.remove(me)
    me = nouveau
    me.name = "Comete"

    bm = bmesh.new()
    bm.from_mesh(me)
    for _ in range(3):
        bmesh.ops.smooth_vert(bm, verts=bm.verts, factor=0.5, use_axis_x=True, use_axis_y=True,
                              use_axis_z=True)
    zone_cou = [v for v in bm.verts if _dist_cou(v.co) < 0.50]
    for _ in range(18):
        bmesh.ops.smooth_vert(bm, verts=zone_cou, factor=0.5, use_axis_x=True, use_axis_y=True,
                              use_axis_z=True)
    bm.normal_update()
    verts = list(bm.verts)
    normales = [v.normal.copy() for v in verts]

    def falaises(p):
        """0 = plaine, 1 = falaise."""
        return _lisse(-0.08, 0.16, noise.noise(p * 1.55 + Vector((9, 4, 9))))

    crateres = []
    while len(crateres) < 30:
        v = verts[rng.randrange(len(verts))]
        if _dist_cou(v.co) < 0.55:
            continue
        r = 0.07 + 0.30 * rng.random() ** 2.2
        crateres.append((v.co.copy(), r, r * rng.uniform(0.16, 0.30)))
    co = np.array([v.co[:] for v in verts])
    dh = np.zeros(len(verts))
    for c, r, p in crateres:
        d = np.linalg.norm(co - np.array(c[:]), axis=1) / r
        dh += np.where(d < 1.0, -p * np.minimum(1.0, 2.2 * (1 - d * d)), 0.0)   # fond plat
        dh += 0.30 * p * np.exp(-((d - 1.05) / 0.16) ** 2)

    z_site = max((v.co.z for v in verts if (v.co.xy - ATTERRISSAGE.xy).length < 0.08))
    ETAT["z_site"] = z_site
    for i, v in enumerate(verts):
        p = v.co.copy()
        n = normales[i]
        f = falaises(p)
        lisse_cou = 1.0 - _lisse(0.38, 0.62, _dist_cou(p))
        gros = noise.fractal(p * 1.4 + Vector((3, 1, 8)), 1.0, 2.1, 3) * 0.060
        # falaises : gradins a paroi raide, orientation variable, et blocs fractures
        s = (p.z * 0.95 + p.x * 0.28 + p.y * 0.12) * 6.2 + noise.noise(p * 1.9) * 1.8
        frac = s % 1.0
        gradin = (_lisse(0.0, 0.16, frac) - frac) * 0.115
        w = noise.noise(p * 3.1) * 0.5
        c1 = noise.voronoi(p * 3.4 + Vector((w, w, w)))[0]
        blocs = min(c1[1] - c1[0], 0.20) * 0.19 - 0.025
        arete = (noise.ridged_multi_fractal(p * 3.2 + Vector((2, 7, 1)), 0.9, 2.1, 4, 1.0, 2.0) - 0.9) * 0.030
        rude = gradin + blocs + arete + noise.fractal(p * 12.0, 0.8, 2.0, 4) * 0.014
        plaine = noise.fractal(p * 13.0, 1.0, 2.0, 3) * 0.008 + noise.fractal(p * 4.5, 1.0, 2.0, 3) * 0.010
        total = (gros + dh[i] + plaine + f * rude) * (1.0 - 0.88 * lisse_cou) + plaine * lisse_cou
        # replat autour du site d'atterrissage
        dist = (p.xy - ATTERRISSAGE.xy).length
        t = _lisse(0.32, 0.66, dist) if p.z > z_site - 0.45 else 1.0
        q = p + n * (total * (0.22 + 0.78 * t))
        if t < 1.0 and n.z > 0.5:
            q.z += (z_site - 0.035 + plaine - q.z) * (1 - t) * 0.5
        v.co = q
    bm.normal_update()
    # un seul corps : on retire d'eventuels eclats isoles du remaillage
    restants, iles = set(bm.verts), []
    while restants:
        pile, ile = [restants.pop()], []
        while pile:
            a = pile.pop()
            ile.append(a)
            for e in a.link_edges:
                o = e.other_vert(a)
                if o in restants:
                    restants.remove(o)
                    pile.append(o)
        iles.append(ile)
    iles.sort(key=len, reverse=True)
    for ile in iles[1:]:
        bmesh.ops.delete(bm, geom=ile, context="VERTS")
    bm.to_mesh(me)
    bm.free()
    roche = mat_roche("Roche_cometaire", 0.055)
    ETAT["roche"] = roche
    ETAT["falaises"] = falaises
    me.materials.clear()
    me.materials.append(roche)
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(34))
    ETAT["comete"] = ob
    bm = bmesh.new()
    bm.from_mesh(me)
    ETAT["bvh"] = BVHTree.FromBMesh(bm)
    bm.free()


def _rocher(nom, graine, mat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
    dec = Vector((graine * 7.3, graine * 2.9, graine * 4.1))
    for v in bm.verts:
        d = v.co.normalized()
        k = 1 + 0.55 * noise.noise(d * 1.3 + dec) + 0.25 * noise.noise(d * 3.4 + dec)
        v.co = Vector((d.x * k, d.y * k * 0.85, d.z * k * 0.7))
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return me


def etape_rochers():
    rng = random.Random(67)
    me = ETAT["comete"].data
    modeles = [_rocher(f"Rocher_modele_{i}", i + 1, ETAT["roche"]) for i in range(6)]
    aires = [p.area for p in me.polygons]
    choisis = rng.choices(range(len(aires)), weights=aires, k=1300)
    n = 0
    for idx in choisis:
        p = me.polygons[idx]
        c, nor = p.center.copy(), p.normal.copy()
        if (c.xy - ATTERRISSAGE.xy).length < 0.72 and c.z > ETAT["z_site"] - 0.4:
            continue
        # eboulis dans les zones de falaises ; plaines presque nues, cou lisse
        if _dist_cou(c) < 0.56 or (ETAT["falaises"](c) < 0.5 and rng.random() < 0.86):
            continue
        r = 0.008 + 0.060 * rng.random() ** 3.6
        ob = bpy.data.objects.new(f"Rocher_{n}", modeles[rng.randrange(6)])
        q = nor.to_track_quat("Z", "Y")
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = q @ Matrix.Rotation(rng.random() * 6.28, 4, "Z").to_quaternion()
        ob.location = c - nor * r * 0.22
        ob.scale = (r, r, r)
        K.lier(ob, "Rochers")
        n += 1


def etape_support():
    """Un seul mat sombre, du socle au coeur du grand lobe."""
    m = ETAT["m"]
    noir = K.mat_simple("Acier_noirci", (0.030, 0.031, 0.034), 0.46, 0.9, variation=0.12, grain=45)
    x, y = CORPS.x + 0.12, CY + 0.02
    z = ETAT["bvh"].ray_cast(Vector((x, y, 0.0)), Vector((0, 0, 1)))[0].z
    K.cylindre("Support_mat", (x, y, SOCLE[2] - 0.01), (x, y, z + 0.16), 0.070, noir, n=32)
    K.cylindre("Platine_mat", (x, y, SOCLE[2] - 0.005), (x, y, SOCLE[2] + 0.030), 0.21, noir,
               n=48, biseau=0.008)
    K.cylindre("Bague_mat", (x, y, z - 0.075), (x, y, z - 0.025), 0.095, noir, n=32, biseau=0.008)


# ---------------------------------------------------------------- Rosetta

def etape_rosetta():
    """Maquette de la sonde Rosetta suspendue par deux cables a une solive."""
    m = ETAT["m"]
    rng = random.Random(2004)
    O = ROSETTA
    orr = _mat_or()
    noir = K.mat_simple("Rosetta_isolant", (0.035, 0.036, 0.040), 0.42, 0.6, variation=0.14, grain=24)
    alu = K.mat_simple("Rosetta_alu", (0.72, 0.73, 0.75), 0.36, 1.0, variation=0.10, grain=40)
    blanc = K.mat_simple("Rosetta_blanc", (0.70, 0.70, 0.67), 0.55, variation=0.08, grain=50)
    cellules = [K.mat_simple(f"Rosetta_cellule_{i}", c, r, 0.75, variation=0.05, grain=6) for i, (c, r) in
                enumerate((((0.022, 0.045, 0.135), 0.24), ((0.032, 0.062, 0.175), 0.29),
                           ((0.016, 0.030, 0.095), 0.21)))]

    def P(x, y, z):
        return O + Vector((x, y, z))

    def B(nom, taille, pos, mat, bis=0.006):
        return K.boite("Rosetta_" + nom, taille, pos, mat, bis, col="Rosetta")

    def C(nom, a, b, r, mat, **kw):
        return K.cylindre("Rosetta_" + nom, a, b, r, mat, col="Rosetta", **kw)

    B("corps", (0.40, 0.38, 0.46), O, orr, 0.025)
    B("pont", (0.42, 0.40, 0.035), P(0, 0, 0.235), noir)
    B("base", (0.42, 0.40, 0.035), P(0, 0, -0.235), noir)
    B("flanc", (0.30, 0.025, 0.20), P(0.02, -0.196, -0.09), noir)
    # antenne grand gain sur la face avant, legerement orientee
    axe = Vector((-0.45, -1.0, 0.30)).normalized()
    c = P(-0.06, -0.19, 0.09)
    C("antenne_pied", c, c + axe * 0.09, 0.028, alu)
    C("antenne_disque", c + axe * 0.085, c + axe * 0.130, 0.04, blanc, r2=0.145, n=48)
    C("antenne_tige", c + axe * 0.11, c + axe * 0.27, 0.007, alu, n=10)
    C("antenne_source", c + axe * 0.265, c + axe * 0.295, 0.028, noir)
    for i, (dx, dz) in enumerate(((-0.13, -0.15), (0.02, -0.16), (0.14, -0.13))):
        C(f"instrument{i}", P(dx, -0.20, dz), P(dx, -0.265, dz), 0.033, alu if i != 1 else noir)
    # deux grandes ailes solaires de cinq panneaux, tres allongees
    incl = Matrix.Rotation(math.radians(-12), 4, "X").to_3x3()
    for s in (-1, 1):
        cote = "d" if s > 0 else "g"
        C(f"bras_{cote}", P(s * 0.19, 0, 0), P(s * 0.34, 0, 0), 0.020, alu)
        for k in range(5):
            xc = s * (0.34 + 0.115 + k * 0.236)
            cadre = B(f"aile_{cote}{k}", (0.230, 0.022, 0.36), P(xc, 0, 0), alu, 0.004)
            cadre.rotation_euler.x = math.radians(-12)
            for i in range(3):
                for j in range(5):
                    q = O + Vector((xc, 0, 0)) + incl @ Vector(((i - 1) * 0.072, -0.0135, (j - 2) * 0.068))
                    cel = B(f"cel_{cote}{k}_{i}{j}", (0.067, 0.006, 0.063), q, cellules[rng.randrange(3)], 0)
                    cel.rotation_euler.x = math.radians(-12)
        C(f"longeron_{cote}", P(s * 0.33, 0.012, 0), P(s * 1.52, 0.012, 0), 0.009, alu, n=10)
    # attache visible : anneaux, cables, platine sous la solive
    plafond = SPEC.hauteur - 0.22
    B("platine_plafond", (0.46, 0.14, 0.030), (O.x, O.y, plafond - 0.013), m["metal"])
    acier = K.mat_simple("Cable_acier", (0.55, 0.57, 0.60), 0.32, 1.0)
    for i, dx in enumerate((-0.15, 0.15)):
        C(f"anneau{i}", P(dx, 0, 0.25), P(dx, 0, 0.295), 0.022, alu, biseau=0.004)
        C(f"cable{i}", P(dx, 0, 0.29), (O.x + dx, O.y, plafond - 0.02), 0.0065, acier, n=8)
    B("plaque_nom", (0.56, 0.016, 0.135), P(0, -0.200, -0.315), m["panneau"], 0.004)
    K.texte("Rosetta_nom", "ROSETTA", 0.105, P(0, -0.211, -0.315), m["texte"], col="Textes")


# ---------------------------------------------------------------- Philae

def _mat_or():
    m, nt, b = K.principled("Isolant_dore")
    b.inputs["Base Color"].default_value = (0.78, 0.50, 0.14, 1)
    b.inputs["Metallic"].default_value = 1.0
    b.inputs["Roughness"].default_value = 0.32
    tc = nt.nodes.new("ShaderNodeTexCoord")
    v = nt.nodes.new("ShaderNodeTexVoronoi")
    v.feature = "SMOOTH_F1"
    v.inputs["Scale"].default_value = 34
    nt.links.new(tc.outputs["Object"], v.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.7
    bp.inputs["Distance"].default_value = 0.018
    nt.links.new(v.outputs["Distance"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def _clip(poly, a, b, c):
    """Decoupe un polygone 2D par le demi-plan a*u + b*v <= c."""
    res = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            res.append(p)
        if fp * fq < 0:
            t = fp / (fp - fq)
            res.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return res


def etape_philae():
    rng = random.Random(12)
    bvh = ETAT["bvh"]
    cellules = [K.mat_simple(f"Cellule_{i}", c, r, 0.75, variation=0.06, grain=5) for i, (c, r) in
                enumerate((((0.018, 0.035, 0.105), 0.20), ((0.025, 0.050, 0.140), 0.25),
                           ((0.012, 0.022, 0.070), 0.17)))]
    fil = K.mat_simple("Joint_argent", (0.62, 0.64, 0.68), 0.35, 1.0)
    alu = K.mat_simple("Alu", (0.72, 0.73, 0.75), 0.38, 1.0, variation=0.12, grain=40)
    carbone = K.mat_simple("Carbone", (0.025, 0.026, 0.028), 0.42, 0.3, variation=0.1, grain=60)
    blanc = K.mat_simple("Blanc_mat", (0.65, 0.65, 0.62), 0.6, variation=0.1, grain=50)
    verre = K.mat_simple("Objectif", (0.01, 0.012, 0.02), 0.06, 0.4)
    orr = _mat_or()

    # implantation : trois pieds poses sur la surface (hauteur mesuree par lancer de rayon)
    cx, cy = ATTERRISSAGE.x, ATTERRISSAGE.y
    azimuts = [math.radians(a) for a in (-108, 12, 132)]
    bas = Vector((0, 0, -1))

    def sonde(x, y):
        return bvh.ray_cast(Vector((x, y, 6)), bas)

    pieds = []
    for az in azimuts:
        k = 0.58
        while True:
            h = sonde(cx + k * math.cos(az), cy + k * math.sin(az))
            if (h[0] is not None and h[0].z > ETAT["z_site"] - 0.30) or k <= 0.36:
                break
            k -= 0.03
        pieds.append((h[0], h[1]))
    sous = [sonde(cx + dx, cy + dy)[0] for dx in (-0.25, -0.12, 0, 0.12, 0.25)
            for dy in (-0.25, -0.12, 0, 0.12, 0.25)]
    zsol = max(h.z for h in sous if h)
    z0 = max(zsol + 0.24, sum(p[0].z for p in pieds) / 3 + 0.34)   # dessous de la plateforme
    O = Vector((cx, cy, z0))

    def P(x, y, z):
        return O + Vector((x, y, z))

    def prisme(nom, pts, za, zb, mat, bis=0.008):
        n = len(pts)
        verts = [P(x, y, za) for x, y in pts] + [P(x, y, zb) for x, y in pts]
        faces = [list(range(n))[::-1], [n + i for i in range(n)]]
        faces += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        ob = K.objet_mesh(nom, verts, faces, mat, "Philae")
        if bis:
            md = ob.modifiers.new("biseau", "BEVEL")
            md.width, md.segments = bis, 2
        return ob

    # capot polygonal : faces solaires + une face arriere ouverte
    R = 0.385
    angles = [math.radians(a) for a in (-140, -76, -24, 30, 114, 168)]
    contour = [(R * math.cos(a), R * math.sin(a)) for a in angles]
    za, zb = 0.095, 0.515
    prisme("Philae_plateforme", [(x * 1.05, y * 1.05) for x, y in contour], 0.0, 0.065, orr, 0.012)
    prisme("Philae_equipement", [(x * 0.80, y * 0.80) for x, y in contour], 0.063, za + 0.003, carbone)
    prisme("Philae_capot", contour, za, zb, carbone, 0.012)

    def panneau(nom, origine, U, V, N, poly, pas_u, pas_v):
        """Fond argent + cellules separees, a 3 puis 6 mm du support."""
        def pt(u, v, h):
            return origine + U * u + V * v + N * h

        fond = [pt(u, v, 0.003) for u, v in poly]
        K.objet_mesh(nom + "_fond", fond, [list(range(len(fond)))], fil, "Philae")
        us, vs = [p[0] for p in poly], [p[1] for p in poly]
        nu = max(1, round((max(us) - min(us)) / pas_u))
        nv = max(1, round((max(vs) - min(vs)) / pas_v))
        du, dv = (max(us) - min(us)) / nu, (max(vs) - min(vs)) / nv
        g = 0.0035
        k = 0
        for i in range(nu):
            for j in range(nv):
                u0, v0 = min(us) + i * du + g, min(vs) + j * dv + g
                u1, v1 = u0 + du - 2 * g, v0 + dv - 2 * g
                c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
                for e in range(len(poly)):
                    a, b = poly[e], poly[(e + 1) % len(poly)]
                    ex, ey = b[0] - a[0], b[1] - a[1]
                    lg = math.hypot(ex, ey)
                    nx, ny = ey / lg, -ex / lg
                    c = _clip(c, nx, ny, nx * a[0] + ny * a[1] - 0.006)
                    if len(c) < 3:
                        break
                if len(c) >= 3:
                    vts = [pt(u, v, 0.006) for u, v in c]
                    K.objet_mesh(f"{nom}_c{k}", vts, [list(range(len(vts)))],
                                 cellules[rng.randrange(3)], "Philae")
                    k += 1

    nb = len(contour)
    for i in range(nb):
        a, b = Vector((*contour[i], 0)), Vector((*contour[(i + 1) % nb], 0))
        U = (b - a).normalized()
        N = Vector((U.y, -U.x, 0))
        w = (b - a).length
        milieu = (a + b) / 2
        origine = P(a.x, a.y, za)
        h = zb - za
        if N.y < 0.8:
            panneau(f"Philae_face{i}", origine, U, Vector((0, 0, 1)), N,
                    [(0.018, 0.018), (w - 0.018, 0.018), (w - 0.018, h - 0.018), (0.018, h - 0.018)],
                    0.072, 0.064)
        else:
            # face ouverte : isolant dore
            c = P(milieu.x, milieu.y, (za + zb) / 2) + N * 0.012
            ob = K.boite(f"Philae_baie{i}", (w * 0.86, 0.025, h * 0.84), c, orr, 0.006, col="Philae")
            ob.rotation_euler.z = math.atan2(U.y, U.x)
        for z in (za, zb):
            K.cylindre(f"Philae_arete{i}_{int(z * 100)}", P(a.x, a.y, z), P(b.x, b.y, z), 0.0115, alu,
                       n=12, col="Philae")
        K.cylindre(f"Philae_montant{i}", P(a.x, a.y, za), P(a.x, a.y, zb), 0.0115, alu, n=12,
                   col="Philae")
    panneau("Philae_dessus", P(0, 0, zb), Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1)),
            [(x * 0.95, y * 0.95) for x, y in contour], 0.082, 0.074)

    # cameras sur les aretes avant
    for i, (x, y) in enumerate((contour[0], contour[1])):
        d = Vector((x, y, 0)).normalized()
        base = P(x, y, 0.032)
        K.boite(f"Philae_cam{i}", (0.075, 0.075, 0.06), base + d * 0.035, alu, 0.01, col="Philae")
        K.cylindre(f"Philae_obj{i}", base + d * 0.06, base + d * 0.095, 0.024, verre, col="Philae")
    # antenne parabolique, boitier, antennes fines
    K.cylindre("Philae_mat", P(-0.10, 0.12, zb), P(-0.10, 0.12, zb + 0.20), 0.014, alu, col="Philae")
    K.cylindre("Philae_parabole", P(-0.10, 0.12, zb + 0.195), P(-0.115, 0.095, zb + 0.235), 0.025, blanc,
               r2=0.11, n=40, col="Philae")
    K.cylindre("Philae_source", P(-0.115, 0.095, zb + 0.23), P(-0.135, 0.062, zb + 0.29), 0.007, alu,
               col="Philae")
    K.cylindre("Philae_boitier", P(0.13, 0.08, zb + 0.004), P(0.13, 0.08, zb + 0.075), 0.045, blanc,
               col="Philae", biseau=0.008)
    for i, (dx, dy) in enumerate(((-0.56, 0.34), (0.50, 0.42))):
        K.tube(f"Philae_antenne{i}", [P(dx * 0.35, dy * 0.45, zb - 0.03),
                                      P(dx * 1.25, dy * 1.15, zb + 0.30)], 0.0065, alu, "Philae")
        K.cylindre(f"Philae_antbout{i}", P(dx * 1.23, dy * 1.135, zb + 0.292),
                   P(dx * 1.31, dy * 1.20, zb + 0.325), 0.014, blanc, col="Philae")
    # perche magnetometre
    K.tube("Philae_perche", [P(0.30, -0.05, 0.05), P(0.72, -0.14, 0.11)], 0.009, carbone, "Philae")
    K.boite("Philae_capteur", (0.065, 0.055, 0.055), P(0.735, -0.143, 0.113), orr, 0.012, col="Philae")
    # mecanisme central et foreuse
    K.cylindre("Philae_colonne", P(0, 0, -0.12), P(0, 0, 0.01), 0.065, alu, col="Philae", biseau=0.008)
    K.cylindre("Philae_rotule", P(0, 0, -0.17), P(0, 0, -0.11), 0.095, orr, col="Philae", biseau=0.014)
    K.cylindre("Philae_foreuse", P(0.13, 0.16, 0.0), P(0.13, 0.16, -0.17), 0.03, alu, col="Philae",
               biseau=0.006)

    # train d'atterrissage
    hub = P(0, 0, -0.14)
    for i, (hit, nor) in enumerate(pieds):
        n = nor.normalized().lerp(Vector((0, 0, 1)), 0.45).normalized()
        centre = hit + n * 0.045
        cheville = centre + n * 0.075
        # la barre entre les semelles reste au-dessus de la roche
        r0 = Vector((cheville.x - cx, cheville.y - cy, 0)).normalized()
        axe = Vector((-r0.y, r0.x, 0))
        axe = (axe - n * axe.dot(n)).normalized()
        dessous = [bvh.ray_cast(centre + axe * (0.02 * k) + n * 0.4, -n)[0] for k in range(-6, 7)]
        lever = max([0.0] + [(h - centre).dot(n) + 0.008 for h in dessous
                             if h is not None and (h - centre).dot(n) < 0.12])
        centre, cheville = centre + n * lever, cheville + n * lever
        radial = Vector((cheville.x - cx, cheville.y - cy, 0)).normalized()
        tang = Vector((-radial.y, radial.x, 0))
        genou = hub.lerp(cheville, 0.56) + Vector((0, 0, 0.075)) + radial * 0.02
        K.cylindre(f"Philae_cuisse{i}", hub, genou, 0.025, alu, col="Philae")
        K.cylindre(f"Philae_tibia{i}", genou, cheville, 0.022, alu, col="Philae")
        for s in (-1, 1):
            haut = P(radial.x * 0.24 + tang.x * 0.11 * s, radial.y * 0.24 + tang.y * 0.11 * s, 0.008)
            K.cylindre(f"Philae_hauban{i}_{s}", haut, genou, 0.011, carbone, col="Philae")
        K.cylindre(f"Philae_genou{i}", genou - tang * 0.04, genou + tang * 0.04, 0.034, orr,
                   col="Philae", biseau=0.006)
        K.cylindre(f"Philae_cheville{i}", centre, cheville + n * 0.012, 0.026, carbone, col="Philae")
        t1 = (tang - n * tang.dot(n)).normalized()
        t2 = n.cross(t1)
        K.cylindre(f"Philae_barre{i}", centre + n * 0.02 - t1 * 0.085, centre + n * 0.02 + t1 * 0.085,
                   0.016, alu, col="Philae")
        for s in (-1, 1):
            c = centre + t1 * 0.085 * s
            # semelle posee sur le point le plus haut sous son disque
            hauteurs = []
            for k in range(9):
                a = k * math.pi / 4
                q = c if k == 8 else c + (t1 * math.cos(a) + t2 * math.sin(a)) * 0.05
                h2 = bvh.ray_cast(q + n * 0.4, -n)[0]
                if h2 is not None:
                    d = (h2 - c).dot(n)
                    if -0.15 < d < 0.12:
                        hauteurs.append(d)
            if hauteurs:
                c = c + n * (max(hauteurs) + 0.006)
            K.cylindre(f"Philae_semelle{i}_{s}", c - n * 0.012, c + n * 0.012, 0.062, alu, n=28,
                       col="Philae", biseau=0.005)
            K.tube(f"Philae_attache{i}_{s}", [c, centre + t1 * 0.085 * s + n * 0.02], 0.012, alu,
                   "Philae")
            for k in range(3):
                a = k * 2.094 + 0.4
                q = c + (t1 * math.cos(a) + t2 * math.sin(a)) * 0.038
                K.cylindre(f"Philae_vis{i}_{s}_{k}", q - n * 0.075, q - n * 0.008, 0.001, carbone,
                           r2=0.009, n=10, col="Philae")
    ETAT["philae"] = O


# ---------------------------------------------------------------- mobilier

def etape_mobilier():
    m = ETAT["m"]
    K.banc("Banc_gauche", (-5.45, 1.5, 0), math.radians(90), m)
    K.banc("Banc_droit", (5.45, 1.7, 0), math.radians(-90), m)
    K.cartel_lutrin(
        "Cartel", (2.55, -1.95, 0), math.radians(-20), "2014", "Toucher une comète",
        "Le 12 novembre 2014, Philae, largué par la sonde\n"
        "européenne Rosetta, se pose sur la comète\n"
        "67P/Tchourioumov-Guérassimenko : une première.\n"
        "Il rebondit puis s'immobilise à l'ombre.\n"
        "Il transmet ses mesures pendant environ\n"
        "60 heures.", m, largeur=1.22, haut=0.85, taille_corps=0.0515)
    # table tactile : plateau a 0,78 m sur pied recule (genoux d'un fauteuil)
    tx, ty = -2.30, -1.80
    K.boite("Tactile_plateau", (1.05, 0.72, 0.055), (tx, ty, 0.755), m["bois"], 0.014, col="Mobilier")
    K.boite("Tactile_pied", (0.16, 0.12, 0.73), (tx, ty + 0.22, 0.365), m["metal"], 0.014,
            col="Mobilier")
    K.boite("Tactile_semelle", (0.70, 0.50, 0.025), (tx, ty + 0.12, 0.0125), m["metal"], 0.008,
            col="Mobilier")
    K.boite("Tactile_bandeau", (0.94, 0.030, 0.15), (tx, ty - 0.372, 0.70), m["panneau"], 0.006,
            col="Mobilier")
    K.texte("Tactile_texte", "Comète à toucher", 0.092, (tx, ty - 0.390, 0.70), m["texte"])
    mini = ETAT["comete"].copy()
    mini.data = ETAT["comete"].data.copy()
    mini.name = "Maquette_tactile"
    bronze = K.mat_simple("Bronze_patine", (0.42, 0.27, 0.14), 0.44, 1.0, variation=0.15, grain=22)
    mini.data.materials.clear()
    mini.data.materials.append(bronze)
    co = np.array([v.co[:] for v in mini.data.vertices])
    co = (co - (co.max(0) + co.min(0)) / 2) * 0.23
    co[:, 2] -= co[:, 2].min()
    mini.data.vertices.foreach_set("co", co.astype(np.float32).ravel())
    mini.data.update()
    mini.location = (tx, ty, 0.822)
    K.lier(mini, "Mobilier")
    # berceau : disque sous le point le plus bas de la maquette
    i = int(np.argmin(co[:, 2]))
    K.cylindre("Maquette_assise", (tx + co[i, 0], ty + co[i, 1], 0.78),
               (tx + co[i, 0], ty + co[i, 1], 0.84), 0.065, m["metal"], col="Mobilier", biseau=0.008)


# ---------------------------------------------------------------- lumieres, cameras

def etape_lumieres():
    m = ETAT["m"]
    H = SPEC.hauteur
    o = ETAT["philae"]
    chaud, froid, neutre = (1.0, 0.89, 0.76), (0.50, 0.66, 1.0), (1.0, 0.95, 0.90)

    def spot(nom, pos, cible, w, angle, coul, flou=0.6, rayon=0.05, boitier=True):
        return K.projecteur("L_" + nom, pos, cible, w, angle, coul, flou, rayon,
                            m if boitier else None, H)

    # lumiere principale rasante : laterale, environ 20 degres au-dessus de l'horizontale
    spot("Cle", (-5.45, 0.15, 3.95), (0.10, CY, 1.95), 5200, 34, (1.0, 0.91, 0.80), 0.45, 0.05)
    # contre-jours : lisere de silhouette sur le mur sombre
    spot("Contre_droit", (4.3, 3.9, 4.3), (0.35, CY, 2.1), 2600, 34, froid, 0.5, 0.08, False)
    spot("Contre_gauche", (-3.7, 4.5, 3.9), (-0.6, CY, 1.6), 1500, 34, froid, 0.5, 0.08, False)
    spot("Contre_haut", (0.5, 4.57, 5.6), (0.1, CY, 2.3), 900, 36, froid, 0.6, 0.10, False)
    spot("Philae_haut", (1.9, -2.2, 5.5), tuple(o + Vector((0, 0, 0.15))), 330, 20, neutre, 0.7, 0.06)
    K.lumiere_surface("L_Debouchage", (3.0, -4.0, 1.7), (0.1, CY, 1.9), 76, 1.8, (0.72, 0.80, 1.0))
    K.lumiere_surface("L_Sous_comete", (0.7, CY - 1.20, 0.40), (0.1, CY, 1.5), 14, 0.5, (1.0, 0.72, 0.45))
    spot("Halo", (0.2, 4.2, 5.75), (0.1, 8.0, 2.2), 430, 66, froid, 1.0, 0.15, False)
    spot("Rosetta", (-3.5, -0.9, 5.55), tuple(ROSETTA), 330, 22, neutre, 0.7, 0.08, False)
    # plafond et solives : reflet doux vers le haut
    for i, yy in enumerate((-3.4, 1.15, 5.7)):
        K.lumiere_surface(f"L_Plafond_{i}", (0, yy, H - 0.62), (0, yy, H), 24, 12.0, (0.72, 0.80, 1.0), 0.18)
    # gorges lumineuses : lumiere rasante sur l'enduit des murs
    K.lumiere_surface("L_Gorge_fond", (0, 7.45, H - 0.30), (0, 7.95, 2.6), 105, 13.0, neutre, 0.12)
    for s in (-1, 1):
        ob = K.lumiere_surface(f"L_Gorge_cote{s}", (s * 6.45, 0.0, H - 0.30), (s * 6.95, 0.0, 2.6), 70,
                               0.12, (0.78, 0.84, 1.0), 14.5)
    K.lumiere_surface("L_Pied_mur", (0, 6.9, 0.16), (0, 8.0, 1.4), 22, 12.0, (0.55, 0.70, 1.0), 0.08)
    spot("Socle_zenith", (0.0, -0.6, H - 0.55), (0.0, 0.6, 0.3), 140, 56, neutre, 0.9, 0.12)
    for i, (x, y) in enumerate(((-5.7, -3.2), (5.7, -2.6), (5.7, 7.1))):
        s = -1 if x < 0 else 1
        spot(f"Lavage_{i}", (x, y, H - 0.55), (s * 7.0, y + 0.2, 1.7), 60, 62, neutre, 0.9, 0.10)
    spot("Schema", (-4.9, 5.35, H - 0.6), (-7.0, 5.35, 2.4), 50, 62, froid, 0.9, 0.12)
    spot("Banc_g", (-4.4, 1.5, H - 0.55), (-5.45, 1.5, 0.4), 110, 34, chaud, 0.8, 0.10)
    spot("Banc_d", (4.4, 1.7, H - 0.55), (5.45, 1.7, 0.4), 110, 34, chaud, 0.8, 0.10)
    spot("Cartel", (1.75, -3.0, 4.3), (2.55, -1.95, 0.95), 60, 24, neutre, 0.8, 0.08, False)
    spot("Tactile", (-3.4, -2.5, 4.6), (-2.3, -1.8, 0.9), 130, 22, chaud, 0.8, 0.07)
    K.lumiere_surface("L_Ambiance", (0, -2.0, H - 0.35), (0, -2.0, 0), 45, 5.0, (0.70, 0.78, 1.0))


def etape_cameras():
    sc = bpy.context.scene
    cam = K.camera("Cam_ensemble", (0.25, -7.55, 3.10), (0.25, 1.0), 26.5, 2.28)
    K.camera("Cam_piece", (-0.30, -6.20, 3.35), (-0.45, 1.3), 38.8, 1.969)
    sc.camera = cam


ETAPES = [etape_architecture, etape_trajectoire, etape_socle, etape_comete, etape_rochers, etape_support,
          etape_philae, etape_rosetta, etape_mobilier, etape_lumieres, etape_cameras]
