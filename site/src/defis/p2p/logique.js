// Visite à plusieurs : logique pure, sans DOM ni réseau.
// Codes de salon, description d'un lieu du musée, journal de discussion gardé chez soi (local-first).

const MOTS = ['hibou', 'coupole', 'vitrine', 'cartel', 'grotte', 'serre', 'chapiteau', 'roulette', 'comete', 'atelier'];
export const TAILLE_MESSAGE = 280;
export const TAILLE_PSEUDO = 24;
export const MAX_JOURNAL = 200;

/** Code facile à dicter à voix haute : un mot du musée et quatre chiffres. */
export function nouveauCode(alea = Math.random) {
  const mot = MOTS[Math.floor(alea() * MOTS.length)];
  return `${mot}-${String(Math.floor(alea() * 10000)).padStart(4, '0')}`;
}

/** Accepte « Hibou 4821 », « hibou-4821 » ou « HIBOU_4821 » ; rend null si le code est inutilisable. */
export function normaliserCode(saisie) {
  const code = String(saisie ?? '')
    .normalize('NFD').replace(/\p{Diacritic}/gu, '')
    .toLowerCase().trim().replace(/[\s_]+/g, '-').replace(/[^a-z0-9-]/g, '');
  return code.length >= 4 && code.length <= 40 ? code : null;
}

/** Retire les caractères de contrôle et coupe à la longueur permise. */
export function nettoyer(texte, max = TAILLE_MESSAGE) {
  return String(texte ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max);
}

/** Lieu lisible à partir d'une adresse du site (#/3d/salle-forte, #/visite, #/jeux/casino…). */
export function decrireLieu(hash, salles) {
  const [, section = '', id] = String(hash ?? '').split('/');
  const salle = salles.find((s) => s.id === id);
  const jeux = { cyber: 'au Cyber Escape Challenge', casino: 'aux machines du casino', pari: 'à Fait réel ou imaginé ?' };
  if (section === 'jeux' && jeux[id]) return `joue ${jeux[id]}`;
  if (section === '3d') return salle ? `visite en 3D : ${salle.nom}` : 'visite en 3D : le hall';
  if (section === 'visite') return salle ? `visite cinématique : ${salle.nom}` : 'visite cinématique';
  if (section === 'enquete' && salle) return `mène l’enquête : ${salle.nom}`;
  if (section === 'salles' || section === 'accessible') return 'consulte la liste des salles';
  if (section === 'ensemble') return 'prépare la visite à plusieurs';
  return 'est à l’accueil';
}

/** Une adresse vaut la peine d'être rejointe si elle mène quelque part dans le musée. */
export const lieuRejoignable = (hash) => /^#\/(3d|visite|jeux|enquete|salles|accessible)(\/|$)/.test(String(hash ?? ''));

/** Valide un message reçu d'un pair : on ne fait confiance à rien de ce qui arrive du réseau. */
export function messageValide(donnee) {
  if (!donnee || typeof donnee !== 'object') return null;
  const texte = nettoyer(donnee.texte);
  const auteur = nettoyer(donnee.auteur, TAILLE_PSEUDO) || 'Anonyme';
  const quand = Number.isFinite(donnee.quand) ? donnee.quand : Date.now();
  return texte ? { texte, auteur, quand } : null;
}

/** Valide l'état partagé par un pair (pseudo et adresse). */
export function etatValide(donnee) {
  if (!donnee || typeof donnee !== 'object') return null;
  const lieu = typeof donnee.lieu === 'string' && donnee.lieu.startsWith('#/') ? donnee.lieu.slice(0, 80) : '#/';
  return { pseudo: nettoyer(donnee.pseudo, TAILLE_PSEUDO) || 'Anonyme', lieu };
}

/** Position 3D d'un compagnon : nombres finis et bornés au musée, pseudo nettoyé ; sinon null. */
export function poseValide(donnee) {
  if (!donnee || typeof donnee !== 'object') return null;
  const nombre = (v, max) => (Number.isFinite(v) && Math.abs(v) <= max ? v : null);
  const x = nombre(donnee.x, 200);
  const y = nombre(donnee.y, 50);
  const z = nombre(donnee.z, 200);
  const pseudo = nettoyer(donnee.pseudo, TAILLE_PSEUDO);
  if (x === null || y === null || z === null || !pseudo) return null;
  return { pseudo, x, y, z, auSol: donnee.auSol !== false };
}

// ---------------------------------------------------------------- journal local

const cle = (code) => `musee-ensemble-${code}`;

export function lireJournal(code, stockage = globalThis.localStorage) {
  try {
    const brut = JSON.parse(stockage?.getItem(cle(code)) ?? '[]');
    return Array.isArray(brut) ? brut.map(messageValide).filter(Boolean) : [];
  } catch {
    return [];
  }
}

/** Ajoute un message et garde les MAX_JOURNAL derniers ; rend le journal enregistré. */
export function ajouterAuJournal(code, message, stockage = globalThis.localStorage) {
  const avant = lireJournal(code, stockage);
  // Deux onglets du même navigateur partagent le stockage : un message déjà noté ne l'est pas deux fois.
  const doublon = avant.some((m) => m.quand === message.quand && m.auteur === message.auteur && m.texte === message.texte);
  const journal = doublon ? avant : [...avant, message].slice(-MAX_JOURNAL);
  try {
    stockage?.setItem(cle(code), JSON.stringify(journal));
  } catch {
    // stockage plein ou indisponible : le journal vit le temps de la page
  }
  return journal;
}

export function effacerJournal(code, stockage = globalThis.localStorage) {
  try {
    stockage?.removeItem(cle(code));
  } catch {
    // rien à effacer
  }
}
