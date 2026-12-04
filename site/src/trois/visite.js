// Visite du musée continu : personnage à la troisième personne (ou vue subjective, touche V),
// marche, course, saut, et rendu « cinéma » (rendu.js).
import * as THREE from 'three';
import { preparerVol } from '../cinematique/trajet.js';
import { trouverSalle } from '../salles/registre.js';
import { RAIDEURS, amortir, amortirSansTraverser, facteur } from './amorti.js';
import { cadrerOeuvre, tourner as tournerAutour } from './cadrage.js';
import { deplacer } from './collisions.js';
import { REGLAGES, avancerCorps, creerCorps, obstaclesA } from './deplacement.js';
import { creerMonde } from './monde.js';
import { creerEcranChargement } from '../ui/chargement.js';
import { chargerPersonnage, estStatue } from './personnage.js';
import { creerAmbiance } from './ambiance.js';
import { creerEveil, doitEveiller, marquerVu } from './eveil.js';
import { HALL, PLACES, dansSalle, versLocal } from './plan-monde.js';
import { QUALITES, creerRendu, mouvementReduit } from './rendu.js';
import { MARCHE_MAX } from './sols.js';
import { creerHubert3d } from './hubert3d.js';
import { ARRIVEE, PLACE, REPLIS, cibleSuivi, placeExamen, vol } from '../mascotte/vol.js';
import { choisirPlace, placesExamen } from '../mascotte/placement.js';

const HAUTEUR_YEUX = 1.6;
const ROTATION = 1.9; // rad/s
const PORTEE = 6; // distance maximale pour examiner une œuvre
const RECUL = 2.7; // distance de la caméra derrière le personnage
const EPAULE = 0.6; // décalage latéral de la caméra (par-dessus l'épaule)
const PIVOT = 1.85; // hauteur du pivot : la caméra passe au-dessus de la tête
const CLE_VUE = 'musee.vue';

// event.code désigne la position physique : KeyW/A/S/D couvre ZQSD et WASD.
const TOUCHES = {
  KeyW: 'avant',
  ArrowUp: 'avant',
  KeyS: 'arriere',
  ArrowDown: 'arriere',
  KeyA: 'gauche',
  KeyD: 'droite',
  ArrowLeft: 'tournerGauche',
  ArrowRight: 'tournerDroite',
  ShiftLeft: 'course',
  ShiftRight: 'course',
};

const SALLES_PLACEES = PLACES.map((place) => trouverSalle(place.id));
const indiceDe = (id) => {
  const i = SALLES_PLACEES.findIndex((s) => s.id === id);
  return i < 0 ? HALL : i;
};
const idDe = (lieu) => (lieu === HALL ? HALL : SALLES_PLACEES[lieu].id);

/**
 * Les ombres du musée sont figées (rendu.js) : le personnage n'y projette plus rien, sinon son
 * ombre resterait là où il était au dernier calcul. Il reçoit à la place une tache douce au sol.
 */
function creerOmbreContact(racine) {
  racine.traverse((o) => {
    if (o.isMesh) o.castShadow = false;
  });
  const toile = document.createElement('canvas');
  toile.width = toile.height = 64;
  const c = toile.getContext('2d');
  const degrade = c.createRadialGradient(32, 32, 0, 32, 32, 32);
  degrade.addColorStop(0, 'rgba(255,255,255,1)');
  degrade.addColorStop(0.45, 'rgba(255,255,255,0.6)');
  degrade.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = degrade;
  c.fillRect(0, 0, 64, 64);
  const tache = new THREE.Mesh(
    new THREE.PlaneGeometry(0.95, 0.95),
    new THREE.MeshBasicMaterial({ color: 0x000000, alphaMap: new THREE.CanvasTexture(toile), transparent: true, depthWrite: false }),
  );
  tache.rotation.x = -Math.PI / 2;
  tache.name = 'ombre_visiteur';
  tache.renderOrder = 1;
  return tache;
}

// Dernière position, pour reprendre sa place après un détour (enquête, fiche accessible).
let memoire = null;

// Les touches tapées dans le panneau d'Hubert ou un champ ne déplacent pas le visiteur.
const horsVisite = (cible) => cible instanceof Element && cible.closest('.hubert, .salles-3d, input, select, textarea');

// Éveils déjà joués depuis le chargement de la page (même interface que sessionStorage).
const eveilsVus = (() => {
  const valeurs = new Map();
  return { getItem: (c) => valeurs.get(c) ?? null, setItem: (c, v) => valeurs.set(c, v) };
})();

/**
 * @param {object} options
 * @param {string} options.depart identifiant d'une salle, ou `hall`
 * @param {(id: string) => void} [options.surLieu] appelé quand le visiteur change de salle en marchant
 */
export async function lancerVisite(options) {
  // L'écran de chargement couvre la visite jusqu'à ce que le hall et les salles aient été rendus.
  const ecran = creerEcranChargement(options.conteneur, { total: SALLES_PLACEES.length, reduit: mouvementReduit() });
  try {
    return await monterVisite(options, ecran);
  } catch (erreur) {
    ecran.retirer();
    throw erreur;
  }
}

async function monterVisite({
  conteneur, depart: idDepart, base, surOeuvre, estSuspendue, surLieu = () => {}, surEvenement = () => {},
  delaiImmobile = () => 25_000, surHubert = () => {},
}, ecran) {
  const rendu = await creerRendu();
  const { renderer } = rendu;
  const monde = creerMonde({ renderer, salles: SALLES_PLACEES, base, prechauffer: (objet) => rendu.prechauffer(objet) });
  const { scene } = monde;
  let personnage = null;
  // Rappels appelés à chaque image après le visiteur (compagnons de la visite à plusieurs, ui/compagnons3d.js).
  const parImage = new Set();
  // Hubert, le hibou-guide, vole à côté du visiteur (hubert3d.js).
  const mascotte = creerHubert3d({ reduit: mouvementReduit });
  scene.add(mascotte.racine);
  const liberer = () => {
    mascotte.liberer();
    personnage?.liberer();
    monde.liberer();
    rendu.liberer();
  };
  let lieu = indiceDe(idDepart);
  try {
    [personnage] = await Promise.all([
      chargerPersonnage(`${base}modeles/visiteur.glb`),
      monde.chargerHall().then(() => (lieu !== HALL ? monde.charger(lieu) : null)),
    ]);
  } catch (erreur) {
    liberer();
    throw erreur;
  }
  if (personnage) scene.add(personnage.racine);
  const ombrePersonnage = personnage ? creerOmbreContact(personnage.racine) : null;
  if (ombrePersonnage) scene.add(ombrePersonnage);

  const camera = new THREE.PerspectiveCamera(70, 1, 0.05, 260);
  camera.rotation.order = 'YXZ';
  let fovBase = 70;
  let lacet; // orientation demandée
  let tangage;
  // Orientation et position affichées : elles rejoignent la demande avec un amortissement.
  const vu = { lacet: 0, tangage: 0, x: 0, y: 0, z: 0 };
  let rotation = 0; // vitesse de rotation au clavier
  let ecart = EPAULE; // décalage d'épaule courant
  let plan = null; // plan rapproché d'une œuvre en cours
  const corps = creerCorps(0, 0);
  // x et z restent les noms utilisés partout : ils lisent et écrivent le corps.
  let modeVue = 'premiere';
  try {
    if (personnage && localStorage.getItem(CLE_VUE) !== 'premiere') modeVue = 'tierce';
  } catch {
    if (personnage) modeVue = 'tierce';
  }
  let sautDemande = false;
  let courseTactile = false;
  let evenements = { saute: false, atterri: false };

  /** Point de départ d'une salle (chargée) ou du hall. */
  function departDe(ou) {
    if (ou === HALL) return monde.departHall();
    const { position: [px, pz], cible: [cx, cz] } = monde.salle(ou).depart;
    return { x: px, z: pz, lacet: Math.atan2(px - cx, pz - cz), tangage: -0.1 };
  }
  function poserCorps(px, pz, py = 0) {
    Object.assign(corps, creerCorps(px, pz, monde.sols().hauteur(px, pz, py + MARCHE_MAX)));
    personnage?.orienter(lacet + Math.PI);
  }
  function installer(ou, pose = departDe(ou)) {
    lieu = ou;
    monde.situer(ou);
    ({ lacet, tangage } = pose);
    poserCorps(pose.x, pose.z, pose.y ?? 0);
  }
  installer(lieu, memoire?.id === idDe(lieu) ? memoire.pose : undefined);

  let activite = performance.now();
  let immobileSignale = false;
  let blocage = 0;
  const actif = () => {
    activite = performance.now();
    immobileSignale = false;
  };

  // `charge` : écran opaque ; `fondu` : il disparaît ; null : visite en cours.
  let chargement = 'charge';
  const canvas = rendu.canvas;
  canvas.tabIndex = 0;
  canvas.setAttribute('role', 'application');
  conteneur.prepend(canvas);

  const viseur = conteneur.querySelector('[data-viseur]');
  const invite = conteneur.querySelector('[data-invite]');
  const examiner = conteneur.querySelector('[data-examiner]');
  const etat = conteneur.querySelector('[data-etat]');

  function decrire() {
    const nom = lieu === HALL ? 'Hall central' : `Salle « ${SALLES_PLACEES[lieu].nom} »`;
    canvas.setAttribute(
      'aria-label',
      `${nom} en 3D. Se déplacer avec Z, Q, S, D ou les flèches, Maj pour courir, Espace pour sauter, V pour changer de vue, E pour examiner une œuvre, M pour la liste des salles. La visite cinématique propose le même contenu avec un parcours guidé.`,
    );
    const provisoire = lieu !== HALL && monde.salle(lieu)?.remplacement;
    etat.textContent = provisoire ? 'Salle provisoire au nouveau gabarit, en attendant le modèle définitif.' : '';
  }

  const arret = new AbortController();
  const options = { signal: arret.signal };
  const actives = new Set();
  const rayon = new THREE.Raycaster();
  rayon.far = PORTEE;
  const centre = new THREE.Vector2(0, 0);

  // Caméra : vue subjective avec balancement discret, ou caméra d'épaule qui évite les murs.
  const pivot = new THREE.Vector3();
  let recul = RECUL;
  let pas = 0; // phase de la foulée
  let affaissement = 0; // petit fléchissement à la réception d'un saut
  const enVueTierce = () => modeVue === 'tierce' && personnage;

  /** Distance libre depuis le pivot dans la direction (dx, dz), en restant à 0,2 m des obstacles. */
  function distanceLibre(px, pz, dx, dz, max, hauteur) {
    const murs = monde.obstacles().filter((o) => o.bas === undefined || (o.bas < hauteur + 0.3 && o.haut > hauteur - 0.4));
    const normes = Math.hypot(dx, dz) || 1;
    let libre = 0;
    for (let d = 0.1; d <= max + 1e-6; d += 0.1) {
      const qx = px + (dx / normes) * d;
      const qz = pz + (dz / normes) * d;
      const [rx, rz] = deplacer([qx, qz], [0, 0], murs, { rayon: 0.22 });
      if (Math.hypot(rx - qx, rz - qz) > 1e-4) break;
      libre = d;
    }
    return libre;
  }

  function placerCamera(dt = 0, forcerSubjectif = false) {
    // dt = 0 : saut (départ, téléportation), sans amortissement. Mouvement réduit : presque aucun retard.
    const raideur = (r) => (mouvementReduit() ? 1000 : r);
    const net = dt === 0 || Math.hypot(corps.x - vu.x, corps.z - vu.z) > 3;
    const suivre = (nom, cible, r) => (vu[nom] = net ? cible : amortir(vu[nom], cible, dt, raideur(r)));
    suivre('lacet', lacet, RAIDEURS.regard);
    suivre('tangage', tangage, RAIDEURS.regard);
    suivre('x', corps.x, RAIDEURS.position);
    suivre('z', corps.z, RAIDEURS.position);
    suivre('y', corps.y, RAIDEURS.hauteur);
    camera.rotation.set(vu.tangage, vu.lacet, 0);
    const vitesse = Math.hypot(corps.vx, corps.vz);
    const doux = !mouvementReduit();
    affaissement = Math.max(0, affaissement - dt * 0.6);
    if (!enVueTierce() || forcerSubjectif) {
      let bob = 0;
      let lateral = 0;
      if (doux && corps.auSol && vitesse > 0.2) {
        pas += dt * (4.2 + vitesse * 1.1);
        const k = Math.min(1, vitesse / REGLAGES.course) * 0.5 + 0.2;
        bob = Math.abs(Math.sin(pas)) * 0.045 * k - 0.02 * k;
        lateral = Math.cos(pas) * 0.018 * k;
      }
      camera.position.set(
        vu.x + Math.cos(vu.lacet) * lateral,
        vu.y + HAUTEUR_YEUX + bob - (doux ? affaissement : 0),
        vu.z - Math.sin(vu.lacet) * lateral,
      );
      personnage && (personnage.racine.visible = false);
      return;
    }
    // Pivot amorti : le cadre suit le personnage avec un léger retard, comme une caméra portée.
    const cible = new THREE.Vector3(corps.x, corps.y + PIVOT - (doux ? affaissement * 0.5 : 0), corps.z);
    if (dt === 0 || pivot.distanceTo(cible) > 3) pivot.copy(cible);
    else pivot.lerp(cible, facteur(dt, doux ? 14 : 40));
    const avant = new THREE.Vector3(0, 0, -1).applyEuler(camera.rotation);
    const droite = new THREE.Vector3(Math.cos(vu.lacet), 0, -Math.sin(vu.lacet));
    const voulu = RECUL * (vitesse > REGLAGES.marche * 1.2 ? 1.1 : 1);
    // Point d'épaule, puis recul : chacun limité par les murs.
    const epaule = distanceLibre(pivot.x, pivot.z, droite.x, droite.z, EPAULE, pivot.y);
    ecart = amortirSansTraverser(ecart, epaule, dt, RAIDEURS.epaule);
    const ex = pivot.x + droite.x * ecart;
    const ez = pivot.z + droite.z * ecart;
    const horiz = Math.hypot(avant.x, avant.z);
    const hauteurCam = pivot.y - avant.y * voulu;
    const libre = horiz > 0.05 ? distanceLibre(ex, ez, -avant.x, -avant.z, voulu * horiz, hauteurCam) / horiz : voulu;
    const possible = Math.max(0.25, Math.min(voulu, libre));
    // Rapprochement immédiat (jamais dans un mur), éloignement progressif.
    recul = amortirSansTraverser(recul, possible, dt, 3);
    // Faute de recul (mur derrière), la caméra monte un peu : la tête du personnage descend dans le cadre.
    const grue = Math.min(0.45, Math.max(0, voulu - recul) * 0.35);
    const hauteur = Math.min(corps.y + 2.6, pivot.y - avant.y * recul + grue);
    camera.position.set(ex - avant.x * recul, Math.max(corps.y + 0.4, hauteur), ez - avant.z * recul);
    personnage.racine.visible = recul > 0.9;
  }

  function viser(point = centre) {
    camera.updateMatrixWorld();
    rayon.far = PORTEE + (enVueTierce() ? recul : 0);
    rayon.setFromCamera(point, camera);
    for (const touche of rayon.intersectObjects(monde.cibles(), false)) {
      for (let o = touche.object; o; o = o.parent) {
        if (o.userData.oeuvre) return o.userData.oeuvre;
      }
      // Une vitre (vitrine) laisse passer le regard, tout autre objet le masque.
      const m = [touche.object.material].flat()[0];
      if (!(m.transmission > 0 || (m.transparent && m.opacity < 0.6))) break;
    }
    return null;
  }

  const rayonHubert = new THREE.Raycaster();
  rayonHubert.far = 12;
  /** Le point visé (centre de l'écran par défaut) touche-t-il Hubert ? */
  function viserHubert(point = centre) {
    camera.updateMatrixWorld();
    rayonHubert.setFromCamera(point, camera);
    return mascotte.touche(rayonHubert) !== null;
  }

  /** Pendant un examen : centre et rayon d'Hubert à l'écran (pixels), ou null s'il n'est pas visible. */
  function positionHubert() {
    if (!plan || !mascotte.racine.visible || !mascotte.dessine()) return null;
    camera.updateMatrixWorld();
    const p = mascotte.racine.position.clone();
    const profondeur = -p.clone().applyMatrix4(camera.matrixWorldInverse).z;
    if (profondeur <= camera.near) return null;
    p.project(camera);
    const r = canvas.getBoundingClientRect();
    return {
      x: r.left + ((p.x + 1) / 2) * r.width,
      y: r.top + ((1 - p.y) / 2) * r.height,
      r: (((0.24 * mascotte.racine.scale.x) / profondeur) * camera.projectionMatrix.elements[5] * r.height) / 2,
    };
  }

  const boites = new WeakMap();
  /** Boîtes (monde) d'une œuvre et de son cartel ; ce qui pend du plafond ne compte pas. */
  function boitesDe(i, oeuvre) {
    if (boites.has(oeuvre)) return boites.get(oeuvre);
    const salle = monde.salle(i);
    if (!salle) return null;
    salle.groupe.updateMatrixWorld(true);
    const objet = salle.oeuvres.find((o) => o.oeuvre === oeuvre)?.objet;
    const noeud = oeuvre.cartelNoeud ? salle.groupe.getObjectByName(oeuvre.cartelNoeud) : null;
    const corpsOeuvre = new THREE.Box3();
    const element = new THREE.Box3();
    objet?.traverse((o) => {
      if (!o.isMesh) return;
      for (let a = o; a; a = a.parent) if (a === noeud) return;
      element.setFromObject(o);
      if (element.min.y < 2) corpsOeuvre.union(element);
    });
    const r = { oeuvre: corpsOeuvre.isEmpty() ? null : corpsOeuvre, cartel: noeud ? new THREE.Box3().setFromObject(noeud) : null };
    boites.set(oeuvre, r);
    return r;
  }

  /** Rectangle à l'écran (pixels de la page) d'une boîte du monde, ou null si elle est derrière la caméra. */
  function rectEcran(boite, oeil = camera) {
    if (!boite || boite.isEmpty()) return null;
    oeil.updateMatrixWorld();
    const r = canvas.getBoundingClientRect();
    const p = new THREE.Vector3();
    const rect = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
    for (let k = 0; k < 8; k++) {
      p.set(k & 1 ? boite.max.x : boite.min.x, k & 2 ? boite.max.y : boite.min.y, k & 4 ? boite.max.z : boite.min.z)
        .applyMatrix4(oeil.matrixWorldInverse);
      if (p.z > -oeil.near) p.z = -oeil.near; // coin derrière la caméra : ramené au plan proche
      p.applyMatrix4(oeil.projectionMatrix);
      const x = r.left + ((p.x + 1) / 2) * r.width;
      const y = r.top + ((1 - p.y) / 2) * r.height;
      rect.x0 = Math.min(rect.x0, x);
      rect.x1 = Math.max(rect.x1, x);
      rect.y0 = Math.min(rect.y0, y);
      rect.y1 = Math.max(rect.y1, y);
    }
    if (boite.getCenter(p).applyMatrix4(oeil.matrixWorldInverse).z > -oeil.near) return null;
    return rect;
  }

  /** Rectangle à l'écran d'Hubert (examen ou visite libre). */
  function rectHubert() {
    camera.updateMatrixWorld();
    const p = mascotte.racine.position.clone();
    const profondeur = -p.clone().applyMatrix4(camera.matrixWorldInverse).z;
    if (!mascotte.racine.visible || profondeur <= camera.near) return null;
    p.project(camera);
    const r = canvas.getBoundingClientRect();
    const x = r.left + ((p.x + 1) / 2) * r.width;
    const y = r.top + ((1 - p.y) / 2) * r.height;
    const d = ((0.22 * mascotte.racine.scale.x) / profondeur) * camera.projectionMatrix.elements[5] * r.height / 2;
    return { x0: x - d, y0: y - d, x1: x + d, y1: y + d, profondeur };
  }

  const RAYON_HIBOU = 0.24;
  const cameraVisee = new THREE.PerspectiveCamera();
  let placeHubert = null; // { choix, depuis } : voir placement.js
  let modePlace = '';
  const mursA = (y) => monde.obstacles().filter((o) => o.bas === undefined || (o.bas < y + 0.3 && o.haut > y - 0.4));

  /** Rectangle qu'aurait Hubert à ce point, vu par `oeil`. */
  function rectEn(point, echelle, oeil) {
    const p = new THREE.Vector3(point.x, point.y, point.z);
    const profondeur = -p.clone().applyMatrix4(oeil.matrixWorldInverse).z;
    if (profondeur <= oeil.near) return null;
    p.project(oeil);
    const r = canvas.getBoundingClientRect();
    const x = r.left + ((p.x + 1) / 2) * r.width;
    const y = r.top + ((1 - p.y) / 2) * r.height;
    const d = (((RAYON_HIBOU * echelle) / profondeur) * oeil.projectionMatrix.elements[5] * r.height) / 2;
    return { x0: x - d, y0: y - d, x1: x + d, y1: y + d };
  }

  /** Zone de l'écran non couverte : champ du canvas, moins les bandes noires et la fiche pendant un examen. */
  function champLibre() {
    const c = canvas.getBoundingClientRect();
    const dialogue = plan?.sens === 'aller' ? document.querySelector('dialog.plan[open]') : null;
    const haut = dialogue?.querySelector('.plan-bande.haut')?.offsetHeight;
    const fiche = dialogue?.querySelector('.plan-boite')?.getBoundingClientRect().top;
    return { x0: c.left, x1: c.right, y0: dialogue ? dialogue.getBoundingClientRect().top + (haut ?? 0) : c.top, y1: fiche ?? c.bottom };
  }

  /** Place d'Hubert pendant l'examen : la première qui ne cache ni le cartel ni l'œuvre. */
  function placeEnExamen(dt) {
    // Pendant le vol, on juge depuis la vue d'arrivée ; ensuite depuis la caméra, qui tourne autour de l'œuvre.
    let oeil = camera;
    const pose = plan.vol ? plan.vue : plan.courante;
    if (plan.vol) {
      oeil = cameraVisee.copy(camera, false);
      oeil.position.set(...pose.position);
      oeil.lookAt(...pose.cible);
    }
    oeil.updateMatrixWorld();
    const habituelle = placeExamen(pose.position, pose.cible, camera);
    const lieuOeuvre = indiceDe(salleDe(plan.oeuvre)?.id);
    const b = lieuOeuvre === HALL ? null : boitesDe(lieuOeuvre, plan.oeuvre);
    if (!b) return habituelle;
    const champ = champLibre();
    const enHabituelle = rectEn(habituelle, 1, oeil);
    if (!enHabituelle || champ.y1 <= champ.y0) return habituelle;
    const demi = (enHabituelle.x1 - enHabituelle.x0) / 2;
    const profondeur = -new THREE.Vector3(habituelle.x, habituelle.y, habituelle.z).applyMatrix4(oeil.matrixWorldInverse).z;
    const canevas = canvas.getBoundingClientRect();
    const centre = { x: (enHabituelle.x0 + enHabituelle.x1) / 2, y: (enHabituelle.y0 + enHabituelle.y1) / 2 };
    /** Point du monde derrière un pixel ; rapproché (et réduit d'autant) s'il tombe dans un mur. */
    const enMonde = ({ x, y, echelle }) => {
      const rayonEcran = new THREE.Vector3(((x - canevas.left) / canevas.width) * 2 - 1, 1 - ((y - canevas.top) / canevas.height) * 2, 0.5)
        .unproject(oeil).sub(oeil.position).normalize();
      const axe = -rayonEcran.clone().transformDirection(oeil.matrixWorldInverse).z;
      let point;
      for (const k of [1, 0.75, 0.55, 0.4]) {
        const p = oeil.position.clone().addScaledVector(rayonEcran, (profondeur * k) / axe);
        point = { x: p.x, y: p.y, z: p.z, echelle: echelle * k };
        const [qx, qz] = deplacer([p.x, p.z], [0, 0], mursA(p.y), { rayon: 0.2 * k });
        if (dansSalle(versLocal(PLACES[lieuOeuvre], [p.x, p.z]), 0.2) && Math.hypot(qx - p.x, qz - p.z) < 1e-3 && p.y > 0.3 && p.y < 5.7) break;
      }
      return point;
    };
    const places = placesExamen(champ, demi, centre);
    const points = places.map((p, i) => (i === 0 ? { ...habituelle, echelle: 1 } : enMonde(p)));
    placeHubert = choisirPlace(points.map((p) => rectEn(p, p.echelle, oeil)), {
      cartels: [rectEcran(b.cartel, oeil)].filter(Boolean),
      oeuvres: [rectEcran(b.oeuvre, oeil)].filter(Boolean),
      champ,
    }, placeHubert, dt);
    return points[placeHubert.choix];
  }

  /** Place de suivi : celle d'habitude, sauf si elle masque un cartel, l'œuvre visée, ou sort du champ. */
  function placeDeSuivi(dt, vue, murs) {
    const places = [PLACE[vue], ...REPLIS[vue]];
    camera.updateMatrixWorld();
    const rects = places.map((place) => {
      const c = cibleSuivi(corps, vu.lacet, vue, place);
      const [x, z] = deplacer([corps.x, corps.z], [c.x - corps.x, c.z - corps.z], murs, { rayon: 0.2 });
      return rectEn({ x, y: c.y, z }, place.echelle ?? 1, camera);
    });
    const salle = lieu === HALL ? null : monde.salle(lieu);
    const cartels = [];
    let oeuvres = [];
    for (const { oeuvre, objet } of salle?.oeuvres ?? []) {
      const b = objet && boitesDe(lieu, oeuvre);
      if (!b) continue;
      if (b.cartel && b.cartel.distanceToPoint(camera.position) < 7) cartels.push(rectEcran(b.cartel));
      if (oeuvre === affichee) oeuvres = [rectEcran(b.oeuvre)].filter(Boolean);
    }
    placeHubert = choisirPlace(rects, { cartels: cartels.filter(Boolean), oeuvres, champ: champLibre() }, placeHubert, dt);
    return places[placeHubert.choix];
  }

  /** Hubert : à côté du visiteur, près de l'œuvre pendant un examen, caché pendant l'éveil. */
  function guiderHubert(dt) {
    const vue = enVueTierce() ? 'tierce' : 'premiere';
    const mode = plan?.sens === 'aller' ? 'examen' : vue;
    if (mode !== modePlace || dt === 0) placeHubert = null;
    modePlace = mode;
    if (mode === 'examen') {
      mascotte.examiner(dt, placeEnExamen(dt), camera.position);
      return;
    }
    const murs = mursA(corps.y + 1.5);
    mascotte.suivre(dt, corps, vu.lacet, vue, camera.position, murs, placeDeSuivi(dt, vue, murs));
  }

  const relacher = () => actives.clear();

  const salleDe = (oeuvre) =>
    SALLES_PLACEES.find((_, i) => monde.salle(i)?.oeuvres.some((o) => o.oeuvre === oeuvre));

  function ouvrir(oeuvre) {
    if (!oeuvre || plan?.sens === 'aller') return;
    relacher();
    if (document.pointerLockElement) document.exitPointerLock();
    const id = salleDe(oeuvre)?.id;
    entrerPlan(oeuvre, indiceDe(id));
    surOeuvre(oeuvre, id);
  }

  /** Pose actuelle de la caméra sous la forme { position, cible }. */
  function poseCamera() {
    const avant = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion);
    return { position: camera.position.toArray(), cible: avant.multiplyScalar(3).add(camera.position).toArray() };
  }

  function volVers(de, vers) {
    const trajet = preparerVol(de, vers);
    return { trajet, duree: Math.min(trajet.duree, trajet.points.length > 2 ? 2.2 : 1.2), t: 0 };
  }

  /** Bandes noires (posées par l'interface), caméra vers l'œuvre, puis rotation lente. */
  function entrerPlan(oeuvre, i) {
    placerCamera();
    const depart = poseCamera();
    const salle = i === HALL ? null : monde.salle(i);
    const vue = (salle && cadrerOeuvre({
      salle, id: oeuvre.id, place: PLACES[i], fov: 48, aspect: camera.aspect, occulteurs: monde.occulteurs(i),
    }))
      || { ...depart, orbite: null };
    plan = { sens: 'aller', oeuvre, depart, vue, courante: depart, temps: 0, vol: mouvementReduit() ? null : volVers(depart, vue) };
    if (personnage) personnage.racine.visible = false;
    conteneur.classList.add('en-plan');
    cadrerPlan(true);
  }

  /** Projection : champ resserré et sujet remonté au-dessus du dialogue. */
  function cadrerPlan(actif) {
    const l = conteneur.clientWidth || 1;
    const h = conteneur.clientHeight || 1;
    if (actif) {
      camera.fov = l < h ? 62 : 48;
      camera.setViewOffset(l, h, 0, h * 0.14, l, h);
    } else {
      camera.fov = fovBase;
      camera.clearViewOffset();
    }
    camera.updateProjectionMatrix();
  }

  /** Retour exactement à sa place : le corps et le regard n'ont pas bougé. */
  function quitterPlan() {
    if (!plan || plan.sens === 'retour') return;
    if (mouvementReduit()) return finirPlan();
    plan.sens = 'retour';
    plan.vol = volVers(plan.courante, plan.depart);
  }

  function finirPlan() {
    plan = null;
    conteneur.classList.remove('en-plan');
    cadrerPlan(false);
    placerCamera();
    actif();
  }

  function animerPlan(dt) {
    if (plan.vol) {
      plan.vol.t += dt / plan.vol.duree;
      plan.courante = plan.vol.trajet.a(plan.vol.t);
      if (plan.vol.t >= 1) {
        plan.vol = null;
        if (plan.sens === 'retour') return finirPlan();
      }
    } else if (mouvementReduit()) {
      plan.courante = plan.vue;
    } else {
      plan.temps += dt;
      plan.courante = tournerAutour(plan.vue, plan.temps);
    }
    camera.position.set(...plan.courante.position);
    camera.lookAt(...plan.courante.cible);
  }

  function tourner(dx, dy, sensibilite) {
    actif();
    lacet -= dx * sensibilite;
    tangage = THREE.MathUtils.clamp(tangage - dy * sensibilite, -1.4, 1.4);
  }

  // Clavier
  window.addEventListener(
    'keydown',
    (e) => {
      if (chargement || estSuspendue() || e.ctrlKey || e.metaKey || e.altKey || horsVisite(e.target)) return;
      actif();
      if (e.code === 'KeyE') {
        e.preventDefault();
        if (!e.repeat) ouvrir(viser());
      } else if (e.code === 'KeyV') {
        e.preventDefault();
        if (!e.repeat) basculerVue();
      } else if (e.code === 'Space') {
        // Sur un bouton ou un lien, Espace garde son rôle d'activation.
        if (e.target instanceof Element && e.target.closest('button, a, summary, [role=button]')) return;
        e.preventDefault();
        if (!e.repeat) sautDemande = true;
      } else if (TOUCHES[e.code]) {
        e.preventDefault();
        actives.add(e.code);
      }
    },
    options,
  );
  window.addEventListener('keyup', (e) => actives.delete(e.code), options);
  window.addEventListener('blur', relacher, options);

  // Souris et toucher : verrouillage du pointeur à la souris, glisser sinon.
  let glisse = null;
  canvas.addEventListener(
    'pointerdown',
    (e) => {
      actif();
      canvas.focus({ preventScroll: true });
      if (document.pointerLockElement === canvas) {
        if (e.button === 0 && !plan && viserHubert()) surHubert();
        else if (e.button === 0) ouvrir(viser());
        return;
      }
      glisse = { id: e.pointerId, x: e.clientX, y: e.clientY, parcouru: 0 };
      canvas.setPointerCapture(e.pointerId);
    },
    options,
  );
  canvas.addEventListener(
    'pointermove',
    (e) => {
      if (!glisse || e.pointerId !== glisse.id) return;
      const dx = e.clientX - glisse.x;
      const dy = e.clientY - glisse.y;
      glisse.parcouru += Math.hypot(dx, dy);
      glisse.x = e.clientX;
      glisse.y = e.clientY;
      tourner(dx, dy, 0.005);
    },
    options,
  );
  canvas.addEventListener(
    'pointerup',
    (e) => {
      if (!glisse || e.pointerId !== glisse.id) return;
      const clic = glisse.parcouru < 8;
      glisse = null;
      if (!clic) return;
      const r = canvas.getBoundingClientRect();
      const point = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
      if (!plan && viserHubert(point)) {
        surHubert();
        return;
      }
      const oeuvre = viser(point);
      if (oeuvre) ouvrir(oeuvre);
      else if (e.pointerType === 'mouse') canvas.requestPointerLock?.()?.catch?.(() => {});
    },
    options,
  );
  canvas.addEventListener('pointercancel', () => (glisse = null), options);
  document.addEventListener(
    'mousemove',
    (e) => {
      if (document.pointerLockElement === canvas) tourner(e.movementX, e.movementY, 0.0022);
    },
    options,
  );

  function avancer(actions, dt) {
    const consigne = (actions.has('tournerGauche') - actions.has('tournerDroite')) * ROTATION;
    rotation = mouvementReduit() ? consigne : amortir(rotation, consigne, dt, RAIDEURS.clavier);
    if (!consigne && Math.abs(rotation) < 0.01) rotation = 0;
    lacet += rotation * dt;
    const f = actions.has('avant') - actions.has('arriere');
    const s = actions.has('droite') - actions.has('gauche');
    const n = Math.hypot(f, s) || 1;
    const entree = {
      dx: (-Math.sin(lacet) * f + Math.cos(lacet) * s) / n,
      dz: (-Math.cos(lacet) * f - Math.sin(lacet) * s) / n,
      course: actions.has('course') || courseTactile,
      saut: sautDemande,
    };
    sautDemande = false;
    // Sous-pas de 1/60 s au plus : la physique reste stable si une image tarde.
    const tranches = Math.max(1, Math.ceil(dt * 60));
    const bilan = { saute: false, atterri: false };
    for (let i = 0; i < tranches; i++) {
      const e = avancerCorps(corps, entree, dt / tranches, { obstacles: monde.obstacles(), sols: monde.sols() });
      bilan.saute ||= e.saute;
      bilan.atterri ||= e.atterri;
      entree.saut = false;
    }
    if (bilan.atterri) affaissement = Math.min(0.12, corps.atterrissage * 0.012);
    evenements = bilan;
  }

  function basculerVue() {
    if (!personnage) {
      etat.textContent = 'Personnage indisponible : vue subjective seulement.';
      return;
    }
    modeVue = modeVue === 'tierce' ? 'premiere' : 'tierce';
    try {
      localStorage.setItem(CLE_VUE, modeVue);
    } catch {
      /* stockage indisponible */
    }
    recul = 0.3;
    pivot.set(corps.x, corps.y + PIVOT, corps.z);
    const bouton = conteneur.querySelector('[data-action="vue"]');
    bouton?.setAttribute('aria-pressed', String(modeVue === 'premiere'));
    etat.textContent = modeVue === 'tierce' ? 'Vue à la troisième personne.' : 'Vue subjective.';
    actif();
  }

  // Boutons tactiles : maintenir pour se déplacer.
  for (const bouton of conteneur.querySelectorAll('[data-touche]')) {
    const code = bouton.dataset.touche;
    const lacher = () => actives.delete(code);
    bouton.addEventListener(
      'pointerdown',
      (e) => {
        e.preventDefault();
        actif();
        actives.add(code);
      },
      options,
    );
    for (const type of ['pointerup', 'pointercancel', 'pointerleave']) bouton.addEventListener(type, lacher, options);
    bouton.addEventListener('contextmenu', (e) => e.preventDefault(), options);
    // Activation au clavier ou par lecteur d'écran : un petit pas.
    bouton.addEventListener(
      'click',
      (e) => {
        if (e.detail === 0) {
          for (let i = 0; i < 12; i++) avancer(new Set([TOUCHES[code]]), 1 / 60);
          corps.vx = 0;
          corps.vz = 0;
        }
      },
      options,
    );
  }
  examiner.addEventListener('click', () => ouvrir(viser()), options);
  // Boutons d'action : courir (bascule), sauter, changer de vue.
  for (const bouton of conteneur.querySelectorAll('[data-action]')) {
    const action = bouton.dataset.action;
    bouton.addEventListener(
      'click',
      () => {
        actif();
        if (action === 'sauter') sautDemande = true;
        else if (action === 'vue') basculerVue();
        else if (action === 'courir') {
          courseTactile = !courseTactile;
          bouton.setAttribute('aria-pressed', String(courseTactile));
        }
      },
      options,
    );
    bouton.addEventListener('contextmenu', (e) => e.preventDefault(), options);
  }
  conteneur.querySelector('[data-action="vue"]')?.setAttribute('aria-pressed', String(modeVue === 'premiere'));

  // Réglage de qualité : automatique (prudent, abaissé si les images ralentissent) ou imposé.
  const choixQualite = conteneur.querySelector('[data-qualite]');
  function afficherQualite(niveau) {
    if (!choixQualite) return;
    choixQualite.value = rendu.auto() ? 'auto' : niveau;
    choixQualite.querySelector('option[value="auto"]').textContent = `Automatique (${QUALITES[niveau].nom.toLowerCase()})`;
  }
  choixQualite?.addEventListener('change', () => rendu.regler(choixQualite.value), options);

  function revenirAuDepart() {
    if (plan) finirPlan();
    installer(lieu);
    placerCamera();
    actif();
    canvas.focus({ preventScroll: true });
  }

  let voulu = 0;
  /** Raccourci du menu des salles et des liens #/3d/<id> : on arrive au départ de la salle. */
  async function allerA(id) {
    const ou = indiceDe(id);
    const demande = ++voulu;
    if (ou !== HALL && !monde.salle(ou)) {
      etat.textContent = 'Chargement de la salle…';
      await monde.charger(ou);
    }
    if (demande !== voulu || arret.signal.aborted) return;
    relacher();
    if (plan) finirPlan();
    installer(ou);
    placerCamera();
    decrire();
    actif();
    canvas.focus({ preventScroll: true });
  }

  /** Points à viser sur une œuvre : son centre, puis celui de ses plus grands éléments. */
  function pointsVises(objet) {
    const boite = (o) => new THREE.Box3().setFromObject(o);
    const parties = [];
    objet.traverse((o) => {
      if (o.isMesh) parties.push(boite(o));
    });
    const taille = (b) => b.getSize(new THREE.Vector3()).length();
    parties.sort((p, q) => taille(q) - taille(p));
    return [boite(objet), ...parties.slice(0, 6)].map((b) => b.getCenter(new THREE.Vector3()));
  }

  let prochaine = 0;
  /** Cherche un point de vue libre depuis lequel le centre de l'écran vise l'œuvre suivante. */
  function allerVersOeuvre() {
    if (lieu === HALL || !monde.salle(lieu)) {
      etat.textContent = 'Entrez d’abord dans une salle, ou ouvrez la liste des salles avec M.';
      return null;
    }
    const salle = monde.salle(lieu);
    const avant = { x: corps.x, z: corps.z, y: corps.y, lacet, tangage };
    const origine = departDe(lieu);
    for (let essai = 0; essai < salle.oeuvres.length; essai++) {
      const { objet, oeuvre } = salle.oeuvres[prochaine++ % salle.oeuvres.length];
      for (const c of pointsVises(objet)) {
        const face = Math.atan2(origine.x - c.x, origine.z - c.z);
        for (const distance of [2.2, 1.7, 2.8, 3.5]) {
          for (let i = 0; i < 12; i++) {
            const angle = face + (i % 2 ? 1 : -1) * Math.ceil(i / 2) * (Math.PI / 12);
            const px = c.x + Math.sin(angle) * distance;
            const pz = c.z + Math.cos(angle) * distance;
            if (!dansSalle(versLocal(PLACES[lieu], [px, pz]), 0.3)) continue;
            const [lx, lz] = deplacer([px, pz], [0, 0], obstaclesA(monde.obstacles(), 0));
            if (Math.hypot(lx - px, lz - pz) > 0.01) continue;
            lacet = angle;
            poserCorps(px, pz, 0);
            tangage = Math.atan2(c.y - corps.y - HAUTEUR_YEUX, distance);
            placerCamera(0, true);
            monde.suivre([corps.x, corps.z], 0);
            if (viser() !== oeuvre) continue;
            placerCamera();
            actif();
            canvas.focus({ preventScroll: true });
            return oeuvre;
          }
        }
      }
    }
    ({ lacet, tangage } = avant);
    poserCorps(avant.x, avant.z, avant.y);
    placerCamera();
    etat.textContent = 'Je n’ai pas trouvé de point de vue dégagé. Utilisez la visite cinématique pour lire les œuvres.';
    return null;
  }

  /** Signale à Hubert un visiteur bloqué contre un obstacle, ou immobile. */
  function observer(actions, dt, avantX, avantZ, instant) {
    const marche = actions.has('avant') !== actions.has('arriere') || actions.has('gauche') !== actions.has('droite');
    const bloque = marche && Math.hypot(corps.x - avantX, corps.z - avantZ) < REGLAGES.marche * dt * 0.2;
    blocage = bloque ? blocage + dt : Math.min(0, blocage + dt);
    if (blocage > 1.2) {
      blocage = -8;
      surEvenement('coince');
    }
    if (actions.size) actif();
    else if (!immobileSignale && instant - activite > delaiImmobile()) {
      immobileSignale = true;
      surEvenement('immobile');
    }
  }

  function redimensionner() {
    const l = conteneur.clientWidth || 1;
    const h = conteneur.clientHeight || 1;
    renderer.setSize(l, h);
    camera.aspect = l / h;
    // En portrait, on élargit le champ vertical pour garder la salle visible.
    fovBase = l < h ? 85 : 70;
    camera.fov = fovBase;
    camera.updateProjectionMatrix();
    if (plan) cadrerPlan(true);
  }
  const observateur = new ResizeObserver(redimensionner);
  observateur.observe(conteneur);
  redimensionner();

  rendu.preparer(scene, camera, (niveau) => {
    monde.reglerOmbres(QUALITES[niveau]);
    afficherQualite(niveau);
  });
  // Ambiance jour ou nuit (ambiance.js) et éveil de la statue (eveil.js) : par le hall, après le chargement.
  const ambiance = creerAmbiance(rendu);
  ambiance.surChangement((n) => monde.definirNuit(n));
  let eveil = null;
  // L'éveil se joue à chaque chargement de la page : mémorisé dans la session, un rechargement
  // pendant ou après le chargement le faisait disparaître avant qu'on l'ait vu.
  const stockage = eveilsVus;
  // Le temps de la séquence ne part que salles chargées, écran retiré, puis après un court répit.
  let departEveil = Infinity;
  const REPIT = 1200; // ms
  const urlPersonnage = `${base}modeles/visiteur.glb`;
  let eveilPrevu = Boolean(personnage)
    && doitEveiller({ depart: idDepart, memoire, statue: estStatue(urlPersonnage), recherche: location.search, stockage });
  ambiance.definirAmbiance(eveilPrevu ? 0 : 1);
  /** Créé quand le chargement est fini : la séquence ne commence qu'une fois la visite visible. */
  function demarrerEveil() {
    if (!eveilPrevu) return;
    eveilPrevu = false;
    marquerVu(stockage);
    eveil = creerEveil({
      scene, camera, personnage, conteneur, ambiance, reduit: mouvementReduit(),
      arrivee: { x: corps.x, y: corps.y, z: corps.z, orientation: lacet + Math.PI },
      poseJeu: () => {
        placerCamera(0);
        personnage.racine.visible = true;
        return { position: camera.position.clone(), quaternion: camera.quaternion.clone() };
      },
      surFin: () => {
        eveil = null;
        placerCamera(0);
        actif();
        canvas.focus({ preventScroll: true });
      },
    });
  }

  // Préchauffage : une image avec tout le musée affiché compile les shaders et envoie les
  // géométries au GPU, cachée par l'écran de chargement (sans compileAsync, voir rendu.js).
  let attentes = [];
  const chauffer = () => new Promise((ok) => {
    if (chargement === 'charge') attentes.push(ok);
    else ok();
  });
  function rendreTout(secondes) {
    const restaurer = monde.toutMontrer(personnage?.racine, mascotte.racine);
    try {
      rendu.rendre(0, secondes); // dt = 0 : la surveillance de qualité ignore ces images
    } finally {
      restaurer();
    }
  }
  function charger(instant) {
    monde.suivre([corps.x, corps.z], 1);
    placerCamera();
    guiderHubert(0);
    mascotte.racine.visible = false; // caché derrière l'écran de chargement (rendreTout le montre pour compiler)
    const servies = attentes;
    attentes = [];
    if (servies.length) {
      rendreTout(instant / 1000);
      // La suite attend que le GPU ait terminé cette image (WebGPU seulement).
      const fait = renderer.backend?.device?.queue.onSubmittedWorkDone() ?? Promise.resolve();
      fait.catch(() => {}).then(() => servies.forEach((ok) => ok()));
    }
    if (!ecran.actualiser().fini) return;
    chargement = 'fondu';
    attentes.forEach((ok) => ok());
    attentes = [];
    demarrerEveil();
    eveil?.animer(0);
    rendreTout(instant / 1000); // compile aussi le socle et les éclats de l'éveil
    actif();
    ecran.fermer().then((avaitLeFocus) => {
      chargement = null;
      actif();
      if (avaitLeFocus) canvas.focus({ preventScroll: true });
    });
  }

  let dernier = performance.now();
  let affichee = null;
  let hubertAffiche = false;
  examiner.disabled = true;
  let mise = 3;
  renderer.setAnimationLoop((instant) => {
    const dt = Math.min(0.1, Math.max(0, (instant - dernier) / 1000));
    dernier = instant;
    if (chargement === 'charge') {
      charger(instant);
      return;
    }
    if (eveil) {
      // Séquence d'ouverture : la statue et la caméra sont pilotées par eveil.js. Elle reste immobile
      // tant que le chargement continue (même après « Entrer maintenant » : les à-coups la mangeaient).
      const { pretes, echecs, total } = ecran.etat;
      if (departEveil === Infinity && !chargement && pretes + echecs >= total) departEveil = instant + REPIT;
      eveil.animer(instant < departEveil ? 0 : dt);
      // Hubert arrive en volant vers la fin de l'éveil, jusqu'à sa place de suivi (pas de saut ensuite).
      // eveil peut s'être terminé pendant animer() (surFin le remet à null) : Hubert est alors arrivé.
      const u = eveil ? (eveil.temps() - ARRIVEE.debut) / ARRIVEE.duree : 1;
      mascotte.racine.visible = !mouvementReduit() && u >= 0 && !chargement;
      if (mascotte.racine.visible) {
        const fin = cibleSuivi(corps, lacet, enVueTierce() ? 'tierce' : 'premiere');
        mascotte.voler(dt, vol(fin, lacet, u), camera.position);
      }
      rendu.cinema(true, 0.7);
      const ombre = scene.getObjectByName('ombre_visiteur');
      if (ombre) ombre.visible = false;
      monde.suivre([corps.x, corps.z], dt);
      rendu.mise.distance.value = personnage.racine.position.distanceTo(camera.position);
      rendu.rendre(dt, instant / 1000);
      return;
    }
    evenements = { saute: false, atterri: false };
    if (estSuspendue()) {
      actif();
      avancer(new Set(), dt); // le visiteur s'arrête en douceur
    } else {
      const actions = new Set([...actives].map((c) => TOUCHES[c]));
      // Reprendre la marche pendant le retour du plan rend la main aussitôt.
      if (plan?.sens === 'retour' && actions.size) finirPlan();
      const [avantX, avantZ] = [corps.x, corps.z];
      avancer(actions, dt);
      observer(actions, dt, avantX, avantZ, performance.now());
    }
    personnage?.animer(corps, evenements, dt, REGLAGES);
    for (const f of parImage) f(dt);
    if (ombrePersonnage) {
      // Ombre de contact sous les pieds, plus pâle et plus large pendant un saut.
      const hauteur = Math.max(0, corps.y - corps.niveau);
      ombrePersonnage.position.set(corps.x, corps.niveau + 0.012, corps.z);
      ombrePersonnage.scale.setScalar(1 + hauteur * 0.4);
      ombrePersonnage.material.opacity = 0.55 * Math.max(0, 1 - hauteur / 1.5);
      ombrePersonnage.visible = personnage.racine.visible && !plan;
    }
    if (plan) {
      if (personnage) personnage.racine.visible = false;
      animerPlan(dt);
    }
    // Fondu de l'écran de chargement : Hubert apparaît une fois la visite visible.
    const hubertCache = !mascotte.racine.visible;
    mascotte.racine.visible = !chargement;
    if (plan) guiderHubert(hubertCache ? 0 : dt);
    rendu.cinema(Boolean(plan), 0.9); // examen (E) : flou de profondeur et grain de pellicule
    if (plan) {
      monde.suivre([camera.position.x, camera.position.z], dt);
      const d = Math.hypot(...plan.courante.position.map((p, i) => p - plan.courante.cible[i]));
      rendu.mise.distance.value = d;
      rendu.mise.longueur.value = Math.max(4, d * 2);
      rendu.rendre(dt, instant / 1000);
      return;
    }
    placerCamera(dt);
    guiderHubert(hubertCache ? 0 : dt);
    // Course : champ un peu plus large, comme une caméra qui recule (sauf mouvement réduit).
    const course = !mouvementReduit() && Math.hypot(corps.vx, corps.vz) > REGLAGES.marche * 1.3;
    const fov = fovBase + (course ? 5 : 0);
    if (Math.abs(camera.fov - fov) > 0.01) {
      camera.fov += (fov - camera.fov) * Math.min(1, dt * 4);
      camera.updateProjectionMatrix();
    }
    const ici = monde.suivre([corps.x, corps.z], dt);
    if (ici !== lieu) {
      lieu = ici;
      decrire();
      surLieu(idDe(lieu));
    }
    const vue = viser();
    const hibouVise = viserHubert();
    if (vue !== affichee || hibouVise !== hubertAffiche) {
      affichee = vue;
      hubertAffiche = hibouVise;
      viseur.classList.toggle('actif', Boolean(vue) || hibouVise);
      invite.textContent = hibouVise
        ? 'Clic : parler à Hubert (ou touche H)'
        : vue ? `E : examiner « ${vue.titre} »` : '';
      examiner.disabled = !vue;
    }
    // Mise au point : sur le personnage en vue tierce, sur ce qui est visé en vue subjective.
    let voulue = enVueTierce() ? camera.position.distanceTo(pivot) : 4;
    if (!enVueTierce()) {
      const touche = rayon.intersectObjects(monde.cibles(), false)[0];
      if (touche) voulue = touche.distance;
    }
    mise += (voulue - mise) * Math.min(1, dt * 5);
    rendu.mise.distance.value = mise;
    rendu.mise.longueur.value = Math.max(8, mise * 3);
    rendu.rendre(dt, instant / 1000);
  });

  placerCamera();
  monde.suivre([corps.x, corps.z], 1);
  decrire();
  canvas.focus({ preventScroll: true });

  // Les salles arrivent une à une, chacune rendue une fois avant d'être comptée. Si le visiteur
  // entre avant la fin (délai ou bouton), les suivantes continuent d'arriver pendant la visite.
  (async () => {
    await chauffer();
    ecran.etat.hall = true;
    for (let i = 0; i < SALLES_PLACEES.length && !arret.signal.aborted; i++) {
      try {
        await monde.charger(i);
        if (lieu === i) decrire();
        await chauffer();
        ecran.etat.pretes++;
      } catch (erreur) {
        ecran.etat.echecs++;
        console.error(erreur);
      }
    }
  })();

  // État consultable pour le diagnostic.
  conteneur.visite = {
    etat: () => ({
      x: corps.x, y: corps.y, z: corps.z, lacet, tangage, vue: modeVue, auSol: corps.auSol,
      vitesse: Math.hypot(corps.vx, corps.vz),
      lieu: idDe(lieu),
      remplacement: lieu === HALL ? false : Boolean(monde.salle(lieu)?.remplacement),
      vise: viser()?.id ?? null,
      plan: plan?.sens ?? null,
      camera: poseCamera(),
      hubert: { position: mascotte.racine.position.toArray(), visible: mascotte.racine.visible, vise: viserHubert() },
    }),
    infos: () => ({
      ...monde.diagnostic(),
      salles: SALLES_PLACEES.map((s) => s.id),
      oeuvres: lieu === HALL ? [] : monde.salle(lieu).oeuvres.map((o) => o.oeuvre.id),
      obstacles: monde.obstacles(),
      moteur: rendu.webgpu ? 'WebGPU' : 'WebGL 2',
      qualite: rendu.niveau(),
      personnage: Boolean(personnage),
      sols: monde.sols().nombre,
      appels: renderer.info.render.drawCalls ?? renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
    }),
    placer: (nx, nz, nl, nt = 0) => {
      lacet = nl;
      tangage = nt;
      poserCorps(nx, nz, corps.y);
      placerCamera();
    },
    /** Diagnostic : simule des touches pendant `ms` millisecondes. */
    appuyer: (codes, ms = 500) => {
      for (const c of codes) actives.add(c);
      return new Promise((ok) => setTimeout(() => {
        for (const c of codes) actives.delete(c);
        ok();
      }, ms));
    },
    sauter: () => {
      sautDemande = true;
    },
    vue: basculerVue,
    /** Diagnostic : examine une œuvre de la salle courante, ou clique sur Hubert. */
    examinerOeuvre: (i = 0) => ouvrir(lieu === HALL ? null : monde.salle(lieu)?.oeuvres[i]?.oeuvre),
    cliquerHubert: () => surHubert(),
    /** Diagnostic : rectangles à l'écran d'Hubert, de l'œuvre `i` de la salle courante et de son cartel. */
    mesureHubert: (i = 0) => {
      if (lieu === HALL) return null;
      const salle = monde.salle(lieu);
      const oeuvre = salle?.oeuvres[i]?.oeuvre;
      const b = oeuvre && boitesDe(lieu, oeuvre);
      if (!b) return null;
      const centreDe = (x) => x?.getCenter(new THREE.Vector3()).toArray() ?? null;
      return {
        id: oeuvre.id,
        hubert: rectHubert(),
        oeuvre: rectEcran(b.oeuvre),
        cartel: rectEcran(b.cartel),
        centreOeuvre: centreDe(b.oeuvre),
        centreCartel: centreDe(b.cartel),
        depart: salle.depart.position,
      };
    },
    /** Diagnostic : avance la rotation lente de l'examen à l'instant `t` (secondes). */
    reglerPlan: (t) => {
      if (plan) plan.temps = t;
    },
    /** Ambiance : 0 = jour, 1 = nuit (ambiance.js). */
    definirAmbiance: ambiance.definirAmbiance,
    nuit: ambiance.nuit,
    eveil: () => eveil?.temps() ?? null,
    passerEveil: () => {
      if (eveil) return eveil.passer();
      if (eveilPrevu) ambiance.definirAmbiance(1);
      eveilPrevu = false;
    },
    /** `charge`, `fondu` ou null une fois la visite visible. */
    chargement: () => chargement,
    figerEveil: (oui, vue) => eveil?.figer(oui, vue),
    piedsEveil: () => eveil?.pieds() ?? null,
  };

  return {
    /** Visite à plusieurs : la scène, la position du visiteur et un rappel à chaque image. */
    scene,
    pose: () => ({ x: corps.x, y: corps.y, z: corps.z, auSol: corps.auSol }),
    chaqueImage(f) {
      parImage.add(f);
      return () => parImage.delete(f);
    },
    quitterPlan,
    positionHubert,
    /** Pendant un examen : rectangle à l'écran du cartel de l'œuvre, ou null. */
    cartelEcran() {
      if (!plan) return null;
      const i = indiceDe(salleDe(plan.oeuvre)?.id);
      const b = i === HALL ? null : boitesDe(i, plan.oeuvre);
      return b ? rectEcran(b.cartel) : null;
    },
    revenirAuDepart,
    allerVersOeuvre,
    allerA,
    arreter() {
      eveil?.passer();
      ecran.retirer();
      memoire = { id: idDe(lieu), pose: { x: corps.x, z: corps.z, y: corps.y, lacet, tangage } };
      arret.abort();
      observateur.disconnect();
      renderer.setAnimationLoop(null);
      if (document.pointerLockElement) document.exitPointerLock();
      liberer();
      canvas.remove();
      delete conteneur.visite;
    },
  };
}
