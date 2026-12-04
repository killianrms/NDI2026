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
Au centre, croisee sous coupole vitree (pendentifs, tambour, dome, lanterne) ; fenetres hautes et baies sur un
parc a la lumiere doree, vu par une sphere panoramique emissive (Nef_ciel) tiree d'un HDRI Poly Haven CC0.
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
# croisee sous coupole : carre de 20 m (y de -10 a 10), pendentifs, tambour vitre et dome vitre
CR = 10.0                                          # demi-cote de la croisee
ZTB = ZV + RV                                      # base du tambour (23 m, sommet des arcs)
ZDM = ZTB + 3.8                                    # naissance du dome (26,8 m)
RDM = 10.0                                         # rayon du dome : sommet 36,8 m, lanterne au-dessus
SEGMENTS_Y = [(-DY, -CR), (CR, DY)]                # voute en berceau de part et d'autre de la croisee
# fenetres : arcades hautes des murs longs (r 1,25 m) et paires de baies aux deux bouts (r 1,8 m)
FEN_R, FEN_Z0, FEN_ZA = 1.25, 5.5, 9.4
BAIE_R, BAIE_X, BAIE_Z0, BAIE_ZA = 1.8, 6.6, 5.2, 10.4
HDRI_VUE = ("park_bench", "2k")                    # Poly Haven CC0 : parc et etang au soleil bas, vus par les fenetres
R_PANO = 90.0                                      # rayon de la sphere panoramique (site web)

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
        "porte": mw("Nef_porte_vitree", (0.75, 0.82, 0.85), 0.05, alpha=0.2),
        "dome": mw("Nef_verre_dome", (0.92, 0.96, 1.0), 0.04, alpha=0.22, emission=(1.0, 0.96, 0.88), force=0.6),
        "lettres": mw("Nef_dorure_lettres", (0.9, 0.68, 0.32), 0.25, 1.0, emission=(1.0, 0.78, 0.45), force=0.9),
    })
    m["ciel"] = mat_panorama()
    return m


def telecharger_hdri():
    nom, res = HDRI_VUE
    dossier = os.path.join(K.ASSETS, "hdri")
    chemin = os.path.join(dossier, f"{nom}_{res}.hdr")
    if not os.path.exists(chemin):
        os.makedirs(dossier, exist_ok=True)
        ua = {"User-Agent": "museum-asset-fetcher/1.0"}
        req = urllib.request.Request(f"https://api.polyhaven.com/files/{nom}", headers=ua)
        url = json.loads(urllib.request.urlopen(req, timeout=60).read())["hdri"][res]["hdr"]["url"]
        if not url.startswith("https://dl.polyhaven.org/"):
            raise SystemExit("URL inattendue : " + url)
        with open(chemin, "wb") as fh:
            fh.write(urllib.request.urlopen(urllib.request.Request(url, headers=ua), timeout=300).read())
    return chemin


def mat_panorama():
    """Panorama equirectangulaire 2048 x 1024 (HDRI ramene en LDR), emissif : parc et ciel du site web."""
    import numpy as np
    jpg = os.path.join(GENERE, "panorama_vue.jpg")
    if not os.path.exists(jpg):
        img = bpy.data.images.load(telecharger_hdri(), check_existing=False)
        img.scale(2048, 1024)
        a = np.empty(2048 * 1024 * 4, np.float32)
        img.pixels.foreach_get(a)
        bpy.data.images.remove(img)
        a = a.reshape(1024, 2048, 4)[..., :3].astype(np.float64)
        lum = a @ np.array([0.2126, 0.7152, 0.0722])
        s = 0.3 / max(float(np.median(lum)), 1e-4)       # mediane vers 0,26 : le ciel garde ses nuages
        a = 1.0 - np.exp(-a * s)
        a = np.clip(a * np.array([1.08, 1.0, 0.84]), 0.0, 1.0)   # lumiere doree de fin d'apres-midi
        W._ecrire(W._vers_srgb(a), jpg, 92)
    m, nt, b = K.principled("Nef_ciel")
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = W._charger(jpg, True)
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1.4
    m.use_backface_culling = False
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
    corniche_ornee(m)


def corniche_ornee(m):
    """Larmier a cimaise sur modillons a enroulement, rang de denticules sous la corniche (maillages partages)."""
    # profil du larmier : (saillie depuis le mur, z)
    prof = [(0.0, ZV - 0.05), (0.95, ZV - 0.05), (0.98, ZV - 0.02), (0.98, ZV + 0.08), (0.94, ZV + 0.10),
            (0.93, ZV + 0.14), (0.90, ZV + 0.19), (0.85, ZV + 0.23), (0.80, ZV + 0.26), (0.79, ZV + 0.32), (0.0, ZV + 0.32)]
    for s in (-1, 1):
        prisme(f"Nef_larmier_{s}", [(s * (DX - d), z) for d, z in prof], "y", -DY, DY, m["lisse"])
        prisme(f"Nef_larmier_bout_{s}", [(s * (DY - d), z) for d, z in prof], "x", -DX, DX, m["lisse"])
    # modillon : console en S, saillie +X locale, largeur 0,16, dessus a z = 0
    bm = bmesh.new()
    pts = [(0.0, 0.0), (0.40, 0.0), (0.42, -0.02), (0.42, -0.06), (0.39, -0.10), (0.34, -0.115), (0.29, -0.105),
           (0.24, -0.11), (0.19, -0.135), (0.14, -0.18), (0.09, -0.225), (0.04, -0.25), (0.0, -0.255)]
    plaque_bm(bm, list(reversed(pts)), -0.08, 0.08)
    # feuille d'acanthe sous l'enroulement (lame plus etroite, legerement en saillie)
    plaque_bm(bm, list(reversed([(0.05, -0.12), (0.30, -0.10), (0.36, -0.125), (0.30, -0.15), (0.20, -0.17),
                                 (0.12, -0.21), (0.06, -0.245)])), -0.05, 0.05)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    mod = W.maillage_partage("Modillon", bm, m["lisse"])
    K.uv_metres(mod)      # memes attributs que les autres maillages : fusion par materiau cote site
    # denticules : six dents par metre (sans face arriere)
    bm = bmesh.new()
    for i in range(6):
        y = -0.5 + (i + 0.5) / 6
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0.21, y, -0.075)) @ Matrix.Diagonal((0.42, 0.1, 0.15, 1)))
    den = W.maillage_partage("Denticules", bm, m["lisse"])
    K.uv_metres(den)
    for s in (-1, 1):
        rot_long = 0.0 if s < 0 else math.pi           # +X local vers l'interieur
        rot_bout = -s * math.pi / 2
        for k in range(54):
            y = -DY + 0.5 + k
            W.instance(f"Modillon_{s}_{k}", mod, (s * (DX - 0.55), y, ZV - 0.05), (0, 0, rot_long), col=ARCH)
            W.instance(f"Denticules_{s}_{k}", den, (s * DX, y, ZV - 0.45), (0, 0, rot_long), col=ARCH)
        for k in range(20):
            x = -DX + 0.5 + k
            W.instance(f"Modillon_bout_{s}_{k}", mod, (x, s * (DY - 0.55), ZV - 0.05), (0, 0, rot_bout), col=ARCH)
            W.instance(f"Denticules_bout_{s}_{k}", den, (x, s * DY, ZV - 0.45), (0, 0, rot_bout), col=ARCH)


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
            r = FEN_R
            # fenetre haute vitree (le mur est perce par percer_fenetres)
            fenetre(f"Fenetre_{cote}_{k}", "x", s, f, y, r, FEN_Z0, FEN_ZA, m)
            bord = [(f - s * 0.07, y - r - 0.12, 5.4)] + [
                (f - s * 0.07, y + (r + 0.12) * math.cos(math.pi * i / 20), 9.4 + (r + 0.12) * math.sin(math.pi * i / 20))
                for i in range(20, -1, -1)] + [(f - s * 0.07, y + r + 0.12, 5.4)]
            tube(f"Arcade_moulure_{cote}_{k}", bord, 0.08, m["lisse"])
            x0, x1 = sorted((f, f - s * 0.22))
            bx(f"Arcade_appui_{cote}_{k}", x0, y - r - 0.25, 5.3, x1, y + r + 0.25, 5.45, m["lisse"], 0.015)
            # medaillon au-dessus de la fenetre : anneau dore et rosace
            zm = 11.45
            K.cylindre(f"Medaillon_{cote}_{k}", (f - s * 0.04, y, zm), (f - s * 0.1, y, zm), 0.36, m["stuc"], n=32,
                       col=ARCH)
            ring = [(f - s * 0.1, y + 0.41 * math.cos(2 * math.pi * i / 32), zm + 0.41 * math.sin(2 * math.pi * i / 32))
                    for i in range(32)]
            tube(f"Medaillon_or_{cote}_{k}", ring, 0.04, m["or"], cyclique=True)
            K.cylindre(f"Medaillon_coeur_{cote}_{k}", (f - s * 0.1, y, zm), (f - s * 0.18, y, zm), 0.12, m["or"],
                       r2=0.07, n=16, col=ARCH)


def contour_arc(c, r, z0, za, n=16):
    """Contour (u, z) d'une baie en plein cintre : appui a z0, naissance a za, centre u = c."""
    return [(c - r, z0), (c + r, z0)] + [(c + r * math.cos(math.pi * i / n), za + r * math.sin(math.pi * i / n))
                                         for i in range(n + 1)]


PERCEMENTS = []      # (axe, u, r, z0, za, plan0, plan1) : trous a percer dans les murs


def fenetre(nom, axe, s, f, c, r, z0, za, m):
    """Baie vitree dans un mur de 0,5 m dont la face nef est au plan f (x = f si axe 'x', y = f si axe 'y').
    s : sens vers l'exterieur. Verre au milieu du mur, petits bois de metal, percement a faire ensuite."""
    PERCEMENTS.append((axe, c, r, z0, za, f - s * 0.1, f + s * (EP + 0.1)))
    pm = f + s * EP / 2
    a0, a1 = sorted((pm - 0.01, pm + 0.01))
    prisme(f"{nom}_verre", contour_arc(c, r, z0, za, 20), axe, a0, a1, m["verre"])

    def P(u, z, d=-0.04):
        q = pm + s * d
        return (q, u, z) if axe == "x" else (u, q, z)
    tube(f"{nom}_meneau", [P(c, z0), P(c, za + r)], 0.035, m["metal"], 0)
    for z in (z0 + (za - z0) * 0.5, za):
        tube(f"{nom}_traverse_{z:.1f}", [P(c - r, z), P(c + r, z)], 0.03, m["metal"], 0)
    tube(f"{nom}_cintre", [P(c + r * 0.55 * math.cos(math.pi * i / 12), za + r * 0.55 * math.sin(math.pi * i / 12))
                           for i in range(13)], 0.025, m["metal"], 0)


def percer_fenetres():
    """Perce les murs de pierre (booleen exact) au droit de chaque baie, puis refait les UV en metres."""
    murs = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Nef_mur_")]
    for k, (axe, c, r, z0, za, p0, p1) in enumerate(PERCEMENTS):
        a0, a1 = sorted((p0, p1))
        prisme(f"_percement_{k}", contour_arc(c, r, z0, za, 20), axe, a0, a1, None, col="Percements")
    coll = bpy.data.collections["Percements"]
    for ob in murs:
        mod = ob.modifiers.new("percer", "BOOLEAN")
        mod.operation = "DIFFERENCE"
        mod.operand_type = "COLLECTION"
        mod.collection = coll
        mod.solver = "EXACT"
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in murs:
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        ob.modifiers.clear()
        ancien = ob.data
        ob.data = me
        me.name = ob.name
        bpy.data.meshes.remove(ancien)
        K.uv_metres(me)
    for o in list(coll.objects):
        bpy.data.objects.remove(o)
    bpy.data.collections.remove(coll)
    PERCEMENTS.clear()


# ---------------------------------------------------------------- colonnades et terrasses

# ---------------------------------------------------------------- ornements (maillages partages)

def revolution(bm, profil, n, centre=(0.0, 0.0, 0.0), lobes=0, phase=0.0, durete=2.0):
    """Ajoute a bm une surface de revolution. profil = [(r, z)] ou [(r, z, amp)] : amp > 0 module le rayon
    en `lobes` bosses (feuilles, cannelures si amp < 0 : creux). Rayon 0 = pole."""
    cx, cy, cz = centre
    uvl = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    anneaux = []
    for p in profil:
        r, z = p[0], p[1]
        amp = p[2] if len(p) > 2 else 0.0
        if r < 1e-6:
            anneaux.append(bm.verts.new((cx, cy, cz + z)))
            continue
        ring = []
        for j in range(n):
            a = 2 * math.pi * j / n
            rr = r
            if amp and lobes:
                f = max(0.0, math.cos(lobes * (a - phase))) ** durete
                rr = r + amp * f
            ring.append(bm.verts.new((cx + rr * math.cos(a), cy + rr * math.sin(a), cz + z)))
        anneaux.append(ring)
    for i in range(len(profil) - 1):
        a, b = anneaux[i], anneaux[i + 1]
        for j in range(n):
            j2 = (j + 1) % n
            if isinstance(a, list) and isinstance(b, list):
                vs = (a[j], a[j2], b[j2], b[j])
            elif isinstance(b, list):
                vs = (a, b[j2], b[j])
            elif isinstance(a, list):
                vs = (a[j], a[j2], b)
            else:
                continue
            try:
                f = bm.faces.new(vs)
            except ValueError:
                continue
            for k, lp in enumerate(f.loops):
                lp[uvl].uv = ((j + (k in (1, 2))) / n, i / max(1, len(profil) - 1))


def tube_bm(bm, pts, r, k=8, fermer=True):
    """Tube balaye le long d'une polyligne (repere transporte), ajoute a bm."""
    pts = [Vector(p) for p in pts]
    uvl = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    t0 = (pts[1] - pts[0]).normalized()
    ref = Vector((0, 0, 1)) if abs(t0.z) < 0.9 else Vector((1, 0, 0))
    u = t0.cross(ref).normalized()
    anneaux = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        u = (u - t * u.dot(t)).normalized()
        v = t.cross(u)
        rr = r(i / (len(pts) - 1)) if callable(r) else r
        anneaux.append([bm.verts.new(p + rr * (math.cos(2 * math.pi * j / k) * u + math.sin(2 * math.pi * j / k) * v))
                        for j in range(k)])
    for i in range(len(pts) - 1):
        for j in range(k):
            j2 = (j + 1) % k
            f = bm.faces.new((anneaux[i][j], anneaux[i][j2], anneaux[i + 1][j2], anneaux[i + 1][j]))
            for q, lp in enumerate(f.loops):
                lp[uvl].uv = ((j + (q in (1, 2))) / k, (i + (q >= 2)) / len(pts))
    if fermer:
        for ring in (anneaux[0], list(reversed(anneaux[-1]))):
            try:
                bm.faces.new(list(reversed(ring)))
            except ValueError:
                pass


def spirale(c, ex, ez, r0, r1, tours, a0=math.pi / 2, n=22):
    """Points d'une volute plane : centre c, axes ex (horizontal) et ez (vertical), rayon r0 vers r1."""
    c, ex, ez = Vector(c), Vector(ex), Vector(ez)
    pts = []
    for i in range(n + 1):
        t = i / n
        a = a0 + 2 * math.pi * tours * t
        rr = r0 + (r1 - r0) * t
        pts.append(c + rr * (math.cos(a) * ex + math.sin(a) * ez))
    return pts


def plaque_bm(bm, pts, e0, e1, plan="xz"):
    """Ajoute a bm un polygone plan (pts en (u, v)) extrude en epaisseur de e0 a e1.
    plan 'xz' : u = x, v = z, epaisseur en y ; plan 'dz' : u = x (profondeur), v = z, epaisseur en y aussi."""
    A = [bm.verts.new((u, e0, v)) for u, v in pts]
    B = [bm.verts.new((u, e1, v)) for u, v in pts]
    try:
        bm.faces.new(A)
        bm.faces.new(list(reversed(B)))
    except ValueError:
        pass
    n = len(pts)
    for k in range(n):
        try:
            bm.faces.new((A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]))
        except ValueError:
            pass


def balayage_bm(bm, pts, profil, cote=Vector((1, 0, 0)), fermer=True):
    """Profil plan (u le long de `cote`, v vers le haut local) balaye le long d'une polyligne."""
    pts = [Vector(p) for p in pts]
    anneaux = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        haut = cote.cross(t).normalized()
        anneaux.append([bm.verts.new(p + u * cote + v * haut) for u, v in profil])
    k = len(profil)
    for i in range(len(pts) - 1):
        for j in range(k):
            j2 = (j + 1) % k
            bm.faces.new((anneaux[i][j], anneaux[i][j2], anneaux[i + 1][j2], anneaux[i + 1][j]))
    if fermer:
        for ring in (anneaux[0], list(reversed(anneaux[-1]))):
            try:
                bm.faces.new(list(reversed(ring)))
            except ValueError:
                pass


def colonne_mesh(m):
    """Colonne corinthienne : plinthe, base attique (tores et scotie), fut cannele a entasis, chapiteau a deux
    rangs de feuilles d'acanthe, caulicoles et volutes d'angle, abaque mouluree."""
    bm = bmesh.new()
    # base attique (sur la plinthe carree)
    revolution(bm, [(0.0, 0.25), (0.41, 0.25), (0.44, 0.27), (0.452, 0.30), (0.44, 0.33), (0.41, 0.35), (0.385, 0.355),
                    (0.36, 0.37), (0.352, 0.39), (0.36, 0.415), (0.385, 0.43), (0.39, 0.45), (0.38, 0.47),
                    (0.345, 0.48), (0.335, 0.50), (0.325, 0.53)], 28)
    # fut cannele (24 cannelures), entasis : renflement au tiers puis amincissement
    zs = [0.53, 0.56, 1.4, 2.3, 3.04, 3.07]
    def rayon(z):
        t = (z - 0.53) / (3.07 - 0.53)
        return 0.322 + 0.006 * math.sin(math.pi * min(1.0, t * 1.5)) - 0.035 * max(0.0, t - 0.33) / 0.67
    prof = [(rayon(z), z, 0.0 if z in (0.53, 3.07) else -0.018) for z in zs]
    revolution(bm, prof, 72, lobes=24, durete=0.6)
    # astragale
    revolution(bm, [(0.287, 3.07), (0.305, 3.085), (0.31, 3.10), (0.305, 3.115), (0.29, 3.125)], 28)
    # corbeille
    revolution(bm, [(0.29, 3.125), (0.295, 3.20), (0.31, 3.30), (0.34, 3.40), (0.36, 3.44), (0.0, 3.44)], 32)
    # deux rangs d'acanthes (coquilles a 8 lobes, decalees), pointes recourbees
    for z0, z1, ph, sail in ((3.12, 3.27, 0.0, 0.075), (3.17, 3.37, math.pi / 8, 0.07)):
        h = z1 - z0
        rb = lambda z: 0.288 + (z - 3.125) * 0.3     # sous la corbeille, entre les feuilles
        revolution(bm, [(rb(z0), z0, 0.0), (rb(z0 + 0.3 * h), z0 + 0.3 * h, sail * 0.45),
                        (rb(z0 + 0.7 * h), z0 + 0.7 * h, sail * 0.8), (rb(z1), z1, sail * 1.05),
                        (rb(z1) + 0.03, z1 + 0.002, sail * 1.0)], 48, lobes=8, phase=ph, durete=1.3)
    # caulicoles et volutes d'angle
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        ez = Vector((0, 0, 1))
        c = d * 0.43 + ez * 3.39
        tube_bm(bm, [d * 0.33 + ez * 3.28, d * 0.37 + ez * 3.34, d * 0.41 + ez * 3.43, c + d * 0.0 + ez * 0.045],
                0.016, 5)
        tube_bm(bm, spirale(c, d, ez, 0.045, 0.012, 1.3, n=12), lambda t: 0.02 - 0.008 * t, 6)
        # petites volutes centrales (helices)
        b = Vector((math.cos(a + math.pi / 4), math.sin(a + math.pi / 4), 0))
        tube_bm(bm, spirale(b * 0.355 + ez * 3.40, b.cross(ez), ez, 0.03, 0.008, 1.1, n=8), 0.01, 4)
    # abaque mouluree
    for z0, z1, c in ((0.0, 0.25, 0.92), (3.44, 3.50, 0.86), (3.50, 3.56, 0.90), (3.56, 3.6, 0.94)):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, (z0 + z1) / 2))
                              @ Matrix.Diagonal((c, c, z1 - z0, 1)))
    return W.maillage_partage("Colonne", bm, m["lisse"])


def balustre_mesh(m):
    # balustre en poire double : socle, tore, panse, col, bague, chapiteau
    bm = W.tour("Balustre", [(0.07, 0.0), (0.07, 0.04), (0.06, 0.055), (0.065, 0.075), (0.05, 0.10), (0.06, 0.18),
                             (0.09, 0.30), (0.088, 0.38), (0.06, 0.47), (0.038, 0.53), (0.05, 0.56), (0.04, 0.585),
                             (0.065, 0.62), (0.07, 0.68)], n=10, donnees=True)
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
    for g, (ya, yb) in enumerate(SEGMENTS_Y):
        surface_voute(f"Voute_verre_{g}", RV, T, math.pi - T, 40, m["verre"], ya, yb)
    for s, (t0, t1) in ((1, (0.0, T)), (-1, (math.pi - T, math.pi))):
        rangs = [t0 + (t1 - t0) * i / 3 for i in range(4)]
        for g, (ya, yb) in enumerate(SEGMENTS_Y):
            surface_voute(f"Voute_stuc_{s}_{g}", RV, t0, t1, 10, m["stuc"], ya, yb)
            for i, t in enumerate(rangs):
                tube(f"Caisson_long_{s}_{g}_{i}", [arc_pt(t, RV - 0.06, ya), arc_pt(t, RV - 0.06, yb)], 0.07,
                     m["stuc"], 0)
        for j in range(28):
            y = -DY + 2 * j
            if abs(y) < CR:
                continue
            tube(f"Caisson_trav_{s}_{j}", [arc_pt(t0 + (t1 - t0) * i / 6, RV - 0.06, y) for i in range(7)], 0.07,
                 m["stuc"], 0)
            if j == 27 or -CR < y + 2 <= CR:
                continue
            for i in range(3):
                t = (rangs[i] + rangs[i + 1]) / 2
                p = Vector(arc_pt(t, RV - 0.02, y + 1.0))
                q = Vector(arc_pt(t, RV - 0.14, y + 1.0))
                K.cylindre(f"Rosace_{s}_{j}_{i}", p, q, 0.22, m["or"], r2=0.12, n=12, col=ARCH)
    croisee(m)
    # fermes metalliques treillissees, tous les 4 m (hors croisee)
    for j, y in enumerate(range(-26, 27, 4)):
        if abs(y) <= CR:
            continue
        ext = [arc_pt(math.pi * i / 36, RV - 0.12, y) for i in range(37)]
        inte = [arc_pt(math.pi * i / 36, RV - 0.62, y) for i in range(37)]
        tube(f"Ferme_ext_{j}", ext, 0.09, m["metal"], 1)
        tube(f"Ferme_int_{j}", inte, 0.09, m["metal"], 1)
        zig = [ext[i] if i % 2 == 0 else inte[i] for i in range(37)]
        tube(f"Ferme_treillis_{j}", zig, 0.045, m["metal"], 0)
    # pannes et petits fers de la verriere
    for i in range(13):
        t = T + (math.pi - 2 * T) * i / 12
        for g, (ya, yb) in enumerate(SEGMENTS_Y):
            tube(f"Panne_{i}_{g}", [arc_pt(t, RV - 0.05, ya), arc_pt(t, RV - 0.05, yb)], 0.05, m["metal"], 0)
    for j in range(27):
        y = -DY + 1 + 2 * j
        if abs(y) <= CR:
            continue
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
    panorama(m)


def panorama(m, S=64, R=32):
    """Sphere panoramique emissive (rayon R_PANO), normales vers l'interieur, UV equirectangulaires au meme
    sens que le fond d'environnement de Blender : le site voit la meme ville que les rendus Cycles."""
    me = bpy.data.meshes.new("Nef_ciel")
    verts, faces, uvs = [], [], []

    def pt(u, v):
        phi, th = 2 * math.pi * (0.5 - u), math.pi * (v - 0.5)
        return (R_PANO * math.cos(th) * math.cos(phi), R_PANO * math.cos(th) * math.sin(phi), R_PANO * math.sin(th))
    for j in range(R):
        for i in range(S):
            q = [(i / S, j / R), ((i + 1) / S, j / R), ((i + 1) / S, (j + 1) / R), (i / S, (j + 1) / R)]
            if j == 0:
                q = [(q[0][0] / 2 + q[1][0] / 2, 0.0), q[2], q[3]]
            elif j == R - 1:
                q = [q[0], q[1], (q[2][0] / 2 + q[3][0] / 2, 1.0)]
            faces.append(list(range(len(verts), len(verts) + len(q))))
            verts += [pt(*uv) for uv in q]
            uvs.append(q)
    me.from_pydata(verts, [], faces)
    couche = me.uv_layers.new(name="UVMap")
    k = 0
    for q in uvs:
        for uv in q:
            couche.data[k].uv = uv
            k += 1
    me.materials.append(m["ciel"])
    ob = bpy.data.objects.new("Nef_ciel", me)
    ob["ciel_web"] = 1
    K.lier(ob, ARCH)
    return ob


def croisee(m):
    """Croisee centrale : arcs doubleaux, lunettes laterales vitrees, pendentifs, tambour, dome et lanterne."""
    Rp = math.sqrt(2) * CR                       # sphere des pendentifs, centree en (0, 0, ZV)
    # pendentifs : entre le carre de la croisee et le cercle du tambour
    n, nr = 24, 8
    for q in range(4):
        bm = bmesh.new()
        grille = []
        for i in range(n + 1):
            ph = math.pi / 2 * (q + i / n)
            rq = CR / max(abs(math.cos(ph)), abs(math.sin(ph)))
            ligne = []
            for k in range(nr + 1):
                r = CR + (rq - CR) * k / nr
                z = ZV + math.sqrt(max(Rp * Rp - r * r, 0.0))
                ligne.append(bm.verts.new((r * math.cos(ph), r * math.sin(ph), z)))
            grille.append(ligne)
        for i in range(n):
            for k in range(nr):
                vs = [grille[i][k], grille[i + 1][k], grille[i + 1][k + 1], grille[i][k + 1]]
                if len({v.co.to_tuple(4) for v in vs}) >= 3:
                    try:
                        bm.faces.new(vs)
                    except ValueError:
                        pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
        finir(f"Pendentif_{q}", bm, m["stuc"], lisse=40)
        # medaillon dore au centre du pendentif
        ph = math.pi / 4 + q * math.pi / 2
        r = 12.0
        p = Vector((r * math.cos(ph), r * math.sin(ph), ZV + math.sqrt(Rp * Rp - r * r)))
        nrm = (Vector((0, 0, ZV)) - p).normalized()
        K.cylindre(f"Pendentif_medaillon_{q}", p + nrm * 0.02, p + nrm * 0.12, 1.15, m["or"], r2=1.05, n=48, col=ARCH)
        K.cylindre(f"Pendentif_fond_{q}", p + nrm * 0.12, p + nrm * 0.15, 0.92, m["panneau"], n=48, col=ARCH)
        K.cylindre(f"Pendentif_etoile_{q}", p + nrm * 0.15, p + nrm * 0.32, 0.35, m["or"], r2=0.05, n=8, col=ARCH)
    # arcs doubleaux (nord, sud) et formerets (est, ouest) : bandeaux de pierre en plein cintre
    anneau = [(RV * math.cos(math.pi * i / 48), ZV + RV * math.sin(math.pi * i / 48)) for i in range(49)]
    intra = [((RV - 0.75) * math.cos(math.pi * i / 48), ZV + (RV - 0.75) * math.sin(math.pi * i / 48)) for i in range(49)]
    profil = anneau + list(reversed(intra))
    for s in (-1, 1):
        a0, a1 = sorted((s * (CR - 0.35), s * (CR + 0.35)))
        prisme(f"Arc_doubleau_{s}", profil, "y", a0, a1, m["lisse"])
        tube(f"Arc_doubleau_or_{s}", [(x, s * (CR - 0.36), z) for x, z in intra], 0.05, m["or"], 1)
        tube(f"Arc_doubleau_or2_{s}", [(x, s * (CR + 0.36), z) for x, z in intra], 0.05, m["or"], 1)
        # lunette laterale vitree dans le mur (x = +-10,25), meneaux et traverses
        a0, a1 = sorted((s * (DX + EP / 2 - 0.01), s * (DX + EP / 2 + 0.01)))
        prisme(f"Lunette_croisee_verre_{s}", anneau, "x", a0, a1, m["verre"])
        a0, a1 = sorted((s * DX, s * (DX - 0.45)))
        prisme(f"Formeret_{s}", profil, "x", a0, a1, m["lisse"])
        xm = s * (DX + EP / 2 - 0.05)
        for k in range(-5, 6):
            y = 1.6 * k
            h = math.sqrt(RV * RV - y * y)
            tube(f"Lunette_croisee_meneau_{s}_{k}", [(xm, y, ZV), (xm, y, ZV + h)], 0.05, m["metal"], 0)
        for k in range(1, 6):
            z = ZV + 1.6 * k
            w = math.sqrt(RV * RV - (z - ZV) ** 2)
            tube(f"Lunette_croisee_traverse_{s}_{k}", [(xm, -w, z), (xm, w, z)], 0.05, m["metal"], 0)
    # tambour : corniche basse, piliers, verre, corniche haute
    W.tour("Tambour_corniche", [(CR + 0.5, ZTB - 0.35), (CR - 0.65, ZTB - 0.35), (CR - 0.65, ZTB - 0.05),
                                (CR - 0.4, ZTB + 0.25), (CR + 0.5, ZTB + 0.25), (CR + 0.5, ZTB - 0.35)],
           m["lisse"], n=96, col=ARCH, angle_vif=30)
    tube("Tambour_filet_or", [((CR - 0.67) * math.cos(2 * math.pi * i / 96), (CR - 0.67) * math.sin(2 * math.pi * i / 96),
                               ZTB - 0.2) for i in range(96)], 0.05, m["or"], 1, cyclique=True)
    W.tour("Tambour_verre", [(CR + 0.15, ZTB + 0.25), (CR + 0.15, ZDM - 0.4)], m["dome"], n=96, col=ARCH)
    mp = W.maillage_partage("Tambour_pilier", _boite_bm(0.45, 0.55, ZDM - 0.4 - ZTB - 0.25), m["lisse"])
    for k in range(24):
        a = 2 * math.pi * (k + 0.5) / 24
        W.instance(f"Tambour_pilier_{k}", mp, ((CR + 0.05) * math.cos(a), (CR + 0.05) * math.sin(a), ZTB + 0.25),
                   rot=(0, 0, a), col=ARCH)
    W.tour("Tambour_corniche_haute", [(CR + 0.5, ZDM - 0.4), (CR - 0.45, ZDM - 0.4), (CR - 0.6, ZDM - 0.15),
                                      (CR - 0.3, ZDM), (CR + 0.5, ZDM), (CR + 0.5, ZDM - 0.4)],
           m["lisse"], n=96, col=ARCH, angle_vif=30)
    tube("Tambour_filet_or_haut", [((CR - 0.62) * math.cos(2 * math.pi * i / 96), (CR - 0.62) * math.sin(2 * math.pi * i / 96),
                                    ZDM - 0.25) for i in range(96)], 0.04, m["or"], 1, cyclique=True)
    # dome vitre : verre, 24 cotes metalliques, 5 anneaux, oculus dore et lanterne
    a_ocu = math.acos(1.7 / RDM)
    prof = [(RDM * math.cos(a_ocu * i / 24), ZDM + RDM * math.sin(a_ocu * i / 24)) for i in range(25)]
    W.tour("Dome_verre", prof, m["dome"], n=96, col=ARCH, angle_vif=None)
    for k in range(24):
        a = 2 * math.pi * k / 24
        pts = [((r - 0.1) * math.cos(a), (r - 0.1) * math.sin(a), z) for r, z in prof]
        tube(f"Dome_cote_{k}", pts, 0.09 if k % 3 == 0 else 0.055, m["metal"] if k % 3 else m["or"], 0)
    for i in (5, 10, 15, 19):
        r, z = prof[i]
        tube(f"Dome_anneau_{i}", [((r - 0.1) * math.cos(2 * math.pi * j / 96), (r - 0.1) * math.sin(2 * math.pi * j / 96), z)
                                  for j in range(96)], 0.05, m["metal"], 0, cyclique=True)
    zo = prof[-1][1]
    tube("Dome_oculus", [(1.7 * math.cos(2 * math.pi * j / 48), 1.7 * math.sin(2 * math.pi * j / 48), zo)
                         for j in range(48)], 0.14, m["or"], 2, cyclique=True)
    W.tour("Lanterne_verre", [(1.6, zo), (1.6, zo + 2.0)], m["dome"], n=48, col=ARCH)
    for k in range(8):
        a = 2 * math.pi * k / 8
        tube(f"Lanterne_colonnette_{k}", [(1.62 * math.cos(a), 1.62 * math.sin(a), zo), (1.62 * math.cos(a), 1.62 * math.sin(a),
                                                                                           zo + 2.0)], 0.06, m["or"], 1)
    W.tour("Lanterne_coiffe", [(1.95, zo + 2.0), (1.95, zo + 2.15), (1.4, zo + 2.6), (0.6, zo + 3.0), (0.12, zo + 3.6),
                               (0.0, zo + 3.9)], m["or"], n=48, col=ARCH)


def _boite_bm(lx, ly, lz):
    """Boite (bmesh) de base au sol, centree en x et y."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, lz / 2)) @ Matrix.Diagonal((lx, ly, lz, 1)))
    return bm


# ---------------------------------------------------------------- horloge et murs de bout

def horloge(m):
    """Horloge monumentale devant la lunette nord, a 8 h 01."""
    c = Vector((0.0, DY - 0.1, 17.4))
    R = 2.7
    K.cylindre("Horloge_cadran", c, c - Vector((0, 0.08, 0)), R, m["cadran"], n=72, col=ARCH)
    face = Matrix.Translation(c - Vector((0, 0.08, 0))) @ Matrix.Rotation(math.pi / 2, 4, "X")   # z local -> -Y

    def objet(nom, bm, mat):
        bmesh.ops.transform(bm, matrix=face, verts=bm.verts)
        return finir(nom, bm, mat, ARCH, lisse=35)
    # lunette mouluree : listel, tore, gorge, tore, doucine
    bm = bmesh.new()
    revolution(bm, [(R - 0.03, 0.0), (R - 0.03, 0.05), (R + 0.02, 0.11), (R + 0.08, 0.15), (R + 0.14, 0.13), (R + 0.17, 0.09),
                    (R + 0.21, 0.08), (R + 0.25, 0.12), (R + 0.31, 0.16), (R + 0.38, 0.14), (R + 0.42, 0.09),
                    (R + 0.47, 0.07), (R + 0.52, 0.04), (R + 0.56, 0.0)], 96)
    objet("Horloge_lunette", bm, m["or"])
    # cadre sculpte : couronne de feuilles de laurier (48 lobes), perles, cartouche et volutes
    bm = bmesh.new()
    revolution(bm, [(R + 0.55, 0.0, 0.0), (R + 0.6, 0.07, 0.04), (R + 0.7, 0.11, 0.06), (R + 0.8, 0.08, 0.05),
                    (R + 0.86, 0.02, 0.02), (R + 0.86, 0.0, 0.0)], 192, lobes=48, durete=1.6)
    revolution(bm, [(R + 0.9, 0.0, 0.0), (R + 0.9, 0.03, 0.025), (R + 0.95, 0.055, 0.035), (R + 1.0, 0.03, 0.025),
                    (R + 1.0, 0.0, 0.0)], 144, lobes=72, durete=3.0)
    ez, ex = Vector((0, 1, 0)), Vector((1, 0, 0))      # repere du plan du cadran avant la rotation
    for s in (-1, 1):
        exs = ex * s
        # grandes consoles a enroulement sous le cadran et volutes d'epaule au-dessus
        base = Vector((0, 0, 0.05))
        tube_bm(bm, [base + exs * 0.4 - ez * (R + 0.9), base + exs * 1.2 - ez * (R + 0.6), base + exs * 2.1 - ez * (R - 0.3),
                     base + exs * 2.6 - ez * 1.2], lambda t: 0.09 - 0.04 * t, 8)
        tube_bm(bm, spirale(base + exs * 0.55 - ez * (R + 0.55), -exs, ez, 0.32, 0.06, 1.25, a0=-math.pi / 2, n=18),
                lambda t: 0.08 - 0.05 * t, 8)
        tube_bm(bm, [base + exs * 2.6 + ez * 1.2, base + exs * 2.1 + ez * (R - 0.3), base + exs * 1.3 + ez * (R + 0.65),
                     base + exs * 0.5 + ez * (R + 0.95)], lambda t: 0.04 + 0.04 * t, 8)
        tube_bm(bm, spirale(base + exs * 0.62 + ez * (R + 1.15), -exs, ez, 0.22, 0.04, 1.3, a0=math.pi / 2, n=16),
                lambda t: 0.06 - 0.04 * t, 8)
        tube_bm(bm, spirale(base + exs * 3.0, exs, ez, 0.3, 0.05, 1.2, a0=math.pi, n=16), lambda t: 0.07 - 0.04 * t, 8)
    # cartouche sommital (coquille a godrons) et pendentif bas
    revolution(bm, [(0.0, 0.0), (0.55, 0.0, 0.0), (0.5, 0.12, 0.08), (0.3, 0.22, 0.06), (0.0, 0.26)], 40,
               centre=(0, R + 1.25, 0.0), lobes=10, durete=1.2)
    revolution(bm, [(0.0, 0.0), (0.32, 0.0), (0.3, 0.1), (0.18, 0.18), (0.0, 0.2)], 24, centre=(0, -(R + 1.15), 0.0))
    objet("Horloge_cadre", bm, m["or"])
    # cercle des minutes (filets noirs)
    for k, rr in enumerate((R - 0.08, R - 0.52, R - 0.72)):
        tube(f"Horloge_filet_{k}", [(c.x + rr * math.cos(2 * math.pi * i / 72), c.y - 0.095, c.z + rr * math.sin(2 * math.pi * i / 72))
                                    for i in range(72)], 0.012, m["aiguille"], 0, cyclique=True)
    tube("Horloge_cerclage_2", [(c.x + (R - 0.55) * math.cos(2 * math.pi * i / 72), c.y - 0.12,
                                 c.z + (R - 0.55) * math.sin(2 * math.pi * i / 72)) for i in range(72)], 0.03, m["or"], 2,
         cyclique=True)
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
    def cercle(cx, cz, r, n=20):
        return [(cx + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n)]

    def anneau_plat(bm, cz, r0, r1, n=24):
        """Anneau plat (Breguet) dans le plan xz, epaisseur en y."""
        A = cercle(0.0, cz, r1, n)
        B = cercle(0.0, cz, r0, n)
        for i in range(n):
            j = (i + 1) % n
            plaque_bm(bm, [A[i], A[j], B[j], B[i]], -0.015, 0.015)

    for nom, angle, lg, larg in (("heures", math.radians((8 + 1 / 60) * 30), 1.5, 0.16),
                                 ("minutes", math.radians(6), 2.25, 0.1)):
        # aiguille ouvragee : contrepoids en anneau, tige effilee, pomme Breguet evidee, fer de lance
        bm = bmesh.new()
        e = larg / 2
        tete = lg - 0.3
        pc = tete * 0.62                      # centre de la pomme
        rp = 0.11 if nom == "heures" else 0.085
        plaque_bm(bm, [(-e * 0.6, -0.12), (e * 0.6, -0.12), (e * 0.45, pc - rp * 0.9), (-e * 0.45, pc - rp * 0.9)],
                  -0.015, 0.015)
        anneau_plat(bm, pc, rp * 0.62, rp)
        plaque_bm(bm, [(-e * 0.4, pc + rp * 0.9), (e * 0.4, pc + rp * 0.9), (e * 0.22, tete - 0.2), (-e * 0.22, tete - 0.2)],
                  -0.015, 0.015)
        plaque_bm(bm, [(0.0, tete - 0.27), (e * 1.3, tete - 0.14), (0.0, tete), (-e * 1.3, tete - 0.14)], -0.015, 0.015)
        anneau_plat(bm, -0.22, 0.05, 0.1, 20)
        plaque_bm(bm, cercle(0.0, 0.0, 0.08, 16), -0.02, 0.02)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(c - Vector((0, 0.16, 0))) @ Matrix.Rotation(angle, 4, "Y"),
                            verts=bm.verts)
        finir(f"Horloge_{nom}", bm, m["aiguille"], ARCH)
    K.cylindre("Horloge_axe", c - Vector((0, 0.08, 0)), c - Vector((0, 0.22, 0)), 0.12, m["or"], n=16, col=ARCH)
    # couronne et volutes dorees sous le cadran
    K.cylindre("Horloge_console", (0, DY - 0.15, 14.0), (0, DY - 0.6, 14.0), 0.5, m["or"], r2=0.2, n=24, col=ARCH)


def murs_de_bout(m):
    # baies vitrees : deux par mur de bout, de part et d'autre de l'axe, sur la ville
    for s, cote in ((-1, "sud"), (1, "nord")):
        f = s * DY
        for c in (-1, 1):
            x = c * BAIE_X
            fenetre(f"Baie_{cote}_{c:+d}", "y", s, f, x, BAIE_R, BAIE_Z0, BAIE_ZA, m)
            r = BAIE_R + 0.14
            yb = f - s * 0.08
            tube(f"Baie_moulure_{cote}_{c:+d}", [(x - r, yb, BAIE_Z0 - 0.1)] + [
                (x + r * math.cos(math.pi * i / 24), yb, BAIE_ZA + r * math.sin(math.pi * i / 24)) for i in range(24, -1, -1)]
                 + [(x + r, yb, BAIE_Z0 - 0.1)], 0.09, m["lisse"], 1)
            y0, y1 = sorted((f, f - s * 0.24))
            bx(f"Baie_appui_{cote}_{c:+d}", x - r - 0.2, y0, BAIE_Z0 - 0.2, x + r + 0.2, y1, BAIE_Z0 - 0.05, m["lisse"], 0.015)
    # nord : inscription doree sur cartouche de marbre sombre (lisible de l'entree), porte du belvedere
    yc = DY - 0.08
    bx("Inscription_cartouche", -4.35, yc, 8.75, 4.35, DY, 12.3, m["sombre"], 0.02)
    tube("Inscription_cadre", [(-4.2, yc - 0.03, 8.9), (4.2, yc - 0.03, 8.9), (4.2, yc - 0.03, 12.15),
                               (-4.2, yc - 0.03, 12.15)], 0.04, m["or"], 1, cyclique=True)
    for nom, corps, taille, z in (("Inscription_nord", "MUSÉE DES RÉUSSITES", 0.66, 11.38),
                                  ("Inscription_nord_2", "DE L'HUMANITÉ", 0.66, 10.42),
                                  ("Dates_nord", "2006  -  2046", 0.46, 9.45)):
        ob = K.texte(nom, corps, taille, (0, yc - 0.04, z), m["lettres"], relief=0.025)
        bpy.context.view_layer.update()
        if ob.dimensions.x > 7.8:
            ob.data.size *= 7.8 / ob.dimensions.x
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
    K.texte("Inscription_sud", "2006  -  2046", 0.5, (0, -DY + 0.03, 9.2), m["lettres"], rot=(math.pi / 2, 0, math.pi),
            relief=0.02)
    W.collision("col_portail", (0, -DY + 0.2, 2), (5.6, 0.4, 4))


# ---------------------------------------------------------------- escalier et ascenseur

def pilastre_depart_mesh(m):
    """Pilastre de depart : socle a plinthe et tore, de a tables saillantes et cadres, corniche a doucine (0,8 x 0,8 x 1,1)."""
    if "pilastre" in LAMPADAIRES:
        return LAMPADAIRES["pilastre"]
    bm = bmesh.new()
    for z0, z1, c in ((0.0, 0.1, 0.9), (0.1, 0.14, 0.86), (0.14, 0.18, 0.82), (0.18, 0.86, 0.74), (0.86, 0.9, 0.8),
                      (0.9, 0.95, 0.86), (0.95, 1.02, 0.9), (1.02, 1.06, 0.84), (1.06, 1.1, 0.78)):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0, (z0 + z1) / 2)) @ Matrix.Diagonal((c, c, z1 - z0, 1)))
    for k in range(4):
        rz = Matrix.Rotation(k * math.pi / 2, 4, "Z")
        # table saillante et cadre a quatre baguettes
        bmesh.ops.create_cube(bm, size=1.0, matrix=rz @ Matrix.Translation((0.375, 0, 0.52)) @ Matrix.Diagonal((0.03, 0.44, 0.5, 1)))
        for dy, dz, ly, lz in ((0, 0.235, 0.56, 0.04), (0, 0.805, 0.56, 0.04), (-0.26, 0.52, 0.04, 0.53), (0.26, 0.52, 0.04, 0.53)):
            bmesh.ops.create_cube(bm, size=1.0, matrix=rz @ Matrix.Translation((0.38, dy, dz)) @ Matrix.Diagonal((0.04, ly, lz, 1)))
    LAMPADAIRES["pilastre"] = W.maillage_partage("Pilastre_depart", bm, m["lisse"])
    K.uv_metres(LAMPADAIRES["pilastre"])
    return LAMPADAIRES["pilastre"]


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
        chemin = [(s * (LE + 0.175), y, z) for y, z in haut] + [(s * (LE + 0.175), TF + 0.4, ZT + 1.0)]
        # chaperon de pierre moulure (doucine et tore) puis main courante de bronze en champignon
        bm = bmesh.new()
        balayage_bm(bm, chemin, [(-0.215, -0.02), (0.215, -0.02), (0.215, 0.02), (0.2, 0.035), (0.205, 0.06),
                                 (0.17, 0.085), (0.12, 0.1), (-0.12, 0.1), (-0.17, 0.085), (-0.205, 0.06),
                                 (-0.2, 0.035), (-0.215, 0.02)])
        finir(f"Limon_chaperon_{s}", bm, m["lisse"], ARCH, lisse=40)
        bm = bmesh.new()
        balayage_bm(bm, chemin, [(-0.03, 0.1), (0.03, 0.1), (0.035, 0.12), (0.065, 0.135), (0.07, 0.16), (0.055, 0.185),
                                 (0.0, 0.2), (-0.055, 0.185), (-0.07, 0.16), (-0.065, 0.135), (-0.035, 0.12)])
        finir(f"Main_courante_{s}", bm, m["bronze"], ARCH, lisse=50)
        for (ya, za), (yb, zb) in zip(haut, haut[1:]):
            W.collision(f"col_limon_{s}_{ya:.1f}", (s * (LE + 0.175), (ya + yb) / 2, (max(za, zb)) / 2 + 0.1),
                        (0.4, yb - ya, max(za, zb) + 0.2))
        # piedestal de depart et lampadaire
        W.instance(f"Escalier_pilastre_{s}", pilastre_depart_mesh(m), (s * (LE + 0.175), Y0 - 0.7, 0.0), col=ARCH)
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

LAMPADAIRES = {}


def lampadaire_mesh(h, m):
    """Candelabre de bronze patine, partage par hauteur : socle moulure a pattes en volute, fut cannele a bagues,
    chapiteau a feuilles, quatre bras en crosse soutenus par des volutes, coupelles et galeries des globes."""
    if h in LAMPADAIRES:
        return LAMPADAIRES[h]
    bm = bmesh.new()
    ez = Vector((0, 0, 1))
    # socle : plateau, doucine, tore, gorge, vase
    revolution(bm, [(0.0, 0.0), (0.30, 0.0), (0.30, 0.04), (0.285, 0.055), (0.285, 0.07), (0.25, 0.085),
                    (0.262, 0.105), (0.262, 0.125), (0.235, 0.14), (0.20, 0.16), (0.16, 0.22), (0.13, 0.30),
                    (0.115, 0.38), (0.125, 0.42), (0.135, 0.45), (0.125, 0.48), (0.095, 0.50), (0.085, 0.53),
                    (0.095, 0.56), (0.08, 0.585)], 32)
    # quatre pattes en volute
    for k in range(4):
        a = k * math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        tube_bm(bm, [d * 0.14 + ez * 0.40, d * 0.20 + ez * 0.30, d * 0.255 + ez * 0.19, d * 0.285 + ez * 0.135],
                lambda t: 0.02 + 0.01 * t, 6)
        tube_bm(bm, spirale(d * 0.27 + ez * 0.13, d, ez, 0.03, 0.008, 1.1, a0=0.0), 0.013, 6)
    # fut : bague basse, cannelures, bague mediane, cannelures, collier
    zb = 0.48 * h
    revolution(bm, [(0.08, 0.585), (0.09, 0.60), (0.095, 0.62), (0.09, 0.64), (0.072, 0.655)], 24)
    revolution(bm, [(0.07, 0.655, 0.0), (0.069, 0.68, -0.012), (0.064, zb - 0.06, -0.012), (0.064, zb - 0.04, 0.0)],
               48, lobes=12, durete=0.6)
    revolution(bm, [(0.064, zb - 0.04), (0.08, zb - 0.025), (0.088, zb), (0.08, zb + 0.025), (0.10, zb + 0.045),
                    (0.10, zb + 0.06), (0.08, zb + 0.08), (0.06, zb + 0.095)], 24)
    revolution(bm, [(0.06, zb + 0.095, 0.0), (0.059, zb + 0.12, -0.011), (0.052, h - 0.86, -0.011),
                    (0.052, h - 0.84, 0.0)], 48, lobes=12, durete=0.6)
    revolution(bm, [(0.052, h - 0.84), (0.07, h - 0.82), (0.075, h - 0.79), (0.06, h - 0.77)], 24)
    # chapiteau a feuilles qui porte les bras
    revolution(bm, [(0.06, h - 0.77), (0.07, h - 0.70), (0.09, h - 0.62), (0.105, h - 0.56), (0.12, h - 0.53),
                    (0.115, h - 0.505), (0.07, h - 0.49), (0.05, h - 0.47)], 24)
    revolution(bm, [(0.058, h - 0.76, 0.0), (0.066, h - 0.70, 0.02), (0.08, h - 0.62, 0.035), (0.10, h - 0.56, 0.04),
                    (0.112, h - 0.528, 0.045)], 32, lobes=8, durete=2.5)
    # tige haute et coupelle du globe sommital, fleuron au-dessus
    revolution(bm, [(0.045, h - 0.47), (0.04, h - 0.16), (0.055, h - 0.14), (0.055, h - 0.11), (0.07, h - 0.08),
                    (0.11, h - 0.03), (0.125, h + 0.005), (0.115, h + 0.02), (0.0, h + 0.02)], 24)
    revolution(bm, [(0.0, h + 0.388), (0.045, h + 0.395), (0.05, h + 0.41), (0.03, h + 0.43), (0.022, h + 0.47),
                    (0.032, h + 0.49), (0.012, h + 0.53), (0.0, h + 0.57)], 16)
    # bras en crosse, volutes de soutien, coupelles et galeries
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        d = Vector((math.cos(a), math.sin(a), 0))
        bras = [d * 0.06 + ez * (h - 0.51), d * 0.16 + ez * (h - 0.50), d * 0.26 + ez * (h - 0.47),
                d * 0.35 + ez * (h - 0.43), d * 0.42 + ez * (h - 0.39), d * 0.45 + ez * (h - 0.35),
                d * 0.45 + ez * (h - 0.33)]
        tube_bm(bm, bras, 0.02, 8)
        tube_bm(bm, spirale(d * 0.40 + ez * (h - 0.36), -d, ez, 0.035, 0.008, 1.0, a0=-math.pi / 2), 0.011, 6)
        tube_bm(bm, [d * 0.055 + ez * (h - 0.74), d * 0.11 + ez * (h - 0.71), d * 0.16 + ez * (h - 0.64),
                     d * 0.175 + ez * (h - 0.585)], 0.012, 6)
        tube_bm(bm, spirale(d * 0.24 + ez * (h - 0.575), d, ez, 0.065, 0.012, 1.35, a0=math.pi), 0.012, 6)
        c = d * 0.45 + ez * (h - 0.13)
        revolution(bm, [(0.0, -0.205), (0.03, -0.20), (0.075, -0.175), (0.095, -0.15), (0.09, -0.14),
                        (0.0, -0.14)], 20, centre=tuple(c))
        anneau = [c + Vector((0.172 * math.cos(2 * math.pi * i / 24), 0.172 * math.sin(2 * math.pi * i / 24), -0.03))
                  for i in range(25)]
        tube_bm(bm, anneau, 0.006, 5, fermer=False)
        for g in range(3):
            b = 2 * math.pi * g / 3 + a
            e = Vector((math.cos(b), math.sin(b), 0))
            tube_bm(bm, [c + e * 0.09 - ez * 0.15, c + e * 0.15 - ez * 0.10, c + e * 0.172 - ez * 0.03], 0.006, 4)
    LAMPADAIRES[h] = W.maillage_partage(f"Lampadaire_{h:.1f}", bm, m["bronze"])
    return LAMPADAIRES[h]


def lampadaire(nom, base, m, h=3.6):
    x, y, z = base
    W.instance(nom + "_fut", lampadaire_mesh(h, m), (x, y, z), col=MOB)
    if "globe_17" not in LAMPADAIRES:
        for cle, r in (("globe_17", 0.17), ("globe_20", 0.2)):
            me = W.maillage_partage(f"Lampadaire_{cle}", W.tour(cle, profil_globe(r), n=28, donnees=True), m["globe"])
            for p in me.polygons:
                p.use_smooth = True
            LAMPADAIRES[cle] = me
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        p = (x + 0.45 * math.cos(a), y + 0.45 * math.sin(a), z + h - 0.25)
        W.instance(f"{nom}_globe_{k}", LAMPADAIRES["globe_17"], (p[0], p[1], p[2] + 0.12), col=MOB)
    W.instance(f"{nom}_globe_haut", LAMPADAIRES["globe_20"], (x, y, z + h + 0.2), col=MOB)


def profil_globe(r, n=14):
    """Demi-cercle de 14 segments : globe lisse (l'ancien profil a 4 segments donnait des facettes)."""
    return [(0.0, -r)] + [(r * math.sin(math.pi * i / n), -r * math.cos(math.pi * i / n)) for i in range(1, n)] + [(0.0, r)]


def piedestal(nom, x, y, m, h=1.05, c=0.95, titre=None):
    bx(f"{nom}_socle", x - c / 2 - 0.06, y - c / 2 - 0.06, 0, x + c / 2 + 0.06, y + c / 2 + 0.06, 0.14, m["sombre"], 0.01, EXPO)
    bx(f"{nom}_fut", x - c / 2, y - c / 2, 0.14, x + c / 2, y + c / 2, h - 0.08, m["lisse"], 0.01, EXPO)
    bx(f"{nom}_tablette", x - c / 2 - 0.05, y - c / 2 - 0.05, h - 0.08, x + c / 2 + 0.05, y + c / 2 + 0.05, h, m["sombre"],
       0.01, EXPO)
    # moulures : talon au pied du de, filet et gorge sous la tablette, plinthe doree
    bx(f"{nom}_talon", x - c / 2 - 0.025, y - c / 2 - 0.025, 0.14, x + c / 2 + 0.025, y + c / 2 + 0.025, 0.2, m["lisse"],
       0.012, EXPO)
    bx(f"{nom}_gorge", x - c / 2 - 0.022, y - c / 2 - 0.022, h - 0.15, x + c / 2 + 0.022, y + c / 2 + 0.022, h - 0.08,
       m["lisse"], 0.015, EXPO)
    bx(f"{nom}_filet", x - c / 2 - 0.008, y - c / 2 - 0.008, h - 0.19, x + c / 2 + 0.008, y + c / 2 + 0.008, h - 0.175,
       m["or"], 0.0, EXPO)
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
    # pied balustre mouluré, cannele, quatre consoles a volutes
    bm = bmesh.new()
    # pied massif : socle large en doucine, fut cannele epais, vase ; huit consoles pleines (plus d'effet trepied)
    revolution(bm, [(0.0, 0.3), (0.8, 0.3), (0.8, 0.38), (0.76, 0.41), (0.78, 0.46), (0.68, 0.52), (0.54, 0.6),
                    (0.45, 0.66), (0.47, 0.7), (0.39, 0.75), (0.30, 0.85), (0.27, 0.95)], 48)
    revolution(bm, [(0.27, 0.95, 0.0), (0.265, 1.0, -0.025), (0.21, 1.9, -0.02), (0.21, 1.95, 0.0)], 64, lobes=16,
               durete=0.6)
    revolution(bm, [(0.21, 1.95), (0.25, 1.97), (0.25, 2.0), (0.22, 2.02), (0.27, 2.08), (0.34, 2.15), (0.35, 2.19),
                    (0.28, 2.22), (0.14, 2.3), (0.0, 2.32)], 48)
    ez = Vector((0, 0, 1))
    for k in range(8):
        a = math.pi / 4 + k * math.pi / 4
        d = Vector((math.cos(a), math.sin(a), 0))
        gros = k % 2 == 0
        f = 1.0 if gros else 0.7
        tube_bm(bm, [d * 0.25 + ez * 1.15, d * 0.38 + ez * 0.92, d * (0.5 + 0.06 * f) + ez * 0.66,
                     d * (0.58 + 0.1 * f) + ez * 0.5], lambda t, f=f: (0.06 + 0.035 * t) * f, 8)
        tube_bm(bm, spirale(d * (0.55 + 0.1 * f) + ez * 0.53, d, ez, 0.09 * f, 0.02, 1.3, a0=0.0, n=16), 0.04 * f, 8)
        if gros:
            tube_bm(bm, spirale(d * 0.32 + ez * 1.2, -d, ez, 0.07, 0.015, 1.2, a0=math.pi, n=12), 0.03, 6)
    W.instance("Armillaire_pied", W.maillage_partage("Armillaire_pied", bm, m["bronze"]), (0, 0, 0), col=EXPO)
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
    tube("Armillaire_support", [(0, 0, 2.25), (0, 0, c.z - R - 0.06)], 0.1, m["bronze"], 2, col=EXPO)
    W.collision("col_armillaire", (0, 0, 1.2), (3.6, 3.6, 2.4))
    K.texte("Armillaire_titre", "La Sphère des Réussites", 0.09, (0, -1.96, 0.22), m["or"], relief=0.005)


def vitrine(nom, x, y, m, contenu):
    bx(f"{nom}_meuble", x - 0.85, y - 0.42, 0, x + 0.85, y + 0.42, 0.88, m["bois"], 0.015, EXPO)
    # ebenisterie : plinthe de marbre, panneaux en relief, ceinture de bronze sous le plateau
    bx(f"{nom}_plinthe", x - 0.88, y - 0.45, 0, x + 0.88, y + 0.45, 0.09, m["sombre"], 0.01, EXPO)
    bx(f"{nom}_ceinture", x - 0.865, y - 0.435, 0.8, x + 0.865, y + 0.435, 0.84, m["bronze"], 0.006, EXPO)
    for c in (-1, 1):
        for k in (-1, 1):
            bx(f"{nom}_panneau_{c}_{k}", x + k * 0.42 - 0.34, y + c * 0.42 - 0.012, 0.2, x + k * 0.42 + 0.34,
               y + c * 0.42 + 0.012, 0.7, m["bois"], 0.01, EXPO)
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


def banc_meshes(m, L=2.2):
    """Banc de square a joues de fonte ouvragees (pieds en crosse, accotoirs a volute) et lattes de bois.
    Meme repere que K.banc : assise a 0,46 m, l'assis regarde vers -Y local, dossier vers +Y."""
    if "banc" in LAMPADAIRES:
        return LAMPADAIRES["banc"]
    bm = bmesh.new()
    for i in range(4):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, -0.19 + i * 0.125, 0.455))
                              @ Matrix.Diagonal((L, 0.105, 0.04, 1)))
    for i in range(3):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((0, 0.255 + i * 0.035, 0.6 + i * 0.13))
                              @ Matrix.Rotation(math.radians(-15), 4, "X") @ Matrix.Diagonal((L, 0.03, 0.1, 1)))
    bois = W.maillage_partage("Banc_bois", bm, m["bois"])
    K.uv_metres(bois)
    bm = bmesh.new()
    ey, ez = Vector((0, 1, 0)), Vector((0, 0, 1))
    for x in (-L / 2 + 0.16, 0.0, L / 2 - 0.16):
        o = Vector((x, 0, 0))
        mince = x == 0.0
        r = 0.018 if mince else 0.026
        # pied avant en crosse, traverse d'assise, pied arriere qui monte en montant de dossier
        tube_bm(bm, [o - ey * 0.27 + ez * 0.05, o - ey * 0.22 + ez * 0.2, o - ey * 0.2 + ez * 0.43, o + ey * 0.2 + ez * 0.43],
                r, 6)
        tube_bm(bm, spirale(o - ey * 0.23 + ez * 0.06, -ey, ez, 0.06, 0.012, 1.1, a0=math.pi / 2, n=12), r * 0.8, 6)
        tube_bm(bm, [o + ey * 0.27 + ez * 0.0, o + ey * 0.22 + ez * 0.2, o + ey * 0.21 + ez * 0.43, o + ey * 0.27 + ez * 0.66,
                     o + ey * 0.31 + ez * 0.9], r, 6)
        tube_bm(bm, spirale(o + ey * 0.0 + ez * 0.3, ey, ez, 0.1, 0.02, 1.2, a0=0.0, n=14), r * 0.6, 5)
        if not mince:
            # accotoir a volute
            tube_bm(bm, [o + ey * 0.25 + ez * 0.62, o + ey * 0.05 + ez * 0.68, o - ey * 0.15 + ez * 0.66],
                    0.022, 6)
            tube_bm(bm, spirale(o - ey * 0.2 + ez * 0.6, -ey, ez, 0.06, 0.01, 1.2, a0=math.pi / 2, n=12), 0.02, 6)
            tube_bm(bm, [o - ey * 0.19 + ez * 0.54, o - ey * 0.2 + ez * 0.43], 0.018, 6)
    LAMPADAIRES["banc"] = (bois, W.maillage_partage("Banc_fonte", bm, m["bronze"]))
    return LAMPADAIRES["banc"]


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
        bois, fonte = banc_meshes(m)
        W.instance(f"Banc_{k}_bois", bois, (x, y, z), (0, 0, a), col=MOB)
        W.instance(f"Banc_{k}_fonte", fonte, (x, y, z), (0, 0, a), col=MOB)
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
    LAMPADAIRES.clear()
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
    percer_fenetres()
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
        "disposition": "nef-6",
        "theme": "Nef sous verrière en berceau croisée en son centre par une coupole vitrée sur tambour, "
                 "grandes fenêtres sur la ville, exposition dans l'allée, escalier vers les terrasses",
        "fichier": "hall.glb", "unites": "mètres, Y vers le haut (glTF)", "repere": "gltf",
        "triangles": tris, "taille_octets": taille,
        "oeuvres": [],
        "depart": {"noeud": "depart_visiteur", "position": gl(DEPART), "cible": gl((0, 26.0, 12.0)),
                   "hauteur_yeux": 1.6, "regard": "vers -Z, légèrement relevé : allée, coupole, escalier et "
                                                  "horloge au fond"},
        "coupole": {"centre_sol": [0.0, 0.0, 0.0], "croisee": "x et z gltf de -10 à 10",
                    "base_tambour": ZTB, "naissance_dome": ZDM, "rayon_dome": RDM,
                    "sommet_lanterne": round(ZDM + math.sqrt(RDM ** 2 - 1.7 ** 2) + 3.9, 2),
                    "noeuds": ["Dome_verre", "Tambour_verre", "Lanterne_verre", "Pendentif_*"]},
        "fenetres": {"murs_longs": f"12 par mur, plein cintre {2 * FEN_R} m x {FEN_ZA + FEN_R - FEN_Z0:.2f} m, "
                                   f"appui à y = {FEN_Z0}, centres z gltf = -20 à 24 par pas de 4",
                     "murs_de_bout": f"2 par mur, plein cintre {2 * BAIE_R} m, x = ±{BAIE_X}, appui à y = {BAIE_Z0}",
                     "lunettes": "lunettes vitrées des bouts et des côtés de la croisée",
                     "vue": "Nef_ciel : sphère panoramique émissive (rayon 90 m) d'un HDRI Poly Haven CC0 "
                            "(Park Bench, Greg Zaal : parc et étang au soleil bas), vue à travers fenêtres, verrière et coupole"},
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
                       "sommet_voute": ZV + RV, "terrasses": ZT, "colonnades_x": [-XC, XC],
                       "sommet_coupole": round(ZDM + math.sqrt(RDM ** 2 - 1.7 ** 2) + 3.9, 2)},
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
            "conseil": "Aucune lumière dans le .glb. Nef_ciel est une sphère panoramique émissive de 90 m de rayon "
                       "centrée à l'origine (parc et ciel) : plan lointain de la caméra à 200 m au moins, ne pas "
                       "la soumettre au brouillard ni aux ombres. Verres en alphaMode BLEND. Soleil avec ombres "
                       "(carte 2048, caméra d'ombre couvrant 24 x 60 m, hauteur 40 m pour la coupole). Globes, "
                       "cadran, lettres de l'inscription et verre du dôme émissifs : un bloom léger les fait "
                       "briller. Masquer sol_* et col_*.",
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
