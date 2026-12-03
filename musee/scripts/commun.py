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
from mathutils import Matrix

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
