// Panneau d'Hubert : texte seul (aucun son), utilisable au clavier, jamais de vol de focus
// lors d'une intervention spontanée.
import { el } from '../ui/dom.js';
import { hibou } from './dessin.js';
import { FREQUENCES, conseiller, normaliserPreferences, peutIntervenir, repliqueClippy } from './logique.js';

const CLE = 'musee.hubert.2'; // nouvelle clé : Hubert est désormais silencieux par défaut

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

export function creerHubert({ conteneur, annonces, surAction }) {
  const preferences = normaliserPreferences(lire() ?? { silence: true }, { petitEcran: matchMedia('(max-width: 40rem)').matches });
  preferences.reduit = true; // toujours replié à l'arrivée : il ne parle que si on clique dessus
  let situation = 'accueil';
  let retrait = false; // rangé le temps d'une page plein écran
  let contexte = {};
  const dernieres = new Map(); // par situation : la fréquence limite les répétitions
  let nouveau = false;

  const texte = el('p', { class: 'hubert-texte' });
  const actions = el('div', { class: 'boutons' });
  const silence = el('input', { type: 'checkbox', id: 'hubert-silence' });
  const frequence = el(
    'select',
    { id: 'hubert-frequence' },
    ...Object.entries(FREQUENCES).map(([valeur, f]) => el('option', { value: valeur }, f.libelle)),
  );
  const reduire = el('button', { type: 'button', class: 'bouton secondaire' }, 'Réduire');
  const sobre = el('button', { type: 'button', class: 'bouton' }, 'Revenir au réglage sobre');
  const bandeauClippy = el('div', { class: 'hubert-clippy' },
    el('p', {}, 'Mode Clippy : Hubert en fait trop, exprès, comme les mascottes d’antan. Comparez avec le réglage sobre.'),
    sobre);
  let rangClippy = 0;
  let relance = 0;
  const panneau = el(
    'div',
    { class: 'hubert-panneau', id: 'hubert-panneau' },
    el('p', { class: 'hubert-nom' }, 'Hubert, hibou-guide de 2046'),
    bandeauClippy,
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
    const ferme = preferences.reduit || retrait;
    panneau.hidden = ferme;
    bouton.setAttribute('aria-expanded', String(!ferme));
    bouton.setAttribute(
      'aria-label',
      `${ferme ? 'Ouvrir' : 'Réduire'} Hubert, le hibou-guide (touche H)${nouveau ? ', un conseil vous attend' : ''}`,
    );
    pastille.hidden = !nouveau;
    silence.checked = preferences.silence;
    frequence.value = preferences.frequence;
    bandeauClippy.hidden = !enClippy();
    document.body.classList.toggle('hubert-ouvert', !ferme);
    document.body.classList.toggle('hubert-mode-clippy', enClippy());
  }

  const enClippy = () => preferences.frequence === 'clippy';

  /** Mode Clippy : une relance toutes les 20 s, panneau rouvert d'office (sans jamais prendre le focus). */
  function relancer() {
    clearInterval(relance);
    if (!enClippy()) return;
    relance = setInterval(() => {
      if (retrait || !enClippy()) return;
      texte.textContent = repliqueClippy(rangClippy++);
      actions.replaceChildren(...boutonsPour([{ id: 'clippy-oui', libelle: 'Oui, aidez-moi !' }, { id: 'clippy-non', libelle: 'Non merci' }]));
      preferences.reduit = false;
      nouveau = false;
      annonces.textContent = `Hubert : ${texte.textContent}`;
      dessiner();
    }, FREQUENCES.clippy.relance);
  }
  sobre.addEventListener('click', () => {
    preferences.frequence = 'parfois';
    ecrire(preferences);
    relancer();
    remplir();
    dessiner();
    frequence.focus();
  });

  function boutonsPour(liste) {
    return liste.map((a) => {
      const b = el('button', { type: 'button', class: 'bouton', 'data-action': a.id }, a.libelle);
      b.addEventListener('click', () => {
        // Réponses du mode Clippy : quoi qu'on réponde, il insiste.
        if (a.id === 'clippy-oui') texte.textContent = 'Super ! Je ne sais pas encore comment, mais je reviens dans vingt secondes.';
        else if (a.id === 'clippy-non') texte.textContent = 'Très bien ! Je vous redemande dans vingt secondes, au cas où vous changeriez d’avis.';
        else surAction(a.id);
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

  const ferme = () => preferences.reduit || retrait;

  function ouvrir(reduit) {
    retrait = false;
    preferences.reduit = reduit;
    if (!reduit) nouveau = false;
    ecrire(preferences);
    dessiner();
  }

  bouton.addEventListener('click', () => ouvrir(!ferme()));
  reduire.addEventListener('click', () => {
    ouvrir(true);
    bouton.focus();
  });
  conteneur.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape' || ferme()) return;
    e.preventDefault();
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
  });
  frequence.addEventListener('change', () => {
    preferences.frequence = frequence.value;
    ecrire(preferences);
    relancer();
    dessiner();
  });

  dessiner();
  relancer();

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
      // Mode Clippy : il s'ouvre d'office. Sinon, réduit, il reste réduit : une pastille signale le conseil.
      if (enClippy() && !retrait) preferences.reduit = false;
      nouveau = ferme();
      annonces.textContent = ferme() ? 'Hubert a un conseil pour vous (touche H).' : `Hubert : ${texte.textContent}`;
      dessiner();
      return true;
    },
    /** Appel au clavier (touche H). */
    appeler() {
      if (!ferme() && conteneur.contains(document.activeElement)) {
        ouvrir(true);
        bouton.focus();
        return;
      }
      ouvrir(false);
      (actions.querySelector('button') ?? reduire).focus();
    },
    /** Clic sur Hubert en 3D : il parle sans prendre le focus (la visite garde la main). */
    parler() {
      ouvrir(false);
      annonces.textContent = `Hubert : ${texte.textContent}`;
    },
    retirer(valeur) {
      retrait = valeur;
      dessiner();
    },
    delaiImmobile: () => FREQUENCES[preferences.frequence].immobile,
  };
}
