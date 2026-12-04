"""Outils communs aux six salles, en plus du kit fige (musee/kit).

Gabarit `nef-15x20` (musee/carte/GABARIT-SALLES.md, decide par Clement le 2026-12-03) : interieur de
15 x 20 x 6 m, sol a 0, origine au centre. Une seule entree, 4,0 x 3,4 m, centree dans le mur d'entree
(-Y Blender, +Z glTF), sans porte ni sas ; le visiteur arrive de la nef et regarde le mur du fond (+Y Blender,
-Z glTF), perce de fenetres sur un decor lointain (fond peint emissif, aucune lumiere dans le GLB). Murs
lateraux aveugles. Depart du visiteur en (0 ; -8) Blender, soit (0 ; 0 ; 8) glTF. Le JSON porte
"gabarit": "nef-15x20". Un noeud vide `entree_salle` marque le centre du seuil, cote nef.

Oeuvres reelles (2006-2026) : vitrine murale et cartel mural « FAIT REEL » avec sa source, pour laisser
le centre de la salle aux oeuvres imaginees et garder les passages de 1,5 m.
"""
import math

import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import kit as K
from kit import web as W

LARGEUR_ENTREE = 4.0
HAUTEUR_ENTREE = 3.4
MENTION_REELLE = "FAIT RÉEL"
GABARIT = "nef-15x20"
DEPART = (0.0, -8.0, 0.0)          # Blender ; (0 ; 0 ; 8) en glTF


def spec(**kw):
    """SalleSpec du gabarit nef-15x20 : le kit construit une salle sans porte, puis `construire` perce l'entree."""
    valeurs = dict(largeur=15.0, profondeur=20.0, hauteur=6.0, porte=None)
    valeurs.update(kw)
    return K.SalleSpec(**valeurs)


def _paroi(nom, x0, x1, y0, y1, z0, z1, mat):
    """Meme bloc que le kit, UV continues d'un bloc a l'autre."""
    ob = K.boite(nom, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mat,
                 col="Architecture")
    couche = ob.data.uv_layers["UVMap"]
    for p in ob.data.polygons:
        axe = max(range(3), key=lambda a: abs(p.normal[a]))
        dec = [(ob.location.y, ob.location.z), (ob.location.x, ob.location.z), (ob.location.x, ob.location.y)][axe]
        for li in p.loop_indices:
            couche.data[li].uv.x += dec[0]
            couche.data[li].uv.y += dec[1]
    return ob


def construire(s, m, huisserie=None):
    """Salle du kit (sans porte), mur droit plein et mur d'entree perce de l'entree de 4 m.
    huisserie : materiau de l'encadrement (par defaut m["metal"])."""
    K.construire_salle(s, materiaux=m)
    L, P, H, e = s.largeur, s.profondeur, s.hauteur, s.epaisseur
    x, y = L / 2, P / 2
    a = LARGEUR_ENTREE / 2
    bpy.data.objects.remove(bpy.data.objects["Mur_entree"], do_unlink=True)
    _paroi("Mur_droit", x, x + e, -y, y, 0, H, m["mur"])
    _paroi("Mur_entree_a", -x - e, -a, -y - e, -y, 0, H, m["mur"])
    _paroi("Mur_entree_b", a, x + e, -y - e, -y, 0, H, m["mur"])
    _paroi("Mur_entree_linteau", -a, a, -y - e, -y, HAUTEUR_ENTREE, H, m["mur"])
    hu = huisserie or m["metal"]
    for nom, xx in (("a", -a), ("b", a)):
        K.boite("Entree_chambranle_" + nom, (0.08, e + 0.06, HAUTEUR_ENTREE), (xx, -y - e / 2, HAUTEUR_ENTREE / 2),
                hu, 0.012, col="Architecture")
    K.boite("Entree_chambranle_haut", (LARGEUR_ENTREE + 0.08, e + 0.06, 0.08), (0, -y - e / 2, HAUTEUR_ENTREE),
            hu, 0.012, col="Architecture")
    if s.liseres:
        h, ep = 0.035, 0.025
        K.boite("Lisere_droit", (ep, P - 0.1, h), (x - ep / 2, 0, 0.09), m["lisere"], col="Architecture")
        for nom, x0, x1 in (("a", -x + 0.05, -a - 0.1), ("b", a + 0.1, x - 0.05)):
            K.boite("Lisere_entree_" + nom, (x1 - x0, ep, h), ((x0 + x1) / 2, -y + ep / 2, 0.09), m["lisere"],
                    col="Architecture")
    K.boite("Plinthe_droite", (0.03, P, 0.07), (x - 0.015, 0, 0.035), m["metal"], 0.006, col="Architecture")
    ent = bpy.data.objects.new("entree_salle", None)
    ent.empty_display_type = "SINGLE_ARROW"
    ent.empty_display_size = 0.8
    ent.location = (0, -y - e, 0)
    ent.rotation_euler = (0, 0, math.pi)        # +Y local vers la nef
    ent["largeur"] = LARGEUR_ENTREE
    ent["hauteur"] = HAUTEUR_ENTREE
    K.lier(ent, "Web")
    return m


def texture_ciel(nom, haut, horizon, bas, relief, graine=1, taille=(2048, 1024), relief_haut=0.32, etoiles=0):
    """Fond peint vu par les fenetres : degrade de ciel (couleurs sRGB 0-255), silhouette lointaine
    (collines ou toits) et etoiles facultatives. Retourne le chemin du JPEG (dans W.GENERE)."""
    w, h = taille
    rnd = np.random.default_rng(graine)
    v = np.linspace(0, 1, h)[:, None]                       # 0 en bas de l'image
    c_haut, c_hor, c_bas = (np.array(c, float) / 255 for c in (haut, horizon, bas))
    t = np.clip((v - 0.3) / 0.7, 0, 1) ** 0.8
    ciel = c_hor * (1 - t[..., None]) + c_haut * t[..., None]
    ciel = np.repeat(ciel, w, axis=1)
    x = np.linspace(0, 1, w)
    crete = np.full(w, 0.18)
    for k, amp in ((3, 0.05), (7, 0.03), (17, 0.015), (41, 0.007)):
        crete += amp * np.sin(2 * np.pi * (k * x + rnd.random()))
    crete = np.clip(crete, 0.05, relief_haut)
    masque = (np.arange(h)[:, None] / h) < crete[None, :]
    ciel[masque] = np.array(relief, float) / 255
    if etoiles:
        ys = rnd.integers(int(h * 0.45), h, etoiles)
        xs = rnd.integers(0, w, etoiles)
        ciel[ys, xs] = 1.0
    ciel[:int(h * 0.05)] = c_bas                              # ligne 0 = bas de l'image dans Blender
    return W._ecrire(ciel, os.path.join(W.GENERE, nom + "_ciel.jpg"), 88)


def mat_fond_peint(nom, chemin, force=1.0):
    """Materiau emissif texture (exporte en emissiveTexture glTF), pour le decor derriere les fenetres."""
    m = W.mat_web(nom, (0.0, 0.0, 0.0), 1.0)
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = W._charger(chemin, True)
    t.extension = "EXTEND"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = force
    return m


def fenetres(s, m, baies, z0, z1, cadre, vitre, fond, mat_mur=None, meneaux=(1, 2), recul=6.0, cintre=False):
    """Perce le mur du fond (+Y) de baies [(x_centre, largeur), ...] entre z0 et z1, avec cadre, meneaux,
    appui et vitre, puis pose un fond peint `fond` (materiau) a `recul` metres derriere.
    meneaux = (verticaux, horizontaux) par baie. Les morceaux du mur s'appellent Mur_fond_*."""
    L, P, H, e = s.largeur, s.profondeur, s.hauteur, s.epaisseur
    x, y = L / 2, P / 2
    vieux = bpy.data.objects["Mur_fond"]
    mm = vieux.data.materials[0] if mat_mur is None else mat_mur
    bpy.data.objects.remove(vieux, do_unlink=True)
    baies = sorted(baies)
    bords = [-x - e]
    for xc, lb in baies:
        bords += [xc - lb / 2, xc + lb / 2]
    bords.append(x + e)
    for i in range(0, len(bords), 2):
        if bords[i + 1] - bords[i] > 1e-3:
            _paroi(f"Mur_fond_plein{i // 2}", bords[i], bords[i + 1], y, y + e, 0, H, mm)
    for i, (xc, lb) in enumerate(baies):
        x0, x1 = xc - lb / 2, xc + lb / 2
        _paroi(f"Mur_fond_allege{i}", x0, x1, y, y + e, 0, z0, mm)
        _paroi(f"Mur_fond_linteau{i}", x0, x1, y, y + e, z1, H, mm)
        k = 0.07
        for nom, taille, pos in (("g", (k, e + 0.04, z1 - z0), (x0 + k / 2, y + e / 2, (z0 + z1) / 2)),
                                 ("d", (k, e + 0.04, z1 - z0), (x1 - k / 2, y + e / 2, (z0 + z1) / 2)),
                                 ("h", (lb, e + 0.04, k), (xc, y + e / 2, z1 - k / 2)),
                                 ("b", (lb, e + 0.04, k), (xc, y + e / 2, z0 + k / 2))):
            K.boite(f"Fenetre{i}_cadre_{nom}", taille, pos, cadre, 0.01, col="Architecture")
        K.boite(f"Fenetre{i}_appui", (lb + 0.16, 0.22, 0.05), (xc, y - 0.08, z0 - 0.025), cadre, 0.01,
                col="Architecture")
        nv, nh = meneaux
        for j in range(1, nv + 1):
            xx = x0 + lb * j / (nv + 1)
            K.boite(f"Fenetre{i}_meneau_v{j}", (0.045, 0.06, z1 - z0), (xx, y + e / 2, (z0 + z1) / 2), cadre,
                    col="Architecture")
        for j in range(1, nh + 1):
            zz = z0 + (z1 - z0) * j / (nh + 1)
            K.boite(f"Fenetre{i}_meneau_h{j}", (lb, 0.06, 0.045), (xc, y + e / 2, zz), cadre, col="Architecture")
        K.boite(f"Fenetre{i}_vitre", (lb, 0.01, z1 - z0), (xc, y + e / 2 + 0.02, (z0 + z1) / 2), vitre,
                col="Architecture")
    xa = min(xc - lb / 2 for xc, lb in baies) - recul
    xb = max(xc + lb / 2 for xc, lb in baies) + recul
    hd = H + 2 * recul * 0.4
    deco = K.boite("Decor_lointain", (xb - xa, 0.05, hd), ((xa + xb) / 2, y + e + recul, H / 2), fond,
                   col="Architecture")
    couche = deco.data.uv_layers["UVMap"]
    for p in deco.data.polygons:            # une seule image sur toute la face
        for li in p.loop_indices:
            co = deco.data.vertices[deco.data.loops[li].vertex_index].co
            couche.data[li].uv = ((co.x + (xb - xa) / 2) / (xb - xa), (co.z + hd / 2) / hd)
    W.collision("col_mur_fond", (0, y + e / 2, H / 2), (L + 2 * e, e, H))


def collisions_murs():
    """Une boite par mur (Mur_*), dont les deux montants et le linteau de l'entree."""
    from mathutils import Vector
    for ob in list(bpy.data.objects):
        if ob.type == "MESH" and ob.name.startswith("Mur_"):
            bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
            lo = Vector([min(v[i] for v in bb) for i in range(3)])
            hi = Vector([max(v[i] for v in bb) for i in range(3)])
            W.collision("col_" + ob.name.lower(), (lo + hi) / 2, hi - lo)


# ---------------------------------------------------------------- oeuvres reelles au mur

def repere_mur(s, mur, u):
    """(position monde au pied du mur, angle Z) ; le lecteur est du cote -Y local, face au mur.
    u : abscisse le long du mur (y pour les murs gauche et droit, x pour le fond)."""
    x, y = s.largeur / 2, s.profondeur / 2
    if mur == "gauche":
        return (-x, u, 0.0), math.pi / 2
    if mur == "droit":
        return (x, u, 0.0), -math.pi / 2
    if mur == "fond":
        return (u, y, 0.0), 0.0
    raise ValueError(mur)


def _poser(ob, base, local):
    ob.matrix_world = base @ Matrix.Translation(local)
    return ob


def vitrine_murale(nom, s, mur, u, m, verre, fond, lumiere, largeur=1.0, haut=0.95, prof=0.36, z0=1.12):
    """Caisson de bois accroche au mur, fond sombre, vitre, bandeau lumineux en haut.
    Retourne (objets, matrice du centre du plancher interieur, boite de collision (centre, taille) monde)."""
    pos, angle = repere_mur(s, mur, u)
    base = Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, "Z")
    ep = 0.035
    yc = -prof / 2
    objs = []
    b = m["bois"]
    objs.append(_poser(K.boite(nom + "_dos", (largeur, 0.012, haut), (0, 0, 0), fond, col="Mobilier"), base,
                       (0, -0.006, z0 + haut / 2)))
    for sx in (-1, 1):
        objs.append(_poser(K.boite(nom + f"_cote{sx}", (ep, prof, haut + 2 * ep), (0, 0, 0), b, 0.005,
                                   col="Mobilier"), base, (sx * (largeur / 2 + ep / 2), yc, z0 + haut / 2)))
    for nm, z in (("bas", z0 - ep / 2), ("haut", z0 + haut + ep / 2)):
        objs.append(_poser(K.boite(nom + "_" + nm, (largeur + 2 * ep, prof, ep), (0, 0, 0), b, 0.005,
                                   col="Mobilier"), base, (0, yc, z)))
    objs.append(_poser(K.boite(nom + "_plancher", (largeur, prof - 0.02, 0.012), (0, 0, 0), fond, col="Mobilier"),
                       base, (0, yc + 0.01, z0 + 0.006)))
    objs.append(_poser(K.boite(nom + "_vitre", (largeur + 0.004, 0.008, haut), (0, 0, 0), verre, col="Mobilier"),
                       base, (0, -prof + 0.01, z0 + haut / 2)))
    objs.append(_poser(K.boite(nom + "_led", (largeur - 0.06, 0.03, 0.012), (0, 0, 0), lumiere, col="Mobilier"),
                       base, (0, -prof + 0.06, z0 + haut - 0.012)))
    # lumiere du rendu Cycles seulement (le site garde la reglette emissive) : debouche l'interieur
    lum = base @ Matrix.Translation((0, yc + 0.03, z0 + haut - 0.05))
    K.lumiere_surface(nom + "_L", lum.translation[:], (lum @ Matrix.Translation((0, 0, -1))).translation[:], 35,
                      largeur * 0.8, (1.0, 0.95, 0.88), prof * 0.6)
    interieur = base @ Matrix.Translation((0, yc + 0.01, z0 + 0.012))
    cw = base @ Matrix.Translation((0, yc, z0 + haut / 2))
    l, p = largeur + 2 * ep, prof
    taille = (abs(math.cos(angle)) * l + abs(math.sin(angle)) * p,
              abs(math.sin(angle)) * l + abs(math.cos(angle)) * p, haut + 2 * ep)
    return objs, interieur, (cw.translation.copy(), taille)


def dans(objs, mat):
    """Pose dans une vitrine des objets construits autour de l'origine (X le long du mur, -Y vers le
    visiteur, Z vers le haut), par exemple le plancher interieur rendu par vitrine_murale."""
    bpy.context.view_layer.update()        # matrix_world des objets tout juste crees
    for ob in objs:
        ob.matrix_world = mat @ ob.matrix_world
    return objs


def insecable(texte):
    """Espaces insecables avant : ; ? ! » et apres «, pour que le retour a la ligne ne les isole pas."""
    for a, b in ((" :", "\u00a0:"), (" ;", "\u00a0;"), (" ?", "\u00a0?"), (" !", "\u00a0!"), (" »", "\u00a0»"),
                 ("« ", "«\u00a0")):
        texte = texte.replace(a, b)
    return texte


def cartel_mural(nom, s, mur, u, annee, titre, corps, m, mention=MENTION_REELLE, largeur=0.95, haut=0.88,
                 h_centre=1.57, taille_corps=0.046, car=44):
    """Cartel du kit, vertical et accroche au mur (sans pied ni semelle). Retourne (objets, position monde)."""
    pos, angle = repere_mur(s, mur, u)
    base = Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, "Z") @ Matrix.Translation((0, -0.045, 0))
    objs = W.cartel(nom, base.translation[:], angle, annee, titre, insecable(corps), m, largeur=largeur, haut=haut,
                    inclinaison=math.radians(90), h_centre=h_centre, taille_corps=taille_corps, car=car,
                    mention=mention)
    garde = []
    for ob in objs:
        if ob.name.endswith("_pied") or ob.name.endswith("_semelle"):
            bpy.data.objects.remove(ob, do_unlink=True)
        else:
            garde.append(ob)
    return garde, base.translation.copy()


def oeuvre_json(oe, alt, vers_gltf, mention_fiction="Découverte imaginée"):
    """Entree du JSON pour une oeuvre (reelle si oe["reel"], avec sa source)."""
    ob = bpy.data.objects[oe["id"]]
    e = {"id": oe["id"], "noeud": oe["id"], "annee": oe["annee"], "titre": oe["titre"]}
    if oe.get("reel"):
        e.update(mention="Fait réel", fiction=False, reel=True, source=oe["source"])
    else:
        e.update(mention=mention_fiction, fiction=True, reel=False)
    e.update(cartel=oe["cartel"], texte_alternatif=alt, position=vers_gltf(ob.location),
             cartel_noeud="cartel_" + oe["court"])
    return e


# ---------------------------------------------------------------- volumes propres (T043)

def _retirer(predicat):
    for ob in list(bpy.data.objects):
        if predicat(ob):
            bpy.data.objects.remove(ob, do_unlink=True)


def voute_berceau(s, m, fleche=2.2, n=24, verriere=(0.38, 0.62), vitre=None, cadre=None, tirants=True):
    """Remplace le plafond plat par une voute en berceau (axe Y) posee sur les murs lateraux, avec ses deux
    tympans. Une bande vitree s'ouvre au sommet entre les fractions `verriere` de l'arc. Les solives restent
    comme tirants ; les dalles lumineuses, collees au plafond plat, sont retirees.
    Renvoie la fonction hauteur(x) de l'intrados (pour accrocher les suspensions)."""
    L, P, H, e = s.largeur, s.profondeur, s.hauteur, s.epaisseur
    x0, y0 = L / 2, P / 2
    _retirer(lambda ob: ob.name == "Plafond" or ob.name.startswith("Dalle_")
             or (not tirants and ob.type == "MESH" and (ob.name.startswith("Solive_") or ob.name.startswith("Rail_"))))

    def z_de(t):        # t de 0 (x = -x0) a 1 (x = +x0)
        return H + fleche * math.sin(math.pi * t)

    def point(t, r=0.0):
        a = math.pi * t
        # normale de l'ellipse approchee : on epaissit verticalement
        return (-x0 + 2 * x0 * t, z_de(t) + r)

    a0, a1 = verriere if vitre else (1.0, 1.0)
    for nom, (ta, tb) in (("a", (0.0, a0)), ("b", (a1, 1.0))):
        if tb - ta < 1e-6:
            continue
        k = max(2, int(n * (tb - ta)) + 1)
        ts = [ta + (tb - ta) * i / (k - 1) for i in range(k)]
        verts, faces = [], []
        for y in (-y0 - e, y0 + e):
            for t in ts:
                x, z = point(t)
                verts.append((x, y, z))
                verts.append((x, y, z + e))
        nb = len(ts)

        def idx(face_y, i, haut):
            return face_y * nb * 2 + i * 2 + (1 if haut else 0)
        for i in range(nb - 1):
            faces.append((idx(0, i, 0), idx(0, i + 1, 0), idx(1, i + 1, 0), idx(1, i, 0)))     # intrados (vers le bas)
            faces.append((idx(0, i, 1), idx(1, i, 1), idx(1, i + 1, 1), idx(0, i + 1, 1)))     # extrados
            faces.append((idx(0, i, 0), idx(0, i, 1), idx(0, i + 1, 1), idx(0, i + 1, 0)))
            faces.append((idx(1, i, 0), idx(1, i + 1, 0), idx(1, i + 1, 1), idx(1, i, 1)))
        ob = K.objet_mesh("Voute_" + nom, verts, faces, m["plafond"], "Architecture")
        bpy.context.view_layer.objects.active = ob
        me = ob.data
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        K.uv_metres(me)
    # tympans au-dessus des murs du fond et d'entree
    for nom, ya, yb in (("fond", y0, y0 + e), ("entree", -y0 - e, -y0)):
        verts = []
        for t in [i / n for i in range(n + 1)]:
            x, z = point(t)
            verts += [(x, ya, H), (x, ya, z), (x, yb, H), (x, yb, z)]
        faces = []
        for i in range(n):
            b = 4 * i
            faces += [(b, b + 4, b + 5, b + 1), (b + 2, b + 3, b + 7, b + 6)]
        ob = K.objet_mesh("Tympan_" + nom, verts, faces, m["mur"], "Architecture")
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
        K.uv_metres(ob.data)
    # eclairage indirect (rendu Cycles) : corniches lumineuses qui eclairent l'intrados
    for sx in (-1, 1):
        for j, yy in enumerate((-y0 * 0.5, y0 * 0.5)):
            K.lumiere_surface(f"L_Voute_{'g' if sx < 0 else 'd'}{j}", (sx * (x0 - 0.4), yy, H - 0.32),
                              (sx * x0 * 0.2, yy, H + fleche), 420, 2.0, (1.0, 0.9, 0.78), y0 * 0.9)
        K.boite(f"Corniche_{'g' if sx < 0 else 'd'}", (0.3, P, 0.14), (sx * (x0 - 0.15), 0, H - 0.30), m["metal"],
                0.01, col="Architecture")
    if vitre:
        xa, xb = -x0 + 2 * x0 * a0, -x0 + 2 * x0 * a1
        zc = z_de(0.5) + 0.25
        K.boite("Verriere_voute", (xb - xa + 0.2, P - 0.4, 0.02), (0, 0, zc), vitre, col="Architecture")
        for j in range(int(P // 1.5) + 1):
            yy = -y0 + 0.2 + j * (P - 0.4) / int(P // 1.5)
            K.boite(f"Verriere_voute_traverse{j}", (xb - xa + 0.3, 0.06, 0.08), (0, yy, zc - 0.04), cadre or m["metal"],
                    col="Architecture")
        for sx, xx in (("g", xa), ("d", xb)):
            K.boite(f"Verriere_voute_rive_{sx}", (0.12, P, zc - z_de(a0) + 0.1), (xx, 0, (zc + z_de(a0)) / 2),
                    cadre or m["metal"], col="Architecture")
    return lambda x, y=0.0: z_de((x + x0) / (2 * x0))


def coupole(s, m, centre=(0.0, 0.0), rayon=3.2, oculus=0.7, vitre=None, mat_coupole=None):
    """Perce le plafond plat d'un carre et pose dessus un tambour et une coupole hemispherique, ouverte au
    sommet d'un oculus vitre. Les solives et attaches qui traversent l'ouverture sont retirees."""
    L, P, H, e = s.largeur, s.profondeur, s.hauteur, s.epaisseur
    x0, y0 = L / 2, P / 2
    cx, cy = centre
    r = rayon
    plafond = bpy.data.objects["Plafond"]
    mat = plafond.data.materials[0]
    bpy.data.objects.remove(plafond, do_unlink=True)

    def dans(ob):
        bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box] if ob.type == "MESH" else []
        if not bb:
            return False
        lo = [min(v[i] for v in bb) for i in range(3)]
        hi = [max(v[i] for v in bb) for i in range(3)]
        return lo[1] < cy + r and hi[1] > cy - r and lo[0] < cx + r and hi[0] > cx - r and hi[2] > H - 0.6
    bpy.context.view_layer.update()
    _retirer(lambda ob: (ob.name.startswith("Solive_") or ob.name.startswith("Rail_attache_")
                         or ob.name.startswith("Dalle_")) and dans(ob))
    for nom, (xa, xb, ya, yb) in (("g", (-x0 - e, cx - r, -y0 - e, y0 + e)), ("d", (cx + r, x0 + e, -y0 - e, y0 + e)),
                                  ("av", (cx - r, cx + r, -y0 - e, cy - r)), ("ar", (cx - r, cx + r, cy + r, y0 + e))):
        _paroi("Plafond_" + nom, xa, xb, ya, yb, H, H + e, mat)
    mc = mat_coupole or mat
    # tambour carre vers cercle : un anneau plat qui ferme les coins
    W.tour("Coupole_anneau", [(r * 1.42, H + e), (r, H + e)], mc, 64, (cx, cy, 0), col="Architecture")
    prof = []
    n = 16
    for k in range(n + 1):
        a = (math.pi / 2) * k / n
        rr = r * math.cos(a)
        if rr < oculus:
            prof.append((oculus, H + e + r * math.sin(math.acos(oculus / r))))
            break
        prof.append((rr, H + e + r * math.sin(a)))
    W.tour("Coupole", prof[::-1], mc, 64, (cx, cy, 0), col="Architecture")       # profil descendant : faces vers l'interieur
    zo = prof[-1][1]
    K.lumiere_surface("L_Coupole", (cx, cy, H - 0.4), (cx, cy, zo), 380, r * 1.4, (1.0, 0.92, 0.82))
    W.tour("Coupole_oculus_bague", [(oculus + 0.08, zo), (oculus + 0.08, zo + 0.12), (oculus, zo + 0.12), (oculus, zo)],
           m["metal"], 48, (cx, cy, 0), col="Architecture")
    if vitre:
        K.cylindre("Coupole_oculus_vitre", (cx, cy, zo + 0.10), (cx, cy, zo + 0.11), oculus, vitre, n=48,
                   col="Architecture")
    for k in range(8):                   # nervures
        a = 2 * math.pi * k / 8
        pts = [(cx + p[0] * math.cos(a), cy + p[0] * math.sin(a), p[1] - 0.03) for p in prof]
        K.tube(f"Coupole_nervure{k}", pts, 0.05, m["metal"], col="Architecture")
    return zo


def pans_coupes(s, m, c_entree=1.2, c_fond=1.2):
    """Plan octogonal : un pan oblique dans chaque angle (prisme plein du sol au plafond). Renvoie les boites
    de collision (centre, taille) a ajouter."""
    L, P, H = s.largeur, s.profondeur, s.hauteur
    x0, y0 = L / 2, P / 2
    col = []
    for nom, sx, sy, c in (("ag", -1, -1, c_entree), ("ad", 1, -1, c_entree), ("fg", -1, 1, c_fond),
                           ("fd", 1, 1, c_fond)):
        if c <= 0:
            continue
        xa, ya = sx * x0, sy * y0
        tri = [(xa, ya), (xa - sx * c, ya), (xa, ya - sy * c)]
        verts = [(x, y, 0.0) for x, y in tri] + [(x, y, H) for x, y in tri]
        faces = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
        ob = K.objet_mesh("Pan_" + nom, verts, faces, m["mur"], "Architecture")
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
        K.uv_metres(ob.data)
        # plinthe lumineuse le long du pan
        a, b = Vector((xa - sx * c, ya, 0)), Vector((xa, ya - sy * c, 0))
        mil, d = (a + b) / 2, (b - a)
        n_in = Vector((-sx, -sy, 0)).normalized() * 0.015
        K.boite("Pan_" + nom + "_lisere", (d.length - 0.1, 0.025, 0.035), (mil.x + n_in.x, mil.y + n_in.y, 0.09),
                m["lisere"], rot=(0, 0, math.atan2(d.y, d.x)), col="Architecture")
        col.append(((xa - sx * c / 2, ya - sy * c / 2, H / 2), (c, c, H)))
    return col


def suspensions(m, points, z_plafond, abat, ampoule, h_bas=3.6):
    """Luminaires modelises : tige depuis le plafond, abat-jour conique, ampoule emissive.
    z_plafond : hauteur du plafond (nombre) ou fonction de x."""
    for k, (x, y) in enumerate(points):
        zp = z_plafond(x, y) if callable(z_plafond) else z_plafond
        K.cylindre(f"Suspension_{k}_tige", (x, y, zp), (x, y, h_bas + 0.32), 0.008, m["metal"], n=8, col="Decor")
        W.tour(f"Suspension_{k}_abat", [(0.03, h_bas + 0.34), (0.06, h_bas + 0.32), (0.32, h_bas + 0.04),
                                        (0.30, h_bas), (0.27, h_bas + 0.02), (0.03, h_bas + 0.30)], abat, 40,
               (x, y, 0), col="Decor")
        K.cylindre(f"Suspension_{k}_ampoule", (x, y, h_bas + 0.05), (x, y, h_bas + 0.14), 0.06, ampoule, n=16,
                   col="Decor")


# ---------------------------------------------------------------- decors thematiques

def _bruit(p, graine, octaves=4):
    from mathutils import noise
    v, a, f = 0.0, 1.0, 1.0
    for _ in range(octaves):
        v += a * noise.noise(Vector((p[0] * f + graine * 13.1, p[1] * f + graine * 7.7, p[2] * f + graine * 3.3)))
        a *= 0.5
        f *= 2.1
    return v


def paroi_rocheuse(nom, origine, u, v, lu, lv, n, mat, amp=0.4, pas=0.22, graine=0, masques=(), trous=(),
                   echelle=0.9):
    """Surface rocheuse : grille (origine + s*u + t*v, s dans [0, lu], t dans [0, lv]) poussee vers l'interieur
    (vecteur n) par un bruit fractal d'amplitude `amp`. `masques` : rectangles (s0, t0, s1, t1) ou la roche
    revient a plat contre le mur (vitrines, cartels, textes) ; `trous` : rectangles laisses vides (entree)."""
    origine, u, v, n = Vector(origine), Vector(u).normalized(), Vector(v).normalized(), Vector(n).normalized()
    ns, nt = max(2, int(lu / pas)), max(2, int(lv / pas))
    verts, faces, ids = [], [], {}

    def attenuation(s, t):
        k = min(1.0, s / 0.4, (lu - s) / 0.4, t / 0.25 + 0.3, 1.0)
        for (s0, t0, s1, t1) in masques:
            d = max(s0 - s, s - s1, t0 - t, t - t1)          # distance au rectangle (negative dedans)
            k = min(k, max(0.0, min(1.0, (d - 0.05) / 0.35)))
        return max(0.0, k)
    for i in range(ns + 1):
        for j in range(nt + 1):
            s, t = lu * i / ns, lv * j / nt
            p = origine + u * s + v * t
            b = 0.5 + 0.5 * _bruit((p.x * echelle, p.y * echelle, p.z * echelle), graine)
            ids[i, j] = len(verts)
            # 3 cm devant le mur meme a plat : la roche ne retombe jamais sur le mur (pas de mur visible)
            verts.append(p + n * (0.03 + amp * max(0.0, min(1.0, b)) * attenuation(s, t)))

    def dans_trou(s, t):
        return any(s0 <= s <= s1 and t0 <= t <= t1 for (s0, t0, s1, t1) in trous)
    for i in range(ns):
        for j in range(nt):
            sc, tc = lu * (i + 0.5) / ns, lv * (j + 0.5) / nt
            if dans_trou(sc, tc):
                continue
            faces.append((ids[i, j], ids[i + 1, j], ids[i + 1, j + 1], ids[i, j + 1]))
    ob = K.objet_mesh(nom, verts, faces, mat, "Architecture", lisse=True)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    # normales tournees vers l'interieur de la salle
    for f in bm.faces:
        if f.normal.dot(n) < 0:
            f.normal_flip()
    bm.to_mesh(ob.data)
    bm.free()
    K.uv_metres(ob.data)
    return ob


def retirer_plafond(garder_solives=False):
    """Retire le plafond plat du kit et ce qui y est accroche (dalles, rails, attaches, solives)."""
    noms = ["Plafond", "Dalle_", "Rail_"] + ([] if garder_solives else ["Solive_"])
    _retirer(lambda ob: ob.type == "MESH" and any(ob.name == p or (p.endswith("_") and ob.name.startswith(p))
                                                   for p in noms))


def chapiteau(s, mats, h_sommet=3.4, centre=(0.0, 1.0), n=36, mat_mat=None):
    """Toile de chapiteau rayee tendue des murs (a la hauteur H) jusqu'a un mat central, avec un leger creux.
    mats : deux materiaux alternes. Renvoie (fonction hauteur(x, y), boite de collision du mat)."""
    L, P, H = s.largeur, s.profondeur, s.hauteur
    x0, y0 = L / 2, P / 2
    cx, cy = centre
    retirer_plafond()
    per = 2 * (L + P)

    def bord(t):            # point du perimetre, t de 0 a 1
        d = t * per
        if d < L:
            return (-x0 + d, -y0)
        d -= L
        if d < P:
            return (x0, -y0 + d)
        d -= P
        if d < L:
            return (x0 - d, y0)
        return (-x0, y0 - (d - L))
    sommet = Vector((cx, cy, H + h_sommet))
    k = 8
    for b in range(n):
        ta, tb = b / n, (b + 1) / n
        pts = [bord(ta + (tb - ta) * q / 3) for q in range(4)]
        verts, faces = [], []
        for q, (x, y) in enumerate(pts):
            for r in range(k + 1):
                f = r / k
                p = Vector((x, y, H)).lerp(sommet, f)
                p.z -= 0.45 * math.sin(math.pi * f)        # toile qui s'affaisse entre bord et mat
                verts.append(p[:])
        for q in range(3):
            for r in range(k):
                a = q * (k + 1) + r
                faces.append((a, a + 1, a + k + 2, a + k + 1))
        ob = K.objet_mesh(f"Chapiteau_{b}", verts, faces, mats[b % 2], "Architecture", lisse=True)
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for fc in bm.faces:
            if fc.normal.z > 0:
                fc.normal_flip()
        bm.to_mesh(ob.data)
        bm.free()
        K.uv_metres(ob.data)
    mm = mat_mat or mats[0]
    K.cylindre("Chapiteau_mat", (cx, cy, 0), (cx, cy, H + h_sommet + 0.4), 0.12, mm, n=20, col="Architecture")
    K.cylindre("Chapiteau_mat_pied", (cx, cy, 0), (cx, cy, 0.25), 0.3, mm, r2=0.16, n=24, col="Architecture")
    W.tour("Chapiteau_couronne", [(0.0, H + h_sommet - 0.1), (0.45, H + h_sommet - 0.25), (0.45, H + h_sommet - 0.15),
                                  (0.0, H + h_sommet + 0.05)], mm, 32, (cx, cy, 0), col="Architecture")

    def hauteur(x, y=0.0):
        f = 1.0 - max(abs(x - cx) / (x0 + abs(cx)), abs(y - cy) / (y0 + abs(cy)))
        f = max(0.0, min(1.0, f))
        return H + h_sommet * f - 0.45 * math.sin(math.pi * f)
    return hauteur, ((cx, cy, 1.5), (0.6, 0.6, 3.0))


def ciel_zenithal(s, mat, hauteur=6.0):
    """Grand plan emissif au-dessus d'une verriere : le ciel vu a travers le toit (aucune lumiere dans le GLB)."""
    L, P, H = s.largeur, s.profondeur, s.hauteur
    K.boite("Ciel_zenithal", (L + 12, P + 12, 0.05), (0, 0, H + hauteur), mat, col="Architecture")


def rideaux(nom, s, mur, u0, u1, mat, haut=5.2, plis=0.09, pas=0.18):
    """Rideau de velours a plis le long d'un mur (u de u0 a u1), du sol a `haut`, avec sa tringle."""
    pos, angle = repere_mur(s, mur, 0.0)
    base = Matrix.Translation(pos) @ Matrix.Rotation(angle, 4, "Z")
    n = max(2, int((u1 - u0) / pas))
    verts, faces = [], []
    for i in range(n + 1):
        uu = u0 + (u1 - u0) * i / n
        prof = -0.12 - plis * (0.5 + 0.5 * math.sin(i * math.pi / 1.5))
        for z in (0.03, haut):
            verts.append((base @ Vector((-uu if mur == "droit" else uu, prof, z)))[:])
    for i in range(n):
        a = 2 * i
        faces.append((a, a + 2, a + 3, a + 1))
    ob = K.objet_mesh(nom, verts, faces, mat, "Decor", lisse=True)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    centre = Vector((0, 0, haut / 2))
    for fc in bm.faces:
        if fc.normal.dot(centre - fc.calc_center_median()) < 0:
            fc.normal_flip()
    bm.to_mesh(ob.data)
    bm.free()
    K.uv_metres(ob.data)
    return ob


def arcades(nom, s, mur, positions, m, mat, largeur=2.6, h_pied=3.2, saillie=0.12):
    """Arcature murale : pilastres et arcs en plein cintre plaques contre un mur, aux abscisses `positions`
    (centres des arcs)."""
    pos0, angle = repere_mur(s, mur, 0.0)
    base = Matrix.Translation(pos0) @ Matrix.Rotation(angle, 4, "Z")
    sg = -1 if mur == "droit" else 1         # sens de l'axe local le long du mur
    xs = sorted(positions)
    piles = sorted({round(x - largeur / 2, 3) for x in xs} | {round(x + largeur / 2, 3) for x in xs})
    for k, uu in enumerate(piles):
        p = base @ Vector((sg * uu, -saillie / 2, h_pied / 2))
        ob = K.boite(f"{nom}_pilastre{k}", (0.32, saillie, h_pied), (0, 0, 0), mat, 0.01, col="Architecture")
        ob.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(angle, 4, "Z")
        q = base @ Vector((sg * uu, -saillie / 2 - 0.02, h_pied + 0.05))
        ob = K.boite(f"{nom}_chapiteau{k}", (0.42, saillie + 0.06, 0.1), (0, 0, 0), mat, 0.01, col="Architecture")
        ob.matrix_world = Matrix.Translation(q) @ Matrix.Rotation(angle, 4, "Z")
    for k, uc in enumerate(xs):
        r = largeur / 2
        pts = [(base @ Vector((sg * (uc + r * math.cos(math.pi * t / 16)), -saillie / 2, h_pied + 0.1
                               + r * math.sin(math.pi * t / 16))))[:] for t in range(17)]
        K.tube(f"{nom}_arc{k}", pts, 0.09, mat, col="Architecture")


def double_face(collections=("Architecture", "Decor")):
    """Materiaux de l'architecture et du decor affiches des deux cotes (doubleSided en glTF) : une voute,
    une roche ou un rideau vus de l'autre cote ne laissent plus de trou dans le site."""
    vus = set()
    for nom in collections:
        col = bpy.data.collections.get(nom)
        if not col:
            continue
        for ob in col.all_objects:
            if ob.type not in {"MESH", "CURVE", "FONT"} or not ob.data:
                continue
            for mat in getattr(ob.data, "materials", []):
                if mat and mat.name not in vus:
                    mat.use_backface_culling = False
                    vus.add(mat.name)
    return len(vus)
