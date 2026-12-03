import { el } from './dom.js';

export function pageFin(chrono, reprendre) {
  const bouton = el('button', { type: 'button', class: 'bouton' }, 'Continuer sans chrono');
  bouton.addEventListener('click', () => {
    chrono.definir(true);
    reprendre();
  });
  return el(
    'div',
    { class: 'page fermeture' },
    el('p', { class: 'surtitre' }, '8 h 01'),
    el('h1', { tabindex: '-1' }, 'La visite est terminée'),
    el('p', { class: 'chapeau' }, 'Le compte à rebours de 8 h 01 est arrivé à zéro : le musée ferme ses portes. Merci de votre visite.'),
    el('p', {}, bouton),
  );
}
