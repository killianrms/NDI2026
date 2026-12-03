import './style.css';
import { creerChrono } from './chrono/affichage.js';
import { cleDecouverte, comparer, derniereDecision, etatResultat, lireJournal } from './enquete/logique.js';
import { creerHubert } from './mascotte/hubert.js';
import { palierChrono } from './mascotte/logique.js';
import { SALLES, salleParDefaut, trouverSalle } from './salles/registre.js';
import { pageMenu } from './ui/accessible.js';
import { pageAccueil } from './ui/accueil.js';
import { pageEnquete } from './ui/enquete.js';
import { creerFiche } from './ui/fiche.js';
import { pageGuidee } from './ui/guidee.js';
import { pageFin } from './ui/fin.js';
import { pageVisite3d } from './ui/visite3d.js';

const NOM = 'Musée des réussites de l’Humanité';
const base = import.meta.env.BASE_URL;
const principal = document.querySelector('main');
const fiche = creerFiche(document.querySelector('dialog.fiche'));
let visite = null;
let guidee = null;
let generation = 0;
let premierAffichage = true;
let salleCourante = salleParDefaut();
let page = { nom: 'accueil', contexte: {} };
let pagePrete = false;
let palierSignale = null;

const media = (requete) => matchMedia(requete).matches;

function webglDisponible() {
  try {
    return Boolean(document.createElement('canvas').getContext('webgl2'));
  } catch {
    return false;
  }
}
const webgl = webglDisponible();

const salleEnquete = () => (salleCourante?.enquete ? salleCourante : SALLES.find((s) => s.enquete));

function anomalie(salle = salleCourante) {
  return Boolean(salle?.enquete) && !etatResultat(salle.enquete.fiches, lireJournal(salle.id)).resolu;
}

const contexteCommun = () => ({
  webgl,
  tactile: media('(pointer: coarse)'),
  mouvementReduit: media('(prefers-reduced-motion: reduce)'),
  anomalie: anomalie(),
  enquete: Boolean(salleCourante?.enquete),
});

const hubert = creerHubert({
  conteneur: document.querySelector('[data-hubert]'),
  annonces: document.querySelector('[data-annonces-hubert]'),
  emplacementFiche: document.querySelector('[data-fiche-hubert]'),
  surAction(id) {
    if (id === 'accessible') location.hash = '#/accessible';
    else if (id === '3d') location.hash = '#/3d';
    else if (id === 'salle') location.hash = `#/accessible/${salleParDefaut().id}`;
    else if (id === 'enquete') location.hash = `#/enquete/${salleEnquete().id}`;
    else if (id === 'oeuvre') visite?.allerVersOeuvre();
    else if (id === 'depart') visite?.revenirAuDepart();
    else if (id === 'sans-chrono') {
      chrono.definir(true);
      const caseACocher = document.querySelector('#sans-chrono');
      if (caseACocher) caseACocher.checked = true;
      situer(page.nom, page.contexte);
    }
  },
});

function situer(nom, contexte = {}) {
  page = { nom, contexte };
  hubert.situer(nom, { ...contexteCommun(), ...contexte });
  pagePrete = true;
}

/** Nouvelle page : Hubert suit, et se manifeste à l'accueil ou devant une anomalie. */
function accueillir(nom, contexte = {}) {
  situer(nom, contexte);
  if (nom === 'accueil' || ((nom === 'salle' || nom === '3d') && anomalie())) {
    hubert.intervenir(nom, { ...contexteCommun(), ...contexte });
  }
}

function ouvrirFiche(oeuvre, canvas) {
  fiche.ouvrir(oeuvre, canvas);
  const enquete = salleCourante.enquete;
  const suspecte =
    Boolean(enquete) &&
    comparer(enquete.fiches).doublons.some(
      (d) => cleDecouverte(enquete.fiches.find((f) => f.ref === d.de)) === cleDecouverte(oeuvre),
    );
  hubert.ficheOuverte({ ...contexteCommun(), suspecte }, () => fiche.fermer());
}

function surveillerChrono(reste) {
  const palier = palierChrono(reste);
  if (!palier || palier === palierSignale || !pagePrete || fiche.estOuverte()) return;
  palierSignale = palier;
  hubert.intervenir('chrono', { palier }, { urgent: true });
}

const chrono = creerChrono({
  barre: document.querySelector('[data-chrono]'),
  valeur: document.querySelector('[data-chrono-valeur]'),
  annonces: document.querySelector('[data-annonces]'),
  surFin: () => afficher(),
  surBattement: surveillerChrono,
});

function poser(page, titre) {
  principal.replaceChildren(page);
  document.title = titre ? `${titre} · ${NOM}` : NOM;
  if (!premierAffichage) principal.querySelector('h1')?.focus({ preventScroll: true });
  premierAffichage = false;
  window.scrollTo(0, 0);
}

async function ouvrir3d(salle, courante) {
  const vue = pageVisite3d(salle);
  poser(vue, `${salle.nom} en 3D`);
  accueillir('3d');
  try {
    const { lancerVisite } = await import('./trois/visite.js');
    if (courante !== generation) return;
    const nouvelle = await lancerVisite({
      conteneur: vue,
      salle,
      base,
      surOeuvre: (oeuvre) => ouvrirFiche(oeuvre, vue.querySelector('canvas')),
      surPorte: (id) => {
        location.hash = `#/3d/${id}`;
      },
      surEvenement: (nom) => hubert.intervenir(nom, contexteCommun()),
      delaiImmobile: hubert.delaiImmobile,
      estSuspendue: () => fiche.estOuverte(),
    });
    if (courante !== generation) nouvelle.arreter();
    else visite = nouvelle;
  } catch (erreur) {
    console.error(erreur);
    if (courante !== generation) return;
    const etat = vue.querySelector('[data-etat]');
    etat.textContent = 'La 3D ne peut pas démarrer sur cet appareil. Utilisez la visite accessible (lien en haut de page).';
    etat.classList.add('erreur');
  }
}

async function afficher() {
  const courante = ++generation;
  visite?.arreter();
  visite = null;
  guidee?.quitter();
  guidee = null;
  fiche.fermer();
  pagePrete = false;
  document.body.classList.remove('en-3d');
  if (chrono.estTermine()) {
    poser(pageFin(chrono, afficher), 'Fin de la visite');
    accueillir('fin');
    return;
  }
  const [, section, id] = location.hash.split('/');
  const salle = trouverSalle(id)?.ouverte ? trouverSalle(id) : null;
  salleCourante = salle ?? salleParDefaut();
  if (section === 'enquete' && salleCourante.enquete) {
    const decision = () => derniereDecision(lireJournal(salleCourante.id))?.choix;
    const vue = pageEnquete(salleCourante, {
      surChangement: (rejoue) => situer('enquete', { rejoue, decision: decision() }),
    });
    poser(vue, `Enquête : ${salleCourante.enquete.titre}`);
    accueillir('enquete', { rejoue: Boolean(decision()), decision: decision() });
  } else if (section === '3d') {
    document.body.classList.add('en-3d');
    await ouvrir3d(salle ?? salleParDefaut(), courante);
  } else if (section === 'accessible') {
    if (!salle) {
      poser(pageMenu(chrono), 'Visite accessible');
      accueillir('menu');
    } else {
      const vue = await pageGuidee(salle, chrono, base);
      if (courante !== generation) {
        vue.quitter();
        return;
      }
      guidee = vue;
      poser(vue, salle.nom);
      vue.demarrer();
      accueillir('salle');
    }
  } else {
    poser(pageAccueil(), '');
    accueillir('accueil');
  }
}

// Le lien d'évitement ne doit pas modifier l'adresse, qui sert à la navigation.
document.querySelector('[data-evitement]').addEventListener('click', (e) => {
  e.preventDefault();
  principal.focus();
});
window.addEventListener('hashchange', afficher);
// Touche H : appeler Hubert (event.code, comme les déplacements).
window.addEventListener('keydown', (e) => {
  if (e.code !== 'KeyH' || e.ctrlKey || e.metaKey || e.altKey || e.repeat || fiche.estOuverte()) return;
  if (e.target instanceof Element && e.target.closest('textarea, select, input:not([type=checkbox]):not([type=radio])')) return;
  e.preventDefault();
  if (document.pointerLockElement) document.exitPointerLock();
  hubert.appeler();
});
// Touche M : liste des salles en 3D (e.key : la lettre change de place selon le clavier).
window.addEventListener('keydown', (e) => {
  if (e.key?.toLowerCase() !== 'm' || e.ctrlKey || e.metaKey || e.altKey || e.repeat || fiche.estOuverte()) return;
  const menu = principal.querySelector('.salles-3d');
  if (!menu || (e.target instanceof Element && e.target.closest('input, select, textarea'))) return;
  e.preventDefault();
  if (document.pointerLockElement) document.exitPointerLock();
  menu.open = !menu.open;
  (menu.open ? menu.querySelector('a') : menu.querySelector('summary')).focus();
});
chrono.demarrer();
// Si le chrono est déjà à zéro, il a lui-même affiché l'écran de fin.
if (!chrono.estTermine()) afficher();
