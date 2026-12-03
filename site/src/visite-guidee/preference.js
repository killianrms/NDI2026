// Animations réduites : réglage du système par défaut, choix du visiteur mémorisé ensuite.
const CLE = 'musee.animations';
let choix = null;

export function animationsReduites() {
  if (choix === null) {
    try {
      choix = localStorage.getItem(CLE);
    } catch {
      /* stockage indisponible */
    }
  }
  if (choix === 'reduites') return true;
  if (choix === 'completes') return false;
  return matchMedia('(prefers-reduced-motion: reduce)').matches;
}

export function reduireAnimations(reduites) {
  choix = reduites ? 'reduites' : 'completes';
  try {
    localStorage.setItem(CLE, choix);
  } catch {
    /* le choix vaut pour cette page */
  }
  appliquerAnimations();
}

/** La feuille de style coupe tout mouvement sous `html.calme` ; les boutons suivent. */
export function appliquerAnimations() {
  const calme = animationsReduites();
  document.documentElement.classList.toggle('calme', calme);
  for (const b of document.querySelectorAll('[data-reduire]')) b.setAttribute('aria-pressed', String(calme));
}
