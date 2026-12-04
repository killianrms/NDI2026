// Hubert en 3D : chouette d'Athéna sculptée dans le marbre, qui a pris vie (même famille que la statue
// jouable, musee/scripts/personnage_statue.py). Géométrie procédurale : plumes sculptées en couches,
// disque facial, aigrettes, rémiges, serres, queue, couronne de lauriers dorée.
// Trois appels de dessin (corps fusionné, deux ailes), un seul matériau, aucune ombre, aucune lumière :
// marbre veiné calculé dans le shader, creux assombris dans les couleurs de sommets, léger émissif.
import * as THREE from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { abs, attribute, float, mix, mx_noise_float, positionLocal, sin, smoothstep, vec3, vertexColor } from 'three/tsl';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { deplacer } from './collisions.js';
import { amortir } from './amorti.js';
import { DISTANCE_SAUT, cibleSuivi, ecartAngle, lacetVers } from '../mascotte/vol.js';

const MARBRE = 0xefebe3;
const MARBRE_CLAIR = 0xf8f5ef;
const MARBRE_OMBRE = 0xb9b3a8;
const OR = 0xd9a94a;
const AMBRE = 0xffa53a;
const PUPILLE = 0x1a1208;

// Nature de chaque sommet (attribut « nature ») : x = doré, y = lueur des yeux.
const N_MARBRE = [0, 0];
const N_OR = [1, 0];
const N_OEIL = [0, 1];
const N_PUPILLE = [0, 0.15];

/**
 * Plumes sculptées en écailles qui se recouvrent : relief radial et creux assombri sous chaque rang.
 * Appliqué à une sphère unité avant transformation. `masque(n)` (0 à 1) limite les plumes à une zone.
 */
function plumer(geometrie, { rangs, colonnes, relief, masque = () => 1 }) {
  const p = geometrie.attributes.position;
  const ombre = new Float32Array(p.count);
  const v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const r = v.length() || 1;
    const n = v.clone().divideScalar(r);
    const t = Math.acos(THREE.MathUtils.clamp(n.y, -1, 1)) / Math.PI; // 0 en haut, 1 en bas
    const rang = t * rangs;
    const f = rang - Math.floor(rang);
    const decale = Math.floor(rang) % 2 ? 0.5 : 0;
    const u0 = ((Math.atan2(n.x, n.z) / (2 * Math.PI) + 1) * colonnes + decale) % 1;
    // Bord arrondi de la plume (pointe vers le bas) : au-delà, on passe sous la plume suivante.
    const bord = 0.55 + 0.45 * Math.sin(Math.PI * u0);
    const h = f < bord ? f / bord : 0;
    const m = masque(n);
    const d = relief * m * (0.25 + 0.75 * h * h);
    p.setXYZ(i, v.x + n.x * d, v.y + n.y * d, v.z + n.z * d);
    ombre[i] = m * (h < 0.25 ? 1 - h * 4 : 0);
  }
  geometrie.computeVertexNormals();
  return ombre;
}

/** Géométrie transformée, avec couleur (creux assombris) et nature, prête à fusionner. */
function piece(geometrie, couleur, nature, { position = [0, 0, 0], rotation = [0, 0, 0], echelle = [1, 1, 1], ombre = null, creux = 0.32 } = {}) {
  const m = new THREE.Matrix4().compose(
    new THREE.Vector3(...position),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(...rotation)),
    new THREE.Vector3(...echelle),
  );
  geometrie.applyMatrix4(m);
  const c = new THREE.Color(couleur);
  const n = geometrie.attributes.position.count;
  const couleurs = new Float32Array(n * 3);
  const natures = new Float32Array(n * 2);
  const pos = geometrie.attributes.position;
  for (let i = 0; i < n; i++) {
    // Occlusion simple : creux de plume et dessous du sujet un peu plus sombres.
    const bas = THREE.MathUtils.clamp((-pos.getY(i) - 0.05) * 2.2, 0, 0.18);
    const k = 1 - (ombre ? ombre[i] * creux : 0) - (nature === N_MARBRE ? bas : 0);
    couleurs.set([c.r * k, c.g * k, c.b * k], i * 3);
    natures.set(nature, i * 2);
  }
  geometrie.setAttribute('color', new THREE.BufferAttribute(couleurs, 3));
  geometrie.setAttribute('nature', new THREE.BufferAttribute(natures, 2));
  return geometrie;
}

const S = (w = 20, h = 14) => new THREE.SphereGeometry(1, w, h);
const fusion = (parties) => mergeGeometries(parties.map((g) => (g.index ? g.toNonIndexed() : g)));

function corpsGeometrie() {
  const parties = [];

  // Corps : plumes en couches, sauf la gorge cachée par la tête.
  const corps = S(72, 54);
  const ombreCorps = plumer(corps, { rangs: 13, colonnes: 15, relief: 0.07, masque: (n) => THREE.MathUtils.smoothstep(0.75 - n.y, 0, 0.35) });
  parties.push(piece(corps, MARBRE, N_MARBRE, { position: [0, -0.045, 0], echelle: [0.128, 0.158, 0.118], ombre: ombreCorps }));

  // Tête : plumes fines, plus lisses sur la face (le disque facial les recouvre).
  const tete = S(56, 40);
  const ombreTete = plumer(tete, { rangs: 11, colonnes: 18, relief: 0.035, masque: (n) => THREE.MathUtils.smoothstep(0.55 - n.z, 0, 0.4) });
  parties.push(piece(tete, MARBRE, N_MARBRE, { position: [0, 0.13, 0.005], echelle: [0.118, 0.1, 0.108], ombre: ombreTete, creux: 0.25 }));

  for (const s of [-1, 1]) {
    const x = s * 0.044;
    // Disque facial : coupelle claire cerclée d'une collerette sombre (le creux lit le volume).
    parties.push(
      piece(new THREE.TorusGeometry(0.052, 0.009, 8, 28), MARBRE_OMBRE, N_MARBRE, { position: [x, 0.138, 0.083], rotation: [0, s * 0.35, 0] }),
      piece(S(24, 16), MARBRE_CLAIR, N_MARBRE, { position: [x, 0.138, 0.084], rotation: [0, s * 0.35, 0], echelle: [0.052, 0.052, 0.022] }),
      // Œil : globe ambre légèrement lumineux, pupille sombre, paupière sculptée.
      piece(S(18, 12), AMBRE, N_OEIL, { position: [x, 0.142, 0.098], echelle: [0.024, 0.024, 0.016] }),
      piece(S(12, 8), PUPILLE, N_PUPILLE, { position: [x, 0.142, 0.111], echelle: [0.011, 0.011, 0.005] }),
      piece(new THREE.TorusGeometry(0.025, 0.0045, 6, 20, Math.PI), MARBRE, N_MARBRE, { position: [x, 0.143, 0.1], rotation: [0, s * 0.3, 0] }),
      // Sourcils sculptés en V au-dessus des yeux.
      piece(new THREE.CapsuleGeometry(0.0065, 0.05, 3, 8), MARBRE, N_MARBRE, { position: [s * 0.03, 0.178, 0.098], rotation: [0.2, 0, s * 1.05] }),
    );
    // Aigrettes : trois plumes effilées par côté, inclinées vers l'extérieur.
    for (let k = 0; k < 3; k++) {
      parties.push(piece(new THREE.ConeGeometry(1, 1, 8), MARBRE, N_MARBRE, {
        position: [s * (0.068 + k * 0.012), 0.215 + k * 0.006 - (k === 2 ? 0.012 : 0), -0.005 - k * 0.01],
        rotation: [-0.15, 0, -s * (0.32 + k * 0.12)],
        echelle: [0.014 - k * 0.002, 0.085 - k * 0.015, 0.006],
      }));
    }
    // Pattes emplumées et serres dorées.
    parties.push(piece(S(14, 10), MARBRE, N_MARBRE, { position: [s * 0.045, -0.18, 0.045], echelle: [0.03, 0.03, 0.032] }));
    for (const a of [-0.45, 0, 0.45]) {
      const dx = Math.sin(a) * 0.022;
      const dz = Math.cos(a) * 0.022;
      parties.push(
        piece(new THREE.CapsuleGeometry(0.0065, 0.022, 3, 8), OR, N_OR, { position: [s * 0.045 + dx, -0.2, 0.06 + dz], rotation: [Math.PI / 2, a, 0] }),
        piece(new THREE.ConeGeometry(0.0055, 0.022, 8), OR, N_OR, { position: [s * 0.045 + dx * 2, -0.207, 0.06 + dz * 2], rotation: [Math.PI / 2 + 0.7, a, 0] }),
      );
    }
  }

  // Bec crochu doré : arête puis pointe recourbée vers le bas.
  parties.push(
    piece(new THREE.ConeGeometry(0.014, 0.042, 12), OR, N_OR, { position: [0, 0.118, 0.115], rotation: [Math.PI - 0.55, 0, 0], echelle: [1, 1, 0.9] }),
    piece(new THREE.ConeGeometry(0.0085, 0.024, 10), OR, N_OR, { position: [0, 0.096, 0.122], rotation: [Math.PI + 0.25, 0, 0] }),
  );

  // Queue : éventail de rectrices, une dorée au centre.
  for (let k = -2; k <= 2; k++) {
    parties.push(piece(S(12, 8), k === 0 ? OR : MARBRE, k === 0 ? N_OR : N_MARBRE, {
      position: [k * 0.017, -0.175, -0.1 - Math.abs(k) * 0.004],
      rotation: [0.6, 0, -k * 0.16],
      echelle: [0.019, 0.075, 0.007],
    }));
  }

  // Couronne de lauriers : brin doré ouvert sur le front, un peu relevé à l'arrière, feuilles par paires.
  const R = 0.08;
  const Y = 0.207;
  const PENTE = 0.12;
  const a0 = Math.PI / 2 + Math.PI * 0.2;
  parties.push(piece(new THREE.TorusGeometry(R, 0.003, 6, 40, Math.PI * 1.6), OR, N_OR, { position: [0, Y, 0], rotation: [Math.PI / 2 + PENTE, 0, a0] }));
  for (let k = 0; k <= 12; k++) {
    const a = a0 + (k / 12) * Math.PI * 1.6;
    const y = Y - Math.sin(a) * R * Math.sin(PENTE);
    for (const s of [-1, 1]) {
      parties.push(piece(S(8, 6), OR, N_OR, {
        position: [Math.cos(a) * (R + 0.004), y + s * 0.006, Math.sin(a) * (R + 0.004)],
        rotation: [0, -a - Math.PI / 2, s * 0.55 * (k < 6 ? 1 : -1)],
        echelle: [0.017, 0.0065, 0.003],
      }));
    }
  }
  return fusion(parties);
}

/** Aile repliée : couvertures sculptées puis rémiges en éventail (une dorée). Symétrique en x. */
function aileGeometrie() {
  const couverture = S(36, 28);
  const ombre = plumer(couverture, { rangs: 8, colonnes: 10, relief: 0.08 });
  const parties = [piece(couverture, MARBRE, N_MARBRE, { position: [0, -0.06, -0.005], echelle: [0.03, 0.1, 0.075], ombre })];
  for (let k = 0; k < 6; k++) {
    parties.push(piece(S(12, 8), k === 4 ? OR : MARBRE, k === 4 ? N_OR : N_MARBRE, {
      position: [0, -0.13 + k * 0.002, -0.05 + k * 0.017],
      rotation: [0.25 + k * 0.12, 0, 0],
      echelle: [0.01, 0.075 - k * 0.006, 0.019],
    }));
  }
  return fusion(parties);
}

/** Marbre : veines calculées dans le shader (position locale), éclat doré, yeux ambre lumineux. */
function materiauMarbre() {
  const materiau = new MeshStandardNodeMaterial();
  materiau.vertexColors = true;
  const nature = attribute('nature', 'vec2');
  const dore = nature.x;
  const lueur = nature.y;
  const p = positionLocal.mul(14);
  const onde = sin(p.x.mul(1.7).add(p.y.mul(2.6)).add(p.z.mul(1.1)).add(mx_noise_float(p.mul(0.9)).mul(3.2)));
  const fine = sin(p.x.mul(-3.1).add(p.y.mul(1.4)).add(p.z.mul(2.3)).add(mx_noise_float(p.mul(1.6).add(7)).mul(2.5)));
  const veine = smoothstep(0.14, 0.0, abs(onde)).mul(0.42).add(smoothstep(0.06, 0.0, abs(fine)).mul(0.22));
  const marbre = float(1).sub(dore).sub(lueur).clamp(0, 1);
  const base = vertexColor();
  const couleur = mix(base, base.mul(vec3(0.58, 0.6, 0.66)), veine.mul(marbre));
  materiau.colorNode = couleur;
  materiau.metalnessNode = dore.mul(0.8);
  materiau.roughnessNode = mix(float(0.42), float(0.32), dore);
  // Léger émissif : lisible la nuit sans ajouter de lumière ; les yeux luisent davantage.
  materiau.emissiveNode = mix(couleur.mul(mix(float(0.2), float(0.28), dore)), vec3(1.0, 0.55, 0.16).mul(1.3), lueur);
  return materiau;
}

// Modèle sculpté (musee/scripts/hubert_hibou.py) : chargé dès l'import du module, il arrive en général avant
// la fin de l'écran de chargement et il est alors compilé par le préchauffage. S'il arrive plus tard, Hubert
// reste invisible jusque-là (compilation à son arrivée). Le hibou procédural ne sert que si le fichier manque.
let modeleSculpte = null;
const URL_HIBOU = typeof window !== 'undefined' ? `${import.meta.env?.BASE_URL ?? '/'}modeles/hibou.glb` : null;
const promesseHibou = URL_HIBOU
  ? new GLTFLoader().loadAsync(URL_HIBOU).then((g) => (modeleSculpte = g.scene)).catch((e) => {
    console.warn('Hibou sculpté indisponible : hibou procédural.', e);
    return null;
  })
  : Promise.resolve(null);

/** Matériaux du modèle sculpté : léger émissif (lisible la nuit sans lumière), yeux ambre lumineux. */
function preparerSculpte(scene) {
  scene.traverse((o) => {
    if (!o.isMesh) return;
    o.castShadow = false;
    o.receiveShadow = false;
    const m = o.material;
    if (o.name.startsWith('hubert_yeux')) {
      const yeux = new MeshStandardNodeMaterial({ roughness: 0.15, metalness: 0 });
      yeux.vertexColors = true;
      yeux.emissiveNode = vertexColor().mul(0.75);
      o.material = yeux;
      m.dispose();
    } else if (m.map) {
      m.emissiveMap = m.map;
      m.emissive.setScalar(0.17);
    } else {
      m.emissive.copy(m.color).multiplyScalar(0.18);
    }
  });
}

/**
 * @param {{ reduit: () => boolean }} options mouvement réduit : ni flottement ni battement
 */
export function creerHubert3d({ reduit }) {
  const materiau = materiauMarbre();

  const racine = new THREE.Group();
  racine.name = 'hubert';
  const corps = new THREE.Mesh(corpsGeometrie(), materiau);
  corps.name = 'hubert_corps';
  const geoAile = aileGeometrie();
  const ailes = [-1, 1].map((s) => {
    const pivot = new THREE.Group();
    pivot.name = s < 0 ? 'hubert_aile_g' : 'hubert_aile_d';
    pivot.position.set(s * 0.118, 0.035, -0.012);
    const aile = new THREE.Mesh(geoAile, materiau);
    aile.position.x = s * 0.012;
    pivot.add(aile);
    pivot.userData.cote = s;
    return pivot;
  });
  racine.add(corps, ...ailes);
  racine.traverse((o) => {
    o.castShadow = false;
    o.receiveShadow = false;
  });

  let sculpte = null;
  const procedural = [corps, ...ailes.map((a) => a.children[0])];
  /** Procédural visible seulement en repli (fichier absent ou incomplet, ou hors navigateur). */
  const montrerProcedural = (oui) => {
    for (const m of procedural) m.visible = oui;
  };
  montrerProcedural(!URL_HIBOU);
  function installerSculpte() {
    if (sculpte || !modeleSculpte) return;
    const scene = modeleSculpte;
    preparerSculpte(scene);
    const noeud = (nom) => scene.getObjectByName(nom);
    const aileG = noeud('hubert_aile_g');
    const aileD = noeud('hubert_aile_d');
    const pieces = ['hubert_corps', 'hubert_dorures', 'hubert_yeux'].map(noeud);
    if (!aileG || !aileD || pieces.some((p) => !p)) {
      console.warn('Hibou sculpté incomplet : hibou procédural.');
      montrerProcedural(true);
      return;
    }
    sculpte = scene;
    corps.visible = false;
    for (const p of pieces) racine.add(p);
    for (const [pivot, aile] of [[ailes[0], aileG], [ailes[1], aileD]]) {
      pivot.children[0].visible = false;
      pivot.position.copy(aile.position);
      aile.position.set(0, 0, 0);
      pivot.add(aile);
    }
  }
  installerSculpte();
  promesseHibou.then((scene) => (scene ? installerSculpte() : montrerProcedural(true)));

  const pos = new THREE.Vector3();
  let place = false;
  let lacet = 0;
  let temps = 0;
  let vitesse = 0;

  function poser(dt, x, y, z, versCamera, { collisions = null, direct = false, echelle = 1 } = {}) {
    racine.scale.setScalar(dt === 0 ? echelle : amortir(racine.scale.x, echelle, dt, 5));
    const avant = pos.clone();
    if (direct || !place || !Number.isFinite(pos.x + pos.y + pos.z) || Math.hypot(x - pos.x, z - pos.z) > DISTANCE_SAUT || dt === 0) {
      pos.set(x, y, z);
      place = true;
    } else {
      const nx = amortir(pos.x, x, dt, 4.5);
      const nz = amortir(pos.z, z, dt, 4.5);
      if (collisions) [pos.x, pos.z] = deplacer([pos.x, pos.z], [nx - pos.x, nz - pos.z], collisions, { rayon: 0.18 });
      else [pos.x, pos.z] = [nx, nz];
      pos.y = amortir(pos.y, y, dt, 5);
    }
    const dx = pos.x - avant.x;
    const dz = pos.z - avant.z;
    vitesse = dt > 0 ? amortir(vitesse, Math.hypot(dx, dz) / dt, dt, 6) : 0;
    // Il regarde où il va, ou le visiteur (la caméra) à l'arrêt.
    const voulu = vitesse > 0.6 ? lacetVers(dx, dz) : lacetVers(versCamera.x - pos.x, versCamera.z - pos.z);
    lacet = dt === 0 ? voulu : lacet + ecartAngle(lacet, voulu) * Math.min(1, dt * 6);
    animer(dt);
  }

  function animer(dt) {
    temps += dt;
    const calme = reduit();
    const flotte = calme ? 0 : Math.sin(temps * 2.3) * 0.035;
    racine.position.set(pos.x, pos.y + flotte, pos.z);
    racine.rotation.set(calme ? 0 : Math.min(0.35, vitesse * 0.08), lacet, 0, 'YXZ');
    const rapide = Math.min(1, vitesse / 3);
    const battement = calme ? 0.25 : 0.35 + Math.sin(temps * (11 + rapide * 8)) * (0.45 + rapide * 0.3);
    for (const a of ailes) a.rotation.z = a.userData.cote * battement;
  }

  return {
    racine,
    /**
     * Suivi du visiteur : à côté de lui, sans traverser les murs.
     * @param {number} dt
     * @param {{x:number,y:number,z:number}} pieds
     * @param {number} regard lacet de la caméra
     * @param {'tierce'|'premiere'} vue
     * @param {THREE.Vector3} camera
     * @param {Array} murs obstacles 2D à hauteur de vol
     */
    suivre(dt, pieds, regard, vue, camera, murs, place = null) {
      const c = cibleSuivi(pieds, regard, vue, place);
      // Cible ramenée en deçà des murs, depuis le visiteur.
      const [tx, tz] = deplacer([pieds.x, pieds.z], [c.x - pieds.x, c.z - pieds.z], murs, { rayon: 0.2 });
      poser(dt, tx, c.y, tz, camera, { collisions: murs, echelle: place?.echelle ?? 1 });
    },
    /** Examen d'une œuvre : vol jusqu'au point donné, tourné vers la caméra. */
    examiner(dt, point, camera) {
      poser(dt, point.x, point.y, point.z, camera, { echelle: point.echelle ?? 1 });
      if (vitesse < 0.6) lacet += ecartAngle(lacet, lacetVers(camera.x - pos.x, camera.z - pos.z)) * Math.min(1, dt * 8);
    },
    /** Trajectoire imposée (arrivée pendant l'éveil) : position exacte, regard dans le sens du vol. */
    voler(dt, point, camera) {
      place = true;
      poser(dt, point.x, point.y, point.z, camera, { direct: true });
    },
    /** Faux tant qu'aucun modèle n'est affiché (fichier pas encore arrivé). */
    dessine: () => Boolean(sculpte) || corps.visible,
    /** Distance du rayon au hibou, ou null. */
    touche(rayon) {
      if (!racine.visible) return null;
      // Volume de clic un peu plus large que le modèle : plus facile à viser.
      const sphere = new THREE.Sphere(pos.clone().setY(racine.position.y), 0.24 * racine.scale.x);
      const p = rayon.ray.intersectSphere(sphere, new THREE.Vector3());
      if (!p) return null;
      const d = p.distanceTo(rayon.ray.origin);
      return d <= rayon.far ? d : null;
    },
    liberer() {
      sculpte?.traverse((o) => {
        if (!o.isMesh) return;
        o.geometry.dispose();
        o.material.map?.dispose();
        o.material.dispose();
      });
      corps.geometry.dispose();
      geoAile.dispose();
      materiau.dispose();
    },
  };
}
