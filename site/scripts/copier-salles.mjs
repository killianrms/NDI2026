// Copie les fichiers des salles (produits dans ../musee/web) vers public/salles.
// Un fichier absent n'est pas une erreur : le site affiche alors une salle de remplacement.
import { copyFile, mkdir, stat } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { FICHIERS_HALL } from '../src/salles/disposition.js';
import { SALLES, nomsPossibles } from '../src/salles/registre.js';

const site = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const source = resolve(site, '..', 'musee', 'web');
const destination = join(site, 'public', 'salles');

await mkdir(destination, { recursive: true });

async function trouver(salle, fichier) {
  for (const nom of nomsPossibles(salle, fichier)) {
    try {
      await stat(join(source, nom));
      return nom;
    } catch {
      /* essai suivant */
    }
  }
  return null;
}

for (const salle of [...SALLES, FICHIERS_HALL]) {
  for (const fichier of Object.values(salle.fichiers ?? {})) {
    const nom = await trouver(salle, fichier);
    if (!nom) {
      console.warn(`absent : musee/web/${fichier} (« ${salle.nom} », version de secours)`);
      continue;
    }
    await copyFile(join(source, nom), join(destination, fichier));
    console.log(`copié : ${nom}${nom === fichier ? '' : ` vers ${fichier}`}`);
  }
}
