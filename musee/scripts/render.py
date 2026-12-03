"""Rend les cameras d'une salle.

blender -b musee/salles/2014.blend --python-exit-code 1 -P musee/scripts/render.py -- \
    --out musee/rendus/2014/it1 [--pct 100] [--spp 512] [--cam ensemble,piece] [--expo 0]
"""
import argparse
import os
import sys
import time

import bpy

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..")))
import kit as K  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--out", required=True)
p.add_argument("--pct", type=int, default=100)
p.add_argument("--spp", type=int, default=512)
p.add_argument("--cam", default="ensemble,piece")
p.add_argument("--expo", type=float, default=0.0)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])

K.regler_rendu(a.spp, (1920, 1080), a.pct, a.expo)
sc = bpy.context.scene
for nom in a.cam.split(","):
    sc.camera = bpy.data.objects["Cam_" + nom]
    sc.render.filepath = os.path.join(os.path.abspath(a.out), nom + ".png")
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDU {nom} {time.time() - t:.1f}s -> {sc.render.filepath}", flush=True)
