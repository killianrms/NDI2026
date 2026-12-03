"""Hall central du musee : une place sous verriere, inspiree des grandes gares devenues musees
(pierre claire, grandes arcades, charpente metallique, horloge monumentale, sol en pierre, bancs).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/hall.py
Produit : web/hall.glb et web/hall.json (hall seul, sans lumiere dans le .glb).
Le meme constructeur sert a la carte complete (scripts/carte.py).

Disposition : celle du site (site/src/salles/disposition.js, lecture seule), recopiee ici.
Blender = (x, -z, y) glTF. Pentagone regulier d'apotheme APO (10,46 m), centre a l'origine.
Cote i (0 a 4, sens horaire vu de dessus, 0 au nord = +Y Blender) : normale sortante (sin a, cos a),
a = 72 i degres. Repere d'un cote : u le long du mur (vers la droite vu du centre), v vers l'exterieur.
Entree de la salle i : u de -7,1 a -5,2 (1,9 m), 2,7 m de haut, seuil de v = APO a APO + 0,3.
Rien n'est construit dans l'emprise des salles (v > APO) hors du seuil ; murs du hall 2 cm devant.
"""
import json
import math
import os
import sys
import urllib.request

import bmesh
import bpy
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, RACINE)
import kit as K  # noqa: E402
from kit import web as W  # noqa: E402

GLB = os.path.join(RACINE, "web", "hall.glb")
JSON = os.path.join(RACINE, "web", "hall.json")
GENERE = os.path.join(RACINE, "assets", "_genere_hall")

# ---------------------------------------------------------------- disposition du site (disposition.js)
N = 5
COTE = 15.2
APO = COTE / (2 * math.tan(math.pi / N))      # 10,46
SORTIE = -8.0                                 # sortie du sas, repere salle (glTF z)
SAS = (6.3, 8.2)                              # largeur de l'entree, repere salle (x)
SEUIL = 0.3
H_PORTE = 2.7
DECALAGE = -1.1
DEPART = (0.0, -4.5, 0.0)                     # DEPART_HALL x = 0, z = 4,5
PLAN = (0.0, -3.3, 0.0)                       # pupitre du plan, face lisible vers le depart

# ---------------------------------------------------------------- volumes du hall (metres)
FACE = APO - 0.02                             # face des murs, 2 cm devant la ligne du seuil
H_MUR = 9.0                                   # corniche
H_PLAF = 9.6
R_OCULUS = 9.2
H_TAMBOUR = 10.6
FLECHE = 6.0
ARC_U = 1.3                                   # grande arcade aveugle, centree a droite de l'entree
ARC_R = 3.9
ARC_Z = 4.2                                   # naissance de l'arcade
FRISE = (4.2, 4.95)                           # bandeau du nom
LUNETTE_Z = 6.75

SALLES = [
    ("hasards_heureux", "Les Hasards Heureux"),
    ("salle_forte", "La Salle Forte"),
    ("savants_fous", "Les Savants Fous"),
    ("concours_lepine", "Le Concours Lépine du Futur"),
    ("collectifs", "Les Collectifs"),
]
POLY_HAVEN = ["sandstone_blocks_08", "slab_tiles"]


def porte_u():
    """Bords de l'entree le long du cote : la salle est tournee de 180 degres, x salle -> u = -(x + DECALAGE)."""
    return (-(SAS[1] + DECALAGE), -(SAS[0] + DECALAGE))   # (-7,1 ; -5,2)


PU0, PU1 = porte_u()


# ---------------------------------------------------------------- assets (Poly Haven, CC0)

def telecharger_textures():
    """Textures 2k JPG (diffuse, rugosite, normales OpenGL). Aucune execution de contenu telecharge."""
    ua = {"User-Agent": "museum-asset-fetcher/1.0"}
    cles = {"diff": "Diffuse", "rough": "Rough", "nor": "nor_gl"}
    for nom in POLY_HAVEN:
        dossier = os.path.join(K.ASSETS, nom)
        if all(os.path.exists(os.path.join(dossier, c + ".jpg")) for c in cles):
            continue
        os.makedirs(dossier, exist_ok=True)
        req = urllib.request.Request(f"https://api.polyhaven.com/files/{nom}", headers=ua)
        fichiers = json.loads(urllib.request.urlopen(req, timeout=60).read())
        for court, cle in cles.items():
            url = fichiers[cle]["2k"]["jpg"]["url"]
            if not url.startswith("https://dl.polyhaven.org/"):
                raise SystemExit("URL inattendue : " + url)
            donnees = urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=120).read()
            with open(os.path.join(dossier, court + ".jpg"), "wb") as fh:
                fh.write(donnees)
            print("TELECHARGE", nom, court, len(donnees), flush=True)


# ---------------------------------------------------------------- reperes

def rot_cote(i):
    return -i * 2 * math.pi / N


def vers_monde(i, u, v, z=0.0):
    a = i * 2 * math.pi / N
    return (u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a), z)


def placement_salle(i):
    """Origine (Blender) et rotation Z de la salle i, exactement comme placement() de disposition.js."""
    a = i * 2 * math.pi / N
    n = (math.sin(a), -math.cos(a))
    angle = math.atan2(n[0], n[1])
    t = (math.cos(angle), -math.sin(angle))
    loin = APO - SORTIE
    ox, oz = n[0] * loin + t[0] * DECALAGE, n[1] * loin + t[1] * DECALAGE
    return (ox, -oz, 0.0), angle


# ---------------------------------------------------------------- materiaux

def materiaux():
    ancien = W.GENERE
    W.GENERE = GENERE                       # fichiers generes a part, rien n'est ecrit ailleurs
    try:
        m = {
            "pierre": W.mat_asset("Hall_pierre", "sandstone_blocks_08", 3.0, 1024, normale=0.9,
                                  couleur=(0.62, 0.53, 0.42), contraste=0.45, rug=(0.55, 0.85)),
            "sol": W.mat_asset("Hall_sol", "slab_tiles", 3.2, 1024, normale=0.6,
                               couleur=(0.50, 0.45, 0.39), contraste=0.55, rug=(0.28, 0.6)),
        }
    finally:
        W.GENERE = ancien
    m.update({
        "moulure": W.mat_web("Hall_moulure", (0.66, 0.57, 0.46), 0.7),
        "pierre_sombre": W.mat_web("Hall_pierre_sombre", (0.16, 0.14, 0.12), 0.35),
        "metal": W.mat_web("Hall_charpente", (0.20, 0.22, 0.21), 0.45, 1.0, double=True),
        "bronze": W.mat_web("Hall_bronze", (0.62, 0.42, 0.18), 0.32, 1.0, emission=(1.0, 0.72, 0.35),
                            force=0.6),
        "verre": W.mat_web("Hall_verre", (0.86, 0.93, 0.97), 0.05, alpha=0.16),
        "ciel": W.mat_web("Hall_ciel", (0.0, 0.0, 0.0), 1.0, emission=(0.62, 0.78, 1.0), force=2.5, double=True),
        "cadran": W.mat_web("Hall_cadran", (0.95, 0.91, 0.80), 0.4, emission=(1.0, 0.93, 0.78), force=2.2),
        "aiguille": W.mat_web("Hall_aiguille", (0.03, 0.03, 0.03), 0.4, 0.8),
        "vegetal": W.mat_web("Hall_vegetal", (0.06, 0.13, 0.05), 0.8),
        "bois": W.mat_web("Hall_bois", (0.42, 0.26, 0.14), 0.5),
    })
    return m


# ---------------------------------------------------------------- outils de maillage

def _bm_prisme(bm, profil, v0, v1):
    """Profil convexe (u, z) extrude le long de v (repere d'un cote)."""
    a = [bm.verts.new((u, v0, z)) for u, z in profil]
    b = [bm.verts.new((u, v1, z)) for u, z in profil]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    n = len(profil)
    for k in range(n):
        bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))


def objet_bm(nom, bm, mat, col="Architecture", rot_z=0.0, uv=True):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    if uv:
        K.uv_metres(me)
    ob = bpy.data.objects.new(nom, me)
    ob.rotation_euler = (0, 0, rot_z)
    if mat:
        me.materials.append(mat)
    return K.lier(ob, col)


def soustraire(ob, coupe):
    """Booleen exact applique sans operateur (compatible arriere-plan)."""
    mod = ob.modifiers.new("coupe", "BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.solver = "EXACT"
    mod.object = coupe
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.remove(mod)
    ancien = ob.data
    ob.data = me
    me.name = ob.name
    bpy.data.meshes.remove(ancien)
    K.uv_metres(me)
    bpy.data.objects.remove(coupe)


def pentagone(nom, apo, z0, z1, mat):
    r = apo / math.cos(math.pi / N)
    bm = bmesh.new()
    coins = [(math.sin(math.radians(36 + 72 * k)) * r, math.cos(math.radians(36 + 72 * k)) * r) for k in range(N)]
    haut = [bm.verts.new((x, y, z1)) for x, y in coins]
    bas = [bm.verts.new((x, y, z0)) for x, y in coins]
    bm.faces.new(haut)
    bm.faces.new(list(reversed(bas)))
    for k in range(N):
        bm.faces.new((bas[k], bas[(k + 1) % N], haut[(k + 1) % N], haut[k]))
    return objet_bm(nom, bm, mat)


def arc(i, centre_u, rayon, z0, v, n=32, pied=None):
    pts = [] if pied is None else [vers_monde(i, centre_u + rayon, v, pied)]
    pts += [vers_monde(i, centre_u + rayon * math.cos(math.pi * k / n), v, z0 + rayon * math.sin(math.pi * k / n))
            for k in range(n + 1)]
    if pied is not None:
        pts.append(vers_monde(i, centre_u - rayon, v, pied))
    return pts


def cercle(i, centre_u, zc, rayon, v, n=48):
    return [vers_monde(i, centre_u + rayon * math.cos(2 * math.pi * s / n), v, zc + rayon * math.sin(2 * math.pi * s / n))
            for s in range(n)]


# ---------------------------------------------------------------- construction

def sol(m):
    pentagone("Hall_sol", APO, -0.3, 0.0, m["sol"])
    K.cylindre("Hall_medaillon", (0, 0, -0.02), (0, 0, 0.006), 3.3, m["pierre_sombre"], n=64, col="Architecture")
    for i in range(N):
        # seuil (appartient au hall) : sol, jambage droit, linteau
        r = rot_cote(i)
        lu, cu = PU1 - PU0, (PU0 + PU1) / 2
        K.boite(f"Hall_seuil_{i}", (lu, SEUIL + 0.02, 0.3), vers_monde(i, cu, APO + SEUIL / 2 - 0.01, -0.15),
                m["sol"], rot=(0, 0, r), col="Architecture")
        K.boite(f"Hall_jambage_{i}", (0.3, SEUIL + 0.02, 3.0), vers_monde(i, PU1 + 0.15, APO + SEUIL / 2 - 0.01, 1.5),
                m["pierre"], rot=(0, 0, r), col="Architecture")
        K.boite(f"Hall_linteau_{i}", (lu, SEUIL + 0.02, 0.3), vers_monde(i, cu, APO + SEUIL / 2 - 0.01, H_PORTE + 0.15),
                m["pierre"], rot=(0, 0, r), col="Architecture")


def murs(m):
    t = math.tan(math.pi / N)
    for i in range(N):
        r = rot_cote(i)
        bm = bmesh.new()
        plan = [(-FACE * t, FACE), (FACE * t, FACE), (APO * t, APO), (-APO * t, APO)]
        bas = [bm.verts.new((u, v, 0)) for u, v in plan]
        haut = [bm.verts.new((u, v, H_PLAF)) for u, v in plan]
        bm.faces.new(list(reversed(bas)))
        bm.faces.new(haut)
        for k in range(4):
            bm.faces.new((bas[k], bas[(k + 1) % 4], haut[(k + 1) % 4], haut[k]))
        mur = objet_bm(f"Hall_mur_{i}", bm, m["pierre"], rot_z=r)
        bm = bmesh.new()
        _bm_prisme(bm, [(PU0, -0.2), (PU1, -0.2), (PU1, H_PORTE), (PU0, H_PORTE)], FACE - 0.5, APO + 0.5)
        soustraire(mur, objet_bm(f"_coupe_{i}", bm, None, rot_z=r, uv=False))

        vi = FACE
        # grande arcade aveugle : pilastres, archivolte, frise du nom, lunette
        for s, nom in ((-1, "g"), (1, "d")):
            K.boite(f"Hall_pilastre_{i}_{nom}", (0.6, 0.18, ARC_Z), vers_monde(i, ARC_U + s * (ARC_R + 0.3), vi - 0.09,
                    ARC_Z / 2), m["pierre"], 0.02, rot=(0, 0, r), col="Architecture")
        K.tube(f"Hall_archivolte_{i}", arc(i, ARC_U, ARC_R + 0.3, ARC_Z, vi - 0.09), 0.16, m["moulure"],
               col="Architecture")
        K.boite(f"Hall_frise_{i}", (2 * ARC_R + 1.2, 0.2, FRISE[1] - FRISE[0]),
                vers_monde(i, ARC_U, vi - 0.1, sum(FRISE) / 2), m["moulure"], 0.015, rot=(0, 0, r),
                col="Architecture")
        nom = SALLES[i][1]
        K.texte(f"Hall_nom_{i}", nom.upper(), 0.5 if len(nom) < 22 else 0.36,
                vers_monde(i, ARC_U, vi - 0.215, sum(FRISE) / 2), m["bronze"], rot=(math.pi / 2, 0, r), relief=0.02)
        # soubassement sombre, hors de l'entree
        for nom_s, a0, a1 in (("g", -FACE * t + 0.05, PU0 - 0.05), ("d", PU1 + 0.35, FACE * t - 0.05)):
            K.boite(f"Hall_socle_{i}_{nom_s}", (a1 - a0, 0.04, 0.32), vers_monde(i, (a0 + a1) / 2, vi - 0.02, 0.16),
                    m["pierre_sombre"], 0.008, rot=(0, 0, r), col="Architecture")
        # corniche
        K.boite(f"Hall_corniche_{i}", (COTE, 0.45, 0.4), vers_monde(i, 0, vi - 0.22, H_MUR - 0.2),
                m["moulure"], 0.03, rot=(0, 0, r), col="Architecture")
        # pilastre d'angle (a droite du cote ; a gauche se trouve l'entree)
        K.boite(f"Hall_pilastre_angle_{i}", (0.55, 0.2, H_MUR), vers_monde(i, FACE * t - 0.45, vi - 0.1, H_MUR / 2),
                m["pierre"], 0.02, rot=(0, 0, r), col="Architecture")


def plafond_et_verriere(m):
    anneau = pentagone("Hall_plafond", APO, H_MUR, H_PLAF, m["moulure"])
    soustraire(anneau, K.cylindre("_coupe_oculus", (0, 0, H_MUR - 1), (0, 0, H_PLAF + 1), R_OCULUS, None, n=96))
    W.tour("Hall_tambour", [(R_OCULUS + 0.3, H_PLAF - 0.01), (R_OCULUS + 0.3, H_TAMBOUR), (R_OCULUS, H_TAMBOUR),
                            (R_OCULUS, H_PLAF)], m["moulure"], n=96, col="Architecture", angle_vif=40)
    r_lant = 1.3
    t_fin = math.acos(r_lant / R_OCULUS)
    prof = [(R_OCULUS * math.cos(t_fin * k / 16), H_TAMBOUR + FLECHE * math.sin(t_fin * k / 16)) for k in range(17)]
    W.tour("Hall_verriere", prof, m["verre"], n=72, col="Architecture", angle_vif=80)
    for j in range(24):
        a = 2 * math.pi * j / 24
        K.tube(f"Hall_nervure_{j}", [(rr * math.cos(a), rr * math.sin(a), z + 0.02) for rr, z in prof], 0.07,
               m["metal"], col="Architecture")
    for k in (4, 8, 12, 16):
        rr, z = prof[k]
        K.tube(f"Hall_cerce_{k}", [(rr * math.cos(2 * math.pi * s / 72), rr * math.sin(2 * math.pi * s / 72), z + 0.02)
                                   for s in range(72)], 0.06, m["metal"], col="Architecture", cyclique=True)
    K.tube("Hall_cerce_base", [(R_OCULUS * math.cos(2 * math.pi * s / 96), R_OCULUS * math.sin(2 * math.pi * s / 96),
                                H_TAMBOUR + 0.05) for s in range(96)], 0.12, m["metal"], col="Architecture",
           cyclique=True)
    zl = prof[-1][1]
    W.tour("Hall_lanterneau", [(r_lant, zl), (r_lant, zl + 0.9)], m["verre"], n=32, col="Architecture")
    W.tour("Hall_lanterneau_toit", [(r_lant + 0.15, zl + 0.9), (r_lant + 0.15, zl + 1.0), (0.3, zl + 1.5),
                                    (0.0, zl + 1.55)], m["metal"], n=32, col="Architecture")
    # ciel emissif au-dessus de la verriere (le fond du site est sombre) ; masque au rendu Cycles de la carte
    ciel = W.tour("Hall_ciel", [(0.0, 26.0), (10.0, 24.5), (14.0, 20.0), (14.5, 10.6)], m["ciel"], n=48,
                  col="Architecture", angle_vif=89)
    ciel["ciel_web"] = 1


def horloge(m):
    """Horloge monumentale dans la lunette du cote nord (face au depart), a 8 h 01."""
    i, r = 0, rot_cote(0)
    zc, rayon, v = LUNETTE_Z, 1.55, FACE
    K.cylindre("Horloge_cadran", vers_monde(i, ARC_U, v, zc), vers_monde(i, ARC_U, v - 0.06, zc), rayon,
               m["cadran"], n=64, col="Architecture")
    K.tube("Horloge_cerclage", cercle(i, ARC_U, zc, rayon, v - 0.08, 64), 0.1, m["bronze"], col="Architecture",
           cyclique=True)
    for h in range(12):
        a = 2 * math.pi * h / 12
        lg = 0.32 if h % 3 == 0 else 0.18
        d = rayon - 0.15 - lg / 2
        ob = K.boite(f"Horloge_index_{h}", (0.11 if h % 3 == 0 else 0.07, 0.03, lg),
                     vers_monde(i, ARC_U + d * math.sin(a), v - 0.075, zc + d * math.cos(a)), m["aiguille"],
                     col="Architecture")
        ob.matrix_world = Matrix.Translation(ob.location) @ Matrix.Rotation(r, 4, "Z") @ Matrix.Rotation(a, 4, "Y")
    for nom, angle, lg, larg in (("heures", math.radians((8 + 1 / 60) * 30), 0.85, 0.09),
                                 ("minutes", math.radians(6), 1.25, 0.06)):
        ob = K.boite(f"Horloge_{nom}", (larg, 0.025, lg), (0, 0, 0), m["aiguille"], col="Architecture")
        ob.matrix_world = (Matrix.Translation(Vector(vers_monde(i, ARC_U, v - 0.1, zc))) @ Matrix.Rotation(r, 4, "Z")
                           @ Matrix.Rotation(angle, 4, "Y") @ Matrix.Translation((0, 0, lg / 2 - 0.15)))
    K.cylindre("Horloge_axe", vers_monde(i, ARC_U, v - 0.06, zc), vers_monde(i, ARC_U, v - 0.13, zc), 0.07,
               m["bronze"], col="Architecture")


def rosaces(m):
    """Les autres lunettes : oculus sombre cercle de bronze (detail a venir)."""
    for i in range(1, N):
        K.cylindre(f"Rosace_{i}", vers_monde(i, ARC_U, FACE, LUNETTE_Z), vers_monde(i, ARC_U, FACE - 0.04, LUNETTE_Z),
                   1.2, m["pierre_sombre"], n=48, col="Architecture")
        K.tube(f"Rosace_cerclage_{i}", cercle(i, ARC_U, LUNETTE_Z, 1.2, FACE - 0.06), 0.07, m["bronze"],
               col="Architecture", cyclique=True)


def mobilier(m):
    mb = {"bois": m["bois"], "metal": m["metal"]}
    for i in range(N):
        p = Vector(vers_monde(i, ARC_U, APO - 3.4, 0))
        K.banc(f"Banc_{i}", p, rot_cote(i), mb, longueur=2.4)     # assis face au centre
        ob = W.collision(f"col_banc_{i}", (p.x, p.y, 0.45), (2.5, 0.65, 0.9))
        ob.rotation_euler = (0, 0, rot_cote(i))
    W.tour("Banc_rond", [(1.45, 0.0), (2.05, 0.0), (2.05, 0.44), (1.98, 0.47), (1.45, 0.47), (1.45, 0.01)],
           m["moulure"], n=64, col="Mobilier", angle_vif=40)
    W.tour("Jardiniere", [(1.4, 0.0), (1.4, 0.75), (1.28, 0.78), (0.0, 0.8)], m["pierre_sombre"], n=64,
           col="Mobilier", angle_vif=40)
    W.tour("Jardiniere_plantes", [(1.25, 0.78), (1.2, 1.1), (0.9, 1.4), (0.4, 1.6), (0.0, 1.65)], m["vegetal"],
           n=48, col="Mobilier", angle_vif=80)
    col = K.cylindre("col_banc_rond", (0, 0, 0), (0, 0, 0.9), 2.05, None, n=12, col="Collisions")
    col.hide_render = True
    col.display_type = "WIRE"
    col["collision"] = 1
    e = bpy.data.objects.new("plan_hall", None)     # pupitre du plan pose par le site
    e.location = PLAN
    e.rotation_euler = (0, 0, 0)                     # face lisible vers -Y Blender (+Z glTF)
    K.lier(e, "Web")


def collisions():
    """Ferment tout le tour de la place, jambages compris."""
    t = math.tan(math.pi / N)
    for i in range(N):
        r = rot_cote(i)
        bout = APO * t + 0.35
        for nom, a0, a1 in (("g", -bout, PU0), ("d", PU1, bout)):
            ob = W.collision(f"col_hall_mur_{i}_{nom}", vers_monde(i, (a0 + a1) / 2, APO - 0.15, 2.1), (a1 - a0, 0.3, 4.2))
            ob.rotation_euler = (0, 0, r)
        ob = W.collision(f"col_hall_jambage_{i}", vers_monde(i, PU1 + 0.15, APO + SEUIL / 2, 2.1), (0.3, SEUIL + 0.3, 4.2))
        ob.rotation_euler = (0, 0, r)


def depart():
    d = bpy.data.objects.new("depart_visiteur", None)
    d.location = DEPART
    d.empty_display_type = "SINGLE_ARROW"
    d.rotation_euler = (-math.pi / 2, 0, 0)
    K.lier(d, "Web")


def construire(telecharger=True):
    """Construit le hall dans la scene courante (vide). Retourne les materiaux."""
    if telecharger:
        telecharger_textures()
    m = materiaux()
    sol(m)
    murs(m)
    plafond_et_verriere(m)
    horloge(m)
    rosaces(m)
    mobilier(m)
    collisions()
    depart()
    W.basse_resolution_textes(3)
    W.appliquer_tuiles()
    return m


# ---------------------------------------------------------------- export

def ecrire_json(tris, taille):
    gl = W.vers_gltf
    lumieres = [{"nom": "Soleil_verriere", "type": "directionnelle", "couleur": "#fff1dc", "intensite": 2.2,
                 "position": gl((-8.0, -6.0, 30.0)), "cible": [0, 0, 0], "ombre": False}]
    for k in range(3):
        a = math.radians(60 + 120 * k)
        lumieres.append({"nom": f"Lustre_{k}", "type": "point", "couleur": "#ffe2bd", "intensite": 22.0,
                         "position": gl((6.0 * math.sin(a), 6.0 * math.cos(a), 6.5)), "portee": 18, "ombre": False})
    salles = []
    for i, (ident, nom) in enumerate(SALLES):
        o, r = placement_salle(i)
        salles.append({"id": ident, "nom": nom, "cote": i, "origine": gl(o), "rotation_y": round(r, 6),
                       "entree_milieu": gl(vers_monde(i, (PU0 + PU1) / 2, APO, 0))})
    donnees = {
        "salle": "Hall",
        "theme": "Place centrale sous verrière, entrées des cinq salles",
        "fichier": "hall.glb", "unites": "mètres, Y vers le haut (glTF)", "repere": "gltf",
        "triangles": tris, "taille_octets": taille,
        "oeuvres": [],
        "depart": {"noeud": "depart_visiteur", "position": gl(DEPART), "cible": gl((0, 6.0, 2.2)),
                   "hauteur_yeux": 1.6, "regard": "vers -Z : horloge et entrée des Hasards Heureux"},
        "lumieres": lumieres,
        "dimensions": {"apotheme": round(APO, 3), "cote": COTE, "face_murs": round(FACE, 3), "corniche": H_MUR,
                       "sommet_verriere": round(H_TAMBOUR + FLECHE + 1.55, 2), "entree_largeur": SAS[1] - SAS[0],
                       "entree_hauteur": H_PORTE},
        "salles_autour": salles,
        "collisions": {"prefixe": "col_", "note": "boîtes simples, invisibles (extras.collision = 1), tour complet"},
        "rendu_threejs": {
            "conseil": "Aucune lumière dans le .glb. Ciel émissif (Hall_ciel) vu à travers la verrière transparente "
                       "(alphaMode BLEND). Un soleil directionnel sans ombre, trois ponctuelles sous la coupole. "
                       "Cadran et lettres en bronze légèrement émissifs.",
            "renderer": {"toneMapping": "AgXToneMapping", "toneMappingExposure": 1.0,
                         "outputColorSpace": "SRGBColorSpace"},
            "ambiance": {"type": "HemisphereLight", "ciel": "#e8eef5", "sol": "#a08868", "intensite": 0.9}},
    }
    with open(JSON, "w", encoding="utf-8") as fh:
        json.dump(donnees, fh, ensure_ascii=False, indent=2)


def main():
    K.vider_scene()
    construire()
    fautes = W.verifier_materiaux()
    print("MATERIAUX non exportables :", fautes or "aucun", flush=True)
    W.convertir_en_mesh()
    tris = W.triangles()
    taille = W.exporter_glb(GLB)
    ecrire_json(tris, taille)
    print(f"EXPORT {GLB} | triangles {tris} | {taille / 1e6:.2f} Mo", flush=True)


if __name__ == "__main__":
    main()
