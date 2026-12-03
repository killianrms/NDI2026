// Chargement des fichiers d'une salle. Ne lève jamais : un fichier absent ou
// illisible donne null, et le site utilise alors ses contenus de secours.
import { normaliserSalle } from './donnees.js';

async function telecharger(url, fetchImpl) {
  try {
    const reponse = await fetchImpl(url, { cache: 'no-cache' });
    return reponse.ok ? reponse : null;
  } catch {
    return null;
  }
}

export async function chargerDonnees(salle, { base = './', fetchImpl = globalThis.fetch } = {}) {
  let json = null;
  if (salle.fichiers?.json) {
    const reponse = await telecharger(`${base}salles/${salle.fichiers.json}`, fetchImpl);
    if (reponse) {
      try {
        json = JSON.parse((await reponse.text()).replace(/^﻿/, ''));
      } catch {
        // Un serveur de développement peut répondre une page HTML pour un fichier absent.
        json = null;
      }
    }
  }
  return { ...normaliserSalle(salle, json), jsonLu: json !== null };
}

/** Contenu binaire du GLB, ou null si le fichier est absent ou n'est pas un GLB. */
export async function chargerGlb(salle, { base = './', fetchImpl = globalThis.fetch } = {}) {
  if (!salle.fichiers?.glb) return null;
  const reponse = await telecharger(`${base}salles/${salle.fichiers.glb}`, fetchImpl);
  if (!reponse) return null;
  try {
    const tampon = await reponse.arrayBuffer();
    if (tampon.byteLength < 12) return null;
    return new DataView(tampon).getUint32(0, true) === 0x46546c67 ? tampon : null;
  } catch {
    return null;
  }
}
