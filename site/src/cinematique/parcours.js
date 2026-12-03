// Étapes de la visite cinématique, déduites des seules données (salles et œuvres). Sans navigateur.

/** Le hall, puis pour chaque salle son entrée et chacune de ses œuvres, puis l'épilogue. */
export function construireEtapes(salles) {
  const etapes = [{ type: 'hall', salle: null, oeuvre: null, cle: 'hall' }];
  salles.forEach((salle, rangSalle) => {
    etapes.push({ type: 'salle', salle, oeuvre: null, cle: salle.id, rangSalle });
    salle.oeuvres.forEach((oeuvre, rang) => {
      etapes.push({ type: 'oeuvre', salle, oeuvre, cle: `${salle.id}/${oeuvre.id}`, rangSalle, rang });
    });
  });
  etapes.push({ type: 'fin', salle: null, oeuvre: null, cle: 'fin' });
  return etapes;
}

export const borner = (i, etapes) => Math.max(0, Math.min(etapes.length - 1, i));

/** Rang de l'entrée d'une salle, ou 0 (le hall) si elle est inconnue. */
export const rangDeSalle = (etapes, id) => Math.max(0, etapes.findIndex((e) => e.type === 'salle' && e.salle.id === id));

/** « Passer la salle » : l'entrée de la salle suivante, sinon l'épilogue. */
export function salleSuivante(etapes, i) {
  const j = etapes.findIndex((e, k) => k > i && (e.type === 'salle' || e.type === 'fin'));
  return j < 0 ? etapes.length - 1 : j;
}

/** Repères d'une fiche : uniquement des faits présents dans les données. */
export function pointsCles(etape) {
  const { type, salle, oeuvre } = etape;
  if (type === 'salle') {
    const annees = salle.oeuvres.map((o) => o.annee).filter(Boolean);
    return [
      ['Domaine', salle.theme],
      ['Œuvres exposées', String(salle.oeuvres.length)],
      annees.length ? ['Période', periode(annees)] : null,
    ].filter(Boolean);
  }
  if (type !== 'oeuvre') return [];
  return [
    oeuvre.annee ? ['Année', String(oeuvre.annee)] : null,
    ['Domaine', salle.theme],
    ['Dans la salle', `Œuvre ${etape.rang + 1} sur ${salle.oeuvres.length}`],
    ...(oeuvre.points ?? []).map((p) => ['À retenir', p]),
  ].filter(Boolean);
}

function periode(annees) {
  const min = Math.min(...annees);
  const max = Math.max(...annees);
  return min === max ? String(min) : `${min} à ${max}`;
}

export function titreEtape({ type, salle, oeuvre }) {
  if (type === 'oeuvre') return oeuvre.titre;
  if (type === 'salle') return salle.nom;
  return type === 'hall' ? 'Hall central' : 'Fin du parcours';
}
