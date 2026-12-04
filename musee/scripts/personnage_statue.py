# Personnage principal : statue romaine en marbre (buste de type César, corps sculpté et drapé).
#
# Repart du visiteur Rocketbox riggé et animé (site/public/modeles/visiteur-2.glb, Microsoft Rocketbox,
# licence MIT, voir site/public/modeles/LICENCE-Rocketbox.txt) : même squelette et mêmes animations
# (repos, marche, course, envol, air, reception), mêmes extras de vitesse. Le script :
#   - retire les cartes de cils et sourcils (une statue n'en a pas) ;
#   - remplace la peau et les vêtements par du marbre veiné (texture générée, cavités du modèle conservées) ;
#   - accentue le profil (nez droit et menton) ;
#   - ajoute une tunique, une jupe drapée à plis, un pan de toge en écharpe sur l'épaule gauche,
#     un liseré doré et une couronne de lauriers dorée, tous liés au squelette.
#
# Sortie : site/public/modeles/statue.glb (moins de 6 Mo, textures de 1024 px).
# Lancer :  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/personnage_statue.py
# Avec rendus de contrôle :  ... -P musee/scripts/personnage_statue.py -- --rendus <dossier>
import math
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SOURCE = os.path.join(RACINE, 'site', 'public', 'modeles', 'visiteur-2.glb')
SORTIE = os.path.join(RACINE, 'site', 'public', 'modeles', 'statue.glb')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RENDUS = ARGS[ARGS.index('--rendus') + 1] if '--rendus' in ARGS else None

TETE = {'Bip01 Head', 'Bip01 Neck'}
MAINS = ('Forearm', 'Hand', 'Finger')
JAMBES_BAS = ('Calf', 'Foot', 'Toe')


# ---------------------------------------------------------------- textures de marbre
def bruit(n, pente, graine):
    """Bruit fractal périodique (spectre en 1/f^pente), normalisé entre 0 et 1."""
    rng = np.random.default_rng(graine)
    f = np.fft.fftfreq(n)
    fx, fy = np.meshgrid(f, f)
    r = np.sqrt(fx * fx + fy * fy)
    r[0, 0] = 1
    spectre = np.fft.fft2(rng.standard_normal((n, n))) / r ** pente
    spectre[0, 0] = 0
    b = np.real(np.fft.ifft2(spectre))
    return (b - b.min()) / (b.max() - b.min())


def marbre(n, graine):
    """Marbre de Carrare : fond blanc chaud, grandes veines gris-bleu, fines veines, grain."""
    y, x = np.mgrid[0:n, 0:n] / n
    t1 = bruit(n, 1.6, graine)
    t2 = bruit(n, 1.9, graine + 1)
    grain = bruit(n, 0.6, graine + 2)
    phase = (x * 3 + y * 2) + t1 * 2.6  # périodique : 3 et 2 sont entiers
    veine = np.exp(-(np.sin(np.pi * phase) ** 2) / 0.004)
    fine = np.exp(-(np.sin(np.pi * ((x * 5 - y * 4) + t2 * 3.5)) ** 2) / 0.0012)
    nuage = t2 * 0.08
    fond = np.array([0.93, 0.915, 0.885])
    gris = np.array([0.50, 0.53, 0.58])
    c = fond[None, None, :] * (0.95 + 0.05 * grain[..., None] - nuage[..., None])
    a = np.clip(veine * 0.55 + fine * 0.35, 0, 0.7)[..., None]
    return c * (1 - a) + gris[None, None, :] * a


def image_depuis(nom, rgb):
    n = rgb.shape[0]
    img = bpy.data.images.new(nom, n, n, alpha=False)
    rgba = np.ones((n, n, 4), dtype=np.float32)
    rgba[..., :3] = np.clip(rgb, 0, 1)
    img.pixels.foreach_set(rgba.ravel())
    img.file_format = 'JPEG'
    img.pack()
    return img


def luminance_de(img, n):
    l, h = img.size
    px = np.empty(l * h * 4, dtype=np.float32)
    img.pixels.foreach_get(px)
    px = px.reshape(h, l, 4)
    pas = max(1, l // n)
    px = px[::pas, ::pas, :3][:n, :n]
    return px @ np.array([0.2126, 0.7152, 0.0722])


# ---------------------------------------------------------------- matériaux
def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def en_marbre(mat, graine, cavites):
    """Remplace la couleur de base par du marbre, en gardant un peu des cavités de la texture d'origine."""
    bsdf = principled(mat)
    lien = bsdf.inputs['Base Color'].links[0]
    noeud = lien.from_node
    n = 1024
    lum = luminance_de(noeud.image, n)
    lum = np.clip(lum / max(1e-3, np.median(lum)), 0.4, 1.3)
    rgb = marbre(n, graine) * (1 - cavites + cavites * lum)[..., None]
    ancienne = noeud.image
    noeud.image = image_depuis(mat.name + '_marbre', rgb)
    if ancienne.users == 0:
        bpy.data.images.remove(ancienne)
    bsdf.inputs['Roughness'].default_value = 0.4
    bsdf.inputs['Metallic'].default_value = 0.0


def materiau_drape():
    mat = bpy.data.materials.new('marbre_drape')
    mat.use_nodes = True
    mat.use_backface_culling = False  # glTF : doubleSided
    bsdf = principled(mat)
    tex = mat.node_tree.nodes.new('ShaderNodeTexImage')
    tex.image = image_depuis('drape_marbre', marbre(1024, 11))
    mat.node_tree.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.45
    return mat


def materiau_or():
    mat = bpy.data.materials.new('dorure')
    mat.use_nodes = True
    mat.use_backface_culling = False
    bsdf = principled(mat)
    bsdf.inputs['Base Color'].default_value = (0.83, 0.62, 0.26, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.32
    return mat


# ---------------------------------------------------------------- outils de maillage
def poids(obj):
    """Liste, par sommet, du dictionnaire {nom du groupe: poids}."""
    noms = {g.index: g.name for g in obj.vertex_groups}
    return [{noms[g.group]: g.weight for g in v.groups} for v in obj.data.vertices]


def somme(p, *motifs):
    return sum(w for nom, w in p.items() if any(m in nom for m in motifs))


def lier(obj, arm, groupes):
    """Attache un maillage au squelette ; groupes : liste par sommet de {os: poids}."""
    for i, g in enumerate(groupes):
        for nom, w in g.items():
            if w <= 0:
                continue
            vg = obj.vertex_groups.get(nom) or obj.vertex_groups.new(name=nom)
            vg.add([i], w, 'REPLACE')
    obj.parent = arm
    obj.matrix_parent_inverse = arm.matrix_world.inverted()
    mod = obj.modifiers.new('Armature', 'ARMATURE')
    mod.object = arm


def objet_bmesh(nom, bm, mats):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    obj = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(obj)
    for p in me.polygons:
        p.use_smooth = True
    return obj


def copie_partielle(corps, nom, garder, decaler):
    """Copie du corps réduite aux faces gardées, gonflée ; garde UV, matériaux et groupes."""
    obj = corps.copy()
    obj.data = corps.data.copy()
    obj.name = nom
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not garder(f)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.normal_update()
    for v in bm.verts:
        v.co += v.normal * decaler(v)
    bm.to_mesh(obj.data)
    bm.free()
    return obj


# ---------------------------------------------------------------- construction
def construire():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SOURCE)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    corps = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm)
    for o in list(bpy.data.objects):
        if o not in (arm, corps):
            bpy.data.objects.remove(o)

    mw = corps.matrix_world
    mwi = mw.inverted()
    ech = mw.to_scale().x  # le maillage est en centimètres : 1 m local = 1 / ech
    os_ = {b.name: arm.matrix_world @ b.head_local for b in arm.data.bones}
    # Repère : avant = direction du nez, gauche du personnage = cuisse gauche.
    tete = os_['Bip01 Head']
    avant = (os_['Bip01 MNose'] - tete)
    avant.z = 0
    avant.normalize()
    gauche = (os_['Bip01 L Thigh'] - os_['Bip01 R Thigh'])
    gauche.z = 0
    gauche.normalize()
    haut = Vector((0, 0, 1))

    # 1. Plus de cils ni de sourcils en cartes transparentes.
    mats = [m.name for m in corps.data.materials]
    bm = bmesh.new()
    bm.from_mesh(corps.data)
    if 'm014_opacity' in mats:
        i = mats.index('m014_opacity')
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == i], context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(corps.data)
    bm.free()
    if 'm014_opacity' in mats:
        corps.data.materials.pop(index=mats.index('m014_opacity'))

    # 2. Profil romain : nez allongé vers l'avant et un peu busqué, menton marqué.
    P = poids(corps)
    av_local = (mwi.to_3x3() @ avant).normalized()
    bas_local = (mwi.to_3x3() @ -haut).normalized()
    for v, p in zip(corps.data.vertices, P):
        nez = p.get('Bip01 MNose', 0)
        menton = p.get('Bip01 MJaw', 0)
        if nez > 0.2:
            v.co += (av_local * 0.006 * nez + bas_local * 0.002 * nez) / ech
        if menton > 0.5 and p.get('Bip01 MBottomLip', 0) < 0.2:
            v.co += av_local * 0.003 * menton / ech

    # 3. Marbre.
    for m in corps.data.materials:
        en_marbre(m, graine=3 if 'head' in m.name else 5, cavites=0.12 if 'head' in m.name else 0.3)
    drape = materiau_drape()
    dore = materiau_or()

    def monde(v):
        return mw @ v.co

    # Hauteurs utiles (monde).
    z_bassin = os_['Bip01 Pelvis'].z
    z_genou = (os_['Bip01 L Calf'].z + os_['Bip01 R Calf'].z) / 2
    z_epaule = (os_['Bip01 L Clavicle'].z + os_['Bip01 R Clavicle'].z) / 2
    sommets = [(monde(v), p) for v, p in zip(corps.data.vertices, P)]
    z_haut = max(q.z for q, _ in sommets)

    # 4. Tunique : torse et haut des cuisses, manches courtes, gonflés de 1,4 cm.
    poids_v = P

    def tronc(f):
        for v in f.verts:
            p = poids_v[v.index]
            if somme(p, 'Head', 'Neck', 'Eye', 'Jaw', 'Lip', 'Nose', 'Cheek', 'Brow', 'brow', 'Mouth', 'Caninus', 'Masseter') > 0.25:
                return False
            if somme(p, *MAINS) > 0.15 or somme(p, *JAMBES_BAS) > 0.1:
                return False
            if somme(p, 'UpperArm') > 0.75:
                return False
        return True

    tunique = copie_partielle(corps, 'tunique', tronc, lambda v: 0.014 / ech)
    tunique.data.materials.clear()
    tunique.data.materials.append(drape)
    for p in tunique.data.polygons:
        p.material_index = 0

    # 5. Jupe drapée : anneaux de la taille au genou, ajustés à la largeur du corps, plis verticaux.
    N, M = 56, 12
    z0, z1 = z_bassin + 0.06, z_genou - 0.12
    centre_jambes = (os_['Bip01 L Thigh'] + os_['Bip01 R Thigh']) / 2
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new('UVMap')
    anneaux = []
    groupes = []
    # Une seule ellipse pour tout le bassin et les cuisses (des tranches fines donnent des ressauts).
    tranche = [q for q, p in sommets if z1 - 0.02 < q.z < z0 + 0.02 and somme(p, *MAINS, 'UpperArm') < 0.2]
    xs = [(q - centre_jambes).dot(gauche) for q in tranche]
    ys = [(q - centre_jambes).dot(avant) for q in tranche]
    rx0 = (max(xs) - min(xs)) / 2 + 0.02
    ry0 = (max(ys) - min(ys)) / 2 + 0.025
    cx = (max(xs) + min(xs)) / 2
    cy = (max(ys) + min(ys)) / 2
    for j in range(M + 1):
        t = j / M
        z = z0 + (z1 - z0) * t
        rx = rx0 * (0.93 + 0.07 * min(1, t * 3)) + 0.05 * t
        ry = ry0 * (0.93 + 0.07 * min(1, t * 3)) + 0.04 * t
        anneau = []
        for i in range(N):
            a = 2 * math.pi * i / N
            pli = 1 + (0.015 + 0.07 * t) * math.sin(9 * a + 1.3 * t) + 0.025 * t * math.sin(17 * a)
            ourlet = -0.03 * t * max(0, math.cos(a))  # l'ourlet descend un peu sur le côté gauche
            q = centre_jambes + gauche * (cx + rx * pli * math.cos(a)) + avant * (cy + ry * pli * math.sin(a))
            q.z = z + ourlet
            anneau.append(bm.verts.new(q))
            # Poids : bassin en haut, cuisse du côté du sommet en bas.
            s = max(-1, min(1, math.cos(a) / 0.6))
            k = 0.85 * t ** 1.3
            groupes.append({'Bip01 Pelvis': 1 - k, 'Bip01 L Thigh': k * (1 + s) / 2, 'Bip01 R Thigh': k * (1 - s) / 2})
        anneaux.append(anneau)
    for j in range(M):
        for i in range(N):
            a, b = anneaux[j][i], anneaux[j][(i + 1) % N]
            c, d = anneaux[j + 1][(i + 1) % N], anneaux[j + 1][i]
            f = bm.faces.new((a, d, c, b))
            f.material_index = 1 if j == M - 1 else 0
            for boucle, (u, w) in zip(f.loops, ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))):
                boucle[uv].uv = (u / N * 2, w / M * 0.6)
    bm.normal_update()
    jupe = objet_bmesh('jupe', bm, [drape, dore])
    # Normales vers l'extérieur.
    me = jupe.data
    centre = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    if sum((p.center - centre).dot(p.normal) for p in me.polygons) < 0:
        for p in me.polygons:
            p.flip()
    lier(jupe, arm, groupes)

    # 6. Pan de toge en écharpe : de l'épaule gauche à la hanche droite, devant et derrière, plissé.
    p1 = os_['Bip01 L Clavicle'] + gauche * 0.06 + haut * 0.06
    p2 = centre_jambes - gauche * 0.17 + haut * 0.02
    axe = (p1 - p2).normalized()
    normale = axe.cross(avant).normalized()
    largeur = 0.1

    def bande(f):
        c = mw @ f.calc_center_median()
        return abs((c - p2).dot(normale)) < largeur and p2.z - 0.08 < c.z < p1.z + 0.1 and tronc(f)

    def relief(v):
        d = (mw @ v.co - p2).dot(normale) / largeur
        return (0.032 + 0.007 * (0.5 + 0.5 * math.cos(d * 3 * math.pi)) * (1 - min(1, abs(d)) ** 2)) / ech

    echarpe = copie_partielle(corps, 'echarpe', bande, relief)
    echarpe.data.materials.clear()
    echarpe.data.materials.append(drape)
    for p in echarpe.data.polygons:
        p.material_index = 0

    # 7. Couronne de lauriers dorée, nouée derrière, ouverte sur le front.
    crane = [q for q, p in sommets if somme(p, 'Head') > 0.5 and q.z > z_haut - 0.13]
    zc = z_haut - 0.07
    tr = [q for q in crane if abs(q.z - zc) < 0.02] or crane
    gx = [(q - tete).dot(gauche) for q in tr]
    gy = [(q - tete).dot(avant) for q in tr]
    cx, cy = (max(gx) + min(gx)) / 2, (max(gy) + min(gy)) / 2
    rx, ry = (max(gx) - min(gx)) / 2 + 0.005, (max(gy) - min(gy)) / 2 + 0.003
    bm = bmesh.new()

    def point(a, dz=0.0, dr=0.0):
        q = tete + gauche * (cx + (rx + dr) * math.sin(a)) + avant * (cy + (ry + dr) * math.cos(a))
        q.z = zc + dz - 0.004 * math.cos(a)  # à peine plus bas sur le front
        return q

    # Deux branches, de l'arrière vers l'avant de chaque côté, deux rangs de feuilles.
    for cote in (1, -1):
        angles = [cote * (math.pi - 0.15 - k * (math.pi - 0.55) / 24) for k in range(25)]
        for k, a in enumerate(angles[::2]):
            for rang, (dz, inclin) in enumerate(((0.008, 0.5), (-0.006, -0.35))):
                q = point(a + cote * 0.04 * rang, dz=dz, dr=0.006)
                tangente = (point(a - cote * 0.05) - point(a)).normalized()
                ext = (q - tete)
                ext.z = 0
                ext.normalize()
                # Feuille : ellipsoïde aplati orienté le long de la branche, relevé vers l'extérieur.
                x_ax = (tangente + haut * inclin).normalized()
                z_ax = ext
                y_ax = z_ax.cross(x_ax).normalized()
                z_ax = x_ax.cross(y_ax).normalized()
                rot = Matrix((x_ax, y_ax, z_ax)).transposed().to_4x4()
                taille = 1 - 0.35 * k / 12
                ech = Matrix.Diagonal((0.024 * taille, 0.009 * taille, 0.0025, 1))
                bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=1,
                                          matrix=Matrix.Translation(q + x_ax * 0.012) @ rot @ ech)
    # Bandeau sous les feuilles.
    pts = [bm.verts.new(point(2 * math.pi * k / 48, dz=-0.002, dr=0.002)) for k in range(48)]
    pts2 = [bm.verts.new(point(2 * math.pi * k / 48, dz=0.006, dr=0.002)) for k in range(48)]
    for k in range(48):
        bm.faces.new((pts[k], pts[(k + 1) % 48], pts2[(k + 1) % 48], pts2[k]))
    couronne = objet_bmesh('couronne', bm, [dore])
    lier(couronne, arm, [{'Bip01 Head': 1.0}] * len(couronne.data.vertices))

    # Tunique et écharpe sont des copies du corps : même parent, mêmes groupes, même modificateur Armature.
    return arm, corps


def exporter(arm):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.export_scene.gltf(
        filepath=SORTIE, export_format='GLB', export_image_format='AUTO', export_jpeg_quality=85,
        export_extras=True, export_animations=True, export_animation_mode='ACTIONS', export_skins=True,
        export_morph=False, export_apply=False, export_yup=True, export_lights=False, export_cameras=False,
    )
    print('ECRIT', SORTIE, os.path.getsize(SORTIE))


def rendre(arm, dossier):
    os.makedirs(dossier, exist_ok=True)
    scene = bpy.context.scene
    act = bpy.data.actions.get('repos')
    arm.animation_data_create()
    arm.animation_data.action = act
    if hasattr(arm.animation_data, 'action_slot') and act.slots:
        arm.animation_data.action_slot = act.slots[0]
    scene.frame_set(2)
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = 800, 1000
    scene.view_settings.view_transform = 'AgX'
    monde = bpy.data.worlds.new('fond')
    monde.use_nodes = True
    monde.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
    monde.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    scene.world = monde
    soleil = bpy.data.objects.new('soleil', bpy.data.lights.new('soleil', 'SUN'))
    soleil.data.energy = 3.5
    soleil.rotation_euler = (math.radians(50), 0, math.radians(30))
    scene.collection.objects.link(soleil)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    os_ = {b.name: arm.matrix_world @ b.head_local for b in arm.data.bones}
    tete = os_['Bip01 Head']
    avant = os_['Bip01 MNose'] - tete
    avant.z = 0
    avant.normalize()
    gauche = (os_['Bip01 L Thigh'] - os_['Bip01 R Thigh'])
    gauche.z = 0
    gauche.normalize()
    milieu = Vector((tete.x, tete.y, 0.95))
    vues = {
        'entier': (milieu + avant * 3.6 + gauche * 1.2 + Vector((0, 0, 0.3)), milieu, 50),
        'visage': (tete + avant * 0.75 + gauche * 0.35 + Vector((0, 0, 0.12)), tete + Vector((0, 0, 0.05)), 60),
        'profil': (tete + gauche * -0.8 + Vector((0, 0, 0.08)), tete + Vector((0, 0, 0.05)), 60),
    }
    for nom, (pos, cible, focale) in vues.items():
        cam.location = pos
        cam.rotation_euler = (cible - pos).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = focale
        scene.render.filepath = os.path.join(dossier, f'statue_{nom}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDU', scene.render.filepath)


if __name__ == '__main__':
    armature, _ = construire()
    exporter(armature)
    if RENDUS:
        rendre(armature, RENDUS)
