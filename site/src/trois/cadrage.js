// Point de vue sur une œuvre, calculé d'après sa boîte englobante : sert à la visite
// cinématique et au plan rapproché de la visite libre.
import * as THREE from 'three';
import { versLocal } from './plan-monde.js';

const LIMITE = 5.7; // la caméra reste à l'intérieur des 12 x 12 m
const AMPLITUDES = [0.6, 0.45, 0.3, 0.15];
const BON = 0.8; // note à partir de laquelle on cesse de chercher

const rayon = new THREE.Raycaster();

/** Premier obstacle opaque (vitres traversées) : { distance, oeuvre } ou null. */
function premier(occulteurs, origine, direction, portee) {
  rayon.far = portee;
  rayon.set(origine, direction);
  for (const touche of rayon.intersectObjects(occulteurs, false)) {
    for (let o = touche.object; o; o = o.parent) {
      if (o.userData.oeuvre) return { distance: touche.distance, id: o.userData.oeuvre.id };
    }
    const m = [touche.object.material].flat()[0];
    if (!(m.transmission > 0 || (m.transparent && m.opacity < 0.6))) return { distance: touche.distance, id: null };
  }
  return null;
}

const SUSPENDU = 2; // m : au-dessus, un élément (suspension, câble) ne compte pas dans le cadre

/** Boîtes des éléments d'une œuvre, sans ce qui pend du plafond. */
function elementsDe(objet) {
  const boites = [];
  objet.traverse((o) => {
    if (o.isMesh) boites.push(new THREE.Box3().setFromObject(o));
  });
  const poses = boites.filter((b) => b.min.y < SUSPENDU);
  return poses.length ? poses : boites;
}

/** Points à voir sur l'œuvre : son centre puis ceux de ses plus grands éléments. */
function reperesDe(boites, centre) {
  const taille = (b) => b.getSize(new THREE.Vector3()).lengthSq();
  const grandes = [...boites].sort((p, q) => taille(q) - taille(p)).slice(0, 5);
  return [centre, ...grandes.map((b) => b.getCenter(new THREE.Vector3()))];
}

/**
 * Note d'un point de vue : part des repères visibles, moins ce qui bouche le cadre
 * au premier plan (mur, colonne).
 */
function noter(occulteurs, id, position, centre, reperes) {
  let vus = 0;
  for (const point of reperes) {
    const direction = point.clone().sub(position);
    const d = direction.length();
    const t = premier(occulteurs, position, direction.normalize(), d - 0.02);
    if (!t || t.id === id) vus++;
  }
  const avant = centre.clone().sub(position);
  const d = avant.length();
  avant.normalize();
  const droite = new THREE.Vector3(-avant.z, 0, avant.x).normalize();
  const haut = new THREE.Vector3().crossVectors(droite, avant);
  let bouches = 0;
  let essais = 0;
  for (const u of [-0.6, -0.3, 0, 0.3, 0.6]) {
    for (const v of [-0.2, 0.15]) {
      const direction = avant.clone().addScaledVector(droite, u).addScaledVector(haut, v).normalize();
      const t = premier(occulteurs, position, direction, d * 0.65);
      essais++;
      if (t && t.id !== id) bouches++;
    }
  }
  return vus / reperes.length - (bouches / essais) * 0.9;
}

/**
 * @param {object} options
 * @param {THREE.Object3D[]} options.occulteurs maillages qui peuvent cacher l'œuvre
 * @returns {{ position: number[], cible: number[], orbite: {angle, distance, amplitude} } | null}
 */
export function cadrerOeuvre({ salle, id, place, fov, aspect, occulteurs = salle.cliquables }) {
  const entree = salle.oeuvres.find((o) => o.oeuvre.id === id);
  if (!entree) return null;
  entree.objet.updateWorldMatrix(true, true);
  const elements = elementsDe(entree.objet);
  const boite = elements.reduce((u, b) => u.union(b), new THREE.Box3());
  if (boite.isEmpty()) return null;
  const centre = boite.getCenter(new THREE.Vector3());
  const r = boite.getSize(new THREE.Vector3()).length() / 2;
  const demi = THREE.MathUtils.degToRad(fov / 2);
  const ideale = Math.max(1.4, Math.min(4, (r / Math.sin(demi)) * (aspect < 1 ? 1.5 : 1.15)));
  const [dx, dz] = salle.depart.position;
  const face = Math.atan2(dx - centre.x, dz - centre.z);
  const reperes = reperesDe(elements, centre);

  const placer = (angle, distance) => new THREE.Vector3(
    centre.x + Math.sin(angle) * distance,
    THREE.MathUtils.clamp(centre.y + distance * 0.22, 1.1, 2.7),
    centre.z + Math.cos(angle) * distance,
  );
  const note = (angle, distance) => {
    const p = placer(angle, distance);
    const [lx, lz] = versLocal(place, [p.x, p.z]);
    if (Math.abs(lx) > LIMITE || Math.abs(lz) > LIMITE) return -1;
    return noter(occulteurs, id, p, centre, reperes);
  };

  let choix = null;
  chercher: for (const distance of [ideale, ideale * 0.78, ideale * 0.6]) {
    for (let k = 0; k < 24; k++) {
      const angle = face + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * (Math.PI / 12);
      // De face et à bonne distance de préférence.
      const n = note(angle, distance);
      const valeur = n - Math.ceil(k / 2) * 0.01;
      if (n >= 0 && (!choix || valeur > choix.valeur)) choix = { angle, distance, valeur, n };
      if (n >= BON) break chercher;
    }
  }
  if (!choix || choix.n <= 0) return null;
  const { angle, distance, n } = choix;
  // L'arc de rotation s'arrête avant que la vue ne se dégrade (mur, obstacle).
  const amplitude = AMPLITUDES.find((a) => [-a, -a / 2, a / 2, a].every((d) => note(angle + d, distance) >= n - 0.2)) ?? 0;
  return {
    position: placer(angle, distance).toArray(),
    cible: centre.toArray(),
    orbite: { angle, distance, amplitude },
  };
}

/** Rotation lente autour de l'œuvre ; sans arc libre, une avancée très douce. `t` en secondes. */
export function tourner({ position, cible, orbite }, t, vitesse = 0.22) {
  if (!orbite) return { position, cible };
  const [cx, , cz] = cible;
  const angle = orbite.angle + orbite.amplitude * Math.sin(t * vitesse);
  const distance = orbite.amplitude ? orbite.distance : orbite.distance * (1 - 0.09 * (1 - Math.exp(-t * 0.12)));
  return {
    position: [cx + Math.sin(angle) * distance, position[1], cz + Math.cos(angle) * distance],
    cible,
  };
}
