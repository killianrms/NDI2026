// Copie les fichiers des salles (produits dans ../musee/web) vers public/salles.
// Un fichier absent n'est pas une erreur : le site affiche alors une salle de remplacement,
// et une ancienne copie de ce fichier est retirée.
import { mkdir } from 'node:fs/promises';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { FICHIERS_HALL } from '../src/salles/disposition.js';
import { SALLES, nomsPossibles } from '../src/salles/registre.js';
import { synchroniser } from './lib/copie.mjs';

const site = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const source = resolve(site, '..', 'musee', 'web');
const destination = join(site, 'public', 'salles');

await mkdir(destination, { recursive: true });
await synchroniser({ source, destination, salles: [...SALLES, FICHIERS_HALL], nomsPossibles });
