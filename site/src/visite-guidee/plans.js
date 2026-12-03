// Plans de la visite guidée et mouvements de caméra sur images fixes. Sans navigateur.

const borner = (v, min = 0, max = 1) => Math.min(max, Math.max(min, v));

/** Avancée d'un plan dans la fenêtre : 0 quand il entre par le bas, 1 quand il sort par le haut. */
export function progression(haut, hauteur, fenetre) {
  const course = hauteur + fenetre;
  return course > 0 ? borner((fenetre - haut) / course) : 0;
}

/** Zoom, travelling et fondu de l'image pour une avancée p. Seule l'image s'estompe, jamais le texte. */
export function mouvement(p, genre, rang = 0) {
  const opacite = borner(Math.min(0.35 + p * 2.6, (1 - p) * 4 + 0.3));
  if (genre === 'ensemble') return { echelle: 1.03 + 0.2 * p, x: 0, opacite };
  if (genre === 'detail') return { echelle: 1.9 + 0.3 * p, x: 0, opacite };
  const sens = rang % 2 ? 1 : -1;
  // Le décalage (en %) reste couvert par l'agrandissement : aucun bord vide.
  return { echelle: 1.14 + 0.1 * p, x: sens * (5 - 10 * p), opacite };
}

/** Position immobile, pour les animations réduites. */
export const cadreFixe = (genre) => ({ echelle: genre === 'detail' ? 2 : 1, x: 0, opacite: 1 });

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
      // La carte de texte se place du côté opposé au sujet.
      cote: oeuvre && foyer[0] < 0.5 ? 'droite' : 'gauche',
      alt: image?.alt || altDefaut,
    };
  };
  return [
    plan('ensemble', null, salle.ensemble, `Vue d’ensemble de la salle « ${donnees.nom} », qui présente ${liste}.`),
    ...donnees.oeuvres.map((o) => plan(o.id, o, salle.oeuvres?.[o.id], o.alt || `Illustration de ${o.titre}.`)),
  ];
}
