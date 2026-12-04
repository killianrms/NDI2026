// Hubert en 3D : hibou-guide procédural (couleurs et silhouette du dessin, mascotte/dessin.js).
// Trois appels de dessin (corps fusionné, deux ailes), un seul matériau, aucune ombre, aucune lumière.
import * as THREE from 'three';
import { MeshStandardNodeMaterial } from 'three/webgpu';
import { vertexColor } from 'three/tsl';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { deplacer } from './collisions.js';
import { amortir } from './amorti.js';
import { DISTANCE_SAUT, cibleSuivi, ecartAngle, lacetVers } from '../mascotte/vol.js';

const COULEURS = {
  plume: 0x8a6bd1,
  aile: 0x7458bf,
  ventre: 0xe9dcff,
  blanc: 0xffffff,
  turquoise: 0x7fe0d4,
  pupille: 0x17130a,
  jaune: 0xffd166,
};

/** Géométrie colorée, transformée puis prête à fusionner. */
function piece(geometrie, couleur, { position = [0, 0, 0], rotation = [0, 0, 0], echelle = [1, 1, 1] } = {}) {
  const m = new THREE.Matrix4().compose(
    new THREE.Vector3(...position),
    new THREE.Quaternion().setFromEuler(new THREE.Euler(...rotation)),
    new THREE.Vector3(...echelle),
  );
  geometrie.applyMatrix4(m);
  const c = new THREE.Color(couleur);
  const n = geometrie.attributes.position.count;
  const couleurs = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) couleurs.set([c.r, c.g, c.b], i * 3);
  geometrie.setAttribute('color', new THREE.BufferAttribute(couleurs, 3));
  return geometrie;
}

function corpsGeometrie() {
  const S = (r, w = 20, h = 14) => new THREE.SphereGeometry(r, w, h);
  const parties = [
    // Corps rond, un peu plus haut que large.
    piece(S(0.15, 28, 20), COULEURS.plume, { echelle: [1, 1.08, 0.92] }),
    // Ventre clair.
    piece(S(0.11), COULEURS.ventre, { position: [0, -0.055, 0.075], echelle: [1, 0.95, 0.62] }),
    // Aigrettes.
    piece(new THREE.ConeGeometry(0.038, 0.1, 10), COULEURS.plume, { position: [-0.095, 0.16, -0.01], rotation: [0, 0, 0.55] }),
    piece(new THREE.ConeGeometry(0.038, 0.1, 10), COULEURS.plume, { position: [0.095, 0.16, -0.01], rotation: [0, 0, -0.55] }),
    // Antenne et sa boule.
    piece(new THREE.CylinderGeometry(0.006, 0.006, 0.085, 6), COULEURS.turquoise, { position: [0, 0.2, 0] }),
    piece(S(0.019, 12, 8), COULEURS.turquoise, { position: [0, 0.248, 0] }),
    // Bec.
    piece(new THREE.ConeGeometry(0.022, 0.055, 10), COULEURS.jaune, { position: [0, -0.002, 0.148], rotation: [Math.PI - 0.35, 0, 0] }),
    // Pattes.
    piece(S(0.02, 10, 6), COULEURS.jaune, { position: [-0.05, -0.16, 0.05], echelle: [1, 0.6, 1.4] }),
    piece(S(0.02, 10, 6), COULEURS.jaune, { position: [0.05, -0.16, 0.05], echelle: [1, 0.6, 1.4] }),
  ];
  for (const s of [-1, 1]) {
    const x = s * 0.06;
    parties.push(
      piece(new THREE.TorusGeometry(0.056, 0.012, 8, 24), COULEURS.turquoise, { position: [x, 0.045, 0.118] }),
      piece(S(0.056, 20, 12), COULEURS.blanc, { position: [x, 0.045, 0.118], echelle: [1, 1, 0.42] }),
      piece(S(0.026, 14, 10), COULEURS.pupille, { position: [x - s * 0.006, 0.04, 0.138], echelle: [1, 1, 0.5] }),
      piece(S(0.008, 8, 6), COULEURS.blanc, { position: [x - s * 0.014, 0.055, 0.151] }),
    );
  }
  return mergeGeometries(parties.map((g) => (g.index ? g.toNonIndexed() : g)));
}

function aileGeometrie() {
  return piece(new THREE.SphereGeometry(0.1, 14, 10), COULEURS.aile, { position: [0, -0.07, 0], echelle: [0.32, 0.85, 0.6] });
}

/**
 * @param {{ reduit: () => boolean }} options mouvement réduit : ni flottement ni battement
 */
export function creerHubert3d({ reduit }) {
  const materiau = new MeshStandardNodeMaterial({ roughness: 0.55, metalness: 0 });
  materiau.vertexColors = true;
  // Léger émissif : lisible la nuit sans ajouter de lumière.
  materiau.emissiveNode = vertexColor().mul(0.32);

  const racine = new THREE.Group();
  racine.name = 'hubert';
  const corps = new THREE.Mesh(corpsGeometrie(), materiau);
  const geoAile = aileGeometrie();
  const ailes = [-1, 1].map((s) => {
    const pivot = new THREE.Group();
    pivot.position.set(s * 0.13, 0.03, -0.01);
    const aile = new THREE.Mesh(geoAile, materiau);
    aile.position.x = s * 0.02;
    pivot.add(aile);
    pivot.userData.cote = s;
    return pivot;
  });
  racine.add(corps, ...ailes);
  racine.traverse((o) => {
    o.castShadow = false;
    o.receiveShadow = false;
  });

  const pos = new THREE.Vector3();
  let place = false;
  let lacet = 0;
  let temps = 0;
  let vitesse = 0;

  function poser(dt, x, y, z, versCamera, { collisions = null, direct = false } = {}) {
    const avant = pos.clone();
    if (direct || !place || Math.hypot(x - pos.x, z - pos.z) > DISTANCE_SAUT || dt === 0) {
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
    suivre(dt, pieds, regard, vue, camera, murs) {
      const c = cibleSuivi(pieds, regard, vue);
      // Cible ramenée en deçà des murs, depuis le visiteur.
      const [tx, tz] = deplacer([pieds.x, pieds.z], [c.x - pieds.x, c.z - pieds.z], murs, { rayon: 0.2 });
      poser(dt, tx, c.y, tz, camera, { collisions: murs });
    },
    /** Examen d'une œuvre : vol jusqu'au point donné, tourné vers la caméra. */
    examiner(dt, point, camera) {
      poser(dt, point.x, point.y, point.z, camera);
      if (vitesse < 0.6) lacet += ecartAngle(lacet, lacetVers(camera.x - pos.x, camera.z - pos.z)) * Math.min(1, dt * 8);
    },
    /** Trajectoire imposée (arrivée pendant l'éveil) : position exacte, regard dans le sens du vol. */
    voler(dt, point, camera) {
      place = true;
      poser(dt, point.x, point.y, point.z, camera, { direct: true });
    },
    /** Distance du rayon au hibou, ou null. */
    touche(rayon) {
      if (!racine.visible) return null;
      // Volume de clic un peu plus large que le modèle : plus facile à viser.
      const sphere = new THREE.Sphere(pos.clone().setY(racine.position.y), 0.24);
      const p = rayon.ray.intersectSphere(sphere, new THREE.Vector3());
      if (!p) return null;
      const d = p.distanceTo(rayon.ray.origin);
      return d <= rayon.far ? d : null;
    },
    liberer() {
      corps.geometry.dispose();
      geoAile.dispose();
      materiau.dispose();
    },
  };
}
