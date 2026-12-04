// Visite à plusieurs : la session en cours et le panneau « Compagnons », présent sur toutes les pages.
// Chacun partage l'adresse où il se trouve ; on peut rejoindre un compagnon ou le suivre pas à pas.

import { SALLES } from '../../salles/registre.js';
import { el } from '../../ui/dom.js';
import {
  ajouterAuJournal, decrireLieu, effacerJournal, lieuRejoignable, lireJournal, MAX_JOURNAL, nettoyer, TAILLE_MESSAGE,
} from './logique.js';
import { rejoindre } from './reseau.js';

const CLE_SESSION = 'musee-ensemble-session';
let session = null; // { code, pseudo, liaison, personnes, journal, suivre, minuteur, dernierLieu, suivis }
const abonnes = new Set();
const ecouteursPose = new Set();
/** `?p2p-debug` dans l'adresse : chaque étape de la visite à plusieurs est écrite dans la console. */
export const DEBUG = /[?&]p2p-debug/.test(globalThis.location?.search ?? '');
export const journaliser = (...a) => DEBUG && console.info('[p2p]', ...a);
const posesRecues = new Map(); // pseudo -> { x, y, z, quand }
let maPose = null;
const compte = { envoyees: 0, recues: 0 };
if (DEBUG) setInterval(() => journaliser('positions envoyées', compte.envoyees, 'reçues', compte.recues, 'personnes', JSON.stringify(session?.personnes ?? [])), 5000);

/** La visite 3D écoute les positions des compagnons ; rend la fonction de désabonnement. */
export function ecouterPoses(f) {
  ecouteursPose.add(f);
  return () => ecouteursPose.delete(f);
}

/** La visite 3D partage la position du visiteur (sans effet hors salon). */
export function partagerPose(p) {
  maPose = { ...p, quand: Date.now() };
  if (!session?.liaison) return;
  compte.envoyees += 1;
  session.liaison.envoyerPose({ pseudo: session.pseudo, ...p });
}

/** Distance (m) entre soi et un compagnon en 3D, si les deux positions sont fraîches. */
function distanceA(pseudo) {
  const p = posesRecues.get(pseudo);
  const fraiche = (x) => x && Date.now() - x.quand < 5000;
  return fraiche(p) && fraiche(maPose) ? Math.round(Math.hypot(p.x - maPose.x, p.z - maPose.z)) : null;
}

/** Pseudos des compagnons actuellement dans la visite en 3D. */
export const compagnonsEn3d = () => new Set((session?.personnes ?? []).filter((p) => p.lieu.startsWith('#/3d')).map((p) => p.pseudo));
let panneau = null;

const prevenir = () => abonnes.forEach((f) => f(etat()));

/** État lisible par la page : null hors salon. */
export const etat = () => (session ? { code: session.code, pseudo: session.pseudo, personnes: session.personnes, connecte: Boolean(session.liaison) } : null);

/** La page s'abonne aux changements ; rend la fonction de désabonnement. */
export function ecouter(f) {
  abonnes.add(f);
  return () => abonnes.delete(f);
}

export async function demarrer(code, pseudo) {
  if (session?.code === code) return;
  arreter();
  session = { code, pseudo, liaison: null, personnes: [], journal: lireJournal(code), suivre: false, minuteur: 0, dernierLieu: '', suivis: new Map() };
  const courante = session;
  try {
    sessionStorage.setItem(CLE_SESSION, JSON.stringify({ code, pseudo }));
  } catch {
    // navigation privée stricte : la session ne survivra pas au rechargement
  }
  afficherPanneau();
  try {
    const liaison = await rejoindre(code, {
      surPersonnes: (personnes) => recevoirPersonnes(courante, personnes),
      surMessage: (m) => recevoirMessage(courante, m),
      surErreur: (e) => recevoirErreur(courante, e),
      surPose: (p) => {
        if (session !== courante || p.pseudo === session.pseudo) return;
        compte.recues += 1;
        posesRecues.set(p.pseudo, { ...p, quand: Date.now() });
        ecouteursPose.forEach((f) => f(p));
      },
    });
    if (session !== courante) {
      liaison.quitter();
      return;
    }
    session.liaison = liaison;
    partagerLieu(true);
    // La visite en 3D change l'adresse sans « hashchange » : on la relit chaque seconde.
    session.minuteur = setInterval(() => {
      partagerLieu(false);
      majPanneau(); // distances en 3D
    }, 1000);
  } catch (erreur) {
    console.error(erreur);
    if (session === courante) ajouterLigne({ auteur: 'Musée', texte: 'Connexion impossible : vérifiez votre réseau, puis rouvrez le salon.', quand: Date.now() }, false);
  }
  prevenir();
  majPanneau();
}

export function arreter() {
  if (!session) return;
  clearInterval(session.minuteur);
  session.liaison?.quitter();
  session = null;
  try {
    sessionStorage.removeItem(CLE_SESSION);
  } catch {
    // rien à retirer
  }
  panneau?.remove();
  panneau = null;
  prevenir();
}

/** Après un rechargement, reprend le salon de l'onglet s'il y en avait un. */
export function reprendre() {
  try {
    const s = JSON.parse(sessionStorage.getItem(CLE_SESSION) ?? 'null');
    if (s?.code && s?.pseudo) demarrer(s.code, s.pseudo);
  } catch {
    // session illisible : on repart seul
  }
}

export function oublierDiscussion() {
  if (!session) return;
  effacerJournal(session.code);
  session.journal = [];
  majPanneau();
}

function partagerLieu(force) {
  if (!session?.liaison) return;
  const lieu = location.hash || '#/';
  if (!force && lieu === session.dernierLieu) return;
  session.dernierLieu = lieu;
  session.liaison.partager({ pseudo: session.pseudo, lieu }).catch((e) => console.error(e));
}

function recevoirPersonnes(courante, tous) {
  if (session !== courante) return;
  // Son propre pseudo est écarté : c'est la trace d'un onglet rechargé, pas un compagnon.
  const personnes = tous.filter((p) => p.pseudo !== session.pseudo);
  // Annonces par pseudo : une même personne change d'identifiant quand la liaison directe relaie le secours.
  const avant = new Set(session.personnes.map((p) => p.pseudo));
  const apres = new Set(personnes.map((p) => p.pseudo));
  for (const nom of apres) if (!avant.has(nom)) ajouterLigne({ auteur: 'Musée', texte: `${nom} est dans le salon.`, quand: Date.now() }, false);
  for (const nom of avant) if (!apres.has(nom)) ajouterLigne({ auteur: 'Musée', texte: `${nom} a quitté le salon.`, quand: Date.now() }, false);
  session.personnes = personnes;
  if (personnes.length) session.bloque = false;
  // Suivre : on ne bouge que si le compagnon vient lui-même de changer de lieu.
  if (session.suivre && personnes[0]) {
    const guide = personnes[0];
    const precedent = session.suivis.get(guide.id);
    if (guide.lieu !== precedent && guide.lieu !== location.hash && lieuRejoignable(guide.lieu)) location.hash = guide.lieu;
  }
  for (const p of personnes) session.suivis.set(p.id, p.lieu);
  prevenir();
  majPanneau();
}

/** Une même erreur n'est annoncée qu'une fois par salon, pour ne pas inonder la discussion. */
function recevoirErreur(courante, e) {
  if (session !== courante || session.erreurs?.has(e.code)) return;
  (session.erreurs ??= new Set()).add(e.code);
  const conseil = e.code === 'peer-connect-failed' && !e.relais
    ? ' Essayez depuis un autre réseau (partage de connexion d’un téléphone, par exemple).'
    : '';
  ajouterLigne({ auteur: 'Musée', texte: `${e.texte}${conseil}`, quand: Date.now() }, false);
  session.bloque = e.code === 'peer-connect-failed' || e.code === 'handshake-failed';
  prevenir();
}

function recevoirMessage(courante, m) {
  if (session !== courante) return;
  ajouterLigne(m, true);
}

function ajouterLigne(m, garder) {
  if (garder) ajouterAuJournal(session.code, m);
  session.journal = [...session.journal, garder ? m : { ...m, systeme: true }].slice(-MAX_JOURNAL);
  majPanneau();
}

async function envoyer(texte) {
  const propre = nettoyer(texte);
  if (!propre || !session) return false;
  const m = { auteur: session.pseudo, texte: propre, quand: Date.now() };
  ajouterLigne(m, true);
  if (session.liaison) await session.liaison.envoyer(m).catch((e) => console.error(e));
  return true;
}

// ---------------------------------------------------------------- panneau

const heure = (quand) => new Date(quand).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });

function afficherPanneau() {
  panneau?.remove();
  const liste = el('ul', { class: 'compagnon-personnes' });
  const fil = el('ol', { class: 'compagnon-fil', 'aria-live': 'polite', 'aria-label': 'Discussion' });
  const champ = el('input', { type: 'text', maxlength: String(TAILLE_MESSAGE), autocomplete: 'off', 'aria-label': 'Votre message' });
  const formulaire = el('form', { class: 'compagnon-saisie' }, champ, el('button', { type: 'submit', class: 'bouton' }, 'Envoyer'));
  formulaire.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (await envoyer(champ.value)) champ.value = '';
  });
  const suivre = el('input', { type: 'checkbox' });
  suivre.addEventListener('change', () => {
    if (session) session.suivre = suivre.checked;
  });
  const quitter = el('button', { type: 'button', class: 'bouton secondaire' }, 'Quitter le salon');
  quitter.addEventListener('click', arreter);
  const titre = el('summary', {}, el('span', { class: 'compagnon-titre' }, 'Compagnons'), el('span', { class: 'compagnon-compte' }));
  const details = el('details', { open: true }, titre,
    el('div', { class: 'compagnon-corps' },
      el('p', { class: 'compagnon-code' }, 'Salon ', el('strong', {}, session.code)),
      liste,
      el('label', { class: 'reglage' }, suivre, el('span', {}, 'Suivre mon compagnon automatiquement')),
      fil, formulaire,
      el('div', { class: 'boutons' }, quitter)));
  panneau = el('aside', { class: 'compagnon', 'aria-label': 'Visite à plusieurs' }, details);
  panneau.parties = { liste, fil, compte: titre.lastChild };
  document.body.append(panneau);
  majPanneau();
}

function majPanneau() {
  if (!panneau || !session) return;
  const { liste, fil, compte } = panneau.parties;
  const n = session.personnes.length;
  compte.textContent = !session.liaison ? 'connexion…' : n ? `${n} avec vous` : session.bloque ? 'liaison bloquée' : 'en attente';
  liste.replaceChildren(...(n
    ? session.personnes.map((p) => {
      const ici = p.lieu === location.hash;
      const aller = lieuRejoignable(p.lieu) && !ici
        ? el('a', { class: 'bouton secondaire', href: p.lieu }, `Rejoindre ${p.pseudo}`)
        : null;
      const d = distanceA(p.pseudo);
      const loin = d === null ? '' : d <= 1 ? ', juste à côté de vous' : `, à ${d} m de vous`;
      return el('li', {}, el('span', {}, el('strong', {}, p.pseudo), ` ${decrireLieu(p.lieu, SALLES)}${ici && !loin ? ', comme vous' : ''}${loin}.`), aller);
    })
    : [el('li', { class: 'compagnon-vide' }, `Donnez le code ${session.code} à la personne qui visite avec vous.`)]));
  fil.replaceChildren(...session.journal.slice(-60).map((m) => el('li', { class: m.systeme ? 'systeme' : m.auteur === session.pseudo ? 'moi' : '' },
    m.systeme ? m.texte : el('span', {}, el('strong', {}, m.auteur), ` ${heure(m.quand)}`), m.systeme ? null : el('p', {}, m.texte))));
  fil.scrollTop = fil.scrollHeight;
}

window.addEventListener('hashchange', () => {
  partagerLieu(false);
  majPanneau();
});

// Diagnostic en développement seulement : la console peut simuler un compagnon en 3D.
if (import.meta.env?.DEV || DEBUG) globalThis.__compagnon = { partagerPose, ecouterPoses, compagnonsEn3d, etat };
