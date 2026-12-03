// Préparation d'une scène de salle (GLB ou remplacement) : œuvres, collisions,
// point de départ et lumières.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { salleAuGabarit } from '../salles/disposition.js';
import { enveloppeConvexe } from './collisions.js';
import { construireSalleRemplacement } from './salle-remplacement.js';


// Rendu rapproché des images Blender : courbe AgX, puis plus de contraste et de saturation.
// Un seul réglage pour tout le monde : changer de courbe recompilerait tous les shaders.
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(
  'vec3 CustomToneMapping( vec3 color ) { return color; }',
  `vec3 CustomToneMapping( vec3 color ) {
    vec3 c = max( AgXToneMapping( color ), vec3( 0.0 ) );
    c = 0.18 * pow( c / 0.18, vec3( 1.14 ) );
    float gris = dot( c, vec3( 0.2126, 0.7152, 0.0722 ) );
    return clamp( mix( vec3( gris ), c, 1.3 ), 0.0, 1.0 );
  }`,
);

/**
 * @param {object} [options]
 * @param {THREE.Object3D} [options.parent] repère dans lequel poser la salle
 * @param {(racine: THREE.Object3D) => void} [options.preparer] retouche avant analyse
 */
export async function construireScene(donnees, glb, { parent = null, preparer = () => {} } = {}) {
  const poser = (racine, d = donnees) => {
    preparer(racine);
    parent?.add(racine);
    parent?.updateMatrixWorld(true);
    return analyser(racine, d, parent);
  };
  let ancien = null;
  if (glb) {
    try {
      ancien = (await new GLTFLoader().parseAsync(glb, '')).scene;
    } catch (erreur) {
      console.warn('GLB illisible : salle provisoire utilisée.', erreur);
    }
  }
  // Seul un GLB au gabarit courant (champ « gabarit » de son JSON) est affiché tel quel.
  if (ancien && salleAuGabarit(donnees)) {
    const analyse = poser(ancien);
    if (analyse.oeuvres.length > 0) return { ...analyse, remplacement: false };
    ancien.removeFromParent();
    console.warn('GLB sans aucune œuvre reconnue : salle provisoire utilisée.');
  }
  // Sinon, salle provisoire au gabarit, qui reprend les œuvres détaillées de l'ancien GLB.
  const extraits = ancien ? extraireOeuvres(ancien, donnees) : new Map();
  const provisoire = { ...donnees, depart: null };
  const racine = construireSalleRemplacement(provisoire, extraits);
  return { ...poser(racine, provisoire), remplacement: true, reprises: extraits.size, ambiance: racine.userData.ambiance };
}

/**
 * Détache d'un ancien GLB (gabarit 12 x 12 m) les groupes `oeuvre_*` et leur `cartel_*`, pour les
 * poser dans la salle provisoire. Chaque objet rendu est centré au sol, face (côté cartel) vers +Z.
 */
export function extraireOeuvres(racine, donnees) {
  racine.updateMatrixWorld(true);
  const parNom = new Map();
  racine.traverse((o) => {
    if (o.name && !parNom.has(o.name)) parNom.set(o.name, o);
  });
  const extraits = new Map();
  for (const oeuvre of donnees.oeuvres) {
    if (oeuvre.reel) continue; // les faits réels ont leur cadre
    const objet = parNom.get(oeuvre.noeud ?? oeuvre.id) ?? parNom.get(oeuvre.id);
    if (!objet || !/^oeuvre_/i.test(objet.name)) continue;
    const base = objet.getWorldPosition(new THREE.Vector3()).setY(0);
    const cartel = oeuvre.cartelNoeud ? parNom.get(oeuvre.cartelNoeud) : null;
    const decalage = cartel?.getWorldPosition(new THREE.Vector3()).sub(base);
    const avecCartel = decalage && Math.hypot(decalage.x, decalage.z) < 3;
    const face = avecCartel ? Math.atan2(decalage.x, decalage.z) : 0;
    const pivot = new THREE.Group();
    pivot.rotation.y = -face;
    for (const o of avecCartel ? [objet, cartel] : [objet]) {
      const m = o.matrixWorld.clone();
      o.removeFromParent();
      m.decompose(o.position, o.quaternion, o.scale);
      o.position.sub(base);
      pivot.add(o);
    }
    extraits.set(oeuvre.id, new THREE.Group().add(pivot));
  }
  return extraits;
}

function empreinte(maille) {
  const geometrie = maille.geometry;
  if (!geometrie.boundingBox) geometrie.computeBoundingBox();
  const { min, max } = geometrie.boundingBox;
  const coins = [];
  for (const x of [min.x, max.x])
    for (const y of [min.y, max.y])
      for (const z of [min.z, max.z]) coins.push(new THREE.Vector3(x, y, z).applyMatrix4(maille.matrixWorld));
  const ys = coins.map((c) => c.y);
  return {
    bas: Math.min(...ys),
    haut: Math.max(...ys),
    polygone: enveloppeConvexe(coins.map((c) => [c.x, c.z])),
  };
}

/**
 * Empreintes au sol des maillages `col_*` et triangles des maillages `sol_*` (tous rendus invisibles).
 * Chaque obstacle est un polygone [x, z] portant `bas` et `haut` : il ne bloque que le visiteur
 * dont le corps occupe cette tranche (voir `obstaclesA` dans deplacement.js).
 */
export function collisionsDe(racine) {
  racine.updateMatrixWorld(true);
  const cols = [];
  const sols = [];
  racine.traverse((objet) => {
    if (/^col_/i.test(objet.name)) cols.push(objet);
    else if (/^sol_/i.test(objet.name)) sols.push(objet);
  });
  const obstacles = [];
  const caches = new Set();
  for (const col of cols) {
    col.traverse((enfant) => {
      if (!enfant.isMesh || caches.has(enfant)) return;
      caches.add(enfant);
      const e = empreinte(enfant);
      obstacles.push(Object.assign(e.polygone, { bas: e.bas, haut: e.haut }));
    });
    col.visible = false;
  }
  const triangles = [];
  const a = new THREE.Vector3();
  for (const sol of sols) {
    sol.traverse((enfant) => {
      if (!enfant.isMesh || caches.has(enfant)) return;
      caches.add(enfant);
      const g = enfant.geometry;
      const pos = g.attributes.position;
      const index = g.index;
      const n = index ? index.count : pos.count;
      const sommet = (i) => a.fromBufferAttribute(pos, index ? index.getX(i) : i).applyMatrix4(enfant.matrixWorld).toArray();
      for (let i = 0; i + 2 < n; i += 3) triangles.push([sommet(i), sommet(i + 1), sommet(i + 2)]);
    });
    sol.visible = false;
  }
  return { obstacles, caches, nombre: cols.length, triangles };
}

function analyser(racine, donnees, parent) {
  // Les positions du JSON sont données dans le repère de la salle.
  const versMonde = (v) => (parent ? parent.localToWorld(v) : v);
  const versSalle = (v) => (parent ? parent.worldToLocal(v) : v);
  racine.updateMatrixWorld(true);
  const { obstacles, caches, nombre, triangles } = collisionsDe(racine);
  let departObjet = null;
  const oeuvres = [];

  racine.traverse((objet) => {
    if (objet.name === 'depart_visiteur') departObjet = objet;
    const oeuvre = donnees.oeuvres.find((o) => o.id === objet.name || (o.noeud && o.noeud === objet.name));
    if (oeuvre) {
      objet.userData.oeuvre = oeuvre;
      oeuvres.push({ objet, oeuvre });
    }
    // Le cartel posé près de l'œuvre ouvre la même fiche.
    const duCartel = donnees.oeuvres.find((o) => o.cartelNoeud && o.cartelNoeud === objet.name);
    if (duCartel) objet.userData.oeuvre = duCartel;
  });

  // Éléments visibles, pour que les murs masquent le clic sur une œuvre.
  const cliquables = [];
  const volume = new THREE.Box3();
  let lumieresIncluses = 0;
  racine.traverse((objet) => {
    if (objet.isLight) lumieresIncluses++;
    if (objet.isMesh && !caches.has(objet)) {
      cliquables.push(objet);
      volume.expandByObject(objet);
    }
  });

  // On retient le visiteur dans le volume de la salle, même sans collisions fournies.
  const limites = volume.isEmpty()
    ? null
    : { minX: volume.min.x, maxX: volume.max.x, minZ: volume.min.z, maxZ: volume.max.z };

  const centre = new THREE.Vector3();
  if (oeuvres.length) {
    for (const { objet } of oeuvres) centre.add(new THREE.Box3().setFromObject(objet).getCenter(new THREE.Vector3()));
    centre.divideScalar(oeuvres.length);
  }

  let position;
  if (departObjet) position = departObjet.getWorldPosition(new THREE.Vector3());
  else if (donnees.depart) position = versMonde(new THREE.Vector3(...donnees.depart.position));
  else {
    const local = versSalle(centre.clone());
    position = versMonde(new THREE.Vector3(local.x, 0, local.z + 4));
  }
  const cible = donnees.depart?.cible ? versMonde(new THREE.Vector3(...donnees.depart.cible)) : centre;

  return {
    racine,
    oeuvres,
    obstacles,
    triangles,
    aDesCollisions: nombre > 0,
    cliquables,
    limites,
    lumieresIncluses,
    depart: { position: [position.x, position.z], cible: [cible.x, cible.z] },
  };
}

/** Scène d'une salle seule (images de la visite guidée) : ambiance, lumières, tone mapping et ombres. */
export function monterScene(renderer, analyse, donnees) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x101014);
  const generateur = new THREE.PMREMGenerator(renderer);
  const piece = new RoomEnvironment();
  const environnement = generateur.fromScene(piece, 0.04);
  piece.dispose();
  generateur.dispose();
  scene.environment = environnement.texture;
  scene.environmentIntensity = 0.25;
  scene.add(analyse.racine);
  eclairer(scene, analyse, donnees);
  renderer.toneMapping = THREE.CustomToneMapping;
  if (!analyse.remplacement) renderer.toneMappingExposure = donnees.rendu.exposition;
  if (scene.children.some((o) => o.isLight && o.castShadow)) {
    // Scène fixe : les ombres sont calculées une seule fois.
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.autoUpdate = false;
    renderer.shadowMap.needsUpdate = true;
    for (const maille of analyse.cliquables) {
      const vitre = [maille.material].flat().some((m) => m.transparent || m.transmission > 0);
      maille.castShadow = !vitre;
      maille.receiveShadow = true;
    }
  }
  return { scene, environnement };
}

/** Lumières décrites dans le JSON, plus un éclairage d'appoint pour ne rien laisser noir. */
function eclairer(scene, analyse, donnees) {
  const aDesLumieres = analyse.lumieresIncluses > 0;
  let ajoutees = 0;
  if (!analyse.remplacement && !aDesLumieres) {
    for (const l of donnees.lumieres) {
      const lumiere = creerLumiere(l);
      if (!lumiere) continue;
      scene.add(lumiere);
      if (lumiere.target) scene.add(lumiere.target);
      ajoutees++;
    }
  }
  const ambiance = !analyse.remplacement && donnees.rendu.ambiance;
  if (ambiance) scene.add(new THREE.HemisphereLight(ambiance.ciel, ambiance.sol, ambiance.intensite));
  else scene.add(new THREE.HemisphereLight(0xdfe6ff, 0x4a3b30, aDesLumieres || ajoutees ? 0.6 : 2));
  // Les intensités exportées depuis Blender peuvent être démesurées.
  analyse.racine.traverse((objet) => {
    if (objet.isPointLight || objet.isSpotLight) objet.intensity = Math.min(objet.intensity, 60);
    else if (objet.isDirectionalLight) objet.intensity = Math.min(objet.intensity, 3);
  });
}

export function creerLumiere({ genre, couleur, intensite, position, cible, portee, angle, penombre, ombre }) {
  if (genre === 'ambiante') return new THREE.AmbientLight(couleur, Math.min(intensite ?? 0.4, 2));
  if (genre === 'directionnelle') {
    const l = new THREE.DirectionalLight(couleur, Math.min(intensite ?? 1, 3));
    if (position) l.position.set(...position);
    if (cible) l.target.position.set(...cible);
    return l;
  }
  if (!position) return null;
  const force = Math.min(intensite ?? 10, 60);
  if (genre === 'spot') {
    // Angle total du cône, en degrés ou en radians.
    const total = angle ? (angle > Math.PI * 2 ? THREE.MathUtils.degToRad(angle) : angle) : Math.PI / 2;
    const flou = Math.min(1, Math.max(0, penombre));
    const l = new THREE.SpotLight(couleur, force, portee, Math.min(total / 2, Math.PI / 2), flou);
    if (ombre) {
      l.castShadow = true;
      l.shadow.mapSize.set(1024, 1024);
      l.shadow.bias = -0.0005;
      l.shadow.normalBias = 0.02;
    }
    l.position.set(...position);
    l.target.position.set(...(cible ?? [position[0], 0, position[2]]));
    return l;
  }
  const l = new THREE.PointLight(couleur, force, portee);
  l.position.set(...position);
  return l;
}
