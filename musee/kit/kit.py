"""Kit d'architecture du musee : salle, materiaux, textes, socle, cartels, bancs,
projecteurs, cameras et reglages de rendu. Tout est parametrable par Palette et SalleSpec.

Convention : 1 unite = 1 m, Z vers le haut, l'entree regarde vers +Y (mur du fond en +Y).
"""
import math
import os
import textwrap
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Matrix, Vector

RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ASSETS = os.path.join(RACINE, "assets")


@dataclass
class Palette:
    mur: tuple = (4.3, 4.7, 5.6)       # teinte multipliee sur la texture
    sol: tuple = (0.38, 0.38, 0.39)
    plafond: tuple = (0.030, 0.032, 0.036)
    socle: tuple = (0.24, 0.24, 0.26)
    bois: tuple = (0.75, 0.62, 0.50)
    metal: tuple = (0.20, 0.21, 0.23)
    accent: tuple = (1.0, 0.62, 0.28)     # liseres lumineux
    texte: tuple = (0.92, 0.90, 0.85)


@dataclass
class SalleSpec:
    largeur: float = 14.0
    profondeur: float = 16.0
    hauteur: float = 6.2
    epaisseur: float = 0.3
    # porte dans le mur droit (+X) : (y_min, y_max, hauteur)
    porte: tuple = (4.9, 6.9, 2.8)
    liseres: bool = True
    palette: Palette = field(default_factory=Palette)


# ---------------------------------------------------------------- utilitaires

def vider_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def collection(nom):
    col = bpy.data.collections.get(nom)
    if col is None:
        col = bpy.data.collections.new(nom)
    if col.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(col)
    return col


def lier(ob, col="Decor"):
    collection(col).objects.link(ob)
    return ob


def objet_mesh(nom, verts, faces, mat=None, col="Decor", uvs=None, lisse=False):
    me = bpy.data.meshes.new(nom)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if uvs:
        couche = me.uv_layers.new(name="UVMap")
        i = 0
        for f in uvs:
            for uv in f:
                couche.data[i].uv = uv
                i += 1
    if lisse:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(nom, me)
    if mat:
        me.materials.append(mat)
    return lier(ob, col)


def uv_metres(me):
    """UV par projection selon la normale dominante, en metres (coordonnees locales)."""
    couche = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal
        axe = max(range(3), key=lambda a: abs(n[a]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if axe == 0:
                uv = (co.y, co.z)
            elif axe == 1:
                uv = (co.x, co.z)
            else:
                uv = (co.x, co.y)
            couche.data[li].uv = uv


def boite(nom, taille, pos, mat=None, biseau=0.0, rot=(0, 0, 0), col="Decor", segments=2):
    sx, sy, sz = (t / 2 for t in taille)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=2.0)
    bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
    if biseau > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=biseau, segments=segments,
                        affect="EDGES", profile=0.5)
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    uv_metres(me)
    ob = bpy.data.objects.new(nom, me)
    ob.location = pos
    ob.rotation_euler = rot
    if mat:
        me.materials.append(mat)
    return lier(ob, col)


def cylindre(nom, p0, p1, r, mat=None, r2=None, n=24, col="Decor", biseau=0.0):
    """Cylindre (ou tronc de cone) entre deux points."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r,
                          radius2=r if r2 is None else r2, depth=d.length)
    if biseau > 0:
        bords = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > 1.0]
        bmesh.ops.bevel(bm, geom=bords, offset=biseau, segments=2, affect="EDGES")
    for f in bm.faces:
        f.smooth = len(f.verts) == 4 and abs(f.normal.z) < 0.7
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    uv_metres(me)
    ob = bpy.data.objects.new(nom, me)
    ob.location = (p0 + p1) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = d.to_track_quat("Z", "Y")
    if mat:
        me.materials.append(mat)
    return lier(ob, col)


def tube(nom, points, r, mat, col="Decor", cyclique=False):
    cu = bpy.data.curves.new(nom, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for i, p in enumerate(points):
        sp.points[i].co = (*p, 1.0)
    sp.use_cyclic_u = cyclique
    ob = bpy.data.objects.new(nom, cu)
    cu.materials.append(mat)
    return lier(ob, col)


# ---------------------------------------------------------------- materiaux

def principled(nom):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    return m, nt, bsdf


def mat_simple(nom, couleur, rugosite=0.5, metal=0.0, emission=None, force=0.0,
               variation=0.0, grain=14.0):
    """Materiau uni ; variation > 0 ajoute une rugosite et une teinte irregulieres."""
    m, nt, b = principled(nom)
    b.inputs["Base Color"].default_value = (*couleur, 1)
    b.inputs["Roughness"].default_value = rugosite
    b.inputs["Metallic"].default_value = metal
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = force
    if variation > 0:
        tc = nt.nodes.new("ShaderNodeTexCoord")
        bruit = nt.nodes.new("ShaderNodeTexNoise")
        bruit.inputs["Scale"].default_value = grain
        bruit.inputs["Detail"].default_value = 6.0
        nt.links.new(tc.outputs["Object"], bruit.inputs["Vector"])
        rg = nt.nodes.new("ShaderNodeMapRange")
        rg.inputs["From Min"].default_value = 0.3
        rg.inputs["From Max"].default_value = 0.7
        rg.inputs["To Min"].default_value = max(0.02, rugosite - variation)
        rg.inputs["To Max"].default_value = min(1.0, rugosite + variation)
        nt.links.new(bruit.outputs["Fac"], rg.inputs["Value"])
        nt.links.new(rg.outputs["Result"], b.inputs["Roughness"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.15
        bp.inputs["Distance"].default_value = 0.004
        nt.links.new(bruit.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def image(asset, carte, couleur=False):
    chemin = os.path.join(ASSETS, asset, carte + ".jpg")
    if not os.path.exists(chemin):
        raise FileNotFoundError(chemin + " (lancer musee/scripts/fetch_assets.py)")
    img = bpy.data.images.load(chemin, check_existing=True)
    img.colorspace_settings.name = "sRGB" if couleur else "Non-Color"
    return img


def mat_pbr(nom, asset, tuile=2.0, teinte=(1, 1, 1), rug=(0.35, 0.9), normale=0.8,
            saturation=1.0, gamma=1.0):
    """Materiau PBR a partir d'un dossier Poly Haven. Les UV sont en metres ; tuile en metres."""
    m, nt, b = principled(nom)
    liens = nt.links
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "UVMap"
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / tuile, 1 / tuile, 1)
    liens.new(uv.outputs["UV"], mp.inputs["Vector"])

    def tex(carte, coul=False):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = image(asset, carte, coul)
        liens.new(mp.outputs["Vector"], t.inputs["Vector"])
        return t

    hsv = nt.nodes.new("ShaderNodeHueSaturation")
    hsv.inputs["Saturation"].default_value = saturation
    liens.new(tex("diff", True).outputs["Color"], hsv.inputs["Color"])
    gm = nt.nodes.new("ShaderNodeGamma")
    gm.inputs["Gamma"].default_value = gamma
    liens.new(hsv.outputs["Color"], gm.inputs["Color"])
    mix = nt.nodes.new("ShaderNodeVectorMath")
    mix.operation = "MULTIPLY"
    mix.inputs[1].default_value = teinte
    liens.new(gm.outputs["Color"], mix.inputs[0])
    liens.new(mix.outputs["Vector"], b.inputs["Base Color"])
    rg = nt.nodes.new("ShaderNodeMapRange")
    rg.inputs["To Min"].default_value, rg.inputs["To Max"].default_value = rug
    liens.new(tex("rough").outputs["Color"], rg.inputs["Value"])
    liens.new(rg.outputs["Result"], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.uv_map = "UVMap"
    nm.inputs["Strength"].default_value = normale
    liens.new(tex("nor").outputs["Color"], nm.inputs["Color"])
    liens.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def materiaux_salle(pal):
    return {
        "mur": mat_pbr("Mur_enduit", "plastered_wall_04", 2.4, pal.mur, (0.40, 0.95), 1.6, 0.3, 3.0),
        "sol": mat_pbr("Sol_beton", "concrete_floor_02", 2.5, pal.sol, (0.16, 0.62), 0.6, 0.3),
        "plafond": mat_simple("Plafond", pal.plafond, 0.85, variation=0.1, grain=3),
        "socle": mat_pbr("Socle_beton", "concrete_floor_02", 1.4, pal.socle, (0.35, 0.75), 0.5, 0.2),
        "bois": mat_pbr("Bois", "fine_grained_wood", 0.6, pal.bois, (0.30, 0.6), 0.6),
        "metal": mat_simple("Metal_sombre", pal.metal, 0.38, 1.0, variation=0.14, grain=30),
        "lisere": mat_simple("Lisere", (0.02, 0.02, 0.02), 0.5, emission=pal.accent, force=1.6),
        "texte": mat_simple("Texte", pal.texte, 0.6, emission=pal.texte, force=0.85),
        "texte_doux": mat_simple("Texte_doux", pal.texte, 0.6, emission=pal.texte, force=0.45),
        "panneau": mat_simple("Panneau", (0.006, 0.007, 0.009), 0.55, variation=0.08, grain=8),
    }


# ---------------------------------------------------------------- textes

def texte(nom, corps, taille, pos, mat, rot=(math.pi / 2, 0, 0), align="CENTER",
          relief=0.0, interligne=1.15, col="Textes", largeur_car=None):
    """Texte (police integree de Blender, accents complets). Par defaut face a -Y."""
    cu = bpy.data.curves.new(nom, "FONT")
    if largeur_car:
        corps = "\n".join(textwrap.fill(par, largeur_car) for par in corps.split("\n"))
    cu.body = corps
    cu.size = taille
    cu.align_x = align
    cu.align_y = "CENTER"
    cu.space_line = interligne
    cu.extrude = relief
    if relief:
        cu.bevel_depth = min(0.006, relief * 0.3)
    ob = bpy.data.objects.new(nom, cu)
    ob.location = pos
    ob.rotation_euler = rot
    cu.materials.append(mat)
    return lier(ob, col)


# ---------------------------------------------------------------- architecture

def construire_salle(spec=None, materiaux=None):
    """Sol, plafond, 4 murs (porte avec sas ferme dans le mur droit), plinthes lumineuses,
    solives et rails au plafond. Retourne le dictionnaire de materiaux.
    materiaux : dictionnaire facultatif (memes cles que materiaux_salle), par exemple les
    materiaux exportables en glTF de kit/web.py ; par defaut, materiaux_salle(palette)."""
    spec = spec or SalleSpec()
    m = materiaux if materiaux is not None else materiaux_salle(spec.palette)
    L, P, H, e = spec.largeur, spec.profondeur, spec.hauteur, spec.epaisseur
    x, y = L / 2, P / 2

    def paroi(nom, x0, x1, y0, y1, z0, z1, mat):
        ob = boite(nom, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                   mat, col="Architecture")
        # UV continues d'un bloc a l'autre : decalage par la position monde
        couche = ob.data.uv_layers["UVMap"]
        for p in ob.data.polygons:
            axe = max(range(3), key=lambda a: abs(p.normal[a]))
            dec = [(ob.location.y, ob.location.z), (ob.location.x, ob.location.z),
                   (ob.location.x, ob.location.y)][axe]
            for li in p.loop_indices:
                couche.data[li].uv.x += dec[0]
                couche.data[li].uv.y += dec[1]
        return ob

    paroi("Sol", -x - e, x + e, -y - e, y + e, -e, 0, m["sol"])
    paroi("Plafond", -x - e, x + e, -y - e, y + e, H, H + e, m["plafond"])
    paroi("Mur_fond", -x - e, x + e, y, y + e, 0, H, m["mur"])
    paroi("Mur_entree", -x - e, x + e, -y - e, -y, 0, H, m["mur"])
    paroi("Mur_gauche", -x - e, -x, -y, y, 0, H, m["mur"])
    if spec.porte:
        p0, p1, ph = spec.porte
        paroi("Mur_droit_a", x, x + e, -y, p0, 0, H, m["mur"])
        paroi("Mur_droit_b", x, x + e, p1, y, 0, H, m["mur"])
        paroi("Mur_droit_linteau", x, x + e, p0, p1, ph, H, m["mur"])
        s = 1.9        # largeur du couloir apres la porte
        bout = p1 + 2.5  # le couloir tourne vers +Y jusque-la
        xa, xb = x + e, x + e + s
        paroi("Sas_sol", xa, xb, p0 - e, bout, -e, 0, m["sol"])
        paroi("Sas_plafond", xa, xb, p0 - e, bout, ph, ph + e, m["plafond"])
        paroi("Sas_cote_a", xa, xb, p0 - e, p0, 0, ph, m["mur"])
        paroi("Sas_fond", xb, xb + e, p0 - e, bout + e, -e, ph + e, m["mur"])
        paroi("Sas_bout", x, xb, bout, bout + e, -e, ph + e, m["mur"])
        if bout > y + e:
            paroi("Sas_retour", x, xa, y + e, bout, 0, ph, m["mur"])
        jour = (1.0, 0.72, 0.42)
        # source cachee au-dela du coude : la lumiere s'echappe vers la salle
        lumiere_surface("L_sas_coude", (xa + 0.9, bout - 0.35, ph - 0.12), (xb, p1 + 0.5, 0.6), 95, 0.9,
                        jour)
        lumiere_surface("L_sas_seuil", (xa + 0.75, p0 + 0.10, 1.9), (x - 1.6, p1 + 0.2, 0.0), 70, 0.35,
                        jour, 1.4)
        for nom, taille, pos in (
                ("fond", (0.025, bout - p0 - 0.1, 0.035), (xb - 0.0125, (p0 + bout) / 2, 0.09)),
                ("bout", (xb - xa - 0.1, 0.025, 0.035), ((xa + xb) / 2, bout - 0.0125, 0.09)),
                ("haut", (0.035, bout - p0 - 0.1, 0.025), (xb - 0.0175, (p0 + bout) / 2, ph - 0.0125))):
            boite("Sas_lisere_" + nom, taille, pos, m["lisere"], col="Architecture")
        huisserie = mat_simple("Huisserie", (0.035, 0.036, 0.040), 0.62, 0.2)
        for nom, yy in (("a", p0), ("b", p1)):
            boite("Chambranle_" + nom, (e + 0.06, 0.07, ph), (x + e / 2, yy, ph / 2), huisserie, 0.012)
        boite("Chambranle_haut", (e + 0.06, p1 - p0 + 0.07, 0.08), (x + e / 2, (p0 + p1) / 2, ph),
              huisserie, 0.012)
        lumiere_surface("L_sas", (x + e + 1.0, (p0 + p1) / 2, ph - 0.03), (x + e + 1.0, (p0 + p1) / 2, 0),
                        25, 0.8, (1.0, 0.75, 0.5))

    if spec.liseres:
        h, ep = 0.035, 0.025
        boite("Lisere_fond", (L - 0.1, ep, h), (0, y - ep / 2, 0.09), m["lisere"], col="Architecture")
        boite("Lisere_gauche", (ep, P - 0.1, h), (-x + ep / 2, 0, 0.09), m["lisere"], col="Architecture")
        if spec.porte:
            p0, p1, _ = spec.porte
            for nom, a, b in (("a", -y + 0.05, p0 - 0.1), ("b", p1 + 0.1, y - 0.05)):
                boite("Lisere_droit_" + nom, (ep, b - a, h), (x - ep / 2, (a + b) / 2, 0.09),
                      m["lisere"], col="Architecture")
    # plinthes
    boite("Plinthe_fond", (L, 0.03, 0.07), (0, y - 0.015, 0.035), m["metal"], 0.006, col="Architecture")
    boite("Plinthe_gauche", (0.03, P, 0.07), (-x + 0.015, 0, 0.035), m["metal"], 0.006, col="Architecture")
    # solives et rails
    n = int(P // 2.2)
    for i in range(n):
        yy = -y + (i + 0.5) * P / n
        boite(f"Solive_{i}", (L, 0.18, 0.22), (0, yy, H - 0.11), m["plafond"], 0.012, col="Architecture")
    for i, xx in enumerate((-4.6, -1.8, 1.8, 4.6)):
        boite(f"Rail_{i}", (0.06, P - 0.2, 0.05), (xx * L / 14, 0, H - 0.245), m["metal"], 0.008,
              col="Architecture")
    return m


def main_courante(nom, p0, p1, mur_normale, m, hauteur=0.92):
    """Main courante continue fixee au mur (p0, p1 : points au sol contre le mur)."""
    n = Vector(mur_normale)
    a = Vector(p0) + n * 0.09 + Vector((0, 0, hauteur))
    b = Vector(p1) + n * 0.09 + Vector((0, 0, hauteur))
    cylindre(nom, a, b, 0.025, m["bois"])
    nb = max(2, int((b - a).length / 1.4) + 1)
    for i in range(nb):
        q = a.lerp(b, (i + 0.04) / (nb - 1 + 0.08))
        pm = q - n * 0.095 + Vector((0, 0, -0.07))
        tube(f"{nom}_patte{i}", [pm, q + Vector((0, 0, -0.07)), q], 0.009, m["metal"])


def socle(nom, taille, pos, m, lisere=True):
    """Socle bas sur retrait lumineux ; pos = centre au sol."""
    sx, sy, sz = taille
    x, y, z = pos
    boite(nom + "_retrait", (sx - 0.24, sy - 0.24, 0.07), (x, y, z + 0.035), m["panneau"])
    boite(nom, (sx, sy, sz - 0.06), (x, y, z + 0.06 + (sz - 0.06) / 2), m["socle"], 0.025, segments=3)
    if lisere:
        for suf, tx, ty, dx, dy in (("av", sx - 0.3, 0.012, 0, -(sy / 2 - 0.115)),
                                    ("ar", sx - 0.3, 0.012, 0, sy / 2 - 0.115),
                                    ("g", 0.012, sy - 0.3, -(sx / 2 - 0.115), 0),
                                    ("d", 0.012, sy - 0.3, sx / 2 - 0.115, 0)):
            boite(f"{nom}_led_{suf}", (tx, ty, 0.016), (x + dx, y + dy, z + 0.045), m["lisere"])


def banc(nom, pos, angle, m, longueur=1.8, dossier=True):
    """Banc bois et metal, 0.46 m d'assise. angle = rotation Z ; l'assis regarde vers -Y local."""
    base = Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, "Z")

    def piece(suf, taille, p, mat, bis=0.008, rx=0.0):
        ob = boite(f"{nom}_{suf}", taille, (0, 0, 0), mat, bis, col="Mobilier")
        ob.matrix_world = base @ Matrix.Translation(p) @ Matrix.Rotation(rx, 4, "X")
        return ob

    for i in range(4):
        piece(f"lame{i}", (longueur, 0.105, 0.045), (0, -0.19 + i * 0.125, 0.455), m["bois"])
    for i, xx in enumerate((-longueur / 2 + 0.18, longueur / 2 - 0.18)):
        piece(f"pied{i}a", (0.06, 0.06, 0.435), (xx, -0.19, 0.2175), m["metal"])
        piece(f"pied{i}b", (0.06, 0.06, 0.435), (xx, 0.19, 0.2175), m["metal"])
        piece(f"traverse{i}", (0.06, 0.46, 0.045), (xx, 0, 0.415), m["metal"])
        if dossier:
            piece(f"montant{i}", (0.05, 0.035, 0.50), (xx, 0.253, 0.66), m["metal"], rx=-0.13)
    if dossier:
        piece("dossier0", (longueur, 0.035, 0.11), (0, 0.233, 0.74), m["bois"], rx=-0.13)
        piece("dossier1", (longueur, 0.035, 0.11), (0, 0.250, 0.87), m["bois"], rx=-0.13)


def cartel_lutrin(nom, pos, angle, annee, titre, corps, m, largeur=1.08, haut=0.76,
                  inclinaison=math.radians(48), h_centre=0.96, taille_corps=0.0455):
    """Cartel incline sur pied central decale (approche en fauteuil possible).
    angle = rotation Z ; le lecteur est du cote -Y local."""
    base = Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, "Z")
    plan = base @ Matrix.Translation((0, 0, h_centre)) @ Matrix.Rotation(inclinaison, 4, "X")
    p = boite(nom + "_plaque", (largeur, haut, 0.035), (0, 0, 0), m["panneau"], 0.008, col="Mobilier")
    p.matrix_world = plan
    cadre = boite(nom + "_fond", (largeur + 0.05, haut + 0.05, 0.022), (0, 0, 0), m["metal"], 0.006,
                  col="Mobilier")
    cadre.matrix_world = plan @ Matrix.Translation((0, 0, -0.022))
    pied_y = 0.17
    z_haut = h_centre + pied_y * math.tan(inclinaison) - 0.06
    pm = boite(nom + "_pied", (0.12, 0.09, z_haut), (0, 0, 0), m["metal"], 0.01, col="Mobilier")
    pm.matrix_world = base @ Matrix.Translation((0, pied_y + 0.02, z_haut / 2))
    s = boite(nom + "_semelle", (0.62, 0.42, 0.025), (0, 0, 0), m["metal"], 0.008, col="Mobilier")
    s.matrix_world = base @ Matrix.Translation((0, pied_y + 0.02, 0.0125))
    gauche = -largeur / 2 + 0.055

    def ligne(suf, txt, taille, v, mat, interligne=1.15):
        ob = texte(f"{nom}_{suf}", txt, taille, (0, 0, 0), mat, align="LEFT", interligne=interligne)
        ob.matrix_world = plan @ Matrix.Translation((gauche, v, 0.0195))
        return ob

    ligne("annee", annee, 0.135, haut / 2 - 0.09, m["texte"])
    ligne("titre", titre, 0.087, haut / 2 - 0.218, m["texte"])
    boite_trait = boite(nom + "_trait", (largeur - 0.11, 0.006, 0.002), (0, 0, 0), m["lisere"],
                        col="Mobilier")
    boite_trait.matrix_world = plan @ Matrix.Translation((0, haut / 2 - 0.285, 0.0185))
    ob = ligne("corps", corps, taille_corps, 0, m["texte"], 1.16)
    ob.data.align_y = "TOP"
    ob.matrix_world = plan @ Matrix.Translation((gauche, haut / 2 - 0.35, 0.0195))


# ---------------------------------------------------------------- lumieres et cameras

def viser(ob, cible):
    d = Vector(cible) - Vector(ob.location)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def lumiere_surface(nom, pos, cible, watts, taille, couleur=(1, 1, 1), taille_y=None):
    li = bpy.data.lights.new(nom, "AREA")
    li.energy = watts
    li.color = couleur
    li.size = taille
    if taille_y:
        li.shape = "RECTANGLE"
        li.size_y = taille_y
    ob = bpy.data.objects.new(nom, li)
    ob.location = pos
    viser(ob, cible)
    return lier(ob, "Lumieres")


def projecteur(nom, pos, cible, watts, angle=40, couleur=(1, 1, 1), flou=0.6, rayon=0.05,
               m=None, plafond=None):
    """Spot. Si m et plafond sont fournis, ajoute le boitier et sa tige jusqu'au plafond."""
    li = bpy.data.lights.new(nom, "SPOT")
    li.energy = watts
    li.color = couleur
    li.spot_size = math.radians(angle)
    li.spot_blend = flou
    li.shadow_soft_size = rayon
    ob = bpy.data.objects.new(nom, li)
    ob.location = pos
    viser(ob, cible)
    lier(ob, "Lumieres")
    if m and plafond:
        p = Vector(pos)
        d = (Vector(cible) - p).normalized()
        arriere = p - d * 0.30
        avant = p - d * (rayon + 0.015)
        cylindre(nom + "_boitier", arriere, avant, 0.095, m["metal"], n=24, biseau=0.01)
        lentille = mat_simple(nom + "_lentille", (0.02, 0.02, 0.02), 0.3, emission=couleur, force=2.5)
        cylindre(nom + "_verre", avant, avant + d * 0.006, 0.062, lentille)
        c = (arriere + avant) / 2
        cylindre(nom + "_tige", c, (c.x, c.y, plafond), 0.012, m["metal"], n=10)
    return ob


def camera(nom, pos, cible_xy, focale, z_centre):
    """Camera de niveau (verticales droites) ; le cadrage vertical se fait par decentrement."""
    cam = bpy.data.cameras.new(nom)
    cam.lens = focale
    cam.sensor_width = 36
    ob = bpy.data.objects.new(nom, cam)
    ob.location = pos
    dx, dy = cible_xy[0] - pos[0], cible_xy[1] - pos[1]
    dist = math.hypot(dx, dy)
    ob.rotation_euler = (math.pi / 2, 0, -math.atan2(dx, dy))
    cam.shift_y = (z_centre - pos[2]) / dist * focale / 36
    cam.clip_start = 0.1
    cam.clip_end = 100
    return lier(ob, "Cameras")


def regler_rendu(echantillons=512, resolution=(1920, 1080), pourcent=100, exposition=0.0):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    # OptiX en priorite ; CUDA en repli (serveur sous WSL, ou OptiX ne s'initialise pas)
    for type_gpu in ("OPTIX", "CUDA"):
        try:
            prefs.compute_device_type = type_gpu
        except TypeError:
            continue
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == type_gpu
        if any(d.use for d in prefs.devices):
            break
    else:
        raise RuntimeError("Aucun GPU OptiX ou CUDA disponible")
    c = sc.cycles
    c.device = "GPU"
    c.samples = echantillons
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.008
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    c.denoising_use_gpu = True
    c.max_bounces = 10
    c.diffuse_bounces = 5
    c.glossy_bounces = 4
    c.sample_clamp_indirect = 4.0
    c.blur_glossy = 0.8
    c.caustics_reflective = False
    c.caustics_refractive = False
    sc.render.resolution_x, sc.render.resolution_y = resolution
    sc.render.resolution_percentage = pourcent
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except TypeError:
        pass
    sc.view_settings.exposure = exposition
    w = sc.world or bpy.data.worlds.new("Monde")
    sc.world = w
    w.use_nodes = True
    fond = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    fond.inputs["Color"].default_value = (0.0, 0.0, 0.0, 1)
