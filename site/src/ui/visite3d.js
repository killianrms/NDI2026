import { SALLES } from '../salles/registre.js';
import { boutonAnimations, el } from './dom.js';

/** Liste des salles, utilisable au clavier (touche M) et au toucher. */
function menuSalles() {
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
        ...[{ id: 'hall', nom: 'Hall central' }, ...SALLES.filter((s) => s.ouverte)].map((s) =>
          el('li', {}, el('a', { href: `#/3d/${s.id}`, 'data-salle': s.id }, s.nom)),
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

/** Bandeau et menu du lieu où se trouve le visiteur ; `salle` vaut null dans le hall. */
// Légende des touches : visible quelques secondes une fois la visite affichée, puis repliée.
const DUREE_LEGENDE = 8; // s

function legendeTouches(texte) {
  const resume = el('summary', {}, 'Touches');
  const boite = el('details', { class: 'aide' }, resume, el('p', {}, texte));
  boite.open = true;
  let vue = 0;
  const minuterie = setInterval(() => {
    // Ne compte pas pendant le chargement ni l'éveil, ni tant que la légende n'est pas à l'écran.
    if (!boite.isConnected || boite.closest('.en-eveil') || boite.parentElement.querySelector(':scope > .chargement')) return;
    if (boite.matches(':hover, :focus-within')) return;
    if (++vue < DUREE_LEGENDE) return;
    clearInterval(minuterie);
    boite.open = false;
  }, 1000);
  // Dès que le visiteur la manipule, elle reste comme il la met.
  resume.addEventListener('click', () => clearInterval(minuterie));
  const libelle = () => {
    resume.textContent = boite.open ? 'Fermer les touches' : 'Touches';
  };
  boite.addEventListener('toggle', libelle);
  libelle();
  return boite;
}

export function majVisite3d(vue, salle) {
  vue.querySelector('.bandeau h1').textContent = salle?.nom ?? 'Hall central';
  vue.querySelector('[data-accessible]').href = salle ? `#/visite/${salle.id}` : '#/visite';
  const enquete = vue.querySelector('[data-enquete]');
  enquete.hidden = !salle?.enquete;
  if (salle?.enquete) enquete.href = `#/enquete/${salle.id}`;
  for (const lien of vue.querySelectorAll('[data-salle]')) {
    if (lien.dataset.salle === (salle?.id ?? 'hall')) lien.setAttribute('aria-current', 'page');
    else lien.removeAttribute('aria-current');
  }
}

export function pageVisite3d(salle) {
  const vue = el(
    'div',
    { class: 'visite' },
    el(
      'div',
      { class: 'bandeau' },
      el('h1', { tabindex: '-1' }),
      el('a', { href: '#/' }, 'Accueil'),
      el('a', { href: '#/visite', 'data-accessible': true }, 'Visite cinématique'),
      el('a', { href: '#/', 'data-enquete': true }, 'Enquête'),
      menuSalles(),
      boutonAnimations('bouton-entete'),
      el(
        'label',
        { class: 'qualite' },
        'Qualité ',
        el(
          'select',
          { 'data-qualite': true },
          el('option', { value: 'auto' }, 'Automatique'),
          el('option', { value: 'elevee' }, 'Élevée'),
          el('option', { value: 'moyenne' }, 'Moyenne'),
          el('option', { value: 'basse' }, 'Basse'),
        ),
      ),
    ),
    el('div', { class: 'viseur', 'data-viseur': true, 'aria-hidden': 'true' }),
    el('p', { class: 'invite', 'data-invite': true, role: 'status' }),
    el('p', { class: 'hors-ecran', 'data-lieu': true, role: 'status' }),
    legendeTouches(
      'Cliquez dans la salle pour regarder à la souris (Échap pour la libérer). ZQSD, WASD ou flèches haut et bas pour marcher, Maj pour courir, Espace pour sauter, flèches gauche et droite pour tourner, V pour changer de vue, E pour examiner, M pour les salles. On passe d’une salle à l’autre en marchant, par le hall central.',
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
    el(
      'div',
      { class: 'actions', role: 'group', 'aria-label': 'Actions' },
      el('button', { type: 'button', class: 'touche action', 'data-action': 'courir', 'aria-pressed': 'false' }, 'Courir'),
      el('button', { type: 'button', class: 'touche action', 'data-action': 'sauter' }, 'Sauter'),
      el('button', { type: 'button', class: 'touche action', 'data-action': 'vue', 'aria-pressed': 'false', 'aria-label': 'Vue subjective' }, 'Vue'),
    ),
    el('button', { type: 'button', class: 'bouton examiner', 'data-examiner': true, disabled: true }, 'Examiner l’œuvre'),
    el('p', { class: 'etat', 'data-etat': true, role: 'status' }, 'Chargement de la salle…'),
  );
  majVisite3d(vue, salle);
  return vue;
}
