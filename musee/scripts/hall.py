"""Nef centrale du musee : une longue galerie rectangulaire sous verriere en berceau, dans l'esprit des
gares devenues musees et des galeries a colonnes du XIXe siecle (references d'architecture seulement).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/hall.py
Produit : web/hall.glb et web/hall.json (nef seule, aucune lumiere dans le .glb).
Le meme constructeur sert a la carte complete (scripts/carte.py). Detail : carte/DISPOSITION-NEF.md.

Repere Blender : X vers l'est, Y vers le nord, Z en haut ; glTF = (x, z, -y). Sol de la nef a z = 0.
Nef interieure : x de -10 a 10, y de -27 a 27. Entree des visiteurs au sud (y = -27), horloge au nord.
Colonnades a x = +-7 portant deux terrasses laterales (z = 4,5) reliees par la terrasse nord, ou arrive
l'escalier monumental (axe central). Six ouvertures de plain-pied, trois par mur long (x = +-10).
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

# ---------------------------------------------------------------- dimensions (metres, repere Blender)
DX = 10.0            # face interieure des murs longs
DY = 27.0            # face interieure des murs de bout
EP = 0.5             # epaisseur des murs
XC = 7.0             # axe des colonnades
ZS = 4.0             # sous-face des terrasses
ZT = 4.5             # sol des terrasses
ZV = 13.0            # naissance de la voute (corniche)
RV = DX              # rayon de la voute : sommet a 23 m
LO, HO = 4.0, 3.4    # ouvertures des salles : largeur, hauteur
COL_Y = [-22 + 4 * k for k in range(11)]          # colonnes laterales : -22 a 18
PIL_Y = [-22 + 4 * k for k in range(13)]          # pilastres hauts : -22 a 26
# escalier : 26 contremarches de 4,5 / 26 m, giron 0,38 m, deux volees de 12 marches et un palier
NM, GIRON = 26, 0.38
HM = ZT / NM
Y0 = 9.04                                          # premiere contremarche
Y_PAL = Y0 + 12 * GIRON                            # debut du palier (13,60)
Y_V2 = Y_PAL + 2.04                                # debut de la seconde volee (15,64)
TF = Y_V2 + 12 * GIRON                             # bord de la terrasse nord (20,20)
LE = 3.0                                           # demi-largeur des marches
ASC = (7.6, 9.6, 22.4, 24.6)                       # ascenseur : x0, x1, y0, y1
DEPART = (0.0, -23.0, 0.0)
PLAN = (-3.4, -21.5, 0.0)

# Six salles : (id, nom, cote -1 ouest / +1 est, y du centre de l'ouverture, teinte de la carte)
SALLES = [
    ("hasards_heureux", "Les Hasards Heureux", -1, -16.0, (1.0, 0.62, 0.25)),
    ("savants_fous", "Les Savants Fous", -1, 0.0, (0.35, 0.8, 1.0)),
    ("concours_lepine", "Le Concours Lépine du Futur", -1, 16.0, (1.0, 0.45, 0.15)),
    ("collectifs", "Les Collectifs", 1, -16.0, (0.45, 1.0, 0.45)),
    ("salle_forte", "La Salle Forte", 1, 0.0, (0.55, 0.7, 1.0)),
    ("casino_futur", "Le Casino du Futur", 1, 16.0, (1.0, 0.25, 0.2)),
]
POLY_HAVEN = ["sandstone_blocks_08", "slab_tiles"]
ARCH, EXPO, MOB = "Architecture", "Exposition", "Mobilier"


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


# ---------------------------------------------------------------- materiaux

def materiaux():
    ancien = W.GENERE
    W.GENERE = GENERE
    try:
        m = {
            "pierre": W.mat_asset("Nef_pierre", "sandstone_blocks_08", 3.0, 1024, normale=0.8,
                                  couleur=(0.52, 0.44, 0.34), contraste=0.45, rug=(0.55, 0.85)),
        }
        cartes = W.textures_carrelage("Nef_sol_dalles", 3.2, 4, 4, [(0.50, 0.45, 0.37), (0.30, 0.27, 0.23)],
                                      joint_m=0.005, joint_coul=(0.12, 0.11, 0.10), rug_carreau=(0.10, 0.26),
                                      variation=0.05, asset_detail="slab_tiles")
        m["sol"] = W.mat_web("Nef_sol", cartes=cartes, tuile=3.2, normale=0.6)
    finally:
        W.GENERE = ancien
    mw = W.mat_web
    m.update({
        "lisse": mw("Nef_pierre_lisse", (0.56, 0.49, 0.39), 0.55),
        "stuc": mw("Nef_stuc", (0.58, 0.51, 0.42), 0.75, double=True),
        "panneau": mw("Nef_panneau", (0.24, 0.20, 0.16), 0.7),
        "sombre": mw("Nef_marbre_sombre", (0.035, 0.032, 0.03), 0.18),
        "marbre": mw("Nef_marbre_blanc", (0.82, 0.80, 0.76), 0.22),
        "metal": mw("Nef_charpente", (0.10, 0.12, 0.115), 0.45, 0.85, double=True),
        "bronze": mw("Nef_bronze", (0.45, 0.28, 0.12), 0.34, 1.0),
        "or": mw("Nef_dorure", (0.86, 0.64, 0.30), 0.28, 1.0),
        "acier": mw("Nef_acier_poli", (0.9, 0.9, 0.9), 0.06, 1.0),
        "verre": mw("Nef_verre", (0.85, 0.92, 0.95), 0.04, alpha=0.12),
        "vitrine": mw("Nef_verre_vitrine", (0.9, 0.95, 0.95), 0.02, alpha=0.08),
        "cadran": mw("Nef_cadran", (0.93, 0.89, 0.78), 0.35, emission=(1.0, 0.9, 0.72), force=1.2),
        "aiguille": mw("Nef_aiguille", (0.02, 0.02, 0.02), 0.4, 0.8),
        "globe": mw("Nef_globe", (0.95, 0.9, 0.8), 0.3, emission=(1.0, 0.82, 0.58), force=6.0),
        "bois": mw("Nef_bois", (0.30, 0.17, 0.08), 0.45),
        "ciel": mw("Nef_ciel", (0.0, 0.0, 0.0), 1.0, emission=(0.62, 0.78, 1.0), force=2.5, double=True),
        "porte": mw("Nef_porte_vitree", (0.6, 0.65, 0.66), 0.1, emission=(0.85, 0.9, 1.0), force=1.0),
    })
    return m


# ---------------------------------------------------------------- outils

def bx(nom, x0, y0, z0, x1, y1, z1, mat, biseau=0.0, col=ARCH):
    return K.boite(nom, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat,
                   biseau, col=col)


def finir(nom, bm, mat, col=ARCH, lisse=None):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    if lisse:
        for p in me.polygons:
            p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(lisse))
    K.uv_metres(me)
    ob = bpy.data.objects.new(nom, me)
    if mat:
        me.materials.append(mat)
    return K.lier(ob, col)


def prisme(nom, pts, axe, a0, a1, mat, col=ARCH):
    """Profil plan extrude : axe 'x' -> pts en (y, z), axe 'y' -> pts en (x, z)."""
    def v(p, a):
        return (a, p[0], p[1]) if axe == "x" else (p[0], a, p[1])
    bm = bmesh.new()
    A = [bm.verts.new(v(p, a0)) for p in pts]
    B = [bm.verts.new(v(p, a1)) for p in pts]
    bm.faces.new(A)
    bm.faces.new(list(reversed(B)))
    n = len(pts)
    for k in range(n):
        bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
    return finir(nom, bm, mat, col)


def tube(nom, pts, r, mat, res=1, cyclique=False, col=ARCH):
    ob = K.tube(nom, pts, r, mat, col=col, cyclique=cyclique)
    ob.data.bevel_resolution = res
    return ob


def arc_pt(t, r=RV, y=0.0):
    """Point de la voute : t = 0 a l'est, pi a l'ouest."""
    return (r * math.cos(t), y, ZV + r * math.sin(t))


def surface_voute(nom, r, t0, t1, n, mat, y0=-DY, y1=DY, col=ARCH):
    bm = bmesh.new()
    A = [bm.verts.new(arc_pt(t0 + (t1 - t0) * i / n, r, y0)) for i in range(n + 1)]
    B = [bm.verts.new(arc_pt(t0 + (t1 - t0) * i / n, r, y1)) for i in range(n + 1)]
    for i in range(n):
        bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    return finir(nom, bm, mat, col, lisse=30)


def sol_praticable(nom, coins):
    """Surface praticable invisible (sol_*) : quatre coins (x, y, z)."""
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(c) for c in coins], [], [(0, 1, 2, 3)])
    if me.polygons[0].normal.z < 0:
        me.flip_normals()
    ob = bpy.data.objects.new(nom, me)
    ob.display_type = "WIRE"
    ob.hide_render = True
    ob["sol"] = 1
    return K.lier(ob, "Sols")


def mesh_tour(nom, profil, mat, n=24):
    ob = W.tour(nom + "_modele", profil, mat, n=n, col="Modeles")
    me = ob.data
    me.name = nom
    bpy.data.objects.remove(ob)
    return me


# ---------------------------------------------------------------- enveloppe

def enveloppe(m):
    bx("Nef_sol", -DX - EP, -DY - EP, -0.3, DX + EP, DY + EP, 0.0, m["sol"])
    # allee centrale : tapis de marbre sombre cerne de laiton
    bx("Nef_allee", -1.5, -26.0, 0.0, 1.5, 8.6, 0.004, m["sombre"])
    for s in (-1, 1):
        bx(f"Nef_allee_filet_{s}", s * 1.62 - 0.05, -26.0, 0.0, s * 1.62 + 0.05, 8.6, 0.005, m["or"])
    for s, cote in ((-1, "ouest"), (1, "est")):
        # mur long, decoupe par les trois ouvertures (boites jointives)
        xs = sorted((s * DX, s * (DX + EP)))
        trous = [y for (_, _, c, y, _) in SALLES if c == s]
        bords = [-DY - EP] + sum(([y - LO / 2, y + LO / 2] for y in trous), []) + [DY + EP]
        for k in range(0, len(bords), 2):
            bx(f"Nef_mur_{cote}_{k // 2}", xs[0], bords[k], 0, xs[1], bords[k + 1], ZV, m["pierre"])
        for y in trous:
            bx(f"Nef_mur_{cote}_dessus_{y:+.0f}", xs[0], y - LO / 2, HO, xs[1], y + LO / 2, ZV, m["pierre"])
    for s, cote in ((-1, "sud"), (1, "nord")):
        ys = sorted((s * DY, s * (DY + EP)))
        bx(f"Nef_mur_{cote}", -DX - EP, ys[0], 0, DX + EP, ys[1], ZV, m["pierre"])
    # corniches et frises hautes
    for s in (-1, 1):
        x0, x1 = sorted((s * DX, s * (DX - 0.55)))
        bx(f"Nef_corniche_{s}", x0, -DY, ZV - 0.45, x1, DY, ZV, m["lisse"], 0.03)
        x0, x1 = sorted((s * DX, s * (DX - 0.3)))
        bx(f"Nef_bandeau_{s}", x0, -DY, ZV - 0.9, x1, DY, ZV - 0.6, m["lisse"], 0.02)
        y0, y1 = sorted((s * DY, s * (DY - 0.55)))
        bx(f"Nef_corniche_bout_{s}", -DX, y0, ZV - 0.45, DX, y1, ZV, m["lisse"], 0.03)


def murs_hauts(m):
    """Au-dessus des terrasses : pilastres, arcades aveugles et medaillons dores."""
    for s, cote in ((-1, "o"), (1, "e")):
        f = s * DX
        for k, y in enumerate(PIL_Y):
            x0, x1 = sorted((f, f - s * 0.16))
            bx(f"Pilastre_{cote}_{k}", x0, y - 0.32, ZT, x1, y + 0.32, ZV - 0.9, m["lisse"], 0.02)
            x0, x1 = sorted((f, f - s * 0.24))
            bx(f"Pilastre_chap_{cote}_{k}", x0, y - 0.42, ZV - 1.25, x1, y + 0.42, ZV - 0.9, m["lisse"], 0.02)
            bx(f"Pilastre_base_{cote}_{k}", x0, y - 0.42, ZT, x1, y + 0.42, ZT + 0.35, m["lisse"], 0.02)
        for k in range(len(PIL_Y) - 1):
            y = PIL_Y[k] + 2.0
            r = 1.25
            pts = [(y - r, 5.5), (y + r, 5.5)] + [(y + r * math.cos(math.pi * i / 16), 9.4 + r * math.sin(math.pi * i / 16))
                                                  for i in range(17)]
            x0, x1 = sorted((f, f - s * 0.04))
            prisme(f"Arcade_{cote}_{k}", pts, "x", x0, x1, m["panneau"])
            bord = [(f - s * 0.07, y - r - 0.12, 5.4)] + [
                (f - s * 0.07, y + (r + 0.12) * math.cos(math.pi * i / 20), 9.4 + (r + 0.12) * math.sin(math.pi * i / 20))
                for i in range(20, -1, -1)] + [(f - s * 0.07, y + r + 0.12, 5.4)]
            tube(f"Arcade_moulure_{cote}_{k}", bord, 0.08, m["lisse"])
            x0, x1 = sorted((f, f - s * 0.22))
            bx(f"Arcade_appui_{cote}_{k}", x0, y - r - 0.25, 5.3, x1, y + r + 0.25, 5.45, m["lisse"], 0.015)
            # medaillon : anneau dore et rosace
            K.cylindre(f"Medaillon_{cote}_{k}", (f - s * 0.04, y, 9.3), (f - s * 0.1, y, 9.3), 0.55, m["stuc"], n=32,
                       col=ARCH)
            ring = [(f - s * 0.1, y + 0.62 * math.cos(2 * math.pi * i / 32), 9.3 + 0.62 * math.sin(2 * math.pi * i / 32))
                    for i in range(32)]
            tube(f"Medaillon_or_{cote}_{k}", ring, 0.05, m["or"], cyclique=True)
            K.cylindre(f"Medaillon_coeur_{cote}_{k}", (f - s * 0.1, y, 9.3), (f - s * 0.2, y, 9.3), 0.18, m["or"],
                       r2=0.1, n=16, col=ARCH)


# ---------------------------------------------------------------- colonnades et terrasses

def colonne_mesh(m):
    bm = W.tour("Colonne", [(0.40, 0.25), (0.40, 0.31), (0.36, 0.36), (0.33, 0.42), (0.32, 0.5), (0.29, 3.12),
                            (0.31, 3.16), (0.31, 3.2), (0.29, 3.22), (0.36, 3.3), (0.41, 3.42), (0.41, 3.46)],
                n=24, donnees=True)
    for z0, z1, c in ((0.0, 0.25, 0.92), (3.46, 3.6, 0.92)):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, (z0 + z1) / 2))
                              @ Matrix.Diagonal((c, c, z1 - z0, 1)))
    return W.maillage_partage("Colonne", bm, m["lisse"])


def balustre_mesh(m):
    bm = W.tour("Balustre", [(0.07, 0.0), (0.07, 0.05), (0.05, 0.08), (0.06, 0.2), (0.095, 0.36), (0.06, 0.52),
                             (0.04, 0.6), (0.06, 0.64), (0.06, 0.68)], n=10, donnees=True)
    return W.maillage_partage("Balustre", bm, m["lisse"])


def balustrade(nom, p0, p1, z, mb, m):
    """Balustrade droite de p0 a p1 (x, y) au niveau z : plinthe, balustres, main courante."""
    a, b = Vector((*p0, 0)), Vector((*p1, 0))
    d = b - a
    lg = d.length
    ang = math.atan2(d.y, d.x)
    centre = (a + b) / 2
    for suf, z0, z1, ep in (("plinthe", 0, 0.12, 0.26), ("lisse", 0.8, 0.95, 0.24)):
        ob = K.boite(f"{nom}_{suf}", (lg, ep, z1 - z0), (centre.x, centre.y, z + (z0 + z1) / 2), m["lisse"], 0.015,
                     rot=(0, 0, ang), col=ARCH)
    n = int(lg / 0.3)
    for i in range(n):
        p = a + d * ((i + 0.5) / n)
        W.instance(f"{nom}_b{i}", mb, (p.x, p.y, z + 0.12), col=ARCH)
    W.collision(f"col_{nom}", (centre.x, centre.y, z + 0.6), (lg, 0.3, 1.2)).rotation_euler = (0, 0, ang)


def colonnades(m):
    mc = colonne_mesh(m)
    mb = balustre_mesh(m)
    poses = [(s * XC, y) for s in (-1, 1) for y in COL_Y] + [(s * x, TF) for s in (-1, 1) for x in (XC, 4.6)]
    for k, (x, y) in enumerate(poses):
        W.instance(f"Colonne_{k}", mc, (x, y, 0), col=ARCH)
        W.collision(f"col_colonne_{k}", (x, y, 1.8), (0.92, 0.92, 3.6))
    for s, cote in ((-1, "o"), (1, "e")):
        # entablement (architrave + rive de la terrasse) et terrasse laterale
        x0, x1 = sorted((s * (XC - 0.46), s * (XC + 0.46)))
        bx(f"Entablement_{cote}", x0, -DY, 3.6, x1, TF + 0.46, ZT - 0.01, m["lisse"], 0.02)
        x0, x1 = sorted((s * (XC - 0.58), s * (XC + 0.12)))
        bx(f"Entablement_corniche_{cote}", x0, -DY, ZT - 0.14, x1, TF + 0.58, ZT + 0.02, m["lisse"], 0.02)
        x0, x1 = sorted((s * XC, s * DX))
        bx(f"Terrasse_{cote}", x0, -DY, ZS, x1, TF, ZT - 0.01, m["lisse"])
        bx(f"Terrasse_sol_{cote}", x0, -DY, ZT - 0.01, x1, TF, ZT, m["sol"])
        for y in COL_Y:      # poutres sous la terrasse, de la colonne au mur
            bx(f"Poutre_{cote}_{y:+.0f}", x0, y - 0.22, 3.6, x1, y + 0.22, ZS, m["lisse"], 0.02)
        balustrade(f"Balustrade_{cote}", (s * (XC - 0.1), -DY), (s * (XC - 0.1), TF - 0.1), ZT, mb, m)
        # noms des salles sur la frise, face a la nef
        for ident, nom, c, y, _ in SALLES:
            if c != s:
                continue
            ob = K.texte(f"Frise_{ident}", nom.upper(), 0.3, (s * (XC - 0.46) - s * 0.012, y, 4.02), m["or"],
                         rot=(math.pi / 2, 0, -s * math.pi / 2), relief=0.02)
    # terrasse nord (percee pour l'ascenseur)
    ax0, ax1, ay0, ay1 = ASC
    for nom, x0, y0, x1, y1 in (("a", -DX, TF, ax0, DY), ("b", ax0, TF, DX, ay0), ("c", ax0, ay1, DX, DY),
                                ("d", ax1, ay0, DX, ay1)):
        bx(f"Terrasse_nord_{nom}", x0, y0, ZS, x1, y1, ZT - 0.01, m["lisse"])
        bx(f"Terrasse_nord_sol_{nom}", x0, y0, ZT - 0.01, x1, y1, ZT, m["sol"])
    for s in (-1, 1):
        x0, x1 = sorted((s * (LE + 0.35), s * (XC + 0.46)))
        bx(f"Entablement_nord_{s}", x0, TF - 0.46, 3.6, x1, TF + 0.2, ZT - 0.01, m["lisse"], 0.02)
        balustrade(f"Balustrade_nord_{s}", (s * (LE + 0.35), TF + 0.1), (s * (XC - 0.1), TF + 0.1), ZT, mb, m)
    # sols praticables des terrasses
    sol_praticable("sol_terrasse_nord", [(-DX, TF, ZT), (DX, TF, ZT), (DX, DY, ZT), (-DX, DY, ZT)])
    for s, cote in ((-1, "ouest"), (1, "est")):
        x0, x1 = sorted((s * XC, s * DX))
        sol_praticable(f"sol_terrasse_{cote}", [(x0, -DY, ZT), (x1, -DY, ZT), (x1, TF, ZT), (x0, TF, ZT)])


# ---------------------------------------------------------------- ouvertures des salles

def ouvertures(m):
    for ident, nom, s, y, _ in SALLES:
        f = s * DX
        # encadrement : jambages, linteau a clef, nom grave dore, seuil de marbre
        for c in (-1, 1):
            x0, x1 = sorted((f, f - s * 0.16))
            bx(f"Ouv_jambage_{ident}_{c}", x0, y + c * (LO / 2 + 0.17) - 0.17, 0, x1, y + c * (LO / 2 + 0.17) + 0.17,
               HO, m["lisse"], 0.02)
            bx(f"Ouv_base_{ident}_{c}", *sorted((f, f - s * 0.2))[:1], y + c * (LO / 2 + 0.17) - 0.2, 0,
               *sorted((f, f - s * 0.2))[1:], y + c * (LO / 2 + 0.17) + 0.2, 0.32, m["sombre"], 0.01)
        x0, x1 = sorted((f, f - s * 0.18))
        bx(f"Ouv_linteau_{ident}", x0, y - LO / 2 - 0.34, HO, x1, y + LO / 2 + 0.34, 3.92, m["lisse"], 0.02)
        K.texte(f"Ouv_nom_{ident}", nom, 0.17 if len(nom) > 20 else 0.2,
                (f - s * 0.19, y, 3.66), m["or"], rot=(math.pi / 2, 0, -s * math.pi / 2), relief=0.01)
        x0, x1 = sorted((s * DX, s * (DX + EP)))
        bx(f"Ouv_seuil_{ident}", x0, y - LO / 2, 0.0, x1, y + LO / 2, 0.005, m["sombre"])
        # plinthe sombre au pied du mur, hors des ouvertures
    for s, cote in ((-1, "o"), (1, "e")):
        trous = sorted(y for (_, _, c, y, _) in SALLES if c == s)
        bords = [-DY] + sum(([y - LO / 2 - 0.4, y + LO / 2 + 0.4] for y in trous), []) + [DY]
        x0, x1 = sorted((s * DX, s * (DX - 0.03)))
        for k in range(0, len(bords), 2):
            bx(f"Plinthe_{cote}_{k}", x0, bords[k], 0, x1, bords[k + 1], 0.3, m["sombre"])


# ---------------------------------------------------------------- voute et lunettes

def voute(m):
    T = math.radians(35)
    surface_voute("Voute_verre", RV, T, math.pi - T, 40, m["verre"])
    for s, (t0, t1) in ((1, (0.0, T)), (-1, (math.pi - T, math.pi))):
        surface_voute(f"Voute_stuc_{s}", RV, t0, t1, 10, m["stuc"])
        rangs = [t0 + (t1 - t0) * i / 3 for i in range(4)]
        for i, t in enumerate(rangs):
            tube(f"Caisson_long_{s}_{i}", [arc_pt(t, RV - 0.06, -DY), arc_pt(t, RV - 0.06, DY)], 0.07, m["stuc"], 0)
        for j in range(28):
            y = -DY + 2 * j
            tube(f"Caisson_trav_{s}_{j}", [arc_pt(t0 + (t1 - t0) * i / 6, RV - 0.06, y) for i in range(7)], 0.07,
                 m["stuc"], 0)
            if j == 27:
                continue
            for i in range(3):
                t = (rangs[i] + rangs[i + 1]) / 2
                p = Vector(arc_pt(t, RV - 0.02, y + 1.0))
                q = Vector(arc_pt(t, RV - 0.14, y + 1.0))
                K.cylindre(f"Rosace_{s}_{j}_{i}", p, q, 0.22, m["or"], r2=0.12, n=12, col=ARCH)
    # fermes metalliques treillissees, tous les 4 m
    for j, y in enumerate(range(-26, 27, 4)):
        ext = [arc_pt(math.pi * i / 36, RV - 0.12, y) for i in range(37)]
        inte = [arc_pt(math.pi * i / 36, RV - 0.62, y) for i in range(37)]
        tube(f"Ferme_ext_{j}", ext, 0.09, m["metal"], 1)
        tube(f"Ferme_int_{j}", inte, 0.09, m["metal"], 1)
        zig = [ext[i] if i % 2 == 0 else inte[i] for i in range(37)]
        tube(f"Ferme_treillis_{j}", zig, 0.045, m["metal"], 0)
    # pannes et petits fers de la verriere
    for i in range(13):
        t = T + (math.pi - 2 * T) * i / 12
        tube(f"Panne_{i}", [arc_pt(t, RV - 0.05, -DY), arc_pt(t, RV - 0.05, DY)], 0.05, m["metal"], 0)
    for j in range(27):
        y = -DY + 1 + 2 * j
        tube(f"Petit_fer_{j}", [arc_pt(T + (math.pi - 2 * T) * i / 12, RV - 0.04, y) for i in range(13)], 0.025,
             m["metal"], 0)
    # lunettes vitrees des deux bouts, a meneaux et traverses
    for s, cote in ((-1, "sud"), (1, "nord")):
        y = s * (DY + 0.25)
        pts = [(RV * math.cos(math.pi * i / 48), ZV + RV * math.sin(math.pi * i / 48)) for i in range(49)]
        y0, y1 = sorted((y - 0.01, y + 0.01))
        prisme(f"Lunette_verre_{cote}", pts, "y", y0, y1, m["verre"])
        yb = s * (DY - 0.05)
        tube(f"Lunette_arc_{cote}", [(px, yb, pz) for px, pz in pts], 0.32, m["lisse"], 1)
        ym = s * (DY + 0.15)
        for k in range(-5, 6):
            x = 1.6 * k
            h = math.sqrt(RV * RV - x * x)
            tube(f"Lunette_meneau_{cote}_{k}", [(x, ym, ZV), (x, ym, ZV + h)], 0.05, m["metal"], 0)
        for k in range(1, 6):
            z = ZV + 1.6 * k
            w = math.sqrt(RV * RV - (z - ZV) ** 2)
            tube(f"Lunette_traverse_{cote}_{k}", [(-w, ym, z), (w, ym, z)], 0.05, m["metal"], 0)
    # ciel emissif pour le site (masque au rendu Cycles de la carte)
    bm = bmesh.new()
    R2, Y2 = 13.5, DY + 3
    A = [bm.verts.new((R2 * math.cos(math.pi * i / 24), -Y2, ZV - 3 + R2 * math.sin(math.pi * i / 24))) for i in range(25)]
    B = [bm.verts.new((v.co.x, Y2, v.co.z)) for v in A]
    for i in range(24):
        bm.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
    bm.faces.new(A)
    bm.faces.new(list(reversed(B)))
    ciel = finir("Nef_ciel", bm, m["ciel"], col=ARCH)
    ciel["ciel_web"] = 1


# ---------------------------------------------------------------- horloge et murs de bout

def horloge(m):
    """Horloge monumentale devant la lunette nord, a 8 h 01."""
    c = Vector((0.0, DY - 0.1, 17.4))
    R = 2.7
    K.cylindre("Horloge_cadran", c, c - Vector((0, 0.08, 0)), R, m["cadran"], n=72, col=ARCH)
    for k, (rr, ep) in enumerate(((R + 0.12, 0.14), (R + 0.42, 0.08), (R - 0.55, 0.03))):
        tube(f"Horloge_cerclage_{k}", [(c.x + rr * math.cos(2 * math.pi * i / 72), c.y - 0.12, c.z + rr * math.sin(2 * math.pi * i / 72))
                                       for i in range(72)], ep, m["or"], 2, cyclique=True)
    chiffres = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for h in range(12):
        a = 2 * math.pi * h / 12
        d = R - 0.32
        K.texte(f"Horloge_chiffre_{h}", chiffres[h], 0.34, (c.x + d * math.sin(a), c.y - 0.1, c.z + d * math.cos(a)),
                m["aiguille"], rot=(math.pi / 2, a, 0), relief=0.01)
    for h in range(60):
        a = 2 * math.pi * h / 60
        d = R - 0.62
        ob = K.boite(f"Horloge_minute_{h}", (0.03 if h % 5 else 0.07, 0.02, 0.12), (0, 0, 0), m["aiguille"], col=ARCH)
        ob.matrix_world = Matrix.Translation((c.x + d * math.sin(a), c.y - 0.1, c.z + d * math.cos(a))) @ Matrix.Rotation(a, 4, "Y")
    for nom, angle, lg, larg in (("heures", math.radians((8 + 1 / 60) * 30), 1.5, 0.16),
                                 ("minutes", math.radians(6), 2.25, 0.1)):
        ob = K.boite(f"Horloge_{nom}", (larg, 0.03, lg), (0, 0, 0), m["aiguille"], col=ARCH)
        ob.matrix_world = (Matrix.Translation(c - Vector((0, 0.16, 0))) @ Matrix.Rotation(angle, 4, "Y")
                           @ Matrix.Translation((0, 0, lg / 2 - 0.3)))
    K.cylindre("Horloge_axe", c - Vector((0, 0.08, 0)), c - Vector((0, 0.22, 0)), 0.12, m["or"], n=16, col=ARCH)
    # couronne et volutes dorees sous le cadran
    K.cylindre("Horloge_console", (0, DY - 0.15, 14.0), (0, DY - 0.6, 14.0), 0.5, m["or"], r2=0.2, n=24, col=ARCH)


def murs_de_bout(m):
    # nord : inscription, porte du belvedere sur la terrasse
    K.texte("Inscription_nord", "MUSÉE DES RÉUSSITES DE L'HUMANITÉ", 0.5, (0, DY - 0.03, 11.6), m["or"], relief=0.02)
    K.texte("Dates_nord", "2006  -  2046", 0.42, (0, DY - 0.03, 10.85), m["or"], relief=0.02)
    for s in (-1, 1):
        bx(f"Belvedere_jambage_{s}", s * 2.2 - 0.2, DY - 0.2, ZT, s * 2.2 + 0.2, DY, ZT + 3.6, m["lisse"], 0.02)
    bx("Belvedere_porte", -2.0, DY - 0.04, ZT, 2.0, DY, ZT + 3.4, m["porte"])
    bx("Belvedere_linteau", -2.5, DY - 0.24, ZT + 3.4, 2.5, DY, ZT + 3.9, m["lisse"], 0.02)
    for k in range(-3, 4):
        bx(f"Belvedere_petit_bois_{k}", k * 0.57 - 0.02, DY - 0.07, ZT, k * 0.57 + 0.02, DY - 0.03, ZT + 3.4, m["metal"])
    # sud : grand portail d'entree vitre et inscription
    r = 2.6
    pts = [(-r, 0.0), (r, 0.0)] + [(r * math.cos(math.pi * i / 24), 5.2 + r * math.sin(math.pi * i / 24)) for i in range(25)]
    prisme("Portail_vitre", [pts[1]] + pts[2:] + [pts[0]], "y", -DY, -DY + 0.04, m["porte"])
    tube("Portail_arc", [(-r - 0.25, -DY + 0.12, 0.0)] + [((r + 0.25) * math.cos(math.pi * i / 24), -DY + 0.12,
                                                         5.2 + (r + 0.25) * math.sin(math.pi * i / 24)) for i in range(24, -1, -1)]
         + [(r + 0.25, -DY + 0.12, 0.0)], 0.22, m["lisse"], 1)
    for k in range(-4, 5):
        x = k * 0.58
        h = 5.2 + math.sqrt(max(r * r - x * x, 0))
        bx(f"Portail_meneau_{k}", x - 0.03, -DY + 0.04, 0, x + 0.03, -DY + 0.09, h, m["metal"])
    for z in (2.4, 5.2):
        bx(f"Portail_traverse_{z}", -r, -DY + 0.04, z - 0.04, r, -DY + 0.1, z + 0.04, m["metal"])
    K.texte("Inscription_sud", "2006  -  2046", 0.5, (0, -DY + 0.03, 9.2), m["or"], rot=(math.pi / 2, 0, math.pi), relief=0.02)
    W.collision("col_portail", (0, -DY + 0.2, 2), (5.6, 0.4, 4))


# ---------------------------------------------------------------- escalier et ascenseur

def escalier(m):
    for k in range(1, 13):
        bx(f"Marche_v1_{k:02d}", -LE, Y0 + (k - 1) * GIRON, 0, LE, Y0 + k * GIRON, k * HM, m["lisse"], 0.012)
        bx(f"Nez_v1_{k:02d}", -LE, Y0 + (k - 1) * GIRON - 0.012, k * HM - 0.03, LE, Y0 + (k - 1) * GIRON + 0.03,
           k * HM + 0.002, m["marbre"])
    bx("Palier", -LE, Y_PAL, 0, LE, Y_V2, 13 * HM, m["lisse"], 0.012)
    bx("Palier_dalle", -LE + 0.3, Y_PAL + 0.3, 13 * HM, LE - 0.3, Y_V2 - 0.3, 13 * HM + 0.004, m["sombre"])
    for j in range(14, 26):
        y = Y_V2 + (j - 14) * GIRON
        bx(f"Marche_v2_{j:02d}", -LE, y, 0, LE, y + GIRON, j * HM, m["lisse"], 0.012)
        bx(f"Nez_v2_{j:02d}", -LE, y - 0.012, j * HM - 0.03, LE, y + 0.03, j * HM + 0.002, m["marbre"])
    bx("Escalier_massif", -LE, TF - 0.01, 0, LE, TF + 0.4, ZS, m["lisse"])
    # tapis rouge au centre des marches : bande sur chaque giron
    tapis = W.mat_web("Nef_tapis", (0.32, 0.03, 0.03), 0.9)
    for k in range(1, 26):
        if k == 13:
            continue
        y = (Y0 + (k - 1) * GIRON) if k < 13 else (Y_V2 + (k - 14) * GIRON)
        bx(f"Tapis_{k:02d}", -1.3, y + 0.03, k * HM, 1.3, y + GIRON, k * HM + 0.006, tapis)
    bx("Tapis_palier", -1.3, Y_PAL, 13 * HM, 1.3, Y_V2, 13 * HM + 0.008, tapis)
    # limons-parapets de pierre, a main courante de bronze
    haut = [(Y0 - 0.5, 1.0), (Y0, 1.0), (Y_PAL, 13 * HM + 1.0), (Y_V2, 13 * HM + 1.0), (TF, ZT + 1.0)]
    for s in (-1, 1):
        x0, x1 = sorted((s * LE, s * (LE + 0.35)))
        prisme(f"Limon_{s}", [(Y0 - 0.5, 0.0), (TF + 0.4, 0.0), (TF + 0.4, ZT + 1.0)] + list(reversed(haut)), "x", x0, x1,
               m["lisse"])
        tube(f"Main_courante_{s}", [(s * (LE + 0.175), y, z + 0.05) for y, z in haut] + [(s * (LE + 0.175), TF + 0.4, ZT + 1.05)],
             0.05, m["bronze"], 2)
        for (ya, za), (yb, zb) in zip(haut, haut[1:]):
            W.collision(f"col_limon_{s}_{ya:.1f}", (s * (LE + 0.175), (ya + yb) / 2, (max(za, zb)) / 2 + 0.1),
                        (0.4, yb - ya, max(za, zb) + 0.2))
        # piedestal de depart et lampadaire
        bx(f"Escalier_de_{s}", s * (LE + 0.175) - 0.4, Y0 - 1.1, 0, s * (LE + 0.175) + 0.4, Y0 - 0.3, 1.1, m["lisse"], 0.03)
        lampadaire(f"Lampadaire_escalier_{s}", (s * (LE + 0.175), Y0 - 0.7, 1.1), m, 3.2)
        W.collision(f"col_escalier_de_{s}", (s * (LE + 0.175), Y0 - 0.7, 1.5), (0.8, 0.8, 3.0))
    W.collision("col_escalier_dessous", (0, TF + 0.2, ZS / 2), (2 * LE + 0.7, 0.4, ZS))
    # surfaces praticables (marches fusionnees en rampes)
    sol_praticable("sol_escalier_volee_1", [(-LE, Y0, 0.0), (LE, Y0, 0.0), (LE, Y_PAL, 13 * HM), (-LE, Y_PAL, 13 * HM)])
    sol_praticable("sol_escalier_palier", [(-LE, Y_PAL, 13 * HM), (LE, Y_PAL, 13 * HM), (LE, Y_V2, 13 * HM),
                                           (-LE, Y_V2, 13 * HM)])
    sol_praticable("sol_escalier_volee_2", [(-LE, Y_V2, 13 * HM), (LE, Y_V2, 13 * HM), (LE, TF, ZT), (-LE, TF, ZT)])


def ascenseur(m):
    x0, x1, y0, y1 = ASC
    for k, (x, y) in enumerate(((x0, y0), (x1, y0), (x0, y1), (x1, y1))):
        bx(f"Ascenseur_poteau_{k}", x - 0.06, y - 0.06, 0, x + 0.06, y + 0.06, ZT + 2.8, m["bronze"])
    for nom, a, b, c, d in (("s", x0, y0 - 0.02, x1, y0 + 0.02), ("n", x0, y1 - 0.02, x1, y1 + 0.02),
                            ("e", x1 - 0.02, y0, x1 + 0.02, y1)):
        bx(f"Ascenseur_vitre_{nom}", a, b, 0, c, d, ZT + 2.8, m["vitrine"])
    for z in (0.02, 2.4, ZT + 2.4, ZT + 2.8):
        bx(f"Ascenseur_cerce_{z:.1f}", x0 - 0.05, y0 - 0.05, z - 0.04, x1 + 0.05, y1 + 0.05, z + 0.04, m["bronze"])
    bx("Ascenseur_cabine_sol", x0 + 0.08, y0 + 0.08, 0.0, x1 - 0.08, y1 - 0.08, 0.05, m["bois"])
    W.collision("col_ascenseur", ((x0 + x1) / 2, (y0 + y1) / 2, ZT), (x1 - x0, y1 - y0, 2 * ZT))
    for z, nom in ((0.0, "bas"), (ZT, "haut")):
        e = bpy.data.objects.new(f"ascenseur_{nom}", None)
        e.location = (x0 - 0.7, (y0 + y1) / 2, z)
        K.lier(e, "Web")
    K.texte("Ascenseur_panneau", "Ascenseur : terrasses", 0.14, (x0 - 0.02, (y0 + y1) / 2, 2.6), m["or"],
            rot=(math.pi / 2, 0, -math.pi / 2), relief=0.005)


# ---------------------------------------------------------------- exposition centrale

def lampadaire(nom, base, m, h=3.6):
    x, y, z = base
    W.tour(nom + "_fut", [(0.22, 0.0), (0.22, 0.12), (0.12, 0.25), (0.07, 0.5), (0.06, h - 0.3), (0.1, h - 0.15),
                          (0.06, h), (0.0, h + 0.02)], m["bronze"], n=16, pos=(x, y, z), col=MOB)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        p = (x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), z + h - 0.25)
        tube(f"{nom}_bras_{k}", [(x, y, z + h - 0.5), (x + 0.3 * math.cos(a), y + 0.3 * math.sin(a), z + h - 0.45),
                                 (p[0], p[1], p[2] - 0.05)], 0.025, m["bronze"], 1, col=MOB)
        W.tour(f"{nom}_globe_{k}", [(0.0, -0.17), (0.12, -0.12), (0.17, 0.0), (0.12, 0.12), (0.0, 0.17)], m["globe"],
               n=16, pos=(p[0], p[1], p[2] + 0.12), col=MOB)
    W.tour(f"{nom}_globe_haut", [(0.0, -0.2), (0.14, -0.14), (0.2, 0.0), (0.14, 0.14), (0.0, 0.2)], m["globe"], n=16,
           pos=(x, y, z + h + 0.2), col=MOB)


def piedestal(nom, x, y, m, h=1.05, c=0.95, titre=None):
    bx(f"{nom}_socle", x - c / 2 - 0.06, y - c / 2 - 0.06, 0, x + c / 2 + 0.06, y + c / 2 + 0.06, 0.14, m["sombre"], 0.01, EXPO)
    bx(f"{nom}_fut", x - c / 2, y - c / 2, 0.14, x + c / 2, y + c / 2, h - 0.08, m["lisse"], 0.01, EXPO)
    bx(f"{nom}_tablette", x - c / 2 - 0.05, y - c / 2 - 0.05, h - 0.08, x + c / 2 + 0.05, y + c / 2 + 0.05, h, m["sombre"],
       0.01, EXPO)
    W.collision(f"col_{nom}", (x, y, 1.0), (c + 0.2, c + 0.2, 2.0))
    if titre:
        s = -1 if x > 0 else 1         # face tournee vers l'allee
        K.texte(f"{nom}_titre", titre, 0.065, (x + s * (c / 2 + 0.003), y, h - 0.3), m["or"],
                rot=(math.pi / 2, 0, s * math.pi / 2), relief=0.004)
    return h


def sculpture_vague(x, y, m, z):
    prof = [(0.0, 0.0)]
    for i in range(1, 25):
        t = i / 24
        prof.append((0.16 + 0.13 * math.sin(t * 3.4 * math.pi + 0.6) * (1 - 0.4 * t) + 0.08 * (1 - t), 2.0 * t))
    prof.append((0.0, 2.02))
    ob = W.tour("Expo_vague", prof, m["marbre"], n=32, pos=(x, y, z), col=EXPO)
    ob.scale = (1.0, 0.62, 1.0)
    ob.rotation_euler = (0.06, 0.0, 0.5)


def sculpture_envol(x, y, m, z):
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        pts, rr = [], []
        for i in range(9):
            t = i / 8
            r = 0.05 + 0.55 * t * t
            pts.append((x + r * math.cos(a + 1.2 * t), y + r * math.sin(a + 1.2 * t), z + 2.3 * t))
            rr.append(0.09 * (1 - t) + 0.012)
        W.tube_variable(f"Expo_envol_lame_{k}", pts, rr, m["bronze"], col=EXPO, resolution=2, res_u=4)
    W.tour("Expo_envol_noeud", [(0.0, -0.05), (0.14, 0.0), (0.1, 0.12), (0.0, 0.15)], m["bronze"], n=16,
           pos=(x, y, z), col=EXPO)


def sculpture_ruban(x, y, m, z):
    for b in range(2):
        pts, rr = [], []
        for i in range(25):
            t = i / 24
            a = 2.6 * math.pi * t + b * math.pi
            r = 0.3 * math.sin(math.pi * t) + 0.05
            pts.append((x + r * math.cos(a), y + r * math.sin(a), z + 2.0 * t))
            rr.append(0.06 + 0.05 * math.sin(math.pi * t))
        W.tube_variable(f"Expo_ruban_{b}", pts, rr, m["marbre"], col=EXPO, resolution=3, res_u=4)


def sculpture_equilibre(x, y, m, z):
    bx("Expo_equilibre_bloc_0", x - 0.32, y - 0.32, z, x + 0.32, y + 0.32, z + 0.64, m["sombre"], 0.02, EXPO)
    ob = K.boite("Expo_equilibre_bloc_1", (0.5, 0.5, 0.5), (x + 0.1, y - 0.05, z + 0.89), m["marbre"], 0.02, col=EXPO)
    ob.rotation_euler = (0, 0, 0.45)
    W.tour("Expo_equilibre_sphere", [(0.0, -0.42)] + [(0.42 * math.sin(math.pi * i / 16), -0.42 * math.cos(math.pi * i / 16))
                                                      for i in range(1, 16)] + [(0.0, 0.42)],
           m["acier"], n=32, pos=(x - 0.04, y + 0.02, z + 1.56), col=EXPO)


def sphere_armillaire(m):
    """Piece maitresse au centre de la nef : sphere armillaire de bronze et d'or."""
    W.tour("Armillaire_emmarchement", [(2.3, 0.0), (2.3, 0.15), (1.95, 0.15), (1.95, 0.3), (1.6, 0.3), (0.0, 0.3)],
           m["sombre"], n=64, col=EXPO, angle_vif=30)
    W.tour("Armillaire_pied", [(0.55, 0.3), (0.55, 0.45), (0.3, 0.6), (0.16, 1.0), (0.12, 2.0), (0.22, 2.15),
                               (0.08, 2.3), (0.0, 2.32)], m["bronze"], n=32, col=EXPO)
    c = Vector((0, 0, 3.8))
    R = 1.35
    incl = math.radians(23.4)

    def anneau(nom, rot, r=R, ep=0.04, mat=m["or"]):
        pts = [c + rot @ Vector((r * math.cos(2 * math.pi * i / 64), r * math.sin(2 * math.pi * i / 64), 0)) for i in range(64)]
        tube(nom, [tuple(p) for p in pts], ep, mat, 2, cyclique=True, col=EXPO)

    I = Matrix.Rotation(0, 3, "Z")
    tilt = Matrix.Rotation(incl, 3, "X")
    anneau("Armillaire_horizon", I, R + 0.12, 0.06, m["bronze"])
    anneau("Armillaire_meridien", Matrix.Rotation(math.pi / 2, 3, "Y"), R + 0.06, 0.05, m["bronze"])
    anneau("Armillaire_equateur", tilt @ Matrix.Rotation(math.pi / 2, 3, "X"))
    anneau("Armillaire_ecliptique", tilt @ Matrix.Rotation(math.pi / 2 + incl, 3, "X"))
    for k, lat in enumerate((-66.5, -23.4, 23.4, 66.5)):
        rr = R * math.cos(math.radians(lat))
        h = R * math.sin(math.radians(lat))
        rot = tilt @ Matrix.Rotation(math.pi / 2, 3, "X")
        pts = [c + tilt @ Vector((rr * math.cos(2 * math.pi * i / 48), h, rr * math.sin(2 * math.pi * i / 48))) for i in range(48)]
        tube(f"Armillaire_cercle_{k}", [tuple(p) for p in pts], 0.025, m["or"], 1, cyclique=True, col=EXPO)
    axe = tilt @ Vector((0, 1, 0))
    tube("Armillaire_axe", [tuple(c - axe * (R + 0.35)), tuple(c + axe * (R + 0.35))], 0.03, m["bronze"], 2, col=EXPO)
    W.tour("Armillaire_soleil", [(0.0, -0.22)] + [(0.22 * math.sin(math.pi * i / 12), -0.22 * math.cos(math.pi * i / 12))
                                                  for i in range(1, 12)] + [(0.0, 0.22)], m["or"], n=24,
           pos=tuple(c), col=EXPO)
    tube("Armillaire_support", [(0, 0, 2.3), (0, 0, c.z - R - 0.06)], 0.05, m["bronze"], 2, col=EXPO)
    W.collision("col_armillaire", (0, 0, 1.2), (3.6, 3.6, 2.4))
    K.texte("Armillaire_titre", "La Sphère des Réussites", 0.09, (0, -1.96, 0.22), m["or"], relief=0.005)


def vitrine(nom, x, y, m, contenu):
    bx(f"{nom}_meuble", x - 0.85, y - 0.42, 0, x + 0.85, y + 0.42, 0.88, m["bois"], 0.015, EXPO)
    bx(f"{nom}_plateau", x - 0.8, y - 0.37, 0.88, x + 0.8, y + 0.37, 0.9, m["sombre"], 0.0, EXPO)
    bx(f"{nom}_verre", x - 0.8, y - 0.37, 0.9, x + 0.8, y + 0.37, 1.55, m["vitrine"], 0.0, EXPO)
    for k, (dx, dy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        bx(f"{nom}_arete_{k}", x + dx * 0.8 - 0.012, y + dy * 0.37 - 0.012, 0.9, x + dx * 0.8 + 0.012, y + dy * 0.37 + 0.012,
           1.55, m["bronze"], 0.0, EXPO)
    bx(f"{nom}_couvercle", x - 0.82, y - 0.39, 1.55, x + 0.82, y + 0.39, 1.58, m["bronze"], 0.004, EXPO)
    W.collision(f"col_{nom}", (x, y, 0.8), (1.8, 0.95, 1.6))
    contenu(nom, x, y, 0.9, m)


def engrenages(nom, x, y, z, m):
    for k, (dx, r, nd) in enumerate(((-0.35, 0.2, 14), (0.02, 0.13, 10), (0.32, 0.17, 12))):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=r, radius2=r, depth=0.04)
        for d in range(nd):
            a = 2 * math.pi * d / nd
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r + 0.025, 0, 0))
                                  @ Matrix.Diagonal((0.05, 0.035, 0.04, 1)))
        ob = finir(f"{nom}_roue_{k}", bm, m["or"], EXPO)
        ob.location = (x + dx, y + 0.02 * k, z + 0.03 + 0.05 * k)
        ob.rotation_euler = (math.radians(70), 0, 0.1 * k)
        ob.location.z += r + 0.04


def maquettes(nom, x, y, z, m):
    W.tour(f"{nom}_fusee", [(0.0, 0.0), (0.06, 0.0), (0.06, 0.32), (0.045, 0.42), (0.0, 0.52)], m["acier"], n=16,
           pos=(x - 0.45, y, z), col=EXPO)
    for k in range(3):
        a = 2 * math.pi * k / 3
        bx(f"{nom}_aileron_{k}", -0.005, 0, 0, 0.005, 0.07, 0.1, m["or"], 0.0, EXPO).matrix_world = (
            Matrix.Translation((x - 0.45, y, z)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0.055, 0.05)))
    W.tour(f"{nom}_globe", [(0.0, -0.17)] + [(0.17 * math.sin(math.pi * i / 12), -0.17 * math.cos(math.pi * i / 12))
                                             for i in range(1, 12)] + [(0.0, 0.17)], m["bronze"], n=24,
           pos=(x + 0.05, y, z + 0.32), col=EXPO)
    tube(f"{nom}_globe_cercle", [(x + 0.05 + 0.21 * math.cos(2 * math.pi * i / 32), y, z + 0.32 + 0.21 * math.sin(2 * math.pi * i / 32))
                                 for i in range(32)], 0.01, m["or"], 1, cyclique=True, col=EXPO)
    tube(f"{nom}_globe_pied", [(x + 0.05, y, z), (x + 0.05, y, z + 0.11)], 0.015, m["or"], 1, col=EXPO)
    K.cylindre(f"{nom}_prisme", (x + 0.5, y, z), (x + 0.5, y, z + 0.3), 0.12, m["vitrine"], n=3, col=EXPO)


def livres(nom, x, y, z, m):
    for k in range(4):
        ob = bx(f"{nom}_livre_{k}", x - 0.5 - 0.12, y - 0.17, z + 0.06 * k, x - 0.5 + 0.12, y + 0.17, z + 0.06 * k + 0.055,
                (m["bois"], m["sombre"], m["bronze"], m["bois"])[k], 0.004, EXPO)
        ob.rotation_euler.z = 0.12 * k
    bx(f"{nom}_cahier", x - 0.05, y - 0.16, z, x + 0.45, y + 0.16, z + 0.03, m["marbre"], 0.004, EXPO)
    W.tour(f"{nom}_encrier", [(0.0, 0.0), (0.06, 0.0), (0.06, 0.07), (0.03, 0.09), (0.0, 0.09)], m["sombre"], n=16,
           pos=(x + 0.58, y + 0.08, z), col=EXPO)
    tube(f"{nom}_plume", [(x + 0.58, y + 0.08, z + 0.05), (x + 0.5, y + 0.15, z + 0.32)], 0.008, m["marbre"], 1, col=EXPO)


def boussoles(nom, x, y, z, m):
    for k, dx in enumerate((-0.4, 0.0, 0.4)):
        K.cylindre(f"{nom}_boitier_{k}", (x + dx, y, z), (x + dx, y, z + 0.05), 0.13, m["bronze"], n=24, col=EXPO)
        K.cylindre(f"{nom}_cadran_{k}", (x + dx, y, z + 0.05), (x + dx, y, z + 0.052), 0.11, m["cadran"], n=24, col=EXPO)
        ob = bx(f"{nom}_aiguille_{k}", x + dx - 0.008, y - 0.09, z + 0.052, x + dx + 0.008, y + 0.09, z + 0.058,
                m["aiguille"], 0.0, EXPO)
        ob.rotation_euler.z = 0.7 * k


def exposition(m):
    sphere_armillaire(m)
    xs = 2.7
    h = piedestal("Socle_vague", -xs, -18, m, 1.0, 0.85, "La Vague")
    sculpture_vague(-xs, -18, m, h)
    h = piedestal("Socle_envol", xs, -18, m, 1.0, 0.85, "L'Envol")
    sculpture_envol(xs, -18, m, h)
    vitrine("Vitrine_engrenages", -xs - 0.2, -12, m, engrenages)
    vitrine("Vitrine_maquettes", xs + 0.2, -12, m, maquettes)
    h = piedestal("Socle_ruban", -xs, -6, m, 1.1, 0.8, "Le Ruban")
    sculpture_ruban(-xs, -6, m, h)
    h = piedestal("Socle_equilibre", xs, -6, m, 0.8, 0.9, "L'Équilibre")
    sculpture_equilibre(xs, -6, m, h)
    vitrine("Vitrine_livres", -xs - 0.2, 5, m, livres)
    vitrine("Vitrine_boussoles", xs + 0.2, 5, m, boussoles)
    # bancs
    mb = {"bois": m["bois"], "metal": m["bronze"]}
    for k, (x, y, a) in enumerate(((-5.2, -9.0, math.pi / 2), (5.2, -9.0, -math.pi / 2), (-5.2, 3.0, math.pi / 2),
                                   (5.2, 3.0, -math.pi / 2), (-5.5, 24.0, 0.0), (5.5, 24.0, 0.0), (0.0, -4.0, 0.0))):
        if k == 6:
            continue
        z = ZT if y > TF else 0.0
        K.banc(f"Banc_{k}", (x, y, z), a, mb, longueur=2.2)
        c = W.collision(f"col_banc_{k}", (x, y, z + 0.45), (2.3, 0.7, 0.9))
        c.rotation_euler = (0, 0, a)
    for s in (-1, 1):
        lampadaire(f"Lampadaire_entree_{s}", (s * 3.4, -24.5, 0.0), m, 3.6)
        W.collision(f"col_lampadaire_entree_{s}", (s * 3.4, -24.5, 1.5), (0.5, 0.5, 3.0))


def collisions(m):
    """Murs fermes, sauf les six ouvertures ; colonnes, mobilier et parapets sont poses plus haut."""
    for s, cote in ((-1, "ouest"), (1, "est")):
        trous = sorted(y for (_, _, c, y, _) in SALLES if c == s)
        bords = [-DY - EP] + sum(([y - LO / 2, y + LO / 2] for y in trous), []) + [DY + EP]
        for k in range(0, len(bords), 2):
            a, b = bords[k], bords[k + 1]
            W.collision(f"col_mur_{cote}_{k // 2}", (s * (DX + 0.15), (a + b) / 2, ZV / 2), (0.3, b - a, ZV))
        for y in trous:      # jambages saillants
            for c in (-1, 1):
                W.collision(f"col_jambage_{cote}_{y:+.0f}_{c}", (s * (DX - 0.1), y + c * (LO / 2 + 0.17), 1.7),
                            (0.2, 0.34, 3.4))
    for s, cote in ((-1, "sud"), (1, "nord")):
        W.collision(f"col_mur_{cote}", (0, s * (DY + 0.15), ZV / 2), (2 * DX + 1, 0.3, ZV))


def web(m):
    d = bpy.data.objects.new("depart_visiteur", None)
    d.location = DEPART
    d.empty_display_type = "SINGLE_ARROW"
    d.rotation_euler = (-math.pi / 2, 0, 0)
    K.lier(d, "Web")
    e = bpy.data.objects.new("plan_hall", None)
    e.location = PLAN
    K.lier(e, "Web")
    for ident, nom, s, y, _ in SALLES:
        e = bpy.data.objects.new(f"entree_{ident}", None)
        e.location = (s * (DX + EP), y, 0.0)
        e.rotation_euler = (0, 0, -s * math.pi / 2)     # axe local +Y = sortie vers la salle
        e.empty_display_type = "ARROWS"
        e["largeur"] = LO
        e["hauteur"] = HO
        K.lier(e, "Web")


def construire(telecharger=True):
    """Construit la nef dans la scene courante (vide). Retourne les materiaux."""
    if telecharger:
        telecharger_textures()
    m = materiaux()
    enveloppe(m)
    murs_hauts(m)
    colonnades(m)
    ouvertures(m)
    voute(m)
    horloge(m)
    murs_de_bout(m)
    escalier(m)
    ascenseur(m)
    exposition(m)
    collisions(m)
    web(m)
    W.basse_resolution_textes(3)
    W.appliquer_tuiles()
    mod = bpy.data.collections.get("Modeles")
    if mod:
        bpy.data.collections.remove(mod)
    return m


# ---------------------------------------------------------------- export

def entrees_gltf():
    gl = W.vers_gltf
    res = []
    for ident, nom, s, y, _ in SALLES:
        res.append({
            "id": ident, "nom": nom, "mur": "ouest" if s < 0 else "est",
            "centre_seuil_nef": gl((s * DX, y, 0)), "centre_seuil_salle": gl((s * (DX + EP), y, 0)),
            "largeur": LO, "hauteur": HO, "direction_vers_salle": [float(s), 0.0, 0.0],
            "noeud": f"entree_{ident}",
        })
    return res


def ecrire_json(tris, taille):
    gl = W.vers_gltf
    donnees = {
        "salle": "Hall",
        "theme": "Nef centrale sous verrière en berceau, exposition dans l'allée, escalier vers les terrasses",
        "fichier": "hall.glb", "unites": "mètres, Y vers le haut (glTF)", "repere": "gltf",
        "triangles": tris, "taille_octets": taille,
        "oeuvres": [],
        "depart": {"noeud": "depart_visiteur", "position": gl(DEPART), "cible": gl((0, 26.0, 9.0)),
                   "hauteur_yeux": 1.6, "regard": "vers -Z : allée centrale, escalier et horloge au fond"},
        "lumieres": [
            {"nom": "Soleil_verriere", "type": "directionnelle", "couleur": "#fff0d8", "intensite": 3.0,
             "position": gl((-14.0, -22.0, 40.0)), "cible": [0, 0, 0], "ombre": True},
            {"nom": "Lustre_sud", "type": "point", "couleur": "#ffdcb0", "intensite": 60.0,
             "position": gl((0.0, -14.0, 9.0)), "portee": 26, "ombre": False},
            {"nom": "Lustre_centre", "type": "point", "couleur": "#ffdcb0", "intensite": 60.0,
             "position": gl((0.0, 2.0, 9.0)), "portee": 26, "ombre": False},
            {"nom": "Lustre_nord", "type": "point", "couleur": "#ffdcb0", "intensite": 50.0,
             "position": gl((0.0, 18.0, 9.0)), "portee": 22, "ombre": False},
        ],
        "dimensions": {"interieur_x": [-DX, DX], "interieur_z_gltf": [-DY, DY], "naissance_voute": ZV,
                       "sommet_voute": ZV + RV, "terrasses": ZT, "colonnades_x": [-XC, XC]},
        "entrees": entrees_gltf(),
        "niveaux": {"sol": 0.0, "terrasses": ZT, "prefixe_sols": "sol_",
                    "marche_max": 0.35, "note": "sol_* : surfaces invisibles ; hauteur des pieds = la plus haute "
                                                "surface sous le visiteur, à 0,35 m au plus au-dessus de ses pieds"},
        "ascenseur": {"bas": gl((ASC[0] - 0.7, (ASC[2] + ASC[3]) / 2, 0)), "haut": gl((ASC[0] - 0.7, (ASC[2] + ASC[3]) / 2, ZT)),
                      "noeuds": ["ascenseur_bas", "ascenseur_haut"],
                      "note": "alternative à l'escalier : le site téléporte d'un palier à l'autre"},
        "collisions": {"prefixe": "col_", "note": "boîtes 3D invisibles (extras.collision = 1) : tester aussi la "
                                                  "hauteur (balustrades des terrasses au-dessus des bas-côtés)"},
        "rendu_threejs": {
            "conseil": "Aucune lumière dans le .glb. Ciel émissif (Nef_ciel) vu à travers la verrière (alphaMode "
                       "BLEND). Soleil avec ombres (carte 2048, caméra d'ombre couvrant 24 x 60 m). Globes des "
                       "lampadaires et cadran émissifs : un bloom léger les fait briller. Masquer sol_* et col_*.",
            "renderer": {"toneMapping": "AgXToneMapping", "toneMappingExposure": 1.0,
                         "outputColorSpace": "SRGBColorSpace"},
            "ambiance": {"type": "HemisphereLight", "ciel": "#dfe8f2", "sol": "#8a7458", "intensite": 0.7}},
    }
    with open(JSON, "w", encoding="utf-8") as fh:
        json.dump(donnees, fh, ensure_ascii=False, indent=2)


def main():
    K.vider_scene()
    construire()
    assert not [o for o in bpy.data.objects if o.type == "LIGHT"], "lumiere dans la nef"
    fautes = W.verifier_materiaux()
    print("MATERIAUX non exportables :", fautes or "aucun", flush=True)
    W.convertir_en_mesh()
    tris = W.triangles()
    taille = W.exporter_glb(GLB)
    ecrire_json(tris, taille)
    tex = max((max(i.size) for i in bpy.data.images if i.size[0]), default=0)
    print(f"EXPORT {GLB} | triangles {tris} | {taille / 1e6:.2f} Mo | texture max {tex} px", flush=True)
    assert taille < 15e6 and tex <= 2048


if __name__ == "__main__":
    main()
