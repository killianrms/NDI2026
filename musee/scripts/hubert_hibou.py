# Hubert, le hibou-guide : chouette chevêche d'Athéna (Athene noctua) sculptée dans le marbre, qui a pris vie.
# Même famille de matière que la statue jouable (personnage_statue.py) : marbre veiné procédural multiplié
# par l'occlusion ambiante, cuit dans une seule texture (1024 px) ; dorures métalliques ; yeux ambre.
#
#   - silhouette continue tête et corps (métaballes), disque facial en creux, yeux enchâssés sous des arcades ;
#   - plumes sculptées en écailles irrégulières qui se recouvrent (relief réel, cellules de Voronoï) ;
#   - ailes à rémiges larges et arrondies superposées, queue en éventail, pattes emplumées, serres dorées ;
#   - bec crochu doré, couronne de lauriers ajustée sur le crâne.
#
# Sortie : site/public/modeles/hibou.glb (moins de 2 Mo), noeuds hubert_corps, hubert_dorures, hubert_yeux,
# hubert_aile_g et hubert_aile_d (origine des ailes à l'épaule, pour le battement). Repère du site :
# hibou centré, face vers +Z (glTF), environ 0,5 m de haut. Aucune lumière exportée.
# Lancer :  blender -b --factory-startup --python-exit-code 1 -P musee/scripts/hubert_hibou.py [-- --rendus <dossier>]
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

RACINE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SORTIE = os.path.join(RACINE, 'site', 'public', 'modeles', 'hibou.glb')
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
RENDUS = ARGS[ARGS.index('--rendus') + 1] if '--rendus' in ARGS else None
LOGO = ARGS[ARGS.index('--logo') + 1] if '--logo' in ARGS else None  # site/public/modeles/hibou-logo.png
TEXTURE = 1024
VISIBLE = 0.575
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))  # la chouette regarde vers -Y
OEIL = 0.046, -0.084, 0.128  # |x|, y, z du centre de l'œil
EPAULE = 0.112, 0.01, 0.045  # |x|, y, z du pivot d'aile
random.seed(4)


def objet(nom, me):
    obj = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def objet_bmesh(nom, bm, lisse=True):
    me = bpy.data.meshes.new(nom)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = lisse
    return objet(nom, me)


def evalue(obj):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    nouveau = objet(obj.name + '_m', me)
    nouveau.matrix_world = obj.matrix_world.copy()
    bpy.data.objects.remove(obj)
    for p in me.polygons:
        p.use_smooth = True
    return nouveau


# ---------------------------------------------------------------- plumes
def ecailles(p, n, freq, amp, graine=0.0):
    """Relief d'une plume en écaille : bas de la plume relevé (pointe), haut glissé sous la précédente."""
    q = p * freq + Vector((graine, graine * 0.7, 0))
    dist, pts = noise.voronoi(q, distance_metric='DISTANCE', exponent=2.5)
    c = pts[0]
    d = q - c
    # Sens « vers le bas » projeté sur la surface : les plumes se recouvrent de haut en bas.
    bas = (-Z - n * n.dot(-Z))
    bas = bas.normalized() if bas.length > 1e-3 else -Y
    t = d.dot(bas)
    h = min(1.0, max(0.0, 0.45 + t * 0.9)) ** 1.4
    bord = min(1.0, (dist[1] - dist[0]) / 0.12)  # sillon entre deux plumes voisines
    var = 0.75 + 0.5 * ((math.sin(c.x * 12.9 + c.y * 78.2 + c.z * 37.7) * 43758.5) % 1)  # variation par plume
    return amp * var * (0.25 + 0.75 * h) * (0.55 + 0.45 * bord)


def plumer(obj, regle):
    """Déplace chaque sommet le long de sa normale ; regle(p, n) -> (freq, amp) ou None."""
    me = obj.data
    deps = []
    for v in me.vertices:
        r = regle(v.co, v.normal)
        deps.append(ecailles(v.co, v.normal, *r) if r else 0.0)
    for v, d in zip(me.vertices, deps):
        v.co += v.normal * d
    me.update()


def masque_face(p):
    """0 dans le disque facial, 1 ailleurs (avec fondu)."""
    m = 1.0
    for s in (-1, 1):
        c = Vector((s * OEIL[0], OEIL[1], OEIL[2]))
        d = Vector((p.x - c.x, 0, p.z - c.z)).length
        if p.y < -0.04:
            m = min(m, min(1.0, max(0.0, (d - 0.05) / 0.015)))
    return m


def regle_corps(p, n):
    m = masque_face(p)
    if m <= 0:
        return None
    tete = min(1.0, max(0.0, (p.z - 0.05) / 0.06))
    freq = 62 + 40 * tete
    amp = (0.0016 - 0.0006 * tete) * m  # sous-couche : les vraies plumes sont posées par-dessus
    return freq, amp


# ---------------------------------------------------------------- plumes en géométrie
def plume(bm, p, n, bas, longueur, largeur, levee=0.0035, stries=False, nu=4, nv=6):
    """Plume individuelle : lame arrondie au rachis saillant, bords rentrés dans le corps, pointe levée
    (la plume du dessus recouvre la base de celle du dessous). Stries gravées en option (poitrail)."""
    n = n.normalized()
    d = (bas - n * bas.dot(n))
    d = d.normalized() if d.length > 1e-4 else (-Z - n * n.dot(-Z)).normalized()
    e = n.cross(d).normalized()
    base = p - d * longueur * 0.3
    grille = []
    for j in range(nv):
        v = j / (nv - 1)
        w = largeur * math.sqrt(max(0.0, 1 - ((v - 0.42) / 0.58) ** 2)) + 1e-4
        ligne = []
        for i in range(nu):
            u = -1 + 2 * i / (nu - 1)
            h = -0.0012 + levee * v ** 1.5 * (1 - 0.5 * u * u) + 0.0011 * max(0.0, 1 - abs(u) * 2.2)
            if stries and 0.15 < v < 0.9:
                h -= 0.0005 * max(0.0, math.sin(v * 26)) * (1 - abs(u))
            ligne.append(bm.verts.new(base + d * longueur * v + e * w * u + n * h))
        grille.append(ligne)
    for j in range(nv - 1):
        for i in range(nu - 1):
            bm.faces.new((grille[j][i], grille[j + 1][i], grille[j + 1][i + 1], grille[j][i + 1]))


def fibonacci(nb):
    gold = math.pi * (3 - math.sqrt(5))
    for k in range(nb):
        y = 1 - 2 * (k + 0.5) / nb
        r = math.sqrt(1 - y * y)
        yield Vector((math.cos(gold * k) * r, math.sin(gold * k) * r, y))


def taille_plume(p):
    tete = min(1.0, max(0.0, (p.z - 0.05) / 0.05))
    face = 1.0 - masque_face(p) if p.y < 0 else 0.0
    return 0.034 - 0.014 * tete - 0.006 * min(1.0, face * 3)


def plumage(bm, bvh, centre=Vector((0, 0.0, 0.02))):
    """Plumes réparties sur le corps (lancer de rayons vers le centre), plus petites vers la face."""
    poses = []
    for dirn in fibonacci(9000):
        hit = bvh.ray_cast(centre + dirn * 0.5, -dirn)
        if not hit[0]:
            continue
        p, n = hit[0], hit[1]
        if masque_face(p) < 0.5 or p.z < -0.2:
            continue
        t = taille_plume(p)
        if any((p - q).length < t * 0.6 for q, _ in poses[-400:]) or any((p - q).length < t * 0.6 for q, _ in poses if abs(q.z - p.z) < t):
            continue
        poses.append((p, t))
        poitrail = p.y < -0.03 and p.z < 0.05
        plume(bm, p, n, -Z, t, t * 0.36, stries=poitrail)
    print('PLUMES', len(poses))


def paupieres_collerette(bm, bvh):
    for s in (-1, 1):
        c = Vector((s * OEIL[0], OEIL[1], OEIL[2]))
        av = Vector((s * 0.12, -1, 0)).normalized()
        a1 = X.cross(av).normalized() if s > 0 else av.cross(X).normalized()
        haut = av.cross(X * s).normalized() * s if False else Z
        droite = haut.cross(av).normalized()
        # Paupière supérieure épaisse, paupière inférieure fine, qui enserrent le globe.
        for a0, a1_, r, rt in ((5, 175, 0.0195, 0.0068), (195, 345, 0.0195, 0.0042)):
            ch = []
            for k in range(13):
                a = math.radians(a0 + (a1_ - a0) * k / 12)
                ch.append(c + (droite * math.cos(a) + haut * math.sin(a)) * r + av * 0.003)
            rr = [rt * (0.4 + 0.6 * math.sin(math.pi * k / 12)) for k in range(13)]
            tube(bm, ch, rr, n=8)
        # Collerette : bourrelet de plumes qui borde le disque facial (du front au menton, côté extérieur).
        ch = []
        for k in range(19):
            a = math.radians(100 - 230 * k / 18) if s > 0 else math.radians(80 + 230 * k / 18)
            q = Vector((c.x + math.cos(a) * 0.061, -0.3, c.z + math.sin(a) * 0.058 - 0.004))
            hit = bvh.ray_cast(q, Y)
            if hit[0]:
                ch.append(hit[0] - Y * 0.002)
        if len(ch) > 3:
            tube(bm, ch, [0.0055 * (0.5 + 0.5 * math.sin(math.pi * k / (len(ch) - 1))) for k in range(len(ch))], n=10)


def aigrettes_et_bec(bm, bvh):
    for s in (-1, 1):
        dirn = Vector((s * 0.55, -0.15, 0.82)).normalized()
        hit = bvh.ray_cast(Vector((0, 0, 0.12)) + dirn * 0.4, -dirn)
        if not hit[0]:
            continue
        for k in range(3):
            p = hit[0] + Vector((s * 0.008 * k, 0.006 * k, -0.004 * k))
            plume(bm, p, Vector((0, -1, 0.2)), Vector((s * (0.35 + 0.15 * k), 0.1, 1.0)), 0.042 - 0.008 * k, 0.0085,
                  levee=0.012, nu=5, nv=8)
    # Soies qui couvrent la base du bec (bec à demi enfoui dans les plumes).
    for x in (-0.009, 0.0, 0.009):
        plume(bm, Vector((x, -0.096, 0.122)), Vector((x * 6, -1, 0.35)), -Z + Y * -0.2, 0.024, 0.006, levee=0.004)


# ---------------------------------------------------------------- formes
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

    def ell(self, c, rx, ry, rz, negatif=False):
        r = max(rx, ry, rz)
        e = self._el('ELLIPSOID', c, r, negatif)
        e.size_x, e.size_y, e.size_z = rx / r, ry / r, rz / r
        return e

    def membre(self, a, b, r):
        d = b - a
        e = self._el('CAPSULE', (a + b) / 2, r)
        e.size_x = d.length / 2
        e.rotation = X.rotation_difference(d.normalized())


def corps():
    mb = Metaballes('hubert_corps', 0.005)
    mb.ell((0, 0.0, -0.045), 0.128, 0.115, 0.15)          # corps en poire
    mb.ell((0, -0.025, -0.02), 0.105, 0.09, 0.11)         # poitrine
    mb.ell((0, 0.005, 0.125), 0.118, 0.1, 0.092)          # tête large et aplatie (chevêche)
    mb.ell((0, 0.01, 0.06), 0.11, 0.095, 0.06)            # cou fondu, aucune rupture
    mb.ell((0, 0.075, -0.15), 0.06, 0.045, 0.05)          # attache de la queue
    for s in (-1, 1):
        mb.ell((s * 0.045, -0.04, -0.175), 0.032, 0.034, 0.04)  # culottes emplumées
        # Disque facial en creux et orbites.
        mb.ell((s * OEIL[0], OEIL[1] - 0.04, OEIL[2]), 0.05, 0.03, 0.05, negatif=True)
        # Arcades sourcilières au-dessus des yeux, qui se rejoignent au-dessus du bec.
        mb.membre(Vector((s * 0.006, -0.097, 0.158)), Vector((s * 0.078, -0.07, 0.17)), 0.011)
        # Joues : bord du disque facial.
        mb.membre(Vector((s * 0.088, -0.07, 0.15)), Vector((s * 0.04, -0.092, 0.085)), 0.012)
    mb.ell((0, -0.098, 0.12), 0.012, 0.012, 0.03)          # arête entre les yeux
    obj = evalue(mb.obj)
    rem = obj.modifiers.new('remaillage', 'REMESH')
    rem.mode = 'VOXEL'
    rem.voxel_size = 0.0036
    obj = evalue(obj)
    lisse = obj.modifiers.new('lisse', 'SMOOTH')
    lisse.iterations = 4
    obj = evalue(obj)
    plumer(obj, regle_corps)
    # Petites plumes rayonnantes dans le disque facial.
    for v in obj.data.vertices:
        p = v.co
        if p.y > -0.04:
            continue
        for s in (-1, 1):
            d = Vector((p.x - s * OEIL[0], p.z - OEIL[2]))
            if 0.026 < d.length < 0.055:
                a = math.atan2(d.y, d.x)
                v.co += v.normal * 0.0009 * math.sin(a * 26) * min(1, (0.055 - d.length) / 0.01)
    dec = obj.modifiers.new('allege', 'DECIMATE')
    dec.ratio = 0.1
    obj = evalue(obj)
    obj.name = 'hubert_corps'
    return obj


def tube(bm, chemin, rayons, n=12, aplati=1.0, ferme=True):
    """Tube le long d'une polyligne, rayon variable (bec, doigts, serres, brin de laurier)."""
    anneaux = []
    for i, (c, r) in enumerate(zip(chemin, rayons)):
        t = (chemin[min(i + 1, len(chemin) - 1)] - chemin[max(i - 1, 0)]).normalized()
        a = t.cross(Z if abs(t.dot(Z)) < 0.9 else X).normalized()
        b = t.cross(a).normalized()
        anneaux.append([bm.verts.new(c + (a * math.cos(2 * math.pi * k / n) * aplati + b * math.sin(2 * math.pi * k / n)) * r)
                        for k in range(n)])
    for r1, r2 in zip(anneaux, anneaux[1:]):
        for k in range(n):
            bm.faces.new((r1[k], r1[(k + 1) % n], r2[(k + 1) % n], r2[k]))
    if ferme:
        bm.faces.new(list(reversed(anneaux[0])))
        bm.faces.new(anneaux[-1])


def bezier(a, b, c, m):
    return [a.lerp(b, i / m).lerp(b.lerp(c, i / m), i / m) for i in range(m + 1)]


def ellipsoide(bm, centre, axes, rx, ry, rz, u=24, v=14):
    """Ellipsoïde orienté (axes = matrice 3x3 dont les colonnes sont les directions des rayons)."""
    m = Matrix.Translation(centre) @ axes.to_4x4() @ Matrix.Diagonal((rx, ry, rz, 1))
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=1, matrix=m)


def plume_large(bm, racine, direction, cote, longueur, largeur, epaisseur):
    """Rémige ou rectrice : lame large au bout arrondi, légèrement bombée."""
    d = direction.normalized()
    e = (cote - d * cote.dot(d)).normalized()
    nrm = e.cross(d).normalized()  # repère direct : normales vers l'extérieur
    axes = Matrix((e, d, nrm)).transposed()
    ellipsoide(bm, racine + d * longueur * 0.5, axes, largeur, longueur * 0.5, epaisseur, u=20, v=12)


def aile(s):
    bm = bmesh.new()
    px, py, pz = s * EPAULE[0], EPAULE[1], EPAULE[2]
    pivot = Vector((px, py, pz))
    # Couvertures : volume sculpté collé au flanc.
    rot = Matrix.Rotation(-s * 0.12, 3, 'Y')
    ellipsoide(bm, pivot + Vector((s * 0.022, 0.012, -0.065)), rot, 0.03, 0.072, 0.095, u=60, v=36)
    n_couv = len(bm.verts)
    # Rémiges : 7 plumes larges arrondies, superposées en éventail vers l'arrière et le bas.
    for k in range(7):
        f = k / 6
        racine = pivot + Vector((s * (0.03 + 0.005 * f), -0.04 + 0.085 * f, -0.1 + 0.025 * f))
        direction = Vector((s * (0.18 + 0.1 * f), 0.15 + 1.4 * f, -1.0))
        plume_large(bm, racine, direction, Vector((s * 0.15, 1, 0.15 + 0.3 * f)), 0.1 - 0.025 * f, 0.022, 0.0055)
    # Couvertures : rangs de plumes sur la face extérieure, plus petites vers l'épaule.
    tmp = bmesh.new()
    ellipsoide(tmp, pivot + Vector((s * 0.022, 0.012, -0.065)), rot, 0.03, 0.072, 0.095, u=24, v=16)
    tris = [tuple(v.co.copy() for v in f.verts) for f in tmp.faces]
    co = [v.co.copy() for v in tmp.verts]
    bvh_a = BVHTree.FromBMesh(tmp)
    tmp.free()
    poses = []
    for zz in range(11):
        for yy in range(10):
            q = pivot + Vector((s * 0.2, -0.055 + yy * 0.0145 + (zz % 2) * 0.007, -0.005 - zz * 0.0125))
            hit = bvh_a.ray_cast(q, Vector((-s, 0, 0)))
            if hit[0] and hit[1].x * s > 0.25:
                t = 0.03 + 0.012 * zz / 10
                plume(bm, hit[0], hit[1], Vector((0, 0.5, -1)), t, t * 0.38, levee=0.004)
    obj = objet_bmesh('hubert_aile_' + ('d' if s > 0 else 'g'), bm)
    me = obj.data
    for i, v in enumerate(me.vertices):
        if i < n_couv:
            v.co += v.normal * ecailles(v.co, v.normal, 80, 0.002, graine=3 + s)
    me.update()
    return obj, pivot


def queue(bm_marbre, bm_or):
    for k in range(-2, 3):
        racine = Vector((k * 0.014, 0.085, -0.16))
        direction = Vector((k * 0.25, 0.55, -1.0))
        plume_large(bm_or if k == 0 else bm_marbre, racine + Vector((0, 0.004 * abs(k), 0)), direction,
                    Vector((1, -k * 0.2, 0)), 0.085, 0.02, 0.005)


def bec_et_serres(bm):
    # Bec crochu : base sous l'arête, pointe recourbée vers le bas.
    ch = bezier(Vector((0, -0.09, 0.112)), Vector((0, -0.12, 0.106)), Vector((0, -0.113, 0.083)), 10)
    tube(bm, ch, [0.011 * (1 - i / 10) ** 0.85 + 0.0008 for i in range(11)], n=14, aplati=0.82)
    for s in (-1, 1):
        base = Vector((s * 0.045, -0.06, -0.205))
        for a in (-0.5, -0.05, 0.4, math.pi - s * 0.3):  # zygodactyle : trois devant, un derrière
            d = Vector((math.sin(a) * s, -math.cos(a), 0))
            doigt = bezier(base, base + d * 0.016 + Vector((0, 0, 0.002)), base + d * 0.028, 5)
            tube(bm, doigt, [0.0058 - 0.0008 * i / 5 for i in range(6)], n=10)
            bout = base + d * 0.028
            serre = bezier(bout, bout + d * 0.012 + Vector((0, 0, 0.001)), bout + d * 0.016 - Vector((0, 0, 0.012)), 6)
            tube(bm, serre, [0.0042 * (1 - i / 6) ** 0.8 + 0.0004 for i in range(7)], n=8)


def couronne(bm, bvh):
    """Brin de laurier posé sur le crâne (ouvert sur le front), feuilles par paires, ajusté par lancer de rayons."""
    centre = Vector((0, 0.012, 0.14))
    pts = []
    a0, a1 = math.radians(-60), math.radians(240)  # angle 90° = front (-Y)
    n = 40
    for i in range(n + 1):
        a = a0 + (a1 - a0) * i / n
        dirn = Vector((math.cos(a), -math.sin(a), 0.22)).normalized()
        hit = bvh.ray_cast(centre + dirn * 0.3, -dirn)
        p = hit[0] if hit[0] else centre + dirn * 0.1
        pts.append(p + dirn * 0.0075)
    pts = [p - (p - centre).normalized() * 0.0035 for p in pts]
    tube(bm, pts, [0.0014] * len(pts), n=6)  # tige fine, cachée sous les feuilles
    rng = random.Random(11)
    for i in range(1, n - 1):
        p = pts[i]
        t = (pts[i + 1] - pts[i - 1]).normalized()
        dehors = (p - centre)
        dehors.z = 0
        dehors.normalize()
        sens = 1 if i < n / 2 else -1  # feuilles orientées vers le front des deux côtés
        bout = min(i, n - i) / (n / 2)  # feuilles plus petites vers les extrémités (nœud à l'arrière)
        for haut in (-1, 1):
            if rng.random() < 0.08:
                continue  # quelques manques : brin irrégulier
            ouv = haut * rng.uniform(0.45, 0.95)
            ax = (t * sens + Z * ouv).normalized()
            nrm = (dehors - ax * dehors.dot(ax) + Z * rng.uniform(-0.15, 0.25)).normalized()
            longueur = (0.019 + 0.008 * bout) * rng.uniform(0.85, 1.12)
            feuille_laurier(bm, p + dehors * 0.0006, ax, nrm, longueur, longueur * rng.uniform(0.27, 0.33),
                            courbe=rng.uniform(0.08, 0.2), torsion=rng.uniform(-0.25, 0.25))


def feuille_laurier(bm, base, ax, nrm, longueur, largeur, courbe=0.12, torsion=0.0, nu=3, nv=7):
    """Feuille lancéolée (pointue aux deux bouts, plus large au premier tiers), pliée le long de la nervure,
    recourbée vers l'extérieur ; deux faces (recto et verso) pour être lisible des deux côtés."""
    cote = nrm.cross(ax).normalized()
    nrm = ax.cross(cote).normalized()
    pts = []
    for j in range(nv):
        v = j / (nv - 1)
        w = largeur * (math.sin(math.pi * v ** 0.8) ** 0.9) + 1e-4
        ligne = []
        for i in range(nu):
            u = -1 + 2 * i / (nu - 1)
            tw = torsion * v
            e = cote * math.cos(tw) + nrm * math.sin(tw)
            n2 = nrm * math.cos(tw) - cote * math.sin(tw)
            h = -0.22 * w * abs(u) + courbe * longueur * v * v  # pli en V de la nervure, bout relevé
            ligne.append(base + ax * longueur * v + e * w * u + n2 * h)
        pts.append(ligne)
    ep = nrm * 0.0007
    recto = [[bm.verts.new(q + ep) for q in l] for l in pts]
    verso = [[bm.verts.new(q - ep) for q in l] for l in pts]
    for j in range(nv - 1):
        for i in range(nu - 1):
            bm.faces.new((recto[j][i], recto[j + 1][i], recto[j + 1][i + 1], recto[j][i + 1]))
            bm.faces.new((verso[j][i], verso[j][i + 1], verso[j + 1][i + 1], verso[j + 1][i]))


def globe(bm, centre, axe, rayon, cols, n=64):
    """Sphère dont le pôle regarde dans l'axe du regard : les anneaux suivent exactement les bords de la pupille
    et de l'iris (cercles nets de près). cols : liste (angle polaire en degrés, couleur), du centre vers l'arrière."""
    axes = Z.rotation_difference(axe).to_matrix()
    pole = bm.verts.new(centre + axes @ Vector((0, 0, rayon)))
    couleurs = {pole: cols[0][1]}
    anneaux = []
    for theta, col in cols[1:]:
        t = math.radians(theta)
        ann = [bm.verts.new(centre + axes @ (Vector((math.cos(2 * math.pi * k / n) * math.sin(t),
                                                     math.sin(2 * math.pi * k / n) * math.sin(t), math.cos(t))) * rayon))
               for k in range(n)]
        for v in ann:
            couleurs[v] = col
        anneaux.append(ann)
    fond = bm.verts.new(centre + axes @ Vector((0, 0, -rayon)))
    couleurs[fond] = cols[-1][1]
    for k in range(n):
        bm.faces.new((pole, anneaux[0][k], anneaux[0][(k + 1) % n]))
        bm.faces.new((fond, anneaux[-1][(k + 1) % n], anneaux[-1][k]))
    for a1, a2 in zip(anneaux, anneaux[1:]):
        for k in range(n):
            bm.faces.new((a1[k], a2[k], a2[(k + 1) % n], a1[(k + 1) % n]))
    return couleurs


def yeux():
    bm = bmesh.new()
    pupille = (0.015, 0.01, 0.008, 1)
    cols = [(0, pupille)] + [(th, pupille) for th in (3, 6, 9, 12, 15, 18, 21)] + [(23.2, pupille), (24.8, (1.0, 0.7, 0.16, 1)),
            (27, (1.0, 0.68, 0.15, 1))]
    for th in range(32, 62, 5):  # iris ambre, plus clair au centre, puis plus sombre au bord
        k = min(1.0, max(0.0, (math.cos(math.radians(th)) - 0.55) / 0.35))
        cols.append((th, (0.75 + 0.25 * k, 0.33 + 0.33 * k, 0.05 + 0.1 * k, 1)))
    for th in range(66, 180, 8):
        cols.append((th, (0.75, 0.33, 0.05, 1)))
    couleurs = {}
    for s in (-1, 1):
        c = Vector((s * OEIL[0], OEIL[1], OEIL[2]))
        couleurs.update(globe(bm, c, Vector((s * 0.12, -1, 0)).normalized(), 0.0185, cols))
    bm.verts.index_update()
    ordre = [(v.index, col) for v, col in couleurs.items()]
    obj = objet_bmesh('hubert_yeux', bm)
    attr = obj.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, col in ordre:
        attr.data[i].color = col
    # Reflet doux et rond (dégradé, sans seuil anguleux) en haut de la pupille.
    for v in obj.data.vertices:
        s = 1 if v.co.x > 0 else -1
        d = (v.co - Vector((s * OEIL[0], OEIL[1], OEIL[2]))).normalized()
        reflet = d.dot(Vector((-s * 0.08, -1, 0.25)).normalized())
        k = min(1.0, max(0.0, (reflet - 0.9875) / 0.008))
        if k > 0:
            c0 = attr.data[v.index].color
            attr.data[v.index].color = tuple(c0[i] * (1 - k) + (1.0, 0.97, 0.9, 1)[i] * k for i in range(4))
    mat = bpy.data.materials.new('oeil')
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    ca = nt.nodes.new('ShaderNodeVertexColor')
    ca.layer_name = 'Col'
    nt.links.new(ca.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.15
    obj.data.materials.append(mat)
    return obj


# ---------------------------------------------------------------- matériaux (repris de personnage_statue.py)
def materiau_or():
    mat = bpy.data.materials.new('dorure')
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (0.8, 0.58, 0.24, 1)
    bsdf.inputs['Metallic'].default_value = 1.0
    bsdf.inputs['Roughness'].default_value = 0.3
    return mat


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
    """Marbre veiné procédural (3D, sans couture) multiplié par l'occlusion, branché sur une émission."""
    nt = mat.node_tree
    L = nt.links.new
    coord = nt.nodes.new('ShaderNodeTexCoord')
    ECH = 3.0  # le hibou est petit : veines un peu plus serrées que sur la statue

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
    ao.inputs['Distance'].default_value = 0.02
    aom = nt.nodes.new('ShaderNodeMapRange')
    aom.inputs['To Min'].default_value = 0.22
    L(ao.outputs['AO'], aom.inputs['Value'])
    prod = None
    for entree in (v1.outputs['Color'], v2.outputs['Color'], nuage.outputs['Result'], aom.outputs['Result']):
        mul = nt.nodes.new('ShaderNodeMix')
        mul.data_type = 'RGBA'
        mul.blend_type = 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1
        if prod is None:
            mul.inputs[6].default_value = (0.92, 0.9, 0.865, 1)
        else:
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


def joindre(nom, objs):
    actif = objs[0]
    with bpy.context.temp_override(active_object=actif, selected_editable_objects=objs, object=actif):
        bpy.ops.object.join()
    actif.name = nom
    return actif


# ---------------------------------------------------------------- construction
def construire():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    c = corps()
    c.data.calc_loop_triangles()
    bvh = BVHTree.FromPolygons([v.co for v in c.data.vertices], [tuple(t.vertices) for t in c.data.loop_triangles])

    bm_m, bm_o = bmesh.new(), bmesh.new()
    plumage(bm_m, bvh)
    paupieres_collerette(bm_m, bvh)
    aigrettes_et_bec(bm_m, bvh)
    queue(bm_m, bm_o)
    bec_et_serres(bm_o)
    couronne(bm_o, bvh)
    q = objet_bmesh('queue', bm_m)
    dorures = objet_bmesh('hubert_dorures', bm_o)
    dorures.data.materials.append(materiau_or())
    oeil = yeux()

    ailes = [aile(s) for s in (-1, 1)]
    # Groupes pour séparer les ailes après la cuisson commune.
    for (a, _), nom in zip(ailes, ('ag', 'ad')):
        a.vertex_groups.new(name=nom).add(list(range(len(a.data.vertices))), 1.0, 'REPLACE')
    marbre = joindre('hubert_corps', [c, q] + [a for a, _ in ailes])
    for p in marbre.data.polygons:
        p.use_smooth = True

    # Dépliage et cuisson du marbre (occlusion comprise : yeux, couronne et bec projettent leurs creux).
    marbre.data.uv_layers.new(name='UVMap')
    bpy.ops.object.select_all(action='DESELECT')
    marbre.select_set(True)
    bpy.context.view_layer.objects.active = marbre
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.003, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode='OBJECT')
    image = bpy.data.images.new('hibou_marbre', TEXTURE, TEXTURE, alpha=False)
    mat, tex = materiau_marbre(image)
    marbre.data.materials.append(mat)
    remettre = cuisson(mat, tex)
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    print('CUISSON sur', gpu())
    scene.cycles.samples = 32
    scene.render.bake.margin = 4
    bpy.ops.object.bake(type='EMIT')
    remettre()
    image.file_format = 'JPEG'
    image.pack()

    # Séparation des ailes, origine à l'épaule.
    for nom, (_, pivot), cote in (('ag', ailes[0], 'g'), ('ad', ailes[1], 'd')):
        bpy.ops.object.select_all(action='DESELECT')
        marbre.select_set(True)
        bpy.context.view_layer.objects.active = marbre
        marbre.vertex_groups.active_index = marbre.vertex_groups[nom].index
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='DESELECT')
        bpy.ops.object.vertex_group_select()
        bpy.ops.mesh.separate(type='SELECTED')
        bpy.ops.object.mode_set(mode='OBJECT')
        sep = next(o for o in bpy.context.selected_objects if o != marbre)
        sep.name = 'hubert_aile_' + cote
        sep.data.transform(Matrix.Translation(-pivot))
        sep.location = pivot
    for o in bpy.data.objects:
        if o.type == 'MESH':
            for g in list(o.vertex_groups):
                o.vertex_groups.remove(g)
    for o in bpy.data.objects:
        print('OBJET', o.name, len(o.data.vertices))


def exporter():
    bpy.ops.object.select_all(action='DESELECT')
    bpy.ops.export_scene.gltf(
        filepath=SORTIE, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=82,
        export_animations=False, export_skins=False, export_morph=False, export_apply=False, export_yup=True,
        export_lights=False, export_cameras=False, export_vertex_color='ACTIVE',
    )
    print('ECRIT', SORTIE, os.path.getsize(SORTIE))


def rendre(dossier):
    os.makedirs(dossier, exist_ok=True)
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = scene.render.resolution_y = 640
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
    cible = Vector((0, 0, 0.02))
    vues = {'face': (0, -1.1, 0.08), 'profil': (1.1, 0, 0.08), 'troisquarts': (0.7, -0.8, 0.3),
            'dos': (-0.6, 0.9, 0.25), 'gros_face': (0, -0.6, 0.12), 'gros_tq': (0.4, -0.45, 0.16)}
    for nom, pos in vues.items():
        cible = Vector((0, 0, 0.1 if nom.startswith('gros') else 0.02))
        cam.location = Vector(pos)
        cam.rotation_euler = (cible - cam.location).to_track_quat('-Z', 'Y').to_euler()
        cam.data.lens = 70
        scene.render.filepath = os.path.join(dossier, f'hibou_{nom}.png')
        bpy.ops.render.render(write_still=True)


def logo(chemin):
    """Tête et haut du buste de face, fond transparent, lumière douce : logo d'Hubert (256 px)."""
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = scene.render.resolution_y = 256
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    monde = bpy.data.worlds.new('doux')
    monde.use_nodes = True
    monde.node_tree.nodes['Background'].inputs[0].default_value = (0.8, 0.82, 0.9, 1)
    monde.node_tree.nodes['Background'].inputs[1].default_value = 0.9
    scene.world = monde
    for o in [o for o in bpy.data.objects if o.type in ('LIGHT', 'CAMERA')]:
        bpy.data.objects.remove(o)
    cle = bpy.data.objects.new('cle', bpy.data.lights.new('cle', 'AREA'))
    cle.data.energy = 18
    cle.data.size = 0.6
    cle.location = (-0.5, -0.7, 0.6)
    cle.rotation_euler = (Vector((0, 0, 0.1)) - cle.location).to_track_quat('-Z', 'Y').to_euler()
    scene.collection.objects.link(cle)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = Vector((0, -0.95, 0.12))
    cam.rotation_euler = (Vector((0, 0, 0.095)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.lens = 85
    scene.render.filepath = chemin
    bpy.ops.render.render(write_still=True)
    # Bas du buste fondu en transparence (plus de coupe nette au bord de l'image).
    im = bpy.data.images.load(chemin)
    w, h = im.size
    px = list(im.pixels)
    debut = 0.34  # fondu sur le tiers bas (rangée 0 = bas de l'image)
    for y in range(h):
        f = y / (h - 1) / debut
        if f >= 1:
            continue
        a = f * f * (3 - 2 * f)
        for x in range(w):
            i = (y * w + x) * 4
            px[i:i + 4] = [px[i] * a, px[i + 1] * a, px[i + 2] * a, px[i + 3] * a] if False else \
                [px[i], px[i + 1], px[i + 2], px[i + 3] * a]
    im.pixels = px
    im.filepath_raw = chemin
    im.file_format = 'PNG'
    im.save()
    print('LOGO', chemin, os.path.getsize(chemin))


if __name__ == '__main__':
    construire()
    exporter()
    if RENDUS:
        rendre(RENDUS)
    if LOGO:
        logo(LOGO)
