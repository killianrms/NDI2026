import './style.css';
import { creerChrono } from './chrono/affichage.js';
import { pageCasino } from './defis/casino/page.js';
import { pageCyber } from './defis/cyber/page.js';
import { pagePari } from './defis/pari/page.js';
import { DEBUG as DEBUG_P2P, compagnonsEn3d, ecouterPoses, journaliser, partagerPose, reprendre } from './defis/p2p/compagnon.js';
import { pageEnsemble } from './defis/p2p/page.js';
import { cleDecouverte, comparer, derniereDecision, etatResultat, lireJournal } from './enquete/logique.js';
import { creerHubert } from './mascotte/hubert.js';
import { palierChrono } from './mascotte/logique.js';
import { SALLES, salleParDefaut, trouverSalle } from './salles/registre.js';
import { pageMenu } from './ui/accessible.js';
import { pageAccueil } from './ui/accueil.js';
import { pageCinematique } from './ui/cinematique.js';
import { boutonAnimations } from './ui/dom.js';
import { pageEnquete } from './ui/enquete.js';
import { pageFin } from './ui/fin.js';
import { pageIntrouvable } from './ui/introuvable.js';
import { creerPlan } from './ui/plan.js';
import { creerTable } from './ui/table.js';
import { majVisite3d, pageVisite3d } from './ui/visite3d.js';
import { animationsReduites, appliquerAnimations } from './visite-guidee/preference.js';

const NOM = 'Musée des réussites de l’Humanité';
const JEUX = {
  cyber: { page: pageCyber, titre: 'Cyber Escape Challenge' },
  casino: { page: pageCasino, titre: 'Les machines du casino' },
  pari: { page: pagePari, titre: 'Fait réel ou imaginé ?' },
};
const base = import.meta.env.BASE_URL;
const principal = document.querySelector('main');
const table = creerTable(document.querySelector('dialog.table-jeu'));
const fiche = creerPlan(document.querySelector('dialog.plan'), {
  surAction: (id) => {
    if (id === 'enquete') location.hash = `#/enquete/${salleEnquete().id}`;
  },
  surJeu: ouvrirJeu,
});

/** Ouvre un jeu par-dessus la visite (en 3D), sinon sur sa page. */
function ouvrirJeu(jeu) {
  const page = { cyber: 'cyber', pari: 'pari', casino: 'casino' }[jeu] ?? 'casino';
  if (!visite) {
    location.hash = `#/jeux/${page}`;
    return;
  }
  if (document.pointerLockElement) document.exitPointerLock();
  const contenu = jeu === 'cyber' ? pageCyber() : jeu === 'pari' ? pagePari() : pageCasino({ seule: jeu === 'casino' ? null : jeu });
  const noms = { bandit: 'Le Bandit Manchot Solaire', roulette: 'La Roulette Climatique', piece: 'Le Pile ou Face Martien', blackjack: 'Le Blackjack Quantique' };
  table.ouvrir(contenu, noms[jeu] ?? JEUX[page].titre, { focusRetour: visite ? document.querySelector('canvas') : undefined });
}
const enJeu = () => fiche.estOuverte() || table.estOuverte();
let visite = null;
let cine = null;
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
  mouvementReduit: animationsReduites(),
  anomalie: anomalie(),
  enquete: Boolean(salleCourante?.enquete),
});

const hubert = creerHubert({
  conteneur: document.querySelector('[data-hubert]'),
  annonces: document.querySelector('[data-annonces-hubert]'),
  surAction(id) {
    if (id === 'accessible') location.hash = '#/visite';
    else if (id === '3d') location.hash = '#/3d';
    else if (id === 'salles') location.hash = '#/salles';
    else if (id === 'salle') location.hash = `#/visite/${salleParDefaut().id}`;
    else if (id === 'enquete') location.hash = `#/enquete/${salleEnquete().id}`;
    else if (id === 'oeuvre') visite?.allerVersOeuvre();
    else if (id === 'depart') visite?.revenirAuDepart();
    else if (id === 'sans-chrono') {
      chrono.definir(true);
      for (const c of document.querySelectorAll('[data-sans-chrono]')) c.checked = true;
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

/** Plan rapproché d'une œuvre : il s'ouvre à la demande, même si Hubert est réduit ou silencieux. */
function ouvrirFiche(oeuvre, canvas, salle = salleCourante) {
  const enquete = salle?.enquete;
  const suspecte =
    Boolean(enquete) &&
    comparer(enquete.fiches).doublons.some(
      (d) => cleDecouverte(enquete.fiches.find((f) => f.ref === d.de)) === cleDecouverte(oeuvre),
    );
  document.body.classList.add('en-plan');
  fiche.ouvrir(oeuvre, {
    salle,
    anomalie: anomalie(salle),
    suspecte,
    focusRetour: canvas,
    hibouEcran: () => visite?.positionHubert() ?? null,
    cartelEcran: () => visite?.cartelEcran() ?? null,
    quand: () => {
      document.body.classList.remove('en-plan');
      visite?.quitterPlan();
    },
  });
}

function surveillerChrono(reste) {
  const palier = palierChrono(reste);
  if (!palier || palier === palierSignale || !pagePrete || enJeu()) return;
  palierSignale = palier;
  hubert.intervenir('chrono', { palier }, { urgent: true });
}

const chrono = creerChrono({
  barre: document.querySelector('[data-chrono]'),
  valeur: document.querySelector('[data-chrono-valeur]'),
  annonces: document.querySelector('[data-annonces]'),
  surFin: () => afficher(),
  surBattement: surveillerChrono,
  // Le chrono jusqu'à 8 h 01 est retiré de la visite : toujours désactivé, barre masquée.
  recherche: '?chrono=off',
});

function poser(page, titre) {
  principal.replaceChildren(page);
  document.title = titre ? `${titre} · ${NOM}` : NOM;
  if (!premierAffichage) principal.querySelector('h1')?.focus({ preventScroll: true });
  premierAffichage = false;
  window.scrollTo(0, 0);
}

const salleOuverte = (id) => (trouverSalle(id)?.ouverte ? trouverSalle(id) : null);

/** Lieu demandé par l'adresse : une salle, le hall, ou à défaut la salle principale. */
// `#/3d` sans salle entre par le hall, où la statue s'éveille (trois/eveil.js).
const salleDemandee = (id) => (!id || id === 'hall' ? null : salleOuverte(id) ?? salleParDefaut());

const titrer = (titre) => {
  document.title = titre ? `${titre} · ${NOM}` : NOM;
};

let vue3d = null;

/** Le visiteur a changé de lieu dans le monde 3D : tout suit, sans rien recharger. */
function suivre3d(salle) {
  salleCourante = salle;
  majVisite3d(vue3d, salle);
  titrer(`${salle?.nom ?? 'Hall central'} en 3D`);
  accueillir('3d');
}

async function ouvrir3d(salle, courante) {
  const vue = pageVisite3d(salle);
  vue3d = vue;
  poser(vue, `${salle?.nom ?? 'Hall central'} en 3D`);
  accueillir('3d');
  try {
    const { lancerVisite } = await import('./trois/visite.js');
    if (courante !== generation) return;
    const nouvelle = await lancerVisite({
      conteneur: vue,
      depart: salle?.id ?? 'hall',
      base,
      surOeuvre: (oeuvre, id) => ouvrirFiche(oeuvre, vue.querySelector('canvas'), trouverSalle(id)),
      surLieu: (id) => {
        // L'adresse suit la marche sans déclencher « hashchange ».
        history.replaceState(null, '', `#/3d/${id}`);
        suivre3d(salleOuverte(id));
        const annonce = vue.querySelector('[data-lieu]');
        annonce.textContent = salleCourante ? `Vous entrez : ${salleCourante.nom}` : 'Vous êtes dans le hall central';
      },
      surEvenement: (nom) => hubert.intervenir(nom, contexteCommun()),
      delaiImmobile: hubert.delaiImmobile,
      // Clic sur Hubert en 3D : il parle (panneau ouvert), la souris est libérée pour le lire.
      surHubert: () => {
        if (document.pointerLockElement) document.exitPointerLock();
        hubert.parler();
      },
      estSuspendue: enJeu,
    });
    if (courante !== generation) nouvelle.arreter();
    else {
      visite = nouvelle;
      brancherCompagnons(nouvelle);
    }
  } catch (erreur) {
    console.error(erreur);
    if (courante !== generation) return;
    const etat = vue.querySelector('[data-etat]');
    etat.textContent = 'La 3D ne peut pas démarrer sur cet appareil. Utilisez la visite cinématique (lien en haut de page).';
    etat.classList.add('erreur');
  }
}

/**
 * Visite à plusieurs en 3D : on envoie sa position (5 fois par seconde en marchant, toutes les 2 s à l'arrêt,
 * rien hors salon) et on affiche les compagnons présents dans la 3D.
 */
let finCompagnons = () => {};
async function brancherCompagnons(v) {
  const { creerCompagnons3d } = await import('./trois/compagnons3d.js');
  if (visite !== v) return;
  const compagnons = creerCompagnons3d(v, base, journaliser);
  journaliser('visite 3D prête : compagnons branchés');
  if (DEBUG_P2P) globalThis.__visite3d = v;
  const arreterEcoute = ecouterPoses((p) => {
    if (compagnonsEn3d().has(p.pseudo)) compagnons.placer(p.pseudo, p);
    else journaliser('position ignorée : pas en 3D selon son lieu', p.pseudo, JSON.stringify([...compagnonsEn3d()]));
  });
  let derniere = null;
  let quand = 0;
  const minuteur = setInterval(() => {
    const p = v.pose();
    const pose = { x: Math.round(p.x * 100) / 100, y: Math.round(p.y * 100) / 100, z: Math.round(p.z * 100) / 100, auSol: p.auSol };
    const bouge = !derniere || Math.hypot(pose.x - derniere.x, pose.z - derniere.z, pose.y - derniere.y) > 0.02;
    if (bouge || Date.now() - quand > 2000) {
      partagerPose(pose);
      derniere = pose;
      quand = Date.now();
    }
    compagnons.garder(compagnonsEn3d());
  }, 200);
  finCompagnons = () => {
    clearInterval(minuteur);
    arreterEcoute();
    compagnons.liberer();
    finCompagnons = () => {};
  };
}

/** La visite cinématique change de salle : l'adresse et Hubert suivent. */
function suivreCine(salle) {
  salleCourante = salle ?? salleParDefaut();
  history.replaceState(null, '', salle ? `#/visite/${salle.id}` : '#/visite');
  titrer(salle ? `${salle.nom}, visite cinématique` : 'Visite cinématique');
  if (salle) accueillir('salle');
  else situer('menu');
}

function marquerNavigation() {
  const section = location.hash.split('/')[1] ?? '';
  for (const lien of document.querySelectorAll('.entete nav a')) {
    if (lien.getAttribute('href') === `#/${section}`) lien.setAttribute('aria-current', 'page');
    else lien.removeAttribute('aria-current');
  }
}

async function afficher() {
  const [, section, id] = location.hash.split('/');
  marquerNavigation();
  const cinematique = section === 'visite' || (section === 'accessible' && Boolean(salleOuverte(id)));
  // Déjà dans la visite cinématique : un lien déplace la caméra sans recharger.
  if (cinematique && cine && !chrono.estTermine()) {
    cine.allerSalle(salleOuverte(id)?.id);
    return;
  }
  // Déjà dans le musée en 3D : le menu ou un lien déplace le visiteur sans recharger.
  if (section === '3d' && visite && !chrono.estTermine()) {
    fiche.fermer();
    table.fermer();
    const salle = salleDemandee(id);
    suivre3d(salle);
    visite.allerA(salle?.id ?? 'hall').catch((erreur) => console.error(erreur));
    return;
  }
  const courante = ++generation;
  finCompagnons();
  visite?.arreter();
  visite = null;
  cine?.quitter();
  cine = null;
  fiche.fermer();
  pagePrete = false;
  hubert.retirer(cinematique);
  document.body.classList.remove('en-3d', 'en-cine', 'en-plan');
  if (chrono.estTermine()) {
    poser(pageFin(chrono, afficher), 'Fin de la visite');
    accueillir('fin');
    return;
  }
  const salle = salleOuverte(id);
  salleCourante = section === '3d' ? salleDemandee(id) : salle ?? salleParDefaut();
  if (section === 'enquete' && salleCourante.enquete) {
    const decision = () => derniereDecision(lireJournal(salleCourante.id))?.choix;
    const vue = pageEnquete(salleCourante, {
      surChangement: (rejoue) => situer('enquete', { rejoue, decision: decision() }),
    });
    poser(vue, `Enquête : ${salleCourante.enquete.titre}`);
    accueillir('enquete', { rejoue: Boolean(decision()), decision: decision() });
  } else if (section === '3d') {
    document.body.classList.add('en-3d');
    await ouvrir3d(salleCourante, courante);
  } else if (cinematique) {
    const vue = await pageCinematique({ depart: salle?.id, chrono, base, webgl, surSalle: suivreCine });
    if (courante !== generation) {
      vue.quitter();
      return;
    }
    cine = vue;
    document.body.classList.add('en-cine');
    poser(vue, 'Visite cinématique');
    vue.demarrer();
  } else if (section === 'jeux' && Object.hasOwn(JEUX, id ?? '')) {
    poser(JEUX[id].page(), JEUX[id].titre);
    accueillir('menu');
  } else if (section === 'ensemble') {
    poser(pageEnsemble(id), 'Visiter à plusieurs');
    accueillir('menu');
  } else if (section === 'salles' || section === 'accessible') {
    poser(pageMenu(chrono, base), 'Les salles');
    accueillir('menu');
  } else if (section) {
    poser(pageIntrouvable(location.hash), 'Rien ne va plus');
    accueillir('menu');
  } else {
    poser(pageAccueil(chrono, base), '');
    accueillir('accueil');
  }
}

// Le lien d'évitement ne doit pas modifier l'adresse, qui sert à la navigation.
document.querySelector('[data-evitement]').addEventListener('click', (e) => {
  e.preventDefault();
  principal.focus();
});
window.addEventListener('hashchange', afficher);
reprendre();
// Touche H : appeler Hubert (event.code, comme les déplacements).
window.addEventListener('keydown', (e) => {
  if (e.code !== 'KeyH' || e.ctrlKey || e.metaKey || e.altKey || e.repeat || enJeu()) return;
  if (e.target instanceof Element && e.target.closest('textarea, select, input:not([type=checkbox]):not([type=radio])')) return;
  e.preventDefault();
  if (document.pointerLockElement) document.exitPointerLock();
  hubert.appeler();
});
// Touche M : liste des salles en 3D (e.key : la lettre change de place selon le clavier).
window.addEventListener('keydown', (e) => {
  if (e.key?.toLowerCase() !== 'm' || e.ctrlKey || e.metaKey || e.altKey || e.repeat || enJeu()) return;
  const sommaire = principal.querySelector('[data-sommaire]');
  if (sommaire && !(e.target instanceof Element && e.target.closest('input, select, textarea'))) {
    e.preventDefault();
    sommaire.click();
    return;
  }
  const menu = principal.querySelector('.salles-3d');
  if (!menu || (e.target instanceof Element && e.target.closest('input, select, textarea'))) return;
  e.preventDefault();
  if (document.pointerLockElement) document.exitPointerLock();
  menu.open = !menu.open;
  (menu.open ? menu.querySelector('a') : menu.querySelector('summary')).focus();
});
document.querySelector('[data-entete-outils]').append(boutonAnimations('bouton-entete'));
appliquerAnimations();
matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', appliquerAnimations);
chrono.demarrer();
// Si le chrono est déjà à zéro, il a lui-même affiché l'écran de fin.
if (!chrono.estTermine()) afficher();
