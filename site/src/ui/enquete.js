import {
  DECISIONS, comparer, consigner, ecrireJournal, etatResultat, lireJournal, rejouer,
} from '../enquete/logique.js';
import { el } from './dom.js';

function tableau(legende, entetes, lignes) {
  return el(
    'div',
    { class: 'defilement', role: 'region', 'aria-label': legende, tabindex: '0' },
    el(
      'table',
      {},
      el('caption', {}, legende),
      el('thead', {}, el('tr', {}, ...entetes.map((t) => el('th', { scope: 'col' }, t)))),
      el(
        'tbody',
        {},
        ...lignes.map(([premiere, ...autres]) =>
          el('tr', {}, el('th', { scope: 'row' }, premiere), ...autres.map((t) => el('td', {}, String(t)))),
        ),
      ),
    ),
  );
}

/** Encadré affiché dans la salle : état du registre et lien vers l'enquête. */
export function encartEnquete(salle) {
  if (!salle.enquete) return null;
  const { valeur, statut } = etatResultat(salle.enquete.fiches, lireJournal(salle.id));
  return el(
    'section',
    { class: 'oeuvre', 'aria-labelledby': 'titre-encart' },
    el('h2', { id: 'titre-encart' }, `Souvenirs qui s’effacent : ${salle.enquete.titre}`),
    el('p', {}, `${salle.enquete.resultat} : ${valeur}. État : ${statut}.`),
    el('p', {}, el('a', { href: `#/enquete/${salle.id}` }, 'Mener l’enquête sur ce résultat')),
  );
}

export function pageEnquete(salle, { surChangement = () => {} } = {}) {
  const { enquete } = salle;
  const etapes = rejouer(enquete.fiches);
  const bilan = comparer(enquete.fiches);
  let journal = lireJournal(salle.id);
  let revelees = journal.length ? etapes.length : 0;

  const resultat = el('p', { class: 'resultat', role: 'status' });
  const liste = el('ol', { class: 'etapes', 'aria-live': 'polite' });
  const suivante = el('button', { type: 'button', class: 'bouton' });
  const tout = el('button', { type: 'button', class: 'bouton secondaire' }, 'Tout afficher');
  const suite = el('div', {});
  const historique = el('div', {});
  const titreJournal = el('h2', { tabindex: '-1' }, 'Journal des décisions');

  function afficherResultat() {
    const { valeur, statut } = etatResultat(enquete.fiches, journal);
    resultat.textContent = `${enquete.resultat} : ${valeur}. État : ${statut}.`;
  }

  function ligneEtape({ fiche, doublonDe, initial, corrige }) {
    const constat = doublonDe
      ? `Doublon de la fiche ${doublonDe} : le calcul affiché ajoute 1, la règle n’ajoute rien.`
      : 'Nouvelle découverte : les deux calculs ajoutent 1.';
    return el(
      'li',
      { class: doublonDe ? 'ecart' : undefined },
      `Fiche ${fiche.ref}, « ${fiche.titre} » (${fiche.annee}). ${constat} Calcul affiché : ${initial}. Calcul selon la règle : ${corrige}.`,
    );
  }

  function afficherEtapes() {
    // On ajoute sans recréer les lignes : seules les nouvelles sont annoncées.
    while (liste.children.length < revelees) liste.append(ligneEtape(etapes[liste.children.length]));
    const fini = revelees >= etapes.length;
    suivante.textContent = revelees === 0 ? 'Rejouer le calcul' : fini ? 'Recommencer le calcul' : 'Étape suivante';
    tout.hidden = fini;
    if (fini && !suite.children.length) suite.append(comparaison(), formulaire());
  }

  suivante.addEventListener('click', () => {
    if (revelees >= etapes.length) {
      revelees = 0;
      liste.replaceChildren();
      suite.replaceChildren();
    } else revelees += 1;
    afficherEtapes();
    surChangement(revelees >= etapes.length);
  });
  tout.addEventListener('click', () => {
    revelees = etapes.length;
    afficherEtapes();
    suivante.focus();
    surChangement(true);
  });

  function comparaison() {
    const doublons = bilan.doublons.map((d) => `${d.ref} répète ${d.de}`).join(', ');
    return el(
      'section',
      { 'aria-labelledby': 'titre-comparaison' },
      el('h2', { id: 'titre-comparaison' }, '3. Comparer les résultats'),
      tableau('Résultat initial et résultat corrigé', ['Calcul', 'Résultat', 'Fiches comptées'], [
        ['Initial', bilan.initial, enquete.fiches.map((f) => f.ref).join(', ')],
        ['Corrigé', bilan.corrige, etapes.filter((e) => !e.doublonDe).map((e) => e.fiche.ref).join(', ')],
      ]),
      el('p', {}, `Écart : ${bilan.ecart}. Explication : ${doublons || 'aucun doublon'}.`),
    );
  }

  function formulaire() {
    const radios = Object.entries(DECISIONS).map(([valeur]) =>
      el(
        'label',
        { class: 'reglage' },
        el('input', { type: 'radio', name: 'choix', value: valeur }),
        valeur === 'acceptee' ? 'Accepter la correction' : 'Laisser l’anomalie à vérifier',
      ),
    );
    const motif = el('textarea', { id: 'motif', name: 'motif', rows: '3', maxlength: '500', 'aria-describedby': 'erreur-decision' });
    const erreur = el('p', { id: 'erreur-decision', class: 'erreur-saisie', role: 'alert' });
    const f = el(
      'form',
      { novalidate: true },
      el('h2', {}, '4. Décider'),
      el('fieldset', {}, el('legend', {}, 'Votre décision'), ...radios),
      el('label', { for: 'motif' }, 'Motif de votre choix (obligatoire)'),
      motif,
      erreur,
      el('button', { type: 'submit', class: 'bouton' }, 'Consigner ma décision'),
    );
    f.addEventListener('submit', (e) => {
      e.preventDefault();
      const choix = new FormData(f).get('choix');
      const issue = consigner(journal, enquete.fiches, { choix, motif: motif.value });
      motif.removeAttribute('aria-invalid');
      erreur.textContent = issue.erreur ?? '';
      if (issue.erreur) {
        if (issue.champ === 'motif') {
          motif.setAttribute('aria-invalid', 'true');
          motif.focus();
        } else f.querySelector('input').focus();
        return;
      }
      journal = issue.journal;
      const enregistre = ecrireJournal(salle.id, journal);
      f.reset();
      afficherResultat();
      afficherJournal(enregistre);
      titreJournal.focus();
      surChangement(true);
    });
    return f;
  }

  function afficherJournal(enregistre = true) {
    historique.replaceChildren(
      journal.length
        ? el(
            'ol',
            { class: 'journal' },
            ...journal.map((e) =>
              el(
                'li',
                {},
                el('strong', {}, DECISIONS[e.choix]),
                ` le ${new Date(e.date).toLocaleString('fr-FR')}. Résultat initial : ${e.initial}, résultat corrigé : ${e.corrige}. Motif : ${e.motif}`,
              ),
            ),
          )
        : el('p', {}, 'Aucune décision pour le moment.'),
      el(
        'p',
        { class: 'annee' },
        enregistre
          ? 'La dernière décision s’applique. Le journal est conservé sur cet appareil uniquement.'
          : 'Ce navigateur refuse l’enregistrement : le journal sera perdu au rechargement.',
      ),
    );
  }

  const page = el(
    'div',
    { class: 'page enquete' },
    el(
      'nav',
      { 'aria-label': 'Retour', class: 'retours' },
      el('a', { href: `#/visite/${salle.id}` }, 'Retour à la salle (visite cinématique)'),
      el('a', { href: `#/3d/${salle.id}` }, 'Retour à la salle en 3D'),
    ),
    el('h1', { tabindex: '-1' }, `Enquête : ${enquete.titre}`),
    el('p', { class: 'mention' }, 'Registre imaginé : seules les fiches des faits réels citent une vraie source.'),
    el('p', {}, `La salle « ${salle.nom} » expose ${salle.oeuvres.length} découvertes. Le total de son registre est-il juste ? Vérifiez.`),
    resultat,
    el('h2', {}, '1. Consulter les sources et la règle'),
    tableau('Fiches sources du registre', ['Fiche', 'Titre saisi', 'Année', 'Source', 'Remarque'],
      enquete.fiches.map((f) => [f.ref, f.titre, f.annee, f.source, f.note])),
    el('h3', {}, 'Règle'),
    el('p', {}, enquete.regle),
    el('h3', {}, 'Calcul actuel'),
    el('p', {}, enquete.calculInitial),
    el('h2', {}, '2. Rejouer l’incohérence'),
    el('p', { class: 'boutons' }, suivante, tout),
    liste,
    suite,
    titreJournal,
    historique,
  );
  afficherResultat();
  afficherEtapes();
  afficherJournal();
  return page;
}
