// Images fixes (repli sans 3D) : une vue d'ensemble et une vue par œuvre. Sans navigateur.

function imageValide(image) {
  return image && Array.isArray(image.sources) && image.sources.length > 0 ? image : null;
}

/** Un plan d'ensemble puis un plan par œuvre ; `image` vaut null si aucune n'est disponible. */
export function construirePlans(donnees, manifeste) {
  const salle = manifeste?.salles?.[donnees.id] ?? {};
  const liste = donnees.oeuvres.map((o) => `« ${o.titre} »`).join(', ');
  const plan = (cle, oeuvre, brute, altDefaut) => {
    const image = imageValide(brute);
    const foyer = image?.foyer ?? [0.5, 0.5];
    return {
      cle,
      oeuvre,
      image,
      genre: image?.origine === 'detail' ? 'detail' : oeuvre ? 'oeuvre' : 'ensemble',
      foyer,
      alt: image?.alt || altDefaut,
    };
  };
  return [
    plan('ensemble', null, salle.ensemble, `Vue d’ensemble de la salle « ${donnees.nom} », qui présente ${liste}.`),
    ...donnees.oeuvres.map((o) => plan(o.id, o, salle.oeuvres?.[o.id], o.alt || `Illustration de ${o.titre}.`)),
  ];
}
