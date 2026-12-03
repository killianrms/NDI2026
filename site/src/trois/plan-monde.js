// Géométrie du musée continu (collisions, lieu courant, visibilité), sans Three.js.
// Les dimensions et positions viennent de ../salles/disposition.js.
import {
  APOTHEME, COQUE, COTE, DECALAGE_SALLE, DEPART_HALL, GABARIT, HAUTEUR_HALL, NOMBRE_COTES, PLACES, PLAN_HALL,
  placement, versMonde,
} from '../salles/disposition.js';

export {
  APOTHEME, COQUE, COTE, DEPART_HALL, GABARIT, HAUTEUR_HALL, NOMBRE_COTES, PLACES, PLAN_HALL, placement, versMonde,
};
import { deplacer } from './collisions.js';

export const HALL = 'hall';
const MILIEU_SAS = (GABARIT.sas.minX + GABARIT.sas.maxX) / 2;

export function versLocal(place, [x, z]) {
  const c = Math.cos(place.angle);
  const s = Math.sin(place.angle);
  const dx = x - place.origine[0];
  const dz = z - place.origine[1];
  return [c * dx - s * dz, s * dx + c * dz];
}

const rectangle = (place, minX, minZ, maxX, maxZ) =>
  [[minX, minZ], [maxX, minZ], [maxX, maxZ], [minX, maxZ]].map((p) => versMonde(place, p));

/** Collisions du hall : chaque côté est un mur percé de l'entrée d'un sas. */
export function obstaclesHall() {
  const obstacles = [];
  for (const place of PLACES) {
    // Le milieu du côté est à x local = -DECALAGE_SALLE.
    const debut = -DECALAGE_SALLE - COTE / 2 - 0.15;
    const fin = -DECALAGE_SALLE + COTE / 2 + 0.15;
    const z = [GABARIT.sortie, GABARIT.sortie + GABARIT.epaisseurSeuil];
    obstacles.push(rectangle(place, debut, z[0], GABARIT.sas.minX, z[1]));
    obstacles.push(rectangle(place, GABARIT.sas.maxX, z[0], fin, z[1]));
  }
  return obstacles;
}

/** Barrière provisoire devant une salle pas encore chargée. */
export const barriere = (place) =>
  rectangle(place, GABARIT.sas.minX, GABARIT.sortie, GABARIT.sas.maxX, GABARIT.sortie + 0.1);

/** Collisions de secours d'une salle : les boîtes du gabarit à hauteur de visiteur. */
export const obstaclesGabarit = (place) =>
  COQUE.filter(([, , minY]) => minY < 1.75).map(([, minX, , minZ, maxX, , maxZ]) =>
    rectangle(place, minX, minZ, maxX, maxZ));

/**
 * Lieu où se trouve le visiteur : indice d'une salle (sas compris), sinon `hall`, quelle
 * que soit la forme du hall. Dans l'épaisseur d'un seuil, le lieu précédent est conservé.
 */
export function lieuDe(position, precedent = HALL) {
  const { sas, sortie, epaisseurSeuil } = GABARIT;
  for (const place of PLACES) {
    const [x, z] = versLocal(place, position);
    if (x < -6.3 || x > 8.5 || z > 6.3 || z < sortie) continue;
    if (z >= sortie + epaisseurSeuil) return place.i;
    if (x >= sas.minX && x <= sas.maxX) return precedent;
  }
  return HALL;
}

/**
 * Peut-on voir l'intérieur de la salle depuis ce point, à travers l'entrée du sas puis
 * l'ouverture de la salle ? Test en plan : le sas en L masque presque tout.
 */
export function salleVisible(place, position) {
  const [x, z] = versLocal(place, position);
  if (z >= GABARIT.sortie + 0.3) return false; // derrière le côté du hall : traité par lieuDe
  const { ouverture, sas } = GABARIT;
  for (let k = 0; k <= 12; k++) {
    const cz = ouverture.minZ + ((ouverture.maxZ - ouverture.minZ) * k) / 12;
    const t = (GABARIT.sortie - z) / (cz - z);
    const passage = x + (ouverture.x - x) * t;
    if (passage >= sas.minX - 0.25 && passage <= sas.maxX + 0.25) return true;
  }
  return false;
}

/** Milieu de l'entrée d'une salle, `recul` mètres côté hall. */
export const entree = (place, recul = 0) => versMonde(place, [MILIEU_SAS, GABARIT.sortie - recul]);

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

/** Peut-on franchir à pied les cinq seuils malgré ces obstacles ? Écarte un hall incompatible. */
export function entreesLibres(obstacles) {
  return PLACES.every((place) => {
    for (let z = GABARIT.sortie - 0.6; z <= GABARIT.sortie + 0.6; z += 0.1) {
      const p = versMonde(place, [MILIEU_SAS, z]);
      const q = deplacer(p, [0, 0], obstacles);
      if (Math.hypot(q[0] - p[0], q[1] - p[1]) > 1e-6) return false;
    }
    return true;
  });
}
