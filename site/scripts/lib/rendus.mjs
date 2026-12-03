// Choix des rendus Blender à utiliser. Fonctions pures, testées sans disque.

const enSoulignes = (texte) => texte.replace(/-/g, '_');

/** Noms de dossiers acceptés dans musee/rendus pour une salle. */
export function dossiersPossibles(salle) {
  const mots = salle.id.split('-').filter((m) => m !== 'salle' && m !== 'concours');
  return [...new Set([salle.rendus?.dossier, enSoulignes(salle.id), salle.id, ...mots].filter(Boolean))];
}

/** Noms de fichier (sans extension) acceptés pour le plan d'une œuvre. */
export function nomsPlan(salle, oeuvre) {
  const court = oeuvre.id.replace(/^oeuvre_/, '');
  const noms = [`piece_${court}`, `piece_${court.split('_')[0]}`];
  // « piece_implant » serait ambigu si deux œuvres commencent par le même mot.
  const mot = court.split('_')[0];
  if (salle.oeuvres.filter((o) => o.id.replace(/^oeuvre_/, '').split('_')[0] === mot).length > 1) noms.pop();
  if (salle.rendus?.principale === oeuvre.id) noms.push('piece');
  return noms;
}

/** Numéro d'itération d'un dossier « it3 » ; les fichiers posés à la racine comptent pour 0. */
export const rangIteration = (nom) => (/^it(\d+)$/i.test(nom) ? Number(nom.slice(2)) : null);

/**
 * Pour chaque plan, le fichier de l'itération la plus récente qui le contient.
 * @param {Array<{rang:number, fichiers:Array<{nom:string}>}>} iterations
 */
export function choisirRendus(salle, iterations) {
  const triees = [...iterations].sort((a, b) => b.rang - a.rang);
  const chercher = (noms) => {
    // Un nom précis l'emporte sur « piece », même dans une itération plus ancienne.
    for (const nom of noms) {
      for (const iteration of triees) {
        const f = iteration.fichiers.find((x) => x.nom.replace(/\.(png|jpe?g|webp)$/i, '').toLowerCase() === nom);
        if (f) return f;
      }
    }
    return null;
  };
  const oeuvres = {};
  for (const oeuvre of salle.oeuvres) {
    const f = chercher(nomsPlan(salle, oeuvre));
    if (f) oeuvres[oeuvre.id] = f;
  }
  return { ensemble: chercher(['ensemble']), oeuvres };
}

/** Textes alternatifs d'un fichier alt.md : un titre « ## chemin/image.png » par image. */
export function lireAlternatives(markdown) {
  const textes = new Map();
  for (const bloc of String(markdown).split(/^## +/m).slice(1)) {
    const [titre, ...corps] = bloc.split('\n');
    const texte = corps.join(' ').replace(/\s+/g, ' ').trim();
    if (texte) textes.set(titre.trim().replaceAll('\\', '/'), texte);
  }
  return textes;
}
