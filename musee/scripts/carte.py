"""Carte du musee : la nef (scripts/hall.py) et l'entree des six salles, eclairage cinematographique.

Rejouable, en arriere-plan :
  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/carte.py -- [--rendu it2] [--spp 256]
            [--cam nef,dome,fenetre,escalier] [--pct 100] [--brume 0.0025]
Produit : carte/musee.blend ; avec --rendu, rendus/carte/<iteration>/<cam>.png (Cycles OptiX, 1920 x 1080).

Les salles appartiennent a leurs auteurs : la carte ne les importe pas et ne lit pas leurs scripts. Chaque
salle est representee par son entree (vestibule de 4 m portant son nom et sa couleur), dans l'emprise que
decrit carte/DISPOSITION-NEF.md.
"""
import argparse
import json
import math
import os
import sys
import time
import urllib.request

import bpy
from mathutils import Vector

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.normpath(os.path.join(ICI, ".."))
sys.path.insert(0, RACINE)
sys.path.insert(0, ICI)
import kit as K  # noqa: E402
import hall as H  # noqa: E402

BLEND = os.path.join(RACINE, "carte", "musee.blend")
VERROU = os.path.join(RACINE, ".rendu.lock")


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--rendu", default="")
    p.add_argument("--spp", type=int, default=256)
    p.add_argument("--pct", type=int, default=100)
    p.add_argument("--cam", default="nef,dome,fenetre,escalier")
    p.add_argument("--brume", type=float, default=0.006)
    return p.parse_args(a)


# ---------------------------------------------------------------- entrees des salles

def vestibules(m):
    """Vestibule de 4 m derriere chaque ouverture : sol, murs, plafond, nom et lumiere de la salle."""
    mur = K.mat_simple("Vest_mur", (0.32, 0.30, 0.28), 0.8)
    for ident, nom, s, y, teinte in H.SALLES:
        x0 = s * (H.DX + H.EP)
        x1 = x0 + s * 4.0
        a, b = sorted((x0, x1))
        L = H.LO + 1.0
        H.bx(f"Vest_sol_{ident}", a, y - L / 2, -0.3, b, y + L / 2, 0.0, m["sol"], col="Salles")
        H.bx(f"Vest_plafond_{ident}", a, y - L / 2, 3.8, b, y + L / 2, 4.1, mur, col="Salles")
        for c in (-1, 1):
            H.bx(f"Vest_cote_{ident}_{c}", a, y + c * L / 2 - 0.15, 0, b, y + c * L / 2 + 0.15, 3.8, mur, col="Salles")
        fa, fb = sorted((x1, x1 + s * 0.3))
        H.bx(f"Vest_fond_{ident}", fa, y - L / 2, 0, fb, y + L / 2, 3.8, mur, col="Salles")
        couleur = K.mat_simple(f"Vest_lisere_{ident}", (0.02, 0.02, 0.02), 0.5, emission=teinte, force=6.0)
        fa, fb = sorted((x1 - s * 0.01, x1 - s * 0.04))
        H.bx(f"Vest_lisere_{ident}", fa, y - L / 2 + 0.4, 0.6, fb, y + L / 2 - 0.4, 0.66, couleur, col="Salles")
        txt = K.mat_simple(f"Vest_nom_{ident}", (0.9, 0.85, 0.75), 0.4, emission=(1.0, 0.95, 0.85), force=1.5)
        K.texte(f"Vest_nom_{ident}", nom, 0.32 if len(nom) < 22 else 0.26, (x1 - s * 0.05, y, 2.3), txt,
                rot=(math.pi / 2, 0, -s * math.pi / 2), relief=0.01, col="Salles")
        li = bpy.data.lights.new(f"Vest_L_{ident}", "AREA")
        li.energy, li.color, li.size = 380, teinte, 2.5
        ob = bpy.data.objects.new(f"Vest_L_{ident}", li)
        ob.location = ((x0 + x1) / 2, y, 3.7)
        K.lier(ob, "Lumieres")


# ---------------------------------------------------------------- lumiere

def monde(brume):
    chemin = H.telecharger_hdri()          # meme parc que le panorama Nef_ciel du site web
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Ciel")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    fond = next(n for n in nt.nodes if n.type == "BACKGROUND")
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(chemin, check_existing=True)
    nt.links.new(env.outputs["Color"], fond.inputs["Color"])
    fond.inputs["Strength"].default_value = 0.35
    # vue directe (fenetres, verres) a pleine intensite, eclairage modere
    vue = nt.nodes.new("ShaderNodeBackground")
    vue.inputs["Strength"].default_value = 1.0
    nt.links.new(env.outputs["Color"], vue.inputs["Color"])
    chemin_l = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(chemin_l.outputs["Is Camera Ray"], mix.inputs["Fac"])
    nt.links.new(fond.outputs["Background"], mix.inputs[1])
    nt.links.new(vue.outputs["Background"], mix.inputs[2])
    sortie = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
    nt.links.new(mix.outputs["Shader"], sortie.inputs["Surface"])
    # soleil bas d'apres-midi, venant du sud-ouest : les fermes dessinent leurs ombres sur le sol
    soleil = bpy.data.lights.new("Soleil", "SUN")
    soleil.energy = 7.0
    soleil.angle = math.radians(0.8)
    soleil.color = (1.0, 0.86, 0.68)
    ob = bpy.data.objects.new("Soleil", soleil)
    ob.rotation_euler = (math.radians(56), 0, math.radians(-128))
    K.lier(ob, "Lumieres")
    if brume > 0:
        mat = bpy.data.materials.new("Brume")
        mat.use_nodes = True
        nt = mat.node_tree
        for n in list(nt.nodes):
            if n.type != "OUTPUT_MATERIAL":
                nt.nodes.remove(n)
        vol = nt.nodes.new("ShaderNodeVolumePrincipled")
        vol.inputs["Density"].default_value = brume
        vol.inputs["Anisotropy"].default_value = 0.55
        vol.inputs["Color"].default_value = (1.0, 0.97, 0.92, 1)
        nt.links.new(vol.outputs["Volume"], nt.nodes["Material Output"].inputs["Volume"])
        K.boite("Brume", (2 * H.DX - 0.1, 2 * H.DY - 0.1, 22.8), (0, 0, 11.45), mat, col="Exterieur")


def lumieres_interieures():
    """Globes des lampadaires, appliques des bas-cotes et douches de lumiere sur les oeuvres."""
    for ob in [o for o in bpy.data.objects if "_globe" in o.name and o.name.startswith("Lampadaire")]:
        li = bpy.data.lights.new("L_" + ob.name, "POINT")
        li.energy, li.color, li.shadow_soft_size = 45, (1.0, 0.78, 0.5), 0.15
        lo = bpy.data.objects.new("L_" + ob.name, li)
        lo.location = ob.matrix_world.translation
        ob.visible_shadow = False
        K.lier(lo, "Lumieres")
    for s in (-1, 1):            # bas-cotes : nappes chaudes sous les terrasses
        for y in range(-24, 20, 8):
            K.lumiere_surface(f"Bas_cote_{s}_{y}", (s * 8.5, y + 2, 3.95), (s * 8.5, y + 2, 0), 110, 1.6, (1.0, 0.8, 0.58))
    cibles = [(0, 0, 3.6), (-2.7, -18, 2.0), (2.7, -18, 2.0), (-2.7, -6, 2.0), (2.7, -6, 1.6), (-2.9, -12, 1.2),
              (2.9, -12, 1.2), (-2.9, 5, 1.2), (2.9, 5, 1.2)]
    for k, c in enumerate(cibles):
        s = -1 if c[0] > 0 else 1
        pos = (s * 6.3, c[1] - 2.5, 4.35) if c[0] else (5.5, -3.5, 4.35)
        K.projecteur(f"Douche_{k}", pos, c, 700 if k == 0 else 350, 22 if k == 0 else 16, (1.0, 0.9, 0.75), 0.5, 0.04)
    li = bpy.data.lights.new("Horloge_retro", "AREA")
    li.energy, li.color, li.size = 900, (1.0, 0.9, 0.75), 5.0
    ob = bpy.data.objects.new("Horloge_retro", li)
    ob.location = (0, H.DY + 0.6, 17.4)
    K.viser(ob, (0, 0, 17.4))
    K.lier(ob, "Lumieres")


# ---------------------------------------------------------------- cameras

def cameras():
    K.camera("Cam_nef", (0.0, -23.0, 1.6), (0.0, 20.0), 16.0, 12.0)      # depart du visiteur
    K.camera("Cam_fenetre", (0.6, 21.2, 4.5 + 1.6), (6.6, 27.0), 20.0, 8.2)  # terrasse nord, baie sur la ville
    # sous la coupole, regard leve vers le tambour et le dome
    cam = bpy.data.cameras.new("Cam_dome")
    cam.lens, cam.sensor_width, cam.clip_end = 13.0, 36, 200
    ob = bpy.data.objects.new("Cam_dome", cam)
    ob.location = (0.0, -15.5, 1.7)
    K.viser(ob, (0.0, 1.5, 24.0))
    K.lier(ob, "Cameras")
    K.camera("Cam_escalier", (-4.8, -1.0, 1.5), (0.5, 20.0), 18.0, 8.5)
    K.camera("Cam_exposition", (1.1, -10.5, 1.45), (0.0, 0.0), 30.0, 2.9)
    K.camera("Cam_entree", (3.75, 15.2, 1.6), (10.5, 16.0), 20.0, 2.7)
    for nom, dof, f in (("Cam_exposition", (0, 0, 3.8), 4.0), ("Cam_entree", (10.5, 16.0, 2.0), 5.6)):
        cam = bpy.data.objects[nom].data
        cam.dof.use_dof = True
        cam.dof.focus_distance = (Vector(dof) - bpy.data.objects[nom].location).length
        cam.dof.aperture_fstop = f


# ---------------------------------------------------------------- rendu avec verrou GPU

def rendre(cam, dossier, spp, pct):
    K.regler_rendu(spp, (1920, 1080), pct, 0.0)
    sc = bpy.context.scene
    sc.cycles.volume_bounces = 1
    sc.cycles.volume_step_rate = 4.0
    sc.cycles.transparent_max_bounces = 16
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
    m = H.construire()
    vestibules(m)
    monde(a.brume)
    lumieres_interieures()
    bpy.data.objects["Nef_ciel"].hide_render = True       # le ciel HDRI le remplace dans Cycles
    cameras()
    bpy.context.scene.camera = bpy.data.objects["Cam_nef"]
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
        rendre(cam, dossier, a.spp, a.pct)


if __name__ == "__main__":
    main()
