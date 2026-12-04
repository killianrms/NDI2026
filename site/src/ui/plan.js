// Plan cinématique d'une œuvre en visite libre : bandes noires et dialogue avec Hubert.
// La boîte de dialogue native gère le piège à focus, l'arrière-plan inerte et Échap.
import { hibou } from '../mascotte/dessin.js';
import { questions, repliques } from '../mascotte/dialogue.js';
import { MENTION_FICTION, mentionDe } from '../salles/registre.js';
import { animationsReduites } from '../visite-guidee/preference.js';
import { el, fleche } from './dom.js';

const CARACTERES_PAR_SECONDE = 55;
/** Œuvres qui sont des machines jouables : on y joue sur place, par-dessus la salle. */
const MACHINES = {
  oeuvre_bandit_manchot_solaire: { jeu: 'bandit', libelle: 'Tirer le levier de cette machine' },
  oeuvre_roulette_climatique: { jeu: 'roulette', libelle: 'Jouer à cette roulette' },
  oeuvre_pile_ou_face_martien: { jeu: 'piece', libelle: 'Lancer cette pièce' },
  oeuvre_blackjack_quantique: { jeu: 'blackjack', libelle: 'S’asseoir à cette table' },
  oeuvre_poker_transparent: { jeu: 'pari', libelle: 'Parier contre l’IA de la maison' },
};
/** Jeu proposé par défaut selon la salle. */
const JEUX_SALLE = {
  'salle-forte': { jeu: 'cyber', libelle: 'Lancer le Cyber Escape Challenge' },
  'casino-futur': { jeu: 'casino', libelle: 'Toutes les machines du casino' },
};

/** Jeux proposés dans la fiche d'une œuvre, le plus proche d'elle en premier. */
export function jeuxDe(oeuvre, salle) {
  const liste = [MACHINES[oeuvre?.id], JEUX_SALLE[salle?.id]].filter(Boolean);
  if (!liste.some((j) => j.jeu === 'pari')) liste.push({ jeu: 'pari', libelle: 'Fait réel ou imaginé ? Parier' });
  return liste;
}

export function creerPlan(dialogue, { surAction = () => {}, surJeu = () => {} } = {}) {
  let retour = null;
  let surFermeture = null;
  let lignes = [];
  let rang = 0;
  let frappe = 0;
  let image = 0;

  const titre = el('h2', { id: 'plan-titre' });
  const mention = el('p', { class: 'mention' }, MENTION_FICTION);
  const annee = el('span', { class: 'millesime' });
  const visible = el('p', { class: 'plan-replique', 'aria-hidden': 'true' });
  // Le texte entier est lu d'un coup, quel que soit le rythme de l'affichage.
  const lue = el('p', { class: 'hors-ecran', role: 'status' });
  const compteur = el('span', { class: 'plan-compteur' });
  const suite = el('button', { type: 'button', class: 'bouton', 'data-plan': 'suite', autofocus: true });
  const choix = el('div', { class: 'plan-choix', role: 'group', 'aria-label': 'Questions à Hubert' });
  const complet = el('div', {});
  const tout = el('details', { class: 'plan-complet' }, el('summary', {}, 'Texte complet de la fiche'), complet);
  const quitter = el('button', { type: 'button', class: 'bouton secondaire', 'data-plan': 'quitter' }, 'Quitter (Échap ou E)');

  dialogue.replaceChildren(
    el('div', { class: 'plan-bande haut' }, el('div', { class: 'plan-entete' }, titre, el('p', { class: 'meta' }, mention, annee))),
    el('div', { class: 'plan-bande bas' }),
    el('div', { class: 'plan-boite' },
      el('div', { class: 'plan-hibou' }, hibou(), el('span', {}, 'Hubert')),
      el('div', { class: 'plan-parole' },
        visible,
        lue,
        el('div', { class: 'plan-commandes' }, suite, compteur, quitter),
        choix,
        tout,
      ),
    ),
  );

  function arreterFrappe() {
    cancelAnimationFrame(image);
    image = 0;
  }

  /** Affiche une réplique lettre à lettre (d'un coup si les animations sont réduites). */
  function dire(texte) {
    arreterFrappe();
    lue.textContent = texte;
    if (animationsReduites()) {
      visible.textContent = texte;
      return;
    }
    const debut = performance.now();
    frappe = texte.length;
    const avancer = (instant) => {
      const n = Math.max(1, Math.round(((instant - debut) / 1000) * CARACTERES_PAR_SECONDE));
      visible.textContent = texte.slice(0, n);
      image = n < frappe ? requestAnimationFrame(avancer) : 0;
    };
    avancer(debut);
  }

  function montrer(i) {
    rang = i;
    dire(lignes[rang]);
    compteur.textContent = `${rang + 1} / ${lignes.length}`;
    const dernier = rang === lignes.length - 1;
    suite.replaceChildren(dernier ? 'Réécouter' : 'Suite', fleche('droite'));
    choix.classList.toggle('en-avant', dernier);
  }

  function avancer() {
    // Un premier appui termine la phrase en cours.
    if (image) {
      arreterFrappe();
      visible.textContent = lue.textContent;
      return;
    }
    montrer((rang + 1) % lignes.length);
  }

  suite.addEventListener('click', avancer);
  quitter.addEventListener('click', () => dialogue.close());
  dialogue.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.code === 'KeyE') {
      e.preventDefault();
      e.stopPropagation();
      if (!e.repeat) dialogue.close();
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      avancer();
    }
  });
  dialogue.addEventListener('close', () => {
    arreterFrappe();
    const fin = surFermeture;
    surFermeture = null;
    fin?.();
    if (retour?.isConnected) retour.focus({ preventScroll: true });
    retour = null;
  });

  return {
    ouvrir(oeuvre, { salle = null, anomalie = false, suspecte = false, focusRetour = document.activeElement, quand } = {}) {
      if (dialogue.open) return;
      retour = focusRetour;
      surFermeture = quand;
      titre.textContent = oeuvre.titre;
      annee.textContent = oeuvre.annee ? String(oeuvre.annee) : '';
      mention.textContent = mentionDe(oeuvre);
      lignes = repliques(oeuvre, { salle });
      choix.replaceChildren(
        ...questions(oeuvre, { salle, anomalie, suspecte }).map((q) => {
          const b = el('button', { type: 'button', class: 'plan-question', 'data-question': q.id }, q.question);
          b.addEventListener('click', () => {
            dire(q.reponse);
            choix.querySelector('[data-plan-action]')?.remove();
            if (!q.action) return;
            const lien = el('button', { type: 'button', class: 'bouton', 'data-plan-action': q.action.id }, q.action.libelle);
            lien.addEventListener('click', () => {
              dialogue.close();
              surAction(q.action.id);
            });
            choix.append(lien);
          });
          return b;
        }),
      );
      // Les jeux s'ouvrent par-dessus la salle : on joue devant l'œuvre, sans quitter le musée.
      jeuxDe(oeuvre, salle).forEach((j, i) => {
        const b = el('button', { type: 'button', class: i === 0 && j.jeu !== 'pari' ? 'bouton' : 'bouton secondaire', 'data-jeu': j.jeu }, j.libelle);
        b.addEventListener('click', () => {
          dialogue.close();
          surJeu(j.jeu);
        });
        choix.append(b);
      });
      tout.open = false;
      complet.replaceChildren(
        el('p', {}, `${oeuvre.titre}${oeuvre.annee ? `, ${oeuvre.annee}` : ''}. ${mentionDe(oeuvre)}.`),
        ...(oeuvre.reel && oeuvre.source && !/Source\s*:/.test(oeuvre.cartel ?? '') ? [el('p', { class: 'source' }, `Source : ${oeuvre.source}`)] : []),
        el('p', { class: 'cartel' }, oeuvre.cartel),
        ...(oeuvre.alt ? [el('h3', {}, 'Description de l’œuvre'), el('p', { class: 'cartel' }, oeuvre.alt)] : []),
      );
      dialogue.showModal();
      montrer(0);
      suite.focus();
    },
    fermer() {
      retour = null;
      if (dialogue.open) dialogue.close();
    },
    estOuverte: () => dialogue.open,
  };
}
