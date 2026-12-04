// Page introuvable : la bille est tombée sur le zéro. Liens vers les vraies entrées du musée.
import { el } from './dom.js';

export function pageIntrouvable(adresse) {
  return el('div', { class: 'page fermeture introuvable' },
    el('p', { class: 'introuvable-zero', 'aria-hidden': 'true' }, '0'),
    el('h1', { tabindex: '-1' }, 'Rien ne va plus'),
    el('p', { class: 'chapeau' }, `La bille est tombée sur le zéro : l’adresse « ${adresse} » ne mène à aucune salle. La maison ne gagne rien cette fois, vos jetons sont intacts.`),
    el('div', { class: 'boutons' },
      el('a', { class: 'bouton', href: '#/' }, 'Revenir à l’accueil'),
      el('a', { class: 'bouton secondaire', href: '#/salles' }, 'Voir les salles'),
      el('a', { class: 'bouton secondaire', href: '#/jeux/pari' }, 'Fait réel ou imaginé ?')));
}
