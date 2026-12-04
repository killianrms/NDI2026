"""Salle "Le Concours Lepine du Futur" (inventions geniales et loufoques, 2007 a 2036).

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/salle_lepine.py
Produit : salles/concours_lepine.blend, web/concours_lepine.glb, web/concours_lepine.json.
Gabarit nef-15x20 (scripts/commun.py, scripts/salle_type.py). Ambiance de foire aux inventions : murs bordeaux,
damier dore, fanions sous le plafond, podium du grand prix au fond, grandes baies sur la ville en plein jour.
"""
import math
import os
import sys

import bpy  # noqa: F401  (Blender)
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import salle_type as T  # noqa: E402
from salle_type import C, K, W  # noqa: E402

lin = W.lin


# ---------------------------------------------------------------- materiaux

def materiaux():
    m = {}
    m["mur"] = W.mat_asset("Mur_bordeaux", "plastered_wall_04", 1.5, couleur=lin((128, 46, 70)), contraste=1.2,
                           rug=(0.42, 0.95), normale=2.4)
    m["plafond"] = W.mat_asset("Plafond_prune", "plastered_wall_04", 1.5, couleur=lin((60, 34, 44)), contraste=1.1,
                               rug=(0.5, 0.97), normale=2.0)
    sol = W.textures_carrelage("Sol_dore", 2.0, 4, 4, [lin((232, 206, 140)), lin((150, 62, 72))], joint_m=0.005,
                               joint_coul=lin((120, 96, 70)), rug_carreau=(0.22, 0.45), rug_joint=0.9,
                               bombe=0.0008, taille=1024, variation=0.03)
    m["sol"] = W.mat_web("Sol_dore", cartes=sol, tuile=2.0, normale=1.0)
    m["socle"] = W.mat_asset("Socle_creme", "plastered_wall_04", 0.8, couleur=lin((246, 236, 214)), contraste=0.2,
                             rug=(0.3, 0.55), normale=0.3, taille=512)
    m["bois"] = W.mat_asset("Bois_merisier", "fine_grained_wood", 0.6, luminance=0.14, saturation=1.15,
                            rug=(0.30, 0.6), normale=0.6)
    m["metal"] = W.mat_asset("Laiton_sombre", "concrete_floor_02", 0.6, couleur=(0.30, 0.22, 0.12), contraste=0.2,
                             rug=(0.3, 0.5), metal=1.0, avec_normale=False, taille=512)
    m["lisere"] = W.mat_web("Lisere_or", (0.05, 0.03, 0.01), 0.5, emission=lin((255, 190, 90)), force=2.0)
    m["cartel"] = W.mat_asset("Cartel_papier", "plastered_wall_04", 1.0, couleur=lin((246, 238, 220)),
                              contraste=0.12, rug=(0.6, 0.8), normale=0.25, taille=512)
    m["encre"] = W.mat_web("Encre", (0.02, 0.012, 0.012), 0.55)
    m["panneau"] = W.mat_web("Retrait_sombre", (0.03, 0.015, 0.02), 0.6)
    m["bandeau"] = W.mat_web("Bandeau_bordeaux", lin((150, 40, 70)), 0.35)
    m["bandeau_texte"] = W.mat_web("Texte_creme", lin((252, 244, 230)), 0.5)
    m["texte"] = W.mat_web("Texte_or", lin((250, 214, 140)), 0.4, emission=lin((250, 214, 140)), force=0.5)
    m["dalle"] = W.mat_web("Dalle_chaude", (0.9, 0.88, 0.82), 0.5, emission=(1.0, 0.92, 0.80), force=3.5)
    o = {}
    o["vitre"] = W.mat_web("Vitre_murale", (0.0, 0.0, 0.0), 0.04, alpha=0.10)
    o["vitre_toit"] = W.mat_web("Vitre_toiture", (0.70, 0.80, 0.86), 0.05, alpha=0.30)
    o["toile_a"] = W.mat_web("Toile_rouge", lin((196, 36, 48)), 0.7, double=True)
    o["toile_b"] = W.mat_web("Toile_creme", lin((246, 236, 214)), 0.7, double=True)
    o["abat"] = W.mat_web("Abat_jour", lin((200, 60, 80)), 0.45)
    o["orange"] = W.mat_web("Laine_orange", lin((236, 120, 40)), 0.8)
    o["blanc"] = W.mat_web("Laine_blanche", lin((244, 240, 232)), 0.8)
    o["vert_lum"] = W.mat_web("Anneau_vert", (0.1, 0.6, 0.2), 0.4, emission=lin((80, 255, 120)), force=5.0)
    o["noir"] = W.mat_web("Plastique_noir", (0.02, 0.02, 0.022), 0.35)
    o["chrome"] = W.mat_web("Chrome", (0.85, 0.85, 0.86), 0.12, 1.0)
    o["bulle"] = W.mat_web("Bulle_air", (0.55, 0.80, 1.0), 0.03, alpha=0.22)
    o["goutte"] = W.mat_web("Goutte", (0.55, 0.75, 0.95), 0.05, alpha=0.6)
    o["brique"] = W.mat_asset("Brique", "dark_rock", 0.4, couleur=lin((168, 70, 46)), contraste=0.6, rug=(0.6, 0.92),
                              normale=1.0, taille=512)
    o["terre"] = W.mat_web("Terre", lin((76, 52, 34)), 0.9)
    o["pousse"] = W.mat_web("Pousse", lin((96, 176, 70)), 0.45)
    o["gris_chat"] = W.mat_asset("Pelage_gris", "plastered_wall_04", 0.3, couleur=lin((128, 128, 132)),
                                 contraste=0.5, rug=(0.7, 0.95), normale=0.8, taille=512)
    o["rose"] = W.mat_web("Rose", lin((236, 150, 160)), 0.5)
    o["oeil"] = W.mat_web("Oeil_vert", lin((120, 210, 90)), 0.2, emission=lin((120, 210, 90)), force=0.6)
    o["collier"] = W.mat_web("Collier_rouge", lin((200, 40, 40)), 0.4)
    o["ecran"] = W.mat_web("Ecran_bleu", (0.05, 0.1, 0.2), 0.2, emission=lin((90, 170, 255)), force=2.5)
    o["bulle_texte"] = W.mat_web("Bulle_blanche", lin((250, 250, 248)), 0.5)
    o["encre"] = m["encre"]
    o["or"] = W.mat_web("Or_trophee", (1.0, 0.77, 0.34), 0.2, 1.0)
    o["mars"] = W.mat_web("Sable_martien", lin((186, 92, 52)), 0.9)
    o["panneau_solaire"] = W.mat_web("Panneau_solaire", lin((30, 44, 90)), 0.25, 0.3)
    o["inox"] = W.mat_web("Inox", (0.78, 0.78, 0.80), 0.2, 1.0)
    o["acier_tour"] = W.mat_web("Acier_tour", lin((70, 72, 78)), 0.4, 0.8)
    o["icones"] = [W.mat_web(f"Icone_{i}", (0.1, 0.1, 0.1), 0.3, emission=lin(c), force=2.0)
                   for i, c in enumerate(((90, 200, 120), (250, 180, 60), (80, 150, 250), (240, 90, 90)))]
    o["fanions"] = [W.mat_web(f"Fanion_{i}", lin(c), 0.6, double=True)
                    for i, c in enumerate(((220, 60, 60), (250, 190, 50), (60, 140, 220), (90, 180, 100),
                                           (246, 240, 230)))]
    return m, o


# ---------------------------------------------------------------- oeuvres imaginees (origine : dessus du socle)

def chaussettes(nom, m, o):
    """Deux chaussettes orange a bandes blanches, debout face a face, un anneau vert lumineux entre elles."""
    objs = []
    for s in (-1, 1):
        x0 = s * 0.32
        pts = [(x0, 0.0, 0.62), (x0, 0.0, 0.18), (x0 - s * 0.02, 0.0, 0.08), (x0 - s * 0.24, 0.0, 0.06)]
        segs = []
        for a, b in zip(pts, pts[1:]):
            for k in range(4):
                segs.append((Vector(a).lerp(Vector(b), k / 4), Vector(a).lerp(Vector(b), (k + 1) / 4)))
        for k, (a, b) in enumerate(segs):
            objs.append(K.tube(f"{nom}_{s}_{k}", [a[:], b[:]], 0.075, o["blanc"] if k % 3 == 1 else o["orange"],
                               col="Oeuvres"))
        objs.append(K.cylindre(f"{nom}_{s}_revers", (x0, 0, 0.60), (x0, 0, 0.68), 0.082, o["blanc"], n=24,
                               col="Oeuvres"))
    anneau = [(0.11 * math.cos(2 * math.pi * k / 32), 0.0, 0.38 + 0.11 * math.sin(2 * math.pi * k / 32))
              for k in range(32)]
    objs.append(K.tube(nom + "_anneau", anneau, 0.012, o["vert_lum"], col="Oeuvres", cyclique=True))
    objs.append(K.cylindre(nom + "_anneau_tige", (0, 0, 0.0), (0, 0, 0.27), 0.006, o["chrome"], n=10, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_anneau_pied", (0, 0, 0.0), (0, 0, 0.012), 0.05, o["chrome"], n=20, col="Oeuvres"))
    return objs


def parapluie(nom, m, o):
    """Manche noir a crosse, anneau chrome, grande bulle d'air bleutee et gouttes autour."""
    objs = []
    crosse = [(0.10 * math.cos(math.pi * k / 10) - 0.10, 0.0, 0.10 - 0.10 * math.sin(math.pi * k / 10) + 0.05)
              for k in range(11)]
    objs.append(K.tube(nom + "_crosse", crosse, 0.02, o["noir"], col="Oeuvres"))
    objs.append(K.cylindre(nom + "_manche", (0, 0, 0.05), (0, 0, 0.78), 0.02, o["noir"], n=16, col="Oeuvres"))
    # porte-parapluie : semelle chromee et collier qui tient le manche
    objs.append(K.cylindre(nom + "_semelle", (0.08, 0.10, 0.0), (0.08, 0.10, 0.02), 0.12, o["chrome"], n=32,
                           col="Oeuvres"))
    objs.append(K.cylindre(nom + "_potence", (0.08, 0.10, 0.02), (0.08, 0.10, 0.42), 0.012, o["chrome"], n=12,
                           col="Oeuvres"))
    objs.append(K.cylindre(nom + "_bras", (0.08, 0.10, 0.40), (0.0, 0.0, 0.40), 0.01, o["chrome"], n=10,
                           col="Oeuvres"))
    objs.append(K.cylindre(nom + "_collier", (0, 0, 0.38), (0, 0, 0.42), 0.03, o["chrome"], n=20, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_souffleur", (0, 0, 0.74), (0, 0, 0.86), 0.05, o["chrome"], r2=0.035, n=24,
                           col="Oeuvres"))
    objs.append(W.tour(nom + "_bulle", [(0, 1.42), (0.26, 1.38), (0.48, 1.25), (0.62, 1.07), (0.66, 0.90),
                                        (0.60, 0.88), (0.0, 0.88)], o["bulle"], 48, col="Oeuvres"))
    for k in range(10):
        a = 2 * math.pi * k / 10
        r = 0.78 + 0.08 * (k % 3)
        z = 1.0 + 0.12 * ((k * 7) % 5)
        objs.append(W.tour(f"{nom}_goutte{k}", [(0, -0.035), (0.018, -0.02), (0.015, 0.01), (0, 0.04)], o["goutte"],
                           12, (r * math.cos(a), r * math.sin(a), z), col="Oeuvres"))
    return objs


def brique(nom, m, o):
    """Trois briques en quinconce, de jeunes pousses qui sortent du dessus."""
    objs = []
    for i, (x, z) in enumerate(((-0.13, 0.06), (0.13, 0.06), (0.0, 0.18))):
        objs.append(K.boite(f"{nom}_brique{i}", (0.25, 0.12, 0.115), (x, 0, z), o["brique"], 0.008, col="Oeuvres"))
    objs.append(K.boite(nom + "_terre", (0.2, 0.08, 0.01), (0, 0, 0.24), o["terre"], col="Oeuvres"))
    for k, (x, y) in enumerate(((-0.07, -0.02), (0.0, 0.02), (0.07, -0.01), (0.04, 0.03))):
        h = 0.08 + 0.03 * (k % 2)
        objs.append(K.cylindre(f"{nom}_tige{k}", (x, y, 0.24), (x, y, 0.24 + h), 0.004, o["pousse"], n=8,
                               col="Oeuvres"))
        for s in (-1, 1):
            f = K.boite(f"{nom}_feuille{k}{s}", (0.035, 0.004, 0.018), (x + s * 0.018, y, 0.24 + h), o["pousse"],
                        0.002, rot=(0, s * 0.5, 0), col="Oeuvres")
            objs.append(f)
    for i in range(3):          # une fissure qui se referme sur la brique du haut
        objs.append(K.boite(f"{nom}_joint{i}", (0.004, 0.122, 0.03), (-0.04 + i * 0.03, 0, 0.17 + i * 0.02),
                            o["pousse"], col="Oeuvres"))
    return objs


def chat(nom, m, o):
    """Chat gris assis, collier a boitier lumineux, bulle de dialogue « Un deuxième repas ? »."""
    objs = []
    objs.append(W.tour(nom + "_corps", [(0, 0), (0.16, 0.02), (0.20, 0.12), (0.17, 0.30), (0.10, 0.42), (0, 0.45)],
                       o["gris_chat"], 32, (0, 0.04, 0), col="Oeuvres"))
    objs.append(W.tour(nom + "_tete", [(0, -0.12), (0.09, -0.10), (0.125, -0.02), (0.11, 0.07), (0.05, 0.115),
                                       (0, 0.12)], o["gris_chat"], 32, (0, 0.0, 0.56), col="Oeuvres"))
    for s in (-1, 1):
        objs.append(K.cylindre(f"{nom}_oreille{s}", (s * 0.065, 0.0, 0.64), (s * 0.085, 0.0, 0.74), 0.04,
                               o["gris_chat"], r2=0.002, n=4, col="Oeuvres"))
        objs.append(K.cylindre(f"{nom}_oeil{s}", (s * 0.045, -0.105, 0.58), (s * 0.045, -0.118, 0.58), 0.018,
                               o["oeil"], n=16, col="Oeuvres"))
        objs.append(K.cylindre(f"{nom}_patte{s}", (s * 0.07, -0.12, 0.0), (s * 0.07, -0.12, 0.22), 0.035,
                               o["gris_chat"], n=12, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_nez", (0, -0.12, 0.545), (0, -0.128, 0.545), 0.012, o["rose"], n=10,
                           col="Oeuvres"))
    queue = [(0.16 + 0.05 * math.sin(t * 0.5), 0.12 + 0.02 * t, 0.04 + 0.06 * t) for t in range(9)]
    objs.append(K.tube(nom + "_queue", queue, 0.025, o["gris_chat"], col="Oeuvres"))
    collier = [(0.105 * math.cos(2 * math.pi * k / 24), 0.04 + 0.105 * math.sin(2 * math.pi * k / 24), 0.43)
               for k in range(24)]
    objs.append(K.tube(nom + "_collier", collier, 0.014, o["collier"], col="Oeuvres", cyclique=True))
    objs.append(K.boite(nom + "_boitier", (0.06, 0.025, 0.045), (0, -0.075, 0.41), o["ecran"], 0.005, col="Oeuvres"))
    objs.append(K.boite(nom + "_bulle", (0.62, 0.03, 0.22), (0.42, 0.0, 0.95), o["bulle_texte"], 0.05, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_bulle_pointe", (0.20, 0.0, 0.86), (0.13, 0.0, 0.74), 0.035, o["bulle_texte"],
                           r2=0.004, n=4, col="Oeuvres"))
    objs.append(K.texte(nom + "_parole", "Un deuxième repas ?", 0.055, (0.42, -0.017, 0.95), o["encre"],
                        col="Oeuvres"))
    return objs


# ---------------------------------------------------------------- oeuvres reelles (origine : plancher de la vitrine)

def telephone(nom, m, o):
    """Telephone a grand ecran tactile, debout sur un petit chevalet, grille d'icones lumineuses."""
    objs = [K.boite(nom + "_chevalet", (0.16, 0.12, 0.02), (0, 0.02, 0.01), m["bois"], 0.004, col="Oeuvres"),
            K.boite(nom + "_butee", (0.16, 0.02, 0.05), (0, 0.075, 0.045), m["bois"], 0.004, col="Oeuvres"),
            K.boite(nom + "_corps", (0.22, 0.03, 0.42), (0, 0.045, 0.23), o["noir"], 0.02, col="Oeuvres"),
            K.boite(nom + "_ecran", (0.19, 0.004, 0.33), (0, 0.028, 0.24), o["ecran"], col="Oeuvres"),
            K.cylindre(nom + "_bouton", (0, 0.029, 0.045), (0, 0.026, 0.045), 0.012, o["chrome"], n=16,
                       col="Oeuvres")]
    for i in range(4):
        for j in range(5):
            objs.append(K.boite(f"{nom}_icone{i}_{j}", (0.032, 0.004, 0.032),
                                (-0.066 + i * 0.044, 0.0245, 0.36 - j * 0.052), o["icones"][(i + j) % 4], 0.004,
                                col="Oeuvres"))
    return objs


def helicoptere(nom, m, o):
    """Helicoptere martien : corps cubique, deux rotors contrarotatifs, panneau solaire, quatre pattes sur sable."""
    objs = [K.boite(nom + "_sable", (0.6, 0.26, 0.04), (0, 0, 0.02), o["mars"], 0.01, col="Oeuvres"),
            K.boite(nom + "_corps", (0.14, 0.14, 0.12), (0, 0, 0.26), o["chrome"], 0.01, col="Oeuvres"),
            K.cylindre(nom + "_mat", (0, 0, 0.32), (0, 0, 0.62), 0.012, o["inox"], n=12, col="Oeuvres"),
            K.boite(nom + "_solaire", (0.16, 0.10, 0.008), (0, 0, 0.623), o["panneau_solaire"], col="Oeuvres")]
    for k, z in enumerate((0.45, 0.55)):
        for a in (0, math.pi / 2):
            objs.append(K.boite(f"{nom}_pale{k}_{int(a * 10)}", (0.62, 0.05, 0.006), (0, 0, z), o["noir"], 0.002,
                                rot=(0, 0, a + k * 0.6), col="Oeuvres"))
    for s, t in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        objs.append(K.cylindre(f"{nom}_patte{s}{t}", (s * 0.06, t * 0.05, 0.22), (s * 0.2, t * 0.11, 0.04), 0.008,
                               o["inox"], n=8, col="Oeuvres"))
    return objs


def fusee(nom, m, o):
    """Tour de lancement en treillis dont deux bras attrapent un premier etage de fusee."""
    objs = [K.boite(nom + "_dalle", (0.6, 0.26, 0.02), (0, 0.02, 0.01), o["acier_tour"], col="Oeuvres")]
    for s, t in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        objs.append(K.cylindre(f"{nom}_pilier{s}{t}", (0.22 + s * 0.05, 0.06 + t * 0.05, 0.02),
                               (0.22 + s * 0.05, 0.06 + t * 0.05, 0.86), 0.007, o["acier_tour"], n=6, col="Oeuvres"))
    for k in range(8):
        z = 0.08 + k * 0.1
        objs.append(K.boite(f"{nom}_etage{k}", (0.11, 0.11, 0.008), (0.22, 0.06, z), o["acier_tour"], col="Oeuvres"))
    for s in (-1, 1):
        objs.append(K.boite(f"{nom}_bras{s}", (0.30, 0.025, 0.03), (0.06, 0.06 + s * 0.065, 0.60), o["acier_tour"],
                            0.004, col="Oeuvres"))
    objs.append(K.cylindre(nom + "_etage", (-0.04, 0.06, 0.14), (-0.04, 0.06, 0.82), 0.05, o["blanc"], n=32,
                           col="Oeuvres"))
    objs.append(K.cylindre(nom + "_jupe", (-0.04, 0.06, 0.10), (-0.04, 0.06, 0.14), 0.05, o["noir"], n=32,
                           col="Oeuvres"))
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        objs.append(K.boite(f"{nom}_aileron{k}", (0.05, 0.004, 0.06),
                            (-0.04 + 0.055 * math.cos(a), 0.06 + 0.055 * math.sin(a), 0.78), o["noir"],
                            rot=(0, 0, a), col="Oeuvres"))
    return objs


# ---------------------------------------------------------------- decor

def decor(s, m, o):
    """Fanions sous le plafond et podium du grand prix au fond, avec son trophee."""
    H, YF, XM = s.hauteur, s.profondeur / 2, s.largeur / 2
    k = 0
    for i, y in enumerate((-6.0, -2.0, 2.0, 6.0)):
        pts = [(-XM + 0.3 + (2 * XM - 0.6) * t / 20, y, H - 0.9 - 0.5 * math.sin(math.pi * t / 20)) for t in range(21)]
        K.tube(f"Fanions_corde{i}", pts, 0.006, m["metal"], col="Decor")
        for t in range(20):
            a, b = Vector(pts[t]), Vector(pts[t + 1])
            mil = (a + b) / 2
            me = bpy.data.meshes.new(f"Fanion{k}")
            me.from_pydata([a[:], b[:], (mil.x, mil.y, mil.z - 0.32)], [], [(0, 1, 2)])
            ob = bpy.data.objects.new(f"Fanion{k}", me)
            me.materials.append(o["fanions"][k % 5])
            K.lier(ob, "Decor")
            k += 1
    # podium a trois marches et trophee
    y0 = YF - 2.6
    for i, (x, h) in enumerate(((0.0, 0.6), (-1.0, 0.4), (1.0, 0.25))):
        K.boite(f"Podium_{i}", (1.0, 1.0, h), (x, y0, h / 2), m["socle"], 0.02, col="Mobilier")
        K.texte(f"Podium_num{i}", str(i + 1), 0.16, (x, y0 - 0.505, h - 0.12), m["bandeau"], col="Mobilier")
    W.tour("Trophee", [(0, 0), (0.16, 0), (0.16, 0.06), (0.05, 0.10), (0.04, 0.26), (0.20, 0.34), (0.24, 0.62),
                       (0.22, 0.64), (0.0, 0.42)], o["or"], 48, (0, y0, 0.6), col="Mobilier")
    for s_ in (-1, 1):
        anse = [(s_ * (0.22 + 0.1 * math.sin(math.pi * t / 8)), y0, 0.6 + 0.36 + 0.22 * t / 8) for t in range(9)]
        K.tube(f"Trophee_anse{s_}", anse, 0.014, o["or"], col="Mobilier")
    K.texte("Podium_titre", "Grand prix", 0.075, (0, y0 - 0.506, 0.2), m["bandeau"], col="Mobilier")
    return [((0, y0, 0.6), (3.1, 1.1, 1.2))]


def lumieres(spot, hz):
    spot("Trophee", (1.6, 10.0 - 5.2, hz), (0, 10.0 - 2.6, 1.1), 320, 30, (1.0, 0.88, 0.7), 0.5)


# ---------------------------------------------------------------- description de la salle

CFG = {
    "id": "concours_lepine", "nom": "Le Concours Lépine du Futur", "genere": "_genere_lepine",
    "theme": "Inventions géniales et loufoques, de 2007 à 2036",
    "sous_titre": "Inventions géniales et loufoques  ·  2007 → 2036",
    "mot_fiction": "inventions imaginées", "mention_cartel": "INVENTION IMAGINÉE", "mention_json": "Invention imaginée",
    "cameras": {"ensemble": ((2.6, -9.6, 2.0), (0.8, 2.0), 18.0, 3.1)},
    "volume": {"chapiteau": 3.6, "mat": (-1.2, 1.0), "suspensions": [(-3.2, -1.5), (3.2, -1.5), (-3.2, 3.6), (3.2, 3.6)]},
    "materiaux": materiaux, "decor": decor, "lumieres": lumieres,
    "fenetres": {"baies": [(-5.3, 2.6), (5.3, 2.6)], "z0": 1.2, "z1": 5.2, "meneaux": (2, 3), "cadre": "metal",
                 "ciel": ((120, 176, 236), (232, 236, 240), (150, 150, 160), (120, 124, 140)), "graine": 7,
                 "relief_haut": 0.36, "force": 1.5},
    "imaginees": [
        {"id": "oeuvre_chaussette_auto_appariante", "court": "chaussette", "annee": 2029,
         "titre": "La Chaussette Auto-Appariante", "pos": (-3.2, -1.5), "hauteur": 0.7, "construire": chaussettes,
         "cartel": ("Tissées avec un fil légèrement aimanté, deux chaussettes d'une même paire se retrouvent au fond "
                    "de la machine à laver. La chaussette orpheline appartient désormais à la légende."),
         "alt": ("Sur un socle crème, deux chaussettes orange à bandes blanches, debout face à face comme deux "
                 "bottes, pointes tournées l'une vers l'autre. Un anneau vert lumineux flotte entre elles.")},
        {"id": "oeuvre_parapluie_bulle_air", "court": "parapluie", "annee": 2031,
         "titre": "Le Parapluie à Bulle d'Air", "pos": (3.2, -1.5), "hauteur": 1.45, "construire": parapluie,
         "cartel": ("Ce manche souffle un dôme d'air qui écarte la pluie sans toile ni baleines. On voit le ciel "
                    "même sous l'averse."),
         "alt": ("Sur un socle crème, un manche noir à crosse surmonté d'un embout chromé. Au-dessus s'arrondit une "
                 "grande bulle transparente bleutée, en dôme, entourée de gouttes d'eau suspendues.")},
        {"id": "oeuvre_brique_qui_pousse", "court": "brique", "annee": 2034,
         "titre": "La Brique qui Pousse", "pos": (-3.2, 3.6), "hauteur": 0.4, "construire": brique,
         "cartel": ("Faite de terre, de champignons et de graines, cette brique grandit quand on l'arrose. Un mur "
                    "fissuré se répare alors tout seul."),
         "alt": ("Sur un socle crème, trois briques rouges empilées en quinconce. De jeunes pousses vertes à deux "
                 "feuilles sortent de la terre posée dessus, et un trait vert referme une fissure.")},
        {"id": "oeuvre_traducteur_chat_humain", "court": "traducteur_chat", "annee": 2036,
         "titre": "Le Traducteur Chat-Humain", "pos": (3.2, 3.6), "hauteur": 1.1, "construire": chat,
         "cartel": ("Ce collier analyse miaulements et mouvements de queue pour les transformer en phrases. La "
                    "première phrase traduite réclamait un deuxième repas."),
         "alt": ("Sur un socle crème, un chat gris assis aux yeux verts, la queue relevée, porte un collier rouge à "
                 "petit boîtier bleu lumineux. Une bulle blanche à côté de sa tête dit « Un deuxième repas ? ».")},
    ],
    "reelles": [
        {"id": "oeuvre_telephone_tactile", "court": "telephone_tactile", "annee": 2007, "reel": True, "mur": "gauche",
         "u": -6.8, "titre": "Le Téléphone Tactile", "construire": telephone,
         "cartel": ("Le 9 janvier 2007 est présenté un téléphone grand public à écran tactile multipoint."
                    "\nSource : présentation du 9 janvier 2007."),
         "source": "présentation du 9 janvier 2007",
         "alt": ("Dans une vitrine murale, un téléphone noir à grand écran, debout sur un petit chevalet de bois. "
                 "L'écran bleu lumineux montre une grille de petites icônes vertes, orange, bleues et rouges, et un "
                 "bouton rond chromé sous l'écran.")},
        {"id": "oeuvre_helicoptere_mars", "court": "helicoptere_mars", "annee": 2021, "reel": True, "mur": "gauche",
         "u": -3.8, "titre": "Le Premier Vol sur Mars", "construire": helicoptere,
         "cartel": ("Le 19 avril 2021, pendant la mission Mars 2020, un hélicoptère vole sur Mars : c'est le premier "
                    "hélicoptère à voler sur une autre planète.\nSource : vol du 19 avril 2021, mission Mars 2020."),
         "source": "vol du 19 avril 2021, mission Mars 2020",
         "alt": ("Dans une vitrine murale, sur un disque de sable rouge, un petit hélicoptère au corps chromé "
                 "cubique tenu par quatre fines pattes. Au-dessus, deux paires de pales noires croisées et, tout en "
                 "haut du mât, un petit panneau solaire bleu.")},
        {"id": "oeuvre_fusee_rattrapee", "court": "fusee_rattrapee", "annee": 2024, "reel": True, "mur": "gauche",
         "u": -0.8, "titre": "La Fusée Rattrapée", "construire": fusee,
         "cartel": ("Lors d'un vol d'essai, le 13 octobre 2024, un propulseur de fusée est rattrapé au vol par les "
                    "bras de sa tour.\nSource : vol d'essai du 13 octobre 2024."),
         "source": "vol d'essai du 13 octobre 2024",
         "alt": ("Dans une vitrine murale, une tour de lancement grise en treillis dont deux bras horizontaux "
                 "enserrent un étage de fusée argenté, debout, à jupe noire et petits ailerons en haut.")},
    ],
    "ambiance": {"type": "HemisphereLight", "ciel": "#fff0dc", "sol": "#6a3040", "intensite": 0.5},
}


if __name__ == "__main__":
    T.construire(CFG)
