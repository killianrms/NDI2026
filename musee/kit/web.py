"""Kit web : materiaux exportables en glTF (textures precalculees, aucun node procedural),
textures de carrelage generees, formes de revolution, collisions, groupes cliquables,
cartel accessible, comptage des triangles et export .glb.

Ne modifie rien du kit d'origine : s'utilise a cote (import kit.web as W).
Convention identique au kit : 1 unite = 1 m, Z vers le haut.
"""
import math
import os
import textwrap

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

from . import kit as K

GENERE = os.path.join(K.ASSETS, "_genere")
NOEUDS_GLTF = {"BSDF_PRINCIPLED", "OUTPUT_MATERIAL", "TEX_IMAGE", "NORMAL_MAP", "SEPARATE_COLOR"}


# ---------------------------------------------------------------- couleurs

def lin(srgb):
    """sRGB 0-255 vers lineaire 0-1."""
    c = np.asarray(srgb, np.float64) / 255.0
    return tuple(np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4))


def _vers_lin(a):
    return np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def _vers_srgb(a):
    a = np.clip(a, 0.0, 1.0)
    return np.where(a <= 0.0031308, a * 12.92, 1.055 * np.power(a, 1 / 2.4) - 0.055)


# ---------------------------------------------------------------- images

def _lire(chemin, taille):
    """Pixels bruts (sans conversion de couleur) d'une image, redimensionnee, en float (h, w, 3)."""
    img = bpy.data.images.load(chemin, check_existing=False)
    img.colorspace_settings.name = "Non-Color"
    if tuple(img.size) != (taille, taille):
        img.scale(taille, taille)
    a = np.empty(taille * taille * 4, np.float32)
    img.pixels.foreach_get(a)
    bpy.data.images.remove(img)
    return a.reshape(taille, taille, 4)[..., :3].astype(np.float64)


def _ecrire(a, chemin, qualite=90):
    """Ecrit un tableau (h, w, 3) de valeurs brutes 0-1 en JPEG."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    h, w, _ = a.shape
    img = bpy.data.images.new("_tmp_ecriture", w, h, alpha=False)
    img.colorspace_settings.name = "Non-Color"
    px = np.ones((h, w, 4), np.float32)
    px[..., :3] = np.clip(a, 0, 1)
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw = chemin
    img.file_format = "JPEG"
    sc = bpy.context.scene
    sc.render.image_settings.quality = qualite
    try:
        img.save(filepath=chemin, quality=qualite)
    except TypeError:
        img.save()
    bpy.data.images.remove(img)
    return chemin


def _charger(chemin, couleur):
    img = bpy.data.images.load(chemin, check_existing=True)
    img.reload()
    img.colorspace_settings.name = "sRGB" if couleur else "Non-Color"
    return img


def _normale_depuis_hauteur(h, force, taille_m):
    """Carte de normales OpenGL (Y+) depuis une hauteur en metres ; taille_m = largeur couverte."""
    px = taille_m / h.shape[1]
    gy, gx = np.gradient(h, px)
    n = np.dstack((-gx * force, -gy * force, np.ones_like(h)))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def _melanger_normales(a, b):
    """Combine deux normales encodees (methode whiteout)."""
    na, nb = a * 2 - 1, b * 2 - 1
    n = np.dstack((na[..., 0] + nb[..., 0], na[..., 1] + nb[..., 1], na[..., 2] * nb[..., 2]))
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return n * 0.5 + 0.5


def _normaliser(v, bas=2, haut=98):
    lo, hi = np.percentile(v, bas), np.percentile(v, haut)
    return np.clip((v - lo) / max(hi - lo, 1e-6), 0, 1)


def textures_depuis_asset(nom, asset, taille=1024, couleur=None, contraste=0.6, luminance=None,
                          saturation=1.0, rug=(0.4, 0.8), metal=0.0, normale_inv=False, avec_normale=True):
    """Precalcule base, ORM (R=1, G=rugosite, B=metal) et normales a partir d'un dossier Poly Haven.
    couleur : albedo lineaire cible, module par la luminance de la texture (contraste = exposant).
    Sinon : couleurs d'origine, ramenees a la luminance moyenne voulue."""
    dossier = os.path.join(K.ASSETS, asset)
    d = _vers_lin(_lire(os.path.join(dossier, "diff.jpg"), taille))
    lum = d @ np.array([0.2126, 0.7152, 0.0722])
    moy = max(lum.mean(), 1e-4)
    if couleur is not None:
        base = np.asarray(couleur)[None, None, :] * (np.clip(lum / moy, 0.05, 4.0) ** contraste)[..., None]
    else:
        base = d * ((luminance or moy) / moy)
        if saturation != 1.0:
            g = (base @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
            base = g + (base - g) * saturation
    r = _lire(os.path.join(dossier, "rough.jpg"), taille)[..., 0]
    r = rug[0] + (rug[1] - rug[0]) * _normaliser(r)
    orm = np.dstack((np.ones_like(r), r, np.full_like(r, metal)))
    sortie = os.path.join(GENERE, nom)
    cartes = {"diff": _ecrire(_vers_srgb(base), sortie + "_diff.jpg", 88),
              "orm": _ecrire(orm, sortie + "_orm.jpg", 85)}
    if avec_normale:
        # normales partagees entre materiaux d'un meme asset (une seule image dans le .glb)
        chemin_n = os.path.join(GENERE, f"{asset}_{taille}_nor.jpg")
        n = _lire(os.path.join(dossier, "nor.jpg"), taille)
        if normale_inv:
            n[..., 1] = 1 - n[..., 1]
        cartes["nor"] = _ecrire(n, chemin_n, 90)
    return cartes


def textures_carrelage(nom, taille_m, nx, ny, couleurs, joint_m=0.004, joint_coul=(0.35, 0.33, 0.30),
                       rug_carreau=(0.18, 0.32), rug_joint=0.85, decale=False, bombe=0.0015,
                       taille=1024, asset_detail="concrete_floor_02", graine=3, variation=0.06):
    """Carrelage genere : nx x ny carreaux sur taille_m metres, couleurs = liste de couleurs lineaires
    (damier si 2 couleurs). decale : pose a joints decales (faience metro)."""
    rng = np.random.default_rng(graine)
    v, u = np.mgrid[0:taille, 0:taille] / taille            # v : lignes (bas en haut), u : colonnes
    ligne = np.floor(v * ny).astype(int)
    uu = u * nx + (0.5 * (ligne % 2) if decale else 0.0)
    col = np.floor(uu).astype(int) % nx
    fu, fv = uu - np.floor(uu), v * ny - ligne
    cu, cv = taille_m / nx, taille_m / ny                    # taille d'un carreau (m)
    du = np.minimum(fu, 1 - fu) * cu                         # distance au bord (m)
    dv = np.minimum(fv, 1 - fv) * cv
    dbord = np.minimum(du, dv)
    joint = dbord < joint_m / 2
    # couleur de chaque carreau : damier ou couleur unique, legere variation par carreau
    idx = (col + ligne) % len(couleurs) if len(couleurs) > 1 else np.zeros_like(col)
    pal = np.asarray(couleurs)
    alea = rng.normal(1.0, variation, (ny, nx, 3))
    base = pal[idx] * alea[ligne % ny, col % nx]
    det = _vers_lin(_lire(os.path.join(K.ASSETS, asset_detail, "diff.jpg"), taille))
    lum = det @ np.array([0.2126, 0.7152, 0.0722])
    base *= (np.clip(lum / lum.mean(), 0.3, 3) ** 0.18)[..., None]
    base[joint] = np.asarray(joint_coul) * (np.clip(lum / lum.mean(), 0.3, 3)[joint] ** 0.5)[..., None]
    # hauteur : carreau bombe sur les bords, joint en creux
    pente = np.clip(dbord / 0.006, 0, 1)
    hauteur = bombe * (1 - (1 - pente) ** 2) - joint * 0.0015
    nor = _normale_depuis_hauteur(hauteur, 1.0, taille_m)
    det_n = _lire(os.path.join(K.ASSETS, asset_detail, "nor.jpg"), taille)
    det_n = (det_n - 0.5) * 0.35 + 0.5
    nor = _melanger_normales(nor, det_n)
    r_det = _normaliser(_lire(os.path.join(K.ASSETS, asset_detail, "rough.jpg"), taille)[..., 0])
    r = rug_carreau[0] + (rug_carreau[1] - rug_carreau[0]) * r_det
    r[joint] = rug_joint
    orm = np.dstack((np.ones_like(r), r, np.zeros_like(r)))
    sortie = os.path.join(GENERE, nom)
    return {"diff": _ecrire(_vers_srgb(base), sortie + "_diff.jpg", 88),
            "orm": _ecrire(orm, sortie + "_orm.jpg", 85),
            "nor": _ecrire(nor, sortie + "_nor.jpg", 90)}


# ---------------------------------------------------------------- materiaux

def mat_web(nom, couleur=(0.5, 0.5, 0.5), rugosite=0.5, metal=0.0, cartes=None, tuile=1.0,
            normale=1.0, emission=None, force=0.0, transmission=0.0, ior=1.5, double=False, alpha=1.0):
    """Principled BSDF exportable en glTF. cartes = dict(diff, orm, nor) de fichiers JPEG.
    tuile (m) : taille couverte par la texture ; appliquee aux UV par appliquer_tuiles().
    alpha < 1 : transparence melangee (alphaMode BLEND en glTF), lue par tous les moteurs web,
    contrairement a la transmission (KHR_materials_transmission)."""
    m, nt, b = K.principled(nom)
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    if transmission:
        b.inputs["Transmission Weight"].default_value = transmission
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = force
    if cartes:
        lk = nt.links
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = _charger(cartes["diff"], True)
        t.location = (-700, 300)
        lk.new(t.outputs["Color"], b.inputs["Base Color"])
        if "orm" in cartes:
            o = nt.nodes.new("ShaderNodeTexImage")
            o.image = _charger(cartes["orm"], False)
            o.location = (-700, 0)
            sep = nt.nodes.new("ShaderNodeSeparateColor")
            sep.location = (-400, 0)
            lk.new(o.outputs["Color"], sep.inputs["Color"])
            lk.new(sep.outputs["Green"], b.inputs["Roughness"])
            if metal > 0:
                lk.new(sep.outputs["Blue"], b.inputs["Metallic"])
        if "nor" in cartes:
            n = nt.nodes.new("ShaderNodeTexImage")
            n.image = _charger(cartes["nor"], False)
            n.location = (-700, -300)
            nm = nt.nodes.new("ShaderNodeNormalMap")
            nm.location = (-400, -300)
            nm.inputs["Strength"].default_value = normale
            lk.new(n.outputs["Color"], nm.inputs["Color"])
            lk.new(nm.outputs["Normal"], b.inputs["Normal"])
        m["tuile"] = float(tuile)
    if alpha < 1.0:
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
    if double or transmission or alpha < 1.0:
        m.use_backface_culling = False
    else:
        m.use_backface_culling = True
    if transmission:
        m.surface_render_method = "DITHERED"
    return m


def mat_asset(nom, asset, tuile, taille=1024, normale=1.0, metal=0.0, **kw):
    """Raccourci : textures precalculees depuis un asset Poly Haven, puis mat_web."""
    cartes = textures_depuis_asset(nom, asset, taille, metal=metal, **kw)
    return mat_web(nom, metal=metal, cartes=cartes, tuile=tuile, normale=normale)


def verifier_materiaux():
    """Liste des materiaux contenant des nodes non exportables en glTF."""
    fautes = {}
    for m in bpy.data.materials:
        if not m.node_tree or m.users == 0:
            continue
        mauvais = sorted({n.type for n in m.node_tree.nodes} - NOEUDS_GLTF)
        if mauvais:
            fautes[m.name] = mauvais
    return fautes


# ---------------------------------------------------------------- geometrie

def appliquer_tuiles():
    """Met a l'echelle les UV (en metres) selon la tuile du materiau (une fois par mesh)."""
    vus = set()
    for ob in bpy.data.objects:
        if ob.type != "MESH" or ob.data.name in vus or not ob.data.materials:
            continue
        mat = ob.data.materials[0]
        t = mat.get("tuile") if mat else None
        if not t:
            continue
        me = ob.data
        if not me.uv_layers:
            K.uv_metres(me)
        uv = me.uv_layers[0].data
        a = np.empty(len(uv) * 2, np.float32)
        uv.foreach_get("uv", a)
        uv.foreach_set("uv", a / t)
        vus.add(me.name)


def _finir_mesh(bm, nom, mat, col, angle_vif):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    if angle_vif is not None:
        me.set_sharp_from_angle(angle=math.radians(angle_vif))
    if mat:
        me.materials.append(mat)
    ob = bpy.data.objects.new(nom, me)
    return K.lier(ob, col)


def tour(nom, profil, mat=None, n=32, pos=(0, 0, 0), rot=(0, 0, 0), col="Oeuvres", angle_vif=35,
         donnees=False, echelle_uv=1.0):
    """Surface de revolution autour de Z. profil = [(rayon, z), ...] ; rayon 0 = pole.
    Profil parcouru avec la matiere a gauche (exterieur en montant, interieur en descendant)."""
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    anneaux = []
    for r, z in profil:
        if r < 1e-6:
            anneaux.append(bm.verts.new((0, 0, z)))
        else:
            anneaux.append([bm.verts.new((r * math.cos(2 * math.pi * j / n),
                                          r * math.sin(2 * math.pi * j / n), z)) for j in range(n)])
    s = [0.0]
    for (r0, z0), (r1, z1) in zip(profil, profil[1:]):
        s.append(s[-1] + math.hypot(r1 - r0, z1 - z0))
    rmax = max(r for r, _ in profil) * echelle_uv
    for i in range(len(profil) - 1):
        a, b = anneaux[i], anneaux[i + 1]
        for j in range(n):
            j2 = (j + 1) % n
            u0, u1 = 2 * math.pi * rmax * j / n, 2 * math.pi * rmax * (j + 1) / n
            if isinstance(a, list) and isinstance(b, list):
                vs, uvs = (a[j], a[j2], b[j2], b[j]), ((u0, s[i]), (u1, s[i]), (u1, s[i + 1]), (u0, s[i + 1]))
            elif isinstance(b, list):
                vs, uvs = (a, b[j2], b[j]), (((u0 + u1) / 2, s[i]), (u1, s[i + 1]), (u0, s[i + 1]))
            elif isinstance(a, list):
                vs, uvs = (a[j], a[j2], b), ((u0, s[i]), (u1, s[i]), ((u0 + u1) / 2, s[i + 1]))
            else:
                continue
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            for lp, uv in zip(f.loops, uvs):
                lp[uvl].uv = uv
    if donnees:
        return bm
    ob = _finir_mesh(bm, nom, mat, col, angle_vif)
    ob.location = pos
    ob.rotation_euler = rot
    return ob


def tube_variable(nom, points, rayons, mat, col="Oeuvres", resolution=2, res_u=4):
    """Courbe a section ronde et rayon variable (filet de liquide, cable, spaghetti)."""
    cu = bpy.data.curves.new(nom, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = 1.0
    cu.bevel_resolution = resolution
    cu.resolution_u = res_u
    cu.use_fill_caps = True
    sp = cu.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for i, (p, r) in enumerate(zip(points, rayons)):
        sp.points[i].co = (*p, 1.0)
        sp.points[i].radius = r
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(points))
    ob = bpy.data.objects.new(nom, cu)
    cu.materials.append(mat)
    return K.lier(ob, col)


def galet(nom, centre, rayon, epaisseur, mat, graine=0, irreg=0.35, n=56, frequence=2.2, col="Oeuvres",
          bombe=0.6, etirement=(1.0, 1.0)):
    """Flaque ou tache : contour irregulier, dessus legerement bombe, flancs arrondis."""
    bm = bmesh.new()
    dec = Vector((graine * 7.3, graine * 3.1, 0.5))
    contour = []
    for j in range(n):
        t = 2 * math.pi * j / n
        d = Vector((math.cos(t), math.sin(t), 0))
        k = 1 + irreg * noise.fractal(d * frequence + dec, 0.6, 2.0, 3)
        contour.append((d.x * rayon * k * etirement[0], d.y * rayon * k * etirement[1]))
    anneaux = []
    for f, z in ((1.0, 0.0), (0.985, epaisseur * 0.55), (0.90, epaisseur * 0.92), (0.6, epaisseur)):
        anneaux.append([bm.verts.new((x * f, y * f, z if f < 1 else 0)) for x, y in contour])
    sommet = bm.verts.new((0, 0, epaisseur * (1 + 0.15 * bombe)))
    fond = bm.verts.new((0, 0, 0))
    for a, b in zip(anneaux, anneaux[1:]):
        for j in range(n):
            j2 = (j + 1) % n
            bm.faces.new((a[j], a[j2], b[j2], b[j]))
    for j in range(n):
        j2 = (j + 1) % n
        bm.faces.new((anneaux[-1][j], anneaux[-1][j2], sommet))
        bm.faces.new((anneaux[0][j2], anneaux[0][j], fond))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _finir_mesh(bm, nom, mat, col, 50)
    ob.location = centre
    return ob


def maillage_partage(nom, bm, mat):
    """Mesh unique pour des instances (objets lies a une meme donnee)."""
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40))
    me.materials.append(mat)
    return me


def instance(nom, me, pos, rot=(0, 0, 0), echelle=(1, 1, 1), col="Oeuvres"):
    ob = bpy.data.objects.new(nom, me)
    ob.location = pos
    ob.rotation_euler = rot
    ob.scale = echelle
    return K.lier(ob, col)


def basse_resolution_textes(res=3):
    """Courbes des lettres moins finement echantillonnees (moins de triangles)."""
    for cu in bpy.data.curves:
        if isinstance(cu, bpy.types.TextCurve):
            cu.resolution_u = res
            cu.bevel_depth = 0.0        # le biseau multipliait les triangles des lettres
            cu.bevel_resolution = 0


# ---------------------------------------------------------------- web : groupes, collisions

def grouper(nom, pos, objets):
    """Empty parent (oeuvre cliquable) ; les enfants gardent leur place."""
    e = bpy.data.objects.new(nom, None)
    e.empty_display_type = "CUBE"
    e.empty_display_size = 0.3
    e.location = pos
    K.lier(e, "Oeuvres")
    bpy.context.view_layer.update()
    inv = e.matrix_world.inverted()
    for ob in objets:
        mw = ob.matrix_world.copy()
        ob.parent = e
        ob.matrix_parent_inverse = inv
        ob.matrix_world = mw
    e["cliquable"] = True
    return e


def collision(nom, centre, taille):
    """Boite de collision invisible au rendu (exportee dans le .glb, extras collision=1)."""
    sx, sy, sz = (t / 2 for t in taille)
    v = [(x * sx, y * sy, z * sz) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = bpy.data.meshes.new(nom)
    me.from_pydata(v, [], f)
    ob = bpy.data.objects.new(nom, me)
    ob.location = centre
    ob.display_type = "WIRE"
    ob.hide_render = True
    ob["collision"] = 1
    return K.lier(ob, "Collisions")


# ---------------------------------------------------------------- cartel

def cartel(nom, pos, angle, annee, titre, corps, m, largeur=1.34, haut=1.04, inclinaison=math.radians(40),
           h_centre=1.0, taille_corps=0.0505, car=43, mention="DÉCOUVERTE IMAGINÉE"):
    """Cartel incline, texte sombre sur fond clair (fort contraste), mention de fiction en bandeau.
    angle = rotation Z ; le lecteur est du cote -Y local. Retourne la liste des objets."""
    base = Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, "Z")
    plan = base @ Matrix.Translation((0, 0, h_centre)) @ Matrix.Rotation(inclinaison, 4, "X")
    objs = []

    def poser(ob, mat_local):
        ob.matrix_world = mat_local
        objs.append(ob)
        return ob

    poser(K.boite(nom + "_plaque", (largeur, haut, 0.03), (0, 0, 0), m["cartel"], 0.006, col="Mobilier"), plan)
    poser(K.boite(nom + "_cadre", (largeur + 0.06, haut + 0.06, 0.024), (0, 0, 0), m["bois"], 0.008,
                  col="Mobilier"), plan @ Matrix.Translation((0, 0, -0.02)))
    pied_y = 0.16
    z_haut = h_centre + pied_y * math.tan(inclinaison) - 0.05
    poser(K.boite(nom + "_pied", (0.12, 0.09, z_haut), (0, 0, 0), m["metal"], 0.01, col="Mobilier"),
          base @ Matrix.Translation((0, pied_y + 0.02, z_haut / 2)))
    poser(K.boite(nom + "_semelle", (0.62, 0.42, 0.025), (0, 0, 0), m["metal"], 0.008, col="Mobilier"),
          base @ Matrix.Translation((0, pied_y + 0.02, 0.0125)))
    g = -largeur / 2 + 0.065
    zt = 0.0195            # texte 4,5 mm devant la plaque (evite le z-fighting de biais dans three.js)

    def ligne(suf, txt, taille, x, v, mat, align="LEFT", inter=1.15, haut_aligne=False):
        ob = K.texte(f"{nom}_{suf}", txt, taille, (0, 0, 0), mat, align=align, interligne=inter)
        if haut_aligne:
            ob.data.align_y = "TOP"
        return poser(ob, plan @ Matrix.Translation((x, v, zt)))

    # bandeau de fiction
    yb = haut / 2 - 0.075
    lb = 0.62
    poser(K.boite(nom + "_bandeau", (lb, 0.075, 0.004), (0, 0, 0), m["bandeau"], 0.0, col="Mobilier"),
          plan @ Matrix.Translation((g + lb / 2, yb, 0.0170)))
    ligne("mention", mention, 0.040, g + lb / 2, yb, m["bandeau_texte"], align="CENTER")
    ob = objs[-1]
    ob.matrix_world = plan @ Matrix.Translation((g + lb / 2, yb, 0.0215))
    ligne("annee", annee, 0.118, g, haut / 2 - 0.20, m["encre"])
    ligne("titre", titre, 0.072, g, haut / 2 - 0.305, m["encre"])
    poser(K.boite(nom + "_trait", (largeur - 0.13, 0.008, 0.002), (0, 0, 0), m["bandeau"], col="Mobilier"),
          plan @ Matrix.Translation((0, haut / 2 - 0.36, 0.0152)))
    txt = "\n".join(textwrap.fill(p, car) for p in corps.split("\n"))
    ligne("corps", txt, taille_corps, g, haut / 2 - 0.395, m["encre"], inter=1.17, haut_aligne=True)
    return objs


# ---------------------------------------------------------------- comptage, export

def triangles(exclure_prefixe="col_"):
    dg = bpy.context.evaluated_depsgraph_get()
    total = 0
    for ob in bpy.context.scene.objects:
        if ob.type not in {"MESH", "CURVE", "FONT"} or ob.name.startswith(exclure_prefixe):
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        me.calc_loop_triangles()
        total += len(me.loop_triangles)
        ev.to_mesh_clear()
    return total


def convertir_en_mesh():
    """Remplace courbes et textes par des meshes (meme nom, parent, place, materiaux)."""
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in [o for o in bpy.context.scene.objects if o.type in {"CURVE", "FONT"}]:
        ev = ob.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev, preserve_all_data_layers=True, depsgraph=dg)
        nom, parent, mw, cols = ob.name, ob.parent, ob.matrix_world.copy(), list(ob.users_collection)
        hr = ob.hide_render
        ob.name = nom + "_courbe"
        nv = bpy.data.objects.new(nom, me)
        for c in cols:
            c.objects.link(nv)
        nv.parent = parent
        nv.matrix_world = mw
        nv.hide_render = hr
        bpy.data.objects.remove(ob)
    bpy.context.view_layer.update()


def exporter_glb(chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=chemin, export_format="GLB", export_image_format="JPEG", export_jpeg_quality=88,
        export_image_quality=88, export_extras=True, export_yup=True, export_apply=True,
        export_lights=False, export_cameras=False, export_materials="EXPORT", use_visible=False,
        use_renderable=False, export_tangents=False)
    return os.path.getsize(chemin)


def vers_gltf(p):
    """Coordonnees Blender (Z haut) vers glTF / Three.js (Y haut, -Z devant)."""
    return [round(p[0], 3), round(p[2], 3), round(-p[1], 3)]
