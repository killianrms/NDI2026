"""Reimporte un .glb dans un Blender vierge et verifie le contrat du site.

blender -b --factory-startup --python-exit-code 1 -P musee/scripts/verifier_glb.py -- musee/web/hasards_heureux.glb
"""
import os
import sys

import bpy

chemin = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=chemin)
obs = bpy.context.scene.objects
dg = bpy.context.evaluated_depsgraph_get()
tris = 0
for ob in obs:
    if ob.type == "MESH" and not ob.name.startswith("col_"):
        me = ob.evaluated_get(dg).to_mesh()
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        ob.evaluated_get(dg).to_mesh_clear()
noms = {o.name for o in obs}
fautes = []
for nom in ("oeuvre_plastique_mangeable", "oeuvre_batterie_sel", "depart_visiteur"):
    if nom not in noms:
        fautes.append("absent : " + nom)
for nom in ("oeuvre_plastique_mangeable", "oeuvre_batterie_sel"):
    if nom in noms and len(bpy.data.objects[nom].children_recursive) < 5:
        fautes.append("groupe presque vide : " + nom)
cols = [o for o in obs if o.name.startswith("col_")]
sol = min((o.matrix_world.translation.z for o in obs if o.name == "Sol"), default=None)
imgs = [(i.name, tuple(i.size)) for i in bpy.data.images]
trop = [i for i in imgs if max(i[1]) > 2048]
sans_tex = [m.name for m in bpy.data.materials if m.node_tree and not any(n.type == "TEX_IMAGE" for n in m.node_tree.nodes)]
print(f"VERIF fichier {os.path.getsize(chemin) / 1e6:.2f} Mo | objets {len(obs)} | triangles {tris}")
print(f"VERIF collisions {len(cols)} : {sorted(o.name for o in cols)}")
print(f"VERIF lumieres dans le glb : {sum(o.type == 'LIGHT' for o in obs)}")
print(f"VERIF images {len(imgs)} | > 2048 : {trop} | materiaux {len(bpy.data.materials)}")
print(f"VERIF depart {tuple(round(v, 2) for v in bpy.data.objects['depart_visiteur'].location)}")
print("VERIF fautes :", fautes or "aucune")
