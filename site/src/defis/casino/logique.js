// Casino du Futur : logique pure des jeux, sans DOM. Jetons fictifs, aucun argent réel.
// Chaque jeu expose ses vraies chances et son retour moyen : le hasard est montré, pas caché.
// `alea` est une fonction qui rend un nombre dans [0, 1) (Math.random par défaut, injectable pour les tests).

export const SOLDE_INITIAL = 100;

// ---------------------------------------------------------------- bandit manchot solaire

export const SYMBOLES = [
  { id: 'soleil', nom: 'soleil', signe: '☀' },
  { id: 'lune', nom: 'lune', signe: '☾' },
  { id: 'etoile', nom: 'étoile', signe: '✦' },
  { id: 'comete', nom: 'comète', signe: '☄' },
];
export const GAINS_BANDIT = { soleil: 30, autre: 8 }; // multiplicateurs de la mise

/** Chances exactes : 4 symboles sur 3 rouleaux, 64 combinaisons équiprobables. */
export function chancesBandit() {
  const total = SYMBOLES.length ** 3;
  const jackpot = 1 / total;
  const brelan = (SYMBOLES.length - 1) / total;
  return { total, jackpot, brelan, retour: jackpot * GAINS_BANDIT.soleil + brelan * GAINS_BANDIT.autre };
}

export function tirerBandit(mise, alea = Math.random) {
  const rouleaux = [0, 1, 2].map(() => SYMBOLES[Math.floor(alea() * SYMBOLES.length)]);
  const identiques = rouleaux.every((s) => s.id === rouleaux[0].id);
  const multiplicateur = !identiques ? 0 : rouleaux[0].id === 'soleil' ? GAINS_BANDIT.soleil : GAINS_BANDIT.autre;
  return { rouleaux, gain: mise * multiplicateur };
}

// ---------------------------------------------------------------- roulette climatique

export const METEOS = [
  { id: 'soleil', nom: 'Soleil' },
  { id: 'pluie', nom: 'Pluie' },
  { id: 'nuages', nom: 'Nuages' },
  { id: 'neige', nom: 'Neige' },
];
export const MARGE_ROULETTE = 0.1; // la maison garde 10 % de chaque mise en moyenne

/** Prévision du lendemain : des probabilités qui somment à 1, arrondies au pour cent. */
export function prevoir(alea = Math.random) {
  const poids = METEOS.map(() => 0.15 + alea());
  const somme = poids.reduce((a, b) => a + b, 0);
  const pourcents = poids.map((p) => Math.max(5, Math.round((p / somme) * 100)));
  pourcents[0] += 100 - pourcents.reduce((a, b) => a + b, 0);
  return Object.fromEntries(METEOS.map((m, i) => [m.id, pourcents[i] / 100]));
}

/** Gain si l'on gagne : juste au regard des chances, moins la marge de la maison. */
export const multiplicateurMeteo = (probabilite) => Math.round(((1 - MARGE_ROULETTE) / probabilite) * 10) / 10;

export function tirerMeteo(prevision, alea = Math.random) {
  let r = alea();
  for (const m of METEOS) {
    r -= prevision[m.id];
    if (r < 0) return m.id;
  }
  return METEOS[METEOS.length - 1].id;
}

export function jouerMeteo(pari, mise, prevision, alea = Math.random) {
  const temps = tirerMeteo(prevision, alea);
  return { temps, gain: temps === pari ? Math.floor(mise * multiplicateurMeteo(prevision[pari])) : 0 };
}

// ---------------------------------------------------------------- pile ou face martien

export const PESANTEUR_MARS = 3.71; // m/s², contre 9,81 sur Terre
export const MULTIPLICATEUR_PIECE = 1.9;
/** Durée de chute d'une pièce lancée à 1,5 m de haut : t = racine(2h / g). */
export const dureeChute = (hauteur = 1.5, g = PESANTEUR_MARS) => Math.sqrt((2 * hauteur) / g);
/** On peut encore changer d'avis pendant les deux premiers tiers de la chute. */
export const FENETRE_CHANGEMENT = 2 / 3;

export function lancerPiece(choix, mise, alea = Math.random) {
  const face = alea() < 0.5 ? 'pile' : 'face';
  return { face, gain: face === choix ? Math.floor(mise * MULTIPLICATEUR_PIECE) : 0 };
}

// ---------------------------------------------------------------- blackjack quantique

const VALEURS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 10, 10, 10, 11]; // as compté 11, réduit à 1 si besoin
export const tirerCarte = (alea = Math.random) => VALEURS[Math.floor(alea() * VALEURS.length)];

/** Une carte quantique vaut 10 ou as (11) tant qu'on ne l'a pas observée. */
export const CARTE_QUANTIQUE = 'q';

export function total(main) {
  let somme = 0;
  let as = 0;
  for (const c of main) {
    const v = c === CARTE_QUANTIQUE ? 10 : c; // pour l'affichage, la valeur basse sûre
    somme += v;
    if (v === 11) as += 1;
  }
  while (somme > 21 && as > 0) {
    somme -= 10;
    as -= 1;
  }
  return somme;
}

/** Fait s'effondrer les cartes quantiques : 10 ou as, une chance sur deux. */
export const effondrer = (main, alea = Math.random) => main.map((c) => (c === CARTE_QUANTIQUE ? (alea() < 0.5 ? 10 : 11) : c));

export function jeuCroupier(visible, alea = Math.random) {
  const main = [visible, tirerCarte(alea)];
  while (total(main) < 17) main.push(tirerCarte(alea));
  return main;
}

/** Résultat d'une main finie (cartes quantiques déjà effondrées) contre le croupier. */
export function issue(joueur, croupier) {
  const j = total(joueur);
  const c = total(croupier);
  if (j > 21) return 'perdu';
  if (c > 21 || j > c) return 'gagne';
  return j === c ? 'egalite' : 'perdu';
}

/** Joue une décision jusqu'au bout : tirer une carte puis rester, ou rester tout de suite. */
function simuler(joueur, visible, action, alea) {
  let main = effondrer(joueur, alea);
  if (action === 'tirer') main = [...main, tirerCarte(alea)];
  return issue(main, jeuCroupier(visible, alea));
}

/**
 * Conseil de l'IA : chances estimées par simulation (méthode de Monte-Carlo) pour chaque décision.
 * Renvoie { tirer, rester } : probabilités de gagner, d'égalité et de perdre.
 */
export function conseilIA(joueur, visible, essais = 4000, alea = Math.random) {
  const resultat = {};
  for (const action of ['tirer', 'rester']) {
    const compte = { gagne: 0, egalite: 0, perdu: 0 };
    for (let i = 0; i < essais; i++) compte[simuler(joueur, visible, action, alea)] += 1;
    resultat[action] = { gagne: compte.gagne / essais, egalite: compte.egalite / essais, perdu: compte.perdu / essais };
  }
  resultat.meilleur = resultat.tirer.gagne > resultat.rester.gagne ? 'tirer' : 'rester';
  return resultat;
}

// ---------------------------------------------------------------- jetons

const CLE = 'musee-jetons';

export function lireSolde(stockage = globalThis.localStorage) {
  try {
    const v = Number(stockage?.getItem(CLE));
    return Number.isFinite(v) && v > 0 ? v : stockage?.getItem(CLE) === '0' ? 0 : SOLDE_INITIAL;
  } catch {
    return SOLDE_INITIAL;
  }
}

export function ecrireSolde(solde, stockage = globalThis.localStorage) {
  try {
    stockage?.setItem(CLE, String(Math.max(0, Math.round(solde))));
  } catch {
    // stockage indisponible (navigation privée) : le solde vit le temps de la page
  }
}
