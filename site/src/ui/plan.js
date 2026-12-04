// Plan cinématique d'une œuvre en visite libre : bandes noires et fiche. Un clic sur le hibou 3D (bouton
// transparent qui suit sa projection à l'écran) ouvre le dialogue d'Hubert, une seconde boîte par-dessus.
// Les boîtes de dialogue natives gèrent le piège à focus et l'arrière-plan inerte ; Échap ferme la dernière.
import { hibou } from '../mascotte/dessin.js';
import { questions, repliques } from '../mascotte/dialogue.js';
import { MENTION_FICTION, mentionDe } from '../salles/registre.js';
import { animationsReduites } from '../visite-guidee/preference.js';
import { el, fleche } from './dom.js';

const CARACTERES_PAR_SECONDE = 55;
/** Le temps du vol vers l'œuvre, pendant lequel on attend le hibou avant de proposer le bouton de repli. */
const ATTENTE_HIBOU = 1600;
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
  let positionHibou = null;
  let suivi = 0;
  let ouvertA = 0;

  const titre = el('h2', { id: 'plan-titre' });
  const mention = el('p', { class: 'mention' }, MENTION_FICTION);
  const annee = el('span', { class: 'millesime' });
  const visible = el('p', { class: 'plan-replique', 'aria-hidden': 'true' });
  // Le texte entier est lu d'un coup, quel que soit le rythme de l'affichage.
  const lue = el('p', { class: 'hors-ecran', role: 'status' });
  const compteur = el('span', { class: 'plan-compteur' });
  const suite = el('button', { type: 'button', class: 'bouton', 'data-plan': 'suite' });
  const choix = el('div', { class: 'plan-choix', role: 'group', 'aria-label': 'Questions à Hubert' });
  const complet = el('div', {});
  const tout = el('details', { class: 'plan-complet' }, el('summary', {}, 'Texte complet de la fiche'), complet);
  const quitter = el('button', { type: 'button', class: 'bouton secondaire', 'data-plan': 'quitter' }, 'Quitter (Échap ou E)');
  // Hubert ne parle que si on clique sur lui : la fiche reste lisible sans lui.
  const cible = el('button', {
    type: 'button', class: 'plan-cible attente', 'data-plan': 'hubert', 'aria-label': 'Parler à Hubert', 'aria-haspopup': 'dialog',
  }, hibou(), el('span', { class: 'plan-cible-invite', 'aria-hidden': 'true' }, 'Cliquez sur Hubert'));
  const indice = el('p', { class: 'plan-indice' });
  const commandes = el('div', { class: 'plan-commandes' }, quitter);
  const boite = el('div', { class: 'plan-boite' }, indice, commandes, tout);

  const sujet = el('p', { class: 'plan-sujet' });
  const liens = el('div', { class: 'plan-liens' });
  const refermer = el('button', { type: 'button', class: 'bouton secondaire', 'data-plan': 'fermer-hubert' }, 'Revenir à l’œuvre (Échap)');
  const hubert = el('dialog', { class: 'plan-dialogue', 'aria-labelledby': 'plan-hubert-nom' },
    el('div', { class: 'plan-interlocuteur' },
      hibou(),
      el('div', {}, el('h2', { id: 'plan-hubert-nom' }, 'Hubert'), el('p', { class: 'plan-role' }, 'Hibou-guide de 2046'), sujet),
    ),
    el('div', { class: 'plan-hubert' }, visible, lue),
    el('div', { class: 'plan-commandes' }, suite, compteur),
    choix,
    liens,
    el('div', { class: 'plan-pied' }, refermer),
  );

  const bandeHaute = el('div', { class: 'plan-bande haut' }, el('div', { class: 'plan-entete' }, titre, el('p', { class: 'meta' }, mention, annee)));
  dialogue.replaceChildren(bandeHaute, el('div', { class: 'plan-bande bas' }), cible, boite, hubert);

  function indiquer(repli) {
    const texte = repli
      ? 'Hubert peut vous expliquer l’œuvre : bouton « Parler à Hubert » ou touche H.'
      : 'Cliquez ou touchez Hubert, le hibou (ou touche H) : il vous explique l’œuvre.';
    if (indice.textContent !== texte) indice.textContent = texte;
  }

  /** Le bouton reste posé sur le hibou ; hibou absent ou masqué : bouton visible au-dessus de la fiche. */
  function placerCible() {
    const cadre = dialogue.getBoundingClientRect();
    const fiche = boite.getBoundingClientRect();
    const p = positionHibou?.();
    const vu = p && p.x > cadre.left + 16 && p.x < cadre.right - 16
      && p.y > bandeHaute.getBoundingClientRect().bottom && p.y < fiche.top;
    const etat = vu ? '' : performance.now() - ouvertA < ATTENTE_HIBOU ? 'attente' : 'repli';
    cible.classList.toggle('attente', etat === 'attente');
    cible.classList.toggle('repli', etat === 'repli');
    const style = cible.style;
    if (vu) {
      const cote = Math.round(Math.min(220, Math.max(64, 2 * p.r)));
      style.width = style.height = `${cote}px`;
      style.left = `${Math.round(Math.min(cadre.width - cote, Math.max(0, p.x - cadre.left - cote / 2)))}px`;
      style.top = `${Math.round(p.y - cadre.top - cote / 2)}px`;
      style.right = style.bottom = 'auto';
    } else {
      style.width = style.height = style.left = style.top = '';
      style.right = `${Math.round(cadre.right - fiche.right)}px`;
      style.bottom = `${Math.round(cadre.bottom - fiche.top + 8)}px`;
    }
    indiquer(etat === 'repli');
  }

  function suivre() {
    placerCible();
    suivi = requestAnimationFrame(suivre);
  }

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

  /** Ouvre le dialogue d'Hubert à sa première réplique (jamais sans geste du visiteur). */
  function parler() {
    if (!dialogue.open || hubert.open) return;
    if (document.pointerLockElement) document.exitPointerLock();
    hubert.showModal();
    hubert.scrollTop = 0;
    choix.querySelector('[data-plan-action]')?.remove();
    montrer(0);
    suite.focus();
  }
  function seTaire() {
    if (!hubert.open) return;
    arreterFrappe();
    hubert.close();
    cible.focus({ preventScroll: true });
  }

  cible.addEventListener('click', parler);
  suite.addEventListener('click', avancer);
  refermer.addEventListener('click', seTaire);
  quitter.addEventListener('click', () => dialogue.close());
  // Échap : le navigateur peut sinon fermer les deux boîtes d'un coup, on ne ferme que celle d'Hubert.
  hubert.addEventListener('keydown', (e) => {
    e.stopPropagation();
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === 'Escape' || e.code === 'KeyE') {
      e.preventDefault();
      if (!e.repeat) seTaire();
    } else if (e.key === 'ArrowRight') {
      e.preventDefault();
      avancer();
    }
  });
  hubert.addEventListener('cancel', (e) => {
    e.preventDefault();
    seTaire();
  });
  dialogue.addEventListener('keydown', (e) => {
    if (e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.code === 'KeyE') {
      e.preventDefault();
      e.stopPropagation();
      if (!e.repeat) dialogue.close();
    } else if (e.code === 'KeyH') {
      e.preventDefault();
      e.stopPropagation();
      if (!e.repeat) parler();
    }
  });
  dialogue.addEventListener('close', () => {
    cancelAnimationFrame(suivi);
    arreterFrappe();
    if (hubert.open) hubert.close();
    const fin = surFermeture;
    surFermeture = null;
    fin?.();
    if (retour?.isConnected) retour.focus({ preventScroll: true });
    retour = null;
  });

  return {
    ouvrir(oeuvre, { salle = null, anomalie = false, suspecte = false, focusRetour = document.activeElement, quand, hibouEcran = null } = {}) {
      if (dialogue.open) return;
      retour = focusRetour;
      surFermeture = quand;
      positionHibou = hibouEcran;
      sujet.textContent = `À propos de « ${oeuvre.titre} »`;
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
      const boutonJeu = (j, i) => {
        const b = el('button', { type: 'button', class: i === 0 && j.jeu !== 'pari' ? 'bouton' : 'bouton secondaire', 'data-jeu': j.jeu }, j.libelle);
        b.addEventListener('click', () => {
          dialogue.close();
          surJeu(j.jeu);
        });
        return b;
      };
      const jeux = jeuxDe(oeuvre, salle);
      // Le jeu le plus proche de l'œuvre reste proposé sans Hubert ; tous figurent dans son dialogue.
      commandes.querySelector('[data-jeu]')?.remove();
      if (jeux[0].jeu !== 'pari') commandes.prepend(boutonJeu(jeux[0], 0));
      liens.replaceChildren(...jeux.map(boutonJeu));
      tout.open = false;
      complet.replaceChildren(
        el('p', {}, `${oeuvre.titre}${oeuvre.annee ? `, ${oeuvre.annee}` : ''}. ${mentionDe(oeuvre)}.`),
        ...(oeuvre.reel && oeuvre.source && !/Source\s*:/.test(oeuvre.cartel ?? '') ? [el('p', { class: 'source' }, `Source : ${oeuvre.source}`)] : []),
        el('p', { class: 'cartel' }, oeuvre.cartel),
        ...(oeuvre.alt ? [el('h3', {}, 'Description de l’œuvre'), el('p', { class: 'cartel' }, oeuvre.alt)] : []),
      );
      arreterFrappe();
      visible.textContent = '';
      lue.textContent = '';
      cible.className = 'plan-cible attente';
      indiquer(false);
      ouvertA = performance.now();
      dialogue.showModal();
      cancelAnimationFrame(suivi);
      suivre();
      cible.focus({ preventScroll: true });
    },
    fermer() {
      retour = null;
      if (dialogue.open) dialogue.close();
    },
    estOuverte: () => dialogue.open,
  };
}
