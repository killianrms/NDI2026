// Le musée en un seul monde : nef centrale, six salles chargées progressivement,
// visibilité par salle et réserve fixe de lumières.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { PMREMGenerator as PMREMGenerateurGPU } from 'three/webgpu';
import { chargerDonnees, chargerGlb } from '../salles/chargeur.js';
import { DISPOSITION, FICHIERS_HALL, hallCompatible } from '../salles/disposition.js';
import { FACE_NEF, FACE_SALLE } from '../salles/disposition.js';
import {
  DEPART_HALL, GABARIT, HALL, HAUTEUR_HALL, NEF, PLACES, PLAN_HALL,
  barriere, entreesLibres, foyer, lieuDe, obstaclePlan, obstaclesGabarit, obstaclesHall, salleVisible, versLocal, versMonde,
} from './plan-monde.js';
import { panneau } from './salle-remplacement.js';
import { collisionsDe, construireScene, creerLumiere } from './scene.js';
import { obstaclesA } from './deplacement.js';
import { creerSols } from './sols.js';
import { AMBRE, DIRECTION_SOLEIL, creerEclairage, eclairageDe } from './eclairage.js';

// Retiré des GLB : le bout du sas (la sortie vers le hall) et l'ancien « Salle suivante ».
const A_RETIRER = /^(col_)?sas_(lisere_)?bout|^suite$/i;

// Nombre de lumières constant pendant toute la visite : three.js ne recompile pas ses shaders.
const PROJECTEURS = 3; // dont les deux premiers portent une ombre
const PONCTUELLES = 6;
const PORTEE_SALLE = 12;
const AMBIANCE_HALL = { ciel: 0xdfe6ff, sol: 0x4a3b30, intensite: 0.75 };
const AMBIANCE_PROVISOIRE = { ciel: 0xdfe6ff, sol: 0x4a3b30, intensite: 0.6 };

// Les murs longs de la nef (x de ±10 à ±10,5) et le mur d'entrée des salles (z local de 10 à
// 10,3) se recouvrent : leurs faces en x = ±10,5 sont confondues et scintillent vues de la salle.
// La face côté salle du mur de la nef recule donc de 2 cm, cachée derrière le mur de la salle.
const RETRAIT = 0.02;

/** Le point (x, z) est-il dans le polygone convexe ou non [[x, z], …] ? */
// Un ciel peint plus large que sa salle (Ciel_zenithal de la serre, 32 m) débordait dans la nef et
// flottait sous la voûte : ses sommets sont ramenés au mur d'entrée (repère de la salle).
function rognerCiel(maille, inverse) {
  const versSalle = inverse.clone().multiply(maille.matrixWorld);
  const retour = versSalle.clone().invert();
  const geometrie = maille.geometry.clone();
  const position = geometrie.attributes.position;
  const p = new THREE.Vector3();
  for (let i = 0; i < position.count; i++) {
    p.fromBufferAttribute(position, i).applyMatrix4(versSalle);
    if (p.z <= FACE_SALLE) continue;
    p.z = FACE_SALLE;
    p.applyMatrix4(retour);
    position.setXYZ(i, p.x, p.y, p.z);
  }
  geometrie.computeBoundingBox();
  geometrie.computeBoundingSphere();
  maille.geometry = geometrie;
}

function dansPolygone(x, z, poly) {
  let dedans = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, zi] = poly[i];
    const [xj, zj] = poly[j];
    if (zi > z !== zj > z && x < ((xj - xi) * (z - zi)) / (zj - zi) + xi) dedans = !dedans;
  }
  return dedans;
}
/** Obstacle qui couvre tout un sol (plus de 4 m dans les deux sens) : pas un meuble. */
const dalle = (poly) => {
  const xs = poly.map((p) => p[0]);
  const zs = poly.map((p) => p[1]);
  return Math.max(...xs) - Math.min(...xs) > 4 && Math.max(...zs) - Math.min(...zs) > 4;
};
/** Point libre : à 0,25 m au moins de tout obstacle bas (meubles, vitrines, murs). */
const libre = (obstacles, x, z) => !obstacles.some((o) => (o.bas ?? 0) < 1.6 && (o.haut ?? 9) > 0.15 && !dalle(o)
  && [[0, 0], [0.25, 0], [-0.25, 0], [0, 0.25], [0, -0.25]].some(([dx, dz]) => dansPolygone(x + dx, z + dz, o)));
const FACE_EXTERIEURE = NEF.demiLargeur + NEF.mur;

/**
 * Recule de RETRAIT, vers la nef, les sommets posés sur la face extérieure (x = ±10,5) des
 * maillages contenus dans l'épaisseur des murs longs (murs, dessus des entrées, seuils).
 */
function reculerFacesSalles(racine, exclus = new Set()) {
  racine.updateMatrixWorld(true);
  const boite = new THREE.Box3();
  const p = new THREE.Vector3();
  racine.traverse((o) => {
    if (!o.isMesh || exclus.has(o)) return;
    boite.setFromObject(o);
    const dansMur = (bas, haut) => bas >= NEF.demiLargeur - 0.01 && haut <= FACE_EXTERIEURE + 0.01;
    if (!dansMur(boite.min.x, boite.max.x) && !dansMur(-boite.max.x, -boite.min.x)) return;
    const geometrie = o.geometry.clone();
    const position = geometrie.attributes.position;
    const inverse = o.matrixWorld.clone().invert();
    let touches = 0;
    for (let i = 0; i < position.count; i++) {
      p.fromBufferAttribute(position, i).applyMatrix4(o.matrixWorld);
      if (Math.abs(Math.abs(p.x) - FACE_EXTERIEURE) > 0.002) continue;
      p.x = Math.sign(p.x) * (FACE_EXTERIEURE - RETRAIT);
      p.applyMatrix4(inverse);
      position.setXYZ(i, p.x, p.y, p.z);
      touches++;
    }
    if (!touches) return geometrie.dispose();
    geometrie.computeBoundingBox();
    geometrie.computeBoundingSphere();
    o.geometry = geometrie;
  });
}

/**
 * Fusionne par matériau les maillages opaques et fixes d'un modèle (le hall : 1 700 maillages
 * pour 22 matériaux). Chaque appel de dessin coûte du temps processeur, dans le rendu comme dans
 * chaque carte d'ombre : quelques dizaines de maillages fusionnés remplacent ces 1 700 appels.
 * Les maillages d'origine sortent de la scène mais gardent leur position dans le monde : ils
 * servent encore à viser (lancer de rayons), bien plus vite que les grands maillages fusionnés.
 * @returns {THREE.Mesh[]} les maillages d'origine retirés
 */
function fusionnerParMateriau(racine, exclus, garder = () => false) {
  racine.updateMatrixWorld(true);
  const lots = new Map();
  racine.traverse((o) => {
    if (!o.isMesh || o.isSkinnedMesh || o.isInstancedMesh || o.children.length || exclus.has(o) || garder(o)) return;
    if (!o.visible || o.parent && !o.parent.visible) return;
    const m = o.material;
    if (Array.isArray(m) || m.transparent || m.transmission > 0 || o.matrixWorld.determinant() < 0) return;
    const g = o.geometry;
    if (Object.keys(g.morphAttributes ?? {}).length) return;
    const attributs = Object.keys(g.attributes).sort().map((n) => `${n}:${g.attributes[n].itemSize}:${g.attributes[n].normalized}`);
    const cle = [m.uuid, o.castShadow, o.receiveShadow, Boolean(g.index), ...attributs].join('|');
    if (!lots.has(cle)) lots.set(cle, []);
    lots.get(cle).push(o);
  });
  const originaux = [];
  for (const mailles of lots.values()) {
    if (mailles.length < 2) continue;
    const copies = mailles.map((o) => o.geometry.clone().applyMatrix4(o.matrixWorld));
    const geometrie = mergeGeometries(copies, false);
    for (const c of copies) c.dispose();
    if (!geometrie) continue;
    const fusion = new THREE.Mesh(geometrie, mailles[0].material);
    fusion.name = `fusion_${mailles[0].material.name || 'materiau'}`;
    fusion.castShadow = mailles[0].castShadow;
    fusion.receiveShadow = mailles[0].receiveShadow;
    fusion.userData.fusion = true;
    racine.add(fusion);
    for (const o of mailles) {
      // Position du monde reportée dans la matrice locale : l'objet reste en place hors de la scène.
      o.matrixWorld.decompose(o.position, o.quaternion, o.scale);
      o.removeFromParent();
      o.updateMatrixWorld(true);
      originaux.push(o);
    }
  }
  return originaux;
}

const MUR_HALL = '#d9cfbf';
const ACCENT = '#ffd166';
const FONCE = '#1f2027';

function bloc(largeur, hauteur, profondeur, materiau, x, y, z) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(largeur, hauteur, profondeur), materiau);
  m.position.set(x, y, z);
  m.receiveShadow = true;
  return m;
}

/** Plan du musée vu de dessus, le nord en haut, comme le visiteur au départ. */
function dessinerPlan(salles) {
  const toile = document.createElement('canvas');
  toile.width = toile.height = 1024;
  const c = toile.getContext('2d');
  c.fillStyle = FONCE;
  c.fillRect(0, 0, 1024, 1024);
  const px = ([x, z]) => [512 + x * 14.5, 548 + z * 14.5];
  const tracer = (points, remplissage) => {
    c.beginPath();
    points.forEach((p, i) => c[i ? 'lineTo' : 'moveTo'](...px(p)));
    c.closePath();
    c.fillStyle = remplissage;
    c.fill();
    c.strokeStyle = '#ffffff';
    c.lineWidth = 4;
    c.stroke();
  };
  const { demiLargeur: X, demiLongueur: Z } = NEF;
  tracer([[-X, -Z], [X, -Z], [X, Z], [-X, Z]], '#3a3b45');
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  c.font = 'bold 26px system-ui, sans-serif';
  const { demiLargeur: L, demiProfondeur: P } = GABARIT;
  PLACES.forEach((place) => {
    const salle = salles[place.i];
    tracer([[-L, -P], [L, -P], [L, P], [-L, P]].map((p) => versMonde(place, p)), salle.palette?.mur ?? '#6b6478');
    const [x, y] = px(versMonde(place, [0, 0]));
    const mots = salle.nom.split(' ');
    const lignes = [mots.slice(0, 2).join(' '), mots.slice(2).join(' ')].filter(Boolean);
    c.lineWidth = 7;
    c.strokeStyle = FONCE;
    c.fillStyle = '#ffffff';
    lignes.forEach((l, k) => {
      const ly = y + (k - (lignes.length - 1) / 2) * 30;
      c.strokeText(l, x, ly, 270);
      c.fillText(l, x, ly, 270);
    });
  });
  c.fillStyle = '#9a9cab';
  c.fillText('Nef', ...px([0, -4]));
  c.fillStyle = ACCENT;
  const [vx, vy] = px([PLAN_HALL.x, PLAN_HALL.z]);
  c.beginPath();
  c.arc(vx, vy, 12, 0, 7);
  c.fill();
  c.fillText('Vous êtes ici', vx, vy - 30);
  c.font = 'bold 42px system-ui, sans-serif';
  c.fillText('Plan du musée', 512, 36);
  const texture = new THREE.CanvasTexture(toile);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

/** Hall de secours (`coque`, nef rectangulaire), enseignes des six entrées et pupitre du plan. */
function construireHall(salles) {
  const hall = new THREE.Group();
  hall.name = 'hall';
  const enseignes = new THREE.Group();
  const mur = new THREE.MeshStandardMaterial({ color: MUR_HALL, roughness: 0.95 });
  const sol = new THREE.MeshStandardMaterial({ color: '#8f8170', roughness: 0.55 });
  const tapis = new THREE.MeshStandardMaterial({ color: '#7a2a2a', roughness: 0.9 });
  const { demiLargeur: X, demiLongueur: Z, mur: e } = NEF;
  hall.add(
    bloc(2 * X, 0.1, 2 * Z, sol, 0, -0.05, 0),
    bloc(3, 0.012, 2 * Z - 4, tapis, 0, 0.006, 0),
  );
  const toit = new THREE.Mesh(new THREE.PlaneGeometry(2 * X + 2 * e, 2 * Z + 2 * e),
    new THREE.MeshStandardMaterial({ color: '#2c2933', roughness: 1, side: THREE.BackSide }));
  toit.rotation.x = -Math.PI / 2;
  toit.position.y = HAUTEUR_HALL;
  hall.add(toit);
  // Murs pleins (les boîtes de collision du hall), puis linteaux et seuils des entrées.
  const h = GABARIT.entree.hauteur;
  for (const boite of obstaclesHall()) {
    const xs = boite.map((p) => p[0]);
    const zs = boite.map((p) => p[1]);
    let [x0, x1, z0, z1] = [Math.min(...xs), Math.max(...xs), Math.min(...zs), Math.max(...zs)];
    // Mur long : sa face côté salles recule (voir RETRAIT).
    if (x1 - x0 <= e + 1e-6) [x0, x1] = x0 < 0 ? [x0 + RETRAIT, x1] : [x0, x1 - RETRAIT];
    hall.add(bloc(x1 - x0, HAUTEUR_HALL, z1 - z0, mur, (x0 + x1) / 2, HAUTEUR_HALL / 2, (z0 + z1) / 2));
  }
  const largeur = GABARIT.entree.largeur;
  PLACES.forEach((place) => {
    const cote = new THREE.Group();
    cote.position.set(place.origine[0], 0, place.origine[1]);
    cote.rotation.y = place.angle;
    const milieu = (FACE_SALLE + RETRAIT + FACE_NEF) / 2;
    cote.add(
      bloc(largeur, HAUTEUR_HALL - h, e - RETRAIT, mur, 0, (HAUTEUR_HALL + h) / 2, milieu),
      // Seuil, 4 mm au-dessus des sols de la nef et de la salle pour ne pas se confondre avec eux.
      bloc(largeur, 0.1, e, sol, 0, -0.046, (FACE_SALLE + FACE_NEF) / 2),
    );
    hall.add(cote);
    const salle = salles[place.i];
    const entree = new THREE.Group();
    entree.position.copy(cote.position);
    entree.rotation.copy(cote.rotation);
    const enseigne = panneau([[salle.nom, 'bold 60px'], [salle.theme, 'italic 38px']], {
      largeur: 2.7, fond: FONCE, encre: '#ffffff', bord: salle.palette?.accent ?? ACCENT,
    });
    enseigne.position.set(0, h + 0.62, FACE_NEF + 0.04);
    entree.add(enseigne);
    // Encadrement lumineux de l'entrée, côté nef.
    const liseré = new THREE.MeshBasicMaterial({ color: salle.palette?.accent ?? ACCENT, toneMapped: false });
    const [g, d, haut] = [[0.06, h], [0.06, h], [largeur + 0.06, 0.06]].map(
      ([l, ht]) => new THREE.Mesh(new THREE.BoxGeometry(l, ht, 0.04), liseré),
    );
    g.position.set(-largeur / 2, h / 2, FACE_NEF + 0.03);
    d.position.set(largeur / 2, h / 2, FACE_NEF + 0.03);
    haut.position.set(0, h, FACE_NEF + 0.03);
    entree.add(g, d, haut);
    enseignes.add(entree);
  });

  // Plan incliné sur son pupitre, face au point de départ.
  const pupitre = new THREE.Group();
  pupitre.position.set(PLAN_HALL.x, 0, PLAN_HALL.z);
  pupitre.rotation.y = PLAN_HALL.angle;
  const bois = new THREE.MeshStandardMaterial({ color: '#4a3a30', roughness: 0.7 });
  const plan = new THREE.Mesh(
    new THREE.PlaneGeometry(1.5, 1.5),
    new THREE.MeshBasicMaterial({ map: dessinerPlan(salles), toneMapped: false }),
  );
  plan.position.set(0, 1.2, 0.05);
  plan.rotation.x = -0.75;
  // Le plan n'a qu'une face : un panneau de bois derrière lui, sinon il disparaît vu de dos.
  const dos = bloc(1.58, 1.58, 0.05, bois, 0, 0, 0);
  dos.rotation.x = plan.rotation.x;
  dos.position.copy(plan.position).addScaledVector(new THREE.Vector3(0, 0, 1).applyEuler(plan.rotation), -0.03);
  // Les pieds montent jusqu'au panneau.
  pupitre.add(bloc(0.16, 1.36, 0.16, bois, -0.55, 0.68, -0.15), bloc(0.16, 1.36, 0.16, bois, 0.55, 0.68, -0.15), dos, plan);
  return { coque: hall, enseignes, pupitre };
}

/** Tache douce sous les meubles : les ombres de contact que le temps réel ne donne pas. */
function textureContact() {
  const toile = document.createElement('canvas');
  toile.width = toile.height = 128;
  const c = toile.getContext('2d');
  c.fillStyle = '#000';
  c.fillRect(0, 0, 128, 128);
  c.shadowColor = '#fff';
  c.shadowBlur = 22;
  c.shadowOffsetX = 256;
  c.fillRect(-256 + 24, 24, 80, 80);
  return new THREE.CanvasTexture(toile);
}

/** Lumières d'une salle, dans le repère du monde : celles du GLB, du JSON ou de la salle provisoire. */
function lumieresDe(analyse, donnees, groupe) {
  const incluses = [];
  analyse.racine.traverse((o) => {
    if (o.isLight) incluses.push(o);
  });
  let sources = incluses;
  if (!incluses.length && !analyse.remplacement) {
    sources = donnees.lumieres.map(creerLumiere).filter(Boolean);
    for (const l of sources) {
      l.position.copy(groupe.localToWorld(l.position.clone()));
      if (l.target) l.target.position.copy(groupe.localToWorld(l.target.position.clone()));
    }
  }
  const resultat = [];
  for (const l of sources) {
    if (!l.isPointLight && !l.isSpotLight) continue;
    const monde = l.parent ? l.getWorldPosition(new THREE.Vector3()) : l.position.clone();
    const cible = l.target
      ? l.target.parent
        ? l.target.getWorldPosition(new THREE.Vector3())
        : l.target.position.clone()
      : null;
    resultat.push({
      spot: Boolean(l.isSpotLight),
      ombre: l.castShadow,
      couleur: l.color.clone(),
      intensite: Math.min(l.intensity, 60),
      portee: l.distance || PORTEE_SALLE,
      angle: l.angle,
      penombre: l.penumbra,
      position: monde,
      cible,
    });
  }
  for (const l of incluses) l.removeFromParent();
  return resultat.sort((a, b) => Number(b.ombre) - Number(a.ombre));
}

/** Libère géométries, matériaux, textures et ombres d'un arbre d'objets. */
export function jeter(racine) {
  racine.traverse((o) => {
    o.geometry?.dispose();
    for (const m of [o.material].flat()) {
      if (!m) continue;
      for (const v of Object.values(m)) if (v?.isTexture) v.dispose();
      m.dispose();
    }
    o.shadow?.dispose?.();
  });
}

/**
 * @param {object} options
 * @param {(objet: THREE.Object3D) => Promise<void>} [options.prechauffer] envoie au GPU les textures
 *   d'une salle avant son ajout à la scène (rendu.js)
 */
export function creerMonde({ renderer, salles, base, prechauffer = async () => {} }) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x101014);
  // Environnement de reflets : une pièce éclairée filtrée (PMREM), propre au moteur utilisé.
  const generateur = renderer.isWebGPURenderer ? new PMREMGenerateurGPU(renderer) : new THREE.PMREMGenerator(renderer);
  const piece = new RoomEnvironment();
  const environnement = generateur.fromScene(piece, 0.04);
  piece.dispose();
  generateur.dispose();
  scene.environment = environnement.texture;
  scene.environmentIntensity = 0.32;
  // Brume intérieure légère (couleur et densité suivent la nuit, eclairage.js). Créée dès le
  // départ : l'ajouter plus tard recompilerait tous les matériaux.
  scene.fog = new THREE.FogExp2(0x2a2622, 0.012);
  const eclairage = creerEclairage(scene);
  let reglage = eclairageDe(1);
  let nuit = 1;
  let horloge = 0;
  // Avec WebGPURenderer, la courbe est appliquée par la chaîne d'images (rendu.js).
  if (!renderer.isWebGPURenderer) renderer.toneMapping = THREE.CustomToneMapping;
  // Les ombres ne sont recalculées que lorsque la salle éclairée change, sauf ombres « vivantes » (qualité).
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;
  let ombresVivantes = false;

  const hall = construireHall(salles);
  scene.add(hall.coque, hall.enseignes, hall.pupitre);
  const maillesDe = (...objets) => {
    const mailles = [];
    for (const objet of objets) {
      objet.traverse((o) => {
        if (o.isMesh && o.visible) mailles.push(o);
      });
    }
    return mailles;
  };
  let maillesHall = maillesDe(hall.coque, hall.enseignes, hall.pupitre);
  const horsScene = []; // maillages remplacés par leur fusion, gardés pour viser
  let ambianceHall = AMBIANCE_HALL;
  let expositionHall = 1;
  let departHall = DEPART_HALL;

  const hemisphere = new THREE.HemisphereLight(AMBIANCE_HALL.ciel, AMBIANCE_HALL.sol, AMBIANCE_HALL.intensite);
  scene.add(hemisphere);
  const lampesHall = [14, 0, -14].map((z) => {
    const l = new THREE.PointLight(0xfff0dc, 45, 26);
    l.position.set(0, HAUTEUR_HALL - 1.2, z);
    l.userData.base = { couleur: l.color.clone(), intensite: l.intensity };
    scene.add(l);
    return l;
  });
  const ambre = new THREE.Color(...AMBRE);
  const soleilBase = { couleur: new THREE.Color(0xffffff), intensite: 0 };
  // Soleil de la verrière, éteint tant que hall.json n'en demande pas. Ses ombres dépendent de la qualité.
  const soleil = new THREE.DirectionalLight(0xffffff, 0);
  // La caméra d'ombre couvre la nef (20 x 54 m) et ses six salles.
  // Soleil bas (rasant) : sa caméra d'ombre, de biais, doit encore couvrir les salles (x jusqu'à ±39).
  Object.assign(soleil.shadow.camera, { left: -44, right: 44, top: 44, bottom: -44, near: 1, far: 150 });
  soleil.shadow.bias = -0.0004;
  soleil.shadow.normalBias = 0.03;
  scene.add(soleil, soleil.target);
  const projecteurs = Array.from({ length: PROJECTEURS }, (_, i) => {
    const l = new THREE.SpotLight(0xffffff, 0);
    if (i < 2) {
      l.castShadow = true;
      l.shadow.mapSize.set(1024, 1024);
      l.shadow.bias = -0.0005;
      l.shadow.normalBias = 0.02;
    }
    scene.add(l, l.target);
    return l;
  });
  const ponctuelles = Array.from({ length: PONCTUELLES }, () => {
    const l = new THREE.PointLight(0xffffff, 0);
    scene.add(l);
    return l;
  });

  const contact = new THREE.MeshBasicMaterial({
    color: 0x000000, alphaMap: textureContact(), transparent: true, opacity: 0.6, depthWrite: false,
  });
  const dalleContact = new THREE.PlaneGeometry(1, 1);

  const etats = PLACES.map((place) => ({ place, salle: salles[place.i], promesse: null, charge: null }));
  let fixes = [...obstaclesHall(), obstaclePlan()];
  let trianglesHall = [];
  let obstacles = [];
  let sols = creerSols();
  const recenser = () => {
    obstacles = [...fixes, ...etats.flatMap((e) => e.charge?.obstacles ?? [barriere(e.place)])];
    sols = creerSols([...trianglesHall, ...etats.flatMap((e) => e.charge?.triangles ?? [])]);
  };
  recenser();

  let lieu = HALL;
  let eclairee = null; // indice de la salle dont les lumières sont dans la réserve
  let voulue = 0;
  let montee = 1; // montée progressive après un changement de salle éclairée
  let libere = false;

  function ombresDeContact(analyse, place, groupe) {
    for (const polygone of obstaclesA(analyse.obstacles, 0)) {
      const points = polygone.map((p) => versLocal(place, p));
      const xs = points.map((p) => p[0]);
      const zs = points.map((p) => p[1]);
      const l = Math.max(...xs) - Math.min(...xs);
      const p = Math.max(...zs) - Math.min(...zs);
      if (Math.min(l, p) < 0.45 || Math.max(l, p) > 4) continue; // les murs font au plus 0,3 d'épaisseur
      const tache = new THREE.Mesh(dalleContact, contact);
      tache.rotation.x = -Math.PI / 2;
      tache.scale.set(l * 1.8, p * 1.8, 1);
      tache.position.set((Math.max(...xs) + Math.min(...xs)) / 2, 0.006, (Math.max(...zs) + Math.min(...zs)) / 2);
      groupe.add(tache);
    }
  }

  const cielDe = (o) => {
    for (let p = o; p; p = p.parent) if (/^Nef_ciel/i.test(p.name)) return p.name;
    return '';
  };

  /** Remplace le hall de secours par musee/web/hall.glb et hall.json s'ils existent. */
  async function chargerHall() {
    const donnees = await chargerDonnees(FICHIERS_HALL, { base });
    if (libere) return false;
    // Un hall construit pour un autre plan empiéterait sur les salles : il n'est pas téléchargé.
    if (!hallCompatible(donnees)) {
      if (donnees.jsonLu) console.info(`hall.glb ignoré : hall.json doit déclarer "disposition": "${DISPOSITION}".`);
      return false;
    }
    const glb = await chargerGlb(FICHIERS_HALL, { base });
    if (!glb || libere) return false;
    let racine;
    try {
      racine = (await new GLTFLoader().parseAsync(glb, '')).scene;
    } catch (erreur) {
      console.warn('hall.glb illisible : hall de secours conservé.', erreur);
      return false;
    }
    const { obstacles: cols, nombre, triangles, caches } = collisionsDe(racine);
    if (nombre && !entreesLibres(obstaclesA(cols, 0))) {
      console.info('hall.glb écarté : ses collisions ferment des entrées de salles (voir README, disposition).');
      return false;
    }
    reculerFacesSalles(racine, caches);
    scene.add(racine);

    const incluses = [];
    let departObjet = null;
    let planObjet = null;
    racine.traverse((o) => {
      if (o.isLight) incluses.push(o);
      if (o.name === 'depart_visiteur') departObjet = o;
      if (o.name === 'plan_hall') planObjet = o;
      if (o.isMesh && !caches.has(o) && /^Nef_ciel/i.test(cielDe(o))) {
        // Panorama émissif (sphère de 90 m) : hors ombres et brouillard.
        o.castShadow = o.receiveShadow = false;
        for (const m of [o.material].flat()) m.fog = false;
      } else if (o.isMesh && !caches.has(o)) {
        o.receiveShadow = true;
        // Les vitres laissent passer le soleil de la verrière.
        o.castShadow = ![o.material].flat().some((m) => m.transparent || m.transmission > 0);
      }
    });
    const sources = incluses.length ? incluses : donnees.lumieres.map(creerLumiere).filter(Boolean);
    const points = sources.filter((l) => l.isPointLight || l.isSpotLight);
    const directe = sources.find((l) => l.isDirectionalLight);
    if (points.length || directe) {
      lampesHall.forEach((lampe, i) => {
        const s = points[i];
        lampe.intensity = s ? Math.min(s.intensity, 60) : 0;
        lampe.userData.base.intensite = lampe.intensity;
        if (!s) return;
        s.getWorldPosition(lampe.position);
        lampe.color.copy(s.color);
        lampe.userData.base.couleur.copy(s.color);
        lampe.distance = s.distance || 25;
        eclairage.ajouterHalo(lampe.position, 1.8, [1.5, 1.05, 0.62]);
      });
    }
    if (directe) {
      directe.target.getWorldPosition(soleil.target.position);
      // Direction propre au site : soleil bas qui découpe les croisées en bandes (eclairage.js).
      soleil.position.copy(soleil.target.position).addScaledVector(DIRECTION_SOLEIL, -60);
      soleil.target.updateMatrixWorld();
      soleilBase.couleur.copy(directe.color);
      soleilBase.intensite = Math.min(directe.intensity, 3);
      soleil.intensity = soleilBase.intensite;
    }
    for (const l of incluses) l.removeFromParent();

    const plan = { ...PLAN_HALL };
    if (planObjet) {
      const p = planObjet.getWorldPosition(new THREE.Vector3());
      const avant = new THREE.Vector3(0, 0, 1).applyQuaternion(planObjet.getWorldQuaternion(new THREE.Quaternion()));
      Object.assign(plan, { x: p.x, z: p.z, angle: Math.atan2(avant.x, avant.z) });
      hall.pupitre.position.set(plan.x, 0, plan.z);
      hall.pupitre.rotation.y = plan.angle;
    }
    const position = departObjet?.getWorldPosition(new THREE.Vector3())
      ?? (donnees.depart && new THREE.Vector3(...donnees.depart.position));
    if (position) {
      const [cx, cy, cz] = donnees.depart?.cible ?? [0, 1.6, plan.z];
      const loin = Math.hypot(position.x - cx, position.z - cz);
      // Regard vers la cible déclarée (relevée vers la coupole), borné pour garder l'allée en vue.
      const tangage = Math.max(-0.2, Math.min(0.3, Math.atan2(cy - 1.6, loin || 1)));
      departHall = { x: position.x, z: position.z, lacet: Math.atan2(position.x - cx, position.z - cz), tangage };
    }

    try {
      eclairage.ajouterHall(
        racine,
        (x, z) => Math.abs(x) < NEF.demiLargeur - 0.6 && Math.abs(z) < NEF.demiLongueur - 0.6 && libre(cols, x, z),
        (o) => /^Nef_ciel/i.test(cielDe(o)),
      );
      eclairage.appliquer(reglage);
    } catch (erreur) {
      console.warn('Éclairage du hall incomplet.', erreur);
    }
    // Ombres de contact sous colonnes, socles, vitrines et bancs du hall : une seule instance.
    const pieds = obstaclesA(cols, 0).map((poly) => {
      const xs = poly.map((p) => p[0]);
      const zs = poly.map((p) => p[1]);
      return { x: (Math.max(...xs) + Math.min(...xs)) / 2, z: (Math.max(...zs) + Math.min(...zs)) / 2,
        l: Math.max(...xs) - Math.min(...xs), p: Math.max(...zs) - Math.min(...zs), bas: poly.bas ?? 0 };
    }).filter((t) => Math.min(t.l, t.p) >= 0.3 && Math.max(t.l, t.p) <= 4 && t.bas < 0.3);
    if (pieds.length) {
      const taches = new THREE.InstancedMesh(dalleContact.clone().rotateX(-Math.PI / 2), contact, pieds.length);
      const m = new THREE.Matrix4();
      pieds.forEach((t, i) => taches.setMatrixAt(i, m.compose(new THREE.Vector3(t.x, 0.007, t.z), new THREE.Quaternion(), new THREE.Vector3(t.l * 1.9, 1, t.p * 1.9))));
      taches.name = 'ombres_contact_hall';
      taches.castShadow = taches.receiveShadow = false;
      taches.frustumCulled = false;
      scene.add(taches);
    }
    hall.coque.removeFromParent();
    // Sans aucun col_*, on garde les murs du hall de secours.
    fixes = [...(nombre ? cols : obstaclesHall()), obstaclePlan(plan)];
    trianglesHall = triangles;
    recenser();
    reglerOmbres();
    ambianceHall = donnees.rendu.ambiance ?? AMBIANCE_HALL;
    expositionHall = donnees.rendu.exposition;
    const originaux = fusionnerParMateriau(racine, caches, (o) => /^Nef_ciel/i.test(cielDe(o)));
    horsScene.push(...originaux);
    // Le regard et le cadrage visent les maillages d'origine (petits, donc rapides à tester).
    maillesHall = [...originaux, ...maillesDe(racine, hall.enseignes, hall.pupitre).filter((o) => !o.userData.fusion)];
    return true;
  }

  async function preparerSalle(etat) {
    const { place, salle } = etat;
    const [donnees, glb] = await Promise.all([chargerDonnees(salle, { base }), chargerGlb(salle, { base })]);
    if (libere) return null;
    // La salle est montée hors de la scène, ses textures envoyées au GPU, puis seulement ajoutée.
    const groupe = new THREE.Group();
    groupe.position.set(place.origine[0], 0, place.origine[1]);
    groupe.rotation.y = place.angle;
    groupe.updateMatrixWorld(true);
    const analyse = await construireScene(donnees, glb, {
      parent: groupe,
      preparer: (racine) => {
        const retirer = [];
        racine.traverse((o) => {
          if (A_RETIRER.test(o.name)) retirer.push(o);
        });
        for (const o of retirer) o.removeFromParent();
      },
    });
    // Le monde a pu être libéré pendant la construction : on jette la salle au lieu de l'installer.
    if (libere) {
      jeter(groupe);
      return null;
    }
    const lumieres = lumieresDe(analyse, donnees, groupe);
    try {
      const obstaclesSalle = analyse.obstacles;
      eclairage.ajouterSalle({
        groupe,
        oeuvres: analyse.oeuvres,
        lumieres,
        dedans: (x, z) => {
          const [lx, lz] = versLocal(place, [x, z]);
          return Math.abs(lx) < GABARIT.demiLargeur - 0.45 && Math.abs(lz) < GABARIT.demiProfondeur - 0.6 && libre(obstaclesSalle, x, z);
        },
      });
      eclairage.appliquer(reglage);
    } catch (erreur) {
      console.warn('Éclairage de la salle incomplet.', erreur);
    }

    const retour = panneau([['Hall central', 'bold 84px']], {
      largeur: 1.7, fond: FONCE, encre: '#ffffff', bord: ACCENT,
    });
    retour.position.set(0, GABARIT.entree.hauteur + 0.42, FACE_SALLE - 0.08);
    retour.rotation.y = Math.PI;
    groupe.add(retour);

    // Le mur de l'entrée reste toujours affiché ; le reste suit la visibilité.
    groupe.updateMatrixWorld(true);
    const interieur = [];
    const boite = new THREE.Box3();
    const inverse = groupe.matrixWorld.clone().invert();
    for (const maille of analyse.cliquables) {
      const vitre = [maille.material].flat().some((m) => m.transparent || m.transmission > 0);
      maille.castShadow = !vitre;
      maille.receiveShadow = true;
      boite.setFromObject(maille).applyMatrix4(inverse);
      if (/^Ciel/i.test(maille.name) && boite.max.z > FACE_SALLE) {
        rognerCiel(maille, inverse);
        boite.setFromObject(maille).applyMatrix4(inverse);
      }
      const murEntree = boite.min.z >= FACE_SALLE - 0.05;
      // Murs, sol et plafond (12 m et plus) restent aussi affichés : ombres figées, ils doivent
      // toujours figurer dans la carte d'ombre du soleil, sinon il éclairerait l'intérieur des salles.
      const taille = boite.getSize(new THREE.Vector3());
      const enveloppe = Math.max(taille.x, taille.z) >= 12 && !maille.userData.oeuvre;
      if (!murEntree && !enveloppe) interieur.push(maille);
    }
    ombresDeContact(analyse, place, groupe);
    groupe.traverse((o) => {
      if (o.isMesh && o.material === contact) interieur.push(o);
    });
    try {
      await prechauffer(groupe);
    } catch (erreur) {
      console.warn('Préchauffage de la salle impossible : textures envoyées au premier affichage.', erreur);
    }
    if (libere) {
      jeter(groupe);
      return null;
    }
    scene.add(groupe);

    etat.charge = {
      donnees,
      groupe,
      interieur,
      lumieres,
      oeuvres: analyse.oeuvres,
      remplacement: analyse.remplacement,
      ambiance: analyse.ambiance ?? null,
      cliquables: [...analyse.cliquables, retour],
      obstacles: analyse.aDesCollisions ? analyse.obstacles : [...obstaclesGabarit(place), ...analyse.obstacles],
      triangles: analyse.triangles,
      depart: analyse.depart,
      visible: true,
    };
    recenser();
    if (eclairee === place.i) eclairee = null; // ses lumières viennent d'arriver
    rafraichirOmbres(); // une seule image : la salle entre dans les ombres figées
    return etat.charge;
  }

  function charger(i) {
    const etat = etats[i];
    etat.promesse ??= preparerSalle(etat).catch((erreur) => {
      etat.promesse = null;
      throw erreur;
    });
    return etat.promesse;
  }

  function installerLumieres(i) {
    const lumieres = etats[i].charge?.lumieres ?? [];
    const spots = lumieres.filter((l) => l.spot);
    const points = lumieres.filter((l) => !l.spot);
    for (const [reserve, sources] of [[projecteurs, spots], [ponctuelles, points]]) {
      reserve.forEach((l, k) => {
        const s = sources[k];
        l.userData.cible = s?.intensite ?? 0;
        if (!s) return;
        l.color.copy(s.couleur);
        l.userData.couleur = s.couleur.clone();
        l.position.copy(s.position);
        l.distance = s.portee;
        if (l.isSpotLight) {
          l.angle = s.angle;
          l.penumbra = s.penombre;
          l.target.position.copy(s.cible);
          l.target.updateMatrixWorld();
        }
      });
    }
    montee = 0;
    rafraichirOmbres(false); // le soleil n'a pas bougé : sa grande carte reste telle quelle
  }

  function rafraichirOmbres(avecSoleil = true) {
    renderer.shadowMap.needsUpdate = true;
    for (const l of avecSoleil ? [...projecteurs, soleil] : projecteurs) l.shadow.needsUpdate = true;
  }

  let qualite = { ombres: 1024, ombresVivantes: false, soleil: false };
  /** Taille des cartes d'ombres et mise à jour à chaque image (personnage) selon la qualité. */
  function reglerOmbres(q = qualite) {
    qualite = q;
    eclairage.alleger(Boolean(q.leger));
    ombresVivantes = q.ombresVivantes;
    renderer.shadowMap.autoUpdate = ombresVivantes;
    const soleilOmbre = q.ombres >= 1024 && soleil.intensity > 0;
    if (soleil.castShadow !== soleilOmbre) soleil.castShadow = soleilOmbre;
    for (const l of [...projecteurs.filter((p) => p.castShadow), soleil]) {
      const taille = l === soleil ? q.ombres * 2 : q.ombres;
      if (l.shadow.mapSize.x !== taille) {
        l.shadow.mapSize.set(taille, taille);
        l.shadow.map?.dispose();
        l.shadow.map = null;
      }
      l.shadow.radius = 3;
      l.shadow.autoUpdate = ombresVivantes;
    }
    rafraichirOmbres();
  }

  const couleur = new THREE.Color();
  const lune = new THREE.Color(0.55, 0.66, 1);
  const baseAmbiante = { ciel: new THREE.Color(AMBIANCE_HALL.ciel), sol: new THREE.Color(AMBIANCE_HALL.sol), intensite: AMBIANCE_HALL.intensite };

  /** Jour (0) ou nuit (1) : lumières, brume, rayons, halos et lampes (eclairage.js). */
  function definirNuit(n) {
    nuit = Math.min(1, Math.max(0, Number(n) || 0));
    reglage = eclairageDe(nuit);
    scene.environmentIntensity = reglage.environnement;
    scene.fog.color.setRGB(...reglage.brouillard.couleur);
    scene.fog.density = reglage.brouillard.densite;
    eclairage.appliquer(reglage);
  }
  definirNuit(1);

  /** À appeler à chaque image : lieu courant, salles affichées et lumières. */
  function suivre(position, dt) {
    lieu = lieuDe(position, lieu);
    voulue = foyer(position, lieu, voulue);
    // Du fond d'une salle, aucune autre n'est visible : seulement depuis la nef ou près de l'entrée.
    const dehors = lieu === HALL || versLocal(PLACES[lieu], position)[1] > GABARIT.demiProfondeur - 3;
    for (const etat of etats) {
      const c = etat.charge;
      if (!c) continue;
      const i = etat.place.i;
      const visible = i === voulue || (dehors && lieu !== i && salleVisible(etat.place, position));
      if (visible !== c.visible) {
        c.visible = visible;
        for (const m of c.interieur) m.visible = visible;
      }
    }
    if (voulue !== eclairee && etats[voulue].charge) {
      eclairee = voulue;
      installerLumieres(voulue);
    }
    montee = Math.min(1, montee + dt * 3);
    // Nuit : projecteurs des œuvres plus ambrés, plafonniers baissés (flaques de lumière).
    for (const l of projecteurs) {
      l.intensity = (l.userData.cible ?? 0) * montee * reglage.projecteurs.intensite;
      if (l.userData.couleur) l.color.copy(l.userData.couleur).lerp(ambre, reglage.projecteurs.teinte);
    }
    for (const l of ponctuelles) l.intensity = (l.userData.cible ?? 0) * montee * reglage.plafonniers;
    for (const l of lampesHall) {
      l.intensity = l.userData.base.intensite * reglage.lustres.intensite;
      l.color.copy(l.userData.base.couleur).multiply(couleur.setRGB(...reglage.lustres.couleur));
    }
    soleil.intensity = soleilBase.intensite * reglage.soleil.intensite;
    soleil.color.copy(soleilBase.couleur).multiply(couleur.setRGB(...reglage.soleil.couleur));
    horloge += dt;
    eclairage.animer(horloge);

    const c = lieu === HALL ? null : etats[lieu].charge;
    const ambiance = !c ? ambianceHall : (c.remplacement ? c.ambiance : c.donnees.rendu.ambiance) || AMBIANCE_PROVISOIRE;
    const k = Math.min(1, dt * 4);
    // Ambiante de la salle, assombrie et bleuie la nuit (peu d'ambiante : ombres profondes).
    baseAmbiante.ciel.lerp(couleur.set(ambiance.ciel), k);
    baseAmbiante.sol.lerp(couleur.set(ambiance.sol), k);
    baseAmbiante.intensite += (ambiance.intensite - baseAmbiante.intensite) * k;
    hemisphere.color.copy(baseAmbiante.ciel).lerp(lune, nuit * 0.6);
    hemisphere.groundColor.copy(baseAmbiante.sol).multiplyScalar(1 - nuit * 0.5);
    hemisphere.intensity = baseAmbiante.intensite * reglage.ambiante;
    const exposition = !c ? expositionHall : c.remplacement ? 1 : c.donnees.rendu.exposition;
    renderer.toneMappingExposure += (exposition - renderer.toneMappingExposure) * k;
    return lieu;
  }

  return {
    scene,
    chargerHall,
    departHall: () => departHall,
    charger,
    suivre,
    /** Repart d'un lieu connu après un saut (départ, menu des salles). */
    situer(nouveau) {
      lieu = nouveau;
      if (nouveau !== HALL) voulue = nouveau;
    },
    salle: (i) => etats[i].charge,
    obstacles: () => obstacles,
    /** Tout ce qui peut cacher une œuvre d'une salle : le hall et la salle elle-même. */
    occulteurs: (i) => [...maillesHall, ...(etats[i].charge?.cliquables ?? [])],
    sols: () => sols,
    reglerOmbres,
    definirNuit,
    /**
     * Préchauffage : affiche tout (sans tri par le champ de vision) pour une image. Les lumières
     * ne sont pas touchées, leur nombre devant rester constant.
     * @returns {() => void} remet l'affichage d'avant et redemande les ombres
     */
    toutMontrer(...aussi) {
      const modifies = [];
      const montrer = (o) => {
        if (!o) return;
        let lumiere = false;
        o.traverse((x) => (lumiere ||= Boolean(x.isLight)));
        if (!o.visible && !lumiere) {
          modifies.push([o, 'visible']);
          o.visible = true;
        }
        if (o.frustumCulled) {
          modifies.push([o, 'frustumCulled']);
          o.frustumCulled = false;
        }
      };
      scene.traverse(montrer);
      aussi.forEach(montrer);
      rafraichirOmbres();
      return () => {
        for (const [o, cle] of modifies) o[cle] = cle === 'frustumCulled'; // frustumCulled revient à vrai, visible à faux
        rafraichirOmbres();
      };
    },
    /** Ce que le regard peut atteindre : le hall et les salles affichées. */
    cibles: () => [
      ...maillesHall,
      ...etats.flatMap((e) => (e.charge ? e.charge.cliquables.filter((m) => m.visible) : [])),
    ],
    diagnostic() {
      const hallModele = !hall.coque.parent;
      let lumieres = 0;
      scene.traverseVisible((o) => {
        if (o.isLight) lumieres++;
      });
      return {
        lumieres,
        eclairee,
        hallModele,
        chargees: etats.filter((e) => e.charge).map((e) => e.salle.id),
        visibles: etats.filter((e) => e.charge?.visible).map((e) => e.salle.id),
        provisoires: etats.filter((e) => e.charge?.remplacement).map((e) => e.salle.id),
        eclairage: eclairage.diagnostic(),
      };
    },
    liberer() {
      libere = true;
      if (!hall.coque.parent) scene.add(hall.coque); // à libérer aussi
      jeter(scene);
      for (const o of horsScene) o.geometry?.dispose();
      environnement.dispose();
    },
  };
}
