// Visite à plusieurs : ouvrir ou rejoindre un salon. Le panneau « Compagnons » prend ensuite le relais.
import { el } from '../../ui/dom.js';
import { arreter, demarrer, ecouter, etat, oublierDiscussion } from './compagnon.js';
import { nettoyer, normaliserCode, nouveauCode, TAILLE_PSEUDO } from './logique.js';
import { diagnostic } from './reseau.js';

const CLE_PSEUDO = 'musee-pseudo';

function lirePseudo() {
  try {
    return localStorage.getItem(CLE_PSEUDO) ?? '';
  } catch {
    return '';
  }
}

/** Bouton « Tester ma connexion » : résultat à comparer entre les deux appareils. */
function blocDiagnostic() {
  const sortie = el('ul', { class: 'ensemble-diagnostic', 'aria-live': 'polite' });
  const lancer = el('button', { type: 'button', class: 'bouton secondaire' }, 'Tester ma connexion');
  lancer.addEventListener('click', async () => {
    lancer.disabled = true;
    sortie.replaceChildren(el('li', {}, 'Test en cours (5 secondes)…'));
    const lignes = await diagnostic();
    sortie.replaceChildren(...lignes.map((l) => el('li', { class: l.ok ? 'ok' : 'ko' }, l.texte)));
    lancer.disabled = false;
  });
  return el('details', { class: 'ensemble-aide' },
    el('summary', {}, 'Vous ne vous voyez pas ?'),
    el('p', {}, 'Lancez le test sur chaque appareil, salon ouvert. Si une ligne est en rouge, c’est elle qui bloque.'),
    lancer, sortie);
}

export function pageEnsemble(codePropose) {
  const zone = el('div', { class: 'ensemble-zone' });
  // Hors de la zone redessinée : le résultat du test survit aux mises à jour du salon.
  const aide = blocDiagnostic();
  const page = el('div', { class: 'page ensemble' },
    el('h1', { tabindex: '-1' }, 'Visiter à plusieurs'),
    el('p', { class: 'chapeau' }, 'Parcourez le musée avec quelqu’un, chacun sur son écran. Vous voyez où est l’autre, vous pouvez le rejoindre ou le suivre, et vous discutez.'),
    zone,
    aide,
    el('section', { class: 'ensemble-comment', 'aria-labelledby': 'ensemble-comment' },
      el('h2', { id: 'ensemble-comment' }, 'Ce qui passe par où'),
      el('ul', {},
        el('li', {}, 'Vos navigateurs se parlent directement. Aucun serveur du musée ne voit vos messages ni votre parcours.'),
        el('li', {}, 'Pour se trouver, ils passent par des relais publics qui ne voient que des données chiffrées avec le code du salon.'),
        el('li', {}, 'La discussion est gardée dans votre navigateur seulement. Personne ne la conserve pour vous : effacez-la quand vous voulez.'),
        el('li', {}, 'Il n’y a pas de modérateur. Ne partagez le code qu’avec des personnes de confiance.'))));

  function rendre() {
    const e = etat();
    if (e) {
      const lien = `${location.origin}${location.pathname}#/ensemble/${e.code}`;
      const copier = el('button', { type: 'button', class: 'bouton' }, 'Copier le lien d’invitation');
      const retour = el('span', { class: 'ensemble-retour', role: 'status' });
      copier.addEventListener('click', () => navigator.clipboard?.writeText(lien)
        .then(() => (retour.textContent = 'Lien copié.'))
        .catch(() => (retour.textContent = `Copiez ce lien : ${lien}`)));
      const effacer = el('button', { type: 'button', class: 'bouton secondaire' }, 'Effacer la discussion de ce navigateur');
      effacer.addEventListener('click', oublierDiscussion);
      const quitter = el('button', { type: 'button', class: 'bouton secondaire' }, 'Quitter le salon');
      quitter.addEventListener('click', arreter);
      zone.replaceChildren(
        el('section', { class: 'ensemble-salon', 'aria-labelledby': 'ensemble-salon' },
          el('h2', { id: 'ensemble-salon' }, 'Votre salon'),
          el('p', { class: 'ensemble-code' }, e.code),
          el('p', {}, e.personnes.length
            ? `${e.personnes.map((p) => p.pseudo).join(', ')} visite avec vous.`
            : e.connecte ? 'En attente : donnez ce code ou le lien à la personne qui vous accompagne.' : 'Connexion en cours…'),
          el('div', { class: 'boutons' }, copier, retour),
          el('p', {}, 'Commencez la visite : le panneau Compagnons vous suit partout.'),
          el('div', { class: 'boutons' },
            el('a', { class: 'bouton', href: '#/3d' }, 'Visite libre en 3D'),
            el('a', { class: 'bouton secondaire', href: '#/visite' }, 'Visite cinématique')),
          el('div', { class: 'boutons ensemble-fin' }, effacer, quitter)));
      aide.hidden = false;
      return;
    }
    aide.hidden = true;
    const pseudo = el('input', { id: 'ensemble-pseudo', type: 'text', required: true, maxlength: String(TAILLE_PSEUDO), autocomplete: 'nickname', value: lirePseudo() });
    const code = el('input', { id: 'ensemble-code', type: 'text', autocomplete: 'off', spellcheck: 'false', placeholder: 'hibou-4821', value: codePropose ?? '' });
    const erreur = el('p', { class: 'ko', role: 'alert' });
    const ouvrir = el('button', { type: 'button', class: 'bouton' }, 'Ouvrir un salon');
    const rejoindreBouton = el('button', { type: 'submit', class: codePropose ? 'bouton' : 'bouton secondaire' }, 'Rejoindre ce salon');
    function lancer(valeurCode) {
      const nom = nettoyer(pseudo.value, TAILLE_PSEUDO);
      if (!nom) {
        erreur.textContent = 'Indiquez un prénom ou un pseudo : il s’affiche chez votre compagnon.';
        pseudo.focus();
        return;
      }
      const propre = normaliserCode(valeurCode);
      if (!propre) {
        erreur.textContent = 'Ce code n’est pas valable : il ressemble à hibou-4821.';
        code.focus();
        return;
      }
      try {
        localStorage.setItem('musee-pseudo', nom);
      } catch {
        // pseudo non mémorisé
      }
      demarrer(propre, nom);
    }
    ouvrir.addEventListener('click', () => lancer(nouveauCode()));
    const formulaire = el('form', { class: 'ensemble-formulaire' },
      el('label', { for: 'ensemble-pseudo' }, 'Votre prénom ou pseudo'), pseudo,
      el('div', { class: 'ensemble-choix' },
        el('section', { 'aria-labelledby': 'ensemble-nouveau' },
          el('h2', { id: 'ensemble-nouveau' }, 'Vous invitez'),
          el('p', {}, 'Le musée crée un code à donner à votre compagnon.'),
          ouvrir),
        el('section', { 'aria-labelledby': 'ensemble-invite' },
          el('h2', { id: 'ensemble-invite' }, 'On vous a invité'),
          el('label', { for: 'ensemble-code' }, 'Code reçu'), code,
          rejoindreBouton)),
      erreur);
    formulaire.addEventListener('submit', (e) => {
      e.preventDefault();
      lancer(code.value);
    });
    zone.replaceChildren(formulaire);
  }

  rendre();
  const desabonner = ecouter(rendre);
  // La page est retirée du DOM à la navigation suivante : on se désabonne à ce moment-là.
  new MutationObserver((_, obs) => {
    if (!page.isConnected) {
      desabonner();
      obs.disconnect();
    }
  }).observe(document.querySelector('main') ?? document.body, { childList: true });
  return page;
}
