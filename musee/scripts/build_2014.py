"""Construit la salle 2014 et enregistre musee/salles/2014.blend.

blender -b --factory-startup --python-exit-code 1 -P musee/scripts/build_2014.py
"""
import os
import sys
import time

import bpy

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
import kit as K  # noqa: E402
import salle_2014 as S  # noqa: E402

BLEND = os.path.normpath(os.path.join(ICI, "..", "salles", "2014.blend"))


def main():
    K.vider_scene()
    for etape in S.ETAPES:
        t = time.time()
        etape()
        print(f"ETAPE {etape.__name__} {time.time() - t:.1f}s", flush=True)
    K.regler_rendu()
    os.makedirs(os.path.dirname(BLEND), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND)
    bpy.ops.file.make_paths_relative()
    bpy.ops.wm.save_mainfile()
    print("ENREGISTRE", BLEND)


main()
