// Trajet de la caméra d'un point de vue à l'autre, sans traverser les murs : d'une salle à
// l'autre, on passe par le sas et par le hall. Géométrie pure, déduite de la disposition.
import { GABARIT } from '../salles/disposition.js';
import { HALL, PLACES, lieuDe, versLocal, versMonde } from '../trois/plan-monde.js';

const HAUTEUR_SAS = 1.9;
const HAUTEUR_VOL = 2.5;
const AXE = (GABARIT.sas.minX + GABARIT.sas.maxX) / 2;
const MILIEU_OUVERTURE = (GABARIT.ouverture.minZ + GABARIT.ouverture.maxZ) / 2;

/** Points de passage [x, z] locaux, de l'intérieur de la salle vers le hall. */
const PASSAGE = [
  [GABARIT.interieur - 0.8, MILIEU_OUVERTURE],
  [AXE, MILIEU_OUVERTURE],
  [AXE, GABARIT.sortie + 0.4],
  [AXE, GABARIT.sortie - 1.4],
];

const point = (place, p) => {
  const [x, z] = versMonde(place, p);
  return [x, HAUTEUR_SAS, z];
};

/** Passages restant à franchir pour sortir d'une salle depuis cette position. */
function sortir(place, position) {
  const [x, z] = versLocal(place, [position[0], position[2]]);
  let debut = 0;
  if (x >= GABARIT.ouverture.x) debut = z > GABARIT.ouverture.minZ ? 1 : z > GABARIT.sortie + 0.4 ? 2 : 3;
  return PASSAGE.slice(debut).map((p) => point(place, p));
}

/** Points d'un trajet entre deux positions [x, y, z], extrémités comprises. */
export function itineraire(depart, arrivee) {
  const lieu = (p) => lieuDe([p[0], p[2]], HALL);
  const a = lieu(depart);
  const b = lieu(arrivee);
  if (a === b) {
    if (a === HALL) return [depart, arrivee];
    const dansSas = (p) => versLocal(PLACES[a], [p[0], p[2]])[0] >= GABARIT.ouverture.x;
    if (dansSas(depart) === dansSas(arrivee)) return [depart, arrivee];
    // Interrompu dans le sas : on repasse par l'ouverture.
    const passage = [point(PLACES[a], PASSAGE[0]), point(PLACES[a], PASSAGE[1])];
    return [depart, ...(dansSas(depart) ? passage.reverse() : passage), arrivee];
  }
  const aller = a === HALL ? [] : sortir(PLACES[a], depart);
  const retour = b === HALL ? [] : sortir(PLACES[b], arrivee).reverse();
  // D'une entrée à l'autre, on s'élève vers le centre du hall.
  const versCentre = (p) => [p[0] * 0.45, HAUTEUR_VOL, p[2] * 0.45];
  const vol = [];
  if (aller.length) vol.push(versCentre(aller.at(-1)));
  if (retour.length) vol.push(versCentre(retour[0]));
  return [depart, ...aller, ...vol, ...retour, arrivee];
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
