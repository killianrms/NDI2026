// Ambiance du musée : une seule valeur « nuit », de 0 (jour) à 1 (nuit).
// Ici : exposition et teinte de la chaîne d'images (rendu.js), presque neutres. Le contraste
// jour et nuit vient des lumières (lune bleutée contre lampes ambrées, eclairage.js), branchées
// par `surChangement` (monde.definirNuit).

export const JOUR = { exposition: 1, teinte: [1, 1, 1] };
export const NUIT = { exposition: 1.05, teinte: [0.95, 0.97, 1.02] };

const lisse = (x) => x * x * (3 - 2 * x);

/** Réglages de la chaîne d'images pour une valeur de nuit (bornée entre 0 et 1). */
export function ambianceDe(nuit) {
  const k = lisse(Math.min(1, Math.max(0, Number(nuit) || 0)));
  const mel = (a, b) => a + (b - a) * k;
  return {
    exposition: mel(JOUR.exposition, NUIT.exposition),
    teinte: JOUR.teinte.map((v, i) => mel(v, NUIT.teinte[i])),
  };
}

/**
 * @param {{ ambiance?: { exposition: number, teinte: { value: { set: Function } } } }} rendu
 * @returns {{ definirAmbiance: (nuit: number) => void, nuit: () => number, surChangement: (f: Function) => () => void }}
 */
export function creerAmbiance(rendu) {
  let valeur = 0;
  const abonnes = new Set();
  function definirAmbiance(nuit) {
    valeur = Math.min(1, Math.max(0, Number(nuit) || 0));
    const { exposition, teinte } = ambianceDe(valeur);
    if (rendu?.ambiance) {
      rendu.ambiance.exposition = exposition;
      rendu.ambiance.teinte.value.set(...teinte);
      if (rendu.ambiance.nuit) rendu.ambiance.nuit.value = valeur;
    }
    for (const f of abonnes) f(valeur);
  }
  return {
    definirAmbiance,
    nuit: () => valeur,
    surChangement(f) {
      abonnes.add(f);
      return () => abonnes.delete(f);
    },
  };
}
