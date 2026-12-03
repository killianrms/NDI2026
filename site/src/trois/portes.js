// Portes entre salles, ajoutées par le site à toute salle (GLB ou provisoire). Position :
// 1. nœud « porte_precedente » ou « porte_suivante » du GLB, s'il existe ;
// 2. sinon, contre le mur trouvé par un rayon, selon le gabarit commun des salles :
//    suivante dans le mur droit (+X), vers le fond ; précédente sur le mur d'entrée (+Z).
import * as THREE from 'three';
import { maille, mat } from './formes.js';
import { normaleVers } from './passages.js';
import { panneau } from './salle-remplacement.js';

const LARGEUR = 1.45;
const HAUTEUR = 2.12;

const GABARIT = {
  precedente: { titre: 'Salle précédente', origine: [-3, 2.2, 0], sens: [0, 0, 1], defaut: 6 },
  suivante: { titre: 'Salle suivante', origine: [0, 2.2, -4.3], sens: [1, 0, 0], defaut: 6 },
};

function emplacement(role, racine) {
  const { origine, sens, defaut } = GABARIT[role];
  const repere = racine.getObjectByName(`porte_${role}`);
  if (repere) {
    const p = repere.getWorldPosition(new THREE.Vector3());
    const [nx, nz] = normaleVers([p.x, p.z]);
    return { x: p.x, z: p.z, nx, nz };
  }
  const depart = new THREE.Vector3(...origine);
  const direction = new THREE.Vector3(...sens);
  // Les boîtes de collision, invisibles, comptent aussi : un mur peut n'exister que par elles.
  const touche = new THREE.Raycaster(depart, direction, 0.5, 15).intersectObject(racine, true)[0];
  const distance = (touche ? touche.distance : defaut) - 0.07;
  return {
    x: depart.x + direction.x * distance,
    z: depart.z + direction.z * distance,
    nx: -direction.x,
    nz: -direction.z,
  };
}

function dessiner(titre, salle) {
  const accent = salle.palette?.accent ?? '#ffd166';
  const cadre = mat(accent, { emissive: accent, emissiveIntensity: 0.55 });
  const g = new THREE.Group();
  g.add(
    maille(new THREE.BoxGeometry(LARGEUR - 0.2, HAUTEUR - 0.1, 0.04), mat(salle.palette?.mur ?? '#6b5a4a'), 0, (HAUTEUR - 0.1) / 2, 0),
    maille(new THREE.BoxGeometry(0.1, HAUTEUR, 0.09), cadre, -(LARGEUR - 0.1) / 2, HAUTEUR / 2, 0),
    maille(new THREE.BoxGeometry(0.1, HAUTEUR, 0.09), cadre, (LARGEUR - 0.1) / 2, HAUTEUR / 2, 0),
    maille(new THREE.BoxGeometry(LARGEUR, 0.1, 0.09), cadre, 0, HAUTEUR - 0.05, 0),
    maille(new THREE.SphereGeometry(0.045, 12, 8), cadre, 0.45, 1.05, 0.06),
  );
  const options = { largeur: LARGEUR, fond: '#10121a', encre: '#ffffff', bord: accent };
  const etiquette = panneau([[titre, '52px'], [salle.nom, 'bold 60px']], options);
  etiquette.position.set(0, HAUTEUR + 0.25, 0.03);
  const affiche = panneau([[salle.nom, 'bold 62px'], ['Entrer : E ou clic', '46px']], { ...options, largeur: 1.15 });
  affiche.position.set(0, 1.5, 0.035);
  g.add(etiquette, affiche);
  return g;
}

/** Construit les portes d'une salle et les ajoute à la scène analysée. */
export function installerPortes(analyse, voisines) {
  return Object.entries(voisines).map(([role, salle]) => {
    const { titre } = GABARIT[role];
    const position = emplacement(role, analyse.racine);
    const groupe = dessiner(titre, salle);
    groupe.position.set(position.x, 0, position.z);
    groupe.rotation.y = Math.atan2(position.nx, position.nz);
    const porte = { id: `porte_${role}`, role, vers: salle.id, titre: salle.nom, ...position, demiLargeur: LARGEUR / 2 };
    groupe.userData.porte = porte;
    return { porte, groupe };
  });
}
