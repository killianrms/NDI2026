// Géométrie du musée continu (collisions, lieu courant, visibilité), sans Three.js.
// Les dimensions et positions viennent de ../salles/disposition.js (disposition `nef-6`).
import {
  COQUE, DEPART_HALL, FACE_NEF, FACE_SALLE, GABARIT, HAUTEUR_HALL, NEF, PLACES, PLAN_HALL, dansSalle, placement,
  versMonde,
} from '../salles/disposition.js';

export { COQUE, DEPART_HALL, GABARIT, HAUTEUR_HALL, NEF, PLACES, PLAN_HALL, dansSalle, placement, versMonde };
import { deplacer } from './collisions.js';

export const HALL = 'hall';
const DEMI_ENTREE = GABARIT.entree.largeur / 2;

export function versLocal(place, [x, z]) {
  const c = Math.cos(place.angle);
  const s = Math.sin(place.angle);
  const dx = x - place.origine[0];
  const dz = z - place.origine[1];
  return [c * dx - s * dz, s * dx + c * dz];
}

const rectangle = (place, minX, minZ, maxX, maxZ) =>
  [[minX, minZ], [maxX, minZ], [maxX, maxZ], [minX, maxZ]].map((p) => versMonde(place, p));
const boite = (minX, minZ, maxX, maxZ) => [[minX, minZ], [maxX, minZ], [maxX, maxZ], [minX, maxZ]];

/** Collisions du hall de secours : deux murs longs percés de trois entrées, deux murs de bout. */
export function obstaclesHall() {
  const { demiLargeur: X, demiLongueur: Z, mur: e } = NEF;
  const obstacles = [boite(-X - e, -Z - e, X + e, -Z), boite(-X - e, Z, X + e, Z + e)];
  for (const cote of [-1, 1]) {
    const trous = PLACES.filter((p) => p.cote === cote).map((p) => p.origine[1]).sort((a, b) => a - b);
    const bords = [-Z - e, ...trous.flatMap((z) => [z - DEMI_ENTREE, z + DEMI_ENTREE]), Z + e];
    const [x0, x1] = cote < 0 ? [-X - e, -X] : [X, X + e];
    for (let k = 0; k < bords.length; k += 2) obstacles.push(boite(x0, bords[k], x1, bords[k + 1]));
  }
  return obstacles;
}

/** Barrière provisoire devant une salle pas encore chargée. */
export const barriere = (place) => rectangle(place, -DEMI_ENTREE, FACE_NEF - 0.1, DEMI_ENTREE, FACE_NEF);

/** Collisions de secours d'une salle : les boîtes du gabarit à hauteur de visiteur. */
export const obstaclesGabarit = (place) =>
  COQUE.filter(([, , minY]) => minY < 1.75).map(([, minX, , minZ, maxX, , maxZ]) => rectangle(place, minX, minZ, maxX, maxZ));

/**
 * Lieu où se trouve le visiteur : indice d'une salle, sinon `hall`. Dans l'épaisseur du mur
 * de la nef (le seuil), le lieu précédent est conservé.
 */
export function lieuDe(position, precedent = HALL) {
  const { demiLargeur: L, demiProfondeur: P, mur: M } = GABARIT;
  for (const place of PLACES) {
    const [x, z] = versLocal(place, position);
    if (Math.abs(x) > L + M || z < -P - M || z > FACE_NEF) continue;
    if (z <= FACE_SALLE) return place.i;
    return precedent === place.i ? place.i : HALL;
  }
  return HALL;
}

/**
 * Peut-on voir l'intérieur de la salle depuis la nef, à travers l'ouverture de 4 m dans un mur de
 * 0,5 m ? On vise des points à 3 m derrière l'entrée : un regard rasant ne compte pas.
 */
export function salleVisible(place, position) {
  const [x, z] = versLocal(place, position);
  if (z <= FACE_NEF) return false; // dans la salle ou sur le seuil : traité par lieuDe
  const profond = FACE_SALLE - 3;
  const traverse = (a, face) => x + (a - x) * ((z - face) / (z - profond));
  for (let a = -GABARIT.demiLargeur + 0.5; a <= GABARIT.demiLargeur - 0.5; a += 1) {
    if (Math.abs(traverse(a, FACE_NEF)) <= DEMI_ENTREE && Math.abs(traverse(a, FACE_SALLE)) <= DEMI_ENTREE) return true;
  }
  return false;
}

/** Milieu de l'entrée d'une salle, `recul` mètres côté hall. */
export const entree = (place, recul = 0) => versMonde(place, [0, FACE_NEF + recul]);

/**
 * Salle à éclairer : celle où l'on est ; sinon, depuis le hall, une salle visible, sinon
 * l'entrée la plus proche, sans changer pour moins d'un mètre.
 */
export function foyer(position, lieu, precedent = 0) {
  if (lieu !== HALL) return lieu;
  const distance = (place) => {
    const [x, z] = entree(place);
    return Math.hypot(position[0] - x, position[1] - z);
  };
  const vues = PLACES.filter((p) => salleVisible(p, position));
  if (vues.some((p) => p.i === precedent)) return precedent;
  const candidates = vues.length ? vues : PLACES;
  const proche = candidates.reduce((a, b) => (distance(b) < distance(a) ? b : a));
  if (!vues.length && distance(PLACES[precedent]) - distance(proche) < 1) return precedent;
  return proche.i;
}

/** Emprise du pupitre du plan, éventuellement déplacé par le hall modélisé. */
export function obstaclePlan({ x, z, angle, largeur, profondeur } = PLAN_HALL) {
  const c = Math.cos(angle);
  const s = Math.sin(angle);
  return [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => {
    const u = (a * largeur) / 2;
    const v = (b * profondeur) / 2;
    return [x + c * u + s * v, z - s * u + c * v];
  });
}

/** Peut-on franchir à pied les six seuils malgré ces obstacles ? Écarte un hall incompatible. */
export function entreesLibres(obstacles) {
  return PLACES.every((place) => {
    for (let z = FACE_SALLE - 0.6; z <= FACE_NEF + 1.2; z += 0.1) {
      const p = versMonde(place, [0, z]);
      const q = deplacer(p, [0, 0], obstacles);
      if (Math.hypot(q[0] - p[0], q[1] - p[1]) > 1e-6) return false;
    }
    return true;
  });
}
