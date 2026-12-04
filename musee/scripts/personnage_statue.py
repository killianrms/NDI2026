# Personnage principal : statue romaine héroïque en marbre (tête de type César, corps nu sculpté, toge drapée).
#
# Repart du visiteur Rocketbox riggé et animé (site/public/modeles/visiteur-2.glb, Microsoft Rocketbox,
# licence MIT, voir site/public/modeles/LICENCE-Rocketbox.txt) : même squelette et mêmes animations
# (repos, marche, course, envol, air, reception), mêmes extras de vitesse. Le script :
#   - ne garde du modèle d'origine que les mains (plus aucun vêtement moderne) ;
#   - sculpte un corps nu musclé en métaballes (pectoraux, abdominaux, deltoïdes, biceps, quadriceps,
#     mollets, pieds), dont les poids viennent du modèle d'origine (même déformation en marche et course) ;
#   - remplace la tête par celle du buste « Marble Bust 01 » de Poly Haven (CC0, glTF 1k téléchargé ;
#     --buste <fichier.gltf> pour un fichier local), liée aux os de la tête et du cou ;
#   - drape une toge : jupe plissée sur le bassin, bourrelet à la taille, pan sur l'épaule gauche ;
#   - chausse des sandales (semelles et lanières), pose une couronne de lauriers et une fibule dorées ;
#   - cuit dans une seule texture (2048 px) un marbre veiné multiplié par l'occlusion ambiante.
#
# Sortie : site/public/modeles/statue.glb (moins de 6 Mo).
# Lancer :  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/personnage_statue.py
# Avec rendus de contrôle :  ... -P musee/scripts/personnage_statue.py -- --rendus <dossier>
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SOURCE = os.path.join(RACINE, 'site', 'public', 'modeles', 'visiteur-2.glb')
SORTIE = os.path.join(RACINE, 'site', 'public', 'modeles', 'statue.glb')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RENDUS = ARGS[ARGS.index('--rendus') + 1] if '--rendus' in ARGS else None
TEXTURE = 2048
ECH = 0.01  # le maillage réuni est dans le repère du squelette (centimètres) : 1 cm local = 0,01 m
VISIBLE = 0.575  # rayon visible d'une métaballe (raideur 2, seuil 0,6) / rayon nominal

X = Vector((1, 0, 0))  # gauche du personnage
Y = Vector((0, 1, 0))  # arrière (le nez regarde vers -Y)
Z = Vector((0, 0, 1))


# ---------------------------------------------------------------- outils
def somme(p, *motifs):
    return sum(w for nom, w in p.items() if any(m in nom for m in motifs))


def poids(obj):
    noms = {g.index: g.name for g in obj.vertex_groups}
    return [{noms[g.group]: g.weight for g in v.groups} for v in obj.data.vertices]


def objet(nom, me):
    obj = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def objet_bmesh(nom, bm):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return objet(nom, me)


def evalue(obj):
    """Maillage évalué (métaballes converties, modificateurs appliqués) dans un nouvel objet."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    nouveau = objet(obj.name + '_m', me)
    nouveau.matrix_world = obj.matrix_world.copy()
    bpy.data.objects.remove(obj)
    for p in me.polygons:
        p.use_smooth = True
    return nouveau


def decimer(obj, faces):
    n = len(obj.data.polygons)
    if n > faces:
        mod = obj.modifiers.new('allege', 'DECIMATE')
        mod.ratio = faces / n
        obj = evalue(obj)
    print('FACES', obj.name, n, '->', len(obj.data.polygons))
    return obj


def donner_poids(obj, groupes):
    for i, g in enumerate(groupes):
        for nom, w in g.items():
            if w > 1e-3:
                vg = obj.vertex_groups.get(nom) or obj.vertex_groups.new(name=nom)
                vg.add([i], w, 'REPLACE')


class Transfert:
    """Poids du modèle d'origine au point le plus proche de sa surface (interpolés sur le triangle)."""

    def __init__(self, corps, P):
        mw = corps.matrix_world
        self.co = [mw @ v.co for v in corps.data.vertices]
        self.tris = [tuple(t.vertices) for t in corps.data.loop_triangles]
        self.P = P
        self.bvh = BVHTree.FromPolygons(self.co, self.tris)

    def __call__(self, q, filtre=None):
        loc, _, i, _ = self.bvh.find_nearest(q)
        t = self.tris[i]
        w = poly_3d_calc([self.co[k] for k in t], loc)
        res = {}
        for k, a in zip(t, w):
            for nom, b in self.P[k].items():
                res[nom] = res.get(nom, 0) + a * b
        if filtre:
            res = filtre(res)
        tot = sum(res.values()) or 1
        return {n: v / tot for n, v in res.items()}


def sans_visage(p):
    """Le corps et le drapé ne suivent pas les os du visage."""
    r = {}
    for n, w in p.items():
        if n.startswith('Bip01 ') and n not in ('Bip01 Head', 'Bip01 Neck') and any(
                m in n for m in ('Eye', 'Jaw', 'Lip', 'Nose', 'Cheek', 'brow', 'Mouth', 'Caninus', 'Masseter', 'Tongue')):
            n = 'Bip01 Head'
        r[n] = r.get(n, 0) + w
    return r


# ---------------------------------------------------------------- métaballes
class Metaballes:
    def __init__(self, nom, resolution):
        self.mb = bpy.data.metaballs.new(nom)
        self.mb.resolution = resolution
        self.mb.render_resolution = resolution
        self.mb.threshold = 0.6
        self.obj = objet(nom, self.mb)

    def _el(self, type_, c, r, negatif=False):
        e = self.mb.elements.new(type=type_)
        e.co = c
        e.radius = r / VISIBLE
        e.stiffness = 2.0
        e.use_negative = negatif
        return e

    def bille(self, c, r, negatif=False):
        return self._el('BALL', c, r, negatif)

    def ell(self, c, rx, ry, rz, rot=None):
        r = max(rx, ry, rz)
        e = self._el('ELLIPSOID', c, r)
        e.size_x, e.size_y, e.size_z = rx / r, ry / r, rz / r
        if rot:
            e.rotation = rot
        return e

    def membre(self, a, b, r, rb=None, decal=Vector()):
        """Capsule de a à b (rayon visible r) ; avec rb, deux demi-capsules pour l'effilement."""
        if rb is not None:
            m = a.lerp(b, 0.5)
            self.membre(a, m.lerp(b, 0.15), r, decal=decal)
            self.membre(m.lerp(a, 0.15), b, rb, decal=decal)
            return
        d = b - a
        e = self._el('CAPSULE', (a + b) / 2 + decal, r)
        e.size_x = d.length / 2  # demi-longueur absolue
        e.rotation = X.rotation_difference(d.normalized())


def corps_sculpte(os_, cou):
    """Corps nu héroïque, du cou aux chevilles et aux poignets (la tête et les mains restent d'origine).
    cou = (cx, cy, rx, ry, z) : section du cou du buste juste au-dessus de sa coupe ; le cou du corps y arrive
    à peine plus large (il cache la coupe) puis rentre dans le buste, sans bourrelet."""
    m = Metaballes('Corps', 0.009)
    # Tronc.
    ccx, ccy, crx, cry, cz = cou
    # Cou : s'arrête 2 cm au-dessus de la section mesurée (aucune marche visible hors du cou du buste).
    m.ell(Vector((ccx, ccy, cz - 0.05)), (crx - 0.001) / 0.70, (cry - 0.001) / 0.70, 0.07)  # cou
    m.ell(Vector((0, -0.005, 1.44)), 0.07, 0.058, 0.07)  # base du cou
    m.ell(Vector((0, 0.035, 1.47)), 0.055, 0.035, 0.05)  # nuque
    m.ell(Vector((0, 0.02, 1.30)), 0.135, 0.092, 0.16)  # cage thoracique
    m.ell(Vector((0, 0.02, 1.39)), 0.16, 0.075, 0.07)  # haut du torse
    m.ell(Vector((0, -0.005, 1.12)), 0.118, 0.08, 0.12)  # ventre
    m.ell(Vector((0, 0.01, 0.95)), 0.145, 0.095, 0.10)  # bassin
    for s in (1, -1):
        rot_pec = Quaternion(Y, -s * 0.25)
        m.ell(Vector((s * 0.072, -0.052, 1.345)), 0.075, 0.042, 0.055, rot_pec)  # pectoraux
        for z in (1.215, 1.145, 1.075):
            m.ell(Vector((s * 0.034, -0.068, z)), 0.03, 0.022, 0.03)  # abdominaux
        m.ell(Vector((s * 0.112, -0.005, 1.10)), 0.045, 0.065, 0.085)  # obliques
        m.ell(Vector((s * 0.1, 0.055, 1.27)), 0.07, 0.055, 0.13)  # grands dorsaux
        m.ell(Vector((s * 0.09, 0.03, 1.475)), 0.08, 0.048, 0.03, Quaternion(Y, s * 0.35))  # trapèzes
        m.bille(Vector((s * 0.075, 0.07, 0.88)), 0.075)  # fessiers
        # Bras.
        S, E, W = os_[f'Bip01 {"L" if s > 0 else "R"} UpperArm'], os_[f'Bip01 {"L" if s > 0 else "R"} Forearm'], \
            os_[f'Bip01 {"L" if s > 0 else "R"} Hand']
        axe = (E - S).normalized()
        rot_bras = X.rotation_difference(axe)
        m.ell(S + axe * 0.02 + Vector((s * 0.008, 0, 0)), 0.07, 0.058, 0.05, rot_bras)  # deltoïde
        # Bras galbé : humérus fin, biceps bombé devant (plus haut vers le coude), triceps derrière, coude
        # resserré ; avant-bras épais près du coude (fléchisseurs, brachio-radial) puis poignet plat et fin.
        m.membre(S, E, 0.033)
        lg = (E - S).length
        m.ell(S.lerp(E, 0.56) + Vector((0, -0.017, 0)), lg * 0.27, 0.034, 0.036, rot_bras)  # biceps
        m.ell(S.lerp(E, 0.36) + Vector((s * 0.004, 0.019, 0)), lg * 0.3, 0.036, 0.037, rot_bras)  # triceps
        m.bille(E + Vector((0, 0.006, 0)), 0.03)  # coude
        axe_ab = (W - E).normalized()
        rot_ab = X.rotation_difference(axe_ab)
        la = (W - E).length
        m.membre(E, W.lerp(E, 0.04), 0.024)
        m.ell(E.lerp(W, 0.27) + Vector((s * 0.006, -0.008, 0)), la * 0.3, 0.039, 0.035, rot_ab)  # fléchisseurs
        m.ell(E.lerp(W, 0.2) + Vector((s * 0.014, -0.012, 0)), la * 0.24, 0.026, 0.028, rot_ab)  # brachio-radial
        m.ell(E.lerp(W, 0.82), la * 0.2, 0.027, 0.02, rot_ab)  # poignet aplati
        # Jambes.
        cote = 'L' if s > 0 else 'R'
        H, K, A = os_[f'Bip01 {cote} Thigh'], os_[f'Bip01 {cote} Calf'], os_[f'Bip01 {cote} Foot']
        m.membre(H + Vector((s * 0.01, 0, 0)), H.lerp(K, 0.55), 0.078)
        m.membre(H.lerp(K, 0.45), K, 0.064)
        m.bille(H.lerp(K, 0.78) + Vector((-s * 0.022, -0.028, 0)), 0.042)  # vaste interne
        m.bille(H.lerp(K, 0.4) + Vector((s * 0.01, -0.035, 0)), 0.05)  # droit fémoral
        m.bille(K + Vector((0, -0.004, 0.01)), 0.036)  # genou
        m.membre(K, A, 0.04)
        m.ell(K.lerp(A, 0.3) + Vector((-s * 0.006, 0.028, 0)), 0.052, 0.05, 0.1)  # mollet
        m.bille(A + Vector((0, 0, 0)), 0.03)  # cheville
        # Pied nu (semelle de sandale dessous).
        m.bille(Vector((s * 0.113, 0.045, 0.05)), 0.034)  # talon
        m.ell(Vector((s * 0.128, -0.035, 0.045)), 0.04, 0.085, 0.028)
        m.ell(Vector((s * 0.142, -0.125, 0.032)), 0.04, 0.042, 0.018)  # orteils
    return decimer(evalue(m.obj), 26000)


def cheveux(tete_pts, graine=7):
    """Boucles courtes sculptées : petites billes posées sur le crâne au-dessus de la ligne des cheveux."""
    rng = random.Random(graine)
    candidats = []
    for q, n in tete_pts:
        if abs(q.x) > 0.068 and q.z < 1.715:
            continue  # oreilles
        if (q.y > 0.02 and q.z > 1.615) or (q.y > -0.07 and q.z > 1.705) or q.z > 1.752:
            candidats.append((q, n))
    rng.shuffle(candidats)
    gardes = []
    for q, n in candidats:
        if all((q - g).length > 0.0115 for g, _ in gardes):
            gardes.append((q, n))
    m = Metaballes('Boucles', 0.0035)
    for q, n in candidats[::2]:  # calotte continue sous les boucles
        m.bille(q - n * 0.002, 0.0075)
    for q, n in gardes:
        r = rng.uniform(0.0068, 0.0085)
        c = q - n * 0.001
        m.bille(c, r)
        t = n.cross(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), -1.5))).normalized()  # mèches vers le bas
        m.bille(c + t * 0.007 + n * 0.0005, r * 0.62)  # queue de la mèche
    return decimer(evalue(m.obj), 9000)


# ---------------------------------------------------------------- tête de buste antique
BUSTE_URL = 'https://dl.polyhaven.org/file/ph-assets/'
BUSTE_FICHIERS = {
    'marble_bust_01_1k.gltf': 'Models/gltf/1k/marble_bust_01/marble_bust_01_1k.gltf',
    'marble_bust_01.bin': 'Models/gltf/8k/marble_bust_01/marble_bust_01.bin',
    'textures/marble_bust_01_diff_1k.jpg': 'Models/jpg/1k/marble_bust_01/marble_bust_01_diff_1k.jpg',
    'textures/marble_bust_01_nor_gl_1k.jpg': 'Models/jpg/1k/marble_bust_01/marble_bust_01_nor_gl_1k.jpg',
    'textures/marble_bust_01_rough_1k.jpg': 'Models/jpg/1k/marble_bust_01/marble_bust_01_rough_1k.jpg',
}


def fichier_buste():
    """Buste « Marble Bust 01 » de Poly Haven (CC0), glTF 1k : téléchargé une fois (données seules)."""
    if '--buste' in ARGS:
        return ARGS[ARGS.index('--buste') + 1]
    import tempfile
    import urllib.request
    dossier = os.path.join(tempfile.gettempdir(), 'ndi_marble_bust_01')
    for local, distant in BUSTE_FICHIERS.items():
        chemin = os.path.join(dossier, local)
        if not os.path.exists(chemin):
            os.makedirs(os.path.dirname(chemin), exist_ok=True)
            urllib.request.urlretrieve(BUSTE_URL + distant, chemin)
    return os.path.join(dossier, 'marble_bust_01_1k.gltf')


def tete_buste():
    """Tête et cou du buste, posés à la place de la tête Rocketbox (même hauteur, même échelle) et liés à l'os
    de la tête (le bas du cou suit l'os du cou)."""
    avant = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=fichier_buste())
    nouveaux = [o for o in bpy.data.objects if o not in avant]
    b = next(o for o in nouveaux if o.type == 'MESH')
    for o in nouveaux:
        if o is not b:
            bpy.data.objects.remove(o)
    b.data.transform(b.matrix_world)
    b.parent = None
    b.matrix_world = Matrix.Identity(4)
    # Sommet du crâne du buste à 0,515 m, menton à 0,27 m ; tête Rocketbox : 1,81 m et 1,565 m.
    b.data.transform(Matrix.Translation((0.004, 0.004, 1.295)))
    coupe = 1.295 + 0.25  # plus bas, le cou du buste s'évase déjà vers les épaules
    bm = bmesh.new()
    bm.from_mesh(b.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.z for v in f.verts) < coupe], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(b.data)
    bm.free()
    b.name = 'tete'
    pts = [v.co.copy() for v in b.data.vertices]
    groupes = []
    for q in pts:
        k = max(0.0, min(1.0, (q.z - 1.545) / 0.05))
        groupes.append({'Bip01 Head': k, 'Bip01 Neck': 1 - k} if k < 1 else {'Bip01 Head': 1.0})
    donner_poids(b, groupes)
    mat = b.data.materials[0]
    mat.name = 'buste'
    # Marbre du buste éclairci pour s'accorder au corps (texture 1k, repackée en JPEG à l'export).
    for n in mat.node_tree.nodes:
        if n.type == 'TEX_IMAGE' and n.image and 'diff' in n.image.name:
            im = n.image
            px = list(im.pixels)
            for i in range(0, len(px), 4):
                for c in range(3):
                    px[i + c] = min(1.0, 0.3 + 0.8 * px[i + c])
            im.pixels = px
            im.pack()
    for p in b.data.polygons:
        p.use_smooth = True
    return b, pts


# ---------------------------------------------------------------- drapé
def toge(corps_pts, os_):
    """Jupe plissée (bassin et cuisses), avec poids qui suivent bassin et cuisses."""
    N, M = 72, 22
    z0, z1 = 1.005, 0.56  # au genou : plus bas, la toge cachait la marche
    # Ajustement anneau par anneau (la taille serrée, puis le tissu s'évase sur les cuisses).
    fits = []
    for j in range(M + 1):
        z = z0 + (z1 - z0) * j / M
        tr = [q for q in corps_pts if abs(q.z - z) < 0.03 and abs(q.x) < 0.3]
        xs, ys = [q.x for q in tr], [q.y for q in tr]
        f = [(max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2]
        if fits:
            f[2], f[3] = max(f[2], fits[-1][2]), max(f[3], fits[-1][3])
        fits.append(f)
    cx, cy, rx0, ry0 = fits[0]
    bm = bmesh.new()
    anneaux, groupes = [], []
    for j in range(M + 1):
        t = j / M
        fx, fy, frx, fry = fits[j]
        anneau = []
        for i in range(N):
            a = 2 * math.pi * i / N
            # Plis profonds qui s'ouvrent vers le bas ; ourlet plus bas à gauche, relevé à droite.
            pli = (0.008 + 0.026 * t) * abs(math.sin(9 * a + 0.8)) ** 0.7 + 0.004 * t * math.sin(18 * a + 2.1)
            ourlet = t * (-0.04 * max(0, math.cos(a)) + 0.02 * max(0, -math.cos(a)))
            taille = 0.025 * (1 - t) * math.cos(a)  # la ceinture monte vers la hanche gauche
            rx = frx + 0.014 + 0.04 * t + pli
            ry = fry + 0.014 + 0.035 * t + pli
            q = Vector((fx + rx * math.cos(a), fy + ry * math.sin(a), z0 + (z1 - z0) * t + ourlet + taille))
            anneau.append(bm.verts.new(q))
            s = max(-1, min(1, math.cos(a) / 0.55))
            k = 0.85 * t ** 1.2
            groupes.append({'Bip01 Pelvis': 1 - k, 'Bip01 L Thigh': k * (1 + s) / 2, 'Bip01 R Thigh': k * (1 - s) / 2})
        anneaux.append(anneau)
    for j in range(M):
        for i in range(N):
            bm.faces.new((anneaux[j][i], anneaux[j + 1][i], anneaux[j + 1][(i + 1) % N], anneaux[j][(i + 1) % N]))
    bm.normal_update()
    jupe = objet_bmesh('jupe', bm)
    me = jupe.data
    centre = sum((v.co for v in me.vertices), Vector()) / len(me.vertices)
    if sum((p.center - Vector((centre.x, centre.y, p.center.z))).dot(p.normal) for p in me.polygons) < 0:
        for p in me.polygons:
            p.flip()
    donner_poids(jupe, groupes)

    # Ceinture de tissu (umbo) : bande plate et haute, plaquée sur la taille, plus haute à gauche, creusée de
    # plis obliques serrés comme une étoffe tordue (et non un boudin rond).
    bm = bmesh.new()
    n, k = 128, 12
    lignes, groupes = [], []
    for i in range(n):
        a = 2 * math.pi * i / n
        z = z0 + 0.025 * math.cos(a) + 0.006
        c = Vector((cx + (rx0 + 0.0165) * math.cos(a), cy + (ry0 + 0.0165) * math.sin(a), z))
        rad = Vector((math.cos(a), math.sin(a), 0))
        haut = 0.019 + 0.004 * math.sin(3 * a + 0.5)
        for_ = []
        for b in range(k):
            g = 2 * math.pi * b / k
            # Plis obliques : le relief tourne avec la hauteur (étoffe tordue), creux étroits, bosses larges.
            pli = 0.6 + 0.4 * abs(math.sin(11 * a + 2.2 * math.sin(g))) ** 0.6
            ep = 0.0115 * pli
            for_.append(bm.verts.new(c + rad * (math.cos(g) * ep) + Z * math.sin(g) * haut))
            groupes.append({'Bip01 Pelvis': 0.7, 'Bip01 Spine': 0.3})
        lignes.append(for_)
    ligne = None
    for i in range(n):
        for b in range(k):
            bm.faces.new((lignes[i][b], lignes[(i + 1) % n][b], lignes[(i + 1) % n][(b + 1) % k], lignes[i][(b + 1) % k]))
    bm.normal_update()
    roule = objet_bmesh('bourrelet', bm)
    donner_poids(roule, groupes)
    return jupe, roule, (cx, cy, rx0, ry0, z0)


def catmull(pts, n):
    res = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        for k in range(n):
            t = k / n
            p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
            res.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    res.append(pts[-1])
    return res


def pan(bvh_corps, transfert):
    """Pan de toge : de la hanche gauche, sur le flanc et l'épaule gauches, puis en travers du dos."""
    ctrl = [Vector(v) for v in ((0.13, -0.11, 0.99), (0.15, -0.09, 1.16), (0.17, -0.07, 1.33), (0.16, -0.02, 1.46),
                                (0.12, 0.06, 1.44), (0.07, 0.12, 1.30), (-0.03, 0.13, 1.14), (-0.13, 0.11, 0.99))]
    chemin = catmull(ctrl, 9)
    L = len(chemin)
    W = 17
    bm = bmesh.new()
    grille, groupes = [], []
    for i, c in enumerate(chemin):
        t = i / (L - 1)
        tan = (chemin[min(L - 1, i + 1)] - chemin[max(0, i - 1)]).normalized()
        loc, nor, _, _ = bvh_corps.find_nearest(c)
        larg = (0.085 + 0.045 * math.sin(math.pi * t)) * (0.8 if 0.3 < t < 0.55 else 1)
        cote = tan.cross(nor).normalized()
        ligne = []
        for j in range(W):
            u = j / (W - 1) * 2 - 1
            q0 = loc + cote * u * larg
            l2, n2, _, _ = bvh_corps.find_nearest(q0)
            if (l2 - q0).length > 0.02 or n2.dot(nor) < 0.5:  # pas de saut vers le bras : on reste sur la ligne
                l2, n2 = q0, nor
            # Plis souples qui ondulent et tournent le long du pan (ils partent de la fibule en éventail).
            phase = u * 4.2 * math.pi + t * 11 + 1.6 * math.sin(t * 7 + u * 2)
            creux = (0.5 + 0.5 * math.cos(phase)) ** 1.8
            pli = (0.016 + 0.014 * abs(math.sin(math.pi * t * 1.5))) * creux + 0.004 * math.sin(phase * 0.5 + 1) + 0.013 * u * u
            q = l2 + n2 * (0.012 + pli)
            ligne.append(q)
            g = transfert(q, sans_visage)
            for bras in ('Bip01 L UpperArm', 'Bip01 R UpperArm'):
                if bras in g:  # le pan reste sur l'épaule quand le bras balance
                    cle = bras.replace('UpperArm', 'Clavicle')
                    g[cle] = g.get(cle, 0) + g[bras] * 0.6
                    g[bras] *= 0.4
            groupes.append(g)
        grille.append(ligne)
    # Lissage de la grille (bords nets, sans dents là où l'accroche au corps saute).
    for _ in range(2):
        grille = [[(grille[i][j] * 2 + grille[max(0, i - 1)][j] + grille[min(L - 1, i + 1)][j]
                    + grille[i][max(0, j - 1)] + grille[i][min(W - 1, j + 1)]) / 6 if 0 < j < W - 1 else
                   (grille[i][j] * 2 + grille[max(0, i - 1)][j] + grille[min(L - 1, i + 1)][j]) / 4
                   for j in range(W)] for i in range(L)]
    grille = [[bm.verts.new(q) for q in ligne] for ligne in grille]
    for i in range(L - 1):
        for j in range(W - 1):
            bm.faces.new((grille[i][j], grille[i][j + 1], grille[i + 1][j + 1], grille[i + 1][j]))
    bm.normal_update()
    obj = objet_bmesh('pan', bm)
    donner_poids(obj, groupes)
    return obj, chemin


def epaissir(obj, e):
    mod = obj.modifiers.new('epaisseur', 'SOLIDIFY')
    mod.thickness = e
    mod.offset = -1
    mod.use_even_offset = False
    groupes = [vg.name for vg in obj.vertex_groups]
    nouveau = evalue(obj)
    assert [vg.name for vg in nouveau.vertex_groups] == groupes
    return nouveau


# ---------------------------------------------------------------- sandales et dorures
def anneau(bm, centre, a1, a2, r1, r2, tube, n=32, k=6, onde=0.0):
    """Tore elliptique dans le plan (a1, a2)."""
    lignes = []
    for i in range(n):
        a = 2 * math.pi * i / n
        rad = a1 * math.cos(a) * r1 + a2 * math.sin(a) * r2
        c = centre + rad
        d = rad.normalized()
        h = a1.cross(a2).normalized()
        t = tube * (1 + onde * math.sin(6 * a))
        lignes.append([bm.verts.new(c + d * math.cos(2 * math.pi * b / k) * t + h * math.sin(2 * math.pi * b / k) * t)
                       for b in range(k)])
    for i in range(n):
        for b in range(k):
            bm.faces.new((lignes[i][b], lignes[(i + 1) % n][b], lignes[(i + 1) % n][(b + 1) % k], lignes[i][(b + 1) % k]))
    return [v for l in lignes for v in l]


def ellipse_coupe(pts, centre, a1, a2, marge):
    xs = [(q - centre).dot(a1) for q in pts]
    ys = [(q - centre).dot(a2) for q in pts]
    c = centre + a1 * (max(xs) + min(xs)) / 2 + a2 * (max(ys) + min(ys)) / 2
    return c, (max(xs) - min(xs)) / 2 + marge, (max(ys) - min(ys)) / 2 + marge


def sandales(corps_pts, transfert):
    bm = bmesh.new()
    for s in (1, -1):
        # Semelle.
        bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=8, radius=1, matrix=Matrix.Translation(
            Vector((s * 0.128, -0.04, 0.012))) @ Matrix.Diagonal((0.05, 0.135, 0.011, 1)))
        # Lanières : cheville (horizontale), cou-de-pied et avant du pied (perpendiculaires au pied).
        for centre, n in ((Vector((s * 0.118, 0.012, 0.088)), Z),
                          (Vector((s * 0.126, -0.03, 0.045)), (-Y + Z * 0.35).normalized()),
                          (Vector((s * 0.136, -0.1, 0.03)), (-Y + Z * 0.1).normalized())):
            a2 = n.cross(X).normalized()
            coupe = [q for q in corps_pts if abs((q - centre).dot(n)) < 0.005 and abs(q.x - centre.x) < 0.07
                     and q.z < 0.14]
            if len(coupe) < 6:
                continue
            c, r1, r2 = ellipse_coupe(coupe, centre, X, a2, -0.001)
            anneau(bm, c, X, a2, r1, r2, 0.0045, n=28, k=5)
    obj = objet_bmesh('sandales', bm)
    donner_poids(obj, [transfert(v.co, sans_visage) for v in obj.data.vertices])
    return obj


def couronne(cheveux_pts, tete):
    zt = max(q.z for q in cheveux_pts)
    zc = zt - 0.058
    tr = [q for q in cheveux_pts if abs(q.z - zc) < 0.01]
    c, rx, ry = ellipse_coupe(tr, Vector((tete.x, tete.y, zc)), X, Y, -0.004)
    bm = bmesh.new()

    def point(a, dz=0.0, dr=0.0):
        # a = 0 : front (vers -Y) ; la couronne descend un peu sur le front.
        return Vector((c.x + (rx + dr) * math.sin(a), c.y - (ry + dr) * math.cos(a), zc + dz - 0.012 * math.cos(a)))

    for cote in (1, -1):
        angles = [cote * (math.pi - 0.2 - k * (math.pi - 0.5) / 26) for k in range(27)]
        for k, a in enumerate(angles):
            for rang, (dz, inclin, dr) in enumerate(((0.006, 0.55, 0.0), (-0.005, -0.4, 0.002))):
                if (k + rang) % 2:
                    continue
                q = point(a, dz=dz, dr=0.004 + dr)
                tangente = (point(a - cote * 0.05) - point(a)).normalized()
                ext = q - Vector((c.x, c.y, q.z))
                ext.normalize()
                x_ax = (tangente + Z * inclin).normalized()
                y_ax = ext.cross(x_ax).normalized()
                z_ax = x_ax.cross(y_ax).normalized()
                rot = Matrix((x_ax, y_ax, z_ax)).transposed().to_4x4()
                taille = 1 - 0.4 * k / 26
                bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=1, matrix=Matrix.Translation(
                    q + x_ax * 0.011) @ rot @ Matrix.Diagonal((0.022 * taille, 0.0085 * taille, 0.0022, 1)))
    n = 48
    bas = [bm.verts.new(point(2 * math.pi * k / n, dz=-0.003, dr=0.001)) for k in range(n)]
    haut = [bm.verts.new(point(2 * math.pi * k / n, dz=0.004, dr=0.001)) for k in range(n)]
    for k in range(n - 6):  # bandeau ouvert sur le front comme une couronne nouée
        k = k + 3
        bm.faces.new((bas[k], bas[(k + 1) % n], haut[(k + 1) % n], haut[k]))
    bm.verts.ensure_lookup_table()
    for v in list(bas[:3] + haut[:3] + bas[-3:] + haut[-3:]):
        if not v.link_faces:
            bm.verts.remove(v)
    obj = objet_bmesh('couronne', bm)
    donner_poids(obj, [{'Bip01 Head': 1.0}] * len(obj.data.vertices))
    return obj


def fibule(centre, normale):
    bm = bmesh.new()
    rot = Z.rotation_difference(normale).to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=0.022, radius2=0.016, depth=0.008,
                          matrix=Matrix.Translation(centre + normale * 0.006) @ rot)
    bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=6, radius=0.008,
                              matrix=Matrix.Translation(centre + normale * 0.012) @ rot)
    return objet_bmesh('fibule', bm)


# ---------------------------------------------------------------- matériaux
def materiau_marbre(image):
    mat = bpy.data.materials.new('marbre')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = image
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.42
    nt.nodes.active = tex
    return mat, tex


def cuisson(mat, tex):
    """Ajoute le marbre procédural (en 3D, sans couture) multiplié par l'occlusion, branché sur une émission."""
    nt = mat.node_tree
    L = nt.links.new
    coord = nt.nodes.new('ShaderNodeTexCoord')

    def veines(echelle, distorsion, largeur, gris, rot):
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = rot
        mp.inputs['Scale'].default_value = (ECH,) * 3
        L(coord.outputs['Object'], mp.inputs['Vector'])
        w = nt.nodes.new('ShaderNodeTexWave')
        w.wave_type = 'BANDS'
        w.inputs['Scale'].default_value = echelle
        w.inputs['Distortion'].default_value = distorsion
        w.inputs['Detail'].default_value = 6
        w.inputs['Detail Scale'].default_value = 1.2
        L(mp.outputs['Vector'], w.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position = 0.0
        r.color_ramp.elements[0].color = (*gris, 1)
        r.color_ramp.elements[1].position = largeur
        r.color_ramp.elements[1].color = (1, 1, 1, 1)
        L(w.outputs['Fac'], r.inputs['Fac'])
        return r

    v1 = veines(1.3, 9.0, 0.035, (0.6, 0.62, 0.67), (0.4, 0.9, 0.2))
    v2 = veines(3.5, 14.0, 0.02, (0.74, 0.76, 0.8), (1.1, 0.2, 0.7))
    bruit = nt.nodes.new('ShaderNodeTexNoise')
    bruit.inputs['Scale'].default_value = 9
    bruit.inputs['Detail'].default_value = 8
    mpb = nt.nodes.new('ShaderNodeMapping')
    mpb.inputs['Scale'].default_value = (ECH,) * 3
    L(coord.outputs['Object'], mpb.inputs['Vector'])
    L(mpb.outputs['Vector'], bruit.inputs['Vector'])
    nuage = nt.nodes.new('ShaderNodeMapRange')
    nuage.inputs['To Min'].default_value = 0.9
    nuage.inputs['To Max'].default_value = 1.03
    L(bruit.outputs['Fac'], nuage.inputs['Value'])
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples = 24
    ao.inputs['Distance'].default_value = 0.08
    aom = nt.nodes.new('ShaderNodeMapRange')  # occlusion : 0,12 au fond des creux
    aom.inputs['To Min'].default_value = 0.12
    L(ao.outputs['AO'], aom.inputs['Value'])
    prod = None
    for entree in (v1.outputs['Color'], v2.outputs['Color'], nuage.outputs['Result'], aom.outputs['Result']):
        if prod is None:
            base = nt.nodes.new('ShaderNodeMix')
            base.data_type = 'RGBA'
            base.blend_type = 'MULTIPLY'
            base.inputs['Factor'].default_value = 1
            base.inputs[6].default_value = (0.92, 0.9, 0.865, 1)  # A (couleur)
            L(entree, base.inputs[7])
            prod = base
        else:
            mul = nt.nodes.new('ShaderNodeMix')
            mul.data_type = 'RGBA'
            mul.blend_type = 'MULTIPLY'
            mul.inputs['Factor'].default_value = 1
            L(prod.outputs[2], mul.inputs[6])
            L(entree, mul.inputs[7])
            prod = mul
    em = nt.nodes.new('ShaderNodeEmission')
    L(prod.outputs[2], em.inputs['Color'])
    sortie = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    ancien = sortie.inputs['Surface'].links[0].from_socket
    L(em.outputs['Emission'], sortie.inputs['Surface'])
    nt.nodes.active = tex
    return lambda: L(ancien, sortie.inputs['Surface'])


def materiau_or():
    mat = bpy.data.materials.new('dorure')
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.8, 0.58, 0.24, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.3
    return mat


def gpu():
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for t in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = t
                prefs.get_devices()
                if any(d.type == t for d in prefs.devices):
                    for d in prefs.devices:
                        d.use = d.type == t
                    bpy.context.scene.cycles.device = 'GPU'
                    return t
            except TypeError:
                continue
    except Exception as e:  # noqa: BLE001
        print('GPU indisponible', e)
    return 'CPU'


# ---------------------------------------------------------------- construction
def construire():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SOURCE)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    corps = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm)
    for o in list(bpy.data.objects):
        if o not in (arm, corps):
            bpy.data.objects.remove(o)
    arm.data.pose_position = 'REST'
    mw = corps.matrix_world
    mwi = mw.inverted()
    ech = mw.to_scale().x
    os_ = {b.name: arm.matrix_world @ b.head_local for b in arm.data.bones}
    tete = os_['Bip01 Head']
    corps.data.calc_loop_triangles()
    P = poids(corps)
    transfert = Transfert(corps, P)
    mats = [m.name for m in corps.data.materials]
    i_tete = mats.index('m014_head')

    # 1. Traits d'empereur sur la tête d'origine : arcades, nez aquilin, pommettes, mâchoire, menton.
    av, bas = (mwi.to_3x3() @ -Y).normalized(), (mwi.to_3x3() @ -Z).normalized()
    for v, p in zip(corps.data.vertices, P):
        q = mw @ v.co
        d = Vector()
        sourcil = somme(p, 'brow')
        if sourcil > 0.2:
            d += -Y * 0.005 * sourcil + Z * 0.001 * sourcil
        nez = p.get('Bip01 MNose', 0)
        if nez > 0.15:
            bosse = max(0, 1 - abs(q.z - 1.672) / 0.014)  # bosse de l'arête
            d += -Y * (0.004 * nez + 0.008 * bosse * nez) - Z * 0.002 * nez
        joue = p.get('Bip01 LCheek', 0) + p.get('Bip01 RCheek', 0)
        if joue > 0.3:
            d += Vector((math.copysign(0.002, q.x), -0.001, 0.001)) * joue
        mass = p.get('Bip01 LMasseter', 0) + p.get('Bip01 RMasseter', 0)
        if mass > 0.2:
            d += Vector((math.copysign(0.004, q.x), 0, -0.001)) * mass
        menton = p.get('Bip01 MJaw', 0)
        if menton > 0.5 and somme(p, 'Lip', 'Mouth') < 0.2 and q.z < 1.6:
            d += (-Y * 0.004 - Z * 0.002) * menton
        if d.length:
            v.co += mwi.to_3x3() @ d

    # 2. Ne garder que la tête et les mains du modèle d'origine.
    bm = bmesh.new()
    bm.from_mesh(corps.data)
    bm.verts.ensure_lookup_table()

    def garder(f):
        if f.material_index == i_tete:
            return False  # remplacée par la tête du buste antique
        if f.material_index == mats.index('m014_body'):
            return all(somme(P[v.index], 'Hand', 'Finger') > 0.6 for v in f.verts)
        return False

    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not garder(f)], context='FACES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(corps.data)
    bm.free()
    corps.data.materials.clear()
    corps.name = 'statue'
    tete_pts = [(mw @ v.co, (mw.to_3x3() @ v.normal).normalized()) for v in corps.data.vertices]

    # 3. Tête du buste, puis corps sculpté (cou ajusté à la section du cou du buste), poids transférés.
    buste, boucles_pts = tete_buste()
    zc = 1.295 + 0.25 + 0.008
    sec = [q for q in boucles_pts if abs(q.z - zc) < 0.004]
    xs, ys = [q.x for q in sec], [q.y for q in sec]
    cou = ((max(xs) + min(xs)) / 2, (max(ys) + min(ys)) / 2, (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2, zc)
    print('COU DU BUSTE', [round(v, 4) for v in cou])
    nu = corps_sculpte(os_, cou)
    nu_pts = [nu.matrix_world @ v.co for v in nu.data.vertices]
    donner_poids(nu, [transfert(q, sans_visage) for q in nu_pts])
    nu.data.calc_loop_triangles()
    bvh_nu = BVHTree.FromPolygons(nu_pts, [tuple(t.vertices) for t in nu.data.loop_triangles])


    # 5. Toge et sandales.
    jupe, roule, _ = toge(nu_pts, os_)
    jupe = epaissir(jupe, 0.008)
    pan_obj, chemin = pan(bvh_nu, transfert)
    pan_obj = epaissir(pan_obj, 0.007)
    pieds = sandales(nu_pts, transfert)

    # 6. Dorures : couronne de lauriers et fibule sur l'épaule gauche.
    or_ = materiau_or()
    cour = couronne(boucles_pts, tete)
    k = int(len(chemin) * 0.42)
    loc, nor, _, _ = bvh_nu.find_nearest(chemin[k])
    fib = fibule(loc + nor * 0.02, nor)
    donner_poids(fib, [transfert(loc, sans_visage)] * len(fib.data.vertices))

    # 7. Réunion : un maillage de marbre, un maillage doré, liés au squelette.
    def joindre(nom, objs):
        actif = objs[0]
        with bpy.context.temp_override(active_object=actif, selected_editable_objects=objs, object=actif):
            bpy.ops.object.join()
        actif.name = nom
        return actif

    marbre = joindre('statue', [corps, nu, jupe, roule, pan_obj, pieds])
    dorures = joindre('dorures', [cour, fib])
    dorures.data.materials.append(or_)
    for o in (dorures, buste):
        o.parent = arm
        o.matrix_parent_inverse = arm.matrix_world.inverted()
        o.modifiers.new('Armature', 'ARMATURE').object = arm
    for p in marbre.data.polygons:
        p.use_smooth = True
        p.material_index = 0
    # Au plus 4 os par sommet, normalisés.
    noms = {g.index: g.name for g in marbre.vertex_groups}
    for v in marbre.data.vertices:
        trop = [g.group for g in sorted(v.groups, key=lambda g: -g.weight)[4:]]
        for gi in trop:
            marbre.vertex_groups[gi].remove([v.index])
    bpy.context.view_layer.objects.active = marbre
    with bpy.context.temp_override(active_object=marbre, object=marbre):
        bpy.ops.object.vertex_group_normalize_all(lock_active=False)

    # 8. Dépliage et cuisson du marbre (occlusion comprise).
    while marbre.data.uv_layers:
        marbre.data.uv_layers.remove(marbre.data.uv_layers[0])
    marbre.data.uv_layers.new(name='UVMap')
    bpy.ops.object.select_all(action='DESELECT')
    marbre.select_set(True)
    bpy.context.view_layer.objects.active = marbre
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.002, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    image = bpy.data.images.new('statue_marbre', TEXTURE, TEXTURE, alpha=False)
    mat, tex = materiau_marbre(image)
    marbre.data.materials.clear()
    marbre.data.materials.append(mat)
    remettre = cuisson(mat, tex)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    print('CUISSON sur', gpu())
    scene.cycles.samples = 16
    scene.render.bake.margin = 6
    bpy.ops.object.bake(type='EMIT')
    remettre()
    image.file_format = 'JPEG'
    image.pack()
    arm.data.pose_position = 'POSE'
    print('SOMMETS', len(marbre.data.vertices), 'dorures', len(dorures.data.vertices))
    return arm


def exporter(arm):
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.export_scene.gltf(
        filepath=SORTIE, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=88,
        export_extras=True, export_animations=True, export_animation_mode='ACTIONS', export_skins=True,
        export_morph=False, export_apply=False, export_yup=True, export_lights=False, export_cameras=False,
    )
    print('ECRIT', SORTIE, os.path.getsize(SORTIE))


def rendre(arm, dossier):
    os.makedirs(dossier, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x, scene.render.resolution_y = 700, 900
    scene.view_settings.view_transform = 'AgX'
    monde = bpy.data.worlds.new('fond')
    monde.use_nodes = True
    monde.node_tree.nodes['Background'].inputs[0].default_value = (0.25, 0.27, 0.3, 1)
    monde.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    scene.world = monde
    soleil = bpy.data.objects.new('soleil', bpy.data.lights.new('soleil', 'SUN'))
    soleil.data.energy = 3.5
    soleil.rotation_euler = (math.radians(50), 0, math.radians(-30))
    scene.collection.objects.link(soleil)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    os_ = {b.name: arm.matrix_world @ b.head_local for b in arm.data.bones}
    tete = os_['Bip01 Head']
    milieu = Vector((0, 0, 0.92))
    av = -Y
    vues = {
        'face': ('repos', 2, milieu + av * 4.2 + Z * 0.2, milieu, 50),
        'troisquarts': ('repos', 2, milieu + av * 3.2 + X * 2.4 + Z * 0.4, milieu, 50),
        'dos': ('repos', 2, milieu - av * 3.6 - X * 1.6 + Z * 0.4, milieu, 50),
        'visage': ('repos', 2, tete + av * 0.75 + X * 0.35 + Z * 0.12, tete + Z * 0.08, 60),
        'profil': ('repos', 2, tete + X * -0.85 + Z * 0.08, tete + Z * 0.08, 60),
        'torse': ('repos', 2, Vector((0, 0, 1.22)) + av * 1.5 + X * 0.8 + Z * 0.05, Vector((0, 0, 1.2)), 50),
        'marche_pres': ('marche', 8, Vector((0, 0, 1.1)) + av * 1.6 + X * 1.2, Vector((0, 0, 1.05)), 40),
        'marche': ('marche', 8, milieu + av * 3.2 + X * 2.6 + Z * 0.3, milieu, 50),
        'course': ('course', 6, milieu + av * 0.5 + X * 4.0 + Z * 0.3, milieu, 50),
    }
    arm.animation_data_create()
    for nom, (action, image, pos, cible, focale) in vues.items():
        act = bpy.data.actions.get(action)
        arm.animation_data.action = act
        if hasattr(arm.animation_data, 'action_slot') and act.slots:
            arm.animation_data.action_slot = act.slots[0]
        scene.frame_set(image)
        cam.location = pos
        cam.rotation_euler = (cible - pos).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = focale
        scene.render.filepath = os.path.join(dossier, f'statue_{nom}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDU', scene.render.filepath)


if __name__ == '__main__':
    armature = construire()
    exporter(armature)
    if RENDUS:
        rendre(armature, RENDUS)
