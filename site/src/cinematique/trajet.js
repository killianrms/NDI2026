// Trajet de la caméra d'un point de vue à l'autre, sans traverser les murs : on sort d'une salle
// par son entrée, on suit un bas-côté de la nef (sous les terrasses), on traverse la nef loin de
// l'escalier et de l'exposition centrale, puis on entre. Géométrie pure, déduite de la disposition.
import { FACE_NEF, GABARIT, VOIES } from '../salles/disposition.js';
import { HALL, PLACES, lieuDe, versMonde } from '../trois/plan-monde.js';

const HAUTEUR_PORTE = 1.9;

const point = (place, p, y = HAUTEUR_PORTE) => {
  const [x, z] = versMonde(place, p);
  return [x, y, z];
};

/** De l'intérieur d'une salle jusqu'au bas-côté, devant son entrée. */
const sortie = (place) => [point(place, [0, GABARIT.demiProfondeur - 1.5]), point(place, [0, FACE_NEF + 1.2])];

/** Passage entre deux colonnes (tous les 4 m) le plus proche de z. */
const passage = (z) => Math.max(-16, Math.min(20, Math.round(z / 4) * 4));

/** Points de la nef entre deux bas-côtés : même côté, on longe ; sinon on traverse en z = VOIES.traversee. */
function parLaNef(cote, z, coteB, zB) {
  const { basCote: X, traversee: T, hauteur: H } = VOIES;
  const debut = [cote * X, H, z];
  const fin = [coteB * X, H, zB];
  return cote === coteB ? [debut, fin] : [debut, [cote * X, H, T], [coteB * X, H, T], fin];
}

/** Points d'un trajet entre deux positions [x, y, z], extrémités comprises. */
export function itineraire(depart, arrivee) {
  const lieu = (p) => lieuDe([p[0], p[2]], HALL);
  const a = lieu(depart);
  const b = lieu(arrivee);
  if (a === b) return [depart, arrivee];
  const A = a === HALL ? null : PLACES[a];
  const B = b === HALL ? null : PLACES[b];
  const aller = A ? sortie(A) : [];
  const retour = B ? sortie(B).reverse() : [];
  // Côté et z de départ et d'arrivée dans la nef ; un point de la nef rejoint le bas-côté utile.
  const coteA = A ? A.cote : B.cote;
  const coteB = B ? B.cote : A.cote;
  const zA = A ? A.origine[1] : passage(depart[2]);
  const zB = B ? B.origine[1] : passage(arrivee[2]);
  return [depart, ...aller, ...parLaNef(coteA, zA, coteB, zB), ...retour, arrivee];
}

const melange = (p, q, k) => p.map((v, i) => v + (q[i] - v) * k);

/** Arrondit les angles (Chaikin) sans déplacer les extrémités. */
export function lisser(points, passes = 2) {
  let courbe = points;
  for (let n = 0; n < passes && courbe.length > 2; n++) {
    const suite = [courbe[0]];
    for (let i = 0; i < courbe.length - 1; i++) {
      if (i > 0) suite.push(melange(courbe[i], courbe[i + 1], 0.25));
      if (i < courbe.length - 2) suite.push(melange(courbe[i], courbe[i + 1], 0.75));
    }
    suite.push(courbe.at(-1));
    courbe = suite;
  }
  return courbe;
}

const distance = (p, q) => Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]);

export function longueur(points) {
  let total = 0;
  for (let i = 1; i < points.length; i++) total += distance(points[i - 1], points[i]);
  return total;
}

/** Point situé à `d` mètres du début de la ligne brisée. */
export function surCourbe(points, d) {
  let reste = Math.max(0, d);
  for (let i = 1; i < points.length; i++) {
    const l = distance(points[i - 1], points[i]);
    if (reste <= l && l > 0) return melange(points[i - 1], points[i], reste / l);
    reste -= l;
  }
  return points.at(-1);
}

export const adoucir = (t) => {
  const x = Math.max(0, Math.min(1, t));
  return x < 0.5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2;
};

/**
 * Vol d'une pose { position, cible } à une autre. `a(t)` (t de 0 à 1) donne la pose :
 * de près le regard glisse d'un sujet à l'autre, de loin il suit le chemin.
 */
export function preparerVol(de, vers) {
  const points = lisser(itineraire(de.position, vers.position));
  const total = longueur(points);
  const loin = points.length > 2;
  return {
    points,
    duree: Math.max(1.2, Math.min(4.5, 1 + total * 0.11)),
    a(t) {
      const k = adoucir(t);
      const position = [...surCourbe(points, total * k)];
      let cible = melange(de.cible, vers.cible, k);
      if (loin) {
        const devant = surCourbe(points, total * k + 2.5);
        const enRoute = adoucir(Math.min(1, t / 0.3)) * adoucir(Math.min(1, (1 - t) / 0.3));
        cible = melange(cible, [devant[0], devant[1] - 0.15, devant[2]], enRoute);
      } else {
        // Léger arc au-dessus des socles.
        position[1] += Math.sin(Math.PI * k) * Math.min(0.35, total * 0.08);
      }
      return { position, cible };
    },
  };
}
