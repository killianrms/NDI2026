import { el } from './dom.js';

function carte(adresse, titre, texte) {
  return el('li', {}, el('a', { class: 'carte', href: adresse }, el('strong', {}, titre), el('span', {}, texte)));
}

export function pageAccueil() {
  return el(
    'div',
    { class: 'page' },
    el('h1', { tabindex: '-1' }, 'Musée des réussites de l’Humanité'),
    el('p', { class: 'chapeau' }, 'Un voyage vers 2046, ouvert et accessible à tous. Choisissez votre visite.'),
    el(
      'ul',
      { class: 'choix' },
      carte('#/3d', 'Visite en 3D', 'Marchez de salle en salle et examinez les œuvres : clavier, souris ou écran tactile.'),
      carte('#/accessible', 'Visite accessible',
        'Parcourez les salles par menu, sans 3D, au clavier ou avec un lecteur d’écran.'),
    ),
  );
}
