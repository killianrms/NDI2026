"""Constructeur commun des salles au gabarit nef-15x20 (voir commun.py).

Une salle se decrit par un dictionnaire (voir salle_lepine.py) : materiaux, fenetres, oeuvres imaginees sur
socles au centre, oeuvres reelles en vitrines murales a gauche, decor propre. Ce module fait le reste :
architecture, cartels, collisions, lumieres Cycles et jeu reduit pour le site, cameras, .blend, .glb et .json.

Une oeuvre imaginee : {"id", "court", "annee", "titre", "cartel", "alt", "pos": (x, y), "construire"}.
`construire(nom, m, o)` renvoie ses objets, batis autour de l'origine = centre du dessus du socle, -Y vers le
visiteur. Facultatif : "socle" (sx, sy, sz), "hauteur" (hauteur de l'objet, pour le cadrage et la lumiere).
Une oeuvre reelle : memes champs sans "pos", avec "source", "mur", "u" ; l'origine est le plancher de la vitrine.
"""
import json
import math
import os
import shutil
import sys
import time

import bpy
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, RACINE)
sys.path.insert(0, ICI)
import kit as K  # noqa: E402
from kit import web as W  # noqa: E402
import commun as C  # noqa: E402

SOCLE = (1.8, 1.3, 0.7)
DECALAGE_CARTEL = 1.16
Y_BANCS = -8.4


def _chemins(cfg):
    i = cfg["id"]
    return (os.path.join(RACINE, "salles", i + ".blend"), os.path.join(RACINE, "web", i + ".glb"),
            os.path.join(RACINE, "web", i + ".json"))


def _architecture(cfg, s, m, o):
    H, YF, XM = s.hauteur, s.profondeur / 2, s.largeur / 2
    C.construire(s, m)
    if "mur_fond" in m:
        bpy.data.objects["Mur_fond"].data.materials[0] = m["mur_fond"]
    n = int(s.profondeur // 2.2)
    for i in range(n):
        yy = -YF + (i + 0.5) * s.profondeur / n
        for j, xx in enumerate((-4.6, -1.8, 1.8, 4.6)):
            K.boite(f"Rail_attache_{i}_{j}", (0.08, 0.10, 0.05), (xx * s.largeur / 14, yy, H - 0.235), m["metal"],
                    col="Architecture")
    v = cfg.get("volume", {})
    ya, yb = -9.6 + v.get("pans", (0, 0))[0], 9.6 - v.get("pans", (0, 0))[1]
    K.main_courante("MC_gauche", (-XM, ya, 0), (-XM, yb, 0), (1, 0, 0), m)
    K.main_courante("MC_droite", (XM, ya, 0), (XM, yb, 0), (-1, 0, 0), m)
    f = cfg.get("fenetres")
    if f:
        ciel = C.texture_ciel(cfg["id"], *f["ciel"], graine=f.get("graine", 1), etoiles=f.get("etoiles", 0),
                              relief_haut=f.get("relief_haut", 0.32))
        C.fenetres(s, m, f["baies"], f["z0"], f["z1"], m[f.get("cadre", "metal")], o["vitre"],
                   C.mat_fond_peint("Fond_" + cfg["id"], ciel, f.get("force", 1.3)), meneaux=f.get("meneaux", (1, 2)),
                   recul=f.get("recul", 5.0))
    for i, yy in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        K.boite(f"Dalle_{i}_cadre", (2.5, 0.68, 0.04), (0, yy, H - 0.02), m["metal"], 0.006, col="Architecture")
        K.boite(f"Dalle_{i}", (2.4, 0.58, 0.012), (0, yy, H - 0.044), m["dalle"], col="Architecture")
    # volume propre de la salle (T043)
    cfg["plafond"] = H
    cfg["col_volume"] = []
    if v.get("pans"):
        cfg["col_volume"] += C.pans_coupes(s, m, *v["pans"])
    if v.get("voute"):
        cfg["plafond"] = C.voute_berceau(s, m, v["voute"], vitre=o["vitre_toit"], cadre=m["metal"])
    if v.get("serre"):               # verriere sur presque toute la voute, ciel peint au-dessus
        cfg["plafond"] = C.voute_berceau(s, m, v["serre"], verriere=(0.06, 0.94), vitre=o["vitre_toit"], cadre=m["metal"])
        C.ciel_zenithal(s, C.mat_fond_peint("Ciel_" + cfg["id"], C.texture_ciel(cfg["id"] + "_zenith", (90, 150, 230),
                                                                                   (170, 210, 245), (170, 210, 245),
                                                                                   (170, 210, 245), relief_haut=0.0),
                                            1.4))
    if v.get("chapiteau"):
        cfg["plafond"], col_mat = C.chapiteau(s, (o["toile_a"], o["toile_b"]), v["chapiteau"],
                                              centre=v.get("mat", (0.0, 1.0)), mat_mat=m["metal"])
        cfg["col_volume"].append(col_mat)
    for k, (mur, u0, u1) in enumerate(v.get("rideaux", [])):
        C.rideaux(f"Rideau_{k}", s, mur, u0, u1, o["velours"])
    for k, (mur, pos) in enumerate(v.get("arcades", [])):
        C.arcades(f"Arcade_{k}", s, mur, pos, m, m.get("pierre", m["socle"]))
    if v.get("coupole"):
        C.coupole(s, m, v["coupole"]["centre"], v["coupole"]["rayon"], vitre=o["vitre_toit"])
    if v.get("suspensions"):
        C.suspensions(m, v["suspensions"], cfg["plafond"], o.get("abat", m["metal"]), m["dalle"])
    # titre du mur du fond
    y = YF
    zt = cfg.get("z_titre", 4.2)
    K.texte("Titre", cfg["nom"], 0.55, (0, y - 0.02, zt), m["texte"], relief=0.03)
    K.texte("Sous_titre", cfg["sous_titre"], 0.21, (0, y - 0.004, zt - 0.5), m["texte"], relief=0.006)
    K.boite("Titre_trait", (5.0, 0.016, 0.022), (0, y - 0.008, zt - 0.27), m["lisere"], col="Textes")
    K.texte("Fiction", "Jusqu'en 2026 : faits réels.  Après 2026 : " + cfg.get("mot_fiction", "inventions imaginées")
            + ".", 0.16, (0, y - 0.004, zt - 0.8), m["texte"], relief=0.004)


def _oeuvres(cfg, s, m, o):
    for oe in cfg["imaginees"]:
        x, y = oe["pos"]
        sx, sy, sz = oe.get("socle", SOCLE)
        K.socle("Socle_" + oe["court"], (sx, sy, sz), (x, y, 0), m)
        socle = [ob for ob in bpy.data.objects if ob.name.startswith("Socle_" + oe["court"])]
        objs = C.dans(oe["construire"]("Piece_" + oe["court"], m, o), Matrix.Translation((x, y, sz)))
        oe["objets"] = socle + objs
        yc = y - sy / 2 - oe.get("ecart_cartel", 0.68)          # pupitre bien detache du socle
        W.cartel("Cartel_" + oe["court"], (x, yc, 0), 0.0, str(oe["annee"]), oe["titre"], C.insecable(oe["cartel"]), m,
                 largeur=1.5, haut=1.0, inclinaison=math.radians(35), h_centre=0.56, taille_corps=0.058, car=43,
                 mention=cfg.get("mention_cartel", "INVENTION IMAGINÉE"))
        oe["cartel_pos"] = (x, yc)
    for oe in cfg.get("reelles", []):
        c = oe["court"]
        objs, inter, col = C.vitrine_murale("Vitrine_" + c, s, oe["mur"], oe["u"], m, o["vitre"],
                                            m.get("fond_vitrine", m["cartel"]), m["lisere"])
        objs += C.dans(oe["construire"]("Reel_" + c, m, o), inter)
        oe["objets"] = objs
        oe["vitrine_col"] = col
        oe["pos"] = tuple(inter.translation[:2])
        _, pos = C.cartel_mural("Cartel_" + c, s, oe["mur"], oe["u"] + DECALAGE_CARTEL, str(oe["annee"]),
                                oe["titre"], oe["cartel"], m)
        oe["cartel_pos"] = tuple(pos[:2])
    XM = s.largeur / 2
    yb = cfg.get("y_bancs", Y_BANCS)
    K.banc("Banc_gauche", (-XM + 0.55, yb, 0), math.radians(90), m)
    K.banc("Banc_droit", (XM - 0.55, yb, 0), math.radians(-90), m)


def _web(cfg, s, collisions_decor):
    toutes = cfg.get("reelles", []) + cfg["imaginees"]
    for oe in toutes:
        x, y = oe["pos"]
        W.grouper(oe["id"], (x, y, 0), oe["objets"])
        objs = [ob for ob in bpy.data.objects if ob.name.startswith("Cartel_" + oe["court"])]
        W.grouper("cartel_" + oe["court"], (*oe["cartel_pos"], 0), objs)
    d = bpy.data.objects.new("depart_visiteur", None)
    d.empty_display_type = "SINGLE_ARROW"
    d.empty_display_size = 0.6
    d.location = C.DEPART
    d["hauteur_yeux"] = 1.6
    K.lier(d, "Web")
    C.collisions_murs()
    for oe in cfg.get("reelles", []):
        centre, taille = oe["vitrine_col"]
        W.collision("col_vitrine_" + oe["court"], centre, taille)
    for i, oe in enumerate(cfg["imaginees"]):
        x, y = oe["pos"]
        sx, sy, sz = oe.get("socle", SOCLE)
        W.collision("col_socle_" + oe["court"], (x, y, (sz + oe.get("hauteur", 0.8)) / 2),
                    (sx, sy, sz + oe.get("hauteur", 0.8)))
        cx, cy = oe["cartel_pos"]
        W.collision(f"col_cartel_{oe['court']}", (cx, cy + 0.05, 0.44), (1.56, 0.86, 0.88))
    XM = s.largeur / 2
    for nom, x in (("gauche", -XM + 0.55), ("droit", XM - 0.55)):
        W.collision("col_banc_" + nom, (x, cfg.get("y_bancs", Y_BANCS), 0.45), (0.65, 1.85, 0.9))
    for i, (centre, taille) in enumerate(cfg.get("col_volume", []) + list(collisions_decor)):
        W.collision(f"col_decor_{i}", centre, taille)
    W.collision("col_sol", (0, 0, -0.05), (s.largeur, s.profondeur, 0.1))


def _lumieres(cfg, s, m):
    H, YF, XM = s.hauteur, s.profondeur / 2, s.largeur / 2
    hz = H - 0.40
    neutre = cfg.get("lumiere_neutre", (1.0, 0.94, 0.86))
    chaud = cfg.get("lumiere_chaude", (1.0, 0.80, 0.60))

    plafond = cfg.get("plafond", H)

    def spot(nom, pos, cible, w, angle, coul=neutre, flou=0.6, rayon=0.06):
        z = plafond(pos[0], pos[1]) if callable(plafond) else plafond
        return K.projecteur("L_" + nom, pos, cible, w, angle, coul, flou, rayon, m, z)

    for oe in cfg["imaginees"]:
        x, y = oe["pos"]
        sz = oe.get("socle", SOCLE)[2]
        h = oe.get("hauteur", 0.8)
        cote = -1 if x <= 0 else 1
        spot("Cle_" + oe["court"], (x - cote * 1.3, y - 2.6, hz), (x, y, sz + h * 0.5), 420, 30, neutre, 0.55)
        spot("Contre_" + oe["court"], (x + cote * 0.9, y + 2.4, hz), (x, y, sz + h * 0.4), 200, 36, chaud, 0.7)
        cx, cy = oe["cartel_pos"]
        spot("Cartel_" + oe["court"], (cx, cy - 1.6, hz), (cx, cy, 0.58), 150, 26, neutre, 0.7)
    for oe in cfg.get("reelles", []):
        u = oe["u"] + DECALAGE_CARTEL / 2
        spot("Reel_" + oe["court"], (-XM + 2.1, u, hz), (-XM, u, 1.5), 240, 56, neutre, 0.85)
    for sg in (-1, 1):
        spot(f"Fond_{'g' if sg < 0 else 'd'}", (sg * 2.4, YF - 2.4, hz), (sg * 2.4, YF, 3.6), 300, 66, chaud, 0.9)
    for i, yy in enumerate((-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)):
        K.lumiere_surface(f"L_Dalle_{i}", (0, yy, H - 0.06), (0, yy, 0), cfg.get("watts_dalles", 170), 2.4,
                          cfg.get("couleur_dalles", (1.0, 0.93, 0.84)), 0.58)
    if cfg.get("lumieres"):
        cfg["lumieres"](spot, hz)


def _cameras(cfg, s):
    XM = s.largeur / 2
    cams = {"ensemble": ((0.0, -9.6, 2.0), (0.0, 2.0), 18.0, 3.1)}      # cadre releve : volume et plafond visibles
    for oe in cfg["imaginees"]:
        x, y = oe["pos"]
        sz = oe.get("socle", SOCLE)[2]
        h = oe.get("hauteur", 0.8)
        cx, cy = oe["cartel_pos"]
        # de face, derriere le cartel : l'oeuvre et son cartel lisible dans la meme image
        # camera basse : le bord bas du cartel, plus proche, reste dans le champ
        cams["piece_" + oe["court"]] = ((x, y - 3.8 - 0.4 * h, 1.55), (x, y), 24.0, 0.95 + 0.35 * (sz + h - 0.7))
    for oe in cfg.get("reelles", []):
        u = oe["u"] + DECALAGE_CARTEL / 2
        cams["piece_" + oe["court"]] = ((-XM + 2.9, u - 0.35, 1.55), (-XM, u), 30.0, 1.45)
    cams.update(cfg.get("cameras", {}))
    for nom, (pos, cible, f, zc) in cams.items():
        K.camera("Cam_" + nom, pos, cible, f, zc)
    bpy.context.scene.camera = bpy.data.objects["Cam_ensemble"]


def _lumiere_web(ob):
    li = ob.data
    d = ob.matrix_world.to_3x3() @ Vector((0, 0, -1))
    coul = "#%02x%02x%02x" % tuple(int(round(255 * min(1, max(0, c)) ** (1 / 2.2))) for c in li.color)
    e = {"nom": ob.name, "couleur": coul, "position": W.vers_gltf(ob.matrix_world.translation),
         "intensite": round(li.energy / (4 * math.pi), 2), "watts_cycles": round(li.energy, 1)}
    if li.type == "SPOT":
        e.update(type="spot", cible=W.vers_gltf(ob.matrix_world.translation + d * 3.0), angle=round(li.spot_size, 3),
                 penombre=round(li.spot_blend, 2), ombre=False)
    else:
        e.update(type="point")
    return e


def _json(cfg, s, chemin, tris, taille):
    H, YF = s.hauteur, s.profondeur / 2
    mention = cfg.get("mention_json", "Invention imaginée")
    toutes = cfg.get("reelles", []) + cfg["imaginees"]
    oeuvres = [C.oeuvre_json(oe, oe["alt"], W.vers_gltf, mention) for oe in sorted(toutes, key=lambda o: o["annee"])]
    reference = [_lumiere_web(ob) for ob in bpy.data.objects if ob.type == "LIGHT"]
    hz = H - 0.40
    web = []
    for nom, sg in (("Oeuvres_gauche", -1), ("Oeuvres_droite", 1)):
        rang = [oe for oe in cfg["imaginees"] if (oe["pos"][0] <= 0) == (sg < 0)]
        if not rang:
            continue
        xs = sum(oe["pos"][0] for oe in rang) / len(rang)
        ys = sum(oe["pos"][1] for oe in rang) / len(rang)
        web.append({"nom": nom, "type": "spot", "couleur": "#fff4e6", "position": W.vers_gltf((xs * 0.5, ys - 3.4, hz)),
                    "cible": W.vers_gltf((xs, ys, 0.9)), "angle": 1.3, "penombre": 0.5, "intensite": 80.0,
                    "ombre": True, "remplace": ["L_Cle_" + oe["court"] for oe in rang]})
    web.append({"nom": "Plafond_avant", "type": "point", "couleur": "#fff6ea", "position": W.vers_gltf((0, -4.5, H - 0.5)),
                "intensite": 32.0, "ombre": False, "remplace": ["L_Dalle_0", "L_Dalle_1", "L_Dalle_2"]})
    web.append({"nom": "Plafond_arriere", "type": "point", "couleur": "#fff6ea", "position": W.vers_gltf((0, 4.5, H - 0.5)),
                "intensite": 32.0, "ombre": False, "remplace": ["L_Dalle_3", "L_Dalle_4", "L_Dalle_5"]})
    web.append({"nom": "Mur_du_fond", "type": "spot", "couleur": "#ffe8cc", "position": W.vers_gltf((0, YF - 4.0, hz)),
                "cible": W.vers_gltf((0, YF, 3.0)), "angle": 2.2, "penombre": 0.8, "intensite": 70.0, "ombre": False,
                "remplace": ["L_Fond_g", "L_Fond_d"]})
    if cfg.get("reelles"):
        us = [oe["u"] + DECALAGE_CARTEL / 2 for oe in cfg["reelles"]]
        um = sum(us) / len(us)
        web.append({"nom": "Vitrines_reelles", "type": "spot", "couleur": "#fff6ea",
                    "position": W.vers_gltf((-s.largeur / 2 + 3.0, um, hz)),
                    "cible": W.vers_gltf((-s.largeur / 2, um, 1.5)), "angle": 1.9, "penombre": 0.7, "intensite": 45.0,
                    "ombre": False, "remplace": ["L_Reel_" + oe["court"] for oe in cfg["reelles"]]})
    d = bpy.data.objects["depart_visiteur"]
    donnees = {
        "salle": cfg["nom"], "theme": cfg["theme"],
        "mention_fiction": "Jusqu'en 2026 : faits réels, avec leur source. Après 2026 : "
                           + cfg.get("mot_fiction", "inventions imaginées") + ".",
        "fichier": cfg["id"] + ".glb", "gabarit": C.GABARIT,
        "entree": {"noeud": "entree_salle", "largeur": C.LARGEUR_ENTREE, "hauteur": C.HAUTEUR_ENTREE},
        "unites": "mètres, Y vers le haut (glTF)", "repere": "gltf", "triangles": tris, "taille_octets": taille,
        "depart": {"noeud": "depart_visiteur", "position": W.vers_gltf(d.location), "cible": W.vers_gltf((0.0, 2.0, 1.4)),
                   "hauteur_yeux": 1.6, "regard": "vers -Z (fond de la salle)"},
        "oeuvres": oeuvres,
        "lumieres": web[:6],
        "lumieres_cycles_reference": reference,
        "collisions": {"prefixe": "col_", "note": "boîtes simples, à masquer à l'affichage (extras.collision = 1)"},
        "rendu_threejs": {
            "conseil": ("6 lumières temps réel au maximum (liste 'lumieres'), dont 2 avec ombres. Le .glb ne "
                        "contient aucune lumière ; dalles, liserés, décor des fenêtres et écrans restent visibles "
                        "par leurs matériaux émissifs. Verres en transparence mélangée (alpha)."),
            "renderer": {"toneMapping": "AgXToneMapping", "toneMappingExposure": cfg.get("exposition_web", 1.0),
                         "outputColorSpace": "SRGBColorSpace"},
            "ambiance": cfg.get("ambiance", {"type": "HemisphereLight", "ciel": "#f2ece2", "sol": "#4a3c30",
                                             "intensite": 0.45}),
        },
    }
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as fh:
        json.dump(donnees, fh, ensure_ascii=False, indent=2)


def construire(cfg):
    """Construit la salle, enregistre le .blend, exporte le .glb et le .json."""
    t0 = time.time()
    BLEND, GLB, JSON = _chemins(cfg)
    K.vider_scene()
    W.GENERE = os.path.join(K.ASSETS, cfg["genere"])
    shutil.rmtree(W.GENERE, ignore_errors=True)
    s = C.spec()
    etapes = []

    def etape(nom, fn):
        t = time.time()
        r = fn()
        print(f"ETAPE {nom} {time.time() - t:.1f}s", flush=True)
        etapes.append(nom)
        return r

    m, o = etape("materiaux", cfg["materiaux"])
    etape("architecture", lambda: _architecture(cfg, s, m, o))
    etape("oeuvres", lambda: _oeuvres(cfg, s, m, o))
    collisions = etape("decor", lambda: cfg["decor"](s, m, o) if cfg.get("decor") else []) or []
    etape("web", lambda: _web(cfg, s, collisions))
    etape("lumieres", lambda: _lumieres(cfg, s, m))
    etape("cameras", lambda: _cameras(cfg, s))
    W.basse_resolution_textes(3)
    W.appliquer_tuiles()
    fautes = W.verifier_materiaux()
    print("MATERIAUX non exportables :", fautes or "aucun", flush=True)
    K.regler_rendu()
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("ENREGISTRE", BLEND, flush=True)
    if "--sans-export" in sys.argv:
        return
    print("DOUBLE FACE", C.double_face(), "materiaux", flush=True)
    W.convertir_en_mesh()
    tris = W.triangles()
    taille = W.exporter_glb(GLB)
    _json(cfg, s, JSON, tris, taille)
    print(f"EXPORT {GLB} | triangles {tris} | {taille / 1e6:.2f} Mo | {time.time() - t0:.0f}s", flush=True)
