"""Salle "La Salle Forte" (oeuvres imaginees les plus precieuses, 2044 et 2045).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/salle_forte.py
Produit : salles/salle_forte.blend, web/salle_forte.glb, web/salle_forte.json.
Controles (intersections, liaisons, contrat du .glb) :
  blender -b musee/salles/salle_forte.blend --python-exit-code 1 -P musee/scripts/salle_forte.py -- --controles
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/salle_forte.py -- --verifier-glb
Rendus : blender -b musee/salles/salle_forte.blend --python-exit-code 1 -P musee/scripts/render.py --
         --out musee/rendus/salle_forte/it1 --cam ensemble,piece_lien_neuronal_1,piece_premier_passeport_martien

Gabarit nef-15x20 (scripts/commun.py) : 15 x 20 x 6 m, entree de 4 m au centre du mur d'entree (-Y), mur du fond
en +Y (mur blinde perce de deux soupiraux grillages), murs et plafond rocheux, portique de securite a l'entree.
Oeuvres reelles (2009, 2018) en vitrines murales sur le mur gauche, oeuvres imaginees au centre.
Textures precalculees dans assets/_genere_forte (dossier propre a cette salle).
"""
import json
import math
import os
import random
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, RACINE)
import kit as K  # noqa: E402
from kit import web as W  # noqa: E402

sys.path.insert(0, ICI)
import commun as C  # noqa: E402

W.GENERE = os.path.join(K.ASSETS, "_genere_forte")   # ne touche pas aux textures des autres salles

BLEND = os.path.join(RACINE, "salles", "salle_forte.blend")
GLB = os.path.join(RACINE, "web", "salle_forte.glb")
JSON = os.path.join(RACINE, "web", "salle_forte.json")

SPEC = C.spec()
H = SPEC.hauteur
YF = SPEC.profondeur / 2
XM = SPEC.largeur / 2
SOCLE = (2.1, 1.5, 0.72)
ZS = SOCLE[2]
X1, X2, YO = -3.2, 3.2, 2.2
VW, VD, VH = 1.5, 1.0, 1.0            # vitrines (sur le socle)
ZB = ZS + 0.04                        # dessus du plateau interieur des vitrines
CZ_PORTE = 1.52                       # centre de la porte de coffre
ETAT = {"groupe1": [], "groupe2": []}

OEUVRES = [
    {
        "id": "oeuvre_lien_neuronal_1",
        "court": "lien_neuronal_1",
        "annee": 2044,
        "titre": "Lien Neuronal 1",
        "cartel": ("En 2044, le Lien Neuronal 1 devient le premier lien cerveau-ordinateur proposé à "
                   "tous : il permet d'écrire par la pensée, et chacun le retire quand il veut. Le tout "
                   "premier exemplaire a été volé dans cette vitrine. Il n'en reste que l'empreinte."),
    },
    {
        "id": "oeuvre_premier_passeport_martien",
        "court": "premier_passeport_martien",
        "annee": 2045,
        "titre": "Le Premier Passeport Martien",
        "cartel": ("En 2045, une habitante de la première base martienne reçoit le passeport "
                   "n° 000001. Il ne ferme aucune frontière : ses titulaires restent citoyens de "
                   "l'Humanité, sur Terre comme sur Mars."),
    },
]

# oeuvres reelles : vitrine murale (u = position le long du mur gauche), cartel mural a sa droite
DECALAGE_CARTEL = 1.16
REELLES = [
    {"id": "oeuvre_premier_bloc", "court": "premier_bloc", "annee": 2009, "reel": True, "mur": "gauche", "u": -1.7,
     "titre": "Le Premier Bloc de la Chaîne",
     "cartel": ("Le premier bloc de la première chaîne de blocs est créé le 3 janvier 2009 : une monnaie "
                "protégée par la cryptographie, sans banque.\nSource : bloc de genèse, 3 janvier 2009."),
     "source": "bloc de genèse, 3 janvier 2009"},
    {"id": "oeuvre_rgpd", "court": "rgpd", "annee": 2018, "reel": True, "mur": "gauche", "u": 1.3,
     "titre": "Le RGPD",
     "cartel": ("Le règlement européen sur la protection des données (RGPD) entre en application le 25 mai "
                "2018.\nSource : entrée en application le 25 mai 2018."),
     "source": "entrée en application le 25 mai 2018"},
]
TOUTES = REELLES + OEUVRES      # ordre chronologique


# ---------------------------------------------------------------- utilitaires

def revol(nom, profil, mat, n=48, pos=(0, 0, 0), rot=(0, 0, 0), ferme=True, angle_vif=40, col="Oeuvres"):
    """Solide de revolution ferme (profil boucle), normales recalculees."""
    prof = list(profil) + ([profil[0]] if ferme else [])
    bm = W.tour(nom, prof, None, n, donnees=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = W._finir_mesh(bm, nom, mat, col, angle_vif)
    ob.location = pos
    ob.rotation_euler = rot
    return ob


def cercle(rc, zc, r, n=12):
    return [(rc + r * math.cos(2 * math.pi * i / n), zc + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def dist_seg(p, a, b):
    ab = b - a
    t = max(0.0, min(1.0, (p - a).dot(ab) / max(ab.length_squared, 1e-12)))
    return (p - (a + ab * t)).length


def texture_ruban(nom):
    """Rayures jaunes et noires a 45 degres, raccordables (ruban de scene de vol)."""
    import numpy as np
    t = 256
    v, u = np.mgrid[0:t, 0:t] / t
    ph = ((u + v) * 2.0) % 1.0
    k = np.clip((np.abs(ph - 0.5) - 0.25) * 40 + 0.5, 0, 1)        # bords adoucis
    jaune, noir = np.array(W.lin((236, 186, 22))), np.array(W.lin((22, 20, 18)))
    base = jaune * k[..., None] + noir * (1 - k[..., None])
    r = 0.35 + 0.15 * (1 - k)
    orm = np.dstack((np.ones_like(r), r, np.zeros_like(r)))
    s = os.path.join(W.GENERE, nom)
    return {"diff": W._ecrire(W._vers_srgb(base), s + "_diff.jpg", 90), "orm": W._ecrire(orm, s + "_orm.jpg", 85)}


# ---------------------------------------------------------------- materiaux

def etape_materiaux():
    import shutil
    shutil.rmtree(W.GENERE, ignore_errors=True)
    lin = W.lin
    m = {}
    m["mur"] = W.mat_asset("Mur_ardoise", "plastered_wall_04", 1.5, couleur=lin((70, 76, 98)), contraste=1.25,
                           rug=(0.45, 0.96), normale=2.6)
    blind = W.textures_carrelage("Fond_blindage", 2.4, 2, 2, [lin((66, 72, 90)), lin((60, 66, 84))],
                                 joint_m=0.010, joint_coul=lin((22, 24, 30)), rug_carreau=(0.28, 0.62),
                                 rug_joint=0.9, bombe=0.0025, taille=1024, variation=0.03)
    m["mur_fond"] = W.mat_web("Fond_blindage", cartes=blind, tuile=2.4, normale=1.0)
    m["plafond"] = W.mat_asset("Plafond_nuit", "plastered_wall_04", 1.5, couleur=lin((44, 46, 56)),
                               contraste=1.1, rug=(0.5, 0.97), normale=2.0)
    sol = W.textures_carrelage("Sol_dalles", 2.4, 2, 2, [lin((86, 88, 96)), lin((74, 76, 84))], joint_m=0.005,
                               joint_coul=lin((26, 27, 30)), rug_carreau=(0.16, 0.48), rug_joint=0.9,
                               bombe=0.0008, taille=1024, variation=0.03)
    m["sol"] = W.mat_web("Sol_dalles", cartes=sol, tuile=2.4, normale=1.0)
    m["socle"] = W.mat_asset("Socle_granit", "concrete_floor_02", 1.4, couleur=lin((58, 60, 68)), contraste=0.7,
                             rug=(0.22, 0.62), normale=0.6)
    m["bois"] = W.mat_asset("Bois_fonce", "fine_grained_wood", 0.6, luminance=0.10, saturation=1.0,
                            rug=(0.32, 0.6), normale=0.6)
    m["inox"] = W.mat_asset("Acier_brosse", "concrete_floor_02", 0.5, couleur=(0.62, 0.63, 0.65),
                            contraste=0.12, rug=(0.16, 0.34), metal=1.0, avec_normale=False, taille=512)
    m["metal"] = W.mat_asset("Metal_noir", "concrete_floor_02", 0.6, couleur=(0.045, 0.046, 0.05),
                             contraste=0.25, rug=(0.32, 0.55), metal=1.0, avec_normale=False, taille=512)
    m["cartel"] = W.mat_asset("Cartel_papier", "plastered_wall_04", 1.0, couleur=lin((240, 233, 216)),
                              contraste=0.12, rug=(0.6, 0.8), normale=0.25, taille=512)
    m["lisere"] = W.mat_web("Lisere_froid", (0.03, 0.03, 0.04), 0.5, emission=(0.55, 0.75, 1.0), force=1.6)
    m["texte"] = W.mat_web("Texte_ivoire", lin((236, 230, 214)), 0.55, emission=lin((236, 230, 214)), force=0.35)
    m["encre"] = W.mat_web("Encre", (0.018, 0.016, 0.014), 0.55)
    m["panneau"] = W.mat_web("Retrait_sombre", (0.02, 0.02, 0.025), 0.6)
    m["bandeau"] = W.mat_web("Rouge_alerte", lin((196, 42, 38)), 0.35)
    m["bandeau_texte"] = W.mat_web("Texte_creme", lin((250, 244, 230)), 0.5)
    m["rouge_mur"] = W.mat_web("Rouge_mur", lin((210, 56, 48)), 0.4, emission=lin((210, 56, 48)), force=0.25)
    ETAT["m"] = m
    o = {}
    o["acier"] = W.mat_asset("Acier_coffre", "concrete_floor_02", 0.9, couleur=(0.50, 0.52, 0.55), contraste=0.35,
                             rug=(0.22, 0.52), metal=1.0, normale=0.35, taille=1024)
    o["acier_sombre"] = W.mat_asset("Acier_sombre", "concrete_floor_02", 0.9, couleur=(0.20, 0.21, 0.23),
                                    contraste=0.3, rug=(0.3, 0.6), metal=1.0, avec_normale=False, taille=512)
    o["or"] = W.mat_asset("Or", "concrete_floor_02", 0.4, couleur=(0.95, 0.72, 0.32), contraste=0.10,
                          rug=(0.30, 0.52), metal=1.0, avec_normale=False, taille=512)
    o["velours"] = W.mat_asset("Velours_nuit", "plastered_wall_04", 0.5, couleur=lin((34, 40, 82)), contraste=0.35,
                               rug=(0.72, 0.96), normale=0.4, taille=512)
    o["verre"] = W.mat_web("Verre_vitrine", (0.04, 0.05, 0.06), 0.02, alpha=0.12)
    o["eclat"] = W.mat_web("Eclat_verre", (0.82, 0.90, 0.94), 0.05, alpha=0.40, double=True)
    o["fissure"] = W.mat_web("Fissure", (0.92, 0.95, 0.97), 0.3, alpha=0.9, double=True)
    o["laser"] = W.mat_web("Laser_rouge", (1.0, 0.05, 0.03), 0.5, emission=(1.0, 0.04, 0.02), force=14.0)
    o["lentille_on"] = W.mat_web("Lentille_allumee", (1.0, 0.1, 0.05), 0.2, emission=(1.0, 0.08, 0.04), force=6.0)
    o["lentille_off"] = W.mat_web("Lentille_eteinte", (0.06, 0.02, 0.02), 0.15)
    o["balise"] = W.mat_web("Balise_rouge", (1.0, 0.12, 0.06), 0.25, emission=(1.0, 0.10, 0.04), force=9.0)
    o["ruban"] = W.mat_web("Ruban_scene", cartes=texture_ruban("Ruban_scene"), tuile=0.075, normale=1.0)
    o["marqueur"] = W.mat_web("Marqueur_jaune", lin((242, 196, 26)), 0.42)
    o["cuir"] = W.mat_asset("Cuir_brique", "concrete_floor_02", 0.35, couleur=lin((150, 48, 36)), contraste=0.55,
                            rug=(0.42, 0.78), normale=0.5, taille=512)
    o["pages"] = W.mat_asset("Pages_creme", "plastered_wall_04", 0.3, couleur=lin((236, 226, 200)), contraste=0.15,
                             rug=(0.6, 0.85), normale=0.2, taille=512)
    o["mars"] = W.mat_asset("Mars", "dark_rock", 0.45, couleur=lin((196, 92, 50)), contraste=0.6, rug=(0.6, 0.92),
                            normale=1.2, taille=512)
    o["ecran_rouge"] = W.mat_web("Ecran_alerte", (0.06, 0.01, 0.01), 0.2, emission=(0.35, 0.02, 0.02), force=0.6)
    o["ecran_vert"] = W.mat_web("Ecran_vert", (0.1, 0.5, 0.2), 0.2, emission=(0.2, 1.0, 0.35), force=2.0)
    o["texte_alerte"] = W.mat_web("Texte_alerte", (1.0, 0.2, 0.15), 0.4, emission=(1.0, 0.16, 0.10), force=5.0)
    o["texte_blanc"] = W.mat_web("Texte_ecran", (0.9, 0.9, 0.9), 0.4, emission=(0.95, 0.92, 0.88), force=2.0)
    o["dalle"] = W.mat_web("Dalle_froide", (0.85, 0.88, 0.92), 0.5, emission=(0.80, 0.88, 1.0), force=2.2)
    o["noir"] = W.mat_web("Plastique_noir", (0.02, 0.02, 0.022), 0.35)
    o["vitre"] = W.mat_web("Vitre_murale", (0.0, 0.0, 0.0), 0.04, alpha=0.10)
    o["bloc"] = W.mat_web("Bloc_verre_fume", (0.10, 0.14, 0.12), 0.05, alpha=0.45)
    o["bleu_ue"] = W.mat_web("Bleu_reglement", lin((22, 50, 140)), 0.45)
    ETAT["o"] = o


# ---------------------------------------------------------------- architecture

def etape_architecture():
    m, o = ETAT["m"], ETAT["o"]
    C.construire(SPEC, m)
    bpy.data.objects["Mur_fond"].data.materials[0] = m["mur_fond"]
    n = int(SPEC.profondeur // 2.2)
    for i in range(n):
        yy = -YF + (i + 0.5) * SPEC.profondeur / n
        for j, xx in enumerate((-4.6, -1.8, 1.8, 4.6)):
            K.boite(f"Rail_attache_{i}_{j}", (0.08, 0.10, 0.05), (xx * SPEC.largeur / 14, yy, H - 0.235),
                    m["metal"], col="Architecture")
    y = YF
    K.texte("Titre", "La Salle Forte", 0.48, (0, y - 0.02, 3.56), m["texte"], relief=0.03)
    K.texte("Sous_titre", "Les œuvres les plus précieuses  ·  2009 → 2045", 0.19, (0, y - 0.004, 3.22),
            m["texte"], relief=0.006)
    K.texte("Fiction", "Jusqu'en 2026 : faits réels.  Après 2026 : œuvres imaginées.", 0.15, (0, y - 0.004, 3.03),
            m["texte"], relief=0.004)
    for nom, x, an, t in (("2044", X1 - 0.75, "2044", "Lien Neuronal 1"),
                          ("2045", X2 + 0.75, "2045", "Le Premier Passeport Martien")):
        K.texte("Annee_" + nom, an, 0.52, (x, y - 0.03, 2.45), m["rouge_mur"], relief=0.03)
        K.texte("Annee_" + nom + "_titre", t, 0.15, (x, y - 0.004, 2.10), m["texte"], relief=0.004)
    grotte(m)
    # soupiraux grillages en haut du mur blinde (le gabarit veut des ouvertures au fond)
    ciel = C.texture_ciel("Soupirail", (10, 14, 26), (24, 30, 50), (10, 10, 16), (14, 16, 22), graine=9)
    C.fenetres(SPEC, m, [(-5.6, 0.9), (5.6, 0.9)], 4.3, 5.3, m["metal"], o["vitre"],
               C.mat_fond_peint("Soupirail_nuit", ciel, 0.8), meneaux=(4, 1), recul=4.0)
    portique(m, o)
    # lanternes de chantier accrochees a un cable sous la voute rocheuse
    for i, yy in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        W.tour(f"Lanterne_{i}", [(0, -0.18), (0.11, -0.16), (0.13, 0.0), (0.06, 0.06), (0.0, 0.07)], o["dalle"], 24,
               (0, yy, H - 0.75), col="Architecture")
        K.cylindre(f"Lanterne_{i}_grille", (0, yy, H - 0.93), (0, yy, H - 0.68), 0.14, m["metal"], n=8,
                   col="Architecture")
    K.cylindre("Lanterne_cable", (0, -YF, H - 0.6), (0, YF, H - 0.6), 0.01, m["metal"], n=6, col="Architecture")
    for i, yy in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        K.cylindre(f"Lanterne_{i}_suspente", (0, yy, H - 0.6), (0, yy, H - 0.68), 0.006, m["metal"], n=6,
                   col="Architecture")


PORTIQUE = (0.0, -6.2)


def portique(m, o):
    """Portique de securite a l'entree : deux colonnes, un linteau, un voyant vert (passage libre)."""
    x, y = PORTIQUE
    li, ha = 1.8, 2.4
    for s in (-1, 1):
        K.boite(f"Portique_colonne{s}", (0.22, 0.5, ha), (x + s * (li / 2 + 0.11), y, ha / 2), o["acier_sombre"], 0.02,
                col="Mobilier")
        K.boite(f"Portique_bande{s}", (0.012, 0.36, ha - 0.4), (x + s * (li / 2 + 0.006 - 0.001), y, ha / 2),
                m["lisere"], col="Mobilier")
    K.boite("Portique_linteau", (li + 0.44, 0.5, 0.22), (x, y, ha + 0.11), o["acier_sombre"], 0.02, col="Mobilier")
    K.cylindre("Portique_voyant", (x, y - 0.25, ha + 0.11), (x, y - 0.27, ha + 0.11), 0.05, o["ecran_vert"], n=20,
               col="Mobilier")
    K.texte("Portique_texte", "CONTRÔLE DE SÉCURITÉ", 0.075, (x, y - 0.255, ha + 0.03), o["texte_blanc"],
            col="Mobilier")


def grotte(m):
    """Chambre forte creusee dans la roche : murs lateraux, mur d'entree et plafond rocheux ; la roche revient a
    plat derriere les vitrines, les cartels, l'ecran et les bancs. Le mur blinde du fond garde la porte du coffre."""
    roche = W.mat_asset("Roche_grotte", "dark_rock", 1.6, couleur=W.lin((92, 88, 96)), contraste=1.0,
                        rug=(0.55, 0.95), normale=2.2)
    C.retirer_plafond()
    masques = []
    for oe in REELLES:
        s0 = oe["u"] + YF
        masques += [(s0 - 0.56, 1.1, s0 + 0.56, 2.17), (s0 + DECALAGE_CARTEL - 0.5, 1.12,
                                                         s0 + DECALAGE_CARTEL + 0.5, 2.02)]
    bancs = [(-7.3 + YF - 1.1, 0.0, -7.3 + YF + 1.1, 1.05)]
    C.paroi_rocheuse("Roche_gauche", (-XM, -YF, 0), (0, 1, 0), (0, 0, 1), SPEC.profondeur, H, (1, 0, 0), roche,
                     amp=0.42, graine=1, masques=masques + bancs)
    ecran = [(-3.2 + YF - 0.95, 1.5, -3.2 + YF + 0.95, 2.6)]
    C.paroi_rocheuse("Roche_droite", (XM, YF, 0), (0, -1, 0), (0, 0, 1), SPEC.profondeur, H, (-1, 0, 0), roche,
                     amp=0.42, graine=2, masques=[(YF - (-3.2) - 0.95, 1.5, YF - (-3.2) + 0.95, 2.6),
                                                 (YF + 7.3 - 1.1, 0.0, YF + 7.3 + 1.1, 1.05)])
    a = C.LARGEUR_ENTREE / 2
    C.paroi_rocheuse("Roche_entree", (-XM, -YF, 0), (1, 0, 0), (0, 0, 1), SPEC.largeur, H, (0, 1, 0), roche,
                     amp=0.42, graine=3, masques=[(XM - a - 0.35, 0.0, XM + a + 0.35, C.HAUTEUR_ENTREE + 0.35)],
                     trous=[(XM - a, 0.0, XM + a, C.HAUTEUR_ENTREE)])
    C.paroi_rocheuse("Roche_plafond", (-XM, -YF, H), (1, 0, 0), (0, 1, 0), SPEC.largeur, SPEC.profondeur, (0, 0, -1),
                     roche, amp=0.32, pas=0.3, graine=4, echelle=0.6)
    for k, yy in enumerate((-6.0, 0.0, 6.0)):        # lumiere douce vers la voute rocheuse (rendu Cycles)
        K.lumiere_surface(f"L_Voute_roche{k}", (0, yy, H - 1.3), (0, yy, H), 260, 4.0, (0.85, 0.9, 1.0), 3.0)
    ETAT["col_pans"] = [((-XM + 0.22, 0, H / 2), (0.45, SPEC.profondeur, H)), ((XM - 0.22, 0, H / 2), (0.45, SPEC.profondeur, H))]


def etape_porte_coffre():
    """Porte de chambre forte decorative, fermee, au centre du mur du fond."""
    o, m = ETAT["o"], ETAT["m"]
    rot = (math.pi / 2, 0, 0)            # axe de revolution vers -Y (vers le visiteur)
    base = (0, YF, CZ_PORTE)
    g = []
    g.append(revol("Coffre_bati", [(1.16, 0.0), (1.38, 0.0), (1.38, 0.05), (1.34, 0.10), (1.20, 0.10),
                                   (1.16, 0.06)], o["acier_sombre"], 96, base, rot))
    g.append(revol("Coffre_porte", [(0.0, 0.002), (1.12, 0.002), (1.12, 0.16), (1.09, 0.19), (0.98, 0.19),
                                    (0.96, 0.205), (0.70, 0.205), (0.68, 0.19), (0.62, 0.19), (0.60, 0.21),
                                    (0.0, 0.21)], o["acier"], 128, base, rot, ferme=False))
    g.append(revol("Coffre_moyeu", [(0.0, 0.205), (0.17, 0.205), (0.17, 0.29), (0.15, 0.31), (0.07, 0.31),
                                    (0.06, 0.36), (0.0, 0.36)], o["acier"], 48, base, rot, ferme=False))
    g.append(revol("Coffre_volant", cercle(0.52, 0.42, 0.032, 14), o["acier"], 96, base, rot))
    for i in range(3):
        a = math.radians(90 + 120 * i)
        c, s = math.cos(a), math.sin(a)
        p0 = Vector((0.06 * c, YF - 0.345, CZ_PORTE + 0.06 * s))
        p1 = Vector((0.50 * c, YF - 0.42, CZ_PORTE + 0.50 * s))
        g.append(K.cylindre(f"Coffre_rayon{i}", p0, p1, 0.022, o["acier"], n=16, col="Oeuvres"))
        g.append(revol(f"Coffre_poignee{i}", [(0.0, 0.0), (0.03, 0.0), (0.036, 0.10), (0.03, 0.13), (0.0, 0.13)],
                       o["acier_sombre"], 20, (0.54 * c, YF - 0.42, CZ_PORTE + 0.54 * s), rot, ferme=False))
    for i in range(18):
        a = 2 * math.pi * (i + 0.5) / 18
        g.append(K.cylindre(f"Coffre_rivet{i}", (1.04 * math.cos(a), YF - 0.186, CZ_PORTE + 1.04 * math.sin(a)),
                            (1.04 * math.cos(a), YF - 0.222, CZ_PORTE + 1.04 * math.sin(a)), 0.03, o["acier_sombre"],
                            n=16, col="Oeuvres", biseau=0.006))
    for i, dz in enumerate((-0.62, 0.62)):
        g.append(K.cylindre(f"Coffre_gond{i}", (1.30, YF - 0.20, CZ_PORTE + dz - 0.2),
                            (1.30, YF - 0.20, CZ_PORTE + dz + 0.2), 0.075, o["acier_sombre"], n=24, col="Oeuvres",
                            biseau=0.01))
        g.append(K.boite(f"Coffre_gond{i}_patte", (0.30, 0.14, 0.30), (1.24, YF - 0.13, CZ_PORTE + dz),
                         o["acier_sombre"], 0.01, col="Oeuvres"))
    # clavier d'acces a droite
    kx = 1.98
    g.append(K.boite("Clavier_plaque", (0.22, 0.03, 0.34), (kx, YF - 0.015, 1.30), m["metal"], 0.008, col="Oeuvres"))
    g.append(K.boite("Clavier_ecran", (0.15, 0.012, 0.06), (kx, YF - 0.035, 1.41), o["ecran_vert"], 0.002,
                     col="Oeuvres"))
    for r in range(4):
        for c in range(3):
            g.append(K.boite(f"Clavier_touche{r}{c}", (0.04, 0.012, 0.035),
                             (kx + (c - 1) * 0.055, YF - 0.035, 1.33 - r * 0.05), o["acier"], 0.003, col="Oeuvres"))
    # barriere laser devant la porte
    zl = (0.45, 0.85, 1.25)
    yl = YF - 0.65
    for s in (-1, 1):
        g.append(K.boite(f"Laser_porte_poteau{s}", (0.07, 0.07, 1.6), (s * 1.75, yl, 0.8), m["metal"], 0.008,
                         col="Oeuvres"))
        g.append(K.boite(f"Laser_porte_semelle{s}", (0.22, 0.22, 0.02), (s * 1.75, yl, 0.01), m["metal"], 0.004,
                         col="Oeuvres"))
        for z in zl + (0.25, 1.45):
            g.append(K.cylindre(f"Laser_porte_lentille{s}_{z}", (s * 1.715, yl, z), (s * 1.705, yl, z), 0.012,
                                o["lentille_on"], n=12, col="Oeuvres"))
    for i, z in enumerate(zl):
        g.append(K.cylindre(f"Laser_porte_faisceau{i}", (-1.712, yl, z), (1.712, yl, z), 0.003, o["laser"], n=6,
                            col="Oeuvres"))
    g.append(K.cylindre("Laser_porte_diag0", (-1.712, yl - 0.012, 0.25), (1.712, yl - 0.012, 1.45), 0.003,
                        o["laser"], n=6, col="Oeuvres"))
    g.append(K.cylindre("Laser_porte_diag1", (-1.712, yl + 0.012, 1.45), (1.712, yl + 0.012, 0.25), 0.003,
                        o["laser"], n=6, col="Oeuvres"))
    # cameras de surveillance dans les angles hauts du mur du fond
    for s in (-1, 1):
        x = s * 5.55
        g.append(K.boite(f"Camera_surv{s}_platine", (0.16, 0.02, 0.16), (x, YF - 0.01, 3.45), m["metal"], 0.004,
                         col="Oeuvres"))
        g.append(K.cylindre(f"Camera_surv{s}_bras", (x, YF - 0.02, 3.45), (x, YF - 0.25, 3.45), 0.02, m["metal"],
                            n=12, col="Oeuvres"))
        cible = Vector((0, 0, 1.2))
        bout = Vector((x, YF - 0.25, 3.45))
        d = (cible - bout).normalized()
        p = bout + d * 0.14
        q = d.to_track_quat("Y", "Z")
        corps = K.boite(f"Camera_surv{s}_corps", (0.13, 0.30, 0.12), (0, 0, 0), o["noir"], 0.012, col="Oeuvres")
        corps.matrix_world = Matrix.Translation(p) @ q.to_matrix().to_4x4()
        lent = K.cylindre(f"Camera_surv{s}_objectif", p + d * 0.149, p + d * 0.17, 0.035, o["lentille_off"], n=16,
                          col="Oeuvres")
        g += [corps, lent]
    ETAT["porte"] = g


def _premier_bloc(nom, m, o):
    """Trois blocs de verre fume enchaines ; le premier repose sur une piece d'or."""
    objs = []
    xs = (-0.30, 0.0, 0.30)
    for i, x in enumerate(xs):
        z = 0.13 + 0.06 * i
        objs.append(K.boite(f"{nom}_bloc{i}", (0.18, 0.18, 0.18), (x, -0.02, z + 0.09), o["bloc"], 0.012,
                            col="Oeuvres"))
        objs.append(K.boite(f"{nom}_coeur{i}", (0.10, 0.10, 0.10), (x, -0.02, z + 0.09), o["ecran_vert"], 0.01,
                            col="Oeuvres"))
        objs.append(K.cylindre(f"{nom}_pied{i}", (x, -0.02, 0.0), (x, -0.02, z), 0.012, m["inox"], n=10,
                               col="Oeuvres"))
        if i:
            xa = xs[i - 1] + 0.09
            za = 0.13 + 0.06 * (i - 1) + 0.09
            for k, t in enumerate((0.25, 0.5, 0.75)):
                cx, cz = xa + (x - 0.09 - xa) * t, za + (z + 0.09 - za) * t
                pts = [(cx + 0.03 * math.cos(2 * math.pi * j / 14), -0.02 + (0.012 if k % 2 else 0),
                        cz + 0.018 * math.sin(2 * math.pi * j / 14)) for j in range(14)]
                objs.append(K.tube(f"{nom}_maillon{i}_{k}", pts, 0.005, o["or"], col="Oeuvres", cyclique=True))
    objs.append(K.cylindre(nom + "_piece", (-0.30, -0.13, 0.0), (-0.30, -0.13, 0.014), 0.06, o["or"], n=32,
                           col="Oeuvres"))
    return objs


def _rgpd(nom, m, o):
    """Le reglement, livret bleu debout ; devant, un cadenas d'or ferme sur un dossier de donnees."""
    objs = []
    objs.append(K.boite(nom + "_livret", (0.30, 0.03, 0.42), (-0.12, 0.04, 0.21), o["bleu_ue"], 0.006,
                        rot=(math.radians(-8), 0, 0), col="Oeuvres"))
    for k in range(12):
        a = 2 * math.pi * k / 12
        objs.append(K.cylindre(f"{nom}_etoile{k}", (-0.12 + 0.07 * math.cos(a), 0.019, 0.27 + 0.07 * math.sin(a)),
                               (-0.12 + 0.07 * math.cos(a), 0.012, 0.27 + 0.07 * math.sin(a)), 0.009, o["or"], n=5,
                               col="Oeuvres"))
    ob = K.texte(nom + "_titre", "RGPD", 0.045, (-0.12, 0.004, 0.13), o["or"],
                 rot=(math.pi / 2 - math.radians(8), 0, 0), relief=0.002)
    objs.append(ob)
    objs.append(K.boite(nom + "_dossier", (0.24, 0.17, 0.03), (0.20, -0.06, 0.015), o["pages"], 0.004,
                        col="Oeuvres"))
    objs.append(K.boite(nom + "_corps", (0.11, 0.05, 0.09), (0.20, -0.06, 0.075), o["or"], 0.01, col="Oeuvres"))
    arc = [(0.20 + 0.035 * math.cos(math.pi * k / 12), -0.06, 0.12 + 0.05 * math.sin(math.pi * k / 12))
           for k in range(13)]
    objs.append(K.tube(nom + "_anse", arc, 0.009, m["inox"], col="Oeuvres"))
    objs.append(K.cylindre(nom + "_serrure", (0.20, -0.0855, 0.08), (0.20, -0.088, 0.08), 0.012, o["noir"], n=12,
                           col="Oeuvres"))
    return objs


CONSTRUIRE_REELLE = {"premier_bloc": _premier_bloc, "rgpd": _rgpd}


def etape_reelles():
    """Mur gauche : deux vitrines murales (faits reels 2009 et 2018), chacune avec son cartel « FAIT REEL »."""
    m, o = ETAT["m"], ETAT["o"]
    for oe in REELLES:
        c = oe["court"]
        objs, inter, col = C.vitrine_murale("Vitrine_" + c, SPEC, oe["mur"], oe["u"], m, o["vitre"], m["cartel"],
                                            m["lisere"])
        objs += C.dans(CONSTRUIRE_REELLE[c]("Reel_" + c, m, o), inter)
        ETAT["groupe_" + c] = objs
        oe["vitrine_col"] = col
        oe["pos"] = tuple(inter.translation[:2])
        _, pos = C.cartel_mural("Cartel_" + c, SPEC, oe["mur"], oe["u"] + DECALAGE_CARTEL, str(oe["annee"]),
                                oe["titre"], oe["cartel"], m)
        oe["cartel_pos"] = tuple(pos[:2])


def etape_moniteur():
    """Ecran d'alerte du mur droit."""
    o, m = ETAT["o"], ETAT["m"]
    y, z = -3.2, 2.05
    rot = (math.pi / 2, 0, -math.pi / 2)
    K.boite("Moniteur_cadre", (0.06, 1.6, 0.92), (XM - 0.03, y, z), m["metal"], 0.012)
    K.boite("Moniteur_ecran", (0.012, 1.48, 0.80), (XM - 0.066, y, z), o["ecran_rouge"])
    xt = XM - 0.0765
    K.texte("Moniteur_alerte", "ALERTE", 0.24, (xt, y, z + 0.18), o["texte_alerte"], rot=rot)
    K.texte("Moniteur_l1", "Vitrine 2044 forcée", 0.085, (xt, y, z - 0.06), o["texte_blanc"], rot=rot)
    K.texte("Moniteur_l2", "Lien Neuronal 1 : introuvable", 0.085, (xt, y, z - 0.20), o["texte_blanc"], rot=rot)
    K.cylindre("Moniteur_voyant", (XM - 0.072, y - 0.62, z + 0.30), (XM - 0.080, y - 0.62, z + 0.30), 0.025,
               o["balise"], n=16)


# ---------------------------------------------------------------- vitrines

def _vitrine(nom, x, brisee):
    """Plateau, cadre d'acier, verres (face avant brisee si demande). Retourne les objets."""
    o, m = ETAT["o"], ETAT["m"]
    g = []
    g.append(K.boite(nom + "_plateau", (VW - 0.04, VD - 0.04, 0.04), (x, YO, ZS + 0.02), m["panneau"], 0.004,
                     col="Oeuvres"))
    e = 0.03
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.append(K.boite(f"{nom}_cadre_v{sx}{sy}", (e, e, VH), (x + sx * (VW - e) / 2, YO + sy * (VD - e) / 2,
                                                                    ZS + VH / 2), m["inox"], 0.004, col="Oeuvres"))
    for zz in (ZS + e / 2, ZS + VH - e / 2):
        for sy in (-1, 1):
            g.append(K.boite(f"{nom}_cadre_x{sy}_{zz:.2f}", (VW - 2 * e, e, e), (x, YO + sy * (VD - e) / 2, zz),
                             m["inox"], 0.004, col="Oeuvres"))
        for sx in (-1, 1):
            g.append(K.boite(f"{nom}_cadre_y{sx}_{zz:.2f}", (e, VD - 2 * e, e), (x + sx * (VW - e) / 2, YO, zz),
                             m["inox"], 0.004, col="Oeuvres"))
    t = 0.008
    hv = VH - 2 * e + 0.01
    zc = ZS + VH / 2
    panes = [(nom + "_verre_fond", (VW - 2 * e + 0.01, t, hv), (x, YO + (VD - e) / 2, zc)),
             (nom + "_verre_g", (t, VD - 2 * e + 0.01, hv), (x - (VW - e) / 2, YO, zc)),
             (nom + "_verre_d", (t, VD - 2 * e + 0.01, hv), (x + (VW - e) / 2, YO, zc)),
             (nom + "_verre_haut", (VW - 2 * e + 0.01, VD - 2 * e + 0.01, t), (x, YO, ZS + VH - e / 2))]
    if not brisee:
        panes.append((nom + "_verre_avant", (VW - 2 * e + 0.01, t, hv), (x, YO - (VD - e) / 2, zc)))
    for n_, taille, pos in panes:
        v = K.boite(n_, taille, pos, o["verre"], col="Oeuvres")
        v.visible_shadow = False
        g.append(v)
    if brisee:
        g += _vitre_brisee(nom + "_verre_avant", x, VW - 2 * e + 0.01, hv, YO - (VD - e) / 2, zc)
    return g


def _vitre_brisee(nom, x, w, h, y, zc):
    """Vitre avant percee d'un trou a bords en dents de scie, fissures rayonnantes."""
    o = ETAT["o"]
    rnd = random.Random(5)
    bm = bmesh.new()
    ext = [bm.verts.new((u, 0, v)) for u, v in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    u0, v0, R = -0.02, -0.10, 0.25
    trou = []
    for i in range(26):
        a = 2 * math.pi * i / 26 + rnd.uniform(-0.05, 0.05)
        r = R * (rnd.uniform(1.0, 1.28) if i % 2 == 0 else rnd.uniform(0.62, 0.82))
        trou.append((u0 + r * math.cos(a), v0 + r * math.sin(a)))
    vt = [bm.verts.new((u, 0, v)) for u, v in trou]
    aretes = [bm.edges.new((ext[i], ext[(i + 1) % 4])) for i in range(4)]
    aretes += [bm.edges.new((vt[i], vt[(i + 1) % len(vt)])) for i in range(len(vt))]
    bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=aretes, normal=(0, -1, 0))

    def dedans(px, pz):
        c = False
        for i in range(len(trou)):
            (ax, az), (bx, bz) = trou[i], trou[i - 1]
            if (az > pz) != (bz > pz) and px < (bx - ax) * (pz - az) / (bz - az) + ax:
                c = not c
        return c
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if dedans(f.calc_center_median().x, f.calc_center_median().z)],
                     context="FACES")
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.008)
    ys = [v.co.y for v in bm.verts]
    dy = -(min(ys) + max(ys)) / 2
    for v in bm.verts:
        v.co.y += dy
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = W._finir_mesh(bm, nom, o["verre"], "Oeuvres", 30)
    ob.location = (x, y, zc)
    ob.visible_shadow = False
    out = [ob]
    # arete du trou soulignee (verre casse vu de face) ; 1,5 mm devant la vitre
    out.append(K.tube(nom + "_bord_trou", [(x + u, y - 0.0058, zc + v) for u, v in trou], 0.0016, o["fissure"],
                      col="Oeuvres", cyclique=True))
    for k, (u, v) in enumerate(trou):
        if k % 2:
            continue
        a = math.atan2(v - v0, u - u0)
        p = Vector((u, v))
        pts = [p]
        for j in range(rnd.randint(3, 5)):
            a += rnd.uniform(-0.35, 0.35)
            q = pts[-1] + Vector((math.cos(a), math.sin(a))) * rnd.uniform(0.05, 0.11)
            if abs(q.x) > w / 2 - 0.02 or abs(q.y) > h / 2 - 0.02:
                break
            pts.append(q)
        if len(pts) < 2:
            continue
        p3 = [(x + q.x, y - 0.0058, zc + q.y) for q in pts]
        out.append(W.tube_variable(f"{nom}_fissure{k}", p3, [0.0016] + [0.0012] * (len(p3) - 2) + [0.0003],
                                   o["fissure"], resolution=0, res_u=2))
    return out


def _lasers(nom, x, actifs):
    """Quatre poteaux d'alarme aux angles du socle ; faisceaux rouges s'ils sont actifs."""
    o, m = ETAT["o"], ETAT["m"]
    g = []
    hx, hy = SOCLE[0] / 2 - 0.10, SOCLE[1] / 2 - 0.10
    hp = 1.0
    coins = [(sx, sy) for sx in (-1, 1) for sy in (-1, 1)]
    for sx, sy in coins:
        cx, cy = x + sx * hx, YO + sy * hy
        g.append(K.boite(f"{nom}_poteau{sx}{sy}", (0.045, 0.045, hp), (cx, cy, ZS + hp / 2), m["metal"], 0.006,
                         col="Oeuvres"))
        g.append(K.boite(f"{nom}_tete{sx}{sy}", (0.06, 0.06, 0.05), (cx, cy, ZS + hp + 0.025), m["metal"], 0.008,
                         col="Oeuvres"))
        for z in (0.15, 0.30, 0.50, 0.70, 0.85):
            for d in ((-sx, 0), (0, -sy)):
                p = Vector((cx + d[0] * 0.0225, cy + d[1] * 0.0225, ZS + z))
                g.append(K.cylindre(f"{nom}_lentille{sx}{sy}_{z}_{d[0]}{d[1]}", p, p + Vector((d[0], d[1], 0)) * 0.006,
                                    0.009, o["lentille_on"] if actifs else o["lentille_off"], n=10, col="Oeuvres"))
    if actifs:
        a = 0.0225 - 0.002
        av, ar = YO - hy, YO + hy
        traits = [((x - hx + a, av, 0.15), (x + hx - a, av, 0.15), 0), ((x - hx + a, av, 0.85), (x + hx - a, av, 0.85), 0),
                  ((x - hx + a, ar, 0.50), (x + hx - a, ar, 0.50), 0)]
        for sx in (-1, 1):
            # croix sur les cotes : les deux faisceaux sont decales de 8 mm pour ne pas se couper
            traits.append(((x + sx * hx - 0.004, av + a, 0.15), (x + sx * hx - 0.004, ar - a, 0.85), 1))
            traits.append(((x + sx * hx + 0.004, av + a, 0.85), (x + sx * hx + 0.004, ar - a, 0.15), 1))
        for i, (p, q, _) in enumerate(traits):
            g.append(K.cylindre(f"{nom}_faisceau{i}", (p[0], p[1], ZS + p[2]), (q[0], q[1], ZS + q[2]),
                                0.0025, o["laser"], n=6, col="Oeuvres"))
    return g


# ---------------------------------------------------------------- oeuvre 1 : Lien Neuronal 1 (vole)

def _coussin_empreinte(nom, cx, cy, z0):
    """Coussin de velours bombe ; l'empreinte du disque et de ses filaments reste creusee."""
    o = ETAT["o"]
    lx, ly, hc, hb = 0.80, 0.54, 0.07, 0.02
    pas = 0.005
    nx, ny = int(lx / pas), int(ly / pas)
    disque = Vector((0.0, 0.07))
    rd = 0.125
    fils = []
    for k, a in enumerate((-125, -105, -90, -75, -55)):
        a = math.radians(a)
        p = disque + Vector((math.cos(a), math.sin(a))) * (rd - 0.01)
        pts = [p]
        for j in range(3):
            a += (0.25 if k % 2 else -0.25) * (1 if j != 1 else -1)
            pts.append(pts[-1] + Vector((math.cos(a), math.sin(a))) * 0.07)
        fils.append(pts)

    def creux(px, py):
        p = Vector((px, py))
        d = 0.016 * (1 - smooth(rd - 0.014, rd + 0.004, (p - disque).length))
        d = max(d, 0.008 * (1 - smooth(0.055, 0.085, (p - disque).length)) + 0.016 * (
            1 - smooth(rd - 0.014, rd + 0.004, (p - disque).length)) * 0)
        for pts in fils:
            dm = min(dist_seg(p, a, b) for a, b in zip(pts, pts[1:]))
            d = max(d, 0.008 * (1 - smooth(0.004, 0.011, dm)))
        return d

    bm = bmesh.new()
    grille = []
    for j in range(ny + 1):
        ligne = []
        for i in range(nx + 1):
            px, py = -lx / 2 + i * pas, -ly / 2 + j * pas
            bx = (1 - min(1.0, abs(px) / (lx / 2)) ** 6) ** 0.35
            by = (1 - min(1.0, abs(py) / (ly / 2)) ** 6) ** 0.35
            z = hb + (hc - hb) * bx * by - creux(px, py)
            ligne.append(bm.verts.new((px, py, z)))
        grille.append(ligne)
    for j in range(ny):
        for i in range(nx):
            bm.faces.new((grille[j][i], grille[j][i + 1], grille[j + 1][i + 1], grille[j + 1][i]))
    bord = ([grille[0][i] for i in range(nx + 1)] + [grille[j][nx] for j in range(1, ny + 1)]
            + [grille[ny][i] for i in range(nx - 1, -1, -1)] + [grille[j][0] for j in range(ny - 1, 0, -1)])
    bas = [bm.verts.new((v.co.x, v.co.y, 0.0)) for v in bord]
    for i in range(len(bord)):
        bm.faces.new((bord[i], bas[i], bas[(i + 1) % len(bas)], bord[(i + 1) % len(bord)]))
    bm.faces.new(bas[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co.x, lp.vert.co.y + lp.vert.co.z)
    ob = W._finir_mesh(bm, nom, o["velours"], "Oeuvres", 70)
    ob.location = (cx, cy, z0)
    return ob


def etape_lien():
    m, o = ETAT["m"], ETAT["o"]
    g = ETAT["groupe1"]
    rnd = random.Random(9)
    K.socle("Socle_lien", SOCLE, (X1, YO, 0), m)
    g += [ob for ob in bpy.data.objects if ob.name.startswith("Socle_lien")]
    g += _vitrine("Vitrine_lien", X1, brisee=True)
    g += _lasers("Laser_lien", X1, actifs=False)
    cx, cy = X1, YO - 0.08
    g.append(_coussin_empreinte("Coussin_empreinte", cx, cy, ZB))
    # reconstitution gravee : l'objet tel qu'il etait expose
    py = YO + 0.34
    g.append(K.boite("Reconst_socle", (0.36, 0.09, 0.035), (cx, py, ZB + 0.0175), m["metal"], 0.006, col="Oeuvres"))
    hp = 0.36
    zp = ZB + 0.035 - 0.012 + hp / 2
    g.append(K.boite("Reconst_plaque", (0.56, 0.016, hp), (cx, py, zp), o["noir"], 0.004, col="Oeuvres"))
    yv = py - 0.008 - 0.0045 - 0.003
    zd = zp + 0.03
    rot = (math.pi / 2, 0, 0)
    g.append(revol("Reconst_anneau", cercle(0.075, 0.0, 0.003, 8), o["or"], 48, (cx, yv, zd), rot))
    g.append(revol("Reconst_centre", cercle(0.035, 0.0, 0.003, 8), o["or"], 32, (cx, yv, zd), rot))
    for k, a in enumerate((-125, -105, -90, -75, -55)):
        a = math.radians(a)
        p = Vector((math.cos(a), math.sin(a))) * 0.078
        pts = [p]
        for j in range(2):
            a += (0.25 if k % 2 else -0.25) * (1 if j else -1)
            pts.append(pts[-1] + Vector((math.cos(a), math.sin(a))) * 0.045)
        g.append(W.tube_variable(f"Reconst_fil{k}", [(cx + q.x, yv, zd + q.y) for q in pts], [0.0025] * 3, o["or"],
                                 resolution=1, res_u=4))
    t = K.texte("Reconst_texte", "AVANT LE VOL", 0.038, (cx, py - 0.008 - 0.0065, zp + hp / 2 - 0.05), o["or"],
                col="Oeuvres")
    t.data.extrude = 0.002
    g.append(t)
    # eclats de verre : dans la vitrine et sur le rebord du socle
    bm = bmesh.new()
    pts = [(0.0, 0.0), (1.0, 0.15), (0.35, 0.8)]
    b0 = [bm.verts.new((px, py_, 0.0)) for px, py_ in pts]
    b1 = [bm.verts.new((px, py_, 0.12)) for px, py_ in pts]
    bm.faces.new(b0[::-1])
    bm.faces.new(b1)
    for i in range(3):
        bm.faces.new((b0[i], b0[(i + 1) % 3], b1[(i + 1) % 3], b1[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = W.maillage_partage("Eclat_verre", bm, o["eclat"])
    marques = ((X1 - 0.62, YO - 0.64, 0.15), (X1 + 0.10, YO - 0.64, -0.1), (X1 + 0.62, YO - 0.64, 0.2))
    poses = [(mx, my, 0.075) for mx, my, _ in marques]
    # (x, y min, y max des centres avant marge, z) : devant le coussin, puis rebord du socle
    zones = [((cx - 0.55, cx + 0.55), (YO - 0.48, cy - 0.27), ZB, 12),
             ((cx - 0.75, cx + 0.75), (YO - 0.75 + 0.02, YO - 0.50), ZS, 14)]
    k = 0
    for (xa, xb), (ya, yb), z, nb in zones:
        n = essais = 0
        while n < nb and essais < 1500:
            essais += 1
            s = rnd.uniform(0.028, 0.05)
            px, py_ = rnd.uniform(xa, xb), rnd.uniform(ya + s * 1.1, yb - s * 1.1)
            if any(math.hypot(px - a, py_ - b) < s * 1.05 + c for a, b, c in poses):
                continue
            poses.append((px, py_, s * 1.05))
            ob = W.instance(f"Eclat_{k}", me, (px, py_, z + 0.0002), (0, 0, rnd.uniform(0, 6.3)), (s, s, 0.035))
            ob.visible_shadow = False
            g.append(ob)
            n += 1
            k += 1
    # marqueurs de scene numerotes
    for i, (mx, my, a) in enumerate(marques):
        g += _marqueur(f"Marqueur{i + 1}", str(i + 1), mx, my, ZS, a)
    # ruban de scene de vol en croix sur la face brisee
    yr = YO - VD / 2 - 0.0013
    for i, (p, q) in enumerate((((X1 - 0.73, ZS + 0.42), (X1 + 0.73, ZS + 0.93)),
                                ((X1 - 0.73, ZS + 0.93), (X1 + 0.73, ZS + 0.42)))):
        d = Vector((q[0] - p[0], 0, q[1] - p[1]))
        r = K.boite(f"Ruban{i}", (d.length, 0.0015, 0.075), ((p[0] + q[0]) / 2, yr - 0.0025 * i, (p[1] + q[1]) / 2),
                    o["ruban"], col="Oeuvres")
        r.rotation_euler = (0, -math.atan2(d.z, d.x), 0)
        g.append(r)
    # balise d'alarme allumee sur le coin arriere gauche de la vitrine
    bx, by_ = X1 - (VW - 0.03) / 2, YO + (VD - 0.03) / 2
    g.append(K.cylindre("Balise_pied", (bx, by_, ZS + VH), (bx, by_, ZS + VH + 0.04), 0.055, m["metal"], n=24,
                        col="Oeuvres", biseau=0.004))
    dome = revol("Balise_dome", [(0.0, 0.0), (0.045, 0.0), (0.045, 0.05), (0.03, 0.08), (0.0, 0.088)], o["balise"],
                 32, (bx, by_, ZS + VH + 0.04), ferme=False)
    dome.visible_shadow = False
    g.append(dome)
    ETAT["balise"] = Vector((bx, by_, ZS + VH + 0.09))
    ETAT["cible_lien"] = Vector((cx, cy + 0.07, ZB + 0.05))


def _marqueur(nom, num, x, y, z, a):
    o, m = ETAT["o"], ETAT["m"]
    w, d, h = 0.10, 0.08, 0.085
    bm = bmesh.new()
    sec = [(-d / 2, 0.0), (d / 2, 0.0), (0.0, h)]
    av = [bm.verts.new((-w / 2, yy, zz)) for yy, zz in sec]
    ar = [bm.verts.new((w / 2, yy, zz)) for yy, zz in sec]
    bm.faces.new(av[::-1])
    bm.faces.new(ar)
    for i in range(3):
        bm.faces.new((av[i], av[(i + 1) % 3], ar[(i + 1) % 3], ar[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for v in bm.verts:
        v.co.z = max(v.co.z, 0.0)
    ob = W._finir_mesh(bm, nom, o["marqueur"], "Oeuvres", 30)
    M = Matrix.Translation((x, y, z + 0.0003)) @ Matrix.Rotation(a, 4, "Z")
    ob.matrix_world = M
    phi = math.atan2(h, d / 2)
    nrm = Vector((0, -math.sin(phi), math.cos(phi)))
    t = K.texte(nom + "_num", num, 0.05, (0, 0, 0), m["encre"], col="Oeuvres")
    t.data.extrude = 0.0015
    t.matrix_world = M @ Matrix.Translation(Vector((0, -d / 4, h / 2)) + nrm * 0.0045) @ Matrix.Rotation(phi, 4, "X")
    return [ob, t]


# ---------------------------------------------------------------- oeuvre 2 : Premier Passeport Martien

def etape_passeport():
    m, o = ETAT["m"], ETAT["o"]
    g = ETAT["groupe2"]
    K.socle("Socle_passeport", SOCLE, (X2, YO, 0), m)
    g += [ob for ob in bpy.data.objects if ob.name.startswith("Socle_passeport")]
    g += _vitrine("Vitrine_passeport", X2, brisee=False)
    g += _lasers("Laser_passeport", X2, actifs=True)
    # pupitre incline : semelle + dossier
    cx, cy = X2 - 0.12, YO + 0.05
    inc = math.radians(12)
    R = Matrix.Rotation(-inc, 4, "X")            # haut penche vers +Y
    g.append(K.boite("Pupitre_semelle", (0.62, 0.36, 0.03), (cx, cy + 0.04, ZB + 0.015), m["metal"], 0.006,
                     col="Oeuvres"))
    zs = ZB + 0.03

    def incliner(ob, centre_local, taille):
        ob.matrix_world = Matrix.Translation(centre_local) @ R
        bpy.context.view_layer.update()
        zmin = min((ob.matrix_world @ Vector(c)).z for c in ob.bound_box)
        ob.matrix_world = Matrix.Translation((0, 0, zs - zmin)) @ ob.matrix_world
        return ob

    dossier = incliner(K.boite("Pupitre_dossier", (0.56, 0.025, 0.66), (0, 0, 0), m["metal"], 0.006,
                               col="Oeuvres"), Vector((cx, cy + 0.10, 0)), None)
    dossier.matrix_world = Matrix.Translation((0, 0, -0.004)) @ dossier.matrix_world
    g.append(dossier)
    # livret ferme, debout contre le dossier, pose sur la semelle
    ep = 0.045
    nrm = R.to_3x3() @ Vector((0, -1, 0))
    c_dos = dossier.matrix_world.translation
    centre = c_dos + nrm * (0.0125 + ep / 2 + 0.0006)
    liv = K.boite("Passeport_couverture", (0.50, ep, 0.70), (0, 0, 0), o["cuir"], 0.012, col="Oeuvres")
    liv.matrix_world = Matrix.Translation(centre) @ R
    bpy.context.view_layer.update()
    zmin = min((liv.matrix_world @ Vector(c)).z for c in liv.bound_box)
    liv.matrix_world = Matrix.Translation((0, 0, zs + 0.0006 - zmin)) @ liv.matrix_world
    g.append(liv)
    bpy.context.view_layer.update()
    B = liv.matrix_world.copy()          # repere du livret : face avant en -Y local
    tranche = K.boite("Passeport_pages", (0.012, ep - 0.012, 0.66), (0, 0, 0), o["pages"], 0.002, col="Oeuvres")
    tranche.matrix_world = B @ Matrix.Translation((0.25 - 0.004, 0, 0))
    g.append(tranche)
    yf = -ep / 2
    # decor dore en relief, detache de 4,5 mm de la couverture
    def sur(ob, u, v, dz=0.0045):
        ob.matrix_world = B @ Matrix.Translation((u, yf - dz, v)) @ Matrix.Rotation(math.pi / 2, 4, "X")
        return ob
    for nom, txt, taille, v in (("Passeport_titre", "PASSEPORT", 0.058, 0.25),
                                ("Passeport_sous_titre", "PREMIÈRE BASE MARTIENNE", 0.033, 0.185),
                                ("Passeport_humanite", "CITOYENNE DE L'HUMANITÉ", 0.033, -0.205),
                                ("Passeport_numero", "N° 000001", 0.042, -0.27)):
        t = K.texte(nom, txt, taille, (0, 0, 0), o["or"], col="Oeuvres")
        t.data.extrude = 0.0015
        g.append(sur(t, 0, v, 0.0045 + 0.0015))
    anneau = revol("Passeport_anneau", [(0.115, 0.0), (0.135, 0.0), (0.135, 0.003), (0.115, 0.003)], o["or"], 64)
    g.append(sur(anneau, 0, 0.0, -0.0005))
    orbite = revol("Passeport_orbite", [(0.165, 0.0), (0.172, 0.0), (0.172, 0.002), (0.165, 0.002)], o["or"], 64)
    g.append(sur(orbite, 0, 0.0, -0.0005))
    disque = revol("Passeport_mars", [(0.0, 0.0), (0.095, 0.0), (0.095, 0.006), (0.07, 0.014), (0.0, 0.018)],
                   o["mars"], 48, ferme=False)
    disque_m = B @ Matrix.Translation((0, yf - 0.0045 - 0.018, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X")
    disque.matrix_world = B @ Matrix.Translation((0, yf + 0.0005, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    del disque_m
    g.append(disque)
    lune = K.cylindre("Passeport_lune", (0, 0, 0), (0, 0, 0.003), 0.016, o["or"], n=20, col="Oeuvres")
    lune.rotation_mode = "XYZ"
    sur(lune, 0.169 * math.cos(0.7), 0.169 * math.sin(0.7), 0.0025)
    g.append(lune)
    # globe de Mars sur son anneau, devant a droite
    gx, gy = X2 + 0.48, YO - 0.24
    g.append(K.cylindre("Globe_pied", (gx, gy, ZB), (gx, gy, ZB + 0.02), 0.085, m["metal"], n=32, col="Oeuvres",
                        biseau=0.004))
    g.append(K.cylindre("Globe_tige", (gx, gy, ZB + 0.02), (gx, gy, ZB + 0.07), 0.012, o["or"], n=12, col="Oeuvres"))
    rg = 0.065
    g.append(revol("Globe_anneau", cercle(rg, 0.0, 0.006, 10), o["or"], 48, (gx, gy, ZB + 0.076)))
    rs = 0.13
    zc = ZB + 0.076 + math.sqrt(rs * rs - (rg - 0.004) ** 2)
    prof = [(rs * math.sin(math.pi * i / 24), -rs * math.cos(math.pi * i / 24)) for i in range(25)]
    prof[0], prof[-1] = (0.0, -rs), (0.0, rs)
    g.append(revol("Globe_mars", prof, o["mars"], 64, (gx, gy, zc), (0.3, 0.2, 0.5), ferme=False, angle_vif=None))
    ETAT["cible_passeport"] = Vector((cx, cy, ZB + 0.38))


# ---------------------------------------------------------------- mobilier

def etape_mobilier():
    m = ETAT["m"]
    YC = YO - SOCLE[1] / 2 - 0.50
    for i, (oe, x) in enumerate(((OEUVRES[0], X1), (OEUVRES[1], X2))):
        nom = "Cartel_" + oe["id"].replace("oeuvre_", "")
        W.cartel(nom, (x, YC, 0), 0.0, str(oe["annee"]), oe["titre"], C.insecable(oe["cartel"]), m, largeur=1.5, haut=1.0,
                 inclinaison=math.radians(35), h_centre=0.56, taille_corps=0.060, car=42, mention="ŒUVRE IMAGINÉE")
        ETAT[f"cartel{i}"] = (x, YC, 0.0)
    K.banc("Banc_gauche", (-XM + 0.55, -7.3, 0), math.radians(90), m)
    K.banc("Banc_droit", (XM - 0.55, -7.3, 0), math.radians(-90), m)


# ---------------------------------------------------------------- groupes, collisions, depart

def etape_web():
    W.grouper("oeuvre_lien_neuronal_1", (X1, YO, 0), ETAT["groupe1"])
    W.grouper("oeuvre_premier_passeport_martien", (X2, YO, 0), ETAT["groupe2"])
    for oe in REELLES:
        x, y = oe["pos"]
        W.grouper(oe["id"], (x, y, 0), ETAT["groupe_" + oe["court"]])
        objs = [ob for ob in bpy.data.objects if ob.name.startswith("Cartel_" + oe["court"])]
        W.grouper("cartel_" + oe["court"], (*oe["cartel_pos"], 0), objs)
    for i, oe in enumerate(OEUVRES):
        nom = "Cartel_" + oe["id"].replace("oeuvre_", "")
        objs = [ob for ob in bpy.data.objects if ob.name.startswith(nom)]
        x, y, a = ETAT[f"cartel{i}"]
        W.grouper("cartel_" + oe["id"].replace("oeuvre_", ""), (x, y, 0), objs)
    d = bpy.data.objects.new("depart_visiteur", None)
    d.empty_display_type = "SINGLE_ARROW"
    d.empty_display_size = 0.6
    d.location = C.DEPART
    d["hauteur_yeux"] = 1.6
    K.lier(d, "Web")
    C.collisions_murs()
    for oe in REELLES:
        centre, taille = oe["vitrine_col"]
        W.collision("col_vitrine_" + oe["court"], centre, taille)
    W.collision("col_socle_lien", (X1, YO, 0.9), (SOCLE[0], SOCLE[1], 1.8))
    W.collision("col_socle_passeport", (X2, YO, 0.9), (SOCLE[0], SOCLE[1], 1.8))
    for i in range(2):
        x, y, a = ETAT[f"cartel{i}"]
        W.collision(f"col_cartel_{i + 1}", (x, y + 0.05, 0.44), (1.56, 0.86, 0.88))
    for nom, x in (("gauche", -XM + 0.55), ("droit", XM - 0.55)):
        W.collision("col_banc_" + nom, (x, -7.3, 0.45), (0.65, 1.85, 0.9))
    for i, (centre, taille) in enumerate(ETAT["col_pans"]):
        W.collision(f"col_pan_{i}", centre, taille)
    for s in (-1, 1):
        W.collision(f"col_portique_{'g' if s < 0 else 'd'}", (PORTIQUE[0] + s * 1.01, PORTIQUE[1], 1.2), (0.22, 0.5, 2.4))
    W.collision("col_porte_coffre", (0, YF - 0.25, CZ_PORTE), (2.8, 0.5, 2.8))
    for s in (-1, 1):
        W.collision(f"col_laser_porte_{'g' if s < 0 else 'd'}", (s * 1.75, YF - 0.65, 0.8), (0.25, 0.25, 1.6))
    W.collision("col_sol", (0, 0, -0.05), (SPEC.largeur, SPEC.profondeur, 0.1))


# ---------------------------------------------------------------- lumieres et cameras

def etape_lumieres():
    m = ETAT["m"]
    froid, neutre, chaud = (0.86, 0.92, 1.0), (1.0, 0.95, 0.88), (1.0, 0.84, 0.66)

    def spot(nom, pos, cible, w, angle, coul=neutre, flou=0.6, rayon=0.06):
        return K.projecteur("L_" + nom, pos, cible, w, angle, coul, flou, rayon, m, H)

    c1, c2 = ETAT["cible_lien"], ETAT["cible_passeport"]
    spot("Cle_lien", (X1 + 1.0, YO - 3.2, H - 0.40), tuple(c1), 520, 26, neutre, 0.5)
    spot("Cle_passeport", (X2 - 1.0, YO - 3.2, H - 0.40), tuple(c2), 480, 26, neutre, 0.5)
    spot("Contre_lien", (X1 - 0.8, YO + 2.6, H - 0.40), (X1, YO, ZS + 0.4), 160, 36, froid, 0.7)
    spot("Contre_passeport", (X2 + 0.8, YO + 2.6, H - 0.40), (X2, YO, ZS + 0.4), 160, 36, froid, 0.7)
    for i in range(2):
        x, y, ang = ETAT[f"cartel{i}"]
        spot(f"Cartel_{i + 1}", (x, y - 1.6, H - 0.40), (x, y, 0.58), 150, 26, neutre, 0.7)
    spot("Coffre", (0, YF - 2.6, H - 0.40), (0, YF, 1.7), 420, 56, chaud, 0.8)
    for s in (-1, 1):
        spot(f"Fond_{'g' if s < 0 else 'd'}", (s * 3.4, YF - 2.0, H - 0.40), (s * 3.4, YF, 2.6), 160, 60, froid, 0.9)
    for oe in REELLES:
        u = oe["u"] + DECALAGE_CARTEL / 2
        spot("Reel_" + oe["court"], (-XM + 2.1, u, H - 0.40), (-XM, u, 1.5), 240, 56, neutre, 0.85)
    li = bpy.data.lights.new("L_Balise", "POINT")
    li.energy = 18
    li.color = (1.0, 0.12, 0.05)
    li.shadow_soft_size = 0.03
    ob = bpy.data.objects.new("L_Balise", li)
    ob.location = ETAT["balise"]
    K.lier(ob, "Lumieres")
    spot("Portique", (1.4, PORTIQUE[1] - 1.6, H - 0.40), (PORTIQUE[0], PORTIQUE[1], 1.3), 220, 44, froid, 0.7)
    # lumiere rasante sur les murs lateraux (rendu Cycles ; le site a son hemisphere)
    for s in (-1, 1):
        for j, yy in enumerate((-6.0, -1.0, 4.5)):
            K.lumiere_surface(f"L_Mur_{'g' if s < 0 else 'd'}{j}", (s * (XM - 1.0), yy, H - 0.8), (s * XM, yy, 1.8),
                              260, 2.4, froid, 0.5)
    for i, yy in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        K.lumiere_surface(f"L_Dalle_{i}", (0, yy, H - 1.0), (0, yy, 0), 120, 1.9, (0.88, 0.93, 1.0), 0.40)


def etape_cameras():
    sc = bpy.context.scene
    cam = K.camera("Cam_ensemble", (0.0, -5.3, 2.0), (0.0, 3.0), 18.0, 2.9)
    # de face, derriere le cartel : l'oeuvre et son cartel lisible dans la meme image
    K.camera("Cam_piece_lien_neuronal_1", (X1, YO - 4.3, 2.1), (X1, YO), 24.0, 0.85)
    K.camera("Cam_piece_premier_passeport_martien", (X2, YO - 4.3, 2.1), (X2, YO), 24.0, 0.85)
    for oe in REELLES:
        u = oe["u"] + DECALAGE_CARTEL / 2
        K.camera("Cam_piece_" + oe["court"], (-XM + 2.9, u - 0.35, 1.55), (-XM, u), 30.0, 1.45)
    sc.camera = cam


def etape_finitions():
    W.basse_resolution_textes(3)
    W.appliquer_tuiles()
    fautes = W.verifier_materiaux()
    print("MATERIAUX non exportables :", fautes or "aucun", flush=True)


ETAPES = [etape_materiaux, etape_architecture, etape_porte_coffre, etape_reelles, etape_moniteur, etape_lien,
          etape_passeport, etape_mobilier, etape_web, etape_lumieres, etape_cameras, etape_finitions]


# ---------------------------------------------------------------- json

ALT = {
    "oeuvre_premier_bloc": (
        "Dans une vitrine murale, trois cubes de verre fumé à cœur vert lumineux montent en escalier, reliés "
        "par des maillons de chaîne dorés. Le premier se dresse au-dessus d'une pièce d'or posée à plat."),
    "oeuvre_rgpd": (
        "Dans une vitrine murale, un livret bleu foncé se tient debout, orné d'un cercle de douze étoiles d'or "
        "et du titre « RGPD ». Devant lui, sur un dossier crème, un cadenas doré est fermé."),
    "oeuvre_lien_neuronal_1": (
        "Sur un socle de granit sombre, une vitrine d'acier et de verre dont la vitre avant est brisée : un grand "
        "trou aux bords en dents de scie, entouré de fissures, et des éclats de verre au fond de la vitrine et "
        "sur le rebord du socle, près de trois marqueurs jaunes numérotés 1, 2 et 3. Deux bandes de ruban jaune "
        "et noir barrent la vitre en croix. À l'intérieur, un coussin de velours bleu nuit est vide : il garde "
        "le creux rond d'un disque et de cinq fins filaments. Derrière, une plaque noire gravée en or, « Avant "
        "le vol », montre l'objet disparu : un anneau et cinq filaments. Une balise rouge allumée coiffe la "
        "vitrine ; ses quatre poteaux d'alarme sont éteints."),
    "oeuvre_premier_passeport_martien": (
        "Sur un socle de granit sombre, une vitrine d'acier et de verre intacte, entourée de faisceaux laser "
        "rouges tendus entre quatre poteaux : deux lignes horizontales devant, une croix sur chaque côté. À l'intérieur, un grand passeport "
        "rouge brique fermé se tient debout sur un pupitre incliné. Sa couverture porte en lettres d'or "
        "« Passeport », « Première base martienne », « Citoyenne de l'Humanité » et « N° 000001 », autour "
        "d'un disque orange cerclé d'un anneau doré et d'une orbite. Devant à droite, un globe de Mars orangé "
        "repose sur un anneau doré."),
}


def ecrire_json(tris, taille):
    oeuvres = [C.oeuvre_json(oe, ALT[oe["id"]], W.vers_gltf, "Œuvre imaginée") for oe in TOUTES]
    lumieres = []
    for ob in bpy.data.objects:
        if ob.type != "LIGHT" or ob.name.startswith("L_sas"):
            continue
        li = ob.data
        pos = W.vers_gltf(ob.matrix_world.translation)
        d = ob.matrix_world.to_3x3() @ Vector((0, 0, -1))
        cible = W.vers_gltf(ob.matrix_world.translation + d * 3.0)
        coul = "#%02x%02x%02x" % tuple(int(round(255 * min(1, max(0, c)) ** (1 / 2.2))) for c in li.color)
        e = {"nom": ob.name, "couleur": coul, "position": pos, "intensite": round(li.energy / (4 * math.pi), 2),
             "watts_cycles": round(li.energy, 1)}
        if li.type == "SPOT":
            e.update(type="spot", cible=cible, angle=round(li.spot_size, 3), penombre=round(li.spot_blend, 2),
                     ombre=ob.name.startswith("L_Cle"))
        else:
            e.update(type="point")
        lumieres.append(e)
    par = {e["nom"]: e for e in lumieres}

    def fusion(nom, noms):
        pts = [par[n] for n in noms]
        p = [round(sum(x["position"][k] for x in pts) / len(pts), 3) for k in range(3)]
        p[1] = round(p[1] - 0.4, 3)
        return {"nom": nom, "type": "point", "couleur": pts[0]["couleur"], "position": p,
                "intensite": round(sum(x["intensite"] for x in pts), 2), "ombre": False, "remplace": noms}

    web = [dict(par["L_Cle_lien"]), dict(par["L_Cle_passeport"]),
           fusion("Plafond_avant", ["L_Dalle_0", "L_Dalle_1", "L_Dalle_2"]),
           fusion("Plafond_arriere", ["L_Dalle_3", "L_Dalle_4", "L_Dalle_5"]),
           dict(par["L_Coffre"], nom="Mur_du_fond", angle=1.6, intensite=round(par["L_Coffre"]["intensite"] * 1.6, 2),
                ombre=False),
           dict(par["L_Balise"], intensite=2.5)]
    d = bpy.data.objects["depart_visiteur"]
    donnees = {
        "salle": "La Salle Forte",
        "theme": "Les œuvres les plus précieuses, sous haute sécurité, de 2009 à 2045",
        "mention_fiction": "Jusqu'en 2026 : faits réels, avec leur source. Après 2026 : œuvres imaginées.",
        "fichier": "salle_forte.glb",
        "gabarit": C.GABARIT,
        "entree": {"noeud": "entree_salle", "largeur": C.LARGEUR_ENTREE, "hauteur": C.HAUTEUR_ENTREE},
        "unites": "mètres, Y vers le haut (glTF)",
        "repere": "gltf",
        "triangles": tris, "taille_octets": taille,
        "depart": {"noeud": "depart_visiteur", "position": W.vers_gltf(d.location),
                   "cible": W.vers_gltf((0.0, YO, 1.2)), "hauteur_yeux": 1.6,
                   "regard": "vers -Z (fond de la salle : porte de coffre, titre et vitrines)"},
        "oeuvres": oeuvres,
        "lumieres": web,
        "lumieres_cycles_reference": lumieres,
        "collisions": {"prefixe": "col_", "note": "boîtes simples, à masquer à l'affichage (extras.collision = 1)"},
        "rendu_threejs": {
            "conseil": ("6 lumières temps réel au maximum (liste 'lumieres'), dont 2 avec ombres (les spots "
                        "'ombre': true sur les vitrines). Le .glb ne contient aucune lumière. Intensités = W/4π du "
                        "rendu Cycles ; les quatre dalles du plafond sont regroupées en deux points. Lasers, balise, "
                        "écrans, dalles et liserés restent visibles par leurs matériaux émissifs ; un léger bloom "
                        "les met en valeur. Les verres des vitrines sont en transparence mélangée (alpha), pas en "
                        "transmission. 'lumieres_cycles_reference' (non lue par le site) liste toutes les lumières "
                        "du rendu Cycles."),
            "renderer": {"toneMapping": "AgXToneMapping", "toneMappingExposure": 1.1,
                         "outputColorSpace": "SRGBColorSpace"},
            "ambiance": {"type": "HemisphereLight", "ciel": "#dfe6ff", "sol": "#3a3d48", "intensite": 0.4},
        },
    }
    os.makedirs(os.path.dirname(JSON), exist_ok=True)
    with open(JSON, "w", encoding="utf-8") as fh:
        json.dump(donnees, fh, ensure_ascii=False, indent=2)


# ---------------------------------------------------------------- controles

ATTENDUS = [("Vitrine", "Vitrine"), ("Laser", "Laser"), ("Coffre", "Coffre"), ("Clavier", "Clavier"),
            ("Camera_surv", "Camera_surv"), ("Reconst", "Reconst"), ("Passeport", "Passeport"),
            ("Pupitre", "Pupitre"), ("Globe", "Globe"), ("Balise", "Balise"), ("Balise", "Vitrine"),
            ("Marqueur", "Marqueur"), ("Cartel", "Cartel"), ("Banc", "Banc"), ("Ruban", "Ruban"),
            ("Coussin", "Vitrine_lien_plateau"), ("Reconst_socle", "Vitrine_lien_plateau"),
            ("Pupitre_semelle", "Vitrine_passeport_plateau"), ("Globe_pied", "Vitrine_passeport_plateau"),
            ("Eclat", "Vitrine_lien_plateau"), ("Passeport", "Pupitre"), ("Globe_mars", "Globe_anneau")]


def controles():
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    pieces = []
    for ob in bpy.context.scene.objects:
        if ob.type not in {"MESH", "CURVE", "FONT"} or not ({c.name for c in ob.users_collection}
                                                             & {"Oeuvres", "Mobilier"}):
            continue
        if ob.name.startswith("Socle"):
            continue
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        v = [ob.matrix_world @ p.co for p in me.vertices]
        t = [tuple(x.vertices) for x in me.loop_triangles]
        ob.evaluated_get(dg).to_mesh_clear()
        if t:
            lo = [min(p[i] for p in v) for i in range(3)]
            hi = [max(p[i] for p in v) for i in range(3)]
            pieces.append((ob.name, BVHTree.FromPolygons(v, t, epsilon=0.0), lo, hi))

    def attendu(a, b):
        return any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in ATTENDUS)
    voulus, mauvais = 0, []
    for i in range(len(pieces)):
        for j in range(i + 1, len(pieces)):
            a, b = pieces[i], pieces[j]
            if any(a[2][k] > b[3][k] or b[2][k] > a[3][k] for k in range(3)):
                continue
            n = len(a[1].overlap(b[1]))
            if n:
                if attendu(a[0], b[0]):
                    voulus += 1
                else:
                    mauvais.append((n, a[0], b[0]))
    mauvais.sort(reverse=True)
    print(f"INTERSECTIONS pieces {len(pieces)} | voulues {voulus} | inattendues {len(mauvais)}")
    for n, x, y in mauvais[:40]:
        print(f"INTERSECTIONS {n:5d}  {x}  <->  {y}")


def verifier_glb():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=GLB)
    obs = bpy.context.scene.objects
    noms = {o.name for o in obs}
    fautes = []
    for nom in [oe["id"] for oe in TOUTES] + ["entree_salle", "depart_visiteur", "cartel_lien_neuronal_1",
                                                "cartel_premier_passeport_martien"]:
        if nom not in noms:
            fautes.append("absent : " + nom)
        elif nom.startswith("oeuvre") and len(bpy.data.objects[nom].children_recursive) < 5:
            fautes.append("groupe presque vide : " + nom)
    imgs = [(i.name, tuple(i.size)) for i in bpy.data.images]
    d = json.load(open(JSON, encoding="utf-8"))
    lum = d["lumieres"]
    print(f"VERIF fichier {os.path.getsize(GLB) / 1e6:.2f} Mo | objets {len(obs)} | triangles json {d['triangles']}")
    print(f"VERIF collisions {sum(o.name.startswith('col_') for o in obs)} | lumieres glb "
          f"{sum(o.type == 'LIGHT' for o in obs)} | json {len(lum)} dont ombres {sum(bool(x.get('ombre')) for x in lum)}")
    print(f"VERIF images {len(imgs)} | > 2048 : {[i for i in imgs if max(i[1]) > 2048]}")
    trans = [m.name for m in bpy.data.materials if m.node_tree and any(
        n.type == "BSDF_PRINCIPLED" and n.inputs["Transmission Weight"].default_value > 0 for n in m.node_tree.nodes)]
    print(f"VERIF transmission : {trans or 'aucune'} | depart "
          f"{tuple(round(v, 2) for v in bpy.data.objects['depart_visiteur'].location)}")
    print("VERIF fautes :", fautes or "aucune")


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--controles" in args:
        return controles()
    if "--verifier-glb" in args:
        return verifier_glb()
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
    if "--sans-export" in args:
        return
    W.convertir_en_mesh()
    tris = W.triangles()
    print("DOUBLE FACE", C.double_face(), "materiaux", flush=True)
    taille = W.exporter_glb(GLB)
    ecrire_json(tris, taille)
    print(f"EXPORT {GLB} | triangles {tris} | {taille / 1e6:.2f} Mo | {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
