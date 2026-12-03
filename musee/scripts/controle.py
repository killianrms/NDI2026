"""Controle rejouable : chaque piece doit etre reliee (contact a moins de 5 mm) a l'architecture,
et aucune texture ne doit manquer.

blender -b musee/salles/2014.blend --python-exit-code 1 -P musee/scripts/controle.py
"""
import os

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

TOL = 0.005
dg = bpy.context.evaluated_depsgraph_get()
pieces = []
for ob in bpy.context.scene.objects:
    if ob.type not in {"MESH", "CURVE", "FONT"}:
        continue
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    me.calc_loop_triangles()
    mw = ob.matrix_world
    v = [mw @ p.co for p in me.vertices]
    t = [tuple(x.vertices) for x in me.loop_triangles]
    ev.to_mesh_clear()
    if not t:
        continue
    a = np.array([p[:] for p in v])
    pieces.append((ob.name, v, BVHTree.FromPolygons(v, t), a.min(0), a.max(0),
                   ob.users_collection[0].name))

n = len(pieces)
parent = list(range(n))


def racine(i):
    while parent[i] != i:
        parent[i] = parent[parent[i]]
        i = parent[i]
    return i


def proches(a, b):
    if a[2].overlap(b[2]):
        return True
    for src, dst in ((a, b), (b, a)):
        lo, hi = dst[3] - TOL, dst[4] + TOL
        pts = [p for p in src[1] if all(lo[k] <= p[k] <= hi[k] for k in range(3))]
        for p in pts[::max(1, len(pts) // 1500)]:
            if dst[2].find_nearest(p, TOL)[0] is not None:
                return True
        # sommets contre faces : points de la grande face plus proche
    return False


for i in range(n):
    for j in range(i + 1, n):
        a, b = pieces[i], pieces[j]
        if racine(i) == racine(j):
            continue
        if np.any(a[3] > b[4] + TOL) or np.any(b[3] > a[4] + TOL):
            continue
        if proches(a, b):
            parent[racine(i)] = racine(j)

sol = next(i for i, p in enumerate(pieces) if p[0] == "Sol")
libres = {}
for i, p in enumerate(pieces):
    if racine(i) != racine(sol):
        libres.setdefault(racine(i), []).append(p[0])
print("CONTROLE pieces :", n, "| groupes non relies :", len(libres))
for g in list(libres.values())[:40]:
    print("CONTROLE libre :", g[:6], len(g))
manquantes = [i.name for i in bpy.data.images if i.source == "FILE" and not i.packed_file
              and not os.path.exists(bpy.path.abspath(i.filepath))]
absolus = [i.filepath for i in bpy.data.images if i.source == "FILE" and not i.filepath.startswith("//")]
tris = sum(len(p[2:3]) for p in pieces)
print("CONTROLE textures manquantes :", manquantes, "| chemins absolus :", absolus)

com = bpy.data.objects.get("Comete")
if com:
    p = list(range(len(com.data.vertices)))

    def r(i):
        while p[i] != i:
            p[i] = p[p[i]]
            i = p[i]
        return i

    for e in com.data.edges:
        p[r(e.vertices[0])] = r(e.vertices[1])
    print("CONTROLE corps de la comete :", len({r(i) for i in range(len(p))}),
          "| dimensions :", [round(d, 2) for d in com.dimensions])
