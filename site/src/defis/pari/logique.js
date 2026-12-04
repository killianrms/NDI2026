// « Fait réel ou imaginé ? » : on mise des jetons fictifs sur la nature d'une œuvre du musée.
// Logique pure, sans DOM. Deux intelligences artificielles, toutes deux locales et expliquées :
// - le croupier lit les titres et devine la réponse (classifieur bayésien naïf entraîné sur les autres œuvres) ;
// - la maison apprend de vos réponses (modèle bêta par salle et par nature) : elle tire les cartes où vous
//   vous trompez le plus et fixe ses cotes selon vos chances estimées.
// `alea` rend un nombre dans [0, 1) (Math.random par défaut, injectable pour les tests).

export const MARGE = 0.1; // la maison garde 10 % en moyenne, comme à la roulette climatique
export const CHANCE_BLUFF = 0.25; // au-delà de trois bonnes réponses d'affilée
export const SERIE_BLUFF = 3;
const MEMOIRE_TIRAGE = 6; // une carte ne revient pas avant six tirages

/** Les cartes : une par œuvre des salles ouvertes. */
export function cartes(salles) {
  return salles.filter((s) => s.ouverte).flatMap((s) => s.oeuvres.map((o) => ({
    id: o.id, titre: o.titre, annee: o.annee, cartel: o.cartel, source: o.source ?? null,
    reel: Boolean(o.reel), salleId: s.id, salleNom: s.nom,
  })));
}

// ---------------------------------------------------------------- le croupier : bayésien naïf sur les titres

const VIDES = new Set(['le', 'la', 'les', 'l', 'un', 'une', 'des', 'de', 'du', 'd', 'a', 'au', 'aux', 'et', 'en', 'sur', 'qui', 'par']);

export function mots(titre) {
  return String(titre).normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase()
    .split(/[^a-z0-9]+/).filter((m) => m.length > 1 && !VIDES.has(m));
}

/**
 * Indices de forme, en plus des mots : les faits réels portent des titres descriptifs (longs, en minuscules),
 * les inventions imaginées des noms de produit (une majuscule à chaque mot important).
 */
export function indicesForme(titre) {
  const brut = String(titre).split(/[\s’']+/).slice(1).filter((m) => m.length > 3);
  const majuscules = brut.filter((m) => /^\p{Lu}/u.test(m)).length;
  return [mots(titre).length > 5 ? '#long' : '#court', majuscules >= 1 && majuscules >= brut.length / 2 ? '#nom-propre' : '#phrase'];
}

/** Apprend sur toutes les cartes sauf `exclue` : le croupier ne connaît jamais la réponse de la carte jouée. */
export function entrainer(paquet, exclue) {
  const m = { reel: { docs: 0, mots: 0, compte: new Map() }, imagine: { docs: 0, mots: 0, compte: new Map() }, vocab: new Set() };
  for (const c of paquet) {
    if (c.id === exclue) continue;
    const classe = c.reel ? m.reel : m.imagine;
    classe.docs += 1;
    for (const w of mots(c.titre)) {
      classe.compte.set(w, (classe.compte.get(w) ?? 0) + 1);
      classe.mots += 1;
      m.vocab.add(w);
    }
    for (const w of indicesForme(c.titre)) {
      classe.compte.set(w, (classe.compte.get(w) ?? 0) + 1);
      classe.mots += 1;
      m.vocab.add(w);
    }
  }
  return m;
}

/** Probabilité, selon le croupier, que la carte soit un fait réel (lissage de Laplace). */
export function avisCroupier(modele, titre) {
  const indices = [...mots(titre), ...indicesForme(titre)];
  const v = modele.vocab.size + 1;
  const total = modele.reel.docs + modele.imagine.docs;
  let lr = Math.log((modele.reel.docs + 1) / (total + 2));
  let li = Math.log((modele.imagine.docs + 1) / (total + 2));
  for (const w of indices) {
    lr += Math.log(((modele.reel.compte.get(w) ?? 0) + 1) / (modele.reel.mots + v));
    li += Math.log(((modele.imagine.compte.get(w) ?? 0) + 1) / (modele.imagine.mots + v));
  }
  return 1 / (1 + Math.exp(li - lr));
}

/**
 * Ce que dit le croupier pour cette carte. Il bluffe parfois quand le joueur enchaîne les bonnes réponses :
 * il annonce alors l'inverse de ce qu'il pense. Le bluff est révélé avec la réponse.
 */
export function annonceCroupier(paquet, carte, serie, alea = Math.random) {
  const p = avisCroupier(entrainer(paquet, carte.id), carte.titre);
  const pense = p >= 0.5 ? 'reel' : 'imagine';
  const confiance = Math.max(p, 1 - p);
  const bluff = serie >= SERIE_BLUFF && alea() < CHANCE_BLUFF;
  return { pense, annonce: bluff ? (pense === 'reel' ? 'imagine' : 'reel') : pense, confiance, bluff };
}

// ---------------------------------------------------------------- la maison : ce qu'elle sait de vous

export const profilVide = () => ({ stats: {}, serie: 0, vues: [], parties: 0, justes: 0 });
const cle = (carte) => `${carte.salleId}|${carte.reel ? 'reel' : 'imagine'}`;

/** Chance estimée que vous répondiez juste : moyenne a posteriori d'une loi bêta, avec un a priori optimiste. */
export function chanceJuste(profil, carte) {
  const s = profil.stats[cle(carte)] ?? { justes: 0, faux: 0 };
  return (s.justes + 2) / (s.justes + s.faux + 3);
}

/** Cote proposée : juste au regard de vos chances, moins la marge. Plus vous êtes fort, moins elle paie. */
export const cote = (p) => Math.max(1.1, Math.round(((1 - MARGE) / p) * 10) / 10);

/** Tire une carte, de préférence là où vous vous trompez, sans revenir trop tôt sur une carte vue. */
export function tirer(paquet, profil, alea = Math.random) {
  const libres = paquet.filter((c) => !profil.vues.includes(c.id));
  const choix = libres.length ? libres : paquet;
  const poids = choix.map((c) => (1 - chanceJuste(profil, c)) ** 2 + 0.03);
  let r = alea() * poids.reduce((a, b) => a + b, 0);
  for (let i = 0; i < choix.length; i++) {
    r -= poids[i];
    if (r < 0) return choix[i];
  }
  return choix.at(-1);
}

/** Joue une manche : rend le gain et le nouveau profil (le profil d'entrée n'est pas modifié). */
export function jouer(profil, carte, reponse, mise, coteProposee) {
  const juste = (reponse === 'reel') === carte.reel;
  const k = cle(carte);
  const s = profil.stats[k] ?? { justes: 0, faux: 0 };
  const nouveau = {
    stats: { ...profil.stats, [k]: { justes: s.justes + (juste ? 1 : 0), faux: s.faux + (juste ? 0 : 1) } },
    serie: juste ? profil.serie + 1 : 0,
    vues: [...profil.vues, carte.id].slice(-MEMOIRE_TIRAGE),
    parties: profil.parties + 1,
    justes: profil.justes + (juste ? 1 : 0),
  };
  return { juste, gain: juste ? Math.floor(mise * coteProposee) : 0, profil: nouveau };
}

/** Résumé lisible de ce que la maison a appris, par salle. */
export function bilanParSalle(profil, salles) {
  return salles.filter((s) => s.ouverte).map((s) => {
    const r = profil.stats[`${s.id}|reel`] ?? { justes: 0, faux: 0 };
    const i = profil.stats[`${s.id}|imagine`] ?? { justes: 0, faux: 0 };
    const justes = r.justes + i.justes;
    const total = justes + r.faux + i.faux;
    return { id: s.id, nom: s.nom, justes, total };
  }).filter((b) => b.total > 0);
}

// ---------------------------------------------------------------- mémoire sur l'appareil

const CLE = 'musee-pari';

export function lireProfil(stockage = globalThis.localStorage) {
  try {
    const p = JSON.parse(stockage?.getItem(CLE) ?? 'null');
    if (p && typeof p.stats === 'object' && Array.isArray(p.vues)) return { ...profilVide(), ...p };
  } catch {
    // profil illisible : on repart de zéro
  }
  return profilVide();
}

export function ecrireProfil(profil, stockage = globalThis.localStorage) {
  try {
    stockage?.setItem(CLE, JSON.stringify(profil));
  } catch {
    // stockage indisponible : le profil vit le temps de la page
  }
}

export function oublierProfil(stockage = globalThis.localStorage) {
  try {
    stockage?.removeItem(CLE);
  } catch {
    // rien à effacer
  }
}
