// Éclairage « cinéma » du musée, de jour comme de nuit, sans lumière temps réel en plus :
// rayons de soleil ou de lune (volumes additifs) par les fenêtres et le dôme, motifs des croisées
// projetés au sol, halos autour des sources, lampadaires de laiton près des œuvres avec leur
// flaque de lumière, et poussières en suspension dans les rayons. Tout est instancié ou fusionné :
// une dizaine d'appels de dessin pour tout le musée, matériaux créés une fois (aucune recompilation).
import * as THREE from 'three';
import { animationsReduites } from '../visite-guidee/preference.js';
import { MeshBasicNodeMaterial } from 'three/webgpu';
import {
  abs, attribute, cameraProjectionMatrix, positionWorld, step, cameraViewMatrix, dot, float, normalView, positionGeometry,
  positionView, positionViewDirection, pow, sin, smoothstep, uniform, uv, varying, vec3, vec4,
} from 'three/tsl';

const lisse = (x) => x * x * (3 - 2 * x);
const borne = (x) => Math.min(1, Math.max(0, Number(x) || 0));
const mel = (a, b, k) => a + (b - a) * k;
const melListe = (a, b, k) => a.map((v, i) => mel(v, b[i], k));

/**
 * Réglages de lumière pour une valeur de nuit (0 jour, 1 nuit). Fonction pure, testée.
 * Facteurs appliqués aux lumières existantes (monde.js) et aux effets de ce module.
 */
export const LUMIERE_JOUR = {
  ambiante: 0.45, ciel: [1, 1, 1], environnement: 0.16,
  soleil: { couleur: [1, 0.78, 0.52], intensite: 1.6 },
  lustres: { couleur: [1, 0.86, 0.7], intensite: 0.3 },
  projecteurs: { teinte: 0, intensite: 1 },
  plafonniers: 0.85, dalles: 1, vue: [1, 1, 1],
  rayons: { couleur: [1, 0.74, 0.45], intensite: 0.22 },
  halos: 0.3, lampes: 0.3,
  brouillard: { couleur: [0.3, 0.25, 0.19], densite: 0.006 },
  bloom: 0.12,
};
export const LUMIERE_NUIT = {
  ambiante: 0.24, ciel: [0.17, 0.2, 0.31], environnement: 0.16,
  soleil: { couleur: [0.5, 0.64, 1], intensite: 0.13 },
  lustres: { couleur: [1, 0.62, 0.32], intensite: 0.52 },
  projecteurs: { teinte: 0.38, intensite: 0.65 },
  plafonniers: 0.45, dalles: 0.3, vue: [0.07, 0.09, 0.18],
  rayons: { couleur: [0.5, 0.64, 1], intensite: 0.13 },
  halos: 0.45, lampes: 0.55,
  brouillard: { couleur: [0.03, 0.04, 0.065], densite: 0.02 },
  bloom: 0.25,
};
export const AMBRE = [1, 0.62, 0.3];

export function eclairageDe(nuit) {
  const k = lisse(borne(nuit));
  const J = LUMIERE_JOUR;
  const N = LUMIERE_NUIT;
  return {
    ambiante: mel(J.ambiante, N.ambiante, k),
    ciel: melListe(J.ciel, N.ciel, k),
    environnement: mel(J.environnement, N.environnement, k),
    soleil: { couleur: melListe(J.soleil.couleur, N.soleil.couleur, k), intensite: mel(J.soleil.intensite, N.soleil.intensite, k) },
    lustres: { couleur: melListe(J.lustres.couleur, N.lustres.couleur, k), intensite: mel(J.lustres.intensite, N.lustres.intensite, k) },
    projecteurs: { teinte: mel(J.projecteurs.teinte, N.projecteurs.teinte, k), intensite: mel(J.projecteurs.intensite, N.projecteurs.intensite, k) },
    plafonniers: mel(J.plafonniers, N.plafonniers, k),
    dalles: mel(J.dalles, N.dalles, k),
    vue: melListe(J.vue, N.vue, k),
    rayons: { couleur: melListe(J.rayons.couleur, N.rayons.couleur, k), intensite: mel(J.rayons.intensite, N.rayons.intensite, k) },
    halos: mel(J.halos, N.halos, k),
    lampes: mel(J.lampes, N.lampes, k),
    brouillard: { couleur: melListe(J.brouillard.couleur, N.brouillard.couleur, k), densite: mel(J.brouillard.densite, N.brouillard.densite, k) },
    bloom: mel(J.bloom, N.bloom, k),
  };
}

/** Direction (normée) de la lumière du soleil et de la lune : basse, de l'ouest-sud-ouest. */
export const DIRECTION_SOLEIL = new THREE.Vector3(34, -21, -12).normalize();
/** Rayon du dôme : presque vertical, il tombe au centre de la croisée. */
const DIRECTION_DOME = new THREE.Vector3(0.28, -1, -0.12).normalize();

// --- Textures dessinées une fois ---------------------------------------------------------------

function toile(taille, dessiner) {
  const c = document.createElement('canvas');
  c.width = c.height = taille;
  dessiner(c.getContext('2d'), taille);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.NoColorSpace;
  return t;
}

/** Croisée : deux colonnes, trois rangées de carreaux, bords adoucis. */
const textureCroisee = () => toile(256, (c, n) => {
  c.fillStyle = '#000';
  c.fillRect(0, 0, n, n);
  c.filter = 'blur(18px)'; // lumière diffuse : la croisée se devine, sans contour
  c.fillStyle = '#fff';
  const m = 34;
  for (let i = 0; i < 2; i++) {
    for (let j = 0; j < 3; j++) {
      c.fillRect(m + (i * (n - m)) / 2, m + (j * (n - m)) / 3, (n - m) / 2 - m, (n - m) / 3 - m);
    }
  }
});

/** Flaque de lumière : disque très doux, un peu plus dense au centre. */
const textureFlaque = () => toile(128, (c, n) => {
  const g = c.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.35, 'rgba(255,255,255,0.55)');
  g.addColorStop(0.7, 'rgba(255,255,255,0.15)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = g;
  c.fillRect(0, 0, n, n);
});

// --- Géométries --------------------------------------------------------------------------------

/**
 * Prisme d'un rayon : les quatre faces latérales, de la fenêtre (k = 0) jusqu'au bout (k = 1).
 * `coins` : sommets de l'ouverture dans l'ordre du contour.
 */
function prisme(coins, d, longueur, { positions, ks, forces, us }, force = 1) {
  const centre = coins.reduce((s, c) => s.add(c), new THREE.Vector3()).divideScalar(coins.length).addScaledVector(d, longueur / 2);
  const n = new THREE.Vector3();
  const e1 = new THREE.Vector3();
  const e2 = new THREE.Vector3();
  for (let i = 0; i < coins.length; i++) {
    let a = coins[i];
    let b = coins[(i + 1) % coins.length];
    // Sens des sommets choisi pour que la face regarde vers l'extérieur du prisme.
    n.crossVectors(e1.subVectors(b, a), e2.copy(d));
    if (n.dot(e1.subVectors(a, centre)) < 0) [a, b] = [b, a];
    const a2 = a.clone().addScaledVector(d, longueur);
    const b2 = b.clone().addScaledVector(d, longueur);
    // u : 0 et 1 sur les deux arêtes de la face, pour les fondre.
    for (const [p, k, u] of [[a, 0, 0], [b, 0, 1], [b2, 1, 1], [a, 0, 0], [b2, 1, 1], [a2, 1, 0]]) {
      positions.push(p.x, p.y, p.z);
      us.push(u);
      ks.push(k);
      forces.push(force);
    }
  }
}

/** Lampadaire de laiton : pied, fût, bras, abat-jour ; l'ampoule et le dessous à part (émissifs). */
function geometriesLampe() {
  const laiton = [];
  const ajouter = (g, x, y, z, rx = 0, rz = 0) => {
    g.rotateX(rx);
    g.rotateZ(rz);
    g.translate(x, y, z);
    laiton.push(g.toNonIndexed());
  };
  const V = (x, y) => new THREE.Vector2(x, y);
  // Pied mouluré (plateau, tore, doucine, bague) et fût à trois bagues, d'un seul profil tourné.
  ajouter(new THREE.LatheGeometry([
    V(0, 0), V(0.15, 0), V(0.15, 0.012), V(0.14, 0.02), V(0.142, 0.03), V(0.12, 0.04), V(0.085, 0.06),
    V(0.05, 0.085), V(0.03, 0.11), V(0.034, 0.125), V(0.02, 0.14), V(0.014, 0.16),
    V(0.013, 0.55), V(0.022, 0.565), V(0.022, 0.585), V(0.013, 0.6),
    V(0.012, 1.0), V(0.02, 1.015), V(0.02, 1.035), V(0.012, 1.05),
    V(0.011, 1.47), V(0.018, 1.49), V(0.026, 1.52), V(0.02, 1.55), V(0.008, 1.57), V(0, 1.58),
  ], 14), 0, 0, 0);
  // Bras en col de cygne, volute de soutien et rotule de l'abat-jour.
  const courbe = (pts, r, n = 16) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y]) => new THREE.Vector3(x, y, 0))), n, r, 6, false);
  ajouter(courbe([[0.0, 1.535], [0.12, 1.56], [0.25, 1.57], [0.33, 1.56], [0.36, 1.545]], 0.009), 0, 0, 0);
  const volute = [];
  for (let i = 0; i <= 14; i++) {
    const t = i / 14;
    const a = Math.PI + t * 2.4 * Math.PI;
    const r = 0.05 * (1 - 0.7 * t);
    volute.push([0.1 + r * Math.cos(a) * 0.9, 1.49 + r * Math.sin(a)]);
  }
  ajouter(courbe([[0.012, 1.42], [0.03, 1.47], ...volute], 0.006, 22), 0, 0, 0);
  ajouter(new THREE.SphereGeometry(0.018, 8, 6), 0.36, 1.545, 0);
  // Abat-jour : calotte évasée, jonc au bord.
  ajouter(new THREE.LatheGeometry([V(0.12, 0), V(0.118, 0.015), V(0.1, 0.06), V(0.07, 0.11), V(0.045, 0.14), V(0.03, 0.15)], 20), 0.36, 1.395, 0);
  ajouter(new THREE.TorusGeometry(0.12, 0.006, 4, 20), 0.36, 1.395, 0, Math.PI / 2);
  ajouter(new THREE.TorusGeometry(0.032, 0.006, 4, 12), 0.36, 1.545, 0, Math.PI / 2);
  const lumiere = [new THREE.CircleGeometry(0.115, 20).rotateX(Math.PI / 2).translate(0.36, 1.395, 0).toNonIndexed(),
    new THREE.SphereGeometry(0.04, 10, 6).translate(0.36, 1.43, 0).toNonIndexed()];
  const fusion = (liste) => {
    const g = new THREE.BufferGeometry();
    const n = liste.reduce((s, x) => s + x.attributes.position.count, 0);
    for (const nom of ['position', 'normal']) {
      const t = new Float32Array(n * 3);
      let o = 0;
      for (const x of liste) {
        t.set(x.attributes[nom].array, o);
        o += x.attributes[nom].array.length;
      }
      g.setAttribute(nom, new THREE.BufferAttribute(t, 3));
    }
    return g;
  };
  return { laiton: fusion(laiton), lumiere: fusion(lumiere) };
}

// --- Billboards instanciés (halos, poussières) -------------------------------------------------

function creerBillboards(capacite, { temps = null, intensite, couleur = null, poussiere = false }) {
  const plan = new THREE.PlaneGeometry(1, 1);
  const g = new THREE.InstancedBufferGeometry();
  g.index = plan.index;
  g.setAttribute('position', plan.attributes.position);
  g.setAttribute('uv', plan.attributes.uv);
  const centres = new THREE.InstancedBufferAttribute(new Float32Array(capacite * 4), 4);
  const teintes = new THREE.InstancedBufferAttribute(new Float32Array(capacite * 4), 4);
  g.setAttribute('centre', centres);
  g.setAttribute('teinte', teintes);
  g.instanceCount = 0;

  const m = new MeshBasicNodeMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
  const centre = attribute('centre', 'vec4');
  const teinte = attribute('teinte', 'vec4');
  let p = centre.xyz;
  if (temps) {
    // Dérive lente, propre à chaque grain (phase dans teinte.w).
    const ph = teinte.w.mul(6.2831);
    p = p.add(vec3(sin(temps.mul(0.21).add(ph)), sin(temps.mul(0.13).add(ph.mul(2.3))).mul(0.7), sin(temps.mul(0.17).add(ph.mul(1.7)))).mul(0.16));
  }
  const vue = cameraViewMatrix.mul(vec4(p, 1));
  // Le quadrilatère fait face à la caméra ; il avance de la moitié de sa taille pour ne pas se
  // couper contre le plafond ou le mur qui porte la source.
  m.vertexNode = cameraProjectionMatrix.mul(vec4(vue.xy.add(positionGeometry.xy.mul(centre.w)), vue.z.add(centre.w.mul(poussiere ? 0 : 0.5)), 1));
  const r = uv().sub(0.5).length().mul(2);
  if (poussiere) {
    const distance = varying(vue.z.negate());
    const proche = smoothstep(0.4, 1.2, distance).mul(smoothstep(11, 4, distance));
    m.colorNode = couleur.mul(intensite).mul(teinte.rgb);
    m.opacityNode = smoothstep(1, 0.15, r).mul(proche);
  } else {
    const a = smoothstep(1, 0, r);
    m.colorNode = teinte.rgb.mul(intensite);
    m.opacityNode = a.mul(a).mul(a).add(smoothstep(0.25, 0, r).mul(0.6));
  }
  const maille = new THREE.Mesh(g, m);
  maille.frustumCulled = false;
  maille.renderOrder = 3;
  let n = 0;
  return {
    maille,
    ajouter(x, y, z, taille, rgb, w = Math.random()) {
      if (n >= capacite) return;
      centres.setXYZW(n, x, y, z, taille);
      teintes.setXYZW(n, rgb[0], rgb[1], rgb[2], w);
      n++;
      g.instanceCount = n;
      centres.needsUpdate = teintes.needsUpdate = true;
    },
    nombre: () => n,
  };
}

/**
 * @param {THREE.Scene} scene
 * @param {{ reduit?: () => boolean }} [options]
 */
export function creerEclairage(scene, { reduit = animationsReduites } = {}) {
  const groupe = new THREE.Group();
  groupe.name = 'eclairage_cinema';
  scene.add(groupe);

  const temps = uniform(0);
  const couleurRayons = uniform(new THREE.Color(...LUMIERE_JOUR.rayons.couleur));
  const forceRayons = uniform(LUMIERE_JOUR.rayons.intensite);
  const forceHalos = uniform(LUMIERE_JOUR.halos);
  const boitesCachees = Array.from({ length: 4 }, () => ({ min: uniform(new THREE.Vector3(1e5, 1e5, 1e5)), max: uniform(new THREE.Vector3(-1e5, -1e5, -1e5)) }));
  const cachees = []; // mêmes boîtes, côté processeur (poussières)
  const sousTerrasse = (p) => cachees.some((b) => p.x > b.min.x && p.x < b.max.x && p.z > b.min.z && p.z < b.max.z && p.y < b.max.y);

  // Rayons : faces latérales des prismes, effacées quand on les voit par la tranche (bords doux),
  // vers leur extrémité et tout près de la caméra.
  const matRayons = new MeshBasicNodeMaterial({
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
  });
  const k = attribute('k', 'float');
  const face = pow(abs(dot(normalView, positionViewDirection)), float(2.2));
  const fondu = pow(float(1).sub(k), float(1.7)).mul(smoothstep(0, 0.06, k)).mul(attribute('force', 'float'));
  // Pas d'arête nette là où le prisme traverse le sol.
  const sol = smoothstep(0, 2.6, positionWorld.y);
  // Arêtes fondues : un faisceau n'a pas de contour.
  const u = attribute('u', 'float');
  const bords = pow(u.mul(float(1).sub(u)).mul(4), float(1.6));
  // Volumes interdits (dessous des terrasses du hall) : boîtes vides tant que le hall n'est pas chargé.
  let libreSous = float(1);
  for (const b of boitesCachees) {
    // Coupure complète sous la terrasse, en dégradé de 1,2 m autour.
    const dans = smoothstep(b.min.x.sub(1.2), b.min.x, positionWorld.x).mul(float(1).sub(smoothstep(b.max.x, b.max.x.add(1.2), positionWorld.x)))
      .mul(smoothstep(b.min.z.sub(1.2), b.min.z, positionWorld.z)).mul(float(1).sub(smoothstep(b.max.z, b.max.z.add(1.2), positionWorld.z)))
      .mul(step(positionWorld.y, b.max.y));
    libreSous = libreSous.mul(float(1).sub(dans));
  }
  // Le faisceau s'efface bien avant qu'on y entre.
  const proche = smoothstep(2, 11, positionView.z.negate());
  matRayons.colorNode = couleurRayons;
  matRayons.opacityNode = face.mul(bords).mul(fondu).mul(proche).mul(sol).mul(libreSous).mul(forceRayons);
  const rayons = new THREE.Mesh(new THREE.BufferGeometry(), matRayons);
  rayons.frustumCulled = false;
  rayons.renderOrder = 2;
  const sommetsRayons = { positions: [], ks: [], forces: [], us: [] };

  // Motifs des croisées au sol (fenêtres que le vrai soleil n'atteint pas).
  const matMotifs = new THREE.MeshBasicMaterial({
    map: textureCroisee(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
    polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
  });
  const motifs = new THREE.Mesh(new THREE.BufferGeometry(), matMotifs);
  motifs.frustumCulled = false;
  const sommetsMotifs = { positions: [], uvs: [] };

  // Lampadaires de laiton, lumière de leur abat-jour et flaque au sol.
  const CAP_LAMPES = 96;
  const geo = geometriesLampe();
  const laiton = new THREE.InstancedMesh(geo.laiton, new THREE.MeshStandardMaterial({ color: 0xb48a46, metalness: 1, roughness: 0.3 }), CAP_LAMPES);
  const ampoules = new THREE.InstancedMesh(geo.lumiere, new THREE.MeshBasicMaterial({ color: 0xffc070, fog: false }), CAP_LAMPES);
  const flaques = new THREE.InstancedMesh(
    new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2),
    new THREE.MeshBasicMaterial({
      map: textureFlaque(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false,
      polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3,
    }),
    CAP_LAMPES,
  );
  for (const m of [laiton, ampoules, flaques]) {
    m.count = 0;
    m.frustumCulled = false;
    m.castShadow = false;
    m.receiveShadow = false;
  }
  laiton.name = 'lampadaires_laiton';
  let lampes = 0;
  let nFlaques = 0;
  let refus = 0;
  let oeuvresVues = 0;

  const halos = creerBillboards(400, { intensite: forceHalos });
  const poussieres = creerBillboards(2600, { temps, intensite: forceRayons.mul(9), couleur: couleurRayons, poussiere: true });
  groupe.add(rayons, motifs, laiton, ampoules, flaques, halos.maille, poussieres.maille);
  // Diagnostic : ?eclairage=rayons,halos,... masque des effets (mesures de performance).
  const masques = (typeof location !== 'undefined' && new URLSearchParams(location.search).get('masquer')) || '';
  for (const [nom, o] of Object.entries({ rayons, motifs, laiton, ampoules, flaques, halos: halos.maille, poussieres: poussieres.maille })) {
    if (masques.includes(nom) || masques === 'tout') o.visible = false;
  }

  // Matériaux de la scène modulés par la nuit : panorama, dalles lumineuses, vues des fenêtres.
  const modules = { ciel: [], dalles: [], vue: [] };
  const retenir = (liste, m) => {
    if (!m || m.userData.eclairageBase) return;
    m.userData.eclairageBase = {
      couleur: m.color?.clone(),
      emissive: m.emissive?.clone(),
      emissiveIntensity: m.emissiveIntensity,
    };
    liste.push(m);
  };

  function reconstruireRayons() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(sommetsRayons.positions, 3));
    g.setAttribute('k', new THREE.Float32BufferAttribute(sommetsRayons.ks, 1));
    g.setAttribute('u', new THREE.Float32BufferAttribute(sommetsRayons.us, 1));
    g.setAttribute('force', new THREE.Float32BufferAttribute(sommetsRayons.forces, 1));
    g.computeVertexNormals();
    rayons.geometry.dispose();
    rayons.geometry = g;
    const h = new THREE.BufferGeometry();
    h.setAttribute('position', new THREE.Float32BufferAttribute(sommetsMotifs.positions, 3));
    h.setAttribute('uv', new THREE.Float32BufferAttribute(sommetsMotifs.uvs, 2));
    motifs.geometry.dispose();
    motifs.geometry = h;
  }

  /** Grains de poussière répartis dans un rayon. */
  function semer(coins, d, longueur, nombre) {
    const p = new THREE.Vector3();
    for (let i = 0; i < nombre; i++) {
      const u = Math.random();
      const v = Math.random();
      p.copy(coins[0]).lerp(coins[1], u).lerp(coins[3].clone().lerp(coins[2], u), v);
      p.addScaledVector(d, longueur * (0.04 + Math.random() * 0.7));
      if (p.y < 0.15 || sousTerrasse(p)) continue;
      const b = 0.6 + Math.random() * 0.4;
      poussieres.ajouter(p.x, p.y, p.z, 0.014 + Math.random() * 0.016, [b, b, b]);
    }
  }

  /**
   * Rayon par une ouverture rectangulaire. `vraiSoleil` : la lumière du soleil (ombres figées)
   * passe déjà par là et dessine la croisée au sol ; sinon on projette le motif.
   */
  function ajouterRayon(coins, d, { motif = false, grains = 60, dansPiece = () => true } = {}) {
    const haut = Math.max(...coins.map((c) => c.y));
    let longueur = Math.min(40, haut / Math.max(0.2, -d.y)); // jusqu'au sol pour le coin le plus haut
    // Le rayon s'arrête (en s'effaçant) avant de sortir de la pièce par un mur.
    // (La vitre est dans l'épaisseur du mur : un coin ne compte qu'une fois entré dans la pièce.)
    const p = new THREE.Vector3();
    const entres = coins.map(() => false);
    for (let t = 0.1; t < longueur; t += 0.2) {
      let sorti = false;
      coins.forEach((c, i) => {
        const dans = dansPiece(p.copy(c).addScaledVector(d, t));
        if (dans) entres[i] = true;
        else if (entres[i] || t > 1.2) sorti = true;
      });
      if (sorti) {
        longueur = t;
        break;
      }
    }
    if (longueur < 0.5) return;
    // Pas de volume dans les salles (appel avec `motif`) : trop petites, le faisceau coupait les murs
    // en lignes nettes. Elles gardent la tache douce au sol et la poussière.
    if (!motif) prisme(coins, d, longueur, sommetsRayons);
    if (motif) {
      // coins : bas-gauche, haut-gauche, haut-droite, bas-droite (vus de l'intérieur)
      const uvs = [[0, 0], [0, 1], [1, 1], [1, 0]];
      const sol = coins.map((c) => c.clone().addScaledVector(d, (c.y - 0.012) / -d.y));
      if (sol.some((c) => !dansPiece(c.clone().setY(1)))) motif = false;
    }
    if (motif) {
      const uvs = [[0, 0], [0, 1], [1, 1], [1, 0]];
      const sol = coins.map((c) => c.clone().addScaledVector(d, (c.y - 0.012) / -d.y));
      for (const i of [0, 1, 2, 0, 2, 3]) {
        sommetsMotifs.positions.push(sol[i].x, sol[i].y, sol[i].z);
        sommetsMotifs.uvs.push(...uvs[i]);
      }
    }
    semer(coins, d, longueur, grains);
  }

  /** Ouverture d'une vitre : rectangle de sa boîte, vu depuis `interieur` (point dans la pièce). */
  function ouverture(maille, interieur) {
    const b = new THREE.Box3().setFromObject(maille);
    const t = b.getSize(new THREE.Vector3());
    const c = b.getCenter(new THREE.Vector3());
    const r = 0.04;
    const minceX = t.x < t.z;
    const n = minceX ? new THREE.Vector3(Math.sign(interieur.x - c.x), 0, 0) : new THREE.Vector3(0, 0, Math.sign(interieur.z - c.z));
    const l = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), n); // vers la droite vu de l'intérieur
    const demi = (minceX ? t.z : t.x) / 2 - r;
    const bas = b.min.y + r;
    const hautY = b.max.y - r;
    const p = (s, y) => c.clone().setY(y).addScaledVector(l, s * demi);
    return { coins: [p(-1, bas), p(-1, hautY), p(1, hautY), p(1, bas)], normale: n };
  }

  function ajouterLampe(x, z, angle, cible) {
    if (lampes >= CAP_LAMPES) return;
    const m = new THREE.Matrix4().compose(
      new THREE.Vector3(x, 0, z),
      new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(0, 1, 0), angle),
      new THREE.Vector3(1, 1, 1),
    );
    laiton.setMatrixAt(lampes, m);
    ampoules.setMatrixAt(lampes, m);
    lampes++;
    laiton.count = ampoules.count = lampes;
    laiton.instanceMatrix.needsUpdate = ampoules.instanceMatrix.needsUpdate = true;
    // Abat-jour : petit halo ambré sous la lampe.
    const bout = new THREE.Vector3(0.36, 1.4, 0).applyMatrix4(m);
    halos.ajouter(bout.x, bout.y, bout.z, 0.55, AMBRE.map((v) => v * 1.6));
    if (cible) ajouterFlaque(cible.x, cible.z, cible.r);
  }

  function ajouterFlaque(x, z, rayon) {
    if (nFlaques >= CAP_LAMPES) return;
    const s = rayon * 2;
    flaques.setMatrixAt(nFlaques++, new THREE.Matrix4().compose(new THREE.Vector3(x, 0.008, z), new THREE.Quaternion(), new THREE.Vector3(s, 1, s)));
    flaques.count = nFlaques;
    flaques.instanceMatrix.needsUpdate = true;
  }

  /**
   * Lampadaire à côté d'un objet (boîte monde) : du côté du mur le plus proche, à l'écart des
   * obstacles. `dedans(x, z)` dit si un point est libre et dans la pièce.
   */
  function lampePres(boite, centrePiece, dedans) {
    const c = boite.getCenter(new THREE.Vector3());
    const t = boite.getSize(new THREE.Vector3());
    const rayon = Math.min(1.6, Math.max(t.x, t.z) * 0.5 + 0.55);
    const candidats = [];
    for (const sx of [-1, 1]) {
      for (const sz of [-1, 1]) {
        const x = c.x + sx * (t.x / 2 + 0.35);
        const z = c.z + sz * (t.z / 2 + 0.35);
        // Le plus loin possible du centre de la pièce : hors du passage.
        candidats.push({ x, z, score: Math.hypot(x - centrePiece.x, z - centrePiece.z) });
      }
    }
    candidats.sort((a, b) => b.score - a.score);
    const choix = candidats.find((p) => dedans(p.x, p.z));
    refus += choix ? 0 : 1;
    ajouterFlaque(c.x, c.z, rayon);
    if (!choix) return;
    // Le bras se tourne vers l'objet.
    const angle = Math.atan2(-(c.z - choix.z), c.x - choix.x);
    ajouterLampe(choix.x, choix.z, angle, null);
  }

  return {
    groupe,
    /**
     * Hall modélisé, avant sa fusion par matériau : fenêtres, dôme, lampadaires et vitrines.
     * @param {THREE.Object3D} racine
     * @param {(x: number, z: number) => boolean} dedans point libre de la nef
     * @param {(o: THREE.Object3D) => boolean} estCiel maillage du panorama extérieur
     */
    ajouterHall(racine, dedans, estCiel) {
      racine.updateMatrixWorld(true);
      const centre = new THREE.Vector3(0, 6, 0);
      const vitres = [];
      const objets = [];
      racine.traverse((o) => {
        if (!o.isMesh) return;
        if (/^Fenetre_[eo]_\d+_verre/i.test(o.name)) vitres.push(o);
        else if (/globe/i.test(o.name)) {
          const p = o.getWorldPosition(new THREE.Vector3());
          halos.ajouter(p.x, p.y, p.z, /haut/i.test(o.name) ? 0.7 : 0.5, [1.6, 1.15, 0.7]);
        } else if (/^(Vitrine_[a-z]+_meuble|Socle_[a-z]+_socle)$/i.test(o.name)) objets.push(o);
        if (estCiel(o)) {
          for (const m of [o.material].flat()) retenir(modules.ciel, m);
        }
      });
      // Terrasses (sol_terrasse_*, dalle à 4,5 m) : rien ne passe dessous.
      racine.traverse((o) => {
        if (!o.isMesh || !/^sol_terrasse/i.test(o.name) || cachees.length >= boitesCachees.length) return;
        const b = new THREE.Box3().setFromObject(o);
        b.min.y = -1;
        b.max.y += 0.02;
        boitesCachees[cachees.length].min.value.copy(b.min);
        boitesCachees[cachees.length].max.value.copy(b.max);
        cachees.push(b);
      });
      // Mêmes boîtes pour l'occlusion de la chaîne d'images (rendu.js), prolongées dans l'épaisseur
      // des murs de la nef pour que le fond, contre le mur, soit le plus sombre.
      const prolonger = (b, e) => {
        const z = b.clone();
        if (z.min.x <= -9.9) z.min.x -= e;
        if (z.max.x >= 9.9) z.max.x += e;
        if (z.min.z <= -26.9) z.min.z -= e;
        if (z.max.z >= 26.9) z.max.z += e;
        z.max.y -= 0.02;
        return z;
      };
      scene.userData.zonesSombres = cachees.map((b) => Object.assign(prolonger(b, 4), { coupe: prolonger(b, 0.5) }));
      const dansNef = (p) => Math.abs(p.x) < 9.95 && Math.abs(p.z) < 26.95 && !sousTerrasse(p);
      for (const v of vitres) {
        const { coins, normale } = ouverture(v, centre);
        if (normale.dot(DIRECTION_SOLEIL) <= 0.2) continue;
        // Bas de la fenêtre relevé : seuls passent les rayons qui franchissent le bord de la
        // terrasse et sa balustrade (4,5 + 1,1 m), sinon ils s'arrêtent sur la dalle.
        const terrasse = cachees.find((b) => coins[0].x >= b.min.x - 0.6 && coins[0].x <= b.max.x + 0.6 && coins[0].z > b.min.z && coins[0].z < b.max.z);
        if (terrasse) {
          const bord = normale.x > 0 ? terrasse.max.x : terrasse.min.x;
          const t = Math.abs(bord - coins[0].x) / Math.max(0.05, Math.abs(DIRECTION_SOLEIL.x));
          const bas = terrasse.max.y + 1.1 - DIRECTION_SOLEIL.y * t;
          if (bas > coins[1].y - 0.3) continue;
          for (const i of [0, 3]) coins[i].y = Math.max(coins[i].y, bas);
        }
        ajouterRayon(coins, DIRECTION_SOLEIL, { grains: 70, dansPiece: dansNef });
      }
      // Dôme : colonne octogonale sous l'oculus.
      const dome = [];
      for (let i = 0; i < 8; i++) {
        const a = (i / 8) * Math.PI * 2;
        dome.push(new THREE.Vector3(Math.cos(a) * 3.2, 24, Math.sin(a) * 3.2));
      }
      prisme(dome, DIRECTION_DOME, 26, sommetsRayons, 0.4);
      semer([dome[0], dome[2], dome[4], dome[6]], DIRECTION_DOME, 26, 260);
      for (const o of objets) lampePres(new THREE.Box3().setFromObject(o), new THREE.Vector3(0, 0, o.getWorldPosition(new THREE.Vector3()).z), dedans);
      reconstruireRayons();
    },
    /** Lustres du hall : halos aux positions des lumières. */
    ajouterHalo(position, taille, rgb) {
      halos.ajouter(position.x, position.y, position.z, taille, rgb);
    },
    /**
     * Une salle chargée : rayons par ses fenêtres, lampadaires près des œuvres, halos des sources.
     * @param {object} o
     * @param {THREE.Group} o.groupe salle placée dans le musée
     * @param {{ objet: THREE.Object3D }[]} o.oeuvres
     * @param {{ position: THREE.Vector3 }[]} o.lumieres sources de la salle (repère du monde)
     * @param {(x: number, z: number) => boolean} o.dedans point libre de la salle
     */
    ajouterSalle({ groupe: salle, oeuvres, lumieres, dedans }) {
      salle.updateMatrixWorld(true);
      const centre = salle.getWorldPosition(new THREE.Vector3()).setY(2);
      const inverse = salle.matrixWorld.clone().invert();
      const vitres = [];
      const local = new THREE.Vector3();
      salle.traverse((o) => {
        if (!o.isMesh) return;
        if (/^Fenetre\d*_vitre/i.test(o.name)) vitres.push(o);
        const mats = [o.material].flat();
        if (/^Dalle_\d+(_\d+)?$/i.test(o.name) || /^Dalle_\d+$/i.test(o.parent?.name ?? '')) for (const m of mats) retenir(modules.dalles, m);
        else if (mats.some((m) => m.emissive && m.emissiveIntensity > 0 && m.emissive.getHex() !== 0)) {
          // Décor émissif derrière le mur du fond : la vue extérieure.
          new THREE.Box3().setFromObject(o).getCenter(local).applyMatrix4(inverse);
          if (local.z < -10.15) for (const m of mats) retenir(modules.vue, m);
        }
        if (/ampoule|Lustre\d*_coeur|globe/i.test(o.name)) {
          const p = o.getWorldPosition(new THREE.Vector3());
          halos.ajouter(p.x, p.y, p.z, 0.6, [1.6, 1.1, 0.65]);
        }
      });
      const loc = new THREE.Vector3();
      const dansPiece = (p) => {
        loc.copy(p).applyMatrix4(inverse);
        return Math.abs(loc.x) < 7.35 && Math.abs(loc.z) < 9.95 && loc.y < 5.95;
      };
      for (const v of vitres) {
        const { coins, normale } = ouverture(v, centre);
        if (normale.dot(DIRECTION_SOLEIL) > 0.25) ajouterRayon(coins, DIRECTION_SOLEIL, { motif: true, grains: 90, dansPiece });
        else {
          // Le soleil n'entre pas de ce côté : rayon rasant inventé, motif de la croisée au sol,
          // légèrement tourné vers le milieu de la salle.
          const milieu = coins[0].clone().lerp(coins[2], 0.5);
          const lateral = new THREE.Vector3().crossVectors(new THREE.Vector3(0, 1, 0), normale);
          lateral.multiplyScalar(0.22 * Math.sign(lateral.dot(new THREE.Vector3().subVectors(centre, milieu)) || 1));
          const d = normale.clone().add(lateral).add(new THREE.Vector3(0, -0.55, 0)).normalize();
          ajouterRayon(coins, d, { motif: true, grains: 90, dansPiece });
        }
      }
      for (const l of lumieres) {
        if (l.position.y > 3) halos.ajouter(l.position.x, l.position.y - 0.08, l.position.z, 0.45, [1.3, 1.15, 0.95]);
      }
      oeuvresVues += oeuvres.length;
      for (const { objet } of oeuvres) lampePres(new THREE.Box3().setFromObject(objet), centre, dedans);
      reconstruireRayons();
    },
    /** Applique les réglages de la nuit (eclairageDe) aux effets et aux matériaux modulés. */
    appliquer(r) {
      couleurRayons.value.setRGB(...r.rayons.couleur);
      forceRayons.value = r.rayons.intensite;
      matMotifs.color.setRGB(...r.rayons.couleur).multiplyScalar(r.rayons.intensite * 2.2);
      forceHalos.value = r.halos;
      ampoules.material.color.setRGB(AMBRE[0] * 4, AMBRE[1] * 4, AMBRE[2] * 4).multiplyScalar(0.25 + 0.75 * r.lampes);
      flaques.material.color.setRGB(...AMBRE).multiplyScalar(0.9 * r.lampes);
      for (const m of modules.ciel) {
        const b = m.userData.eclairageBase;
        if (b.couleur) m.color.copy(b.couleur).multiply(new THREE.Color(...r.ciel));
        if (b.emissive) m.emissive.copy(b.emissive).multiply(new THREE.Color(...r.ciel));
      }
      for (const m of modules.dalles) m.emissiveIntensity = m.userData.eclairageBase.emissiveIntensity * r.dalles;
      for (const m of modules.vue) {
        const b = m.userData.eclairageBase;
        m.emissive.copy(b.emissive).multiply(new THREE.Color(...r.vue));
      }
    },
    /** Qualité basse : sans poussières ni halos (les rayons et les lampes restent). */
    alleger(oui) {
      const masques = (typeof location !== 'undefined' && new URLSearchParams(location.search).get('masquer')) || '';
      poussieres.maille.visible = !oui && !masques.includes('poussieres') && masques !== 'tout';
      halos.maille.visible = !oui && !masques.includes('halos') && masques !== 'tout';
    },
    animer(secondes) {
      if (!reduit()) temps.value = secondes % 1000;
    },
    diagnostic: () => ({ zones: (scene.userData.zonesSombres ?? []).map((b) => [b.min.toArray().map(Math.round), b.max.toArray().map(Math.round)]), lampes, refus, oeuvresVues, flaques: nFlaques, halos: halos.nombre(), poussieres: poussieres.nombre(), rayons: sommetsRayons.ks.length / 6 }),
  };
}
