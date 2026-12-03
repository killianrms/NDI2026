// Copie des fichiers de salles de musee/web vers public/salles, sans navigateur ni Three.js.
import { copyFile, rm, stat } from 'node:fs/promises';
import { join } from 'node:path';

async function trouver(source, noms) {
  for (const nom of noms) {
    try {
      await stat(join(source, nom));
      return nom;
    } catch {
      /* essai suivant */
    }
  }
  return null;
}

/**
 * Copie chaque fichier attendu ; quand sa source a disparu, retire l'ancienne copie pour que le site
 * revienne à sa version de secours au lieu de servir un fichier périmé.
 * @param {{ source: string, destination: string, salles: object[], nomsPossibles: Function, journal?: Console }} options
 */
export async function synchroniser({ source, destination, salles, nomsPossibles, journal = console }) {
  const bilan = { copies: [], retires: [], absents: [] };
  for (const salle of salles) {
    for (const fichier of Object.values(salle.fichiers ?? {})) {
      const nom = await trouver(source, nomsPossibles(salle, fichier));
      const cible = join(destination, fichier);
      if (!nom) {
        const existait = await stat(cible).then(() => true, () => false);
        await rm(cible, { force: true });
        (existait ? bilan.retires : bilan.absents).push(fichier);
        journal.warn(`absent : musee/web/${fichier} (« ${salle.nom} », version de secours)${existait ? ', ancienne copie retirée' : ''}`);
        continue;
      }
      await copyFile(join(source, nom), cible);
      bilan.copies.push(fichier);
      journal.log(`copié : ${nom}${nom === fichier ? '' : ` vers ${fichier}`}`);
    }
  }
  return bilan;
}
