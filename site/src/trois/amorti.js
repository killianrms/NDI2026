// Amortissements indépendants de la fréquence d'images. Sans Three.js.

/** Part du chemin restant à parcourir pendant `dt` secondes, pour une raideur donnée (1/s). */
export const facteur = (dt, raideur) => 1 - Math.exp(-Math.max(0, dt) * raideur);

/** Rapproche `valeur` de `cible`. */
export const amortir = (valeur, cible, dt, raideur) => valeur + (cible - valeur) * facteur(dt, raideur);

/** Pour une distance à un mur : on se rapproche aussitôt, on s'éloigne en douceur. */
export const amortirSansTraverser = (valeur, possible, dt, raideur) =>
  possible < valeur || dt === 0 ? possible : amortir(valeur, possible, dt, raideur);

/** Raideurs de la visite libre (constante de temps = 1 / raideur). */
export const RAIDEURS = { regard: 28, clavier: 12, position: 30, hauteur: 18, epaule: 4 };
