// Panneau d'Hubert : texte seul (aucun son), utilisable au clavier, jamais de vol de focus
// lors d'une intervention spontanée.
import { el } from '../ui/dom.js';
import { hibou } from './dessin.js';
import { FREQUENCES, conseiller, normaliserPreferences, peutIntervenir } from './logique.js';

const CLE = 'musee.hubert';

function lire() {
  try {
    return JSON.parse(localStorage.getItem(CLE));
  } catch {
    return null;
  }
}

function ecrire(preferences) {
  try {
    localStorage.setItem(CLE, JSON.stringify(preferences));
  } catch {
    /* stockage indisponible : le réglage vaut pour cette page */
  }
}

export function creerHubert({ conteneur, annonces, emplacementFiche, surAction }) {
  const preferences = normaliserPreferences(lire(), { petitEcran: matchMedia('(max-width: 40rem)').matches });
  let situation = 'accueil';
  let contexte = {};
  const dernieres = new Map(); // par situation : la fréquence limite les répétitions
  let nouveau = false;
  let fiche = null; // contexte de la fiche ouverte

  const texte = el('p', { class: 'hubert-texte' });
  const actions = el('div', { class: 'boutons' });
  const silence = el('input', { type: 'checkbox', id: 'hubert-silence' });
  const frequence = el(
    'select',
    { id: 'hubert-frequence' },
    ...Object.entries(FREQUENCES).map(([valeur, f]) => el('option', { value: valeur }, f.libelle)),
  );
  const reduire = el('button', { type: 'button', class: 'bouton secondaire' }, 'Réduire');
  const panneau = el(
    'div',
    { class: 'hubert-panneau', id: 'hubert-panneau' },
    el('p', { class: 'hubert-nom' }, 'Hubert, hibou-guide de 2046'),
    texte,
    actions,
    el(
      'details',
      {},
      el('summary', {}, 'Réglages d’Hubert'),
      el('label', { class: 'reglage' }, silence, 'Silence : Hubert ne parle que si on l’appelle'),
      el('label', { for: 'hubert-frequence' }, 'Fréquence des interventions '),
      frequence,
    ),
    reduire,
  );
  const pastille = el('span', { class: 'pastille', 'aria-hidden': 'true' }, '!');
  const bouton = el('button', { type: 'button', class: 'hubert-bouton', 'aria-controls': 'hubert-panneau' }, hibou(), pastille);
  conteneur.append(panneau, bouton);

  function dessiner() {
    panneau.hidden = preferences.reduit;
    bouton.setAttribute('aria-expanded', String(!preferences.reduit));
    bouton.setAttribute(
      'aria-label',
      `${preferences.reduit ? 'Ouvrir' : 'Réduire'} Hubert, le hibou-guide (touche H)${nouveau ? ', un conseil vous attend' : ''}`,
    );
    pastille.hidden = !nouveau;
    silence.checked = preferences.silence;
    frequence.value = preferences.frequence;
    document.body.classList.toggle('hubert-ouvert', !preferences.reduit);
  }

  function boutonsPour(liste, avant) {
    return liste.map((a) => {
      const b = el('button', { type: 'button', class: 'bouton', 'data-action': a.id }, a.libelle);
      b.addEventListener('click', () => {
        avant?.();
        surAction(a.id);
      });
      return b;
    });
  }

  function remplir() {
    const c = conseiller(situation, contexte);
    texte.textContent = c.texte;
    const focusInterne = actions.contains(document.activeElement);
    actions.replaceChildren(...boutonsPour(c.actions));
    if (focusInterne) bouton.focus({ preventScroll: true });
  }

  function ouvrir(reduit) {
    preferences.reduit = reduit;
    if (!reduit) nouveau = false;
    ecrire(preferences);
    dessiner();
  }

  bouton.addEventListener('click', () => ouvrir(!preferences.reduit));
  reduire.addEventListener('click', () => {
    ouvrir(true);
    bouton.focus();
  });
  conteneur.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || preferences.reduit) return;
    ouvrir(true);
    bouton.focus();
  });
  silence.addEventListener('change', () => {
    preferences.silence = silence.checked;
    if (preferences.silence) {
      nouveau = false;
      annonces.textContent = '';
    }
    ecrire(preferences);
    dessiner();
    dessinerFiche();
  });
  frequence.addEventListener('change', () => {
    preferences.frequence = frequence.value;
    ecrire(preferences);
  });

  // Dans la fiche (fenêtre modale, le panneau principal y est inaccessible).
  function dessinerFiche(demande = false) {
    if (!fiche) return;
    const c = conseiller('fiche', fiche.contexte);
    if (!demande && (preferences.silence || preferences.reduit)) {
      const appeler = el('button', { type: 'button', class: 'bouton secondaire' }, 'Demander conseil à Hubert');
      appeler.addEventListener('click', () => {
        dessinerFiche(true);
        emplacementFiche.querySelector('p').focus();
      });
      emplacementFiche.replaceChildren(appeler);
      return;
    }
    emplacementFiche.replaceChildren(
      el('div', { class: 'hubert-fiche' }, hibou(),
        el('div', {},
          el('p', { tabindex: '-1' }, `Hubert : ${c.texte}`),
          el('div', { class: 'boutons' }, ...boutonsPour(c.actions, fiche.fermer)),
        ),
      ),
    );
  }

  dessiner();

  return {
    /** Changement de page : le conseil affiché suit le visiteur. */
    situer(nom, c = {}) {
      situation = nom;
      contexte = c;
      nouveau = false;
      remplir();
      dessiner();
    },
    /** Intervention spontanée. Renvoie true si Hubert s'est manifesté. */
    intervenir(nom, c = {}, { urgent = false } = {}) {
      const maintenant = performance.now();
      if (!peutIntervenir(preferences, dernieres.get(nom) ?? -Infinity, maintenant, urgent)) return false;
      dernieres.set(nom, maintenant);
      situation = nom;
      contexte = c;
      remplir();
      // Réduit, il reste réduit : une pastille signale le conseil.
      nouveau = preferences.reduit;
      annonces.textContent = preferences.reduit ? 'Hubert a un conseil pour vous (touche H).' : `Hubert : ${texte.textContent}`;
      dessiner();
      return true;
    },
    /** Appel au clavier (touche H). */
    appeler() {
      if (!preferences.reduit && conteneur.contains(document.activeElement)) {
        ouvrir(true);
        bouton.focus();
        return;
      }
      ouvrir(false);
      (actions.querySelector('button') ?? reduire).focus();
    },
    ficheOuverte(c, fermer) {
      fiche = { contexte: c, fermer };
      dessinerFiche();
    },
    delaiImmobile: () => FREQUENCES[preferences.frequence].immobile,
  };
}
