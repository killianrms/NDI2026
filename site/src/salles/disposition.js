// Disposition du musée : la seule source de vérité pour le site et pour le hall modélisé.
// Données pures, sans Three.js. Unités en mètres, repère glTF (Y vers le haut, nord = -Z).
// Valeurs alignées sur musee/carte/DISPOSITION-NEF.md et GABARIT-SALLES.md.

/**
 * Gabarit des salles (`nef-15x20`), dans leur repère propre : origine au centre, au sol ;
 * intérieur x de -7,5 à 7,5 et z de -10 à 10 ; entrée unique centrée dans le mur +Z
 * (4 m sur 3,4 m) ; fenêtres dans le mur du fond (-Z).
 */
export const GABARIT = {
  nom: 'nef-15x20',
  demiLargeur: 7.5,
  demiProfondeur: 10,
  hauteur: 6,
  mur: 0.3,
  entree: { largeur: 4, hauteur: 3.4 },
  depart: [0, 8],
};

const { demiLargeur: L, demiProfondeur: P, mur: M, hauteur: H, entree: E } = GABARIT;

// Boîtes du gabarit [nom, minX, minY, minZ, maxX, maxY, maxZ] : murs des salles provisoires,
// et collisions de secours pour un GLB qui n'en fournirait pas. Le mur de l'entrée se confond
// avec le mur de la nef (épaisseur 0,5 m), la salle commence sur sa face extérieure.
export const COQUE = [
  ['Mur_gauche', -L - M, 0, -P - M, -L, H, P + M],
  ['Mur_droit', L, 0, -P - M, L + M, H, P + M],
  ['Mur_fond', -L - M, 0, -P - M, L + M, H, -P],
  ['Mur_entree_a', -L - M, 0, P, -E.largeur / 2, H, P + M],
  ['Mur_entree_b', E.largeur / 2, 0, P, L + M, H, P + M],
  ['Mur_entree_linteau', -E.largeur / 2, E.hauteur, P, E.largeur / 2, H, P + M],
];

/** Nef rectangulaire : intérieur x de -10 à 10, z de -27 à 27, murs de 0,5 m. */
export const NEF = { demiLargeur: 10, demiLongueur: 27, mur: 0.5 };
export const HAUTEUR_HALL = 9; // hall de secours ; la nef modélisée monte bien plus haut

/**
 * Les six entrées : côté (-1 ouest, +1 est) et z du centre de l'ouverture, dans l'ordre de
 * DISPOSITION-NEF.md (mur ouest du sud au nord, puis mur est).
 */
export const ENTREES = [
  { id: 'hasards-heureux', cote: -1, z: 16 },
  { id: 'savants-fous', cote: -1, z: 0 },
  { id: 'concours-lepine', cote: -1, z: -16 },
  { id: 'collectifs', cote: 1, z: 16 },
  { id: 'salle-forte', cote: 1, z: 0 },
  { id: 'casino-futur', cote: 1, z: -16 },
];
export const ORDRE_SALLES = ENTREES.map((e) => e.id);
export const NOMBRE_SALLES = ENTREES.length;

/** Position et orientation de la salle `i` : son axe +Z (vers l'entrée) regarde la nef. */
export function placement(i) {
  const { id, cote, z } = ENTREES[i];
  const loin = NEF.demiLargeur + NEF.mur + P; // centre de la salle
  return {
    i,
    id,
    cote,
    angle: cote < 0 ? Math.PI / 2 : -Math.PI / 2,
    normale: [cote, 0], // de la nef vers la salle
    origine: [cote * loin, z],
  };
}

export const PLACES = ENTREES.map((_, i) => placement(i));

/** Passage d'un point [x, z] du repère d'une salle à celui du musée. */
export function versMonde(place, [x, z]) {
  const c = Math.cos(place.angle);
  const s = Math.sin(place.angle);
  return [place.origine[0] + c * x + s * z, place.origine[1] - s * x + c * z];
}

/** Face de la salle côté nef (z local), et face de la nef (z local) : le seuil est entre les deux. */
export const FACE_SALLE = P;
export const FACE_NEF = P + NEF.mur;

/** Emprise au sol des six entrées dans le repère du musée : les quatre coins du seuil. */
export const OUVERTURES = PLACES.map((place) => {
  const l = E.largeur / 2;
  return {
    id: place.id,
    coins: [[-l, FACE_SALLE], [l, FACE_SALLE], [l, FACE_NEF], [-l, FACE_NEF]].map((p) => versMonde(place, p)),
    centre: versMonde(place, [0, FACE_NEF]),
    largeur: E.largeur,
    hauteur: E.hauteur,
  };
});

/** Point de la salle où la caméra et le visiteur peuvent se tenir (marge aux murs). */
export const dansSalle = ([x, z], marge = 0.3) => Math.abs(x) <= L - marge && Math.abs(z) <= P - marge;

export const DEPART_HALL = { x: 0, z: 23, lacet: 0, tangage: -0.1 };
/** Pupitre du plan (remplacé par la position du nœud `plan_hall` d'un hall modélisé). */
export const PLAN_HALL = { x: -3.4, z: 21.5, angle: 0, largeur: 1.8, profondeur: 0.7 };

/**
 * Couloirs de vol de la visite cinématique dans la nef : les bas-côtés (x = ±8,5, sous les
 * terrasses) et une traversée en z = 8, loin de l'escalier, de la sphère centrale et des vitrines.
 */
export const VOIES = { basCote: 8.5, traversee: 8, hauteur: 2.6 };

/**
 * Identifiant de cette disposition. Un hall modélisé n'est chargé que si son hall.json déclare
 * `"disposition"` avec cette valeur : à changer dès que positions ou entrées changent.
 */
export const DISPOSITION = 'nef-6';

/** Le hall.json (normalisé) déclare-t-il avoir été construit pour cette disposition ? */
export const hallCompatible = (donnees) => donnees?.disposition === DISPOSITION;

/** Une salle (JSON normalisé) est-elle construite au gabarit courant ? Sinon : salle provisoire. */
export const salleAuGabarit = (donnees) => donnees?.gabarit === GABARIT.nom;

/** Fichiers facultatifs du hall modélisé, copiés comme ceux des salles. */
export const FICHIERS_HALL = { id: 'hall', nom: 'Hall central', oeuvres: [], fichiers: { glb: 'hall.glb', json: 'hall.json' } };
