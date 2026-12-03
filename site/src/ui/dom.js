import { animationsReduites, reduireAnimations } from '../visite-guidee/preference.js';

/** Crée un élément. Les textes passent par des nœuds texte, jamais par du HTML. */
export function el(balise, attributs = {}, ...enfants) {
  const noeud = document.createElement(balise);
  for (const [nom, valeur] of Object.entries(attributs)) {
    if (valeur === undefined || valeur === false || valeur === null) continue;
    noeud.setAttribute(nom, valeur === true ? '' : valeur);
  }
  noeud.append(...enfants.filter((e) => e !== null && e !== undefined && e !== false));
  return noeud;
}

/** Flèche dessinée en CSS, muette pour les lecteurs d'écran. */
export const fleche = (sens) => el('span', { class: `fleche ${sens}`, 'aria-hidden': 'true' });

/** Bascule « Réduire les animations », identique partout. */
export function boutonAnimations(classe = 'cine-bouton') {
  const b = el('button', { type: 'button', class: `${classe} bascule`, 'data-reduire': true }, 'Réduire les animations');
  b.setAttribute('aria-pressed', String(animationsReduites()));
  b.addEventListener('click', () => reduireAnimations(!animationsReduites()));
  return b;
}
