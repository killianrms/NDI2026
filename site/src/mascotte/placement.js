// Choix de la place d'Hubert d'après l'écran : il ne doit cacher ni un cartel ni l'œuvre regardée,
// ni sortir du champ. Logique pure, sans Three.js. Rectangles en pixels : { x0, y0, x1, y1 }.

/** Parts tolérées avant de juger qu'une place gêne. */
export const TOLERE = { cartel: 0.03, oeuvre: 0.1, hors: 0.08 };
/** Durée minimale (s) à une place de repli avant de revenir à une place préférée. */
export const ATTENTE_RETOUR = 1.2;
/** Gain de coût nécessaire pour changer de place quand aucune ne convient. */
const GAIN = 0.15;
/** Marge (part de la taille d'Hubert) exigée pour revenir à une place préférée : évite les allers-retours. */
const MARGE = 0.2;

const aire = (r) => Math.max(0, r.x1 - r.x0) * Math.max(0, r.y1 - r.y0);
const commun = (a, b) => Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0))
  * Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0));

/** Recouvrement de deux rectangles, rapporté au plus petit : 1 si l'un cache entièrement l'autre. */
export function recouvrement(a, b) {
  if (!a || !b) return 0;
  const petit = Math.min(aire(a), aire(b));
  return petit > 0 ? commun(a, b) / petit : 0;
}

const gonfler = (r, k) => {
  const d = (r.x1 - r.x0) * k;
  return { x0: r.x0 - d, y0: r.y0 - d, x1: r.x1 + d, y1: r.y1 + d };
};

/**
 * Note d'une place.
 * @param {object|null} hibou rectangle d'Hubert (null : derrière la caméra)
 * @param {{cartels?: object[], oeuvres?: object[], champ: object}} ecran `champ` : zone libre de l'écran
 * @returns {{cout: number, valide: boolean}}
 */
export function noter(hibou, { cartels = [], oeuvres = [], champ }) {
  if (!hibou) return { cout: 10, valide: false };
  const pire = (zones) => zones.reduce((m, z) => Math.max(m, recouvrement(hibou, z)), 0);
  const cartel = pire(cartels);
  const oeuvre = pire(oeuvres);
  const hors = 1 - commun(hibou, champ) / (aire(hibou) || 1);
  return {
    cout: 4 * cartel + oeuvre + 5 * hors,
    valide: cartel <= TOLERE.cartel && oeuvre <= TOLERE.oeuvre && hors <= TOLERE.hors,
  };
}

/**
 * Choix parmi des places rangées par préférence, avec hystérésis.
 * @param {(object|null)[]} rects rectangle d'Hubert à chaque place
 * @param {object} ecran voir `noter`
 * @param {{choix: number, depuis: number}|null} etat résultat précédent
 * @param {number} dt secondes écoulées
 * @returns {{choix: number, depuis: number}}
 */
export function choisirPlace(rects, ecran, etat = null, dt = 0) {
  const notes = rects.map((r) => noter(r, ecran));
  const premiere = notes.findIndex((n) => n.valide);
  let moindre = 0;
  notes.forEach((n, i) => {
    if (n.cout < notes[moindre].cout - 1e-9) moindre = i;
  });
  const ideal = premiere >= 0 ? premiere : moindre;
  const actuel = etat && notes[etat.choix];
  if (!actuel) return { choix: ideal, depuis: 0 };
  const depuis = etat.depuis + dt;
  const garder = { choix: etat.choix, depuis };
  if (actuel.valide) {
    if (depuis < ATTENTE_RETOUR) return garder;
    const mieux = rects.findIndex((r, i) => i < etat.choix && r && noter(gonfler(r, MARGE), ecran).valide);
    return mieux >= 0 ? { choix: mieux, depuis: 0 } : garder;
  }
  if (premiere >= 0) return { choix: premiere, depuis: 0 };
  return notes[moindre].cout < actuel.cout - GAIN ? { choix: moindre, depuis: 0 } : garder;
}

/**
 * Places à l'écran pendant l'examen, après la place habituelle : droite, gauche, plus haut, puis plus petit.
 * @param {object} champ zone libre
 * @param {number} r demi-taille d'Hubert à l'écran
 * @param {{x: number, y: number}} habituelle centre à la place habituelle
 * @returns {{x: number, y: number, echelle: number}[]}
 */
export function placesExamen(champ, r, habituelle) {
  const places = [{ ...habituelle, echelle: 1 }];
  const largeur = champ.x1 - champ.x0;
  const hauteur = champ.y1 - champ.y0;
  for (const echelle of [1, 0.65, 0.45]) {
    const d = r * echelle * 1.1;
    const droite = champ.x1 - d;
    const gauche = champ.x0 + d;
    const haut = champ.y0 + d;
    const milieu = champ.y0 + hauteur * 0.45;
    const bas = champ.y1 - d;
    for (const [x, y] of [
      [droite, milieu], [gauche, milieu], [droite, haut], [gauche, haut], [droite, bas], [gauche, bas],
      [champ.x0 + largeur * 0.72, haut], [champ.x0 + largeur * 0.28, haut], [champ.x0 + largeur / 2, haut],
    ]) places.push({ x, y, echelle });
  }
  return places;
}
