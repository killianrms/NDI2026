// Page des salles.
import { SALLES } from '../salles/registre.js';
import { el } from './dom.js';
import { vitrines } from './vitrines.js';

export function pageMenu(chrono, base) {
  const ouvertes = SALLES.filter((s) => s.ouverte);
  return el(
    'div',
    { class: 'page large' },
    el('h1', { tabindex: '-1' }, 'Les salles du musée'),
    el('p', { class: 'chapeau' }, `Le musée compte ${ouvertes.length} salles. Chaque œuvre est marquée « Fait réel », avec sa source, ou « Découverte imaginée ».`),
    el('p', { class: 'boutons' },
      el('a', { class: 'bouton', href: '#/visite' }, 'Commencer la visite cinématique'),
      el('a', { class: 'bouton secondaire', href: '#/3d' }, 'Visite libre en 3D')),
    vitrines(ouvertes, base),
  );
}
