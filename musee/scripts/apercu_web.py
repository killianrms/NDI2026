"""Apercu approche du rendu Three.js du site, pour calibrer les lumieres du JSON.

EEVEE sans lancer de rayons : lumieres ponctuelles directes, ombres sur les seuls spots 'ombre',
eclairage d'ambiance non occulte (HemisphereLight 0xdfe6ff / 0x4a3b30 a 0,6 du site, plus une
approximation de RoomEnvironment a 0,25), tonemapping AgX de base, exposition du JSON.

blender -b musee/salles/hasards_heureux.blend --python-exit-code 1 -P musee/scripts/apercu_web.py -- \
    --json musee/web/hasards_heureux.json --out <dossier> [--cam ensemble]
"""
import argparse
import json
import math
import os
import sys

import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument("--json", required=True)
p.add_argument("--out", required=True)
p.add_argument("--cam", default="ensemble")
p.add_argument("--env", type=float, default=0.25)
a = p.parse_args(sys.argv[sys.argv.index("--") + 1:])
d = json.load(open(a.json, encoding="utf-8"))


def vers_blender(v):
    return Vector((v[0], -v[2], v[1]))


def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


for ob in [o for o in bpy.data.objects if o.type == "LIGHT"]:
    bpy.data.objects.remove(ob)
for l in d["lumieres"]:
    genre = "SPOT" if l["type"] == "spot" else "POINT"
    li = bpy.data.lights.new("W_" + l["nom"], genre)
    li.energy = min(l["intensite"], 60) * 4 * math.pi
    li.color = lin(l["couleur"])
    li.shadow_soft_size = 0.05
    li.use_shadow = bool(l.get("ombre"))
    ob = bpy.data.objects.new(li.name, li)
    ob.location = vers_blender(l["position"])
    if genre == "SPOT":
        li.spot_size = min(l.get("angle", math.pi / 2), math.pi)
        li.spot_blend = l.get("penombre", 0.5)
        dirv = vers_blender(l["cible"]) - ob.location
        ob.rotation_euler = dirv.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(ob)

sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE"
try:
    sc.eevee.use_raytracing = False
except AttributeError:
    pass
w = sc.world
nt = w.node_tree
for n in list(nt.nodes):
    if n.type != "OUTPUT_WORLD":
        nt.nodes.remove(n)
sortie = next(n for n in nt.nodes if n.type == "OUTPUT_WORLD")
tc = nt.nodes.new("ShaderNodeTexCoord")
sep = nt.nodes.new("ShaderNodeSeparateXYZ")
nt.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
mr = nt.nodes.new("ShaderNodeMapRange")
mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = -1, 1
nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
mix = nt.nodes.new("ShaderNodeMix")
mix.data_type = "RGBA"
k = 0.6 / math.pi / 0.833
mix.inputs[6].default_value = (*[c * k + a.env for c in lin("#4a3b30")], 1)
mix.inputs[7].default_value = (*[c * k + a.env for c in lin("#dfe6ff")], 1)
nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
bg = nt.nodes.new("ShaderNodeBackground")
nt.links.new(mix.outputs[2], bg.inputs["Color"])
nt.links.new(bg.outputs["Background"], sortie.inputs["Surface"])
r = d.get("rendu_threejs", {}).get("renderer", {})
sc.view_settings.view_transform = "AgX" if "AgX" in r.get("toneMapping", "AgX") else "Standard"
sc.view_settings.look = "None"
sc.view_settings.exposure = math.log2(r.get("toneMappingExposure", 1.0))
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 50
for nom in a.cam.split(","):
    sc.camera = bpy.data.objects["Cam_" + nom]
    sc.render.filepath = os.path.join(os.path.abspath(a.out), "web_" + nom + ".png")
    bpy.ops.render.render(write_still=True)
    print("APERCU", sc.render.filepath, flush=True)
