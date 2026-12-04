"""Salle "Les Hasards Heureux" (decouvertes accidentelles imaginees, 2030 et 2038).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/salle_hasards.py
Produit : salles/hasards_heureux.blend, web/hasards_heureux.glb, web/hasards_heureux.json.
Rendus : blender -b musee/salles/hasards_heureux.blend --python-exit-code 1 -P musee/scripts/render.py --
         --out musee/rendus/hasards/it1

Convention du kit : 1 unite = 1 m, Z haut, mur du fond en +Y.
Gabarit nef-15x20 (scripts/commun.py) : 15 x 20 x 6 m, entree de 4 m au centre du mur d'entree (-Y), fenetres de
cuisine-laboratoire au fond. Oeuvres reelles (2017, 2018) en vitrines murales a gauche, imaginees au centre.
Tous les materiaux sont exportables en glTF (textures precalculees par kit/web.py).
"""
import json
import math
import os
import random
import sys
import time

import bmesh
import bpy
from mathutils import Matrix, Vector, geometry, kdtree, noise

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, RACINE)
import kit as K  # noqa: E402
from kit import web as W  # noqa: E402

sys.path.insert(0, ICI)
import commun as C  # noqa: E402

BLEND = os.path.join(RACINE, "salles", "hasards_heureux.blend")
GLB = os.path.join(RACINE, "web", "hasards_heureux.glb")
JSON = os.path.join(RACINE, "web", "hasards_heureux.json")

SPEC = C.spec()
H = SPEC.hauteur
YF = SPEC.profondeur / 2          # mur du fond
XM = SPEC.largeur / 2             # murs lateraux
SOCLE = (2.1, 1.5, 0.72)
ECHELLE = 1.25                    # oeuvres agrandies par rapport a leur socle
ZS = SOCLE[2]                     # dessus des socles
X1, X2, YO = -3.2, 3.2, 2.2       # centres des deux oeuvres imaginees
ETAT = {"groupe1": [], "groupe2": []}
CHAUD = (1.0, 0.80, 0.58)

OEUVRES = [
    {
        "id": "oeuvre_plastique_mangeable",
        "court": "plastique_mangeable",
        "annee": 2030,
        "titre": "Le Plastique Mangeable",
        "cartel": ("En 2030, un chercheur renverse son café sur une culture de bactéries. "
                   "Le lendemain, les bactéries arrosées de café dévorent une bouteille en "
                   "plastique oubliée dans la boîte. Leurs descendantes digèrent aujourd'hui "
                   "nos déchets plastiques en quelques semaines."),
    },
    {
        "id": "oeuvre_batterie_sel",
        "court": "batterie_sel",
        "annee": 2038,
        "titre": "La Super-Batterie au Sel",
        "cartel": ("En 2038, une chimiste rate sa recette de pâtes : beaucoup trop de sel, et "
                   "l'eau qui déborde sur deux fils oubliés près de la casserole. Les cristaux "
                   "formés au fond gardent l'électricité dix fois mieux qu'une batterie de "
                   "l'époque, avec du simple sel de cuisine."),
    },
]

# oeuvres reelles : vitrine murale (u = position le long du mur gauche), cartel mural a sa droite
DECALAGE_CARTEL = 1.16
REELLES = [
    {"id": "oeuvre_chenille_plastique", "court": "chenille_plastique", "annee": 2017, "reel": True, "mur": "gauche",
     "u": -5.6, "titre": "Les Chenilles Mangeuses",
     "cartel": ("Une apicultrice-chercheuse retire des chenilles de fausse teigne de ses ruches et les met dans un "
                "sac plastique, qui se retrouve troué. Cette découverte annonce le Plastique Mangeable imaginé de "
                "2030.\nSource : Bombelli, Howe, Bertocchini, Current Biology, avril 2017."),
     "source": "Bombelli, Howe, Bertocchini, Current Biology, avril 2017"},
    {"id": "oeuvre_enzyme_pet", "court": "enzyme_pet", "annee": 2018, "reel": True, "mur": "gauche", "u": -2.6,
     "titre": "L'Enzyme Améliorée",
     "cartel": ("En étudiant une enzyme qui digère le plastique PET, des chercheurs la rendent plus efficace sans "
                "le vouloir.\nSource : Austin et al., PNAS, avril 2018."),
     "source": "Austin et al., PNAS, avril 2018"},
]
TOUTES = REELLES + OEUVRES      # ordre chronologique


# ---------------------------------------------------------------- materiaux

def etape_materiaux():
    import shutil
    shutil.rmtree(W.GENERE, ignore_errors=True)     # textures precalculees : toujours regenerees
    lin = W.lin
    m = {}
    m["mur"] = W.mat_asset("Mur_creme", "plastered_wall_04", 1.5, couleur=lin((226, 204, 174)),
                           contraste=1.35, rug=(0.38, 0.97), normale=3.0)
    m["mur_fond"] = W.mat_asset("Mur_abricot", "plastered_wall_04", 1.5, couleur=lin((214, 118, 58)),
                                contraste=1.0, rug=(0.38, 0.97), normale=3.0)
    m["plafond"] = W.mat_asset("Plafond_creme", "plastered_wall_04", 1.5, couleur=lin((222, 210, 192)),
                               contraste=1.2, rug=(0.45, 0.97), normale=2.6)
    sol = W.textures_carrelage("Sol_damier", 2.0, 4, 4, [lin((228, 214, 188)), lin((178, 94, 62))],
                               joint_m=0.005, joint_coul=lin((150, 138, 122)), rug_carreau=(0.28, 0.5),
                               rug_joint=0.9, bombe=0.0012, taille=2048, variation=0.035)
    m["sol"] = W.mat_web("Sol_damier", cartes=sol, tuile=2.0, normale=1.0)
    fai = W.textures_carrelage("Faience_metro", 1.2, 6, 12, [lin((238, 234, 222))], joint_m=0.003,
                               joint_coul=lin((196, 190, 178)), rug_carreau=(0.06, 0.16), rug_joint=0.8,
                               decale=True, bombe=0.0014, taille=1024, variation=0.02)
    m["faience"] = W.mat_web("Faience_metro", cartes=fai, tuile=1.2, normale=1.0)
    m["socle"] = W.mat_asset("Socle_creme", "concrete_floor_02", 1.4, couleur=lin((218, 208, 190)),
                             contraste=0.5, rug=(0.4, 0.75), normale=0.6)
    m["bois"] = W.mat_asset("Bois_chene", "fine_grained_wood", 0.6, luminance=0.24, saturation=1.1,
                            rug=(0.32, 0.6), normale=0.6)
    m["inox"] = W.mat_asset("Inox_brosse", "concrete_floor_02", 0.5, couleur=(0.80, 0.79, 0.77),
                            contraste=0.10, rug=(0.14, 0.30), metal=1.0, avec_normale=False)
    m["cartel"] = W.mat_asset("Cartel_papier", "plastered_wall_04", 1.0, couleur=lin((240, 233, 216)),
                              contraste=0.12, rug=(0.6, 0.8), normale=0.25, taille=512)
    m["metal"] = W.mat_web("Metal_bronze", (0.075, 0.055, 0.040), 0.42, 0.6)
    m["lisere"] = W.mat_web("Lisere", (0.05, 0.03, 0.02), 0.5, emission=(1.0, 0.62, 0.32), force=2.0)
    m["texte"] = W.mat_web("Texte_chocolat", (0.030, 0.015, 0.009), 0.85)
    m["encre"] = W.mat_web("Encre", (0.018, 0.012, 0.008), 0.55)
    m["panneau"] = W.mat_web("Retrait_sombre", (0.03, 0.02, 0.015), 0.6)
    m["bandeau"] = W.mat_web("Terracotta", lin((186, 66, 38)), 0.35)
    m["bandeau_texte"] = W.mat_web("Texte_creme", lin((250, 244, 230)), 0.5)
    m["frise"] = W.mat_web("Frise_emaillee", lin((182, 74, 42)), 0.12)
    ETAT["m"] = m

    # oeuvres
    o = {}
    o["verre"] = W.mat_web("Verre", (0.96, 0.98, 0.97), 0.02, transmission=1.0, ior=1.5)
    o["verre_web"] = W.mat_web("Verre_etagere", (0.55, 0.60, 0.60), 0.04, alpha=0.14)
    o["verre_chaud"] = W.mat_web("Verre_ampoule", (1.0, 0.93, 0.82), 0.04, transmission=1.0, ior=1.5,
                                 emission=(1.0, 0.62, 0.30), force=0.6)
    o["pet"] = W.mat_web("Plastique_PET", (0.80, 0.92, 0.98), 0.07, transmission=1.0, ior=1.45, double=True)
    o["bouchon"] = W.mat_web("Bouchon_bleu", lin((40, 110, 200)), 0.35)
    o["gelose"] = W.mat_web("Gelose", (0.60, 0.40, 0.11), 0.16)
    o["cafe"] = W.mat_web("Cafe", (0.050, 0.020, 0.008), 0.04)
    o["ceramique"] = W.mat_web("Ceramique", (0.84, 0.80, 0.72), 0.12)
    o["menthe"] = W.mat_web("Email_menthe", lin((110, 190, 160)), 0.22)
    o["moutarde"] = W.mat_web("Email_moutarde", lin((228, 168, 46)), 0.22)
    o["blanc"] = W.mat_web("Email_blanc", (0.80, 0.78, 0.74), 0.35)
    # colonies : coupoles humides et brillantes (reflets speculaires), faible lueur propre
    o["bact_a"] = W.mat_web("Bacteries_vertes", (0.30, 0.72, 0.06), 0.12, emission=(0.45, 1.0, 0.12),
                            force=0.35)
    o["bact_b"] = W.mat_web("Bacteries_orange", (0.92, 0.40, 0.05), 0.12, emission=(1.0, 0.42, 0.05),
                            force=0.3)
    # eclats de PET : plastique depoli translucide (alpha, lisible aussi dans three.js)
    o["eclat"] = W.mat_web("Eclat_PET", (0.40, 0.66, 0.88), 0.10, alpha=0.30, double=True)
    o["rouge"] = W.mat_web("Email_rouge", lin((196, 58, 40)), 0.3)
    o["eau"] = W.mat_web("Eau_salee", (0.15, 0.19, 0.19), 0.03)
    # sel : rugosite variable (carte ORM) et legere translucidite ; tas et flaque avec relief granuleux
    o["sel"] = W.mat_web("Sel", (0.92, 0.92, 0.90), 0.2, transmission=0.3, ior=1.54,
                         cartes=W.textures_depuis_asset("Sel", "concrete_floor_02", 512, couleur=(0.92, 0.92, 0.90),
                                                        contraste=0.25, rug=(0.08, 0.55)), tuile=0.9, normale=0.6)
    o["sel_tas"] = W.mat_web("Sel_tas", (0.90, 0.90, 0.88), 0.5, transmission=0.15, ior=1.54,
                             cartes=W.textures_depuis_asset("Sel_tas", "rock_boulder_dry", 512,
                                                            couleur=(0.90, 0.90, 0.87), contraste=0.35,
                                                            rug=(0.18, 0.75)), tuile=0.12, normale=2.5)
    o["pates"] = W.mat_web("Pates", lin((236, 196, 110)), 0.38)
    o["cuivre"] = W.mat_web("Cuivre", (0.95, 0.56, 0.36), 0.28, 1.0)
    o["zinc"] = W.mat_web("Zinc", (0.62, 0.64, 0.66), 0.42, 1.0)
    o["cable_rouge"] = W.mat_web("Cable_rouge", (0.55, 0.025, 0.015), 0.38)
    o["cable_noir"] = W.mat_web("Cable_noir", (0.018, 0.018, 0.02), 0.42)
    o["plaque"] = W.mat_web("Email_noir", (0.025, 0.024, 0.024), 0.22)
    o["fonte"] = W.mat_web("Fonte", (0.045, 0.043, 0.042), 0.62)
    o["filament"] = W.mat_web("Filament", (1.0, 0.5, 0.2), 0.5, emission=(1.0, 0.42, 0.10), force=14.0)
    o["vert_lum"] = W.mat_web("Jauge_verte", (0.1, 0.5, 0.15), 0.4, emission=(0.20, 1.0, 0.28), force=2.2)
    o["ampoule"] = W.mat_web("Ampoule_suspension", (1.0, 0.9, 0.75), 0.4, emission=(1.0, 0.78, 0.52),
                             force=25.0)
    o["dalle"] = W.mat_web("Dalle_lumineuse", (0.9, 0.88, 0.84), 0.5, emission=(1.0, 0.90, 0.76), force=4.0)
    o["grains"] = W.mat_web("Grains_cafe", (0.09, 0.04, 0.018), 0.45)
    o["liq_orange"] = W.mat_web("Liquide_orange", lin((236, 120, 36)), 0.1)
    o["liq_menthe"] = W.mat_web("Liquide_menthe", lin((70, 170, 130)), 0.1)
    o["liq_jaune"] = W.mat_web("Liquide_jaune", lin((240, 196, 60)), 0.1)
    o["inox_evier"] = W.mat_web("Inox_evier", (0.8, 0.8, 0.82), 0.18, 1.0)
    o["vitre_toit"] = W.mat_web("Vitre_toiture", (0.70, 0.80, 0.86), 0.05, alpha=0.30)
    o["vitre"] = W.mat_web("Vitre_murale", (0.0, 0.0, 0.0), 0.04, alpha=0.10)
    o["cire"] = W.mat_web("Cire_doree", lin((222, 168, 60)), 0.35)
    o["sac"] = W.mat_web("Sac_plastique", lin((236, 240, 244)), 0.25, alpha=0.45)
    o["trou"] = W.mat_web("Trou_sombre", (0.02, 0.015, 0.01), 0.8)
    o["chenille"] = W.mat_web("Chenille_creme", lin((238, 224, 196)), 0.5)
    o["tete"] = W.mat_web("Tete_brune", lin((92, 56, 30)), 0.4)
    o["ruban_bleu"] = W.mat_web("Ruban_bleu", lin((60, 110, 210)), 0.25)
    ETAT["o"] = o


# ---------------------------------------------------------------- architecture

def etape_architecture():
    m = ETAT["m"]
    C.construire(SPEC, m)
    bpy.data.objects["Mur_fond"].data.materials[0] = m["mur_fond"]
    # attaches des rails sous les solives (memes positions que dans le kit)
    n = int(SPEC.profondeur // 2.2)
    for i in range(n):
        yy = -YF + (i + 0.5) * SPEC.profondeur / n
        for j, xx in enumerate((-4.6, -1.8, 1.8, 4.6)):
            K.boite(f"Rail_attache_{i}_{j}", (0.08, 0.10, 0.05), (xx * SPEC.largeur / 14, yy, H - 0.235),
                    m["metal"], col="Architecture")
    y = YF
    # faience de cuisine-laboratoire sur le mur du fond, frise emaillee
    K.boite("Faience_fond", (SPEC.largeur - 0.02, 0.012, 1.23), (0, YF - 0.006, 0.07 + 1.23 / 2),
            m["faience"], col="Architecture")
    K.boite("Frise_fond", (SPEC.largeur - 0.02, 0.022, 0.07), (0, YF - 0.011, 1.335), m["frise"], 0.004,
            col="Architecture")
    # titre, sous-titre, mention de fiction
    K.texte("Titre", "Les Hasards Heureux", 0.50, (0, y - 0.02, 3.28), m["texte"], relief=0.03)
    K.texte("Sous_titre", "Découvertes accidentelles  ·  2017 → 2038", 0.20, (0, y - 0.004, 2.80),
            m["texte"], relief=0.006)
    K.boite("Titre_trait", (4.6, 0.016, 0.022), (0, y - 0.008, 3.0), m["frise"], col="Textes")
    K.texte("Fiction", "Jusqu'en 2026 : faits réels.  Après 2026 : découvertes imaginées.", 0.165, (0, y - 0.004, 2.53),
            m["texte"], relief=0.004)
    # annees au-dessus de chaque oeuvre
    for nom, x, an, t in (("2030", -2.7, "2030", "Le Plastique Mangeable"),
                          ("2038", 2.7, "2038", "La Super-Batterie au Sel")):
        K.texte("Annee_" + nom, an, 0.56, (x, y - 0.03, 1.98), m["bandeau"], relief=0.03)
        K.texte("Annee_" + nom + "_titre", t, 0.15, (x, y - 0.004, 1.60), m["texte"], relief=0.004)
    # signaletique et clin d'oeil
    paillasse(m, ETAT["o"])
    K.texte("Oups", "Oups…  Eurêka !", 0.40, (XM - 0.02, -4.0, 2.55), m["bandeau"],
            rot=(math.pi / 2, 0, -math.pi / 2), relief=0.02)
    # mains courantes continues
    K.main_courante("MC_gauche", (-XM, -9.6, 0), (-XM, 9.6, 0), (1, 0, 0), m)
    K.main_courante("MC_droite", (XM, -9.6, 0), (XM, 9.6, 0), (-1, 0, 0), m)
    o = ETAT["o"]
    ciel = C.texture_ciel("Jardin_matin", (110, 170, 230), (236, 232, 210), (90, 130, 70), (84, 128, 72), graine=2)
    C.fenetres(SPEC, m, [(-5.4, 2.2), (5.4, 2.2)], 1.6, 4.8, m["bois"], o["vitre"],
               C.mat_fond_peint("Jardin_ensoleille", ciel, 1.6), meneaux=(1, 2), recul=5.0)
    # dalles lumineuses au plafond, entre les solives
    for i, yy in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        K.boite(f"Dalle_{i}_cadre", (2.5, 0.68, 0.04), (0, yy, H - 0.02), m["metal"], 0.006, col="Architecture")
        K.boite(f"Dalle_{i}", (2.4, 0.58, 0.012), (0, yy, H - 0.044), o["dalle"], col="Architecture")
    C.coupole(SPEC, m, (0.0, -0.4), 2.4, vitre=o["vitre_toit"])        # coupole a oculus au centre de la salle


def _chenilles(nom, m, o):
    """Un sac plastique translucide crible de trous, trois chenilles cremes et un morceau de cadre de ruche."""
    objs = []
    objs.append(K.boite(nom + "_cadre_ruche", (0.62, 0.03, 0.40), (0.0, 0.08, 0.32), m["bois"], 0.006, col="Oeuvres"))
    for k in range(7):
        for j in range(4):
            x = -0.24 + k * 0.08 + (0.04 if j % 2 else 0)
            objs.append(K.cylindre(f"{nom}_alveole{k}_{j}", (x, 0.064, 0.20 + j * 0.075), (x, 0.06, 0.20 + j * 0.075),
                                   0.036, o["cire"], n=6, col="Oeuvres"))
    objs.append(K.boite(nom + "_sac", (0.44, 0.10, 0.26), (0.02, -0.08, 0.14), o["sac"], 0.04, col="Oeuvres"))
    for k, (x, z, r) in enumerate(((-0.12, 0.20, 0.03), (0.05, 0.12, 0.022), (0.14, 0.22, 0.026), (-0.03, 0.25, 0.018))):
        objs.append(K.cylindre(f"{nom}_trou{k}", (x, -0.128, z), (x, -0.134, z), r, o["trou"], n=16, col="Oeuvres"))
    for c, (x0, z0, a) in enumerate(((-0.14, 0.215, 0.3), (0.13, 0.235, -0.4), (0.22, 0.01, 0.0))):
        pts = [(x0 + 0.012 * k * math.cos(a), -0.135 - 0.004 * math.sin(k), z0 + 0.012 * k * math.sin(a))
               for k in range(7)]
        objs.append(K.tube(f"{nom}_chenille{c}", pts, 0.011, o["chenille"], col="Oeuvres"))
        hx, hy, hz = pts[-1]
        objs.append(K.cylindre(f"{nom}_tete{c}", (hx, hy, hz), (hx + 0.012 * math.cos(a), hy, hz + 0.012 * math.sin(a)),
                               0.009, o["tete"], n=10, col="Oeuvres"))
    return objs


def _enzyme(nom, m, o):
    """Maquette d'enzyme en rubans colores qui enserre un morceau de bouteille en plastique."""
    objs = []
    couleurs = (o["menthe"], o["moutarde"], o["liq_orange"], o["ruban_bleu"])
    for k in range(4):
        a0 = k * math.pi / 2
        pts = [(0.17 * math.cos(a0 + t * 0.35) * (1 - 0.25 * math.sin(t * 0.7)), -0.05 + 0.05 * math.sin(a0 + t * 0.35),
                0.20 + 0.020 * t) for t in range(14)]
        objs.append(K.tube(f"{nom}_ruban{k}", pts, 0.016, couleurs[k], col="Oeuvres"))
    objs.append(W.tour(nom + "_bouteille", [(0, 0), (0.05, 0), (0.05, 0.16), (0.02, 0.22), (0.02, 0.24), (0, 0.24)],
                       o["verre_web"], 24, (0.0, -0.05, 0.18), col="Oeuvres"))
    objs.append(K.cylindre(nom + "_bouchon", (0.0, -0.05, 0.42), (0.0, -0.05, 0.445), 0.024, o["ruban_bleu"], n=16,
                           col="Oeuvres"))
    objs.append(K.cylindre(nom + "_tige", (0.0, -0.05, 0.0), (0.0, -0.05, 0.18), 0.008, m["metal"], n=10,
                           col="Oeuvres"))
    objs.append(K.cylindre(nom + "_pied", (0.0, -0.05, 0.0), (0.0, -0.05, 0.02), 0.10, m["bois"], n=32,
                           col="Oeuvres"))
    return objs


CONSTRUIRE_REELLE = {"chenille_plastique": _chenilles, "enzyme_pet": _enzyme}


def etape_reelles():
    """Mur gauche : deux vitrines murales (faits reels 2017 et 2018), chacune avec son cartel « FAIT REEL »."""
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


# ---------------------------------------------------------------- oeuvre 1 : plastique mangeable

def _boite_petri(cx, cy):
    o = ETAT["o"]
    R, h, t = 0.48, 0.075, 0.010
    prof = [(0, 0), (R - 0.004, 0), (R, 0.004), (R, h), (R - t, h), (R - t, t), (0, t)]
    boite = W.tour("Petri_boite", prof, o["verre"], 72, (cx, cy, ZS))
    boite.visible_shadow = False
    g = W.tour("Petri_gelose", [(0, t), (R - t - 0.0005, t), (R - t - 0.0005, t + 0.024), (0, t + 0.024)],
               o["gelose"], 72, (cx, cy, ZS), angle_vif=60)
    return [boite, g], R, ZS + t + 0.024


def _profil_bouteille():
    prof = [(0, 0.0), (0.055, 0.0), (0.078, 0.008), (0.085, 0.03)]
    z = 0.036
    while z < 0.256:
        creux = 0.115 <= z <= 0.125 or 0.205 <= z <= 0.215
        prof.append((0.079 if creux else 0.085, round(z, 4)))
        z += 0.004
    prof += [(0.081, 0.27), (0.078, 0.28), (0.072, 0.293), (0.065, 0.305), (0.058, 0.318), (0.05, 0.33),
             (0.038, 0.343), (0.026, 0.355), (0.024, 0.37), (0.030, 0.372), (0.030, 0.378), (0.022, 0.38),
             (0.022, 0.40)]
    return prof


def _champ_morsures(c, dec):
    """< 0 : matiere devoree. Morsures circulaires a bord festonne + fond ronge (contour lisse)."""
    n = noise.fractal(c * 22 + dec, 0.55, 2.0, 3)
    fin = noise.noise(c * 70 + dec * 2.0)
    f = c.z - (0.060 + 0.022 * n + 0.004 * fin)
    ang = math.degrees(math.atan2(c.y, c.x)) % 360
    for zb, ab, rb in ((0.105, 205, 0.044), (0.170, 250, 0.038), (0.232, 186, 0.032), (0.262, 266, 0.026),
                       (0.085, 287, 0.034), (0.300, 220, 0.022), (0.140, 158, 0.028)):
        da = math.radians((ang - ab + 180) % 360 - 180) * 0.085
        d = math.hypot(c.z - zb, da) - rb * (1 + 0.28 * n + 0.08 * fin)
        f = min(f, d)
    return f


def _bouteille_mangee(pivot, phi, z_axe, graine=4):
    """Bouteille PET couchee (axe local Z). La matiere devoree est retiree le long de l'isoligne du champ
    de morsures (aretes coupees a la position interpolee) : bords grignotes lisses, sans escaliers.
    Repere local : +X vers le bas (posee), -X vers le haut, -Y vers le visiteur."""
    o = ETAT["o"]
    bm = W.tour("Bouteille", _profil_bouteille(), None, 112, donnees=True)
    dec = Vector((graine * 1.7, graine * 2.3, 0.4))
    f = {v: _champ_morsures(v.co, dec) for v in bm.verts}
    for v in bm.verts:                       # aucun sommet exactement sur l'isoligne
        if abs(f[v]) < 1e-7:
            f[v] = 1e-7
    nouveaux = set()
    for e in list(bm.edges):
        a, b = e.verts
        if (f[a] < 0) != (f[b] < 0):
            t = f[a] / (f[a] - f[b])
            _, nv = bmesh.utils.edge_split(e, a, t)
            f[nv] = 0.0
            nouveaux.add(nv)
    for face in list(bm.faces):
        sur = [v for v in face.verts if v in nouveaux]
        if len(sur) == 2 and not any(sur[1] in (e.other_vert(sur[0]),) for e in sur[0].link_edges):
            try:
                bmesh.ops.connect_verts(bm, verts=sur)
            except Exception:
                pass
    mange = [fc for fc in bm.faces if any(f.get(v, 1) < 0 for v in fc.verts)]
    bmesh.ops.delete(bm, geom=mange, context="FACES")
    # ne garder que le plus grand morceau (aucun fragment flottant)
    restants = set(bm.faces)
    morceaux = []
    while restants:
        f0 = restants.pop()
        pile, ile = [f0], [f0]
        while pile:
            fc = pile.pop()
            for e in fc.edges:
                for g in e.link_faces:
                    if g in restants:
                        restants.remove(g)
                        pile.append(g)
                        ile.append(g)
        morceaux.append(ile)
    morceaux.sort(key=len)
    for ile in morceaux[:-1]:
        bmesh.ops.delete(bm, geom=ile, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 4])
    # points de surface proches des bords (pour poser des colonies), avec la normale exterieure
    bm.normal_update()
    bords = [v for v in bm.verts if any(e.is_boundary for e in v.link_edges)]
    arbre = kdtree.KDTree(len(bords))
    for i, b in enumerate(bords):
        arbre.insert(b.co, i)
    arbre.balance()
    bords = set(bords)
    pres = []
    for v in bm.verts:
        if v in bords or v.co.z > 0.34 or v.co.x > 0.03:
            continue
        d = arbre.find(v.co)[2] if bords else 1
        if 0.006 < d < 0.016:
            pres.append((v.co.copy(), v.normal.copy()))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.003)
    ob = W._finir_mesh(bm, "Bouteille", o["pet"], "Oeuvres", 40)
    ob.rotation_euler = (0, math.pi / 2, phi)
    ob.location = (pivot[0], pivot[1], z_axe)
    bpy.context.view_layer.update()
    mw = ob.matrix_world
    return ob, [(mw @ p, (mw.to_3x3() @ n).normalized()) for p, n in pres]
def _fond_de_cafe(mw, r_i, z0, z1, niveau, mat):
    """Volume de cafe reste dans la tasse couchee : cylindre interieur coupe par un plan horizontal."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=40, radius1=r_i, radius2=r_i, depth=z1 - z0)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, (z0 + z1) / 2))
    bmesh.ops.transform(bm, matrix=mw, verts=bm.verts)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, niveau),
                           plane_no=(0, 0, 1), clear_outer=True)
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return W._finir_mesh(bm, "Cafe_reste", mat, "Oeuvres", 30)


def agrandir(objs, pivot, s):
    """Agrandit les pieces d'une oeuvre autour du centre du dessus de son socle."""
    bpy.context.view_layer.update()
    M = Matrix.Translation(pivot) @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(pivot))
    for ob in objs:
        ob.matrix_world = M @ ob.matrix_world
    return M


def etape_plastique():
    m, o = ETAT["m"], ETAT["o"]
    g = ETAT["groupe1"]
    rnd = random.Random(7)
    K.socle("Socle_plastique", SOCLE, (X1, YO, 0), m)
    socle = [ob for ob in bpy.data.objects if ob.name.startswith("Socle_plastique")]
    cx, cy = X1 + 0.02, YO - 0.11
    objs, R, zg = _boite_petri(cx, cy)
    pieces = list(objs)
    # tasse renversee derriere la boite, ouverture tournee vers le visiteur, levre sur le bord
    Rt, Ht, th = 0.115, 0.15, 0.009
    tasse_prof = [(0, 0), (Rt - 0.012, 0), (Rt, 0.012), (Rt, Ht - 0.004), (Rt - 0.002, Ht),
                  (Rt - th, Ht - 0.002), (Rt - th, th + 0.01), (0, th + 0.01)]
    theta, rz = math.radians(58), math.radians(-90)
    dx = -0.17
    levre_loc = Vector((Rt * math.cos(theta) + Ht * math.sin(theta), 0, 0))
    levre_cible = Vector((cx + dx, cy + math.sqrt(R * R - dx * dx) - 0.004, 0))
    pivot = levre_cible - Matrix.Rotation(rz, 3, "Z") @ levre_loc
    tasse = W.tour("Tasse", tasse_prof, o["ceramique"], 48, (pivot.x, pivot.y, ZS + Rt * math.sin(theta)),
                   (0, theta, rz))
    bpy.context.view_layer.update()
    mw = tasse.matrix_world.copy()
    anse = [mw @ Vector(p) for p in ((-Rt + 0.004, 0, 0.032), (-Rt - 0.045, 0, 0.042),
                                     (-Rt - 0.058, 0, 0.08), (-Rt - 0.045, 0, 0.118), (-Rt + 0.004, 0, 0.125))]
    an = W.tube_variable("Tasse_anse", anse, [0.012] * 5, o["ceramique"], res_u=6)
    r_i = Rt - th - 0.0015
    bas = mw @ Vector((r_i, 0, th + 0.011))
    reste = _fond_de_cafe(mw, r_i, th + 0.0105, Ht - 0.006, bas.z + 0.052, o["cafe"])
    # potence de laiton qui tient la tasse par son fond
    fond_t = mw @ Vector((0, 0, 0.004))
    potence = K.cylindre("Tasse_potence", (fond_t.x, fond_t.y, ZS), fond_t, 0.006, m["metal"], n=10, col="Oeuvres")
    semelle = K.cylindre("Tasse_potence_pied", (fond_t.x, fond_t.y, ZS), (fond_t.x, fond_t.y, ZS + 0.01), 0.035,
                         m["metal"], n=20, col="Oeuvres")
    pieces += [tasse, an, reste, potence, semelle]
    # dernier filet de cafe : de la levre, par-dessus le bord, jusqu'a la gelose
    levre = mw @ Vector((Rt - 0.004, 0, Ht - 0.004))
    bord = Vector((levre.x, cy + math.sqrt(R * R - dx * dx) - 0.006, ZS + 0.075 + 0.011))
    pts = [levre + Vector((0, 0.03, 0.002)), levre + Vector((0, 0.004, 0.001)), bord,
           bord + Vector((0.004, -0.03, -0.020)), bord + Vector((0.006, -0.06, -0.044)),
           Vector((bord.x + 0.01, bord.y - 0.11, zg + 0.002))]
    pieces.append(W.tube_variable("Cafe_filet", pts, [0.010, 0.012, 0.010, 0.009, 0.007, 0.004], o["cafe"],
                                  resolution=3, res_u=6))
    tache = Vector((cx - 0.13, cy + 0.10))
    pieces.append(W.galet("Cafe_tache", (tache.x, tache.y, zg - 0.001), 0.20, 0.005, o["cafe"], graine=3, frequence=1.3,
                          irreg=0.28, etirement=(1.0, 1.2)))
    # bouteille en plastique trouee par les bacteries
    bout, bords = _bouteille_mangee((cx - 0.24, cy - 0.13), math.radians(-6), zg + 0.0855)
    pieces.append(bout)
    pieces.append(W.tour("Bouchon", [(0, 0), (0.030, 0), (0.031, 0.003), (0.031, 0.022), (0.028, 0.025),
                                     (0, 0.025)], o["bouchon"], 24, (cx + 0.30, cy + 0.12, zg + 0.031),
                         (math.pi / 2, 0, 0.6)))
    # eclats de plastique detaches : fines plaquettes translucides posees a plat, devant la bouteille
    bm = bmesh.new()
    # morceau de paroi de bouteille : contour grignote, galbe (courbure de la bouteille), 1 mm d'epaisseur
    ne = 14
    contour = [(math.cos(a) * (0.75 + 0.25 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 0.3)))),
                math.sin(a) * (0.55 + 0.2 * noise.noise(Vector((math.cos(a) * 1.7, math.sin(a) * 1.7, 2.1)))))
               for a in [2 * math.pi * j / ne for j in range(ne)]]
    bas_ = [bm.verts.new((x, y, 0.35 * y * y)) for x, y in contour]
    haut_ = [bm.verts.new((x, y, 0.35 * y * y + 0.05)) for x, y in contour]
    bm.faces.new(bas_[::-1])
    bm.faces.new(haut_)
    for j in range(ne):
        bm.faces.new((bas_[j], bas_[(j + 1) % ne], haut_[(j + 1) % ne], haut_[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me_eclat = W.maillage_partage("Eclat_plastique", bm, o["eclat"])
    poses = []                                     # (x, y, rayon) deja occupes sur la gelose

    def libre(x, y, r):
        return all(math.hypot(x - a, y - b) > r + c + 0.002 for a, b, c in poses)

    i = essais = 0
    while i < 7 and essais < 600:
        essais += 1
        x, y = cx + rnd.uniform(-0.42, -0.29), cy + rnd.uniform(-0.24, 0.02)
        s = rnd.uniform(0.022, 0.036)
        if not libre(x, y, s) or math.hypot(x - cx, y - cy) > R - 0.05:
            continue
        poses.append((x, y, s))
        pieces.append(W.instance(f"Eclat_{i}", me_eclat, (x, y, zg + 0.0003), (0, 0, rnd.uniform(0, 6)), (s, s, s)))
        i += 1
    # colonies de bacteries : petites coupoles brillantes posees sur la gelose cafeinee
    # et sur la bouteille pres des trous (orientees selon la surface), sans se chevaucher
    mes = []
    for nom, mat in (("Colonie_verte", o["bact_a"]), ("Colonie_orange", o["bact_b"])):
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=1.0)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-4], context="VERTS")
        for v in bm.verts:
            v.co.z *= 0.55
        bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        mes.append(W.maillage_partage(nom, bm, mat))
    rnd.shuffle(bords)
    sur_bouteille = []
    i = 0
    for p, nrm in bords:
        if i >= 15:
            break
        s = rnd.uniform(0.004, 0.0075)
        if any((p - q).length < s + t + 0.0015 for q, t in sur_bouteille):
            continue
        sur_bouteille.append((p, s))
        ob = W.instance(f"Colonie_bord_{i}", mes[0] if rnd.random() < 0.65 else mes[1], p - nrm * 0.0015,
                        col="Oeuvres", echelle=(s, s, s))
        ob.rotation_mode = "QUATERNION"
        ob.rotation_quaternion = nrm.to_track_quat("Z", "Y")
        pieces.append(ob)
        i += 1
    # l'empreinte de la bouteille sur la gelose est interdite aux colonies posees a plat
    axe0 = Vector((cx - 0.24, cy - 0.13))
    axe1 = axe0 + Vector((math.cos(math.radians(-6)), math.sin(math.radians(-6)))) * 0.40
    n = essais = 0
    while n < 42 and essais < 3000:
        essais += 1
        a, r = rnd.uniform(0, 2 * math.pi), 0.26 * math.sqrt(rnd.random())
        p = Vector((cx - 0.18, cy + 0.02)) + Vector((math.cos(a) * r * 1.2, math.sin(a) * r))
        s = rnd.uniform(0.007, 0.015)
        if (p - Vector((cx, cy))).length > R - 0.05 or not libre(p.x, p.y, s):
            continue
        t = max(0.0, min(1.0, (p - axe0).dot(axe1 - axe0) / (axe1 - axe0).length_squared))
        if (p - axe0.lerp(axe1, t)).length < 0.095 + s:
            continue
        sur_tache = ((p.x - tache.x) / 0.19) ** 2 + ((p.y - tache.y) / 0.23) ** 2 < 0.85
        z_pose = zg + (0.0038 if sur_tache else -0.0004)
        poses.append((p.x, p.y, s))
        pieces.append(W.instance(f"Colonie_gelose_{n}", mes[0] if rnd.random() < 0.55 else mes[1],
                                 (p.x, p.y, z_pose), (0, 0, rnd.uniform(0, 6)), (s, s, s * 0.8)))
        n += 1
    M = agrandir(pieces, (X1, YO, ZS), ECHELLE)
    g += socle + pieces
    ETAT["cible_plastique"] = M @ Vector((cx, cy, zg))


# ---------------------------------------------------------------- oeuvre 2 : batterie au sel

def etape_batterie():
    m, o = ETAT["m"], ETAT["o"]
    g = []
    rnd = random.Random(11)
    K.socle("Socle_batterie", SOCLE, (X2, YO, 0), m)
    socle = [ob for ob in bpy.data.objects if ob.name.startswith("Socle_batterie")]
    px, py = X2 - 0.30, YO + 0.10
    # plaque de cuisson
    g.append(K.boite("Plaque", (0.66, 0.62, 0.06), (px, py, ZS + 0.03), o["plaque"], 0.012, col="Oeuvres"))
    g.append(K.cylindre("Plaque_foyer", (px, py, ZS + 0.06), (px, py, ZS + 0.072), 0.20, o["fonte"], n=48,
                        col="Oeuvres", biseau=0.004))
    for i, dx in enumerate((-0.2, 0.2)):
        g.append(K.cylindre(f"Plaque_bouton{i}", (px + dx, py - 0.31, ZS + 0.03),
                            (px + dx, py - 0.335, ZS + 0.03), 0.022, m["inox"], n=20, col="Oeuvres", biseau=0.004))
    # casserole (posee 0,5 mm au-dessus du foyer : contact sans interpenetration)
    zb = ZS + 0.0725
    R, Hc, t = 0.23, 0.25, 0.006
    prof = [(0, 0), (R - 0.016, 0), (R, 0.016), (R, Hc - 0.006), (R + 0.007, Hc - 0.002), (R + 0.006, Hc + 0.002),
            (R - t, Hc), (R - t, t + 0.004), (0, t + 0.004)]
    pot = W.tour("Casserole", prof, m["inox"], 56, (px, py, zb), angle_vif=50)
    g.append(pot)
    for s in (-1, 1):
        pts = [(px + s * (R - 0.002), py - 0.055, zb + Hc - 0.05), (px + s * (R + 0.055), py - 0.06, zb + Hc - 0.03),
               (px + s * (R + 0.062), py, zb + Hc - 0.028), (px + s * (R + 0.055), py + 0.06, zb + Hc - 0.03),
               (px + s * (R - 0.002), py + 0.055, zb + Hc - 0.05)]
        g.append(W.tube_variable(f"Casserole_anse{s}", pts, [0.009] * 5, m["inox"], res_u=6))
    ze = zb + 0.19
    g.append(W.tour("Eau", [(R - t - 0.0005, ze), (0, ze)], o["eau"], 56, (px, py, 0)))

    # spaghettis places un a un, rejetes s'ils passent a moins d'un diametre d'un brin deja pose
    poses = []                                   # (points de la ligne de controle, rayon)

    def dist_lignes(a, b):
        best = 1.0
        for pa, pb in zip(a, a[1:]):
            for k in range(33):
                q = pa.lerp(pb, k / 32)
                for qa, qb in zip(b, b[1:]):
                    c, f = geometry.intersect_point_line(q, qa, qb)
                    c = qa if f < 0 else qb if f > 1 else c
                    best = min(best, (q - c).length)
        return best

    def poser_brin(pts, r, marge=0.007):
        pts = [Vector(p) for p in pts]
        if any(dist_lignes(pts, q) < r + rq + marge for q, rq in poses):
            return False
        poses.append((pts, r))
        return True

    def autour(a, r, z):
        return (px + r * math.cos(a), py + r * math.sin(a), zb + z)

    n = essais = 0
    while n < 22 and essais < 3000:
        essais += 1
        a = math.radians(rnd.uniform(-150, -30))
        base = Vector(autour(a + math.pi + rnd.uniform(-0.6, 0.6), rnd.uniform(0.0, 0.12), 0.02))
        appui = Vector(autour(a, R - 0.01, Hc + 0.0062))
        bout = appui + (appui - base).normalized() * rnd.uniform(0.10, 0.20)
        if poser_brin([base, bout], 0.0036, 0.003):
            g.append(K.cylindre(f"Spaghetti_dur_{n}", base, bout, 0.0036, o["pates"], n=8, col="Oeuvres"))
            n += 1


    n = essais = 0
    while n < 16 and essais < 1500:
        essais += 1
        a = math.radians(rnd.uniform(-158, -22))
        r0, L = rnd.uniform(0.03, 0.13), rnd.uniform(0.06, 0.20)
        pts = [autour(a, r0, 0.16), autour(a, R - 0.035, 0.235), autour(a, R - 0.012, Hc + 0.019),
               autour(a, R + 0.006, Hc + 0.021), autour(a, R + 0.017, Hc + 0.002),
               autour(a, R + 0.012, Hc - 0.02 - L * 0.5), autour(a, R + 0.012, Hc - 0.02 - L)]
        if poser_brin(pts, 0.0045):
            g.append(W.tube_variable(f"Spaghetti_cuit_{n}", pts, [0.0045] * 7, o["pates"], resolution=1, res_u=3))
            n += 1

    # cristaux de sel : trois formes, tailles et orientations variees, sans chevauchement
    formes = []
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.08, segments=1, affect="EDGES")
    formes.append(W.maillage_partage("Cristal_cube", bm, o["sel"]))
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.6, 0.75, 1.7), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.05, segments=1, affect="EDGES")
    formes.append(W.maillage_partage("Cristal_prisme", bm, o["sel"]))
    bm = bmesh.new()
    for taille, z in ((1.0, 0.0), (0.72, 0.36), (0.45, 0.6)):
        r = bmesh.ops.create_cube(bm, size=taille)
        bmesh.ops.translate(bm, verts=r["verts"], vec=(0, 0, z))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.04, segments=1, affect="EDGES")
    formes.append(W.maillage_partage("Cristal_tremie", bm, o["sel"]))
    cristaux = []
    k = 0

    def cristal(p, s):
        nonlocal k
        me = formes[0] if rnd.random() < 0.45 else formes[1 if rnd.random() < 0.6 else 2]
        ech = (s * rnd.uniform(0.7, 1.3), s * rnd.uniform(0.7, 1.3), s * rnd.uniform(0.6, 1.4))
        rayon = max(Vector((v.co.x * ech[0], v.co.y * ech[1], v.co.z * ech[2])).length for v in me.vertices)
        p = Vector(p)
        if any((p - q).length < rayon + rq for q, rq in cristaux):
            return False
        cristaux.append((p, rayon))
        g.append(W.instance(f"Cristal_{k}", me, p, (rnd.uniform(0, 6.3), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)),
                            ech))
        k += 1
        return True

    for i in range(120):
        a = math.radians(rnd.uniform(-200, 20))
        s = rnd.uniform(0.007, 0.030) if rnd.random() < 0.8 else rnd.uniform(0.030, 0.042)
        cristal(autour(a, R + rnd.uniform(-0.012, 0.004), Hc + 0.002 + s * 0.2), s)
    for i in range(70):
        a = math.radians(rnd.uniform(-180, 0))
        s = rnd.uniform(0.005, 0.022)
        cristal(autour(a, R + rnd.uniform(0.02, 0.065), 0.0 - 0.0725 + 0.06 + s * 0.3), s)
    g.append(W.galet("Sel_depot", (px - 0.02, py - 0.205, ZS + 0.06), 0.16, 0.010, o["sel_tas"], graine=5,
                     irreg=0.4, etirement=(1.5, 0.55), bombe=1.0))
    # electrodes + et -, cables vers l'ampoule
    ax, ay = X2 + 0.58, YO + 0.20
    ampoule_z = ZS + 0.09
    for nom, a, mat, cab, signe in (("plus", math.radians(115), o["cuivre"], o["cable_rouge"], "+"),
                                    ("moins", math.radians(62), o["zinc"], o["cable_noir"], "−")):
        ex, ey = px + (R - 0.03) * math.cos(a), py + (R - 0.03) * math.sin(a)
        el = K.boite(f"Electrode_{nom}", (0.07, 0.005, 0.24), (ex, ey, zb + Hc - 0.06), mat, 0.0015,
                     rot=(0, 0, a + math.pi / 2), col="Oeuvres")
        pince = K.boite(f"Pince_{nom}", (0.05, 0.022, 0.04), (ex, ey, zb + Hc + 0.05), cab, 0.006,
                        rot=(0, 0, a + math.pi / 2), col="Oeuvres")
        g += [el, pince]
        haut = Vector((ex, ey, zb + Hc + 0.07))
        arrivee = Vector((ax - 0.06, ay + (0.03 if nom == "plus" else -0.03), ampoule_z - 0.02))
        mil = (haut + arrivee) / 2
        pts = [haut, haut + Vector((0, 0.03, 0.10)), Vector((mil.x, mil.y + 0.18, mil.z + 0.18)),
               Vector((arrivee.x - 0.12, arrivee.y + 0.05, ZS + 0.012)), Vector((arrivee.x - 0.04, arrivee.y, ZS + 0.012)),
               arrivee]
        g.append(W.tube_variable(f"Cable_{nom}", pts, [0.009] * 6, cab, resolution=2, res_u=6))
        etiquette = K.cylindre(f"Etiquette_{nom}", (ex, ey - 0.0, zb + Hc + 0.125), (ex, ey - 0.006, zb + Hc + 0.125),
                               0.035, o["blanc"], n=24, col="Oeuvres")
        etiquette.rotation_mode = "XYZ"
        etiquette.rotation_euler = (math.pi / 2, 0, 0)
        etiquette.location = (ex, ey - 0.034, zb + Hc + 0.115)
        tx = K.texte(f"Signe_{nom}", signe, 0.07, (ex, ey - 0.038, zb + Hc + 0.112), cab, col="Oeuvres")
        tx.data.extrude = 0.0015
        tige_e = K.cylindre(f"Etiquette_{nom}_tige", (ex, ey - 0.005, zb + Hc + 0.045),
                            (ex, ey - 0.031, zb + Hc + 0.085), 0.003, o["fonte"], n=8, col="Oeuvres")
        g += [etiquette, tx, tige_e]
    # ampoule allumee sur son socle en bois
    g.append(K.boite("Ampoule_socle", (0.20, 0.20, 0.09), (ax, ay, ZS + 0.045), m["bois"], 0.01, col="Oeuvres"))
    g.append(K.cylindre("Ampoule_douille", (ax, ay, ZS + 0.09), (ax, ay, ZS + 0.16), 0.034, m["inox"], n=24,
                        col="Oeuvres", biseau=0.004))
    zb2 = ZS + 0.16
    # profil lisse : col raccorde (Hermite) a une sphere, pente continue au raccord
    rs, zc_s, zj = 0.115, 0.20, 0.14
    r_j = math.sqrt(rs * rs - (zj - zc_s) ** 2)
    pente = (zc_s - zj) / r_j * zj
    prof = []
    for i in range(15):
        u = i / 14
        h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
        prof.append((h00 * 0.03 + h01 * r_j + h11 * pente, u * zj))
    for i in range(1, 22):
        a = math.asin((zj - zc_s) / rs) + (math.pi / 2 - math.asin((zj - zc_s) / rs)) * i / 21
        prof.append((max(0.0, rs * math.cos(a)) if i < 21 else 0.0, zc_s + rs * math.sin(a)))
    verre = W.tour("Ampoule_verre", prof, o["verre_chaud"], 64, (ax, ay, zb2), angle_vif=None)
    verre.visible_shadow = False
    g.append(verre)
    zf = zb2 + 0.17
    fil = [(ax - 0.045, ay, zf - 0.005)] + [(ax - 0.045 + 0.09 * i / 8, ay, zf + (0.012 if i % 2 else -0.004))
                                            for i in range(1, 8)] + [(ax + 0.045, ay, zf - 0.005)]
    g.append(W.tube_variable("Filament", fil, [0.0035] * len(fil), o["filament"], resolution=1, res_u=3))
    for s in (-1, 1):
        g.append(W.tube_variable(f"Ampoule_support{s}", [(ax + s * 0.012, ay, zb2 - 0.006), (ax + s * 0.03, ay, zf - 0.05),
                                                         (ax + s * 0.045, ay, zf - 0.005)], [0.0016] * 3, m["inox"],
                                 resolution=0, res_u=3))
    ETAT["ampoule"] = Vector((ax, ay, zf))
    # jauge de batterie pleine (pictogramme universel), sur chevalet
    jx, jy = X2 + 0.55, YO - 0.46
    rot = (0, 0, math.radians(-14))
    base = Matrix.Translation((jx, jy, ZS)) @ Matrix.Rotation(rot[2], 4, "Z")

    def piece(nom, taille, p, mat, bis=0.004):
        ob = K.boite(nom, taille, (0, 0, 0), mat, bis, col="Oeuvres")
        ob.matrix_world = base @ Matrix.Translation(p)
        g.append(ob)
        return ob

    zc = 0.15
    piece("Jauge_cadre", (0.40, 0.035, 0.20), (0, 0, zc), o["plaque"], 0.01)
    piece("Jauge_borne", (0.03, 0.03, 0.08), (0.215, 0, zc), o["plaque"], 0.006)
    for i in range(4):
        piece(f"Jauge_barre{i}", (0.07, 0.006, 0.14), (-0.135 + i * 0.09, -0.0185, zc), o["vert_lum"], 0.002)
    for s in (-1, 1):
        piece(f"Jauge_pied{s}", (0.035, 0.12, 0.066), (s * 0.15, 0.0, 0.033), o["fonte"], 0.006)
    t = K.texte("Jauge_texte", "100 %", 0.07, (0, 0, 0), o["vert_lum"], col="Oeuvres")
    t.matrix_world = base @ Matrix.Translation((0, -0.004, zc + 0.15)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    t.data.extrude = 0.004
    g.append(t)
    piece("Jauge_texte_fond", (0.20, 0.025, 0.09), (0, 0.012, zc + 0.15), o["plaque"], 0.006)
    piece("Jauge_texte_tige", (0.02, 0.02, 0.06), (0, 0.012, zc + 0.08), o["fonte"], 0.004)

    # grosse saliere debout (verre transparent, sel visible) et tas de sel renverse a cote
    sx, sy = X2 + 0.20, YO + 0.48
    sal = W.tour("Saliere", [(0, 0), (0.052, 0), (0.056, 0.012), (0.056, 0.15), (0.050, 0.16), (0.050, 0.158),
                             (0.0, 0.158)], o["verre_web"], 40, (sx, sy, ZS))
    sal.visible_shadow = False
    sel_int = W.tour("Saliere_sel", [(0, 0.004), (0.050, 0.004), (0.050, 0.085), (0.0, 0.09)], o["sel_tas"], 32,
                     (sx, sy, ZS))
    bouchon = W.tour("Saliere_bouchon", [(0.0, 0.155), (0.058, 0.155), (0.059, 0.20), (0.052, 0.208), (0.0, 0.21)],
                     m["inox"], 40, (sx, sy, ZS))
    g += [sal, sel_int, bouchon]
    for i in range(26):
        a, r = rnd.uniform(0, 2 * math.pi), 0.08 * math.sqrt(rnd.random())
        cristal((sx + math.cos(a) * r, sy - 0.15 + math.sin(a) * r * 0.8, ZS + 0.006),
                 rnd.uniform(0.008, 0.016))
    g.append(W.galet("Sel_tas", (sx, sy - 0.15, ZS), 0.075, 0.016, o["sel_tas"], graine=2, irreg=0.3))
    for i in range(5):
        a = math.radians(rnd.uniform(-2.5, 2.5))
        p0 = Vector((X2 + 0.04 + rnd.uniform(-0.02, 0.02), YO - 0.38 + i * 0.032, ZS + 0.0036))
        p1 = p0 + Vector((math.cos(a), math.sin(a), 0)) * 0.25
        g.append(K.cylindre(f"Spaghetti_sec_{i}", p0, p1, 0.0036, o["pates"], n=6, col="Oeuvres"))
    M = agrandir(g, (X2, YO, ZS), ECHELLE)
    ETAT["groupe2"] += socle + g
    ETAT["ampoule"] = M @ ETAT["ampoule"]


# ---------------------------------------------------------------- mobilier, etagere, suspensions

def _suspension(nom, x, y, z_bas, mat):
    o, m = ETAT["o"], ETAT["m"]
    out = [(0.24, 0.0), (0.235, 0.05), (0.19, 0.13), (0.11, 0.19), (0.05, 0.215), (0.03, 0.24), (0.0, 0.242)]
    ins = [(0.0, 0.238), (0.028, 0.236), (0.046, 0.206), (0.105, 0.183), (0.183, 0.127), (0.227, 0.05),
           (0.232, 0.0)]
    a = W.tour(nom + "_abatjour", out, mat, 40, (x, y, z_bas), angle_vif=60)
    b = W.tour(nom + "_interieur", ins, o["blanc"], 40, (x, y, z_bas), angle_vif=60)
    c = W.tour(nom + "_bague", [(0.03, 0.0), (0.03, 0.05), (0.0, 0.05)], m["metal"], 16,
               (x, y, z_bas + 0.235))
    bulbe = K.cylindre(nom + "_ampoule", (x, y, z_bas + 0.16), (x, y, z_bas + 0.08), 0.045, o["ampoule"], r2=0.035,
                       n=20, col="Oeuvres")
    fil = K.cylindre(nom + "_fil", (x, y, z_bas + 0.285), (x, y, H - 0.005), 0.005, ETAT["o"]["cable_noir"], n=8)
    rosace = K.cylindre(nom + "_rosace", (x, y, H - 0.045), (x, y, H), 0.07, m["metal"], n=24, biseau=0.006)
    li = bpy.data.lights.new("L_" + nom, "POINT")
    li.energy = 55
    li.color = (1.0, 0.74, 0.46)
    li.shadow_soft_size = 0.05
    lo = bpy.data.objects.new("L_" + nom, li)
    lo.location = (x, y, z_bas + 0.10)
    K.lier(lo, "Lumieres")
    douille = K.cylindre(nom + "_douille", (x, y, z_bas + 0.15), (x, y, z_bas + 0.245), 0.022, m["metal"], n=16)
    for ob in (a, b, c, bulbe, fil, rosace, douille):
        ob.visible_shadow = ob is not bulbe
    bulbe.visible_shadow = False
    return [a, b, c, bulbe, fil, rosace, douille]


def paillasse(m, o):
    """Mur droit en cuisine-laboratoire : faience, longue paillasse carrelee avec evier et robinet, etagere."""
    y0, y1 = 0.6, 7.4
    yc, lg = (y0 + y1) / 2, y1 - y0
    K.boite("Faience_droite", (0.012, lg + 0.6, 1.6), (XM - 0.006, yc, 0.07 + 0.8), m["faience"], col="Architecture")
    K.boite("Paillasse_caisson", (0.62, lg, 0.86), (XM - 0.32, yc, 0.43), m["bois"], 0.01, col="Mobilier")
    K.boite("Paillasse_plan", (0.68, lg + 0.04, 0.05), (XM - 0.35, yc, 0.885), m["faience"], 0.006, col="Mobilier")
    for k in range(int(lg // 0.6)):
        K.boite(f"Paillasse_porte{k}", (0.012, 0.56, 0.7), (XM - 0.636, y0 + 0.3 + k * 0.6, 0.42), m["metal"], 0.004,
                col="Mobilier")
    ye = y0 + 1.6
    K.boite("Evier", (0.42, 0.62, 0.02), (XM - 0.36, ye, 0.912), o["inox_evier"], 0.01, col="Mobilier")
    K.cylindre("Robinet_pied", (XM - 0.12, ye, 0.91), (XM - 0.12, ye, 1.2), 0.016, o["inox_evier"], n=12, col="Mobilier")
    K.cylindre("Robinet_bec", (XM - 0.12, ye, 1.2), (XM - 0.34, ye, 1.17), 0.014, o["inox_evier"], n=12, col="Mobilier")
    for k, z in enumerate((1.75, 2.25)):
        K.boite(f"Etagere_droite{k}", (0.28, lg - 0.6, 0.035), (XM - 0.14, yc + 0.3, z), m["bois"], 0.006,
                col="Mobilier")
    for k in range(9):
        y = y0 + 1.2 + k * 0.6
        W.tour(f"Bocal_droite{k}", [(0, 0), (0.07, 0), (0.07, 0.2), (0.05, 0.22), (0, 0.22)], o["verre_web"], 24,
               (XM - 0.14, y, 1.7675 if k % 2 else 2.2675), col="Mobilier")
        W.tour(f"Bocal_droite{k}_contenu", [(0, 0.005), (0.064, 0.005), (0.064, 0.12), (0, 0.125)],
               (o["grains"], o["pates"], o["sel"])[k % 3], 16, (XM - 0.14, y, 1.7675 if k % 2 else 2.2675),
               col="Mobilier")
    ETAT["col_paillasse"] = ((XM - 0.34, yc, 0.45), (0.7, lg, 0.9))


def etape_mobilier():
    m, o = ETAT["m"], ETAT["o"]
    ETAT["groupe1"] += _suspension("Suspension_plastique", X1 + 0.1, YO + 0.05, 2.62, o["menthe"])
    ETAT["groupe2"] += _suspension("Suspension_batterie", X2 - 0.1, YO + 0.05, 2.62, o["moutarde"])
    YC = YO - SOCLE[1] / 2 - 0.50      # cartels bas, devant les socles : ne masquent plus les oeuvres
    for i, (oe, x, a) in enumerate(((OEUVRES[0], X1, 0.0),
                                    (OEUVRES[1], X2, 0.0))):
        nom = "Cartel_" + oe["id"].replace("oeuvre_", "")
        W.cartel(nom, (x, YC, 0), a, str(oe["annee"]), oe["titre"], C.insecable(oe["cartel"]), m, largeur=1.5, haut=1.0,
                 inclinaison=math.radians(35), h_centre=0.56, taille_corps=0.060, car=42)
        ETAT[f"cartel{i}"] = (x, YC, a)
    K.banc("Banc_gauche", (-XM + 0.55, -8.4, 0), math.radians(90), m)
    K.banc("Banc_droit", (XM - 0.55, -8.4, 0), math.radians(-90), m)
    # etagere de cuisine-laboratoire au centre du mur du fond
    y = YF
    for i, z in enumerate((1.56, 2.10)):
        K.boite(f"Etagere_{i}", (2.5, 0.30, 0.035), (0, y - 0.15, z), m["bois"], 0.006, col="Mobilier")
        for s in (-1, 1):
            K.boite(f"Etagere_{i}_equerre{s}", (0.025, 0.22, 0.025), (s * 1.0, y - 0.11, z - 0.03), m["metal"],
                    0.004, col="Mobilier")
            K.boite(f"Etagere_{i}_patte{s}", (0.025, 0.012, 0.16), (s * 1.0, y - 0.006, z - 0.095), m["metal"],
                    0.003, col="Mobilier")
    # bocaux et verrerie : trois formes partagees (instances)
    bocal = W.tour("Bocal", [(0, 0), (0.07, 0), (0.075, 0.01), (0.075, 0.17), (0.06, 0.19), (0.06, 0.205),
                             (0.054, 0.205), (0.054, 0.19), (0.068, 0.17), (0.068, 0.012), (0, 0.012)],
                   o["verre_web"], 32, donnees=True)
    me_bocal = W.maillage_partage("Bocal", bocal, o["verre_web"])
    contenus = {}
    for cle, mat in (("grains", o["grains"]), ("pates", o["pates"]), ("sel", o["sel"])):
        bm = W.tour("Contenu", [(0, 0.012), (0.067, 0.012), (0.067, 0.13), (0.0, 0.135)], None, 24, donnees=True)
        contenus[cle] = W.maillage_partage("Contenu_" + cle, bm, mat)
    couvercle = W.tour("Couvercle", [(0, 0.205), (0.062, 0.205), (0.062, 0.232), (0, 0.235)], None, 24, donnees=True)
    me_couv = W.maillage_partage("Couvercle_bocal", couvercle, m["bois"])
    fiole = W.tour("Fiole", [(0, 0), (0.08, 0), (0.085, 0.01), (0.03, 0.16), (0.028, 0.23), (0.032, 0.235),
                             (0.026, 0.235), (0.024, 0.16), (0.078, 0.012), (0, 0.006)], o["verre_web"], 32, donnees=True)
    me_fiole = W.maillage_partage("Fiole", fiole, o["verre_web"])
    liq = {}
    for cle, mat in (("orange", o["liq_orange"]), ("menthe", o["liq_menthe"]), ("jaune", o["liq_jaune"])):
        bm = W.tour("Liquide", [(0, 0.008), (0.076, 0.008), (0.05, 0.08), (0.0, 0.08)], None, 24, donnees=True)
        liq[cle] = W.maillage_partage("Liquide_" + cle, bm, mat)
    becher = W.tour("Becher", [(0, 0), (0.055, 0), (0.055, 0.14), (0.062, 0.145), (0.05, 0.14), (0.05, 0.006),
                               (0, 0.006)], o["verre_web"], 32, donnees=True)
    me_becher = W.maillage_partage("Becher", becher, o["verre_web"])
    bm = W.tour("Liquide_b", [(0, 0.006), (0.049, 0.006), (0.049, 0.07), (0.0, 0.07)], None, 24, donnees=True)
    me_liq_b = W.maillage_partage("Liquide_becher", bm, o["liq_menthe"])
    k = 0
    rang = [("bocal", "grains"), ("fiole", "orange"), ("bocal", "pates"), ("becher", None), ("fiole", "jaune"),
            ("bocal", "sel"), ("fiole", "menthe")]
    for i, z in enumerate((1.56 + 0.0175, 2.10 + 0.0175)):
        for j, (forme, cont) in enumerate(rang if i == 0 else rang[::-1]):
            x = -1.05 + j * 0.35
            p = (x, y - 0.15, z)
            if forme == "bocal":
                for me in (me_bocal, contenus[cont], me_couv):
                    ob = W.instance(f"Etagere_obj_{k}", me, p, col="Mobilier")
                    ob.visible_shadow = me is not me_bocal
                    k += 1
            elif forme == "fiole":
                for me in (me_fiole, liq[cont]):
                    ob = W.instance(f"Etagere_obj_{k}", me, p, col="Mobilier")
                    ob.visible_shadow = me is not me_fiole
                    k += 1
            else:
                for me in (me_becher, me_liq_b):
                    ob = W.instance(f"Etagere_obj_{k}", me, p, col="Mobilier")
                    ob.visible_shadow = me is not me_becher
                    k += 1


# ---------------------------------------------------------------- groupes, collisions, depart

def etape_web():
    W.grouper("oeuvre_plastique_mangeable", (X1, YO, 0), ETAT["groupe1"])
    W.grouper("oeuvre_batterie_sel", (X2, YO, 0), ETAT["groupe2"])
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
    d.rotation_euler = (0, 0, 0)        # regarde vers +Y (le fond de la salle) ; -Z en glTF
    d["hauteur_yeux"] = 1.6
    K.lier(d, "Web")
    # collisions : murs (boites d'origine), socles, cartels, bancs, etagere basse
    C.collisions_murs()
    for oe in REELLES:
        centre, taille = oe["vitrine_col"]
        W.collision("col_vitrine_" + oe["court"], centre, taille)
    W.collision("col_socle_plastique", (X1, YO, SOCLE[2] / 2), SOCLE)
    W.collision("col_socle_batterie", (X2, YO, SOCLE[2] / 2), SOCLE)
    for i in range(2):
        x, y, a = ETAT[f"cartel{i}"]
        ob = W.collision(f"col_cartel_{i + 1}", (x, y + 0.05, 0.44), (1.56, 0.86, 0.88))
        ob.rotation_euler = (0, 0, a)
    for nom, x in (("gauche", -XM + 0.55), ("droit", XM - 0.55)):
        W.collision("col_banc_" + nom, (x, -8.4, 0.45), (0.65, 1.85, 0.9))
    W.collision("col_paillasse", *ETAT["col_paillasse"])
    W.collision("col_sol", (0, 0, -0.05), (SPEC.largeur, SPEC.profondeur, 0.1))


# ---------------------------------------------------------------- lumieres et cameras

def etape_lumieres():
    m = ETAT["m"]
    neutre, chaud = (1.0, 0.92, 0.82), (1.0, 0.80, 0.60)

    def spot(nom, pos, cible, w, angle, coul=neutre, flou=0.6, rayon=0.06, boitier=True):
        return K.projecteur("L_" + nom, pos, cible, w, angle, coul, flou, rayon, m if boitier else None, H)

    c1 = ETAT["cible_plastique"]
    a = ETAT["ampoule"]
    # cles : projecteurs sur rail, de face et de trois quarts
    spot("Cle_plastique", (X1 + 1.25, YO - 2.6, H - 0.40), (c1.x - 0.05, c1.y, ZS + 0.12), 420, 28, neutre, 0.55)
    spot("Cle_batterie", (X2 - 1.30, YO - 2.6, H - 0.40), (X2 - 0.1, YO + 0.05, ZS + 0.22), 300, 28, neutre, 0.55)
    spot("Contre_plastique", (X1 - 0.6, YO + 2.6, H - 0.40), (X1, YO, ZS + 0.2), 220, 34, chaud, 0.7)
    spot("Contre_batterie", (X2 + 0.6, YO + 2.6, H - 0.40), (X2, YO, ZS + 0.2), 220, 34, chaud, 0.7)
    # cartels
    for i in range(2):
        x, y, ang = ETAT[f"cartel{i}"]
        cible = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(ang, 4, "Z") @ Vector((0, 0, 0.58))
        src = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(ang, 4, "Z") @ Vector((0, -1.6, H - 0.40))
        spot(f"Cartel_{i + 1}", tuple(src), tuple(cible), 160, 26, neutre, 0.7)
    # mur du fond (titre) et panneau de gauche
    for s in (-1, 1):
        spot(f"Fond_{'g' if s < 0 else 'd'}", (s * 2.3, YF - 2.0, H - 0.40), (s * 2.3, YF, 2.4), 240, 70, chaud, 0.9)
    for oe in REELLES:
        u = oe["u"] + DECALAGE_CARTEL / 2
        spot("Reel_" + oe["court"], (-XM + 2.1, u, H - 0.40), (-XM, u, 1.5), 240, 56, neutre, 0.85)
    spot("Oups", (XM - 2.2, -4.0, H - 0.40), (XM, -4.0, 2.4), 140, 50, chaud, 0.9)
    # ampoule de la batterie
    li = bpy.data.lights.new("L_Ampoule_batterie", "POINT")
    li.energy = 30
    li.color = (1.0, 0.62, 0.30)
    li.shadow_soft_size = 0.02
    ob = bpy.data.objects.new("L_Ampoule_batterie", li)
    ob.location = a + Vector((0, 0, 0.01))
    K.lier(ob, "Lumieres")
    # dalles du plafond : eclairage general doux
    for i, yy in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        K.lumiere_surface(f"L_Dalle_{i}", (0, yy, H - 0.06), (0, yy, 0), 180, 2.4, (1.0, 0.90, 0.78), 0.58)


def etape_cameras():
    sc = bpy.context.scene
    cam = K.camera("Cam_ensemble", (0.0, -9.6, 2.0), (0.0, 2.0), 18.0, 3.1)
    for oe in REELLES:
        u = oe["u"] + DECALAGE_CARTEL / 2
        K.camera("Cam_piece_" + oe["court"], (-XM + 2.9, u - 0.35, 1.55), (-XM, u), 30.0, 1.45)
    # de face, derriere le cartel : l'oeuvre et son cartel lisible dans la meme image
    K.camera("Cam_piece", (X2, YO - 4.0, 1.55), (X2, YO), 24.0, 1.0)
    K.camera("Cam_piece_plastique", (X1, YO - 4.0, 1.55), (X1, YO), 24.0, 1.0)
    sc.camera = cam


def etape_finitions():
    W.basse_resolution_textes(3)
    W.appliquer_tuiles()
    fautes = W.verifier_materiaux()
    print("MATERIAUX non exportables :", fautes or "aucun", flush=True)


ETAPES = [etape_materiaux, etape_architecture, etape_reelles, etape_plastique, etape_batterie,
          etape_mobilier, etape_web, etape_lumieres, etape_cameras, etape_finitions]


# ---------------------------------------------------------------- json

def ecrire_json(tris, taille):
    alt = {
        "oeuvre_plastique_mangeable": (
            "Sur un socle clair, une grande boîte de laboratoire ronde en verre, remplie de gélose ambrée. "
            "Derrière, une tasse blanche renversée, ouverture tournée vers le visiteur, garde un fond de café ; "
            "sa lèvre repose sur le bord de la boîte et un dernier filet de café coule jusqu'à une tache brune "
            "sur la gélose. Couchée dans la boîte, une bouteille en plastique transparente est trouée de "
            "morsures aux bords grignotés et son fond a disparu ; de petites colonies de bactéries "
            "vertes et orange, en gouttes brillantes, sont posées près des trous et sur la tache de café. À "
            "gauche, quelques éclats de plastique transparent légèrement bleuté, détachés de la bouteille, "
            "et plus loin le bouchon bleu."),
        "oeuvre_batterie_sel": (
            "Sur un socle clair, une casserole en inox brillant posée sur une plaque de cuisson noire déborde "
            "de spaghettis, crus en éventail et cuits par-dessus le bord. Une croûte de cristaux de sel blancs "
            "et translucides, cubes et prismes de toutes tailles, couvre le bord et coule le long de la casserole ; une flaque de sel granuleux s'étale "
            "sur la plaque. Deux électrodes, cuivre marqué plus et zinc marqué moins, trempent dans l'eau ; leurs "
            "câbles rouge et noir allument une grosse ampoule posée sur un bloc de bois. Devant, une jauge de "
            "batterie verte affiche 100 % et quelques spaghettis crus attendent à plat. Entre la casserole "
            "et l'ampoule, une grande salière en verre pleine de sel et un petit tas de sel renversé."),
    }
    alt.update({
        "oeuvre_chenille_plastique": (
            "Dans une vitrine murale, devant un morceau de cadre de ruche aux alvéoles de cire dorée, un sac "
            "plastique translucide est percé de trous sombres. Trois petites chenilles crème à tête brune rampent "
            "sur le sac, près des trous."),
        "oeuvre_enzyme_pet": (
            "Dans une vitrine murale, une petite bouteille en plastique transparent à bouchon bleu se dresse sur un "
            "pied de bois. Quatre rubans colorés, vert menthe, moutarde, orange et bleu, s'enroulent autour d'elle "
            "comme une maquette de protéine qui l'enserre."),
    })
    oeuvres = [C.oeuvre_json(oe, alt[oe["id"]], W.vers_gltf) for oe in TOUTES]
    lumieres = []
    for ob in bpy.data.objects:
        if ob.type != "LIGHT" or ob.name.startswith("L_sas"):
            continue
        li = ob.data
        pos = W.vers_gltf(ob.matrix_world.translation)
        d = ob.matrix_world.to_3x3() @ Vector((0, 0, -1))
        cible = W.vers_gltf(ob.matrix_world.translation + d * 3.0)
        coul = "#%02x%02x%02x" % tuple(int(round(255 * min(1, max(0, c)) ** (1 / 2.2))) for c in li.color)
        # intensite = W / 4pi (equivalent visuel du rendu Cycles), lue telle quelle par le site
        e = {"nom": ob.name, "couleur": coul, "position": pos, "intensite": round(li.energy / (4 * math.pi), 2),
             "watts_cycles": round(li.energy, 1)}
        if li.type == "SPOT":
            e.update(type="spot", cible=cible, angle=round(li.spot_size, 3), penombre=round(li.spot_blend, 2),
                     ombre=ob.name.startswith("L_Cle"))
        else:
            # dalles du plafond (surfaces dans Cycles) : points equivalents pour le site
            e.update(type="point")
        lumieres.append(e)
    # jeu reduit pour le site : 6 lumieres temps reel, 2 avec ombres ; le reste est porte par les
    # materiaux emissifs du .glb (dalles, suspensions, ampoule, liseres) et l'hemisphere du site
    par_nom = {e["nom"]: e for e in lumieres}

    def fusion(nom, noms):
        pts = [par_nom[n] for n in noms]
        p = [round(sum(x["position"][k] for x in pts) / len(pts), 3) for k in range(3)]
        p[1] = round(p[1] - 0.4, 3)
        return {"nom": nom, "type": "point", "couleur": pts[0]["couleur"], "position": p,
                "intensite": round(sum(x["intensite"] for x in pts), 2), "ombre": False,
                "remplace": noms}

    web = [dict(par_nom["L_Cle_plastique"]), dict(par_nom["L_Cle_batterie"]),
           fusion("Plafond_avant", ["L_Dalle_0", "L_Dalle_1", "L_Dalle_2"]),
           fusion("Plafond_arriere", ["L_Dalle_3", "L_Dalle_4", "L_Dalle_5"]),
           dict(par_nom["L_Fond_g"], nom="Mur_du_fond", position=[0.0, par_nom["L_Fond_g"]["position"][1],
                                                                   par_nom["L_Fond_g"]["position"][2]],
                cible=[0.0, 2.4, -YF], angle=2.2, intensite=round(par_nom["L_Fond_g"]["intensite"] * 2, 2),
                ombre=False),
           dict(par_nom["L_Ampoule_batterie"], intensite=4.0)]
    lumieres_cycles = lumieres
    lumieres = web
    d = bpy.data.objects["depart_visiteur"]
    donnees = {
        "salle": "Les Hasards Heureux",
        "theme": "Découvertes accidentelles, de 2017 à 2038",
        "mention_fiction": "Jusqu'en 2026 : faits réels, avec leur source. Après 2026 : découvertes imaginées.",
        "fichier": "hasards_heureux.glb",
        "gabarit": C.GABARIT,
        "entree": {"noeud": "entree_salle", "largeur": C.LARGEUR_ENTREE, "hauteur": C.HAUTEUR_ENTREE},
        "unites": "mètres, Y vers le haut (glTF)",
        "repere": "gltf",
        "triangles": tris, "taille_octets": taille,
        "depart": {"noeud": "depart_visiteur", "position": W.vers_gltf(d.location),
                   "cible": W.vers_gltf((0.0, YO, 1.0)), "hauteur_yeux": 1.6,
                   "regard": "vers -Z (fond de la salle, titre et oeuvres)"},
        "oeuvres": oeuvres,
        "lumieres": lumieres,
        "lumieres_cycles_reference": lumieres_cycles,
        "collisions": {"prefixe": "col_", "note": "boîtes simples, à masquer à l'affichage (extras.collision = 1)"},
        "rendu_threejs": {
            "conseil": ("6 lumières temps réel au maximum (liste 'lumieres'), dont 2 avec ombres (les spots "
                        "'ombre': true sur les oeuvres). Le .glb ne contient aucune lumière. Intensités = W/4π du "
                        "rendu Cycles ; les quatre dalles du plafond sont regroupées en deux points. Suspensions, "
                        "dalles, ampoule et liserés restent visibles par leurs matériaux émissifs ; un léger bloom "
                        "les met en valeur. 'lumieres_cycles_reference' (non lue par le site) liste toutes les "
                        "lumières du rendu Cycles. Pas de lightmap : les textures sont répétées (tuiles), un "
                        "précalcul demanderait un second jeu d'UV et un chargeur dédié."),
            "renderer": {"toneMapping": "AgXToneMapping", "toneMappingExposure": 1.0,
                         "outputColorSpace": "SRGBColorSpace"},
            "ambiance": {"type": "HemisphereLight", "ciel": "#fff1dc", "sol": "#b8664a", "intensite": 0.35},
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
    print("DOUBLE FACE", C.double_face(), "materiaux", flush=True)
    taille = W.exporter_glb(GLB)
    ecrire_json(tris, taille)
    print(f"EXPORT {GLB} | triangles {tris} | {taille / 1e6:.2f} Mo | {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
