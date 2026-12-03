"""Carte complete du musee : le hall (scripts/hall.py) et les cinq salles autour de la place.

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/carte.py -- [--rendu it1] [--spp 256]
            [--cam place,entree,plan] [--pct 100]
Produit : carte/musee.blend ; avec --rendu, rendus/carte/<iteration>/<cam>.png (Cycles OptiX, 1920 x 1080).

Disposition identique au site (site/src/salles/disposition.js, via hall.placement_salle). Les salles sont
importees (append) depuis salles/<id>.blend sans modifier ces fichiers ; comme le site, la carte retire
seulement le bout du sas, son lisere, sa collision et le texte "Suite". Les salles pas encore construites
sont des volumes provisoires au gabarit commun (12 x 12 m et sas) portant leur nom.
"""
import argparse
import json
import math
import os
import sys
import time
import urllib.request

import bpy
from mathutils import Matrix, Vector

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, RACINE)
sys.path.insert(0, ICI)
import kit as K  # noqa: E402
import hall as HALL  # noqa: E402

BLEND = os.path.join(RACINE, "carte", "musee.blend")
VERROU = os.path.join(RACINE, ".rendu.lock")
HDRI = ("kloofendal_48d_partly_cloudy_puresky", "2k")

# Comme le site (monde.js) : bout du sas, son liseré, sa collision et le texte "Suite".
A_RETIRER = ("Sas_bout", "Sas_lisere_bout", "col_sas_bout", "Suite", "depart_visiteur")
# Gabarit des salles provisoires (disposition.js, COQUE), converti en Blender : (x, -z, y).
COQUE = [
    ("Mur_gauche", -6.3, 0, -6, -6, 4.2, 6), ("Mur_fond", -6.3, 0, -6.3, 6.3, 4.2, -6),
    ("Mur_entree", -6.3, 0, 6, 6.3, 4.2, 6.3), ("Mur_droit_a", 6, 0, -3.4, 6.3, 4.2, 6),
    ("Mur_droit_b", 6, 0, -6, 6.3, 4.2, -5.2), ("Mur_droit_linteau", 6, 2.7, -5.2, 6.3, 4.2, -3.4),
    ("Sas_cote_a", 6.3, 0, -3.4, 8.2, 2.7, -3.1), ("Sas_fond", 8.2, -0.3, -8, 8.5, 3, -3.1),
    ("Sas_retour", 6, 0, -7.7, 6.3, 2.7, -6.3), ("Sol", -6.3, -0.3, -6.3, 6.3, 0, 6.3),
    ("Plafond", -6.3, 4.2, -6.3, 6.3, 4.5, 6.3), ("Sas_sol", 6.3, -0.3, -7.7, 8.2, 0, -3.1),
    ("Sas_plafond", 6.3, 2.7, -7.7, 8.2, 3.0, -3.1),
]


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--rendu", default="")
    p.add_argument("--spp", type=int, default=256)
    p.add_argument("--pct", type=int, default=100)
    p.add_argument("--cam", default="place,entree,plan")
    return p.parse_args(a)


# ---------------------------------------------------------------- salles

def importer_salle(i, ident, nom):
    chemin = os.path.join(RACINE, "salles", ident + ".blend")
    centre, rot = HALL.placement_salle(i)
    racine = bpy.data.objects.new(f"Salle_{ident}", None)
    racine.empty_display_type = "CUBE"
    racine.empty_display_size = 6.0
    racine.matrix_world = Matrix.Translation(centre) @ Matrix.Rotation(rot, 4, "Z")
    col = K.collection(f"Salle_{ident}")
    col.objects.link(racine)
    if not os.path.exists(chemin):
        salle_provisoire(ident, nom, racine, col)
        return
    with bpy.data.libraries.load(chemin, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objets = [o for o in dst.objects if o is not None]
    for ob in list(objets):
        base = ob.name.split(".")[0]
        if ob.type == "CAMERA" or any(base.startswith(p) for p in A_RETIRER):
            objets.remove(ob)
            bpy.data.objects.remove(ob)
    for ob in objets:
        col.objects.link(ob)
    bpy.context.view_layer.update()
    for ob in objets:
        if ob.parent is None:
            ob.parent = racine
            ob.matrix_parent_inverse = Matrix.Identity(4)
        if ob.name.startswith("col_"):
            ob.hide_viewport = True
    print("SALLE", ident, len(objets), "objets", flush=True)


def salle_provisoire(ident, nom, racine, col):
    mur = K.mat_simple(f"Prov_mur_{ident}", (0.55, 0.52, 0.48), 0.85)
    sol = K.mat_simple(f"Prov_sol_{ident}", (0.30, 0.29, 0.28), 0.6)
    plaf = K.mat_simple(f"Prov_plafond_{ident}", (0.06, 0.06, 0.065), 0.9)
    txt = K.mat_simple(f"Prov_texte_{ident}", (0.9, 0.88, 0.82), 0.5, emission=(0.9, 0.88, 0.82), force=0.6)
    obs = []
    for n, x0, y0, z0, x1, y1, z1 in COQUE:
        mat = sol if n.endswith("sol") or n == "Sol" else plaf if "lafond" in n else mur
        obs.append(K.boite(f"{ident}_{n}", (x1 - x0, z1 - z0, y1 - y0), ((x0 + x1) / 2, -(z0 + z1) / 2, (y0 + y1) / 2),
                           mat, col=col.name))
    obs.append(K.texte(f"{ident}_titre", nom, 0.5, (0, 5.98, 2.6), txt, col=col.name))
    obs.append(K.texte(f"{ident}_mention", "Salle en préparation (volume provisoire)", 0.18, (0, 5.98, 2.0), txt,
                       col=col.name))
    for k, y in enumerate((-2.5, 2.5)):
        obs.append(K.lumiere_surface(f"{ident}_L_{k}", (0, y, 4.15), (0, y, 0), 260, 3.0, (1.0, 0.92, 0.82)))
        col.objects.link(obs[-1])
    for ob in obs:
        ob.parent = racine
        ob.matrix_parent_inverse = Matrix.Identity(4)
    print("SALLE", ident, "provisoire", flush=True)


# ---------------------------------------------------------------- lumiere et cameras

def monde():
    nom, res = HDRI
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
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Ciel")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    fond = next(n for n in nt.nodes if n.type == "BACKGROUND")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(chemin, check_existing=True)
    nt.links.new(env.outputs["Color"], fond.inputs["Color"])
    fond.inputs["Strength"].default_value = 1.0
    soleil = bpy.data.lights.new("Soleil", "SUN")
    soleil.energy = 3.5
    soleil.angle = math.radians(1.5)
    soleil.color = (1.0, 0.94, 0.86)
    ob = bpy.data.objects.new("Soleil", soleil)
    ob.rotation_euler = (math.radians(38), 0, math.radians(200))
    K.lier(ob, "Lumieres")


def camera_visee(nom, pos, cible, focale):
    cam = bpy.data.cameras.new(nom)
    cam.lens = focale
    cam.sensor_width = 36
    cam.clip_start = 0.1
    cam.clip_end = 200
    ob = bpy.data.objects.new(nom, cam)
    ob.location = pos
    K.viser(ob, cible)
    return K.lier(ob, "Cameras")


def cameras():
    camera_visee("Cam_place", (2.6, -8.4, 1.65), (-0.8, 3.0, 8.0), 14.0)
    cu = (HALL.PU0 + HALL.PU1) / 2
    camera_visee("Cam_entree", HALL.vers_monde(0, cu + 2.6, HALL.APO - 5.2, 1.6), HALL.vers_monde(0, cu, HALL.APO, 1.9),
                 20.0)
    cam = bpy.data.cameras.new("Cam_plan")
    cam.type = "ORTHO"
    cam.ortho_scale = 92
    cam.clip_start = 60 - 3.6          # coupe horizontale a 3,6 m : sous les plafonds des salles
    cam.clip_end = 80
    ob = bpy.data.objects.new("Cam_plan", cam)
    ob.location = (0, 0, 60)
    K.lier(ob, "Cameras")


def etiquettes_plan():
    """Noms poses a plat dans chaque salle, pour la seule vue en plan (non enregistres)."""
    mat = K.mat_simple("Plan_texte", (1, 1, 1), 0.5, emission=(1.0, 0.97, 0.9), force=4.0)
    obs = []
    for i, (ident, nom) in enumerate(HALL.SALLES):
        c, _ = HALL.placement_salle(i)
        mots = nom.split(" ")
        corps = " ".join(mots[:2]) + ("\n" + " ".join(mots[2:]) if len(mots) > 2 else "")
        # lisible depuis le haut, texte droit (non tourne avec la salle)
        obs.append(K.texte(f"Plan_{ident}", corps, 1.25, (c[0], c[1], 3.55), mat, rot=(0, 0, 0)))
    obs.append(K.texte("Plan_hall", "Place\nsous verrière", 1.1, (0, -2.6, 3.55), mat, rot=(0, 0, 0)))
    for ob in obs:
        ob.visible_glossy = False      # ni reflet ni ombre des etiquettes sur le sol
        ob.visible_shadow = False
    return obs


# ---------------------------------------------------------------- rendu avec verrou GPU

def rendre(cam, dossier, spp, pct):
    K.regler_rendu(spp, (1920, 1080), pct, 0.0)
    sc = bpy.context.scene
    sc.camera = bpy.data.objects["Cam_" + cam]
    sc.render.filepath = os.path.join(dossier, cam + ".png")
    while True:
        try:
            fd = os.open(VERROU, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"carte {cam} {os.getpid()} {time.ctime()}\n".encode())
            os.close(fd)
            break
        except FileExistsError:
            print("VERROU occupe, attente", flush=True)
            time.sleep(15)
    try:
        t = time.time()
        bpy.ops.render.render(write_still=True)
        print(f"RENDU {cam} {time.time() - t:.0f}s -> {sc.render.filepath}", flush=True)
    finally:
        os.remove(VERROU)


def main():
    a = args()
    K.vider_scene()
    HALL.construire()
    for i, (ident, nom) in enumerate(HALL.SALLES):
        importer_salle(i, ident, nom)
    monde()
    bpy.data.objects["Hall_ciel"].hide_render = True     # le ciel HDRI le remplace dans Cycles
    cameras()
    bpy.context.scene.camera = bpy.data.objects["Cam_place"]
    K.regler_rendu(a.spp, (1920, 1080), a.pct, 0.0)
    monde_actuel = bpy.context.scene.world
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("ENREGISTRE", BLEND, flush=True)
    assert bpy.context.scene.world == monde_actuel
    if not a.rendu:
        return
    dossier = os.path.join(RACINE, "rendus", "carte", a.rendu)
    os.makedirs(dossier, exist_ok=True)
    for cam in a.cam.split(","):
        if cam == "plan":
            etiquettes_plan()
        rendre(cam, dossier, a.spp, a.pct)


if __name__ == "__main__":
    main()
