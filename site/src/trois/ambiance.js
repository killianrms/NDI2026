// Ambiance du musée : une seule valeur « nuit », de 0 (jour) à 1 (nuit).
// Version simple : exposition et teinte de la chaîne d'images (rendu.js). Le vrai éclairage nocturne
// (lune, rayons, lampes) pourra lire `nuit()` ou s'abonner avec `surChangement`.

export const JOUR = { exposition: 1, teinte: [1, 1, 1] };
export const NUIT = { exposition: 0.62, teinte: [0.6, 0.72, 1] };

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
