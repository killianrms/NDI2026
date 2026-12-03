"""Controle des interpenetrations entre pieces des oeuvres et du mobilier (triangles qui se coupent).

blender -b musee/salles/hasards_heureux.blend --python-exit-code 1 -P musee/scripts/intersections.py
Les contacts voulus (objet pose sur le socle, cable dans sa pince...) sont listes a part via ATTENDUS.
"""
import bpy
from mathutils.bvhtree import BVHTree

COLS = {"Oeuvres", "Mobilier"}
# paires de prefixes dont le contact est voulu (emboitement constructif)
ATTENDUS = [("Casserole", "Electrode"), ("Electrode", "Pince"), ("Pince", "Cable"), ("Cable", "Ampoule_socle"),
            ("Eau", "Electrode"), ("Eau", "Spaghetti"), ("Eau", "Casserole"),
            ("Casserole_anse", "Casserole"), ("Plaque", "Plaque_"), ("Ampoule_douille", "Ampoule"),
            ("Ampoule_support", "Filament"), ("Ampoule_support", "Ampoule_douille"), ("Etiquette", "Etiquette"),
            ("Etiquette", "Signe"), ("Etiquette", "Electrode"), ("Etiquette", "Pince"), ("Jauge", "Jauge"),
            ("Saliere", "Saliere"), ("Tasse", "Tasse_anse"), ("Tasse", "Cafe"), ("Cafe", "Cafe"),
            ("Cafe", "Petri"), ("Petri", "Petri"), ("Bouteille", "Petri_gelose"), ("Colonie", "Petri_gelose"),
            ("Colonie", "Cafe_tache"), ("Colonie", "Bouteille"), ("Eclat", "Petri_gelose"), ("Bouchon", "Petri"),
            ("Tasse", "Petri_boite"), ("Suspension", "Suspension"), ("Etagere", "Etagere"), ("Cartel", "Cartel"),
            ("Banc", "Banc"), ("Cristal", "Casserole"), ("Cristal", "Plaque"), ("Cristal", "Sel"),
            ("Sel", "Plaque"), ("Cristal", "Eau"), ("Spaghetti_cuit", "Eau"), ("Spaghetti_dur", "Eau"),
            ("Cristal", "Spaghetti_cuit"), ("Cristal", "Spaghetti_dur"), ("Cafe_tache", "Bouteille"),
            ("Cafe_tache", "Eclat"), ("Cafe_filet", "Cafe_tache")]


def attendu(a, b):
    return any((a.startswith(x) and b.startswith(y)) or (a.startswith(y) and b.startswith(x)) for x, y in ATTENDUS)


dg = bpy.context.evaluated_depsgraph_get()
pieces = []
for ob in bpy.context.scene.objects:
    if ob.type not in {"MESH", "CURVE", "FONT"} or not ({c.name for c in ob.users_collection} & COLS):
        continue
    if ob.name.startswith("Socle"):
        continue
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    mw = ob.matrix_world
    v = [mw @ p.co for p in me.vertices]
    t = [tuple(x.vertices) for x in me.loop_triangles]
    ob.evaluated_get(dg).to_mesh_clear()
    if t:
        lo = [min(p[i] for p in v) for i in range(3)]
        hi = [max(p[i] for p in v) for i in range(3)]
        pieces.append((ob.name, BVHTree.FromPolygons(v, t, epsilon=0.0), lo, hi))

inattendus, voulus = [], 0
for i in range(len(pieces)):
    for j in range(i + 1, len(pieces)):
        a, b = pieces[i], pieces[j]
        if any(a[2][k] > b[3][k] or b[2][k] > a[3][k] for k in range(3)):
            continue
        n = len(a[1].overlap(b[1]))
        if not n:
            continue
        if attendu(a[0], b[0]):
            voulus += 1
        else:
            inattendus.append((n, a[0], b[0]))
inattendus.sort(reverse=True)
print(f"INTERSECTIONS pieces {len(pieces)} | contacts voulus {voulus} | inattendues {len(inattendus)}")
for n, x, y in inattendus:
    print(f"INTERSECTIONS {n:5d}  {x}  <->  {y}")
