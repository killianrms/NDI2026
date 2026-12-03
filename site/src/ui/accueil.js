import { SALLES } from '../salles/registre.js';
import { reglageChrono } from './accessible.js';
import { el, fleche } from './dom.js';
import { vitrines } from './vitrines.js';

function entree(adresse, rang, titre, texte, action, classe = '') {
  return el('li', {}, el('a', { class: `entree ${classe}`, href: adresse },
    el('span', { class: 'surtitre' }, rang),
    el('strong', {}, titre),
    el('span', { class: 'entree-texte' }, texte),
    el('span', { class: 'entree-action' }, action, fleche('droite')),
  ));
}

export function pageAccueil(chrono, base) {
  const ouvertes = SALLES.filter((s) => s.ouverte);
  return el(
    'div',
    { class: 'accueil' },
    el(
      'section',
      { class: 'fronton' },
      el('p', { class: 'surtitre' }, 'Collections de 2026 à 2046'),
      el('h1', { tabindex: '-1' }, 'Musée des réussites de l’Humanité'),
      el('p', { class: 'chapeau' }, 'Un voyage vers 2046, ouvert et accessible à tous. Faits réels de 2006 à 2026 et découvertes imaginées jusqu’en 2046.'),
      el(
        'ul',
        { class: 'entrees' },
        entree('#/visite', 'Parcours guidé', 'Visite cinématique',
          'La caméra vous mène d’œuvre en œuvre et les cartels se dévoilent. Clavier, toucher et lecteur d’écran.',
          'Commencer', 'principale'),
        entree('#/3d', 'À votre guise', 'Visite libre en 3D',
          'Marchez de salle en salle et examinez les œuvres : clavier, souris ou écran tactile.', 'Entrer'),
      ),
    ),
    el(
      'section',
      { class: 'page large', 'aria-labelledby': 'titre-collections' },
      el('h2', { id: 'titre-collections' }, `Les ${ouvertes.length} salles`),
      vitrines(ouvertes, base),
      reglageChrono(chrono),
    ),
  );
}
