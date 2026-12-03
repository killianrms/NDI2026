// Logique du compte à rebours, sans dépendance au navigateur.

export const HEURE_FIN = { heure: 8, minute: 1 };

/** Prochaine occurrence strictement future de 8 h 01, en heure locale. */
export function prochaineFin(maintenant = new Date(), { heure, minute } = HEURE_FIN) {
  const fin = new Date(maintenant);
  fin.setHours(heure, minute, 0, 0);
  if (fin <= maintenant) {
    fin.setDate(fin.getDate() + 1);
    fin.setHours(heure, minute, 0, 0);
  }
  return fin;
}

/**
 * Paramètre d'URL de test : ?chrono=10 (secondes restantes), ?chrono=off (désactivé).
 * Toute autre valeur est ignorée.
 */
export function lireParametre(recherche = '') {
  const valeur = new URLSearchParams(recherche).get('chrono');
  if (valeur === null) return { desactive: false, secondes: null };
  if (/^(off|non)$/i.test(valeur)) return { desactive: true, secondes: null };
  if (/^\d+$/.test(valeur)) return { desactive: false, secondes: Number(valeur) };
  return { desactive: false, secondes: null };
}

export function calculerFin(maintenant, parametre) {
  return parametre.secondes === null
    ? prochaineFin(maintenant)
    : new Date(maintenant.getTime() + parametre.secondes * 1000);
}

export function secondesRestantes(fin, maintenant = new Date()) {
  return Math.max(0, Math.ceil((fin - maintenant) / 1000));
}

export function formater(secondes) {
  const h = Math.floor(secondes / 3600);
  const m = Math.floor((secondes % 3600) / 60);
  const s = secondes % 60;
  return [h, m, s].map((n) => String(n).padStart(2, '0')).join(':');
}

/** Annonce destinée aux lecteurs d'écran au franchissement d'un seuil, sinon null. */
export function annonce(avant, apres) {
  for (const [seuil, message] of [
    [60, 'Il reste une minute avant la fin de la visite.'],
    [300, 'Il reste cinq minutes avant la fin de la visite.'],
    [3600, 'Il reste une heure avant la fin de la visite.'],
  ]) {
    if (avant > seuil && apres <= seuil && apres > 0) return message;
  }
  return null;
}
