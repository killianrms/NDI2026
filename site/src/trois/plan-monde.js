// Plan du musée : un hall pentagonal et cinq salles autour. Géométrie pure, sans Three.js.
//
// Repère d'une salle (gabarit commun des GLB) : intérieur x et z de -6 à 6, ouverture dans
// le mur droit (+X) entre z = -5,2 et -3,4, puis un sas en L qui va vers -Z. Le site retire
// le bout du sas : sa sortie, en z = -8, s'ouvre dans un côté du hall.

export const GABARIT = {
  interieur: 6,
  hauteurOuverture: 2.7,
  sas: { minX: 6.3, maxX: 8.2 }, // largeur intérieure du sas, donc de l'entrée côté hall
  ouverture: { x: 6.15, minZ: -5.2, maxZ: -3.4 },
  sortie: -8, // face du hall
  epaisseurSeuil: 0.3,
};

// Boîtes du gabarit [nom, minX, minY, minZ, maxX, maxY, maxZ] : géométrie des salles
// provisoires, et collisions de secours pour un GLB qui n'en fournirait pas.
export const COQUE = [
  ['Mur_gauche', -6.3, 0, -6, -6, 4.2, 6],
  ['Mur_fond', -6.3, 0, -6.3, 6.3, 4.2, -6],
  ['Mur_entree', -6.3, 0, 6, 6.3, 4.2, 6.3],
  ['Mur_droit_a', 6, 0, -3.4, 6.3, 4.2, 6],
  ['Mur_droit_b', 6, 0, -6, 6.3, 4.2, -5.2],
  ['Mur_droit_linteau', 6, 2.7, -5.2, 6.3, 4.2, -3.4],
  ['Sas_cote_a', 6.3, 0, -3.4, 8.2, 2.7, -3.1],
  ['Sas_fond', 8.2, -0.3, -8, 8.5, 3, -3.1],
  ['Sas_retour', 6, 0, -7.7, 6.3, 2.7, -6.3],
];

export const HALL = 'hall';
export const NOMBRE_COTES = 5;
export const COTE = 15.2; // assez long pour que deux salles voisines ne se touchent jamais
export const APOTHEME = COTE / (2 * Math.tan(Math.PI / NOMBRE_COTES));
export const HAUTEUR_HALL = 4.5;

const MILIEU_SAS = (GABARIT.sas.minX + GABARIT.sas.maxX) / 2;
const DECALAGE = -1.1; // centre la salle (de x = -6,3 à 8,5) devant son côté du hall

/** Position et orientation de la salle posée sur le côté `i` (0 : face au départ, vers -Z). */
export function placement(i) {
  const a = (i * 2 * Math.PI) / NOMBRE_COTES;
  const normale = [Math.sin(a), -Math.cos(a)];
  const angle = Math.atan2(normale[0], normale[1]); // rotation autour de Y
  const tangente = [Math.cos(angle), -Math.sin(angle)];
  const loin = APOTHEME - GABARIT.sortie;
  return {
    i,
    angle,
    normale,
    tangente,
    origine: [normale[0] * loin + tangente[0] * DECALAGE, normale[1] * loin + tangente[1] * DECALAGE],
  };
}

export const PLACES = Array.from({ length: NOMBRE_COTES }, (_, i) => placement(i));

export function versMonde(place, [x, z]) {
  const c = Math.cos(place.angle);
  const s = Math.sin(place.angle);
  return [place.origine[0] + c * x + s * z, place.origine[1] - s * x + c * z];
}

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
    // Le milieu du côté est à x local = -DECALAGE.
    const debut = -DECALAGE - COTE / 2 - 0.15;
    const fin = -DECALAGE + COTE / 2 + 0.15;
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

const dansHall = (p) => PLACES.every(({ normale }) => p[0] * normale[0] + p[1] * normale[1] <= APOTHEME);

/**
 * Lieu où se trouve le visiteur : `hall` ou l'indice d'une salle (sas compris).
 * Dans l'épaisseur du seuil, le lieu précédent est conservé.
 */
export function lieuDe(position, precedent = HALL) {
  if (dansHall(position)) return HALL;
  for (const place of PLACES) {
    const [x, z] = versLocal(place, position);
    if (z >= GABARIT.sortie + GABARIT.epaisseurSeuil && z <= 6.3 && x >= -6.3 && x <= 8.5) return place.i;
  }
  return precedent;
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

export const DEPART_HALL = { x: 0, z: 4.5, lacet: 0, tangage: -0.2 };
export const PLAN_HALL = { z: 1, largeur: 1.8, profondeur: 0.7 };
export const obstaclePlan = () => {
  const { z, largeur, profondeur } = PLAN_HALL;
  return [[-largeur / 2, z - profondeur / 2], [largeur / 2, z - profondeur / 2], [largeur / 2, z + profondeur / 2], [-largeur / 2, z + profondeur / 2]];
};
