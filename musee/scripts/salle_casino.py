"""Salle "Le Casino du Futur" (jeux et intelligences artificielles, 2011 a 2046 ; defi CGI).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/salle_casino.py
Produit : salles/casino_futur.blend, web/casino_futur.glb, web/casino_futur.json.
Gabarit nef-15x20 (scripts/commun.py, scripts/salle_type.py). Style casino : moquette rouge et or, feutre vert,
neons, lustres, baies sur la ville de nuit. On y joue avec des jetons fictifs, sans argent reel ; chaque jeu
affiche ses vraies chances de gain (les jeux jouables sont dans le site, tache T018).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import salle_type as T  # noqa: E402
from salle_type import C, K, W  # noqa: E402

lin = W.lin


def materiaux():
    m = {}
    m["mur"] = W.mat_asset("Mur_nuit", "plastered_wall_04", 1.5, couleur=lin((40, 26, 56)), contraste=1.2,
                           rug=(0.42, 0.95), normale=2.4)
    m["plafond"] = W.mat_asset("Plafond_noir", "plastered_wall_04", 1.5, couleur=lin((20, 14, 26)), contraste=1.1,
                               rug=(0.5, 0.97), normale=2.0)
    moquette = W.textures_carrelage("Moquette", 0.8, 4, 4, [lin((140, 24, 36)), lin((120, 18, 30)),
                                                            lin((150, 110, 40))], joint_m=0.012,
                                    joint_coul=lin((190, 140, 50)), rug_carreau=(0.85, 0.95), rug_joint=0.8,
                                    bombe=0.0, taille=1024, variation=0.08)
    m["sol"] = W.mat_web("Moquette_casino", cartes=moquette, tuile=0.8, normale=0.6)
    m["socle"] = W.mat_asset("Socle_laque", "fine_grained_wood", 0.7, luminance=0.04, saturation=1.0,
                             rug=(0.15, 0.3), normale=0.3)
    m["bois"] = W.mat_asset("Acajou", "fine_grained_wood", 0.6, luminance=0.09, saturation=1.25,
                            rug=(0.2, 0.45), normale=0.6)
    m["metal"] = W.mat_asset("Laiton", "concrete_floor_02", 0.5, couleur=(0.78, 0.56, 0.28), contraste=0.12,
                             rug=(0.18, 0.36), metal=1.0, avec_normale=False, taille=512)
    m["lisere"] = W.mat_web("Neon_rose", (0.05, 0.0, 0.03), 0.5, emission=lin((255, 70, 170)), force=3.0)
    m["cartel"] = W.mat_asset("Cartel_papier", "plastered_wall_04", 1.0, couleur=lin((246, 238, 220)),
                              contraste=0.12, rug=(0.6, 0.8), normale=0.25, taille=512)
    m["encre"] = W.mat_web("Encre", (0.02, 0.012, 0.02), 0.55)
    m["panneau"] = W.mat_web("Retrait_sombre", (0.02, 0.01, 0.025), 0.6)
    m["bandeau"] = W.mat_web("Bandeau_violet", lin((110, 40, 140)), 0.35)
    m["bandeau_texte"] = W.mat_web("Texte_creme", lin((252, 244, 230)), 0.5)
    m["texte"] = W.mat_web("Texte_neon", lin((255, 214, 120)), 0.4, emission=lin((255, 200, 90)), force=2.5)
    m["dalle"] = W.mat_web("Dalle_ambre", (0.9, 0.8, 0.6), 0.5, emission=(1.0, 0.78, 0.5), force=2.5)
    o = {}
    o["vitre"] = W.mat_web("Vitre_murale", (0.0, 0.0, 0.0), 0.04, alpha=0.10)
    o["vitre_toit"] = W.mat_web("Vitre_toiture", (0.70, 0.80, 0.86), 0.05, alpha=0.30)
    o["velours"] = W.mat_web("Velours_rouge", lin((120, 14, 30)), 0.85, double=True)
    o["abat"] = W.mat_web("Abat_jour", lin((140, 30, 50)), 0.45)
    o["feutre"] = W.mat_asset("Feutre_vert", "plastered_wall_04", 0.4, couleur=lin((24, 100, 56)), contraste=0.3,
                              rug=(0.8, 0.95), normale=0.4, taille=512)
    o["rouge"] = W.mat_web("Laque_rouge", lin((200, 30, 40)), 0.2)
    o["or"] = W.mat_web("Or", (1.0, 0.77, 0.34), 0.2, 1.0)
    o["chrome"] = W.mat_web("Chrome", (0.85, 0.85, 0.86), 0.12, 1.0)
    o["noir"] = W.mat_web("Laque_noire", (0.012, 0.012, 0.014), 0.2)
    o["blanc"] = W.mat_web("Blanc_carte", lin((248, 246, 240)), 0.45)
    o["solaire"] = W.mat_web("Panneau_solaire", lin((30, 50, 110)), 0.2, 0.3)
    o["ecran"] = W.mat_web("Ecran_jeu", (0.05, 0.05, 0.1), 0.2, emission=lin((120, 200, 255)), force=2.5)
    o["ecran_jaune"] = W.mat_web("Ecran_jaune", (0.1, 0.08, 0.0), 0.2, emission=lin((255, 210, 80)), force=3.0)
    o["violet_lum"] = W.mat_web("Violet_quantique", (0.2, 0.05, 0.3), 0.1, emission=lin((190, 110, 255)), force=3.0,
                                alpha=0.55)
    o["mars"] = W.mat_web("Sable_martien", lin((186, 92, 52)), 0.9)
    o["meteo"] = [W.mat_web(f"Meteo_{i}", lin(c), 0.35) for i, c in
                  enumerate(((250, 200, 60), (80, 140, 220), (240, 244, 250), (150, 150, 160)))]
    o["jetons"] = [W.mat_web(f"Jeton_{i}", lin(c), 0.35) for i, c in
                   enumerate(((200, 40, 40), (40, 90, 200), (30, 140, 70), (240, 240, 236), (20, 20, 24)))]
    o["go_bois"] = W.mat_asset("Goban", "fine_grained_wood", 0.4, luminance=0.35, saturation=1.1,
                               rug=(0.35, 0.6), normale=0.4, taille=512)
    o["encre"] = m["encre"]
    o["lustre"] = W.mat_web("Lustre", (1.0, 0.9, 0.7), 0.1, emission=lin((255, 226, 170)), force=4.0)
    o["cristal"] = W.mat_web("Cristal", (0.9, 0.95, 1.0), 0.03, alpha=0.35)
    return m, o


def _ecran_texte(nom, txt, taille, pos, mat):
    return K.texte(nom, txt, taille, pos, mat, col="Oeuvres")


# ---------------------------------------------------------------- jeux imagines (origine : dessus du socle)

def bandit(nom, m, o):
    """Machine a sous rouge et or, trois rouleaux soleil, levier, panneau solaire sur le toit, chances affichees."""
    objs = [K.boite(nom + "_caisse", (0.62, 0.48, 1.25), (0, 0, 0.625), o["rouge"], 0.03, col="Oeuvres"),
            K.boite(nom + "_fronton", (0.66, 0.5, 0.12), (0, 0, 1.31), o["or"], 0.02, col="Oeuvres"),
            K.boite(nom + "_solaire", (0.6, 0.42, 0.02), (0, 0.02, 1.43), o["solaire"], rot=(-0.35, 0, 0),
                    col="Oeuvres"),
            K.boite(nom + "_fenetre", (0.48, 0.02, 0.22), (0, -0.245, 0.88), o["noir"], 0.01, col="Oeuvres"),
            K.boite(nom + "_tablette", (0.6, 0.18, 0.04), (0, -0.30, 0.6), o["or"], 0.01, col="Oeuvres"),
            _ecran_texte(nom + "_chances", "Chances de gain : 1 sur 64", 0.034, (0, -0.252, 0.72), o["ecran_jaune"])]
    for k, x in enumerate((-0.15, 0.0, 0.15)):
        objs.append(K.cylindre(f"{nom}_rouleau{k}", (x - 0.06, -0.235, 0.88), (x + 0.06, -0.235, 0.88), 0.095,
                               o["blanc"], n=24, col="Oeuvres"))
        objs.append(K.cylindre(f"{nom}_soleil{k}", (x, -0.33, 0.88), (x, -0.335, 0.88), 0.035, o["ecran_jaune"], n=16,
                               col="Oeuvres"))
    objs.append(K.cylindre(nom + "_levier", (0.33, 0, 0.75), (0.40, 0, 1.15), 0.018, o["chrome"], n=10, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_boule", (0.40, 0, 1.15), (0.405, 0, 1.17), 0.05, o["rouge"], n=16, col="Oeuvres"))
    return objs


def poker(nom, m, o):
    """Table ronde de feutre vert ; une IA projette au-dessus les vraies chances de chaque main."""
    objs = [K.cylindre(nom + "_pied", (0, 0, 0), (0, 0, 0.72), 0.08, m["bois"], n=24, col="Oeuvres"),
            K.cylindre(nom + "_plateau", (0, 0, 0.72), (0, 0, 0.78), 0.62, m["bois"], n=48, col="Oeuvres"),
            K.cylindre(nom + "_feutre", (0, 0, 0.78), (0, 0, 0.785), 0.55, o["feutre"], n=48, col="Oeuvres")]
    for k in range(5):
        objs.append(K.boite(f"{nom}_carte{k}", (0.07, 0.1, 0.003), (-0.16 + k * 0.08, 0.05, 0.788), o["blanc"],
                            col="Oeuvres"))
    for k, (x, y) in enumerate(((-0.35, -0.2), (0.3, -0.25), (0.25, 0.3))):
        for j in range(5):
            objs.append(K.cylindre(f"{nom}_jeton{k}_{j}", (x, y, 0.785 + j * 0.012), (x, y, 0.795 + j * 0.012), 0.035,
                                   o["jetons"][(k + j) % 5], n=20, col="Oeuvres"))
    objs.append(K.boite(nom + "_holo", (0.70, 0.01, 0.32), (0, 0.15, 1.20), o["noir"], 0.01, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_holo_pied", (0, 0.16, 0.785), (0, 0.16, 1.05), 0.012, o["chrome"], n=12,
                           col="Oeuvres"))
    objs.append(_ecran_texte(nom + "_chances", "Votre main gagne : 23 %", 0.055, (0, 0.144, 1.25), o["ecran_jaune"]))
    objs.append(_ecran_texte(nom + "_ia", "IA : se coucher", 0.05, (0, 0.144, 1.14), o["ecran_jaune"]))
    return objs


def roulette(nom, m, o):
    """Roulette dont les cases sont des meteos : soleil, pluie, neige, nuages, avec une bille."""
    objs = [W.tour(nom + "_cuvette", [(0, 0.1), (0.55, 0.1), (0.58, 0.16), (0.55, 0.2), (0.45, 0.17), (0.0, 0.13)],
                   m["bois"], 64, col="Oeuvres"),
            K.cylindre(nom + "_pied", (0, 0, 0), (0, 0, 0.1), 0.3, m["bois"], n=32, col="Oeuvres")]
    for k in range(16):
        a = 2 * math.pi * k / 16
        objs.append(K.boite(f"{nom}_case{k}", (0.12, 0.17, 0.01), (0.37 * math.cos(a), 0.37 * math.sin(a), 0.155),
                            o["meteo"][k % 4], rot=(0, 0, a + math.pi / 2), col="Oeuvres"))
    objs.append(W.tour(nom + "_moyeu", [(0, 0.13), (0.15, 0.13), (0.06, 0.2), (0.02, 0.3), (0, 0.32)], o["or"], 32,
                       col="Oeuvres"))
    objs.append(K.cylindre(nom + "_bille", (0.45, 0.1, 0.18), (0.45, 0.1, 0.2), 0.02, o["blanc"], n=12, col="Oeuvres"))
    objs.append(K.boite(nom + "_panneau", (0.8, 0.03, 0.24), (0, 0.55, 0.45), o["noir"], 0.01, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_panneau_pied", (0, 0.56, 0.0), (0, 0.56, 0.34), 0.015, o["chrome"], n=12,
                           col="Oeuvres"))
    objs.append(K.cylindre(nom + "_panneau_semelle", (0, 0.56, 0.0), (0, 0.56, 0.015), 0.08, o["chrome"], n=20,
                           col="Oeuvres"))
    objs.append(_ecran_texte(nom + "_chances", "Demain : soleil 40 %\npluie 35 %", 0.055, (0, 0.534, 0.45),
                             o["ecran_jaune"]))
    return objs


def blackjack(nom, m, o):
    """Table en demi-lune ; une carte quantique, a la fois 10 et as, deux images violettes superposees."""
    objs = [K.cylindre(nom + "_pied", (0, 0.1, 0), (0, 0.1, 0.72), 0.08, m["bois"], n=24, col="Oeuvres")]
    objs.append(W.tour(nom + "_plateau", [(0, 0.72), (0.65, 0.72), (0.65, 0.78), (0, 0.78)], m["bois"], 48,
                       (0, 0.1, 0), col="Oeuvres"))
    objs.append(K.cylindre(nom + "_feutre", (0, 0.1, 0.78), (0, 0.1, 0.786), 0.58, o["feutre"], n=48, col="Oeuvres"))
    for k, x in enumerate((-0.2, -0.1)):
        objs.append(K.boite(f"{nom}_carte{k}", (0.07, 0.1, 0.003), (x, -0.1, 0.79), o["blanc"], col="Oeuvres"))
    for k, (a, dx) in enumerate(((0.25, 0.0), (-0.25, 0.03))):
        objs.append(K.boite(f"{nom}_quantique{k}", (0.16, 0.004, 0.24), (0.1 + dx, -0.1, 1.0), o["violet_lum"], 0.01,
                            rot=(0, a, 0), col="Oeuvres"))
    objs.append(K.cylindre(nom + "_quantique_pied", (0.115, -0.1, 0.786), (0.115, -0.1, 0.885), 0.008, o["chrome"],
                           n=10, col="Oeuvres"))
    objs.append(K.boite(nom + "_plaque", (0.56, 0.02, 0.10), (-0.36, 0.30, 0.84), o["noir"], 0.005, col="Oeuvres"))
    objs.append(_ecran_texte(nom + "_texte", "10 ou as ? Regardez", 0.045, (-0.36, 0.2885, 0.84), o["ecran_jaune"]))
    return objs


def pile_ou_face(nom, m, o):
    """Grande piece d'or qui tombe lentement au-dessus d'un plateau de sable martien, trajectoire en pointilles."""
    objs = [K.cylindre(nom + "_plateau", (0, 0, 0), (0, 0, 0.05), 0.45, o["mars"], n=40, col="Oeuvres"),
            K.cylindre(nom + "_piece", (-0.004, -0.014, 0.99), (0.004, 0.014, 1.01), 0.16, o["or"], n=48,
                       col="Oeuvres")]
    for k in range(7):
        z = 0.12 + k * 0.11
        objs.append(K.cylindre(f"{nom}_point{k}", (0.02 * math.sin(k), 0, z), (0.02 * math.sin(k), 0, z + 0.02), 0.012,
                               o["ecran_jaune"], n=8, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_tige", (0, 0.25, 0.05), (0, 0.25, 1.0), 0.01, m["metal"], n=8, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_bras", (0, 0.25, 1.0), (0, 0.04, 1.0), 0.006, m["metal"], n=8, col="Oeuvres"))
    objs.append(K.boite(nom + "_plaque", (0.5, 0.02, 0.08), (0, -0.56, 0.04), o["noir"], 0.005, col="Oeuvres"))
    objs.append(_ecran_texte(nom + "_texte", "Pile 50 %  ·  Face 50 %", 0.04, (0, -0.5715, 0.04), o["ecran_jaune"]))
    return objs


# ---------------------------------------------------------------- victoires reelles des IA

def quiz(nom, m, o):
    """Trois pupitres de jeu televise ; celui du milieu porte l'ecran d'une IA."""
    objs = []
    for k, x in enumerate((-0.27, 0.0, 0.27)):
        objs.append(K.boite(f"{nom}_pupitre{k}", (0.2, 0.14, 0.32), (x, 0, 0.16), o["noir"] if k != 1 else o["rouge"],
                            0.01, col="Oeuvres"))
        objs.append(K.boite(f"{nom}_ecran{k}", (0.16, 0.004, 0.08), (x, -0.072, 0.25), o["ecran"], col="Oeuvres"))
    objs.append(K.cylindre(nom + "_avatar", (0, 0.0, 0.5), (0, 0.01, 0.5), 0.1, o["ecran"], n=32, col="Oeuvres"))
    for k in range(6):
        a = 2 * math.pi * k / 6
        objs.append(K.cylindre(f"{nom}_rayon{k}", (0, -0.005, 0.5), (0.1 * math.cos(a), -0.005, 0.5 + 0.1 * math.sin(a)),
                               0.004, o["ecran_jaune"], n=6, col="Oeuvres"))
    return objs


def go(nom, m, o):
    """Plateau de go en bois, grille noire, pierres blanches et noires en partie."""
    objs = [K.boite(nom + "_goban", (0.5, 0.5, 0.12), (0, 0, 0.06), o["go_bois"], 0.006, col="Oeuvres")]
    for k in range(9):
        t = -0.2 + k * 0.05
        objs.append(K.boite(f"{nom}_ligne_x{k}", (0.4, 0.002, 0.001), (0, t, 0.1205), o["noir"], col="Oeuvres"))
        objs.append(K.boite(f"{nom}_ligne_y{k}", (0.002, 0.4, 0.001), (t, 0, 0.1205), o["noir"], col="Oeuvres"))
    pierres = ((0, 0, 1), (1, 1, 0), (2, 1, 1), (1, 2, 0), (-1, 0, 0), (-2, -1, 1), (0, -2, 1), (3, -1, 0), (-1, 2, 1),
               (2, 3, 0), (-3, 1, 1), (1, -3, 0))
    for k, (i, j, c) in enumerate(pierres):
        objs.append(W.tour(f"{nom}_pierre{k}", [(0, 0), (0.02, 0.002), (0.022, 0.006), (0.012, 0.012), (0, 0.013)],
                           o["noir"] if c else o["blanc"], 16, (i * 0.05, j * 0.05, 0.12), col="Oeuvres"))
    return objs


def cartes_ia(nom, m, o):
    """Cartes de poker en eventail, piles de jetons et l'ecran « IA contre 4 » (quatre joueurs professionnels)."""
    objs = []
    for k in range(5):
        a = -0.5 + k * 0.25
        objs.append(K.boite(f"{nom}_carte{k}", (0.12, 0.17, 0.003), (-0.12 + 0.03 * k, -0.02, 0.002 + 0.001 * k),
                            o["blanc"], 0.004, rot=(0, 0, a), col="Oeuvres"))
    for k, x in enumerate((0.12, 0.22)):
        for j in range(6):
            objs.append(K.cylindre(f"{nom}_jeton{k}_{j}", (x, -0.05, j * 0.012), (x, -0.05, j * 0.012 + 0.01), 0.035,
                                   o["jetons"][(k * 2 + j) % 5], n=20, col="Oeuvres"))
    objs.append(K.boite(nom + "_compteur", (0.36, 0.02, 0.1), (0, 0.155, 0.5), o["noir"], 0.006, col="Oeuvres"))
    objs.append(_ecran_texte(nom + "_mains", "IA contre 4", 0.045, (0, 0.1435, 0.5), o["ecran_jaune"]))
    return objs


# ---------------------------------------------------------------- decor

def decor(s, m, o):
    """Lustres de cristal au plafond, enseigne au neon « Jetons fictifs uniquement » et caisse a jetons."""
    H, XM = s.hauteur, s.largeur / 2
    for k, (x, y) in enumerate(((-3.2, -5.6), (3.2, -5.6), (0.0, 1.0))):
        K.cylindre(f"Lustre{k}_tige", (x, y, H), (x, y, H - 0.9), 0.012, m["metal"], n=8, col="Decor")
        W.tour(f"Lustre{k}_coeur", [(0, -0.2), (0.12, -0.12), (0.16, 0.0), (0.0, 0.12)], o["lustre"], 24,
               (x, y, H - 1.1), col="Decor")
        for j in range(12):
            a = 2 * math.pi * j / 12
            for r, dz in ((0.35, 0.0), (0.22, -0.18)):
                K.cylindre(f"Lustre{k}_pampille{j}_{int(r * 100)}", (x + r * math.cos(a), y + r * math.sin(a), H - 1.0 + dz),
                           (x + r * math.cos(a), y + r * math.sin(a), H - 1.22 + dz), 0.018, o["cristal"], r2=0.004,
                           n=6, col="Decor")
        anneau = [(x + 0.35 * math.cos(2 * math.pi * t / 32), y + 0.35 * math.sin(2 * math.pi * t / 32), H - 0.98)
                  for t in range(32)]
        K.tube(f"Lustre{k}_anneau", anneau, 0.012, m["metal"], col="Decor", cyclique=True)
    K.texte("Enseigne_jetons", "Ici, on joue avec des jetons fictifs uniquement", 0.2,
            (XM - 0.03, -3.5, 3.4), m["texte"], rot=(math.pi / 2, 0, -math.pi / 2), relief=0.01, col="Decor")
    K.texte("Enseigne_chances", "Chaque jeu affiche ses vraies chances de gain", 0.14,
            (XM - 0.03, -3.5, 3.0), m["bandeau_texte"], rot=(math.pi / 2, 0, -math.pi / 2), relief=0.004, col="Decor")
    # caisse a jetons pres de l'entree, a droite
    x, y = XM - 1.2, -5.6
    K.boite("Caisse_comptoir", (1.0, 2.0, 1.05), (x, y, 0.525), m["bois"], 0.02, col="Mobilier")
    K.boite("Caisse_plateau", (1.1, 2.1, 0.05), (x, y, 1.075), m["metal"], 0.01, col="Mobilier")
    for j in range(4):
        for i in range(6):
            K.cylindre(f"Caisse_jeton{j}_{i}", (x - 0.2 + 0.13 * j, y - 0.6, 1.1 + i * 0.012),
                       (x - 0.2 + 0.13 * j, y - 0.6, 1.11 + i * 0.012), 0.035, o["jetons"][(j + i) % 5], n=20,
                       col="Mobilier")
    K.texte("Caisse_texte", "Jetons gratuits", 0.12, (x - 0.505, y, 0.75), m["texte"],
            rot=(math.pi / 2, 0, -math.pi / 2), relief=0.004, col="Mobilier")
    return [((x, y, 0.55), (1.1, 2.1, 1.1))]


CFG = {
    "id": "casino_futur", "nom": "Le Casino du Futur", "genere": "_genere_casino",
    "theme": "Jeux et intelligences artificielles, de 2011 à 2046 (jetons fictifs, aucun argent réel)",
    "sous_titre": "Jeux et intelligences artificielles  ·  2011 → 2046",
    "mot_fiction": "jeux imaginés", "mention_cartel": "JEU IMAGINÉ", "mention_json": "Jeu imaginé",
    "volume": {"pans": (1.0, 0.8), "coupole": {"centre": (0.0, 4.6), "rayon": 2.6},
               "rideaux": [("droit", -8.6, -6.3), ("droit", -0.7, 8.8), ("gauche", 1.6, 8.8)]}, "y_bancs": -7.3,
    "materiaux": materiaux, "decor": decor,
    "watts_dalles": 140, "couleur_dalles": (1.0, 0.82, 0.6), "lumiere_chaude": (1.0, 0.7, 0.5),
    "exposition_web": 1.1,
    "fenetres": {"baies": [(-5.3, 2.4), (5.3, 2.4)], "z0": 1.2, "z1": 5.2, "meneaux": (1, 3), "cadre": "metal",
                 "ciel": ((10, 8, 30), (120, 50, 110), (12, 10, 20), (22, 16, 40)), "graine": 21, "etoiles": 500,
                 "relief_haut": 0.45, "force": 1.4},
    "imaginees": [
        {"id": "oeuvre_bandit_manchot_solaire", "court": "bandit_solaire", "ecart_cartel": 0.95, "annee": 2028,
         "titre": "Le Bandit Manchot Solaire", "pos": (-3.3, -2.4), "hauteur": 1.45, "socle": (1.3, 1.1, 0.2),
         "construire": bandit,
         "cartel": ("Cette machine à sous tourne grâce au soleil : plus il fait beau, plus les rouleaux vont vite. "
                    "Elle affiche sans détour sa chance de gain, une sur soixante-quatre."),
         "alt": ("Sur un socle laqué, une machine à sous rouge et or surmontée d'un panneau solaire bleu incliné. "
                 "Sa fenêtre montre trois rouleaux blancs marqués d'un soleil jaune ; un levier chromé à boule rouge "
                 "est sur le côté, et l'écran jaune indique « Chances de gain : 1 sur 64 ».")},
        {"id": "oeuvre_poker_transparent", "court": "poker_transparent", "ecart_cartel": 0.95, "annee": 2031,
         "titre": "Le Poker Transparent", "pos": (3.3, -2.4), "hauteur": 1.4, "socle": (1.6, 1.6, 0.12),
         "construire": poker,
         "cartel": ("À cette table, une intelligence artificielle annonce à chaque joueur les vraies chances de sa "
                    "main, et le conseille. Le bluff devient un art de plus en plus difficile."),
         "alt": ("Sur une estrade, une table ronde en acajou au feutre vert porte cinq cartes et trois piles de "
                 "jetons colorés. Au-dessus, sur un pied chromé, un écran noir affiche en jaune « Votre "
                 "main gagne : 23 % » et « IA : se coucher ».")},
        {"id": "oeuvre_roulette_climatique", "court": "roulette_climatique", "ecart_cartel": 0.95, "annee": 2035,
         "titre": "La Roulette Climatique", "pos": (-3.3, 2.8), "hauteur": 0.6, "construire": roulette,
         "cartel": ("Ici, on ne parie pas sur un numéro mais sur le temps qu'il fera demain. Les chances affichées "
                    "viennent des prévisions météo : le hasard devient de la science."),
         "alt": ("Sur un socle laqué, une roulette en acajou dont les seize cases sont jaunes, bleues, blanches ou "
                 "grises comme le soleil, la pluie, la neige et les nuages, avec un moyeu doré et une bille blanche. "
                 "Derrière, sur un pied chromé, un écran noir affiche en jaune « Demain : soleil 40 % » "
                 "et « pluie 35 % ».")},
        {"id": "oeuvre_blackjack_quantique", "court": "blackjack_quantique", "ecart_cartel": 0.95, "annee": 2042,
         "titre": "Le Blackjack Quantique", "pos": (3.3, 2.8), "hauteur": 1.3, "socle": (1.6, 1.4, 0.12),
         "construire": blackjack,
         "cartel": ("Une carte quantique reste à la fois un dix et un as tant que personne ne la regarde. Le "
                    "croupier ne sait pas plus que vous ce que vous avez en main."),
         "alt": ("Sur une estrade, une table en demi-lune au feutre vert porte deux cartes blanches. Au-dessus, sur une "
                 "tige chromée, deux cartes violettes lumineuses et translucides sont inclinées l'une sur l'autre ; "
                 "à gauche, une plaque noire porte en jaune « 10 ou as ? Regardez ».")},
        {"id": "oeuvre_pile_ou_face_martien", "court": "pile_ou_face_martien", "ecart_cartel": 0.95, "annee": 2046,
         "titre": "Le Pile ou Face Martien", "pos": (0.0, 6.3), "hauteur": 1.1, "construire": pile_ou_face,
         "cartel": ("Sur Mars, la pesanteur est presque trois fois plus faible : la pièce tombe lentement et l'on "
                    "peut encore changer d'avis pendant sa chute. Une chance sur deux, toujours."),
         "alt": ("Sur un socle laqué, un plateau rond de sable orangé de Mars. Une grande pièce d'or, presque "
                 "debout, flotte à un mètre de hauteur, tenue par une fine tige de laiton, au-dessus d'une "
                 "ligne de points jaunes lumineux. Devant : « Pile 50 % · Face 50 % ».")},
    ],
    "reelles": [
        {"id": "oeuvre_ia_jeu_televise", "court": "ia_jeu_televise", "annee": 2011, "reel": True, "mur": "gauche",
         "u": -6.8, "titre": "Une IA gagne au quiz", "construire": quiz,
         "cartel": ("En février 2011, une IA gagne un grand jeu télévisé de questions-réponses face aux deux "
                    "meilleurs champions.\nSource : février 2011."),
         "source": "février 2011",
         "alt": ("Dans une vitrine murale, trois pupitres de jeu télévisé alignés, noirs avec un rouge au centre, "
                 "chacun avec un petit écran bleu. Au-dessus du pupitre central, un disque bleu lumineux d'où "
                 "partent six rayons jaunes figure l'intelligence artificielle.")},
        {"id": "oeuvre_ia_go", "court": "ia_go", "annee": 2016, "reel": True, "mur": "gauche", "u": -3.8,
         "titre": "Une IA bat un maître de go", "construire": go,
         "cartel": ("À Séoul, en mars 2016, une IA bat un des meilleurs joueurs mondiaux de go, 4 parties à 1."
                    "\nSource : Séoul, mars 2016."),
         "source": "Séoul, mars 2016",
         "alt": ("Dans une vitrine murale, un plateau de go en bois clair quadrillé de lignes noires, où sont posées "
                 "une douzaine de pierres blanches et noires en cours de partie.")},
        {"id": "oeuvre_ia_poker", "court": "ia_poker", "annee": 2017, "reel": True, "mur": "gauche", "u": -0.8,
         "titre": "Une IA gagne au poker", "construire": cartes_ia,
         "cartel": ("À Pittsburgh, en janvier 2017, une IA bat quatre joueurs professionnels de poker en face à "
                    "face.\nSource : Pittsburgh, janvier 2017."),
         "source": "Pittsburgh, janvier 2017",
         "alt": ("Dans une vitrine murale, cinq cartes blanches en éventail, deux piles de jetons rouges, bleus, "
                 "verts, blancs et noirs, et au-dessus un écran noir affichant en jaune « IA contre 4 ».")},
    ],
    "ambiance": {"type": "HemisphereLight", "ciel": "#ffd9b0", "sol": "#3a1020", "intensite": 0.45},
}


if __name__ == "__main__":
    T.construire(CFG)
