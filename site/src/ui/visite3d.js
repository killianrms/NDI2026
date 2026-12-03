import { SALLES } from '../salles/registre.js';
import { el } from './dom.js';

/** Liste des salles, utilisable au clavier (touche M) et au toucher. */
function menuSalles(courante) {
  const resume = el('summary', {}, 'Changer de salle (M)');
  const menu = el(
    'details',
    { class: 'salles-3d' },
    resume,
    el(
      'nav',
      { 'aria-label': 'Salles du musée' },
      el(
        'ol',
        {},
        ...SALLES.filter((s) => s.ouverte).map((s) =>
          el('li', {}, el('a', { href: `#/3d/${s.id}`, 'aria-current': s.id === courante.id ? 'page' : undefined }, s.nom)),
        ),
      ),
    ),
  );
  menu.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || !menu.open) return;
    menu.open = false;
    resume.focus();
  });
  menu.addEventListener('click', (e) => {
    if (e.target.closest('a')) menu.open = false;
  });
  return menu;
}

const touche = (code, symbole, libelle, classe) =>
  el('button', { type: 'button', class: `touche ${classe}`, 'data-touche': code, 'aria-label': libelle }, symbole);

export function pageVisite3d(salle) {
  return el(
    'div',
    { class: 'visite' },
    el(
      'div',
      { class: 'bandeau' },
      el('h1', { tabindex: '-1' }, salle.nom),
      el('a', { href: '#/' }, 'Accueil'),
      el('a', { href: `#/accessible/${salle.id}` }, 'Visite accessible'),
      salle.enquete ? el('a', { href: `#/enquete/${salle.id}` }, 'Enquête') : null,
      menuSalles(salle),
    ),
    el('div', { class: 'viseur', 'data-viseur': true, 'aria-hidden': 'true' }),
    el('p', { class: 'invite', 'data-invite': true, role: 'status' }),
    el(
      'p',
      { class: 'aide' },
      'Cliquez dans la salle pour regarder à la souris (Échap pour la libérer). ZQSD, WASD ou flèches haut et bas pour marcher, flèches gauche et droite pour tourner, E pour examiner ou franchir une porte, M pour les salles.',
    ),
    el(
      'div',
      { class: 'commandes', role: 'group', 'aria-label': 'Commandes de déplacement' },
      touche('ArrowLeft', '⟲', 'Tourner à gauche', 'tg'),
      touche('ArrowUp', '▲', 'Avancer', 'haut'),
      touche('ArrowRight', '⟳', 'Tourner à droite', 'td'),
      touche('KeyA', '◀', 'Pas à gauche', 'g'),
      touche('ArrowDown', '▼', 'Reculer', 'bas'),
      touche('KeyD', '▶', 'Pas à droite', 'd'),
    ),
    el('button', { type: 'button', class: 'bouton examiner', 'data-examiner': true, disabled: true }, 'Examiner l’œuvre'),
    el('p', { class: 'etat', 'data-etat': true, role: 'status' }, 'Chargement de la salle…'),
  );
}
