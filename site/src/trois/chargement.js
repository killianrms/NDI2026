// Logique de l'écran de chargement de la visite 3D (fonction pure, testée).

export const DELAI_BOUTON = 8_000; // ms avant de proposer « Entrer maintenant »
export const DELAI_MAX = 25_000; // ms au bout desquelles on entre quoi qu'il arrive

/**
 * @param {object} e
 * @param {number} e.total nombre de salles
 * @param {boolean} e.hall hall chargé et rendu une fois
 * @param {number} e.pretes salles chargées et rendues une fois
 * @param {number} e.echecs salles en échec : elles ne retiennent pas le visiteur
 * @param {number} e.ecoule millisecondes depuis l'affichage de l'écran
 * @param {boolean} [e.force] le visiteur a demandé à entrer
 */
export function etatChargement({ total, hall, pretes, echecs, ecoule, force = false }) {
  const complet = hall && pretes + echecs >= total;
  // Sans le hall, il n'y a rien à montrer : ni le bouton ni le délai ne font entrer.
  const fini = complet || (hall && (force || ecoule >= DELAI_MAX));
  return {
    progression: Math.min(1, ((hall ? 1 : 0) + pretes + echecs) / (total + 1)),
    fini,
    bouton: !fini && ecoule >= DELAI_BOUTON,
  };
}
