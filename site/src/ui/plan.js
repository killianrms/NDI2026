// Plan cinématique d'une œuvre en visite libre : bandes noires et fiche. Un clic sur le hibou 3D (bouton
// transparent qui suit sa projection à l'écran) ouvre le dialogue d'Hubert à la manière d'un jeu de rôle :
// une bulle de parole accrochée au hibou et des choix numérotés en bas d'écran.
// Les boîtes de dialogue natives gèrent le piège à focus et l'arrière-plan inerte ; Échap ferme la dernière.
import { hibou } from '../mascotte/dessin.js';
import { phrases, questions, repliques } from '../mascotte/dialogue.js';
import { MENTION_FICTION, mentionDe } from '../salles/registre.js';
import { animationsReduites } from '../visite-guidee/preference.js';
import { el, fleche } from './dom.js';

const CARACTERES_PAR_SECONDE = 55;
/** Temps pendant lequel la réplique du visiteur est seule, avant la réponse d'Hubert. */
const DELAI_REPONSE = 750;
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

/** Découpe une réponse en bulles courtes, aux fins de phrases, sans rien perdre. */
export function paginer(texte, max = 180) {
  const pages = [];
  for (const phrase of phrases(texte)) {
    const dernier = pages.length - 1;
    if (dernier >= 0 && pages[dernier].length + phrase.length < max) pages[dernier] += ` ${phrase}`;
    else pages.push(phrase);
  }
  return pages;
}

const borner = (v, min, max) => Math.min(Math.max(min, max), Math.max(min, v));

export function creerPlan(dialogue, { surAction = () => {}, surJeu = () => {} } = {}) {
  let retour = null;
  let surFermeture = null;
  let lignes = [];
  let repliquesOeuvre = [];
  let rang = 0;
  let frappe = 0;
  let image = 0;
  let positionHibou = null;
  let rectCartel = null;
  let suivi = 0;
  let ouvertA = 0;
  let attente = 0;
  let effacement = 0;
  let repondre = null;
  let placement = '';
  let coteBulle = '';

  const titre = el('h2', { id: 'plan-titre' });
  const mention = el('p', { class: 'mention' }, MENTION_FICTION);
  const annee = el('span', { class: 'millesime' });
  const tape = el('span', {});
  const reste = el('span', { class: 'plan-reste' });
  const visible = el('span', { class: 'plan-replique', 'aria-hidden': 'true' }, tape, reste);
  // Le texte entier est lu d'un coup, quel que soit le rythme de l'affichage.
  const lue = el('p', { class: 'hors-ecran', role: 'status' });
  const compteur = el('span', { class: 'plan-compteur', 'aria-hidden': 'true' });
  const indicateur = el('span', { class: 'plan-suite-indice', 'aria-hidden': 'true' });
  const suite = el('button', { type: 'button', class: 'plan-bulle', 'data-plan': 'suite' },
    visible, el('span', { class: 'plan-bulle-pied', 'aria-hidden': 'true' }, compteur, indicateur));
  const choix = el('div', { class: 'plan-choix', role: 'group', 'aria-label': 'Vos réponses à Hubert' });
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

  const sujet = el('p', { class: 'hors-ecran' });
  const bulle = el('div', { class: 'plan-bulle-cadre' },
    el('span', { class: 'plan-portrait', 'aria-hidden': 'true' }, hibou()),
    el('h2', { id: 'plan-hubert-nom', class: 'plan-nom-bulle' }, 'Hubert'),
    suite,
  );
  const joueur = el('p', { class: 'plan-joueur', hidden: '' });
  const refermer = el('button', { type: 'button', class: 'plan-question', 'data-plan': 'fermer-hubert' });
  const menu = el('div', { class: 'plan-menu' }, joueur, choix);
  const hubert = el('dialog', { class: 'plan-dialogue', 'aria-labelledby': 'plan-hubert-nom' },
    el('p', { class: 'hors-ecran' }, 'Hibou-guide de 2046'), sujet, bulle, lue, menu);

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

  /** Pose la bulle à côté du hibou (pointe vers lui), sans sortir de l'écran ni le cacher. */
  function placerBulle() {
    const cadre = dialogue.getBoundingClientRect();
    const L = cadre.width;
    const H = cadre.height;
    const haut = bandeHaute.getBoundingClientRect().bottom - cadre.top + 8;
    const p = positionHibou?.();
    const x = p ? Math.round((p.x - cadre.left) / 4) * 4 : 0;
    const y = p ? Math.round((p.y - cadre.top) / 4) * 4 : 0;
    const demi = p ? Math.round(borner(2 * p.r, 64, 220) / 8) * 4 : 0;
    const vu = Boolean(p) && x > 16 && x < L - 16 && y > haut && y < H * 0.72;
    // La liste des choix se tasse (et défile) plutôt que de monter sur le hibou.
    choix.style.maxHeight = `${Math.round(borner(vu ? H - y - demi - 16 : H, 150, H * 0.46))}px`;
    const bas = choix.getBoundingClientRect().top - cadre.top - 10;
    const signature = [L, H, vu, x, y, demi, Math.round(bas), reste.textContent.length + tape.textContent.length, rang].join();
    if (signature === placement) return;
    placement = signature;
    const style = bulle.style;
    const largeur = Math.min(416, L - 16);
    bulle.classList.toggle('sans-hibou', !vu);
    style.maxHeight = '';
    if (!vu) {
      style.width = `${largeur}px`;
      style.left = `${Math.round((L - largeur) / 2)}px`;
      style.maxHeight = `${Math.round(bas - haut)}px`;
      style.top = `${Math.round(Math.max(haut, bas - bulle.offsetHeight))}px`;
      delete bulle.dataset.cote;
      return;
    }
    const ecartement = demi + 18;
    const places = { droite: L - 8 - x - ecartement, gauche: x - ecartement - 8 };
    const lateraux = Object.keys(places).sort((a, b) => places[b] - places[a]).filter((c) => places[c] >= 230);
    if (lateraux.includes(coteBulle)) lateraux.unshift(coteBulle);
    // Le côté qui laisse le cartel dégagé passe devant.
    const cartel = rectCartel?.();
    if (cartel) {
      const couvre = (c) => {
        const l = Math.min(largeur, places[c]);
        const g = cadre.left + (c === 'droite' ? x + ecartement : x - ecartement - l);
        return cartel.x1 > g && cartel.x0 < g + l ? 1 : 0;
      };
      lateraux.sort((a, b) => couvre(a) - couvre(b));
    }
    let cote = lateraux[0];
    let w = cote ? Math.min(largeur, places[cote]) : largeur;
    style.width = `${Math.round(w)}px`;
    let h = bulle.offsetHeight;
    const dessus = y - ecartement - haut;
    const dessous = bas - y - ecartement;
    if (!cote) {
      cote = h <= dessus ? 'haut' : h <= dessous ? 'bas' : dessus >= dessous ? 'haut' : 'bas';
      style.maxHeight = `${Math.round(Math.max(90, cote === 'haut' ? dessus : dessous))}px`;
    } else {
      style.maxHeight = `${Math.round(bas - haut)}px`;
    }
    h = bulle.offsetHeight;
    coteBulle = cote;
    let gaucheBulle;
    let hautBulle;
    if (cote === 'droite' || cote === 'gauche') {
      gaucheBulle = cote === 'droite' ? x + ecartement : x - ecartement - w;
      hautBulle = borner(y - h / 2, haut, bas - h);
    } else {
      gaucheBulle = borner(x - w / 2, 8, L - 8 - w);
      hautBulle = cote === 'haut' ? Math.max(haut, y - ecartement - h) : y + ecartement;
    }
    style.left = `${Math.round(gaucheBulle)}px`;
    style.top = `${Math.round(hautBulle)}px`;
    bulle.dataset.cote = cote;
    const pointe = cote === 'droite' || cote === 'gauche' ? borner(y - hautBulle, 22, h - 22) : borner(x - gaucheBulle, 22, w - 22);
    style.setProperty('--pointe', `${Math.round(pointe)}px`);
  }

  function suivre() {
    if (hubert.open) placerBulle();
    placerCible();
    suivi = requestAnimationFrame(suivre);
  }

  function arreterFrappe() {
    cancelAnimationFrame(image);
    image = 0;
  }

  function ecrire(texte, n) {
    tape.textContent = texte.slice(0, n);
    // Le reste, invisible, réserve sa place : la bulle ne grandit pas pendant la frappe.
    reste.textContent = texte.slice(n);
  }

  /** Affiche une réplique lettre à lettre (d'un coup si les animations sont réduites). */
  function dire(texte) {
    arreterFrappe();
    suite.scrollTop = 0;
    if (animationsReduites()) {
      ecrire(texte, texte.length);
      return;
    }
    const debut = performance.now();
    frappe = texte.length;
    const avancer = (instant) => {
      const n = Math.max(1, Math.round(((instant - debut) / 1000) * CARACTERES_PAR_SECONDE));
      ecrire(texte, n);
      image = n < frappe ? requestAnimationFrame(avancer) : 0;
    };
    avancer(debut);
  }

  function montrer(i, { annoncer = true } = {}) {
    rang = i;
    if (annoncer) lue.textContent = lignes[rang];
    dire(lignes[rang]);
    const seule = lignes.length === 1;
    compteur.textContent = seule ? '' : `${rang + 1} / ${lignes.length}`;
    const dernier = rang === lignes.length - 1;
    indicateur.replaceChildren(...(seule ? [] : [dernier ? 'Réécouter' : 'Suite', fleche('droite')]));
    suite.setAttribute('aria-label', seule ? 'Terminer la phrase' : dernier ? 'Réécouter Hubert' : 'Suite');
    choix.classList.toggle('en-avant', dernier);
    placement = '';
    placerBulle();
  }

  /** Petite animation d'apparition, rejouée à chaque prise de parole. */
  function surgir(noeud) {
    noeud.classList.remove('surgit');
    void noeud.offsetWidth;
    noeud.classList.add('surgit');
  }

  function oublierReponse() {
    clearTimeout(attente);
    clearTimeout(effacement);
    repondre = null;
    joueur.hidden = true;
    bulle.classList.remove('en-attente');
  }

  /** Le choix s'affiche comme réplique du visiteur, puis Hubert répond. */
  function repliquer(question, reponse) {
    oublierReponse();
    arreterFrappe();
    lue.textContent = '';
    joueur.textContent = question;
    joueur.hidden = false;
    surgir(joueur);
    const calme = animationsReduites();
    repondre = () => {
      clearTimeout(attente);
      repondre = null;
      bulle.classList.remove('en-attente');
      lue.textContent = reponse;
      lignes = paginer(reponse);
      montrer(0, { annoncer: false });
      surgir(bulle);
      if (!calme) effacement = setTimeout(() => { joueur.hidden = true; }, 1800);
    };
    if (calme) {
      repondre();
      return;
    }
    bulle.classList.add('en-attente');
    attente = setTimeout(repondre, DELAI_REPONSE);
  }

  function avancer() {
    if (repondre) {
      repondre();
      return;
    }
    // Un premier appui termine la phrase en cours.
    if (image) {
      arreterFrappe();
      ecrire(lignes[rang], lignes[rang].length);
      return;
    }
    if (lignes.length > 1) montrer((rang + 1) % lignes.length);
  }

  const boutonsChoix = () => [...choix.querySelectorAll('button')];

  function numeroter() {
    boutonsChoix().forEach((b, i) => {
      b.querySelector('.plan-numero-choix').textContent = i < 9 ? String(i + 1) : '';
      if (i < 9) b.setAttribute('aria-keyshortcuts', String(i + 1));
    });
  }

  function option(bouton, libelle) {
    bouton.replaceChildren(el('span', { class: 'plan-numero-choix', 'aria-hidden': 'true' }), el('span', {}, libelle));
    return bouton;
  }

  /** Ouvre le dialogue d'Hubert à sa première réplique (jamais sans geste du visiteur). */
  function parler() {
    if (!dialogue.open || hubert.open) return;
    if (document.pointerLockElement) document.exitPointerLock();
    oublierReponse();
    dialogue.classList.add('en-causerie');
    hubert.showModal();
    choix.querySelector('[data-plan-action]')?.remove();
    numeroter();
    choix.scrollTop = 0;
    lignes = repliquesOeuvre;
    coteBulle = '';
    montrer(0);
    surgir(bulle);
    suite.focus({ preventScroll: true });
  }
  function seTaire() {
    if (!hubert.open) return;
    arreterFrappe();
    oublierReponse();
    hubert.close();
    dialogue.classList.remove('en-causerie');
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
      return;
    }
    const boutons = boutonsChoix();
    const chiffre = /^(?:Digit|Numpad)([1-9])$/.exec(e.code)?.[1];
    const pas = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
    if (chiffre) {
      e.preventDefault();
      if (!e.repeat) boutons[chiffre - 1]?.click();
    } else if (pas) {
      e.preventDefault();
      const i = boutons.indexOf(document.activeElement);
      const suivant = i < 0 ? (pas > 0 ? 0 : boutons.length - 1) : (i + pas + boutons.length) % boutons.length;
      boutons[suivant]?.focus();
    } else if ((e.key === 'Enter' || e.key === ' ') && !e.target.closest('button')) {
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
    oublierReponse();
    if (hubert.open) hubert.close();
    dialogue.classList.remove('en-causerie');
    const fin = surFermeture;
    surFermeture = null;
    fin?.();
    if (retour?.isConnected) retour.focus({ preventScroll: true });
    retour = null;
  });

  return {
    ouvrir(oeuvre, { salle = null, anomalie = false, suspecte = false, focusRetour = document.activeElement, quand, hibouEcran = null, cartelEcran = null } = {}) {
      if (dialogue.open) return;
      retour = focusRetour;
      surFermeture = quand;
      positionHibou = hibouEcran;
      rectCartel = cartelEcran;
      sujet.textContent = `À propos de « ${oeuvre.titre} »`;
      titre.textContent = oeuvre.titre;
      annee.textContent = oeuvre.annee ? String(oeuvre.annee) : '';
      mention.textContent = mentionDe(oeuvre);
      repliquesOeuvre = repliques(oeuvre, { salle });
      const boutonsQuestions = questions(oeuvre, { salle, anomalie, suspecte }).map((q) => {
        const b = option(el('button', { type: 'button', class: 'plan-question', 'data-question': q.id }), q.question);
        b.addEventListener('click', () => {
          choix.querySelector('[data-plan-action]')?.remove();
          if (q.action) {
            const lien = option(el('button', { type: 'button', class: 'plan-question action', 'data-plan-action': q.action.id }), q.action.libelle);
            lien.addEventListener('click', () => {
              dialogue.close();
              surAction(q.action.id);
            });
            b.after(lien);
          }
          numeroter();
          repliquer(q.question, q.reponse);
        });
        return b;
      });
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
      const choixJeux = jeux.map((j, i) => {
        const b = boutonJeu(j, i);
        b.className = 'plan-question est-jeu';
        return option(b, j.libelle);
      });
      choix.replaceChildren(...boutonsQuestions, ...choixJeux, option(refermer, 'Au revoir'));
      numeroter();
      tout.open = false;
      complet.replaceChildren(
        el('p', {}, `${oeuvre.titre}${oeuvre.annee ? `, ${oeuvre.annee}` : ''}. ${mentionDe(oeuvre)}.`),
        ...(oeuvre.reel && oeuvre.source && !/Source\s*:/.test(oeuvre.cartel ?? '') ? [el('p', { class: 'source' }, `Source : ${oeuvre.source}`)] : []),
        el('p', { class: 'cartel' }, oeuvre.cartel),
        ...(oeuvre.alt ? [el('h3', {}, 'Description de l’œuvre'), el('p', { class: 'cartel' }, oeuvre.alt)] : []),
      );
      arreterFrappe();
      ecrire('', 0);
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
