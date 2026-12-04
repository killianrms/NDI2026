// Mission cyber de la Salle Forte : trois énigmes vérifiées une à une, puis le coffre se rouvre.
import { el } from '../../ui/dom.js';
import {
  COURRIEL, JOURNAL, LECONS, MISSION, REGISTRE, verifierCourriel, verifierJournal, verifierRegistre,
} from './logique.js';

export function pageCyber() {
  const etapes = [];
  const progres = el('p', { class: 'cyber-progres', role: 'status' });
  const fin = el('section', { class: 'cyber-fin', hidden: true, 'aria-labelledby': 'cyber-fin-titre' },
    el('h2', { id: 'cyber-fin-titre', tabindex: '-1' }, 'Coffre rouvert'),
    el('p', {}, 'Le Lien Neuronal 1 est retrouvé et rendu au registre. Les trois leçons de la nuit :'),
    el('ul', {}, ...LECONS.map((l) => el('li', {}, l))),
    el('p', {}, el('a', { href: '#/visite/salle-forte' }, 'Revenir à la Salle Forte')));

  function majProgres() {
    const faites = etapes.filter((e) => e.reussie).length;
    progres.textContent = `Failles trouvées : ${faites} sur ${etapes.length}.`;
    if (faites === etapes.length) {
      fin.hidden = false;
      fin.querySelector('h2').focus();
    }
  }

  function etape(numero, titre, contenu, verifier, categorie) {
    const retour = el('div', { class: 'cyber-retour', role: 'status' });
    const valider = el('button', { type: 'button', class: 'bouton' }, 'Vérifier');
    const bloc = el('section', { class: 'cyber-etape', 'aria-labelledby': `cyber-e${numero}` },
      el('h2', { id: `cyber-e${numero}` }, `Faille ${numero} sur 3 : ${titre}`),
      el('p', { class: 'cyber-categorie' }, `Catégorie : ${categorie}`), ...contenu,
      el('div', { class: 'boutons' }, valider), retour);
    const e = { reussie: false, bloc };
    valider.addEventListener('click', () => {
      const r = verifier(retour);
      if (r && !e.reussie) {
        e.reussie = true;
        bloc.classList.add('reussie');
        majProgres();
      }
    });
    etapes.push(e);
    return bloc;
  }

  // ------------------------------------------------ faille 1 : le courriel
  const cases = COURRIEL.elements.map((c) => {
    const entree = el('input', { type: 'checkbox', value: c.id });
    return { c, entree, ligne: el('label', { class: 'courriel-ligne' }, entree, el('span', {}, c.texte)) };
  });
  const e1 = etape(1, 'le courriel piégé', [
    el('p', {}, COURRIEL.intro),
    el('fieldset', { class: 'courriel' }, el('legend', {}, 'Le message reçu'), ...cases.map((x) => x.ligne)),
  ], (retour) => {
    const choisis = cases.filter((x) => x.entree.checked).map((x) => x.c.id);
    const r = verifierCourriel(choisis);
    retour.replaceChildren(
      el('p', { class: r.reussi ? 'ok' : 'ko' }, r.reussi
        ? 'Exact : les quatre pièges sont trouvés.'
        : `Pas encore : ${r.manques.length} piège${r.manques.length > 1 ? 's' : ''} oublié${r.manques.length > 1 ? 's' : ''}, ${r.exces.length} élément${r.exces.length > 1 ? 's' : ''} sélectionné${r.exces.length > 1 ? 's' : ''} à tort.`),
      ...(r.reussi ? [el('ul', {}, ...COURRIEL.elements.map((c) => el('li', {}, `${c.piege ? 'Piège' : 'Sans danger'} : ${c.explication}`)))] : []),
    );
    return r.reussi;
  }, COURRIEL.categorie);

  // ------------------------------------------------ faille 2 : le journal des badges
  const nomChoixJournal = 'cyber-journal';
  const e2 = etape(2, 'le code deviné', [
    el('p', {}, JOURNAL.intro),
    el('div', { class: 'defilement' }, el('table', {},
      el('caption', {}, 'Journal des badges, nuit du 3 au 4 décembre 2044'),
      el('thead', {}, el('tr', {}, ...['Heure', 'Porte', 'Badge', 'Résultat'].map((t) => el('th', { scope: 'col' }, t)))),
      el('tbody', {}, ...JOURNAL.lignes.map((l) => el('tr', {}, el('td', {}, l.heure), el('td', {}, l.porte), el('td', {}, l.badge), el('td', {}, l.resultat)))))),
    el('fieldset', {}, el('legend', {}, 'Badge utilisé par le voleur'),
      ...JOURNAL.choix.map((c) => el('label', { class: 'reglage' }, el('input', { type: 'radio', name: nomChoixJournal, value: c }), el('span', {}, c)))),
  ], (retour) => {
    const choix = document.querySelector(`input[name="${nomChoixJournal}"]:checked`)?.value;
    if (!choix) {
      retour.replaceChildren(el('p', { class: 'ko' }, 'Choisissez un badge.'));
      return false;
    }
    const r = verifierJournal(choix);
    retour.replaceChildren(el('p', { class: r.reussi ? 'ok' : 'ko' }, r.reussi ? `Exact. ${JOURNAL.explication}` : 'Non : regardez les essais refusés qui se suivent de près.'));
    return r.reussi;
  }, JOURNAL.categorie);

  // ------------------------------------------------ faille 3 : le registre de 2044
  const nomChoixRegistre = 'cyber-registre';
  const e3 = etape(3, REGISTRE.faille, [
    el('p', { class: 'mention' }, 'Faille imaginée'),
    el('p', {}, REGISTRE.intro),
    el('div', { class: 'defilement' }, el('table', {},
      el('caption', {}, 'Registre des œuvres, dernières transactions'),
      el('thead', {}, el('tr', {}, ...['Choix', 'Transaction', 'Œuvre', 'De', 'Vers', 'Numéro d’ordre', 'Signature'].map((t) => el('th', { scope: 'col' }, t)))),
      el('tbody', {}, ...REGISTRE.transactions.map((t) => el('tr', {},
        el('td', {}, el('input', { type: 'radio', name: nomChoixRegistre, value: t.id, 'aria-label': `Choisir ${t.id}` })),
        el('td', {}, t.id), el('td', {}, t.oeuvre), el('td', {}, t.de), el('td', {}, t.vers), el('td', {}, String(t.numero)),
        el('td', {}, t.signature)))))),
  ], (retour) => {
    const choix = document.querySelector(`input[name="${nomChoixRegistre}"]:checked`)?.value;
    if (!choix) {
      retour.replaceChildren(el('p', { class: 'ko' }, 'Choisissez une transaction.'));
      return false;
    }
    const r = verifierRegistre(choix);
    retour.replaceChildren(el('p', { class: r.reussi ? 'ok' : 'ko' }, r.reussi ? `Exact. ${REGISTRE.explication}` : 'Non : comparez les numéros d’ordre et les signatures.'));
    return r.reussi;
  }, REGISTRE.categorie);

  majProgres();
  return el('div', { class: 'page cyber' },
    el('h1', { tabindex: '-1' }, MISSION.titre),
    el('p', { class: 'chapeau' }, MISSION.recit),
    progres, e1, e2, e3, fin);
}
