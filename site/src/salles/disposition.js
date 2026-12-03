// Disposition du musée : la seule source de vérité pour le site et pour le hall modélisé.
// Données pures, sans Three.js. Unités en mètres, repère glTF (Y vers le haut, nord = -Z).
// Un hall Blender (musee/web/hall.glb) doit respecter ces valeurs : voir README.md.

/**
 * Gabarit commun des salles, dans leur repère propre : intérieur x et z de -6 à 6, ouverture
 * dans le mur droit (+X) entre z = -5,2 et -3,4, puis un sas en L qui va vers -Z. Le site
 * retire le bout du sas : sa sortie, en z = -8, donne sur le hall.
 */
export const GABARIT = {
  interieur: 6,
  hauteurOuverture: 2.7,
  sas: { minX: 6.3, maxX: 8.2 }, // largeur intérieure du sas, donc de l'entrée côté hall
  ouverture: { x: 6.15, minZ: -5.2, maxZ: -3.4 },
  sortie: -8, // face du hall
  epaisseurSeuil: 0.3,
};

// Boîtes du gabarit [nom, minX, minY, minZ, maxX, maxY, maxZ] : géométrie des salles
// provisoires, et collisions de secours pour un GLB qui n'en fournirait pas.
export const COQUE = [
  ['Mur_gauche', -6.3, 0, -6, -6, 4.2, 6],
  ['Mur_fond', -6.3, 0, -6.3, 6.3, 4.2, -6],
  ['Mur_entree', -6.3, 0, 6, 6.3, 4.2, 6.3],
  ['Mur_droit_a', 6, 0, -3.4, 6.3, 4.2, 6],
  ['Mur_droit_b', 6, 0, -6, 6.3, 4.2, -5.2],
  ['Mur_droit_linteau', 6, 2.7, -5.2, 6.3, 4.2, -3.4],
  ['Sas_cote_a', 6.3, 0, -3.4, 8.2, 2.7, -3.1],
  ['Sas_fond', 8.2, -0.3, -8, 8.5, 3, -3.1],
  ['Sas_retour', 6, 0, -7.7, 6.3, 2.7, -6.3],
];

/** Hall en pentagone régulier centré sur l'origine, sol à y = 0. */
export const NOMBRE_COTES = 5;
export const COTE = 15.2; // assez long pour que deux salles voisines ne se touchent jamais
export const APOTHEME = COTE / (2 * Math.tan(Math.PI / NOMBRE_COTES)); // centre vers face d'un côté
export const HAUTEUR_HALL = 4.5; // hall de secours ; un hall modélisé peut monter plus haut

/** Salle posée sur chaque côté : la première face au nord, puis dans le sens horaire vu de dessus. */
export const ORDRE_SALLES = ['hasards-heureux', 'salle-forte', 'savants-fous', 'concours-lepine', 'collectifs'];

const DECALAGE = -1.1; // centre la salle (de x = -6,3 à 8,5) devant son côté du hall

/** Position et orientation de la salle posée sur le côté `i`. */
export function placement(i) {
  const a = (i * 2 * Math.PI) / NOMBRE_COTES;
  const normale = [Math.sin(a), -Math.cos(a)]; // du centre du hall vers la salle
  const angle = Math.atan2(normale[0], normale[1]); // rotation de la salle autour de Y
  const tangente = [Math.cos(angle), -Math.sin(angle)];
  const loin = APOTHEME - GABARIT.sortie;
  return {
    i,
    id: ORDRE_SALLES[i],
    angle,
    normale,
    tangente,
    origine: [normale[0] * loin + tangente[0] * DECALAGE, normale[1] * loin + tangente[1] * DECALAGE],
  };
}

export const PLACES = Array.from({ length: NOMBRE_COTES }, (_, i) => placement(i));
export const DECALAGE_SALLE = DECALAGE;

/** Passage d'un point [x, z] du repère d'une salle à celui du musée. */
export function versMonde(place, [x, z]) {
  const c = Math.cos(place.angle);
  const s = Math.sin(place.angle);
  return [place.origine[0] + c * x + s * z, place.origine[1] - s * x + c * z];
}

/** Emprise au sol des cinq entrées dans le repère du musée : les quatre coins du seuil. */
export const OUVERTURES = PLACES.map((place) => {
  const { sas, sortie, epaisseurSeuil } = GABARIT;
  return {
    id: place.id,
    coins: [[sas.minX, sortie], [sas.maxX, sortie], [sas.maxX, sortie + epaisseurSeuil], [sas.minX, sortie + epaisseurSeuil]]
      .map((p) => versMonde(place, p)),
    centre: versMonde(place, [(sas.minX + sas.maxX) / 2, sortie]),
    largeur: sas.maxX - sas.minX,
    hauteur: GABARIT.hauteurOuverture,
  };
});

export const DEPART_HALL = { x: 0, z: 4.5, lacet: 0, tangage: -0.2 };
/** Pupitre du plan (remplacé par la position du nœud `plan_hall` d'un hall modélisé). */
export const PLAN_HALL = { x: 0, z: 1, angle: 0, largeur: 1.8, profondeur: 0.7 };

/**
 * Identifiant de cette disposition. Un hall modélisé n'est chargé que si son hall.json déclare
 * `"disposition"` avec cette valeur : à changer dès que positions ou entrées changent.
 */
export const DISPOSITION = 'pentagone-5';

/** Le hall.json (normalisé) déclare-t-il avoir été construit pour cette disposition ? */
export const hallCompatible = (donnees) => donnees?.disposition === DISPOSITION;

/** Fichiers facultatifs du hall modélisé, copiés comme ceux des salles. */
export const FICHIERS_HALL = { id: 'hall', nom: 'Hall central', oeuvres: [], fichiers: { glb: 'hall.glb', json: 'hall.json' } };
