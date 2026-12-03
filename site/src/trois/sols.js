// Sols praticables (escaliers, rampes, mezzanine), sans Three.js.
// Les triangles viennent des maillages `sol_*` d'un GLB, en coordonnées du monde.
// Le sol par défaut est le plan y = 0.

export const MARCHE_MAX = 0.35; // hauteur de marche franchissable, en mètres
export const PENTE_MIN = 0.5; // composante verticale minimale de la normale (pente de 60° au plus)
const CELLULE = 1; // grille d'accélération, en mètres

/**
 * @param {Array<[number, number, number]>[]} triangles trois sommets [x, y, z] par triangle
 * @returns {{ hauteur: (x: number, z: number, plafond: number) => number,
 *   obstrue: (x: number, z: number, bas: number, haut: number) => boolean, nombre: number }}
 */
export function creerSols(triangles = []) {
  const grille = new Map();
  const retenus = [];
  for (const [a, b, c] of triangles) {
    // Normale (non normalisée) puis sa part verticale.
    const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    const vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2];
    const nx = uy * vz - uz * vy;
    const ny = uz * vx - ux * vz;
    const nz = ux * vy - uy * vx;
    const n = Math.hypot(nx, ny, nz);
    if (n < 1e-9 || Math.abs(ny) / n < PENTE_MIN) continue; // face verticale ou trop pentue
    const t = { a, b, c, nx, ny, nz };
    const indice = retenus.push(t) - 1;
    const [minX, maxX] = [Math.min(a[0], b[0], c[0]), Math.max(a[0], b[0], c[0])];
    const [minZ, maxZ] = [Math.min(a[2], b[2], c[2]), Math.max(a[2], b[2], c[2])];
    for (let i = Math.floor(minX / CELLULE); i <= Math.floor(maxX / CELLULE); i++) {
      for (let k = Math.floor(minZ / CELLULE); k <= Math.floor(maxZ / CELLULE); k++) {
        const cle = `${i},${k}`;
        if (!grille.has(cle)) grille.set(cle, []);
        grille.get(cle).push(indice);
      }
    }
  }

  /** Hauteurs des surfaces à la verticale de (x, z). */
  function hauteursEn(x, z) {
    const liste = grille.get(`${Math.floor(x / CELLULE)},${Math.floor(z / CELLULE)}`);
    const ys = [];
    if (!liste) return ys;
    for (const i of liste) {
      const { a, b, c, nx, ny, nz } = retenus[i];
      // Point dans le triangle projeté sur XZ (signes des trois produits).
      const s1 = (b[0] - a[0]) * (z - a[2]) - (b[2] - a[2]) * (x - a[0]);
      const s2 = (c[0] - b[0]) * (z - b[2]) - (c[2] - b[2]) * (x - b[0]);
      const s3 = (a[0] - c[0]) * (z - c[2]) - (a[2] - c[2]) * (x - c[0]);
      const e = 1e-9;
      if ((s1 < -e || s2 < -e || s3 < -e) && (s1 > e || s2 > e || s3 > e)) continue;
      ys.push(a[1] - (nx * (x - a[0]) + nz * (z - a[2])) / ny);
    }
    return ys;
  }

  return {
    nombre: retenus.length,
    /** Surface la plus haute qui ne dépasse pas `plafond` (le sol y = 0 compte toujours). */
    hauteur(x, z, plafond) {
      let h = 0;
      for (const y of hauteursEn(x, z)) if (y <= plafond + 1e-6 && y > h) h = y;
      return h;
    },
    /** Vrai si une surface se trouve strictement entre `bas` et `haut` : trop haute pour une marche, trop basse pour passer dessous. */
    obstrue(x, z, bas, haut) {
      return hauteursEn(x, z).some((y) => y > bas + 1e-6 && y < haut);
    },
  };
}
