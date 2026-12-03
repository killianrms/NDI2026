// Le musée en un seul monde : hall central, cinq salles chargées progressivement,
// visibilité par salle et réserve fixe de lumières.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { PMREMGenerator as PMREMGenerateurGPU } from 'three/webgpu';
import { chargerDonnees, chargerGlb } from '../salles/chargeur.js';
import { DISPOSITION, FICHIERS_HALL, hallCompatible } from '../salles/disposition.js';
import {
  APOTHEME, COTE, DEPART_HALL, GABARIT, HALL, HAUTEUR_HALL, PLACES, PLAN_HALL,
  barriere, entreesLibres, foyer, lieuDe, obstaclePlan, obstaclesGabarit, obstaclesHall, salleVisible, versLocal, versMonde,
} from './plan-monde.js';
import { panneau } from './salle-remplacement.js';
import { collisionsDe, construireScene, creerLumiere } from './scene.js';
import { obstaclesA } from './deplacement.js';
import { creerSols } from './sols.js';

// Retiré des GLB : le bout du sas (la sortie vers le hall) et l'ancien « Salle suivante ».
const A_RETIRER = /^(col_)?sas_(lisere_)?bout|^suite$/i;

// Nombre de lumières constant pendant toute la visite : three.js ne recompile pas ses shaders.
const PROJECTEURS = 3; // dont les deux premiers portent une ombre
const PONCTUELLES = 6;
const PORTEE_SALLE = 12;
const AMBIANCE_HALL = { ciel: 0xdfe6ff, sol: 0x4a3b30, intensite: 0.75 };
const AMBIANCE_PROVISOIRE = { ciel: 0xdfe6ff, sol: 0x4a3b30, intensite: 0.6 };

const MUR_HALL = '#d9cfbf';
const ACCENT = '#ffd166';
const FONCE = '#1f2027';

function bloc(largeur, hauteur, profondeur, materiau, x, y, z) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(largeur, hauteur, profondeur), materiau);
  m.position.set(x, y, z);
  m.receiveShadow = true;
  return m;
}

/** Plan du musée vu de dessus, le nord (premier côté) en haut, comme le visiteur au départ. */
function dessinerPlan(salles) {
  const toile = document.createElement('canvas');
  toile.width = toile.height = 1024;
  const c = toile.getContext('2d');
  c.fillStyle = FONCE;
  c.fillRect(0, 0, 1024, 1024);
  const px = ([x, z]) => [512 + x * 18, 560 + z * 18];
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
  const rayon = APOTHEME / Math.cos(Math.PI / PLACES.length);
  tracer(PLACES.map((_, i) => {
    const a = ((i + 0.5) * 2 * Math.PI) / PLACES.length;
    return [Math.sin(a) * rayon, -Math.cos(a) * rayon];
  }), '#3a3b45');
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  c.font = 'bold 30px system-ui, sans-serif';
  PLACES.forEach((place) => {
    const salle = salles[place.i];
    tracer([[-6, -6], [6, -6], [6, 6], [-6, 6]].map((p) => versMonde(place, p)), salle.palette?.mur ?? '#6b6478');
    const [x, y] = px(versMonde(place, [0, 0]));
    const mots = salle.nom.split(' ');
    const lignes = [mots.slice(0, 2).join(' '), mots.slice(2).join(' ')].filter(Boolean);
    c.lineWidth = 7;
    c.strokeStyle = FONCE;
    c.fillStyle = '#ffffff';
    lignes.forEach((l, k) => {
      const ly = y + (k - (lignes.length - 1) / 2) * 34;
      c.strokeText(l, x, ly, 260);
      c.fillText(l, x, ly, 260);
    });
  });
  c.fillStyle = ACCENT;
  const [vx, vy] = px([0, 2.5]);
  c.beginPath();
  c.arc(vx, vy, 13, 0, 7);
  c.fill();
  c.fillText('Vous êtes ici', vx, vy + 34);
  c.font = 'bold 46px system-ui, sans-serif';
  c.fillText('Plan du musée', 512, 40);
  const texture = new THREE.CanvasTexture(toile);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return texture;
}

/** Hall de secours (`coque`), enseignes des entrées et pupitre du plan. */
function construireHall(salles) {
  const hall = new THREE.Group();
  hall.name = 'hall';
  const enseignes = new THREE.Group();
  const mur = new THREE.MeshStandardMaterial({ color: MUR_HALL, roughness: 0.95 });
  const sol = new THREE.MeshStandardMaterial({ color: '#6e5b4b', roughness: 0.55 });
  const plafond = new THREE.MeshStandardMaterial({ color: '#2c2933', roughness: 1 });

  const rayon = APOTHEME / Math.cos(Math.PI / PLACES.length);
  const forme = new THREE.Shape(PLACES.map((_, i) => {
    const a = ((i + 0.5) * 2 * Math.PI) / PLACES.length;
    // Plan XY de la forme, basculé ensuite : y devient -z.
    return new THREE.Vector2(Math.sin(a) * rayon, Math.cos(a) * rayon);
  }));
  const dalle = new THREE.ShapeGeometry(forme);
  const plancher = new THREE.Mesh(dalle, sol);
  plancher.rotation.x = -Math.PI / 2;
  plancher.receiveShadow = true;
  const toit = new THREE.Mesh(dalle, new THREE.MeshStandardMaterial({ color: '#2c2933', roughness: 1, side: THREE.BackSide }));
  toit.rotation.x = -Math.PI / 2;
  toit.position.y = HAUTEUR_HALL;
  hall.add(plancher, toit);

  const { sas, sortie, epaisseurSeuil: e, hauteurOuverture: h } = GABARIT;
  const largeur = sas.maxX - sas.minX;
  const axe = (sas.minX + sas.maxX) / 2;
  PLACES.forEach((place) => {
    const cote = new THREE.Group();
    cote.position.set(place.origine[0], 0, place.origine[1]);
    cote.rotation.y = place.angle;
    const debut = 1.1 - COTE / 2 - 0.15;
    const fin = 1.1 + COTE / 2 + 0.15;
    // Face côté hall avancée de 2 cm : pas de faces confondues avec le fond du sas.
    const z = sortie + (e - 0.02) / 2;
    const ep = e + 0.02;
    cote.add(
      bloc(sas.minX - debut, HAUTEUR_HALL, ep, mur, (debut + sas.minX) / 2, HAUTEUR_HALL / 2, z),
      bloc(fin - sas.maxX, HAUTEUR_HALL, ep, mur, (sas.maxX + fin) / 2, HAUTEUR_HALL / 2, z),
      bloc(largeur, HAUTEUR_HALL - h, ep, mur, axe, (HAUTEUR_HALL + h) / 2, z),
      bloc(largeur, 0.1, e, plafond, axe, -0.05, sortie + e / 2), // seuil
    );
    const salle = salles[place.i];
    const enseigne = panneau([[salle.nom, 'bold 60px'], [salle.theme, 'italic 38px']], {
      largeur: 2.5, fond: FONCE, encre: '#ffffff', bord: salle.palette?.accent ?? ACCENT,
    });
    enseigne.position.set(axe, h + 0.5, sortie - 0.04);
    enseigne.rotation.y = Math.PI;
    const entree = new THREE.Group();
    entree.position.copy(cote.position);
    entree.rotation.copy(cote.rotation);
    entree.add(enseigne);
    enseignes.add(entree);
    // Encadrement lumineux de l'entrée.
    const liseré = new THREE.MeshBasicMaterial({ color: salle.palette?.accent ?? ACCENT, toneMapped: false });
    const [g, d, haut] = [[0.06, h], [0.06, h], [largeur + 0.06, 0.06]].map(
      ([l, ht]) => new THREE.Mesh(new THREE.BoxGeometry(l, ht, 0.04), liseré),
    );
    g.position.set(sas.minX, h / 2, sortie - 0.03);
    d.position.set(sas.maxX, h / 2, sortie - 0.03);
    haut.position.set(axe, h, sortie - 0.03);
    entree.add(g, d, haut);
    hall.add(cote);
  });

  // Plan incliné sur son pupitre, face au point de départ.
  const pupitre = new THREE.Group();
  pupitre.position.set(PLAN_HALL.x, 0, PLAN_HALL.z);
  const bois = new THREE.MeshStandardMaterial({ color: '#4a3a30', roughness: 0.7 });
  const plan = new THREE.Mesh(
    new THREE.PlaneGeometry(1.5, 1.5),
    new THREE.MeshBasicMaterial({ map: dessinerPlan(salles), toneMapped: false }),
  );
  plan.position.set(0, 1.2, 0.05);
  plan.rotation.x = -0.75;
  pupitre.add(bloc(0.16, 1.1, 0.16, bois, -0.55, 0.55, -0.15), bloc(0.16, 1.1, 0.16, bois, 0.55, 0.55, -0.15), plan);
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

export function creerMonde({ renderer, salles, base }) {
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
  let ambianceHall = AMBIANCE_HALL;
  let expositionHall = 1;
  let departHall = DEPART_HALL;

  const hemisphere = new THREE.HemisphereLight(AMBIANCE_HALL.ciel, AMBIANCE_HALL.sol, AMBIANCE_HALL.intensite);
  scene.add(hemisphere);
  const lampesHall = [0, 1, 2].map((i) => {
    const a = (i * 2 * Math.PI) / 3;
    const l = new THREE.PointLight(0xfff0dc, 26, 15);
    l.position.set(Math.sin(a) * 4.5, HAUTEUR_HALL - 0.6, Math.cos(a) * 4.5);
    scene.add(l);
    return l;
  });
  // Soleil de la verrière, éteint tant que hall.json n'en demande pas. Ses ombres dépendent de la qualité.
  const soleil = new THREE.DirectionalLight(0xffffff, 0);
  Object.assign(soleil.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 80 });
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
    scene.add(racine);

    const incluses = [];
    let departObjet = null;
    let planObjet = null;
    racine.traverse((o) => {
      if (o.isLight) incluses.push(o);
      if (o.name === 'depart_visiteur') departObjet = o;
      if (o.name === 'plan_hall') planObjet = o;
      if (o.isMesh && !caches.has(o)) {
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
        if (!s) return;
        s.getWorldPosition(lampe.position);
        lampe.color.copy(s.color);
        lampe.distance = s.distance || 25;
      });
    }
    if (directe) {
      directe.getWorldPosition(soleil.position);
      directe.target.getWorldPosition(soleil.target.position);
      soleil.target.updateMatrixWorld();
      soleil.color.copy(directe.color);
      soleil.intensity = Math.min(directe.intensity, 3);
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
      const [cx, , cz] = donnees.depart?.cible ?? [0, 0, plan.z];
      departHall = { x: position.x, z: position.z, lacet: Math.atan2(position.x - cx, position.z - cz), tangage: -0.1 };
    }

    hall.coque.removeFromParent();
    // Sans aucun col_*, on garde les murs du hall de secours.
    fixes = [...(nombre ? cols : obstaclesHall()), obstaclePlan(plan)];
    trianglesHall = triangles;
    recenser();
    reglerOmbres();
    ambianceHall = donnees.rendu.ambiance ?? AMBIANCE_HALL;
    expositionHall = donnees.rendu.exposition;
    maillesHall = maillesDe(racine, hall.enseignes, hall.pupitre);
    return true;
  }

  async function preparerSalle(etat) {
    const { place, salle } = etat;
    const [donnees, glb] = await Promise.all([chargerDonnees(salle, { base }), chargerGlb(salle, { base })]);
    if (libere) return null;
    const groupe = new THREE.Group();
    groupe.position.set(place.origine[0], 0, place.origine[1]);
    groupe.rotation.y = place.angle;
    scene.add(groupe);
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
    const lumieres = lumieresDe(analyse, donnees, groupe);

    const retour = panneau([['Hall central', 'bold 84px']], {
      largeur: 1.7, fond: FONCE, encre: '#ffffff', bord: ACCENT,
    });
    retour.position.set(GABARIT.interieur - 0.03, 3.04, (GABARIT.ouverture.minZ + GABARIT.ouverture.maxZ) / 2);
    retour.rotation.y = -Math.PI / 2;
    groupe.add(retour);

    // Le sas et le mur percé restent toujours affichés ; le reste suit la visibilité.
    groupe.updateMatrixWorld(true);
    const interieur = [];
    const boite = new THREE.Box3();
    const inverse = groupe.matrixWorld.clone().invert();
    for (const maille of analyse.cliquables) {
      const vitre = [maille.material].flat().some((m) => m.transparent || m.transmission > 0);
      maille.castShadow = !vitre;
      maille.receiveShadow = true;
      boite.setFromObject(maille).applyMatrix4(inverse);
      const bordSas = boite.max.x >= 6.2 && boite.min.z <= GABARIT.ouverture.maxZ + 0.3;
      if (!bordSas) interieur.push(maille);
    }
    ombresDeContact(analyse, place, groupe);
    groupe.traverse((o) => {
      if (o.isMesh && o.material === contact) interieur.push(o);
    });

    etat.charge = {
      donnees,
      groupe,
      interieur,
      lumieres,
      oeuvres: analyse.oeuvres,
      remplacement: analyse.remplacement,
      cliquables: [...analyse.cliquables, retour],
      obstacles: analyse.aDesCollisions ? analyse.obstacles : [...obstaclesGabarit(place), ...analyse.obstacles],
      triangles: analyse.triangles,
      depart: analyse.depart,
      visible: true,
    };
    recenser();
    if (eclairee === place.i) eclairee = null; // ses lumières viennent d'arriver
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
    rafraichirOmbres();
  }

  function rafraichirOmbres() {
    renderer.shadowMap.needsUpdate = true;
    for (const l of [...projecteurs, soleil]) l.shadow.needsUpdate = true;
  }

  let qualite = { ombres: 1024, ombresVivantes: false, soleil: false };
  /** Taille des cartes d'ombres et mise à jour à chaque image (personnage) selon la qualité. */
  function reglerOmbres(q = qualite) {
    qualite = q;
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

  /** À appeler à chaque image : lieu courant, salles affichées et lumières. */
  function suivre(position, dt) {
    lieu = lieuDe(position, lieu);
    voulue = foyer(position, lieu, voulue);
    // Du fond d'une salle, aucune autre n'est visible : seulement depuis le hall ou son propre sas.
    const dehors = lieu === HALL || versLocal(PLACES[lieu], position)[0] > 5.5;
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
    for (const l of [...projecteurs, ...ponctuelles]) l.intensity = (l.userData.cible ?? 0) * montee;

    const c = lieu === HALL ? null : etats[lieu].charge;
    const ambiance = !c ? ambianceHall : (!c.remplacement && c.donnees.rendu.ambiance) || AMBIANCE_PROVISOIRE;
    const k = Math.min(1, dt * 4);
    hemisphere.color.lerp(couleur.set(ambiance.ciel), k);
    hemisphere.groundColor.lerp(couleur.set(ambiance.sol), k);
    hemisphere.intensity += (ambiance.intensite - hemisphere.intensity) * k;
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
      };
    },
    liberer() {
      libere = true;
      if (!hall.coque.parent) scene.add(hall.coque); // à libérer aussi
      scene.traverse((o) => {
        o.geometry?.dispose();
        for (const m of [o.material].flat()) {
          if (!m) continue;
          for (const v of Object.values(m)) if (v?.isTexture) v.dispose();
          m.dispose();
        }
        o.shadow?.dispose?.();
      });
      environnement.dispose();
    },
  };
}
