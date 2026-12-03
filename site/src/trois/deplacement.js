// Corps du visiteur : accélération, freinage, course, saut, gravité, marches et sols en hauteur.
// Sans Three.js : testé sous Node.
import { deplacer } from './collisions.js';
import { MARCHE_MAX, creerSols } from './sols.js';

export const REGLAGES = {
  marche: 2.6, // m/s
  course: 5.4,
  acceleration: 12, // m/s², au sol
  freinage: 16,
  controleAir: 0.3, // part de l'accélération disponible en l'air
  gravite: 22, // m/s² (un peu plus que la réalité : sauts plus nets)
  saut: 5.4, // m/s, soit environ 0,65 m de hauteur
  rayon: 0.3,
  tete: 1.75, // hauteur du corps : une surface plus basse au-dessus des pieds bloque
  marcheMax: MARCHE_MAX,
  coyote: 0.1, // s pendant lesquelles un saut reste possible après avoir quitté le bord
};

// Un obstacle `col_*` ne bloque que s'il occupe la tranche du corps (au-dessus de 25 cm).
const MARCHE_COL = 0.25;

/** Obstacles qui comptent pour un visiteur dont les pieds reposent à la hauteur `niveau`. */
export function obstaclesA(obstacles, niveau = 0, tete = REGLAGES.tete) {
  return obstacles.filter((o) => o.bas === undefined || (o.haut > niveau + MARCHE_COL && o.bas < niveau + tete));
}

export function creerCorps(x, z, y = 0) {
  return { x, y, z, vx: 0, vz: 0, vy: 0, auSol: true, niveau: y, enLAir: 0, atterrissage: 0 };
}

const SOLS_VIDES = creerSols();

/**
 * Avance le corps d'un pas de temps.
 * @param {object} corps état modifié en place (voir creerCorps)
 * @param {{ dx: number, dz: number, course?: boolean, saut?: boolean }} entree direction voulue dans le monde (longueur ≤ 1)
 * @param {number} dt secondes
 * @param {{ obstacles: Array, sols?: ReturnType<typeof creerSols> }} monde
 * @returns {{ saute: boolean, atterri: boolean }}
 */
export function avancerCorps(corps, entree, dt, { obstacles, sols = SOLS_VIDES }, r = REGLAGES) {
  const evenements = { saute: false, atterri: false };
  if (dt <= 0) return evenements;
  const longueur = Math.hypot(entree.dx, entree.dz);
  const vitesse = entree.course ? r.course : r.marche;
  const cibleX = longueur > 1e-6 ? (entree.dx / Math.max(1, longueur)) * vitesse : 0;
  const cibleZ = longueur > 1e-6 ? (entree.dz / Math.max(1, longueur)) * vitesse : 0;

  // Accélération vers la vitesse voulue, freinage plus franc à l'arrêt.
  const taux = (longueur > 1e-6 ? r.acceleration : r.freinage) * (corps.auSol ? 1 : r.controleAir);
  const ecartX = cibleX - corps.vx;
  const ecartZ = cibleZ - corps.vz;
  const ecart = Math.hypot(ecartX, ecartZ);
  const pas = Math.min(ecart, taux * dt);
  if (ecart > 1e-9) {
    corps.vx += (ecartX / ecart) * pas;
    corps.vz += (ecartZ / ecart) * pas;
  }

  // Saut (un court délai reste permis après avoir quitté un bord).
  if (entree.saut && (corps.auSol || corps.enLAir < r.coyote) && corps.vy <= 0) {
    corps.vy = r.saut;
    corps.auSol = false;
    corps.enLAir = r.coyote;
    evenements.saute = true;
  }

  // Déplacement horizontal : collisions `col_*` au niveau des pieds, puis sols trop hauts.
  const murs = obstaclesA(obstacles, corps.niveau, r.tete);
  const depart = [corps.x, corps.z];
  let [nx, nz] = deplacer(depart, [corps.vx * dt, corps.vz * dt], murs, { rayon: r.rayon });
  const bloque = (x, z) => sols.obstrue(x, z, corps.niveau + r.marcheMax, corps.niveau + r.tete);
  if (bloque(nx, nz)) {
    // On glisse le long de l'obstacle sur un seul axe si possible.
    if (!bloque(nx, corps.z)) nz = corps.z;
    else if (!bloque(corps.x, nz)) nx = corps.x;
    else [nx, nz] = depart;
  }
  // La vitesse suit le déplacement réel : pas d'élan accumulé contre un mur.
  corps.vx = (nx - corps.x) / dt;
  corps.vz = (nz - corps.z) / dt;
  if (Math.hypot(corps.vx, corps.vz) > r.course * 1.05) {
    const k = (r.course * 1.05) / Math.hypot(corps.vx, corps.vz);
    corps.vx *= k;
    corps.vz *= k;
  }
  corps.x = nx;
  corps.z = nz;

  // Vertical. On cherche le sol sous le point le plus haut atteint pendant le pas :
  // aucune surface ne peut être traversée, même en tombant vite.
  if (corps.auSol) {
    const sol = sols.hauteur(nx, nz, corps.y + r.marcheMax);
    if (sol >= corps.y - r.marcheMax) {
      corps.y = sol; // monte la marche, ou descend la rampe sans décoller
      corps.niveau = sol;
      corps.vy = 0;
      corps.enLAir = 0;
    } else {
      corps.auSol = false;
      corps.enLAir = 0;
    }
  }
  if (!corps.auSol) {
    corps.enLAir += dt;
    const haut = corps.y;
    corps.vy -= r.gravite * dt;
    const ny = corps.y + corps.vy * dt;
    const sol = sols.hauteur(nx, nz, Math.max(haut, corps.niveau) + r.marcheMax);
    if (ny <= sol && corps.vy <= 0) {
      corps.y = sol;
      corps.niveau = sol;
      corps.atterrissage = -corps.vy;
      corps.vy = 0;
      corps.auSol = true;
      corps.enLAir = 0;
      evenements.atterri = true;
    } else {
      corps.y = Math.max(ny, sol);
      if (corps.vy <= 0 && corps.y === sol) corps.auSol = true;
    }
  }
  return evenements;
}
