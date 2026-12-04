"""Salle "Les Collectifs" (reussites collectives, ouvertes et citoyennes, 2012 a 2040).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/salle_collectifs.py
Produit : salles/collectifs.blend, web/collectifs.glb, web/collectifs.json.
Gabarit nef-15x20 (scripts/commun.py, scripts/salle_type.py). Ambiance de serre et de maison commune : murs vert
sauge, parquet clair, jardinieres, mur des contributions en hexagones colores, baies sur une foret.
"""
import math
import os
import sys

from mathutils import Vector  # noqa: F401

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import salle_type as T  # noqa: E402
from salle_type import C, K, W  # noqa: E402

lin = W.lin


def materiaux():
    m = {}
    m["mur"] = W.mat_asset("Mur_sauge", "plastered_wall_04", 1.5, couleur=lin((112, 140, 100)), contraste=1.2,
                           rug=(0.42, 0.95), normale=2.4)
    m["plafond"] = W.mat_asset("Plafond_lin", "plastered_wall_04", 1.5, couleur=lin((214, 206, 186)), contraste=1.1,
                               rug=(0.5, 0.97), normale=2.0)
    sol = W.textures_carrelage("Parquet_clair", 2.4, 2, 12, [lin((196, 160, 116)), lin((178, 140, 98)),
                                                             lin((206, 172, 128))], joint_m=0.003,
                               joint_coul=lin((110, 84, 60)), rug_carreau=(0.35, 0.6), rug_joint=0.9, bombe=0.0005,
                               taille=1024, variation=0.06)
    m["sol"] = W.mat_web("Parquet_clair", cartes=sol, tuile=2.4, normale=1.0)
    m["socle"] = W.mat_asset("Socle_bois", "fine_grained_wood", 0.7, luminance=0.22, saturation=1.0,
                             rug=(0.35, 0.6), normale=0.5)
    m["bois"] = W.mat_asset("Bois_chene", "fine_grained_wood", 0.6, luminance=0.18, saturation=1.05,
                            rug=(0.32, 0.6), normale=0.6)
    m["metal"] = W.mat_asset("Metal_vert", "concrete_floor_02", 0.6, couleur=(0.05, 0.07, 0.05), contraste=0.25,
                             rug=(0.32, 0.55), metal=1.0, avec_normale=False, taille=512)
    m["lisere"] = W.mat_web("Lisere_lime", (0.03, 0.04, 0.01), 0.5, emission=lin((212, 240, 107)), force=1.6)
    m["cartel"] = W.mat_asset("Cartel_papier", "plastered_wall_04", 1.0, couleur=lin((244, 238, 222)),
                              contraste=0.12, rug=(0.6, 0.8), normale=0.25, taille=512)
    m["encre"] = W.mat_web("Encre", (0.015, 0.02, 0.012), 0.55)
    m["panneau"] = W.mat_web("Retrait_sombre", (0.015, 0.02, 0.015), 0.6)
    m["bandeau"] = W.mat_web("Bandeau_foret", lin((60, 110, 60)), 0.35)
    m["bandeau_texte"] = W.mat_web("Texte_creme", lin((250, 246, 232)), 0.5)
    m["texte"] = W.mat_web("Texte_creme_lum", lin((246, 240, 220)), 0.5, emission=lin((246, 240, 220)), force=0.45)
    m["dalle"] = W.mat_web("Dalle_jour", (0.9, 0.92, 0.9), 0.5, emission=(0.95, 0.98, 1.0), force=3.5)
    o = {}
    o["vitre"] = W.mat_web("Vitre_murale", (0.0, 0.0, 0.0), 0.04, alpha=0.10)
    o["vitre_toit"] = W.mat_web("Vitre_toiture", (0.70, 0.80, 0.86), 0.05, alpha=0.30)
    o["abat"] = W.mat_web("Abat_jour", lin((90, 130, 70)), 0.45)
    o["facade"] = W.mat_web("Facade", lin((240, 232, 214)), 0.7)
    o["toit"] = W.mat_web("Tuile", lin((160, 70, 50)), 0.6)
    o["solaire"] = W.mat_web("Panneau_solaire", lin((36, 60, 120)), 0.2, 0.3)
    o["cable"] = W.mat_web("Cable_lumiere", (0.4, 0.3, 0.0), 0.4, emission=lin((255, 210, 60)), force=4.0)
    o["borne"] = W.mat_web("Borne", lin((90, 96, 100)), 0.35, 0.6)
    o["pages"] = W.mat_web("Pages", lin((240, 232, 210)), 0.7)
    o["couverture"] = W.mat_web("Couverture", lin((110, 70, 40)), 0.5)
    o["holo"] = W.mat_web("Hologramme", (0.0, 0.1, 0.2), 0.3, emission=lin((90, 190, 255)), force=4.0)
    o["terre"] = W.mat_asset("Terre", "dark_rock", 0.5, couleur=lin((86, 60, 40)), contraste=0.5, rug=(0.7, 0.95),
                             normale=1.0, taille=512)
    o["tronc"] = W.mat_web("Tronc", lin((96, 66, 42)), 0.8)
    o["feuillage"] = [W.mat_web(f"Feuillage_{i}", lin(c), 0.7) for i, c in
                      enumerate(((70, 130, 60), (96, 150, 70), (60, 110, 70), (120, 160, 80)))]
    o["acier"] = W.mat_web("Acier", (0.7, 0.7, 0.72), 0.25, 1.0)
    o["noir"] = W.mat_web("Noir", (0.01, 0.01, 0.012), 0.6)
    o["traces"] = [W.mat_web(f"Trace_{i}", (0.1, 0.1, 0.1), 0.3, emission=lin(c), force=5.0)
                   for i, c in enumerate(((255, 220, 80), (90, 200, 255), (255, 110, 90)))]
    o["anneaux"] = [W.mat_web(f"Detecteur_{i}", lin(c), 0.4, 0.3)
                    for i, c in enumerate(((60, 120, 200), (200, 160, 60), (160, 60, 60), (120, 120, 130)))]
    o["ocean"] = W.mat_web("Ocean", lin((40, 90, 170)), 0.3)
    o["continent"] = W.mat_web("Continent", lin((90, 160, 80)), 0.6)
    o["or"] = W.mat_web("Or_miroir", (1.0, 0.78, 0.36), 0.12, 1.0)
    o["bouclier"] = W.mat_web("Bouclier_thermique", lin((176, 150, 200)), 0.3, 0.5)
    o["hexa"] = [W.mat_web(f"Hexa_{i}", lin(c), 0.5) for i, c in
                 enumerate(((230, 120, 80), (240, 200, 90), (110, 180, 120), (90, 150, 210), (190, 120, 190),
                            (240, 240, 230)))]
    o["pot"] = W.mat_web("Jardiniere", lin((180, 100, 70)), 0.7)
    return m, o


def _sphere(nom, c, r, mat, n=24, ecrase=1.0):
    prof = [(r * math.sin(math.pi * k / 12), c[2] - r * ecrase * math.cos(math.pi * k / 12)) for k in range(13)]
    prof[0], prof[-1] = (0, prof[0][1]), (0, prof[-1][1])
    return W.tour(nom, prof, mat, n, (c[0], c[1], 0), col="Oeuvres")


# ---------------------------------------------------------------- oeuvres imaginees

def reseau(nom, m, o):
    """Quatre maisons a panneaux solaires en cercle, reliees par des cables lumineux a une borne centrale."""
    objs = [K.cylindre(nom + "_borne", (0, 0, 0), (0, 0, 0.32), 0.05, o["borne"], n=16, col="Oeuvres"),
            K.cylindre(nom + "_borne_tete", (0, 0, 0.32), (0, 0, 0.36), 0.07, o["cable"], n=16, col="Oeuvres")]
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        x, y = 0.5 * math.cos(a), 0.42 * math.sin(a)
        objs.append(K.boite(f"{nom}_maison{k}", (0.2, 0.2, 0.16), (x, y, 0.08), o["facade"], 0.006, rot=(0, 0, a),
                            col="Oeuvres"))
        objs.append(K.cylindre(f"{nom}_toit{k}", (x, y, 0.16), (x, y, 0.27), 0.16, o["toit"], r2=0.01, n=4,
                               col="Oeuvres"))
        # champ solaire au pied de chaque maison, sur un petit chevalet
        px_, py_ = x * 1.38, y * 1.38
        objs.append(K.boite(f"{nom}_panneau{k}", (0.14, 0.09, 0.008), (px_, py_, 0.07), o["solaire"],
                            rot=(0.5, 0, a + math.pi / 2), col="Oeuvres"))
        objs.append(K.cylindre(f"{nom}_pied_panneau{k}", (px_, py_, 0.0), (px_, py_, 0.065), 0.006, o["borne"], n=8,
                               col="Oeuvres"))
        objs.append(K.tube(f"{nom}_cable{k}", [(x * 0.8, y * 0.8, 0.02), (x * 0.4, y * 0.4, 0.05), (0, 0, 0.1)], 0.012,
                           o["cable"], col="Oeuvres"))
    return objs


def encyclopedie(nom, m, o):
    """Livre ouvert ; au-dessus, un globe d'hologramme fait de meridiens et de paralleles lumineux."""
    objs = []
    for s in (-1, 1):
        objs.append(K.boite(f"{nom}_couv{s}", (0.36, 0.46, 0.02), (s * 0.18, 0, 0.03), o["couverture"], 0.005,
                            rot=(0, s * 0.12, 0), col="Oeuvres"))
        objs.append(K.boite(f"{nom}_pages{s}", (0.33, 0.42, 0.04), (s * 0.17, 0, 0.06), o["pages"], 0.004,
                            rot=(0, s * 0.12, 0), col="Oeuvres"))
    zc, r = 0.68, 0.28
    for k in range(6):
        a = math.pi * k / 6
        pts = [(r * math.sin(t * math.pi / 16) * math.cos(a), r * math.sin(t * math.pi / 16) * math.sin(a),
                zc + r * math.cos(t * math.pi / 16)) for t in range(33)]
        objs.append(K.tube(f"{nom}_meridien{k}", pts, 0.005, o["holo"], col="Oeuvres"))
    for k in range(1, 6):
        z = zc + r * math.cos(math.pi * k / 6)
        rr = r * math.sin(math.pi * k / 6)
        pts = [(rr * math.cos(2 * math.pi * t / 32), rr * math.sin(2 * math.pi * t / 32), z) for t in range(32)]
        objs.append(K.tube(f"{nom}_parallele{k}", pts, 0.005, o["holo"], col="Oeuvres", cyclique=True))
    anneau = [((r + 0.08) * math.cos(2 * math.pi * t / 40), (r + 0.08) * math.sin(2 * math.pi * t / 40) * 0.35,
               zc + (r + 0.08) * math.sin(2 * math.pi * t / 40) * 0.2) for t in range(40)]
    objs.append(K.tube(nom + "_anneau", anneau, 0.008, o["holo"], col="Oeuvres", cyclique=True))
    objs.append(K.cylindre(nom + "_faisceau", (0, 0, 0.09), (0, 0, zc - r), 0.03, o["holo"], r2=0.004, n=16,
                           col="Oeuvres"))
    return objs


def replantation(nom, m, o):
    """Butte de terre portant cinq arbres de tailles differentes et une petite pelle plantee."""
    objs = [W.tour(nom + "_butte", [(0, 0), (0.95, 0), (0.85, 0.06), (0.5, 0.16), (0, 0.2)], o["terre"], 48,
                   col="Oeuvres")]
    arbres = ((-0.58, -0.12, 0.5), (0.0, 0.18, 0.85), (0.6, -0.08, 0.6), (-0.42, 0.58, 0.42), (0.46, 0.6, 0.45))
    for k, (x, y, h) in enumerate(arbres):
        z0 = 0.2 - 0.08 * (x * x + y * y)
        objs.append(K.cylindre(f"{nom}_tronc{k}", (x, y, z0 - 0.02), (x, y, z0 + h * 0.55), 0.025 + 0.02 * h,
                               o["tronc"], r2=0.015, n=12, col="Oeuvres"))
        objs.append(_sphere(f"{nom}_feuillage{k}", (x, y, z0 + h * 0.75), 0.10 + 0.17 * h, o["feuillage"][k % 4],
                            ecrase=1.15))
    objs.append(K.cylindre(nom + "_manche", (0.62, -0.38, 0.1), (0.72, -0.45, 0.62), 0.012, m["bois"], n=8,
                           col="Oeuvres"))
    objs.append(K.boite(nom + "_pelle", (0.09, 0.01, 0.13), (0.61, -0.375, 0.08), o["acier"], 0.004,
                        rot=(0, -0.2, 0.6), col="Oeuvres"))
    return objs


# ---------------------------------------------------------------- oeuvres reelles

def higgs(nom, m, o):
    """Coupe de detecteur : anneaux concentriques sur fond noir, traces de particules lumineuses."""
    objs = [K.boite(nom + "_fond", (0.72, 0.02, 0.72), (0, 0.08, 0.45), o["noir"], col="Oeuvres")]
    for k, r in enumerate((0.33, 0.25, 0.16, 0.08)):
        pts = [(r * math.cos(2 * math.pi * t / 48), 0.06, 0.45 + r * math.sin(2 * math.pi * t / 48)) for t in range(48)]
        objs.append(K.tube(f"{nom}_anneau{k}", pts, 0.012 + 0.006 * k, o["anneaux"][k], col="Oeuvres", cyclique=True))
    for k, (a, l) in enumerate(((0.3, 0.33), (1.4, 0.28), (2.3, 0.33), (3.5, 0.2), (4.2, 0.33), (5.3, 0.25))):
        pts = [(l * t / 6 * math.cos(a + 0.05 * t), 0.045, 0.45 + l * t / 6 * math.sin(a + 0.05 * t)) for t in range(7)]
        objs.append(K.tube(f"{nom}_trace{k}", pts, 0.004, o["traces"][k % 3], col="Oeuvres"))
    objs.append(K.boite(nom + "_pied", (0.4, 0.12, 0.06), (0, 0.06, 0.03), m["bois"], 0.006, col="Oeuvres"))
    return objs


def accord(nom, m, o):
    """Globe terrestre sur son pied et, devant, le texte de l'accord avec un stylo."""
    objs = [K.cylindre(nom + "_pied", (0.12, 0.04, 0.0), (0.12, 0.04, 0.03), 0.09, m["bois"], n=24, col="Oeuvres"),
            K.cylindre(nom + "_tige", (0.12, 0.04, 0.03), (0.12, 0.04, 0.2), 0.012, m["metal"], n=10, col="Oeuvres"),
            _sphere(nom + "_globe", (0.12, 0.04, 0.42), 0.21, o["ocean"], n=32)]
    # continents : calottes a peine saillantes, posees sur la sphere (rayon 0,21)
    for k, (a, b, r) in enumerate(((4.4, 0.3, 0.085), (5.3, -0.25, 0.07), (3.9, -0.35, 0.06), (4.9, 0.55, 0.05))):
        n = (math.cos(b) * math.cos(a), math.cos(b) * math.sin(a), math.sin(b))
        ca = K.cylindre(f"{nom}_continent{k}", (0.12 + 0.198 * n[0], 0.04 + 0.198 * n[1], 0.42 + 0.198 * n[2]),
                        (0.12 + 0.214 * n[0], 0.04 + 0.214 * n[1], 0.42 + 0.214 * n[2]), r, o["continent"], r2=r * 0.8,
                        n=20, col="Oeuvres")
        objs.append(ca)
    objs.append(K.boite(nom + "_texte", (0.22, 0.30, 0.006), (-0.2, -0.05, 0.004), o["pages"], rot=(0, 0, 0.25),
                        col="Oeuvres"))
    objs.append(K.cylindre(nom + "_stylo", (-0.3, -0.12, 0.012), (-0.12, -0.02, 0.012), 0.008, o["noir"], n=10,
                           col="Oeuvres"))
    return objs


def webb(nom, m, o):
    """Miroir de 18 hexagones dores au-dessus d'un bouclier thermique violet en losange."""
    objs = []
    for k in range(5):
        objs.append(K.boite(f"{nom}_bouclier{k}", (0.70 - 0.05 * k, 0.40 - 0.03 * k, 0.006), (0, 0, 0.12 + 0.025 * k),
                            o["bouclier"], rot=(0, 0, math.pi / 4), col="Oeuvres"))
    objs.append(K.cylindre(nom + "_mat", (0, 0.05, 0.0), (0, 0.05, 0.3), 0.02, o["acier"], n=10, col="Oeuvres"))
    for k in range(4):              # pieds du pare-soleil jusqu'au plancher de la vitrine
        a = math.pi / 4 + k * math.pi / 2
        objs.append(K.cylindre(f"{nom}_pied{k}", (0.16 * math.cos(a), 0.10 * math.sin(a), 0.0),
                               (0.16 * math.cos(a), 0.10 * math.sin(a), 0.12), 0.008, o["acier"], n=8, col="Oeuvres"))
    r = 0.062
    centres = []
    for q in range(-2, 3):
        for rr in range(-2, 3):
            if abs(q + rr) <= 2 and (q, rr) != (0, 0):
                centres.append((r * 1.75 * (q + rr / 2), r * 1.52 * rr))
    for k, (x, z) in enumerate(centres[:18]):
        objs.append(K.cylindre(f"{nom}_hexa{k}", (x, 0.06, 0.55 + z), (x, 0.045, 0.55 + z), r, o["or"], n=6,
                               col="Oeuvres"))
    objs.append(K.cylindre(nom + "_secondaire", (0, -0.20, 0.55), (0, -0.215, 0.55), 0.03, o["or"], n=12,
                           col="Oeuvres"))
    for s in (-1, 0, 1):
        objs.append(K.cylindre(f"{nom}_bras{s}", (s * 0.16, 0.04, 0.55 - (0.25 if s == 0 else -0.05)),
                               (0, -0.20, 0.55), 0.004, o["acier"], n=6, col="Oeuvres"))
    return objs


# ---------------------------------------------------------------- decor

def decor(s, m, o):
    """Jardinieres le long du mur droit et mur des contributions en hexagones colores."""
    XM, YF = s.largeur / 2, s.profondeur / 2
    col = []
    for k, y in enumerate((-7.2, -4.0, 6.8)):
        W.tour(f"Jardiniere{k}", [(0, 0), (0.42, 0), (0.5, 0.55), (0.46, 0.58), (0, 0.5)], o["pot"], 32,
               (XM - 0.7, y, 0), col="Mobilier")
        for j in range(5):
            a = 2 * math.pi * j / 5
            _sphere(f"Plante{k}_{j}", (XM - 0.7 + 0.18 * math.cos(a), y + 0.18 * math.sin(a), 0.85 + 0.1 * (j % 2)),
                    0.26, o["feuillage"][(j + k) % 4], n=16, ecrase=1.2)
        col.append(((XM - 0.7, y, 0.6), (1.1, 1.1, 1.2)))
    # mur des contributions : chaque hexagone est l'apport d'un visiteur
    yc, zc = 1.6, 2.6
    rot = (0, math.pi / 2, 0)
    r = 0.16
    k = 0
    for q in range(-9, 10):
        for rr in range(-5, 6):
            y = yc + r * 1.75 * (q + (rr % 2) / 2)
            z = zc + r * 1.52 * rr
            if abs(y - yc) > 3.0 or not 1.4 < z < 3.9 or (q * 7 + rr * 3) % 5 == 0:
                continue
            K.cylindre(f"Contribution{k}", (XM - 0.01, y, z), (XM - 0.035, y, z), r * 0.92, o["hexa"][(q * 3 + rr) % 6],
                       n=6, col="Mobilier")
            k += 1
    K.texte("Contributions_titre", "Ensemble, on va plus loin", 0.22, (XM - 0.04, yc, 4.25), m["texte"],
            rot=(math.pi / 2, 0, -math.pi / 2), relief=0.01, col="Mobilier")
    return col


CFG = {
    "id": "collectifs", "nom": "Les Collectifs", "genere": "_genere_collectifs",
    "theme": "Réussites collectives, ouvertes et citoyennes, de 2012 à 2040",
    "sous_titre": "Réussites collectives, ouvertes et citoyennes  ·  2012 → 2040",
    "mot_fiction": "réussites imaginées", "mention_cartel": "RÉUSSITE IMAGINÉE", "mention_json": "Réussite imaginée",
    "volume": {"serre": 2.6, "suspensions": [(-3.3, -1.2), (3.3, -1.2)]},
    "materiaux": materiaux, "decor": decor,
    "lumieres": lambda spot, hz: spot("Contributions", (7.5 - 2.6, 1.6, hz), (7.5, 1.6, 2.6), 320, 70,
                                      (1.0, 0.95, 0.85), 0.9),
    "fenetres": {"baies": [(-5.0, 3.0), (5.0, 3.0)], "z0": 0.9, "z1": 5.3, "meneaux": (2, 3), "cadre": "bois",
                 "ciel": ((120, 180, 240), (226, 240, 236), (60, 90, 50), (50, 96, 56)), "graine": 11,
                 "relief_haut": 0.4, "force": 1.5},
    "imaginees": [
        {"id": "oeuvre_reseau_electrique_citoyen", "court": "reseau_citoyen", "annee": 2032,
         "titre": "Le Réseau Électrique Citoyen", "pos": (-3.2, -1.2), "hauteur": 0.4, "construire": reseau,
         "cartel": ("Des milliers de voisins relient leurs toits solaires et partagent le courant selon les besoins. "
                    "Les plans, ouverts à tous, sont recopiés de village en village."),
         "alt": ("Sur un socle de chêne, quatre petites maisons blanches aux toits rouges pointus, portant chacune un "
                 "panneau solaire bleu, disposées en cercle. Des câbles jaunes lumineux les relient à une borne "
                 "grise centrale.")},
        {"id": "oeuvre_encyclopedie_holographique_libre", "court": "encyclopedie", "annee": 2039,
         "titre": "L'Encyclopédie Holographique Libre", "pos": (3.2, -1.2), "hauteur": 1.0,
         "construire": encyclopedie,
         "cartel": ("Écrite et corrigée par des millions de bénévoles, elle fait apparaître chaque savoir en volume. "
                    "Elle est gratuite, dans toutes les langues, y compris les langues des signes."),
         "alt": ("Sur un socle de chêne, un grand livre ouvert à couverture brune. Au-dessus flotte un globe bleu "
                 "lumineux fait de méridiens et de parallèles, entouré d'un anneau incliné, relié au livre par un "
                 "fin faisceau.")},
        {"id": "oeuvre_grande_replantation", "court": "replantation", "annee": 2040,
         "titre": "La Grande Replantation", "pos": (0.0, 4.6), "hauteur": 1.2, "socle": (2.4, 1.8, 0.5),
         "construire": replantation,
         "cartel": ("En une saison, des habitants de tous âges plantent un milliard d'arbres choisis avec les "
                    "forestiers. Chacun veille ensuite sur sa parcelle."),
         "alt": ("Sur un large socle de chêne, une butte de terre porte cinq arbres de tailles différentes, aux "
                 "troncs bruns et aux feuillages ronds de plusieurs verts. Une petite pelle est plantée sur le "
                 "côté.")},
    ],
    "reelles": [
        {"id": "oeuvre_boson_higgs", "court": "boson_higgs", "annee": 2012, "reel": True, "mur": "gauche", "u": -6.8,
         "titre": "Le Boson de Higgs", "construire": higgs,
         "cartel": ("Le boson de Higgs est trouvé par des milliers de chercheurs de dizaines de pays. Le CERN "
                    "l'annonce le 4 juillet 2012.\nSource : annonce du CERN, 4 juillet 2012."),
         "source": "annonce du CERN, 4 juillet 2012",
         "alt": ("Dans une vitrine murale, sur un fond noir, quatre anneaux concentriques bleu, or, rouge et gris "
                 "figurent la coupe d'un détecteur ; des traces fines jaunes, bleues et rouges jaillissent du centre "
                 "en courbes.")},
        {"id": "oeuvre_accord_paris", "court": "accord_paris", "annee": 2015, "reel": True, "mur": "gauche", "u": -3.8,
         "titre": "L'Accord de Paris", "construire": accord,
         "cartel": ("L'Accord de Paris sur le climat est adopté par les 196 parties de la COP21, le 12 décembre "
                    "2015.\nSource : COP21, 12 décembre 2015."),
         "source": "COP21, 12 décembre 2015",
         "alt": ("Dans une vitrine murale, un globe terrestre bleu aux continents verts sur un pied de bois. Devant "
                 "lui, une feuille de texte posée à plat et un stylo noir.")},
        {"id": "oeuvre_telescope_webb", "court": "telescope_webb", "annee": 2022, "reel": True, "mur": "gauche",
         "u": -0.8, "titre": "Le Télescope James Webb", "construire": webb,
         "cartel": ("Les premières images du télescope spatial James Webb sont publiées le 12 juillet 2022."
                    "\nSource : NASA, ESA, ASC, 12 juillet 2022."),
         "source": "NASA, ESA, ASC, 12 juillet 2022",
         "alt": ("Dans une vitrine murale, une maquette de télescope : un miroir fait de dix-huit hexagones dorés "
                 "assemblés en nid d'abeille, dressé au-dessus de cinq voiles violettes superposées en losange, avec "
                 "un petit miroir rond tenu devant par trois tiges.")},
    ],
    "ambiance": {"type": "HemisphereLight", "ciel": "#eef6ee", "sol": "#5a4a36", "intensite": 0.5},
}


if __name__ == "__main__":
    T.construire(CFG)
