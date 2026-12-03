// Détective de données : calculs et journal des décisions. Sans navigateur.
// Les fiches sources ne sont jamais modifiées : seule la décision change le résultat affiché.

export const DECISIONS = {
  acceptee: 'Correction acceptée',
  'a-verifier': 'Anomalie laissée à vérifier',
};

export function cleDecouverte({ titre, annee }) {
  const nom = String(titre)
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .toLowerCase()
    .replace(/[^a-z0-9]/g, '');
  return `${nom}|${annee}`;
}

/** Rejoue le calcul fiche par fiche, avec et sans la règle. */
export function rejouer(fiches) {
  const vues = new Map();
  let initial = 0;
  return fiches.map((fiche) => {
    const cle = cleDecouverte(fiche);
    const doublonDe = vues.get(cle) ?? null;
    if (!doublonDe) vues.set(cle, fiche.ref);
    initial += 1;
    return { fiche, doublonDe, initial, corrige: vues.size };
  });
}

export function comparer(fiches) {
  const etapes = rejouer(fiches);
  const dernier = etapes.at(-1);
  const doublons = etapes.filter((e) => e.doublonDe).map((e) => ({ ref: e.fiche.ref, de: e.doublonDe }));
  const initial = dernier?.initial ?? 0;
  const corrige = dernier?.corrige ?? 0;
  return { initial, corrige, ecart: initial - corrige, doublons };
}

export const derniereDecision = (journal) => journal.at(-1) ?? null;

/** Résultat à afficher selon la dernière décision consignée. */
export function etatResultat(fiches, journal) {
  const { initial, corrige } = comparer(fiches);
  const decision = derniereDecision(journal)?.choix ?? null;
  if (decision === 'acceptee') return { valeur: corrige, statut: 'Corrigé', resolu: true };
  return {
    valeur: initial,
    statut: decision === 'a-verifier' ? 'Anomalie à vérifier' : 'Non vérifié',
    resolu: false,
  };
}

/** Ajoute une décision au journal (sans effacer les précédentes). Le motif est obligatoire. */
export function consigner(journal, fiches, { choix, motif }, date = new Date()) {
  if (!Object.hasOwn(DECISIONS, choix)) return { erreur: 'Choisissez d’accepter la correction ou de laisser l’anomalie à vérifier.', champ: 'choix' };
  const texte = String(motif ?? '').trim();
  if (!texte) return { erreur: 'Indiquez le motif de votre choix.', champ: 'motif' };
  const { initial, corrige, doublons } = comparer(fiches);
  const entree = { date: date.toISOString(), choix, motif: texte.slice(0, 500), initial, corrige, doublons };
  return { journal: [...journal, entree] };
}

const cleStockage = (salleId) => `musee.enquete.${salleId}`;
const memoire = new Map();
const nonEcrits = new Set(); // salles dont la dernière écriture a échoué : la mémoire de session fait foi

export function lireJournal(salleId, stockage = globalThis.localStorage) {
  if (nonEcrits.has(salleId)) return memoire.get(salleId) ?? [];
  try {
    const brut = JSON.parse(stockage.getItem(cleStockage(salleId)));
    if (Array.isArray(brut)) return brut.filter((e) => e && Object.hasOwn(DECISIONS, e.choix));
  } catch {
    /* stockage indisponible ou contenu illisible */
  }
  return memoire.get(salleId) ?? [];
}

export function ecrireJournal(salleId, journal, stockage = globalThis.localStorage) {
  memoire.set(salleId, journal);
  try {
    stockage.setItem(cleStockage(salleId), JSON.stringify(journal));
    nonEcrits.delete(salleId);
    return true;
  } catch {
    nonEcrits.add(salleId);
    return false;
  }
}
