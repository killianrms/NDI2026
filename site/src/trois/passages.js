// Géométrie des portes, sans Three.js. Une porte : centre au sol (x, z), normale (nx, nz)
// tournée vers la salle, demi-largeur.

/** Vrai si le visiteur, tout près de la porte, avance vers elle. */
export function franchit(porte, [x, z], [dx, dz]) {
  const { nx, nz } = porte;
  const profondeur = (x - porte.x) * nx + (z - porte.z) * nz;
  const lateral = Math.abs((x - porte.x) * -nz + (z - porte.z) * nx);
  const vers = -(dx * nx + dz * nz);
  return lateral < porte.demiLargeur && profondeur < 0.65 && profondeur > -0.4 && vers > Math.hypot(dx, dz) * 0.3 && vers > 0;
}

/** Normale d'axe tournée d'un point du mur vers l'intérieur de la salle. */
export function normaleVers([x, z], [cx, cz] = [0, 0]) {
  const dx = cx - x;
  const dz = cz - z;
  return Math.abs(dx) > Math.abs(dz) ? [Math.sign(dx), 0] : [0, Math.sign(dz) || -1];
}
