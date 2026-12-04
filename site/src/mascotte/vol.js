// Vol d'Hubert en 3D : positions cibles, sans Three.js (logique pure, testée).

/** Décalages autour du visiteur, dans son repère (avant, gauche), et hauteur au-dessus des pieds. */
export const PLACE = {
  // Vue à la troisième personne : à gauche et un peu derrière (la caméra est sur l'épaule droite).
  tierce: { avant: -0.35, gauche: 0.85, hauteur: 1.55 },
  // Vue subjective : devant à gauche, sous la ligne des yeux, dans le champ sans masquer le centre.
  premiere: { avant: 1.5, gauche: 0.85, hauteur: 1.3 },
};

/**
 * Places de repli en visite libre, par préférence, quand la place habituelle cache un cartel ou l'œuvre
 * visée ou sort du champ : droite, plus à gauche, plus haut, puis plus petit.
 */
export const REPLIS = {
  tierce: [
    { avant: 0, gauche: -1.05, hauteur: 1.55 },
    { avant: -0.35, gauche: 1.35, hauteur: 1.55 },
    { avant: -0.35, gauche: 0.85, hauteur: 2.25 },
    { avant: 0, gauche: -1.05, hauteur: 2.25 },
    { avant: -0.5, gauche: 0.9, hauteur: 0.9 },
    { avant: 0.2, gauche: 0.45, hauteur: 2.35 },
    { avant: 0.2, gauche: -0.5, hauteur: 2.35, echelle: 0.65 },
    { avant: 0.2, gauche: 0.5, hauteur: 2.45, echelle: 0.55 },
  ],
  premiere: [
    { avant: 1.5, gauche: -0.85, hauteur: 1.3 },
    { avant: 1.5, gauche: 1.25, hauteur: 1.3 },
    { avant: 1.5, gauche: 0.85, hauteur: 2 },
    { avant: 1.5, gauche: -0.85, hauteur: 2 },
    { avant: 1.5, gauche: 0.35, hauteur: 1.15, echelle: 0.65 },
    { avant: 1.5, gauche: 0.4, hauteur: 2.1, echelle: 0.65 },
    { avant: 1.5, gauche: -0.4, hauteur: 2.1, echelle: 0.55 },
    { avant: 1.5, gauche: 0.3, hauteur: 1.05, echelle: 0.45 },
  ],
};

/** Au-delà de cette distance (téléportation, changement de salle), Hubert rejoint directement le visiteur. */
export const DISTANCE_SAUT = 4;

/**
 * Position voulue à côté du visiteur.
 * @param {{x:number, y:number, z:number}} corps pieds du visiteur
 * @param {number} lacet orientation du regard (0 : vers -Z)
 * @param {'tierce'|'premiere'} vue
 */
export function cibleSuivi(corps, lacet, vue = 'tierce', place = null) {
  const p = place ?? PLACE[vue] ?? PLACE.tierce;
  const avant = [-Math.sin(lacet), -Math.cos(lacet)];
  const gauche = [-Math.cos(lacet), Math.sin(lacet)];
  return {
    x: corps.x + avant[0] * p.avant + gauche[0] * p.gauche,
    y: corps.y + p.hauteur,
    z: corps.z + avant[1] * p.avant + gauche[1] * p.gauche,
  };
}

/**
 * Place d'Hubert pendant l'examen d'une œuvre : entre l'œuvre et la caméra, décalé sur la droite
 * de l'image et un peu au-dessus, pour ne cacher ni l'œuvre (au centre) ni le dialogue (en bas).
 * @param {[number, number, number]} position caméra
 * @param {[number, number, number]} cible point visé (l'œuvre)
 */
export function placeExamen(position, cible, { aspect = 16 / 9, fov = 48 } = {}) {
  const d = cible.map((c, i) => c - position[i]);
  const distance = Math.hypot(...d) || 1;
  const horiz = Math.hypot(d[0], d[2]) || 1;
  // Droite de l'image, dans le plan horizontal.
  const droite = [-d[2] / horiz, 0, d[0] / horiz];
  const profondeur = Math.min(distance * 0.7, Math.max(0.9, distance - 0.7)); // depuis la caméra
  // Environ 29 degrés à droite de l'axe ; moins sur un écran étroit, pour rester dans l'image.
  const cote = profondeur * Math.min(0.55, 0.7 * Math.tan((fov * Math.PI) / 360) * aspect);
  const point = [0, 1, 2].map((i) => position[i] + (d[i] / distance) * profondeur + droite[i] * cote);
  point[1] += profondeur * (aspect < 1 ? 0.18 : 0.12); // en portrait : plus haut, pour dégager l'œuvre
  return { x: point[0], y: point[1], z: point[2] };
}

/** Arrivée pendant l'éveil de la statue : début et durée du vol (s, temps de l'éveil). */
export const ARRIVEE = { debut: 13.5, duree: 2.6 };

/**
 * Point du vol d'arrivée : depuis le haut et le fond de la nef (devant le visiteur), courbe douce
 * jusqu'à sa place de suivi `fin`. u va de 0 à 1 (lissé ici).
 */
export function vol(fin, lacet, u) {
  const t = Math.min(1, Math.max(0, u));
  const s = t * t * (3 - 2 * t);
  const avant = [-Math.sin(lacet), -Math.cos(lacet)];
  const gauche = [-Math.cos(lacet), Math.sin(lacet)];
  const depart = { x: fin.x + avant[0] * 7 - gauche[0] * 1.5, y: fin.y + 3, z: fin.z + avant[1] * 7 - gauche[1] * 1.5 };
  const controle = { x: fin.x + avant[0] * 2.5 + gauche[0] * 2.2, y: fin.y + 1.2, z: fin.z + avant[1] * 2.5 + gauche[1] * 2.2 };
  const b = (k) => (1 - s) ** 2 * depart[k] + 2 * (1 - s) * s * controle[k] + s * s * fin[k];
  return { x: b('x'), y: b('y'), z: b('z') };
}

/** Différence d'angle ramenée dans ]-π ; π]. */
export function ecartAngle(de, vers) {
  let a = (vers - de) % (2 * Math.PI);
  if (a > Math.PI) a -= 2 * Math.PI;
  if (a <= -Math.PI) a += 2 * Math.PI;
  return a;
}

/** Lacet (rotation autour de Y) pour qu'un objet regardant vers +Z se tourne vers (dx, dz). */
export const lacetVers = (dx, dz) => Math.atan2(dx, dz);
