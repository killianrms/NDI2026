import { SALLES } from '../salles/registre.js';
import { el } from './dom.js';

export function reglageChrono(chrono) {
  const caseACocher = el('input', { type: 'checkbox', id: 'sans-chrono' });
  caseACocher.checked = chrono.estDesactive();
  caseACocher.addEventListener('change', () => chrono.definir(caseACocher.checked));
  return el(
    'div',
    { class: 'reglage' },
    caseACocher,
    el('label', { for: 'sans-chrono' }, 'Désactiver le chrono (visite sans limite de temps)'),
  );
}

function entree(salle) {
  const contenu = [
    el('strong', {}, salle.nom),
    el('span', {}, `${salle.theme}. ${salle.ouverte ? 'Salle ouverte.' : 'Ouverture bientôt.'}`),
  ];
  return el(
    'li',
    {},
    salle.ouverte
      ? el('a', { class: 'carte', href: `#/accessible/${salle.id}` }, ...contenu)
      : el('div', { class: 'carte fermee' }, ...contenu),
  );
}

const retour = (adresse, texte) => el('nav', { 'aria-label': 'Retour' }, el('a', { href: adresse }, texte));

export function pageMenu(chrono) {
  return el(
    'div',
    { class: 'page' },
    retour('#/', 'Retour à l’accueil'),
    el('h1', { tabindex: '-1' }, 'Visite accessible'),
    el('p', {}, `Le musée compte ${SALLES.length} salles. Les découvertes exposées sont imaginées.`),
    el('p', {}, el('a', { class: 'bouton', href: `#/accessible/${SALLES.find((x) => x.ouverte).id}` }, 'Commencer la visite guidée')),
    reglageChrono(chrono),
    el(
      'nav',
      { 'aria-labelledby': 'titre-salles' },
      el('h2', { id: 'titre-salles' }, 'Les salles'),
      el('ol', { class: 'salles' }, ...SALLES.map(entree)),
    ),
  );
}
