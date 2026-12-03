// Page des salles et réglage du chrono.
import { SALLES } from '../salles/registre.js';
import { el } from './dom.js';
import { vitrines } from './vitrines.js';

export function reglageChrono(chrono) {
  // Plusieurs exemplaires peuvent coexister : l'étiquette entoure la case.
  const caseACocher = el('input', { type: 'checkbox', 'data-sans-chrono': true });
  caseACocher.checked = chrono.estDesactive();
  caseACocher.addEventListener('change', () => chrono.definir(caseACocher.checked));
  return el('label', { class: 'reglage' }, caseACocher, el('span', {}, 'Désactiver le chrono (visite sans limite de temps)'));
}

export function pageMenu(chrono, base) {
  const ouvertes = SALLES.filter((s) => s.ouverte);
  return el(
    'div',
    { class: 'page large' },
    el('p', { class: 'surtitre' }, 'Les collections'),
    el('h1', { tabindex: '-1' }, 'Les salles du musée'),
    el('p', { class: 'chapeau' }, `Le musée compte ${ouvertes.length} salles. Chaque œuvre est marquée « Fait réel », avec sa source, ou « Découverte imaginée ».`),
    el('p', { class: 'boutons' },
      el('a', { class: 'bouton', href: '#/visite' }, 'Commencer la visite cinématique'),
      el('a', { class: 'bouton secondaire', href: '#/3d' }, 'Visite libre en 3D')),
    vitrines(ouvertes, base),
    reglageChrono(chrono),
  );
}
