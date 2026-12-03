"""Salle "Les Savants Fous" (decouvertes scientifiques imaginees, 2033 a 2041).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/salle_savants.py
Produit : salles/savants_fous.blend, web/savants_fous.glb, web/savants_fous.json.
Rendus : blender -b musee/salles/savants_fous.blend --python-exit-code 1 -P musee/scripts/render.py --
         --out musee/rendus/savants_fous/it1 --cam ensemble,piece_implant_polyglotte,...

Gabarit du pilote (salle_hasards.py) : 12 x 12 m, sol a 0, porte et sas dans le mur droit (+X), depart en (0, -4,6).
Ambiance : cabinet de savant (boiseries de noyer, parquet, tableau noir, bibliotheques, laiton), murs bleu canard.
Les textures precalculees vont dans assets/_genere_savants (une autre salle peut se construire en parallele).
"""
import json
import math
import os
import random
import shutil
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, RACINE)
import kit as K  # noqa: E402
from kit import web as W  # noqa: E402

W.GENERE = os.path.join(K.ASSETS, "_genere_savants")      # dossier propre a cette salle

BLEND = os.path.join(RACINE, "salles", "savants_fous.blend")
GLB = os.path.join(RACINE, "web", "savants_fous.glb")
JSON = os.path.join(RACINE, "web", "savants_fous.json")

SPEC = K.SalleSpec(largeur=12.0, profondeur=12.0, hauteur=4.2, porte=(3.4, 5.2, 2.7))
H = SPEC.hauteur
YF = SPEC.profondeur / 2
XM = SPEC.largeur / 2
SOCLE = (1.8, 1.3, 0.66)
ZS = SOCLE[2]
XG, XD, YAV, YAR = -2.8, 2.8, -0.9, 3.0
ETAT = {"g": {}}
ROT_X = (math.pi / 2, 0, 0)

OEUVRES = [
    {"id": "oeuvre_implant_polyglotte", "court": "implant_polyglotte", "annee": 2033,
     "titre": "L'Implant Polyglotte", "pos": (XG, YAV),
     "cartel": ("En 2033, une neurologue et un linguiste glissent derrière l'oreille une puce grosse comme "
                "un grain de riz. Elle traduit chaque langue à mesure qu'on l'entend : deux inconnus "
                "discutent enfin sans interprète, chacun dans sa langue.")},
    {"id": "oeuvre_photosynthese_artificielle", "court": "photosynthese_artificielle", "annee": 2035,
     "titre": "La Photosynthèse Artificielle", "pos": (XG, YAR),
     "cartel": ("En 2035, des chimistes fabriquent une feuille qui imite les plantes. Elle capte la "
                "lumière et le gaz carbonique de l'air, rejette de l'oxygène et produit assez "
                "d'énergie pour alimenter une maison.")},
    {"id": "oeuvre_vaccin_universel", "court": "vaccin_universel", "annee": 2037,
     "titre": "Le Vaccin Universel", "pos": (XD, YAR),
     "cartel": ("En 2037, des immunologistes mettent au point une seule injection qui apprend au corps "
                "à reconnaître des familles entières de virus, même ceux qui n'existent pas encore. "
                "Ses inventeurs l'offrent à tous les pays.")},
    {"id": "oeuvre_implant_memoire", "court": "implant_memoire", "annee": 2041,
     "titre": "L'Implant de Mémoire", "pos": (XD, YAV),
     "cartel": ("En 2041, un implant aide les personnes qui perdent leurs souvenirs à les retrouver. "
                "Il ne lit et n'enregistre rien à leur insu : chacun reste seul maître de ce qu'il "
                "garde et de ce qu'il oublie.")},
]
PAR_COURT = {oe["court"]: oe for oe in OEUVRES}

# contacts voulus (emboitements constructifs), pour le controle des interpenetrations
ATTENDUS = [("Buste", "Buste"), ("Implant", "Buste"), ("Implant", "Implant"), ("Bulle", "Bulle"),
            ("Tige_bulle", "Bulle"), ("Tige_bulle", "Pied_bulle"),
            ("Fiole", "Fiole"), ("Eau", "Tige"), ("Eau", "Fiole"), ("Oxygene", "Eau"), ("Tige", "Fiole_support"),
            ("Tige", "Feuille"), ("Nervure", "Tige"), ("Nervure", "Feuille"), ("Nervure", "Nervure"), ("Soleil", "Soleil"),
            ("Maison", "Maison"), ("Cable", "Fiole"), ("Cable", "Maison"),
            ("Seringue", "Seringue"), ("Seringue", "Berceau"), ("Goutte", "Seringue"),
            ("Virus", "Virus"), ("Phage", "Phage"),
            ("Puce", "Puce"), ("Patte", "Puce"), ("Fibre", "Puce"), ("Fibre", "Cerveau"), ("Fibre", "Fibre"),
            ("Cerveau", "Cerveau"), ("Trepied", "Cerveau"), ("Trepied", "Trepied"),
            ("Souvenir", "Souvenir"), ("Cartel", "Cartel"), ("Banc", "Banc"), ("Biblio", "Biblio")]


# ---------------------------------------------------------------- utilitaires

def placer(ob, M):
    ob.matrix_world = M @ ob.matrix_basis
    return ob


def appliquer(ob):
    """Applique les modificateurs (le mesh evalue remplace le mesh d'origine)."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    vieux = ob.data
    ob.modifiers.clear()
    ob.data = me
    if vieux.users == 0:
        bpy.data.meshes.remove(vieux)
    return ob


def lisser(ob, angle=None):
    for p in ob.data.polygons:
        p.use_smooth = True
    if angle:
        ob.data.set_sharp_from_angle(angle=math.radians(angle))


def boite(nom, taille, pos, mat, biseau=0.0, rot=(0, 0, 0), col="Oeuvres"):
    return K.boite(nom, taille, pos, mat, biseau, rot, col=col)


def cyl(nom, p0, p1, r, mat, r2=None, n=24, biseau=0.0, col="Oeuvres"):
    return K.cylindre(nom, p0, p1, r, mat, r2=r2, n=n, col=col, biseau=biseau)


def sphere(nom, centre, r, mat, echelle=(1, 1, 1), seg=(24, 12), col="Oeuvres"):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg[0], v_segments=seg[1], radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * r * echelle[0], v.co.y * r * echelle[1], v.co.z * r * echelle[2]))
    ob = W._finir_mesh(bm, nom, mat, col, None)
    ob.location = centre
    return ob


def ellipsoides_union(nom, liste, voxel, lissage, decim, mat, coupe_z=None):
    """Union lissee d'ellipsoides (remaillage voxel puis lissage) : formes organiques sans couture."""
    bm = bmesh.new()
    for c, r in liste:
        res = bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
        for v in res["verts"]:
            v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    ob = K.lier(bpy.data.objects.new(nom, me), "Oeuvres")
    md = ob.modifiers.new("vox", "REMESH")
    md.mode = "VOXEL"
    md.voxel_size = voxel
    sm = ob.modifiers.new("lisse", "SMOOTH")
    sm.factor = 0.6
    sm.iterations = lissage
    if decim:
        dc = ob.modifiers.new("dec", "DECIMATE")
        dc.ratio = decim
    appliquer(ob)
    if coupe_z is not None:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, coupe_z),
                               plane_no=(0, 0, 1), clear_inner=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        for v in bm.verts:
            v.co.z -= coupe_z
        bm.to_mesh(ob.data)
        bm.free()
    lisser(ob)
    for p in ob.data.polygons:
        if p.normal.z < -0.99:
            p.use_smooth = False
    ob.data.materials.append(mat)
    return ob


def bvh_monde(obs):
    verts, polys = [], []
    for ob in obs:
        mw = ob.matrix_world
        base = len(verts)
        verts += [mw @ v.co for v in ob.data.vertices]
        polys += [[base + i for i in p.vertices] for p in ob.data.polygons]
    return BVHTree.FromPolygons(verts, polys)


def plaque_image(nom, larg, haut, ep, mat, col="Oeuvres"):
    """Plaque dont la face avant (-Y) porte toute l'image (UV 0-1)."""
    x, y, z = larg / 2, ep / 2, haut / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, -y, z), (-x, -y, z), (-x, y, -z), (x, y, -z), (x, y, z), (-x, y, z)]
    f = [(0, 1, 2, 3), (5, 4, 7, 6), (4, 0, 3, 7), (1, 5, 6, 2), (3, 2, 6, 7), (4, 5, 1, 0)]
    uv = [[(0, 0), (1, 0), (1, 1), (0, 1)]] + [[(0, 0), (0, 0), (0, 0), (0, 0)]] * 5
    return K.objet_mesh(nom, v, f, mat, col, uvs=uv)


# ---------------------------------------------------------------- textures generees

def _sortie(nom):
    return os.path.join(W.GENERE, nom)


def textures_parquet(nom, taille_m=2.4, n_col=16, taille=2048, graine=5):
    """Parquet a l'anglaise : lames de 15 cm dans le sens du fil, decalees, teinte variable par lame."""
    rng = np.random.default_rng(graine)
    dossier = os.path.join(K.ASSETS, "fine_grained_wood")
    d = W._vers_lin(W._lire(os.path.join(dossier, "diff.jpg"), taille))
    r = W._lire(os.path.join(dossier, "rough.jpg"), taille)[..., 0]
    nr = W._lire(os.path.join(dossier, "nor.jpg"), taille)
    v, u = np.mgrid[0:taille, 0:taille]
    w = taille // n_col
    col = np.minimum(u // w, n_col - 1)
    k = rng.integers(2, 4, n_col)
    dec = rng.integers(0, taille, n_col)
    vv = (v + dec[col]) % taille
    idx = (vv * k[col]) // taille
    lame = col * 4 + idx
    nl = n_col * 4
    su, sv = rng.integers(0, taille, nl), rng.integers(0, taille, nl)
    teinte = rng.normal(1.0, 0.10, nl)
    U, V = (u + su[lame]) % taille, (v + sv[lame]) % taille
    base = d[V, U]
    lum = base @ np.array([0.2126, 0.7152, 0.0722])
    base = base * (0.115 / lum.mean()) * np.array([1.10, 1.0, 0.86])[None, None, :]
    base *= teinte[lame][..., None]
    fu = u - col * w
    du = np.minimum(fu, w - 1 - fu).astype(np.float64)
    Lp = taille / k[col]
    lv = (vv * k[col] % taille) / k[col]
    dv = np.minimum(lv, Lp - lv)
    dist = np.minimum(du, dv)
    joint = dist < 1.0
    base[joint] *= 0.25
    rug = 0.30 + 0.28 * W._normaliser(r[V, U])
    rug[joint] = 0.85
    h = -0.0008 * np.clip(1 - dist / 2.5, 0, 1)
    nor = W._melanger_normales(W._normale_depuis_hauteur(h, 1.0, taille_m), (nr[V, U] - 0.5) * 0.7 + 0.5)
    orm = np.dstack((np.ones_like(rug), rug, np.zeros_like(rug)))
    s = _sortie(nom)
    return {"diff": W._ecrire(W._vers_srgb(base), s + "_diff.jpg", 88),
            "orm": W._ecrire(orm[::2, ::2], s + "_orm.jpg", 85),
            "nor": W._ecrire(nor[::2, ::2], s + "_nor.jpg", 90)}


def textures_feuille(nom, taille=1024, n=12):
    """Feuille artificielle : cellules photosensibles vertes separees par un fin quadrillage clair."""
    rng = np.random.default_rng(2)
    v, u = np.mgrid[0:taille, 0:taille] / taille
    fu, fv = (u * n) % 1, (v * n) % 1
    d = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv))
    ligne = d < 0.04
    var = rng.normal(1, 0.07, (n, n))
    ci = (np.floor(v * n).astype(int) % n, np.floor(u * n).astype(int) % n)
    det = W._vers_lin(W._lire(os.path.join(K.ASSETS, "concrete_floor_02", "diff.jpg"), taille))
    lum = det @ np.array([0.2126, 0.7152, 0.0722])
    base = np.asarray(W.lin((40, 118, 54)))[None, None, :] * var[ci][..., None]
    base = base * (0.80 + 0.35 * np.clip(d / 0.5, 0, 1))[..., None] * (np.clip(lum / lum.mean(), 0.3, 3) ** 0.12)[..., None]
    base[ligne] = np.asarray(W.lin((176, 204, 170)))
    rr = W._normaliser(W._lire(os.path.join(K.ASSETS, "concrete_floor_02", "rough.jpg"), taille)[..., 0])
    rug = 0.2 + 0.14 * rr
    rug[ligne] = 0.45
    h = 0.0004 * np.clip(1 - d / 0.04, 0, 1)
    nor = W._normale_depuis_hauteur(h, 1.0, 0.3)
    orm = np.dstack((np.ones_like(rug), rug, np.zeros_like(rug)))
    s = _sortie(nom)
    return {"diff": W._ecrire(W._vers_srgb(base), s + "_diff.jpg", 88),
            "orm": W._ecrire(orm, s + "_orm.jpg", 85), "nor": W._ecrire(nor, s + "_nor.jpg", 90)}


def texture_photo(nom, scene, taille=256):
    """Petite photo de souvenir dessinee (valeurs sRGB)."""
    v, u = np.mgrid[0:taille, 0:taille] / taille
    img = np.zeros((taille, taille, 3))

    def peindre(masque, c):
        img[masque] = c

    if scene == "plage":
        t = np.clip((v - 0.45) / 0.55, 0, 1)[..., None]
        img[:] = np.array([0.88, 0.92, 0.95]) * (1 - t) + np.array([0.45, 0.68, 0.92]) * t
        peindre((u - 0.7) ** 2 + (v - 0.72) ** 2 < 0.09 ** 2, (1.0, 0.86, 0.38))
        peindre((v < 0.45) & (v >= 0.28), (0.16, 0.46, 0.66))
        peindre(v < 0.28 + 0.02 * np.sin(u * 9), (0.93, 0.83, 0.62))
    elif scene == "maison":
        img[:] = (0.62, 0.80, 0.95)
        peindre(v < 0.36 + 0.07 * np.sin(u * 3 + 0.5), (0.36, 0.64, 0.30))
        peindre((u > 0.34) & (u < 0.66) & (v > 0.30) & (v < 0.55), (0.96, 0.93, 0.86))
        peindre((v >= 0.55) & (v < 0.74) & (np.abs(u - 0.5) < (0.74 - v) / 0.19 * 0.2), (0.72, 0.24, 0.18))
        peindre((u > 0.46) & (u < 0.54) & (v > 0.30) & (v < 0.43), (0.42, 0.28, 0.18))
        peindre((np.abs(u - 0.39) < 0.03) & (np.abs(v - 0.47) < 0.03), (0.98, 0.82, 0.40))
        peindre((np.abs(u - 0.61) < 0.03) & (np.abs(v - 0.47) < 0.03), (0.98, 0.82, 0.40))
    else:
        t = np.clip(v, 0, 1)[..., None]
        img[:] = np.array([0.98, 0.78, 0.55]) * (1 - t) + np.array([0.62, 0.55, 0.78]) * t
        peindre(v < 0.25, (0.40, 0.55, 0.26))
        peindre((np.abs(u - 0.5) < 0.035) & (v >= 0.24) & (v < 0.5), (0.40, 0.27, 0.15))
        peindre((u - 0.5) ** 2 + ((v - 0.62) * 1.1) ** 2 < 0.2 ** 2, (0.22, 0.50, 0.22))
    img = img * 0.88 + 0.06
    return {"diff": W._ecrire(img, _sortie(nom) + "_diff.jpg", 90)}


# ---------------------------------------------------------------- materiaux

def etape_materiaux():
    shutil.rmtree(W.GENERE, ignore_errors=True)
    lin = W.lin
    m = {}
    m["mur"] = W.mat_asset("Mur_canard", "plastered_wall_04", 1.5, couleur=lin((56, 104, 110)), contraste=1.2,
                           rug=(0.42, 0.95), normale=2.6)
    m["plafond"] = W.mat_asset("Plafond_gris", "plastered_wall_04", 1.5, couleur=lin((92, 104, 104)),
                               contraste=1.1, rug=(0.5, 0.95), normale=2.0)
    m["sol"] = W.mat_web("Parquet_chene", cartes=textures_parquet("Parquet_chene"), tuile=2.4, normale=1.0)
    m["socle"] = W.mat_asset("Socle_noyer", "fine_grained_wood", 0.7, luminance=0.055, saturation=1.05,
                             rug=(0.28, 0.55), normale=0.6)
    m["bois"] = W.mat_asset("Bois_noyer", "fine_grained_wood", 0.6, luminance=0.08, saturation=1.1,
                            rug=(0.30, 0.60), normale=0.6)
    m["metal"] = W.mat_asset("Fer_patine", "concrete_floor_02", 0.6, couleur=(0.045, 0.045, 0.047), contraste=0.35,
                             rug=(0.32, 0.62), metal=1.0, avec_normale=False, taille=512)
    m["laiton"] = W.mat_asset("Laiton", "concrete_floor_02", 0.5, couleur=(0.78, 0.56, 0.28), contraste=0.12,
                              rug=(0.18, 0.36), metal=1.0, avec_normale=False, taille=512)
    m["lisere"] = W.mat_web("Lisere_cyan", (0.02, 0.04, 0.04), 0.5, emission=lin((124, 230, 214)), force=1.4)
    m["craie"] = W.mat_web("Craie", lin((236, 234, 222)), 0.95)
    m["ardoise"] = W.mat_asset("Ardoise", "plastered_wall_04", 1.2, couleur=lin((40, 50, 47)), contraste=0.55,
                               rug=(0.72, 0.95), normale=0.5)
    m["cartel"] = W.mat_asset("Cartel_papier", "plastered_wall_04", 1.0, couleur=lin((240, 233, 216)),
                              contraste=0.12, rug=(0.6, 0.8), normale=0.25, taille=512)
    m["encre"] = W.mat_web("Encre", (0.012, 0.016, 0.018), 0.55)
    m["panneau"] = W.mat_web("Retrait_sombre", (0.012, 0.016, 0.018), 0.6)
    m["bandeau"] = W.mat_web("Bandeau_canard", lin((22, 88, 96)), 0.35)
    m["bandeau_texte"] = W.mat_web("Texte_creme", lin((250, 244, 230)), 0.5)
    m["texte_laiton"] = W.mat_web("Lettres_laiton", (0.80, 0.58, 0.30), 0.3, 1.0)
    m["dalle"] = W.mat_web("Verriere_lumineuse", (0.9, 0.92, 0.9), 0.5, emission=(0.92, 0.96, 1.0), force=4.0)
    cuirs = [(112, 30, 34), (34, 70, 52), (30, 44, 82), (150, 104, 44), (70, 44, 30), (28, 28, 30), (96, 70, 110)]
    m["cuirs"] = [W.mat_web(f"Cuir_{i}", lin(c), 0.5 + 0.06 * (i % 3)) for i, c in enumerate(cuirs)]
    ETAT["m"] = m

    o = {}
    o["platre"] = W.mat_asset("Buste_porcelaine", "plastered_wall_04", 0.5, couleur=lin((236, 232, 224)),
                              contraste=0.2, rug=(0.30, 0.55), normale=0.25, taille=512)
    o["or"] = W.mat_web("Or", (1.0, 0.77, 0.34), 0.22, 1.0)
    o["cyan"] = W.mat_web("Lumiere_cyan", (0.1, 0.6, 0.6), 0.3, emission=lin((110, 240, 225)), force=6.0)
    o["rouge"] = W.mat_web("Email_rouge", lin((206, 52, 44)), 0.28)
    o["jaune"] = W.mat_web("Email_jaune", lin((240, 190, 50)), 0.28)
    o["bleu"] = W.mat_web("Email_bleu", lin((40, 96, 196)), 0.28)
    o["blanc"] = W.mat_web("Email_blanc", lin((246, 244, 238)), 0.35)
    o["sombre"] = W.mat_web("Texte_sombre", (0.02, 0.02, 0.025), 0.5)
    o["verre"] = W.mat_web("Verre_labo", (0.80, 0.90, 0.92), 0.03, alpha=0.16)
    o["eau"] = W.mat_web("Eau", (0.45, 0.70, 0.66), 0.04, alpha=0.30)
    o["bulle"] = W.mat_web("Bulle_oxygene", (0.92, 0.97, 1.0), 0.05, alpha=0.55)
    o["feuille"] = W.mat_web("Feuille_solaire", cartes=textures_feuille("Feuille_solaire"), tuile=0.3, normale=1.0)
    o["argent"] = W.mat_web("Nervure_argent", (0.92, 0.93, 0.95), 0.18, 1.0)
    o["tige"] = W.mat_web("Tige", lin((80, 130, 70)), 0.4)
    o["soleil"] = W.mat_web("Soleil", (1.0, 0.85, 0.4), 0.4, emission=(1.0, 0.78, 0.30), force=12.0)
    o["fenetre"] = W.mat_web("Fenetre_allumee", (1.0, 0.8, 0.5), 0.4, emission=(1.0, 0.72, 0.38), force=5.0)
    o["toit"] = W.mat_web("Tuile", lin((150, 62, 46)), 0.6)
    o["facade"] = W.mat_web("Facade", lin((236, 226, 206)), 0.7)
    o["cable"] = W.mat_web("Cable_noir", (0.018, 0.018, 0.02), 0.42)
    o["plastique"] = W.mat_web("Plastique_blanc", lin((240, 240, 236)), 0.25)
    o["caoutchouc"] = W.mat_web("Caoutchouc", (0.02, 0.02, 0.022), 0.6)
    o["liquide"] = W.mat_web("Vaccin_bleu", lin((50, 150, 240)), 0.06, emission=(0.15, 0.55, 1.0), force=0.8)
    o["embout"] = W.mat_web("Embout_bleu", lin((60, 130, 220)), 0.3)
    o["inox"] = W.mat_asset("Inox", "concrete_floor_02", 0.5, couleur=(0.80, 0.79, 0.77), contraste=0.10,
                            rug=(0.12, 0.28), metal=1.0, avec_normale=False, taille=512)
    o["graduation"] = W.mat_web("Graduation", lin((20, 50, 110)), 0.5)
    o["virus_rouge"] = W.mat_web("Virus_rouge", lin((200, 60, 60)), 0.4)
    o["virus_pointe"] = W.mat_web("Virus_pointes", lin((240, 150, 90)), 0.35)
    o["virus_vert"] = W.mat_web("Virus_vert", lin((90, 180, 100)), 0.35)
    o["virus_violet"] = W.mat_web("Virus_violet", lin((140, 100, 200)), 0.3, 0.3)
    o["cerveau"] = W.mat_asset("Cerveau_rose", "plastered_wall_04", 0.3, couleur=lin((226, 148, 156)),
                               contraste=0.3, rug=(0.3, 0.55), normale=0.4, taille=512)
    o["puce"] = W.mat_asset("Puce_epoxy", "concrete_floor_02", 0.4, couleur=(0.018, 0.020, 0.024), contraste=0.3,
                            rug=(0.28, 0.5), normale=0.3, taille=512)
    for i, sc in enumerate(("plage", "maison", "arbre")):
        o[f"photo{i}"] = W.mat_web(f"Photo_{sc}", rugosite=0.3, cartes=texture_photo(f"Photo_{sc}", sc), tuile=1.0)
    ETAT["o"] = o


# ---------------------------------------------------------------- architecture

def boiserie(nom, a, b, n):
    """Lambris de noyer (fond, panneaux en relief, cimaise) le long d'un mur, de a a b ; n vers la salle."""
    m = ETAT["m"]
    a, b, n = Vector((a[0], a[1], 0)), Vector((b[0], b[1], 0)), Vector((n[0], n[1], 0))
    L = (b - a).length
    u = (b - a) / L
    ang = math.atan2(u.y, u.x)
    z0, z1 = 0.108, 1.0

    def piece(suf, t0, t1, zb, zh, e0, e1, bis):
        c = a + u * ((t0 + t1) / 2) + n * ((e0 + e1) / 2)
        c.z = (zb + zh) / 2
        K.boite(f"{nom}_{suf}", (t1 - t0, e1 - e0, zh - zb), c, m["bois"], bis, rot=(0, 0, ang), col="Architecture")

    piece("fond", 0, L, z0, z1, 0, 0.018, 0.0)
    piece("cimaise", 0, L, z1, z1 + 0.045, 0, 0.05, 0.008)
    npan = max(1, round(L / 1.0))
    lp = L / npan
    for i in range(npan):
        piece(f"panneau{i}", i * lp + 0.07, (i + 1) * lp - 0.07, 0.22, 0.88, 0.018, 0.032, 0.008)


def etape_architecture():
    m = ETAT["m"]
    K.construire_salle(SPEC, materiaux=m)
    n = int(SPEC.profondeur // 2.2)
    for i in range(n):
        yy = -YF + (i + 0.5) * SPEC.profondeur / n
        for j, xx in enumerate((-4.6, -1.8, 1.8, 4.6)):
            K.boite(f"Rail_attache_{i}_{j}", (0.08, 0.10, 0.05), (xx * SPEC.largeur / 14, yy, H - 0.235),
                    m["metal"], col="Architecture")
    p0, p1, ph = SPEC.porte
    boiserie("Lambris_fond", (-3.9, YF), (3.9, YF), (0, -1))
    boiserie("Lambris_gauche", (-XM, -YF + 0.03), (-XM, YF - 0.03), (1, 0))
    boiserie("Lambris_droit_a", (XM, -YF + 0.03), (XM, p0 - 0.06), (-1, 0))
    boiserie("Lambris_droit_b", (XM, p1 + 0.06), (XM, YF - 0.03), (-1, 0))
    K.main_courante("MC_gauche", (-XM + 0.018, -5.6, 0), (-XM + 0.018, 5.4, 0), (1, 0, 0), m)
    K.main_courante("MC_droite", (XM - 0.018, -5.6, 0), (XM - 0.018, p0 - 0.25, 0), (-1, 0, 0), m)
    # verriere au plafond, entre les solives
    for i, yy in enumerate((-3.6, -1.2, 1.2, 3.6)):
        K.boite(f"Verriere_{i}_cadre", (2.5, 0.68, 0.04), (0, yy, H - 0.02), m["laiton"], 0.006, col="Architecture")
        K.boite(f"Verriere_{i}", (2.4, 0.58, 0.012), (0, yy, H - 0.044), m["dalle"], col="Architecture")
        for j, xx in enumerate((-0.6, 0.0, 0.6)):
            K.boite(f"Verriere_{i}_meneau{j}", (0.02, 0.58, 0.01), (xx, yy, H - 0.055), m["laiton"],
                    col="Architecture")
    # signaletique
    K.texte("Suite", "Salle suivante  →", 0.24, (XM - 0.004, (p0 + p1) / 2, ph + 0.34), m["bandeau_texte"],
            rot=(math.pi / 2, 0, -math.pi / 2), relief=0.004)
    K.texte("Et_si", "Et si… ?", 0.46, (XM - 0.02, 0.7, 2.62), m["texte_laiton"],
            rot=(math.pi / 2, 0, -math.pi / 2), relief=0.02)
    K.texte("Et_si_sous", "Toute découverte commence par une question.", 0.13, (XM - 0.0085, 0.7, 2.18),
            m["bandeau_texte"], rot=(math.pi / 2, 0, -math.pi / 2), relief=0.004)


def etape_tableau():
    """Grand tableau noir du mur du fond : titre, mention de fiction, frise des quatre annees, croquis."""
    m = ETAT["m"]
    zb, zh, lg = 1.32, 3.48, 5.0
    zc = (zb + zh) / 2
    yb = YF - 0.0125
    K.boite("Tableau", (lg, 0.025, zh - zb), (0, yb, zc), m["ardoise"], col="Architecture")
    for nom, taille, pos in (("haut", (lg + 0.12, 0.045, 0.06), (0, YF - 0.0225, zh + 0.03)),
                             ("bas", (lg + 0.12, 0.045, 0.06), (0, YF - 0.0225, zb - 0.03)),
                             ("g", (0.06, 0.045, zh - zb), (-lg / 2 - 0.03, YF - 0.0225, zc)),
                             ("d", (0.06, 0.045, zh - zb), (lg / 2 + 0.03, YF - 0.0225, zc))):
        K.boite("Tableau_cadre_" + nom, taille, pos, m["bois"], 0.006, col="Architecture")
    K.boite("Tableau_rebord", (lg - 0.4, 0.09, 0.022), (0, YF - 0.045 - 0.045, zb - 0.06 - 0.011), m["bois"], 0.004,
            col="Architecture")
    zr = zb - 0.06
    for i, (x, a) in enumerate(((-1.6, 0.2), (-1.45, -0.1), (1.2, 0.05))):
        c = Vector((x, YF - 0.09, zr + 0.0065))
        d = Vector((math.cos(a), math.sin(a) * 0.3, 0)) * 0.035
        K.cylindre(f"Craie_baton_{i}", c - d, c + d, 0.006, m["craie"], n=10, col="Architecture")
    K.boite("Brosse_bois", (0.16, 0.055, 0.03), (1.6, YF - 0.09, zr + 0.015), m["bois"], 0.004, col="Architecture")
    K.boite("Brosse_feutre", (0.16, 0.055, 0.012), (1.6, YF - 0.09, zr + 0.036), m["ardoise"], 0.003,
            col="Architecture")
    yt = YF - 0.025 - 0.006        # textes : 4,5 mm devant l'ardoise
    craie = m["craie"]
    K.texte("Titre", "Les Savants Fous", 0.40, (0, yt, 3.05), craie, relief=0.0015)
    K.texte("Sous_titre", "Découvertes scientifiques  ·  2033 → 2041", 0.16, (0, yt, 2.74), craie, relief=0.0015)
    K.texte("Fiction", "Toutes les découvertes de cette salle sont imaginées.", 0.13, (0, yt, 2.53), craie,
            relief=0.0015)
    yl = YF - 0.025 - 0.0045 - 0.0015
    K.boite("Frise_trait", (4.2, 0.003, 0.012), (0, yl, 2.27), craie, col="Textes")
    noms = ("L'Implant\nPolyglotte", "La Photosynthèse\nArtificielle", "Le Vaccin\nUniversel",
            "L'Implant\nde Mémoire")
    for i, (oe, nm) in enumerate(zip(OEUVRES, noms)):
        x = -1.8 + 1.2 * i
        K.cylindre(f"Frise_point_{i}", (x, yl + 0.0015, 2.27), (x, yl - 0.0015, 2.27), 0.03, craie, n=20,
                   col="Textes")
        K.texte(f"Frise_annee_{i}", str(oe["annee"]), 0.20, (x, yt, 2.06), craie, relief=0.0015)
        ob = K.texte(f"Frise_nom_{i}", nm, 0.088, (x, yt, 1.92), craie, relief=0.0015)
        ob.data.align_y = "TOP"
    # croquis a la craie : cycle du benzene a gauche, atome a droite
    yc = YF - 0.025 - 0.0045 - 0.004

    def trait(nom, pts, cyclique=False):
        K.tube(nom, [(p[0], yc, p[1]) for p in pts], 0.004, craie, col="Textes", cyclique=cyclique)

    cx, cz = -2.12, 3.02
    trait("Croquis_hexagone", [(cx + 0.17 * math.cos(math.radians(30 + 60 * k)),
                                cz + 0.17 * math.sin(math.radians(30 + 60 * k))) for k in range(6)], True)
    trait("Croquis_cercle", [(cx + 0.095 * math.cos(2 * math.pi * k / 20), cz + 0.095 * math.sin(2 * math.pi * k / 20))
                             for k in range(20)], True)
    cx = 2.12
    for j, a in enumerate((0, 60, 120)):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts = []
        for k in range(28):
            t = 2 * math.pi * k / 28
            x, z = 0.21 * math.cos(t), 0.075 * math.sin(t)
            pts.append((cx + x * ca - z * sa, cz + x * sa + z * ca))
        trait(f"Croquis_orbite{j}", pts, True)
    K.cylindre("Croquis_noyau", (cx, yl + 0.0015, cz), (cx, yl - 0.0035, cz), 0.03, craie, n=20, col="Textes")


def etape_panneau_reel():
    """Panneau du mur gauche : quatre vraies decouvertes, pour situer les fictions."""
    m = ETAT["m"]
    x = -XM + 0.03
    yc, zc = 0.7, 2.12
    K.boite("Reel_panneau", (0.04, 3.6, 1.50), (x, yc, zc), m["cartel"], 0.008)
    K.boite("Reel_cadre", (0.03, 3.68, 1.58), (x - 0.012, yc, zc), m["bois"], 0.008)
    rot = (math.pi / 2, 0, math.pi / 2)
    X = x + 0.0245
    K.texte("Reel_titre", "De vraies découvertes", 0.155, (X, yc - 1.68, zc + 0.55), m["encre"], rot=rot,
            align="LEFT")
    K.boite("Reel_trait", (0.004, 3.3, 0.012), (x + 0.022, yc, zc + 0.42), m["bandeau"])
    lignes = ("1779  ·  Jan Ingenhousz montre que les plantes, à la lumière,\n"
              "          rejettent de l'oxygène.\n"
              "1796  ·  Edward Jenner protège un enfant de la variole :\n"
              "          c'est le premier vaccin.\n"
              "1885  ·  Louis Pasteur vaccine contre la rage le jeune\n"
              "          Joseph Meister, mordu par un chien enragé.\n"
              "1953  ·  La structure en double hélice de l'ADN est décrite,\n"
              "          grâce notamment aux clichés de Rosalind Franklin.")
    ob = K.texte("Reel_texte", lignes, 0.098, (X, yc - 1.68, zc + 0.32), m["encre"], rot=rot, align="LEFT",
                 interligne=1.25)
    ob.data.align_y = "TOP"


def bibliotheque(nom, x0, largeur=1.6, prof=0.38, haut=2.4, graine=1):
    """Bibliotheque de noyer contre le mur du fond, remplie de livres relies et de bocaux."""
    m, o = ETAT["m"], ETAT["o"]
    rnd = random.Random(graine)
    y_mur = YF - 0.035
    y0 = y_mur - prof / 2
    ep = 0.03
    b = m["bois"]
    K.boite(nom + "_dos", (largeur, 0.012, haut), (x0, y_mur - 0.006, haut / 2), b, col="Mobilier")
    for s in (-1, 1):
        K.boite(nom + f"_cote{s}", (ep, prof, haut), (x0 + s * (largeur / 2 - ep / 2), y0, haut / 2), b, 0.004,
                col="Mobilier")
    K.boite(nom + "_dessus", (largeur + 0.04, prof + 0.03, ep), (x0, y0 - 0.015, haut + ep / 2), b, 0.006,
            col="Mobilier")
    K.boite(nom + "_socle", (largeur - 2 * ep, prof - 0.03, 0.08), (x0, y0 - 0.0, 0.04), b, col="Mobilier")
    niveaux = [0.08] + [0.08 + 0.44 * i for i in range(1, 5)]
    for i, z in enumerate(niveaux[1:]):
        K.boite(nom + f"_tablette{i}", (largeur - 2 * ep, prof - 0.012, ep), (x0, y0 + 0.0, z + ep / 2), b,
                col="Mobilier")
    xi0, xi1 = x0 - largeur / 2 + ep + 0.01, x0 + largeur / 2 - ep - 0.01
    k = 0
    for i, z in enumerate(niveaux):
        zs = z + (ep if i else 0.0) + 0.0005
        x = xi0
        while x < xi1 - 0.06:
            if rnd.random() < 0.08 and x < xi1 - 0.2:        # bocal de verre
                r = 0.055
                W.tour(nom + f"_bocal{k}", [(0, 0), (r, 0), (r, 0.16), (r - 0.012, 0.175), (r - 0.012, 0.19), (0, 0.19)],
                       o["verre"], 24, (x + r + 0.005, y_mur - 0.012 - 0.1, zs), col="Mobilier")
                W.tour(nom + f"_bocal{k}_contenu", [(0, 0.003), (r - 0.006, 0.003), (r - 0.006, 0.09), (0, 0.095)],
                       m["cuirs"][rnd.randrange(3, 5)], 16, (x + r + 0.005, y_mur - 0.012 - 0.1, zs), col="Mobilier")
                x += 2 * r + 0.02
                k += 1
                continue
            e = rnd.uniform(0.025, 0.055)
            h = rnd.uniform(0.22, 0.34)
            p = rnd.uniform(0.17, 0.23)
            K.boite(nom + f"_livre{k}", (e, p, h), (x + e / 2, y_mur - 0.012 - 0.005 - p / 2, zs + h / 2),
                    rnd.choice(m["cuirs"]), 0.0, col="Mobilier")
            x += e + 0.002
            k += 1
            if rnd.random() < 0.06:
                x += rnd.uniform(0.05, 0.12)


def etape_decor():
    m = ETAT["m"]
    bibliotheque("Biblio_gauche", -4.9, graine=3)
    bibliotheque("Biblio_droite", 4.9, graine=8)
    K.banc("Banc_gauche", (-XM + 0.55, -4.5, 0), math.radians(90), m)
    K.banc("Banc_droit", (XM - 0.55, -4.5, 0), math.radians(-90), m)
    for oe in OEUVRES:
        x, y = oe["pos"]
        K.socle("Socle_" + oe["court"], SOCLE, (x, y, 0), m)
        ETAT["g"][oe["court"]] = [ob for ob in bpy.data.objects if ob.name.startswith("Socle_" + oe["court"])]
        yc = y - SOCLE[1] / 2 - 0.50
        W.cartel("Cartel_" + oe["court"], (x, yc, 0), 0.0, str(oe["annee"]), oe["titre"], oe["cartel"], m,
                 largeur=1.5, haut=1.0, inclinaison=math.radians(35), h_centre=0.56, taille_corps=0.060, car=42)
        oe["cartel_pos"] = (x, yc)


# ---------------------------------------------------------------- oeuvre 1 : implant polyglotte

def _bulle(nom, larg, haut, qx, qdx, mat, ep=0.035):
    r = haut * 0.45
    pts = []
    for ccx, ccz, a0 in ((larg / 2 - r, haut / 2 - r, 0), (-larg / 2 + r, haut / 2 - r, 90),
                         (-larg / 2 + r, -haut / 2 + r, 180), (larg / 2 - r, -haut / 2 + r, 270)):
        for k in range(9):
            a = math.radians(a0 + 90 * k / 8)
            pts.append((ccx + r * math.cos(a), ccz + r * math.sin(a)))
        if a0 == 180:
            pts += [(qx - 0.045, -haut / 2), (qx + qdx, -haut / 2 - 0.10), (qx + 0.045, -haut / 2)]
    bm = bmesh.new()
    av = [bm.verts.new((x, -ep / 2, z)) for x, z in pts]
    ar = [bm.verts.new((x, ep / 2, z)) for x, z in pts]
    fa = bm.faces.new(av)
    fr = bm.faces.new(ar[::-1])
    nb = len(pts)
    for j in range(nb):
        bm.faces.new((av[j], ar[j], ar[(j + 1) % nb], av[(j + 1) % nb]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bords = list(set(fa.edges) | set(fr.edges))
    bmesh.ops.bevel(bm, geom=bords, offset=0.007, segments=2, affect="EDGES", profile=0.5)
    return W._finir_mesh(bm, nom, mat, "Oeuvres", 50)


def etape_implant():
    m, o = ETAT["m"], ETAT["o"]
    oe = PAR_COURT["implant_polyglotte"]
    cx, cy = oe["pos"]
    g = ETAT["g"]["implant_polyglotte"]
    bx, by = cx, cy + 0.05
    yaw = math.radians(0)
    g.append(boite("Buste_piedestal", (0.80, 0.48, 0.07), (bx, by, ZS + 0.035), m["laiton"], 0.01, rot=(0, 0, yaw)))
    forme = [((0, 0.01, 0.025), (0.20, 0.09, 0.07)), ((0, 0.015, 0.13), (0.048, 0.05, 0.09)),
             ((0, 0.025, 0.30), (0.078, 0.098, 0.095)), ((0, -0.02, 0.255), (0.068, 0.075, 0.09)),
             ((0, -0.045, 0.19), (0.05, 0.05, 0.045)), ((0, -0.086, 0.252), (0.010, 0.016, 0.024)),
             ((0.077, 0.02, 0.255), (0.014, 0.028, 0.034)),
             ((-0.077, 0.02, 0.255), (0.014, 0.028, 0.034))]
    buste = ellipsoides_union("Buste_tete", forme, 0.0032, 10, 0.16, o["platre"], coupe_z=0.0)
    # puce derriere l'oreille gauche (cote allee), posee sur la peau
    arbre = BVHTree.FromPolygons([v.co for v in buste.data.vertices], [p.vertices for p in buste.data.polygons])
    p, nrm, _, _ = arbre.ray_cast(Vector((0.3, 0.068, 0.262)), Vector((-1, 0, 0)))
    S = 1.9
    MB = Matrix.Translation((bx, by, ZS + 0.0705)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Scale(S, 4)
    buste.matrix_world = MB
    g.append(buste)
    q = nrm.to_track_quat("Z", "Y").to_matrix().to_4x4()
    Mc = MB @ Matrix.Translation(p + nrm * 0.0012) @ q
    puce = boite("Implant_puce", (0.044, 0.030, 0.004), (0, 0, 0), o["or"], 0.0008)
    puce.matrix_world = Mc
    coeur = boite("Implant_coeur", (0.022, 0.014, 0.0012), (0, 0, 0), o["cyan"], 0.0003)
    coeur.matrix_world = Mc @ Matrix.Translation((0, 0, 0.0024))
    g += [puce, coeur]
    for i, dx in enumerate((-0.017, 0.017)):
        f = boite(f"Implant_contact{i}", (0.004, 0.022, 0.0008), (0, 0, 0), o["cyan"])
        f.matrix_world = Mc @ Matrix.Translation((dx, 0, 0.0022))
        g.append(f)
    ETAT["puce_implant"] = MB @ p
    ETAT["tete_implant"] = MB @ Vector((0, 0.0, 0.27))
    # bulles de parole sur tiges de laiton, tournees vers l'allee
    rot = math.radians(20)
    for nom, c, (lg, ht), mot, mat, encre, qx, qdx in (
            ("rouge", (cx - 0.50, cy + 0.35, 1.66), (0.40, 0.22), "Hola", o["rouge"], o["blanc"], 0.10, 0.08),
            ("jaune", (cx + 0.62, cy + 0.28, 1.66), (0.42, 0.22), "Hallo", o["jaune"], o["sombre"], -0.10, -0.08),
            ("bleue", (cx + 0.02, cy + 0.48, 2.05), (0.52, 0.24), "Bonjour", o["bleu"], o["blanc"], -0.10, -0.05)):
        Mb = Matrix.Translation(c) @ Matrix.Rotation(rot, 4, "Z")
        b = _bulle("Bulle_" + nom, lg, ht, qx, qdx, mat)
        b.matrix_world = Mb
        t = K.texte("Bulle_" + nom + "_mot", mot, 0.105, (0, -0.035 / 2 - 0.0065, 0.008), encre, relief=0.002,
                    col="Oeuvres")
        placer(t, Mb)
        tige = cyl("Tige_bulle_" + nom, (c[0], c[1], ZS + 0.012), (c[0], c[1], c[2] - ht / 2 + 0.025), 0.008,
                   m["laiton"], n=12)
        pied = cyl("Pied_bulle_" + nom, (c[0], c[1], ZS), (c[0], c[1], ZS + 0.012), 0.045, m["laiton"], n=24,
                   biseau=0.003)
        g += [b, t, tige, pied]


# ---------------------------------------------------------------- oeuvre 2 : photosynthese artificielle

def _feuille_point(s, t):
    tt = 0.015 + 0.97 * t
    w = 0.38 * math.sin(math.pi * tt ** 0.85) ** 1.1 * (1 - 0.12 * t)
    x = s * w
    y = 0.8 * x * x - 0.20 * t * t + 0.012 * math.sin(11 * t + 2 * s) * abs(s)
    z = 1.3 * t - 0.06 * t * t
    return Vector((x, y, z))


def _feuille_normale(s, t):
    e = 1e-3
    ds = _feuille_point(min(1, s + e), t) - _feuille_point(max(-1, s - e), t)
    dt = _feuille_point(s, min(1, t + e)) - _feuille_point(s, max(0, t - e))
    n = ds.cross(dt).normalized()
    return -n if n.y > 0 else n


def etape_photosynthese():
    m, o = ETAT["m"], ETAT["o"]
    oe = PAR_COURT["photosynthese_artificielle"]
    cx, cy = oe["pos"]
    g = ETAT["g"]["photosynthese_artificielle"]
    rnd = random.Random(21)
    fx, fy = cx - 0.12, cy + 0.05
    # fiole d'Erlenmeyer en verre, eau et bulles d'oxygene
    prof = [(0, 0), (0.23, 0), (0.25, 0.02), (0.085, 0.40), (0.075, 0.44), (0.075, 0.58), (0.085, 0.585),
            (0.085, 0.60), (0.068, 0.60), (0.068, 0.44), (0.078, 0.40), (0.235, 0.025), (0.215, 0.008), (0, 0.008)]
    fiole = W.tour("Fiole", prof, o["verre"], 64, (fx, fy, ZS + 0.0005), angle_vif=50)
    fiole.visible_shadow = False

    def r_int(z):
        return 0.235 + (0.078 - 0.235) * (z - 0.025) / 0.375

    eau = W.tour("Eau", [(0, 0.0095), (0.213, 0.0095), (0.232, 0.026), (r_int(0.30) - 0.0015, 0.30), (0, 0.30)],
                 o["eau"], 64, (fx, fy, ZS + 0.0005))
    eau.visible_shadow = False
    g += [fiole, eau]
    g.append(cyl("Fiole_support", (fx, fy, ZS + 0.0095), (fx, fy, ZS + 0.0215), 0.035, m["laiton"], n=24,
                 biseau=0.002))
    poses = []
    n = 0
    while n < 30:
        z = rnd.uniform(0.04, 0.285)
        rr = rnd.uniform(0.003, 0.012)
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(0.022, 0.07) if rnd.random() < 0.7 else rnd.uniform(0.07, r_int(z) - 0.025)
        p = Vector((fx + d * math.cos(a), fy + d * math.sin(a), ZS + z))
        if d + rr > r_int(z) - 0.01 or any((p - q).length < rr + s + 0.003 for q, s in poses):
            continue
        poses.append((p, rr))
        sp = sphere(f"Oxygene_{n}", p, rr, o["bulle"], seg=(12, 6))
        sp.visible_shadow = False
        g.append(sp)
        n += 1
    # feuille artificielle sur sa tige, sortant du col de la fiole
    ML = Matrix.Translation((fx, fy, ZS + 0.70)) @ Matrix.Rotation(math.radians(50), 4, "Z") @ \
        Matrix.Rotation(math.radians(-8), 4, "X")
    nt, ns = 44, 18
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    grille = [[bm.verts.new(_feuille_point(-1 + 2 * j / ns, i / nt)) for j in range(ns + 1)] for i in range(nt + 1)]
    for i in range(nt):
        for j in range(ns):
            vs = (grille[i][j], grille[i][j + 1], grille[i + 1][j + 1], grille[i + 1][j])
            f = bm.faces.new(vs)
            for lp in f.loops:
                lp[uvl].uv = (lp.vert.co.x, lp.vert.co.z)
    bm.normal_update()
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    feuille = W._finir_mesh(bm, "Feuille", o["feuille"], "Oeuvres", 60)
    feuille.matrix_world = ML
    g.append(feuille)
    # nervures d'argent
    pts = [ML @ (_feuille_point(0, t) + _feuille_normale(0, t) * 0.004) for t in np.linspace(0.0, 0.96, 14)]
    g.append(W.tube_variable("Nervure_centrale", pts, list(np.linspace(0.009, 0.003, 14)), o["argent"],
                             resolution=2, res_u=4))
    for i in range(7):
        t0 = 0.12 + i * 0.105
        for sgn in (-1, 1):
            pts, rs = [], []
            for kk in range(7):
                f = kk / 6
                s, t = sgn * 0.86 * f, min(0.97, t0 + 0.12 * f ** 1.2)
                pts.append(ML @ (_feuille_point(s, t) + _feuille_normale(s, t) * 0.004))
                rs.append(0.0048 - 0.0028 * f)
            g.append(W.tube_variable(f"Nervure_{i}_{'g' if sgn < 0 else 'd'}", pts, rs, o["argent"], resolution=1,
                                     res_u=3))
    base_f = ML @ Vector((0, 0, 0.03))
    g.append(W.tube_variable("Tige", [(fx, fy, ZS + 0.02), (fx, fy, ZS + 0.30), (fx, fy, ZS + 0.58),
                                      (base_f.x, base_f.y, ZS + 0.66), base_f], [0.012] * 5, o["tige"],
                             resolution=2, res_u=4))
    # soleil de laiton au-dessus de la feuille
    sx, sy, sz = cx + 0.42, cy - 0.58, 2.30
    bxs, bys = cx + 0.62, cy + 0.36
    g.append(cyl("Soleil_pied", (bxs, bys, ZS), (bxs, bys, ZS + 0.025), 0.10, m["laiton"], n=32, biseau=0.004))
    g.append(W.tube_variable("Soleil_bras", [(bxs, bys, ZS + 0.02), (bxs, bys, ZS + 1.0), (bxs, bys, sz + 0.25),
                                             (bxs - 0.06, bys - 0.18, sz + 0.36), (sx + 0.03, sy + 0.04, sz + 0.30),
                                             (sx, sy, sz + 0.14)], [0.012] * 6, m["laiton"], resolution=2, res_u=5))
    out = [(0.13, 0.0), (0.125, 0.035), (0.09, 0.08), (0.04, 0.10), (0.0, 0.102)]
    ins = [(0.0, 0.097), (0.038, 0.095), (0.085, 0.076), (0.119, 0.034), (0.124, 0.0)]
    g.append(W.tour("Soleil_abat_jour", out, m["laiton"], 40, (sx, sy, sz + 0.04), angle_vif=60))
    g.append(W.tour("Soleil_interieur", ins, o["blanc"], 40, (sx, sy, sz + 0.04), angle_vif=60))
    g.append(cyl("Soleil_douille", (sx, sy, sz + 0.139), (sx, sy, sz + 0.07), 0.024, m["laiton"], n=20))
    globe = sphere("Soleil_globe", (sx, sy, sz), 0.085, o["soleil"], seg=(32, 16))
    globe.visible_shadow = False
    g.append(globe)
    ETAT["soleil"] = Vector((sx, sy, sz))
    # petite maison aux fenetres allumees, reliee a la fiole par un cable
    hx, hy = cx + 0.52, cy - 0.38
    g.append(boite("Maison_murs", (0.26, 0.20, 0.16), (hx, hy, ZS + 0.08), o["facade"], 0.004))
    v = [(hx - 0.15, hy - 0.125, ZS + 0.158), (hx + 0.15, hy - 0.125, ZS + 0.158), (hx + 0.15, hy + 0.125, ZS + 0.158),
         (hx - 0.15, hy + 0.125, ZS + 0.158), (hx - 0.15, hy, ZS + 0.27), (hx + 0.15, hy, ZS + 0.27)]
    toit = K.objet_mesh("Maison_toit", v, [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5), (3, 2, 1, 0)],
                        o["toit"], "Oeuvres")
    K.uv_metres(toit.data)
    g.append(toit)
    for i, dx in enumerate((-0.075, 0.075)):
        g.append(boite(f"Maison_fenetre{i}", (0.05, 0.008, 0.05), (hx + dx, hy - 0.1, ZS + 0.095), o["fenetre"]))
    g.append(boite("Maison_porte", (0.045, 0.008, 0.085), (hx, hy - 0.1, ZS + 0.0435), m["bois"]))
    g.append(boite("Maison_fenetre_cote", (0.008, 0.05, 0.05), (hx + 0.13, hy, ZS + 0.095), o["fenetre"]))
    col = W.tour("Fiole_collier", [(0.0755, 0.49), (0.088, 0.49), (0.088, 0.515), (0.0755, 0.515), (0.0755, 0.49)],
                 m["laiton"], 32, (fx, fy, ZS + 0.0005), angle_vif=50)
    g.append(col)
    a = math.radians(-35)
    dep = Vector((fx + 0.087 * math.cos(a), fy + 0.087 * math.sin(a), ZS + 0.503))
    g.append(W.tube_variable("Cable_maison", [dep, dep + Vector((0.06, -0.04, -0.02)),
                                              Vector((fx + 0.24, fy - 0.20, ZS + 0.18)),
                                              Vector((fx + 0.33, fy - 0.30, ZS + 0.008)),
                                              Vector((hx - 0.20, hy + 0.02, ZS + 0.008)),
                                              Vector((hx - 0.128, hy + 0.02, ZS + 0.05))], [0.007] * 6, o["cable"],
                             resolution=2, res_u=5))
    g.append(boite("Maison_prise", (0.012, 0.03, 0.03), (hx - 0.134, hy + 0.02, ZS + 0.05), m["laiton"], 0.002))


# ---------------------------------------------------------------- oeuvre 3 : vaccin universel

def etape_vaccin():
    m, o = ETAT["m"], ETAT["o"]
    oe = PAR_COURT["vaccin_universel"]
    cx, cy = oe["pos"]
    g = ETAT["g"]["vaccin_universel"]
    yaw, pitch = math.radians(162), math.radians(12)
    M = Matrix.Translation((cx, cy + 0.12, ZS + 0.42)) @ Matrix.Rotation(yaw, 4, "Z") @ \
        Matrix.Rotation(math.pi / 2 - pitch, 4, "Y") @ Matrix.Translation((0, 0, -0.86))
    R = 0.105

    def t(nom, prof, mat, n=48, vif=40):
        ob = W.tour(nom, prof, mat, n, angle_vif=vif)
        ob.matrix_world = M
        g.append(ob)
        return ob

    t("Seringue_poussoir", [(0, 0), (0.095, 0), (0.10, 0.005), (0.10, 0.02), (0.095, 0.025), (0, 0.025)], o["plastique"])
    for i, (lx, ly) in enumerate(((0.12, 0.022), (0.022, 0.12))):
        b = boite(f"Seringue_piston{i}", (lx, ly, 0.38), (0, 0, 0.215), o["plastique"], 0.004)
        placer(b, M)
        g.append(b)
    t("Seringue_bague", [(R + 0.0003, 0.335), (0.125, 0.335), (0.125, 0.37), (R + 0.0003, 0.37), (R + 0.0003, 0.335)],
      o["plastique"], vif=50)
    for s in (-1, 1):
        b = boite(f"Seringue_ailette{s}", (0.06, 0.12, 0.025), (0, s * 0.175, 0.3525), o["plastique"], 0.01)
        placer(b, M)
        g.append(b)
    t("Seringue_joint", [(0, 0.36), (0.096, 0.36), (0.0975, 0.37), (0.094, 0.38), (0.0975, 0.39), (0.094, 0.40),
                         (0.0975, 0.41), (0.096, 0.42), (0, 0.42)], o["caoutchouc"], vif=60)
    t("Seringue_liquide", [(0, 0.4205), (0.0975, 0.4205), (0.0975, 1.188), (0.093, 1.198), (0.024, 1.24),
                           (0.015, 1.255), (0.014, 1.30), (0, 1.30)], o["liquide"], vif=60)
    corps = t("Seringue_corps", [(0.099, 0.355), (R, 0.355), (R, 1.19), (0.10, 1.205), (0.03, 1.245), (0.022, 1.26),
                                 (0.022, 1.30), (0.016, 1.30), (0.016, 1.26), (0.024, 1.245), (0.094, 1.20),
                                 (0.099, 1.19), (0.099, 0.355)], o["verre"], 64, 50)
    corps.visible_shadow = False
    t("Seringue_embout", [(0, 1.30), (0.036, 1.30), (0.036, 1.31), (0.03, 1.38), (0, 1.38)], o["embout"], 24, 50)
    t("Seringue_aiguille", [(0, 1.38), (0.0055, 1.38), (0.0055, 1.70), (0.0005, 1.735), (0, 1.735)], o["inox"], 16, 50)
    # graduations (face visible : +Y local, un peu vers le haut) et inscription
    phi = math.radians(30)
    e = Vector((-math.sin(phi), math.cos(phi), 0))
    for i, z in enumerate(np.arange(0.45, 1.151, 0.05)):
        lg = 0.05 if i % 2 == 0 else 0.028
        b = boite(f"Seringue_graduation{i}", (lg, 0.002, 0.004), tuple(e * (R + 0.0018) + Vector((0, 0, z))),
                  o["graduation"], rot=(0, 0, phi))
        placer(b, M)
        g.append(b)
    phi = math.radians(-18)
    e = Vector((-math.sin(phi), math.cos(phi), 0))
    Rt = Matrix(((0, -math.cos(phi), -math.sin(phi)), (0, -math.sin(phi), math.cos(phi)), (-1, 0, 0))).to_4x4()
    txt = K.texte("Seringue_inscription", "UNIVERSEL", 0.052, (0, 0, 0), o["graduation"], col="Oeuvres")
    txt.matrix_world = M @ Matrix.Translation(e * (R + 0.0045) + Vector((0, 0, 0.78))) @ Rt
    g.append(txt)
    # goutte au bout de l'aiguille
    pointe = M @ Vector((0, 0, 1.733))
    g.append(sphere("Goutte", pointe + Vector((0, 0, -0.011)), 0.011, o["liquide"], (1, 1, 1.25), (16, 10)))
    # berceaux de noyer entailles
    dirh = Vector((math.cos(yaw), math.sin(yaw), 0))
    for i, zl in enumerate((0.55, 1.05)):
        A = M @ Vector((0, 0, zl))
        haut = A.z - 0.035 - ZS
        blk = boite(f"Berceau_{i}", (0.10, 0.30, haut), (A.x, A.y, ZS + haut / 2), m["bois"], 0.008, rot=(0, 0, yaw))
        coupe = cyl(f"_coupe{i}", M @ Vector((0, 0, zl - 0.3)), M @ Vector((0, 0, zl + 0.3)), R + 0.0015, m["bois"],
                    n=64)
        md = blk.modifiers.new("cran", "BOOLEAN")
        md.operation = "DIFFERENCE"
        md.object = coupe
        md.solver = "EXACT"
        appliquer(blk)
        bpy.data.objects.remove(coupe)
        K.uv_metres(blk.data)
        g.append(blk)
    _ = dirh
    # trois familles de virus
    vx, vy, vz = cx - 0.55, cy - 0.42, ZS + 0.20
    g.append(cyl("Virus_couronne_pied", (vx, vy, ZS), (vx, vy, ZS + 0.012), 0.045, m["laiton"], n=24, biseau=0.003))
    g.append(cyl("Virus_couronne_tige", (vx, vy, ZS + 0.012), (vx, vy, vz - 0.05), 0.008, m["laiton"], n=12))
    g.append(sphere("Virus_couronne", (vx, vy, vz), 0.075, o["virus_rouge"], seg=(32, 16)))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.005, radius2=0.005, depth=0.04)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.01))
    r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.013)
    bmesh.ops.translate(bm, verts=r["verts"], vec=(0, 0, 0.034))
    pic = W.maillage_partage("Virus_pic", bm, o["virus_pointe"])
    n = 46
    for k in range(n):
        zz = 1 - 2 * (k + 0.5) / n
        rr = math.sqrt(1 - zz * zz)
        a = k * math.pi * (3 - math.sqrt(5))
        d = Vector((rr * math.cos(a), rr * math.sin(a), zz))
        if d.z < -0.8:
            continue
        ob = W.instance(f"Virus_couronne_pic{k}", pic, Vector((vx, vy, vz)) + d * 0.07)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = d.to_track_quat("Z", "Y")
        g.append(ob)
    # capside icosaedrique a fibres
    vx = cx - 0.05
    vy = cy - 0.46
    g.append(cyl("Virus_capside_pied", (vx, vy, ZS), (vx, vy, ZS + 0.012), 0.045, m["laiton"], n=24, biseau=0.003))
    g.append(cyl("Virus_capside_tige", (vx, vy, ZS + 0.012), (vx, vy, vz - 0.05), 0.008, m["laiton"], n=12))
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.075)
    sommets = [v.co.copy() for v in bm.verts if len(v.link_edges) == 5]
    me = bpy.data.meshes.new("Virus_capside")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(o["virus_vert"])
    cap = K.lier(bpy.data.objects.new("Virus_capside", me), "Oeuvres")
    cap.location = (vx, vy, vz)
    cap.rotation_euler = (0.3, 0.2, 0.5)
    g.append(cap)
    bpy.context.view_layer.update()
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.004, radius2=0.004, depth=0.06)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.025))
    r = bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.012)
    bmesh.ops.translate(bm, verts=r["verts"], vec=(0, 0, 0.058))
    fibre = W.maillage_partage("Virus_fibre", bm, o["virus_vert"])
    for k, s0 in enumerate(sommets):
        d = (cap.matrix_world.to_3x3() @ s0).normalized()
        if d.z < -0.7:
            continue
        ob = W.instance(f"Virus_capside_fibre{k}", fibre, Vector((vx, vy, vz)) + d * 0.072)
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = d.to_track_quat("Z", "Y")
        g.append(ob)
    # bacteriophage debout sur ses six pattes
    px, py = cx + 0.62, cy - 0.45
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * 0.062, v.co.y * 0.062, v.co.z * 0.085))
    me = bpy.data.meshes.new("Phage_tete")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(o["virus_violet"])
    tete = K.lier(bpy.data.objects.new("Phage_tete", me), "Oeuvres")
    tete.location = (px, py, ZS + 0.33)
    g.append(tete)
    g.append(cyl("Phage_col", (px, py, ZS + 0.238), (px, py, ZS + 0.252), 0.032, o["virus_violet"], n=20, biseau=0.002))
    prof = [(0, 0.115)]
    for k in range(9):
        z = 0.115 + k * 0.014
        prof += [(0.019, z), (0.022, z + 0.005), (0.022, z + 0.009), (0.019, z + 0.014)]
    prof += [(0, 0.24)]
    g.append(W.tour("Phage_queue", prof, o["virus_violet"], 20, (px, py, ZS), angle_vif=50))
    g.append(cyl("Phage_plaque", (px, py, ZS + 0.098), (px, py, ZS + 0.116), 0.045, o["virus_violet"], n=6))
    for k in range(6):
        a = math.radians(30 + 60 * k)
        c, s = math.cos(a), math.sin(a)
        pts = [(px + 0.035 * c, py + 0.035 * s, ZS + 0.105), (px + 0.11 * c, py + 0.11 * s, ZS + 0.17),
               (px + 0.15 * c, py + 0.15 * s, ZS + 0.12), (px + 0.18 * c, py + 0.18 * s, ZS + 0.012)]
        g.append(W.tube_variable(f"Phage_patte{k}", pts, [0.0045] * 4, o["virus_violet"], resolution=1, res_u=4))
        g.append(cyl(f"Phage_pied{k}", (px + 0.18 * c, py + 0.18 * s, ZS), (px + 0.18 * c, py + 0.18 * s, ZS + 0.008),
                     0.012, o["virus_violet"], n=12))
    ETAT["cible_vaccin"] = M @ Vector((0, 0, 0.86))


# ---------------------------------------------------------------- oeuvre 4 : implant de memoire

def _hemisphere(nom, cote, mat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=6, radius=1.0)
    dec = Vector((3.1, 7.7, 1.3)) * (1 if cote > 0 else 2)
    for v in bm.verts:
        p = v.co.copy()
        q = p.x * cote
        if q < -0.5:
            p.x = cote * (-0.5 + (q + 0.5) * 0.25)
        if p.z < -0.35:
            p.z = -0.35 + (p.z + 0.35) * 0.7
        lobe = 1 + 0.14 * math.exp(-((p.y + 0.05) / 0.45) ** 2) * (1.0 if p.z < 0 else 0.3)
        c = Vector((p.x * 0.088 * lobe, p.y * 0.23, p.z * 0.15 * (1.08 if p.y < 0 else 1.0)))
        nz = noise.noise(c * 11 + dec)
        sillon = math.exp(-(nz / 0.12) ** 2)
        d = Vector((c.x / 0.088 ** 2, c.y / 0.23 ** 2, c.z / 0.15 ** 2)).normalized()
        v.co = c - d * (0.010 * sillon) + d * 0.002 * noise.noise(c * 40 + dec)
        v.co.x += cote * 0.086
    ob = W._finir_mesh(bm, nom, mat, "Oeuvres", None)
    dc = ob.modifiers.new("dec", "DECIMATE")
    dc.ratio = 0.3
    appliquer(ob)
    lisser(ob)
    return ob


def etape_memoire():
    m, o = ETAT["m"], ETAT["o"]
    oe = PAR_COURT["implant_memoire"]
    cx, cy = oe["pos"]
    g = ETAT["g"]["implant_memoire"]
    rnd = random.Random(5)
    mx, my = cx, cy + 0.05
    # puce geante sur ses pattes en aile de mouette
    g.append(boite("Puce_corps", (0.56, 0.56, 0.07), (mx, my, ZS + 0.06), o["puce"], 0.008))
    bm = bmesh.new()
    for (x0, x1), (z0, z1) in (((-0.01, 0.035), (0.045, 0.051)), ((0.029, 0.035), (0.0, 0.051)),
                               ((0.029, 0.062), (0.0, 0.006))):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r["verts"]:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), v.co.y * 0.016, (z0 + z1) / 2 + v.co.z * (z1 - z0)))
    patte = W.maillage_partage("Patte_puce", bm, o["or"])
    for k in range(4):
        a = k * math.pi / 2
        Rz = Matrix.Rotation(a, 3, "Z")
        for i in range(10):
            p = Vector((mx, my, ZS + 0.0005)) + Rz @ Vector((0.28, -0.2025 + i * 0.045, 0))
            g.append(W.instance(f"Patte_{k}_{i}", patte, p, (0, 0, a)))
    zt = ZS + 0.095
    g.append(boite("Puce_fenetre", (0.17, 0.17, 0.004), (mx, my, zt + 0.002), o["cyan"], 0.001))
    for k in range(4):
        a = k * math.pi / 2
        Rz = Matrix.Rotation(a, 3, "Z")
        c = Vector((mx, my, 0)) + Rz @ Vector((0.114, 0, 0))
        b = boite(f"Puce_cadre{k}", (0.012, 0.24, 0.003), (c.x, c.y, zt + 0.0015), o["or"], rot=(0, 0, a))
        g.append(b)
        for j in range(4):
            c = Vector((mx, my, 0)) + Rz @ Vector((0.20, -0.09 + j * 0.06, 0))
            g.append(boite(f"Puce_piste{k}_{j}", (0.14, 0.006, 0.002), (c.x, c.y, zt + 0.001), o["or"], rot=(0, 0, a)))
    # cerveau, tourne de profil vers le visiteur
    bz = ZS + 0.43
    hemi = [_hemisphere("Cerveau_gauche", -1, o["cerveau"]), _hemisphere("Cerveau_droit", 1, o["cerveau"])]
    cerv = ellipsoides_union("Cerveau_cervelet", [((-0.06, 0.15, -0.085), (0.06, 0.06, 0.05)),
                                                  ((0.06, 0.15, -0.085), (0.06, 0.06, 0.05))], 0.004, 4, 0.5,
                             o["cerveau"])
    tronc = cyl("Cerveau_tronc", (0, 0.10, -0.06), (0, 0.13, -0.205), 0.034, o["cerveau"], r2=0.026, n=24)
    MBr = Matrix.Translation((mx, my + 0.02, bz)) @ Matrix.Rotation(math.radians(15), 4, "Z")
    for ob in hemi + [cerv, tronc]:
        placer(ob, MBr)
        g.append(ob)
    bpy.context.view_layer.update()
    bas_tronc = MBr @ Vector((0, 0.13, -0.205))
    # fibres de lumiere entre la fenetre de la puce et le tronc cerebral
    for k in range(7):
        a = 2 * math.pi * k / 7
        d0 = Vector((math.cos(a), math.sin(a), 0))
        p0 = Vector((mx, my, zt + 0.003)) + d0 * 0.05
        p3 = bas_tronc + d0 * 0.012 + Vector((0, 0, 0.012))
        p1 = p0 + Vector((0, 0, 0.05)) + d0.cross(Vector((0, 0, 1))) * 0.02
        p2 = p3 + Vector((0, 0, -0.05)) + d0 * 0.02
        g.append(W.tube_variable(f"Fibre_{k}", [p0, p1, p2, p3], [0.0045] * 4, o["cyan"], resolution=1, res_u=6))
    # trepied de laiton : trois coupelles sous le cerveau
    arbre = bvh_monde(hemi)
    for k, a0 in enumerate((60, 180, 300)):
        a = math.radians(a0)
        d = Vector((math.cos(a), math.sin(a), 0))
        o_ray = Vector((mx, my + 0.02, bz)) + d * 0.13 + Vector((0, 0, -0.3))
        hit = arbre.ray_cast(o_ray, Vector((0, 0, 1)))[0]
        if hit is None:
            hit = Vector((o_ray.x, o_ray.y, bz - 0.12))
        coupe = sphere(f"Trepied_coupelle{k}", hit + Vector((0, 0, -0.004)), 0.026, m["laiton"], (1, 1, 0.4))
        pied = Vector((mx, my, ZS)) + d * 0.45
        g.append(cyl(f"Trepied_pied{k}", pied, pied + Vector((0, 0, 0.012)), 0.04, m["laiton"], n=24, biseau=0.003))
        pts = [pied + Vector((0, 0, 0.01)), pied + Vector((0, 0, hit.z - ZS - 0.16)),
               hit + d * 0.10 + Vector((0, 0, -0.06)), hit + Vector((0, 0, -0.012))]
        g.append(W.tube_variable(f"Trepied_bras{k}", pts, [0.008] * 4, m["laiton"], resolution=1, res_u=6))
        g.append(coupe)
    # souvenirs : trois photos dans un porte-cartes de noyer
    hx, hy = cx - 0.56, cy - 0.44
    ang = math.radians(8)
    g.append(boite("Souvenir_support", (0.36, 0.07, 0.045), (hx, hy, ZS + 0.0225), m["bois"], 0.005, rot=(0, 0, ang)))
    for i in range(3):
        Mc = Matrix.Translation((hx, hy, ZS)) @ Matrix.Rotation(ang, 4, "Z") @ \
            Matrix.Translation(((i - 1) * 0.115, 0, 0.025)) @ Matrix.Rotation(math.radians(-12), 4, "X") @ \
            Matrix.Rotation(math.radians(rnd.uniform(-4, 4)), 4, "Y")
        carte = boite(f"Souvenir_carte{i}", (0.10, 0.003, 0.125), (0, 0, 0.0625), o["blanc"], 0.0008)
        placer(carte, Mc)
        ph = plaque_image(f"Souvenir_photo{i}", 0.084, 0.084, 0.004, o[f"photo{i}"])
        ph.location = (0, -0.0015 - 0.002, 0.0625 + 0.014)
        placer(ph, Mc)
        g += [carte, ph]


# ---------------------------------------------------------------- groupes, collisions, depart

def etape_web():
    for oe in OEUVRES:
        x, y = oe["pos"]
        W.grouper(oe["id"], (x, y, 0), ETAT["g"][oe["court"]])
        objs = [ob for ob in bpy.data.objects if ob.name.startswith("Cartel_" + oe["court"])]
        cxp, cyp = oe["cartel_pos"]
        W.grouper("cartel_" + oe["court"], (cxp, cyp, 0), objs)
    d = bpy.data.objects.new("depart_visiteur", None)
    d.empty_display_type = "SINGLE_ARROW"
    d.empty_display_size = 0.6
    d.location = (0, -4.6, 0)
    d["hauteur_yeux"] = 1.6
    K.lier(d, "Web")
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and (ob.name.startswith("Mur_") or ob.name.startswith("Sas_cote")
                                  or ob.name.startswith("Sas_fond") or ob.name.startswith("Sas_bout")
                                  or ob.name.startswith("Sas_retour")):
            bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
            lo = Vector([min(v[i] for v in bb) for i in range(3)])
            hi = Vector([max(v[i] for v in bb) for i in range(3)])
            W.collision("col_" + ob.name.lower(), (lo + hi) / 2, hi - lo)
    for i, oe in enumerate(OEUVRES):
        x, y = oe["pos"]
        W.collision("col_socle_" + oe["court"], (x, y, SOCLE[2] / 2), SOCLE)
        cxp, cyp = oe["cartel_pos"]
        W.collision(f"col_cartel_{i + 1}", (cxp, cyp + 0.05, 0.44), (1.56, 0.86, 0.88))
    for nom, x in (("gauche", -XM + 0.55), ("droit", XM - 0.55)):
        W.collision("col_banc_" + nom, (x, -4.5, 0.45), (0.65, 1.85, 0.9))
    for nom, x in (("gauche", -4.9), ("droite", 4.9)):
        W.collision("col_biblio_" + nom, (x, YF - 0.035 - 0.2, 1.2), (1.64, 0.42, 2.4))
    W.collision("col_sol", (0, 0, -0.05), (SPEC.largeur, SPEC.profondeur, 0.1))


# ---------------------------------------------------------------- lumieres et cameras

def etape_lumieres():
    m = ETAT["m"]
    neutre, chaud = (1.0, 0.93, 0.84), (1.0, 0.80, 0.60)

    def spot(nom, pos, cible, w, angle, coul=neutre, flou=0.6, rayon=0.06):
        return K.projecteur("L_" + nom, pos, cible, w, angle, coul, flou, rayon, m, H)

    hz = H - 0.40
    spot("Cle_implant_polyglotte", (-1.54, YAV - 1.7, hz), (XG, YAV + 0.05, 1.15), 380, 30, neutre, 0.55)
    spot("Cle_photosynthese_artificielle", (-1.54, YAR - 1.9, hz), (XG, YAR, 1.75), 460, 38, neutre, 0.55)
    spot("Cle_vaccin_universel", (1.54, YAR - 1.8, hz), (XD, YAR, ZS + 0.35), 360, 32, neutre, 0.55)
    spot("Cle_implant_memoire", (1.54, YAV - 1.7, hz), (XD, YAV + 0.05, ZS + 0.4), 360, 30, neutre, 0.55)
    for x, y, nom in ((XG, YAV, "implant_polyglotte"), (XG, YAR, "photosynthese_artificielle"),
                      (XD, YAR, "vaccin_universel"), (XD, YAV, "implant_memoire")):
        sx = -3.94 if x < 0 else 3.94
        spot("Contre_" + nom, (sx, y + 2.0, hz), (x, y, ZS + 0.4), 200, 36, chaud, 0.7)
    for i, oe in enumerate(OEUVRES):
        x, y = oe["cartel_pos"]
        sx = -3.94 if x < 0 else 3.94
        spot(f"Cartel_{i + 1}", (sx, y - 1.4, hz), (x, y, 0.58), 150, 26, neutre, 0.7)
    for s in (-1, 1):
        spot(f"Tableau_{'g' if s < 0 else 'd'}", (s * 1.54, YF - 2.2, hz), (s * 1.3, YF, 2.4), 260, 68, chaud, 0.9)
        spot(f"Biblio_{'g' if s < 0 else 'd'}", (s * 3.94, YF - 2.2, hz), (s * 4.9, YF, 1.3), 200, 50, chaud, 0.85)
    spot("Panneau_reel", (-3.94, 0.7, hz), (-XM, 0.7, 2.1), 260, 64, neutre, 0.9)
    spot("Et_si", (3.94, 0.7, hz), (XM, 0.7, 2.4), 150, 50, chaud, 0.9)
    li = bpy.data.lights.new("L_Soleil", "POINT")
    li.energy = 45
    li.color = (1.0, 0.80, 0.45)
    li.shadow_soft_size = 0.06
    ob = bpy.data.objects.new("L_Soleil", li)
    ob.location = ETAT["soleil"]
    K.lier(ob, "Lumieres")
    for i, yy in enumerate((-3.6, -1.2, 1.2, 3.6)):
        K.lumiere_surface(f"L_Verriere_{i}", (0, yy, H - 0.06), (0, yy, 0), 170, 2.4, (0.95, 0.97, 1.0), 0.58)


CAMERAS = {
    "ensemble": ((0.0, -5.75, 2.15), (0.0, 1.0), 20.0, 1.95),
    "piece_implant_polyglotte": ((XG + 1.9, YAV - 0.9, 1.62), (XG - 0.05, YAV + 0.15), 30.0, 1.45),
    "piece_photosynthese_artificielle": ((XG + 2.6, YAR - 0.9, 1.75), (XG - 0.05, YAR + 0.1), 24.0, 1.68),
    "piece_vaccin_universel": ((XD - 2.1, YAR - 0.55, 1.50), (XD + 0.05, YAR + 0.0), 32.0, 0.98),
    "piece_implant_memoire": ((XD - 2.0, YAV - 0.45, 1.50), (XD + 0.0, YAV + 0.05), 34.0, 1.02),
}


def etape_cameras():
    for nom, (pos, cible, f, zc) in CAMERAS.items():
        K.camera("Cam_" + nom, pos, cible, f, zc)
    bpy.context.scene.camera = bpy.data.objects["Cam_ensemble"]


def etape_finitions():
    W.basse_resolution_textes(3)
    W.appliquer_tuiles()
    fautes = W.verifier_materiaux()
    print("MATERIAUX non exportables :", fautes or "aucun", flush=True)


ETAPES = [etape_materiaux, etape_architecture, etape_tableau, etape_panneau_reel, etape_decor, etape_implant,
          etape_photosynthese, etape_vaccin, etape_memoire, etape_web, etape_lumieres, etape_cameras,
          etape_finitions]


# ---------------------------------------------------------------- json

ALT = {
    "oeuvre_implant_polyglotte": (
        "Sur un socle de noyer sombre, un grand buste blanc lisse aux traits simplifiés, posé sur un piédestal "
        "doré, tourne la tête vers la gauche. Derrière son oreille brille une petite puce dorée à cœur turquoise "
        "lumineux. Autour de la tête, trois bulles de parole tenues par de fines tiges de laiton : une rouge "
        "« Hola », une jaune « Hallo » et, au-dessus, une bleue « Bonjour »."),
    "oeuvre_photosynthese_artificielle": (
        "Sur un socle de noyer sombre, une grande fiole de verre en forme de cône, à moitié pleine d'eau où "
        "montent des bulles. De son col sort une tige qui porte une immense feuille verte, haute comme un enfant, "
        "quadrillée de petites cellules et parcourue de nervures argentées. Une lampe de laiton recourbée tient "
        "au-dessus un globe jaune lumineux, comme un soleil. Au pied, un câble noir relie la fiole à une petite "
        "maison blanche au toit rouge dont les fenêtres sont allumées."),
    "oeuvre_vaccin_universel": (
        "Sur un socle de noyer sombre, une seringue géante, longue comme un banc, couchée sur deux berceaux de "
        "bois et légèrement relevée vers l'arrière gauche. Son corps transparent gradué, marqué « UNIVERSEL », "
        "est rempli d'un liquide bleu lumineux ; une goutte perle au bout de la fine aiguille d'acier. Devant, "
        "trois maquettes de virus de familles différentes : une boule rouge hérissée de pointes, une capside "
        "verte à facettes avec des fibres, et un virus violet debout sur six pattes."),
    "oeuvre_implant_memoire": (
        "Sur un socle de noyer sombre, une puce électronique géante, carrée et noire, posée sur des pattes "
        "dorées, avec une fenêtre turquoise lumineuse au centre. Au-dessus, un cerveau rose aux plis bien "
        "visibles, vu de profil, repose sur trois bras de laiton ; des fibres de lumière turquoise montent de la "
        "puce jusqu'à sa base. Devant, à gauche, trois photos souvenirs sont glissées dans un porte-cartes : une "
        "plage, une maison et un arbre."),
}


def ecrire_json(tris, taille):
    oeuvres = []
    for oe in OEUVRES:
        ob = bpy.data.objects[oe["id"]]
        oeuvres.append({
            "id": oe["id"], "noeud": oe["id"], "annee": oe["annee"], "titre": oe["titre"],
            "mention": "Découverte imaginée", "fiction": True, "cartel": oe["cartel"],
            "texte_alternatif": ALT[oe["id"]], "position": W.vers_gltf(ob.location),
            "cartel_noeud": "cartel_" + oe["court"],
        })
    lumieres = []
    for ob in bpy.data.objects:
        if ob.type != "LIGHT" or ob.name.startswith("L_sas"):
            continue
        li = ob.data
        pos = W.vers_gltf(ob.matrix_world.translation)
        d = ob.matrix_world.to_3x3() @ Vector((0, 0, -1))
        coul = "#%02x%02x%02x" % tuple(int(round(255 * min(1, max(0, c)) ** (1 / 2.2))) for c in li.color)
        e = {"nom": ob.name, "couleur": coul, "position": pos, "intensite": round(li.energy / (4 * math.pi), 2),
             "watts_cycles": round(li.energy, 1)}
        if li.type == "SPOT":
            e.update(type="spot", cible=W.vers_gltf(ob.matrix_world.translation + d * 3.0),
                     angle=round(li.spot_size, 3), penombre=round(li.spot_blend, 2), ombre=False)
        else:
            e.update(type="point")
        lumieres.append(e)
    # jeu reduit pour le site : 6 lumieres temps reel, 2 avec ombres (les deux rangees d'oeuvres)
    hz = H - 0.40
    web = []
    for nom, sx, x in (("Oeuvres_gauche", -1.54, XG), ("Oeuvres_droite", 1.54, XD)):
        web.append({"nom": nom, "type": "spot", "couleur": "#fff6ec", "position": W.vers_gltf((sx * 0.6, 0.7 - 3.2, hz)),
                    "cible": W.vers_gltf((x, 0.7, 0.9)), "angle": 1.25, "penombre": 0.5, "intensite": 75.0,
                    "ombre": True, "remplace": [f"L_Cle_{oe['court']}" for oe in OEUVRES if
                                                (oe["pos"][0] < 0) == (x < 0)]})
    web.append({"nom": "Verriere_avant", "type": "point", "couleur": "#f8fbff", "position": W.vers_gltf((0, -2.4, H - 0.5)),
                "intensite": 22.0, "ombre": False, "remplace": ["L_Verriere_0", "L_Verriere_1"]})
    web.append({"nom": "Verriere_arriere", "type": "point", "couleur": "#f8fbff", "position": W.vers_gltf((0, 2.4, H - 0.5)),
                "intensite": 22.0, "ombre": False, "remplace": ["L_Verriere_2", "L_Verriere_3"]})
    web.append({"nom": "Tableau_et_bibliotheques", "type": "spot", "couleur": "#ffe6c9",
                "position": W.vers_gltf((0, YF - 3.0, hz)), "cible": W.vers_gltf((0, YF, 1.9)), "angle": 2.4,
                "penombre": 0.8, "intensite": 60.0, "ombre": False,
                "remplace": ["L_Tableau_g", "L_Tableau_d", "L_Biblio_g", "L_Biblio_d"]})
    web.append({"nom": "Soleil_de_la_feuille", "type": "point", "couleur": "#ffd08a",
                "position": W.vers_gltf(ETAT["soleil"]), "intensite": 3.5, "ombre": False, "remplace": ["L_Soleil"]})
    d = bpy.data.objects["depart_visiteur"]
    donnees = {
        "salle": "Les Savants Fous",
        "theme": "Découvertes scientifiques (toutes imaginées)",
        "mention_fiction": "Toutes les découvertes de cette salle sont imaginées.",
        "fichier": "savants_fous.glb",
        "unites": "mètres, Y vers le haut (glTF)",
        "repere": "gltf",
        "triangles": tris, "taille_octets": taille,
        "depart": {"noeud": "depart_visiteur", "position": W.vers_gltf(d.location),
                   "cible": W.vers_gltf((0.0, 1.0, 1.4)), "hauteur_yeux": 1.6,
                   "regard": "vers -Z (fond de la salle : tableau noir et oeuvres)"},
        "oeuvres": oeuvres,
        "lumieres": web,
        "lumieres_cycles_reference": lumieres,
        "collisions": {"prefixe": "col_", "note": "boîtes simples, à masquer à l'affichage (extras.collision = 1)"},
        "rendu_threejs": {
            "conseil": ("6 lumières temps réel au maximum (liste 'lumieres'), dont 2 avec ombres (une par rangée "
                        "d'oeuvres). Le .glb ne contient aucune lumière. Verrière, globe-soleil, fenêtres de la "
                        "maison, fibres et liserés restent visibles par leurs matériaux émissifs. Verre, eau et "
                        "bulles utilisent la transparence mélangée (alphaMode BLEND), pas la transmission. "
                        "'lumieres_cycles_reference' (non lue par le site) liste les lumières du rendu Cycles."),
            "renderer": {"toneMapping": "AgXToneMapping", "toneMappingExposure": 1.0,
                         "outputColorSpace": "SRGBColorSpace"},
            "ambiance": {"type": "HemisphereLight", "ciel": "#e8f2f0", "sol": "#5a4632", "intensite": 0.45},
        },
    }
    os.makedirs(os.path.dirname(JSON), exist_ok=True)
    with open(JSON, "w", encoding="utf-8") as fh:
        json.dump(donnees, fh, ensure_ascii=False, indent=2)


def main():
    t0 = time.time()
    K.vider_scene()
    for etape in ETAPES:
        t = time.time()
        etape()
        print(f"ETAPE {etape.__name__} {time.time() - t:.1f}s", flush=True)
    K.regler_rendu()
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("ENREGISTRE", BLEND, flush=True)
    if "--sans-export" in sys.argv:
        return
    W.convertir_en_mesh()
    tris = W.triangles()
    taille = W.exporter_glb(GLB)
    ecrire_json(tris, taille)
    print(f"EXPORT {GLB} | triangles {tris} | {taille / 1e6:.2f} Mo | {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
