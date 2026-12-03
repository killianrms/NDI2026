/** Crée un élément. Les textes passent par des nœuds texte, jamais par du HTML. */
export function el(balise, attributs = {}, ...enfants) {
  const noeud = document.createElement(balise);
  for (const [nom, valeur] of Object.entries(attributs)) {
    if (valeur === undefined || valeur === false || valeur === null) continue;
    noeud.setAttribute(nom, valeur === true ? '' : valeur);
  }
  noeud.append(...enfants.filter((e) => e !== null && e !== undefined && e !== false));
  return noeud;
}
