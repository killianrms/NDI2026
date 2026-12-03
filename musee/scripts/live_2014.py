"""Rejoue la construction de la salle 2014 dans une fenetre Blender ouverte, une etape par appel.

Aucun rendu, aucune suppression des objets existants : tout est construit dans une scene "Salle2014".
Appels successifs (le module reste en memoire) :
    import sys; sys.path.insert(0, r"<projet>/musee/scripts"); import live_2014; live_2014.etape(0)
    ... jusqu'a live_2014.etape(len(live_2014.S.ETAPES) - 1)
"""
import os
import sys

import bpy

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
import kit as K  # noqa: E402
import salle_2014 as S  # noqa: E402

NOM = "Salle2014"


def _scene():
    sc = bpy.data.scenes.get(NOM) or bpy.data.scenes.new(NOM)
    for w in bpy.context.window_manager.windows:
        w.scene = sc
    return sc


def _vues(camera=False):
    for w in bpy.context.window_manager.windows:
        for zone in w.screen.areas:
            if zone.type != "VIEW_3D":
                continue
            esp = zone.spaces.active
            r = esp.region_3d
            if camera:
                esp.shading.type = "MATERIAL"
                r.view_perspective = "CAMERA"
            else:
                from mathutils import Euler, Vector
                r.view_perspective = "PERSP"
                r.view_location = Vector((0, 0.5, 1.8))
                r.view_distance = 22
                r.view_rotation = Euler((1.15, 0, 0.55)).to_quaternion()
            zone.tag_redraw()


def etape(i):
    sc = _scene()
    with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
        S.ETAPES[i]()
    dernier = i == len(S.ETAPES) - 1
    _vues(camera=dernier)
    print("etape", i + 1, "/", len(S.ETAPES), S.ETAPES[i].__name__)
