// Molette, glissement et clavier traduits en « point de vue suivant ou précédent ». Sans navigateur.

const SEUIL = 40;

/** Un seul pas par geste, malgré l'inertie des pavés tactiles. Renvoie -1, 0 ou 1. */
export function creerMolette({ silence = 200, repos = 900 } = {}) {
  let dernier = -Infinity;
  let pasA = -Infinity;
  let cumul = 0;
  let verrou = false;
  return (delta, instant) => {
    if (instant - dernier > silence) {
      cumul = 0;
      verrou = false;
    }
    dernier = instant;
    // Molette tournée en continu : de grands crans après le temps de repos relancent.
    if (verrou && instant - pasA > repos && Math.abs(delta) >= SEUIL) {
      verrou = false;
      cumul = 0;
    }
    if (verrou) return 0;
    cumul += delta;
    if (Math.abs(cumul) < SEUIL) return 0;
    verrou = true;
    pasA = instant;
    return Math.sign(cumul);
  };
}

/** Glisser vers le haut ou la gauche avance. */
export function glissement(dx, dy, seuil = 50) {
  const d = Math.abs(dy) >= Math.abs(dx) ? dy : dx;
  return Math.abs(d) < seuil ? 0 : -Math.sign(d);
}

const TOUCHES = {
  ArrowDown: 1, ArrowRight: 1, PageDown: 1, ' ': 1,
  ArrowUp: -1, ArrowLeft: -1, PageUp: -1,
  Home: 'debut', End: 'fin',
};

export function touche(key, majuscule = false) {
  if (key === ' ' && majuscule) return -1;
  return TOUCHES[key] ?? 0;
}
