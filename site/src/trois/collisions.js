// Collisions dans le plan horizontal : le visiteur est un cercle, chaque obstacle
// un polygone convexe (empreinte au sol d'une boîte « col_* »). Sans Three.js.

/** Enveloppe convexe de points [x, z] (chaîne monotone). */
export function enveloppeConvexe(points) {
  const tries = [...points].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  if (tries.length < 3) return tries;
  const croix = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
  const moitie = (liste) => {
    const pile = [];
    for (const p of liste) {
      while (pile.length >= 2 && croix(pile.at(-2), pile.at(-1), p) <= 1e-9) pile.pop();
      pile.push(p);
    }
    pile.pop();
    return pile;
  };
  return [...moitie(tries), ...moitie(tries.reverse())];
}

// Boîte [minX, minZ, maxX, maxZ] de chaque polygone, calculée une fois (les polygones ne changent pas).
const boites = new WeakMap();
function boiteDe(polygone) {
  let b = boites.get(polygone);
  if (!b) {
    b = [Infinity, Infinity, -Infinity, -Infinity];
    for (const [x, z] of polygone) {
      b[0] = Math.min(b[0], x);
      b[1] = Math.min(b[1], z);
      b[2] = Math.max(b[2], x);
      b[3] = Math.max(b[3], z);
    }
    boites.set(polygone, b);
  }
  return b;
}

/** Repousse le point hors du polygone (anti-horaire) élargi du rayon. */
function repousser([x, z], polygone, rayon) {
  let dedans = polygone.length >= 3;
  let proche = null;
  for (let i = 0; i < polygone.length; i++) {
    const a = polygone[i];
    const b = polygone[(i + 1) % polygone.length];
    const dx = b[0] - a[0];
    const dz = b[1] - a[1];
    const long2 = dx * dx + dz * dz;
    if (long2 === 0) continue;
    if (dx * (z - a[1]) - dz * (x - a[0]) < 0) dedans = false;
    const t = Math.min(1, Math.max(0, ((x - a[0]) * dx + (z - a[1]) * dz) / long2));
    const px = a[0] + t * dx;
    const pz = a[1] + t * dz;
    const d = Math.hypot(x - px, z - pz);
    if (!proche || d < proche.d) {
      const long = Math.sqrt(long2);
      proche = { d, px, pz, nx: dz / long, nz: -dx / long };
    }
  }
  if (!proche || (!dedans && proche.d >= rayon)) return [x, z];
  // Normale sortante : celle de l'arête si le centre est sur le bord, sinon vers l'extérieur.
  const surBord = proche.d < 1e-9;
  const sens = dedans ? -1 : 1;
  const nx = surBord ? proche.nx : (sens * (x - proche.px)) / proche.d;
  const nz = surBord ? proche.nz : (sens * (z - proche.pz)) / proche.d;
  return [proche.px + nx * rayon, proche.pz + nz * rayon];
}

/**
 * Déplace le visiteur par petits pas (pour ne pas traverser un mur fin).
 * @param {[number, number]} depart
 * @param {[number, number]} deplacement
 * @param {Array<Array<[number, number]>>} obstacles
 * @param {{rayon?: number, limites?: {minX:number,maxX:number,minZ:number,maxZ:number}|null}} options
 */
export function deplacer(depart, deplacement, obstacles, { rayon = 0.3, limites = null } = {}) {
  const distance = Math.hypot(...deplacement);
  const pas = Math.max(1, Math.ceil(distance / 0.05));
  let [x, z] = depart;
  for (let i = 0; i < pas; i++) {
    x += deplacement[0] / pas;
    z += deplacement[1] / pas;
    for (let passe = 0; passe < 2; passe++) {
      for (const obstacle of obstacles) {
        // Polygone convexe : hors de sa boîte élargie du rayon, le point n'est pas touché.
        const b = boiteDe(obstacle);
        if (x < b[0] - rayon || x > b[2] + rayon || z < b[1] - rayon || z > b[3] + rayon) continue;
        [x, z] = repousser([x, z], obstacle, rayon);
      }
    }
    if (limites) {
      x = Math.min(limites.maxX - rayon, Math.max(limites.minX + rayon, x));
      z = Math.min(limites.maxZ - rayon, Math.max(limites.minZ + rayon, z));
    }
  }
  return [x, z];
}
