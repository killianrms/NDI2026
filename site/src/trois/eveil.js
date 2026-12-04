// Éveil de la statue : séquence d'ouverture de la visite (environ 17 s).
// De jour, la statue est sur son socle dans la nef ; la nuit tombe ; elle tremble de plus en plus,
// bouge la tête, les doigts, les épaules, baisse le bras, lève la jambe, perd de la poussière et des
// éclats de pierre, se libère, descend de son socle, et le visiteur prend la main.
// Caméra cinématique et bandes noires ; Échap ou « Passer » abrège ; mouvement réduit : simple fondu.
// Jouée une fois par chargement de page, en arrivant par le hall.
import * as THREE from 'three';

export const DUREE = 17.5; // s
export const HAUTEUR_SOCLE = 0.7; // m
const RECUL_SOCLE = 1.3; // distance entre le socle et le point de départ du visiteur
const CLE = 'musee.eveil';

const lisse = (a, b, t) => {
  const x = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return x * x * (3 - 2 * x);
};
const impulsion = (a, b, t) => (t <= a || t >= b ? 0 : Math.sin((Math.PI * (t - a)) / (b - a)));

/**
 * Faut-il jouer l'éveil ? Seulement pour la statue, en arrivant par le hall, sans position mémorisée,
 * et une fois par chargement de page. `?eveil=1` force la séquence, `?eveil=0` la retire.
 */
export function doitEveiller({ depart, memoire = null, statue = true, recherche = '', stockage = null }) {
  const force = new URLSearchParams(recherche).get('eveil');
  if (!statue || force === '0') return false;
  if (force === '1') return true;
  if (depart !== 'hall' || memoire) return false;
  try {
    return stockage?.getItem(CLE) !== 'vu';
  } catch {
    return true;
  }
}

export function marquerVu(stockage) {
  try {
    stockage?.setItem(CLE, 'vu');
  } catch {
    /* stockage indisponible */
  }
}

/** Valeurs de la séquence à l'instant t (secondes) : toutes entre 0 et 1. Fonction pure, testée. */
export function phases(t) {
  let tremble = 0;
  if (t > 6.5 && t < 12.6) tremble = ((t - 6.5) / 6.1) ** 1.6;
  else if (t >= 12.6) tremble = Math.max(0, 1 - (t - 12.6) / 0.9);
  return {
    nuit: lisse(2.5, 7, t),
    tremble,
    statue: 1 - lisse(10.8, 12.4, t), // pose sculptée figée, puis pose libre
    tete: impulsion(7.6, 9.4, t),
    doigts: impulsion(8.8, 10.4, t),
    epaules: impulsion(9.6, 11.2, t),
    jambe: impulsion(12, 12.9, t),
    descente: lisse(13.3, 15.6, t),
    socle: lisse(15.4, 17, t), // le socle s'enfonce dans le sol
    jeu: lisse(15.6, DUREE, t), // la caméra rejoint celle du jeu
    bandes: t < DUREE - 0.6,
  };
}

// Descente du socle (instants en secondes) : deux petits pas jusqu'au bord, regard vers le sol, genoux
// fléchis, petit saut, réception genoux fléchis, redressement, puis deux pas au sol.
const PAS_BORD = [[13.4, 13.8], [13.85, 14.25]]; // pied gauche puis droit
const BORD = 0.3; // avancée des pieds sur le dessus du socle (le rebord est à 0,55 m)
const ENVOL = [14.78, 15.23]; // 0,45 s de vol : chute de 0,7 m sous la gravité, élan de 0,65 m/s
const POSE = 0.9; // point de réception
const PAS_SOL = [[15.95, 16.35], [16.35, 16.75]]; // pied droit puis gauche
const ACCROUPI = 0.13; // abaissement du bassin avant le saut
const AMORTI = 0.16; // abaissement à la réception (toge au genou : flexion limitée)
const GRAVITE = 9.8;

/**
 * Trajectoire de la descente à l'instant t : avancée et hauteur (au-dessus du sol de la nef) du corps,
 * puis de chaque pied [gauche, droit] (hauteur de la plante), et attitudes (penche, bras, tête). Pure, testée.
 */
export function descente(t) {
  const pas = ([a, b], d0, d1, h) => ({ f: d0 + (d1 - d0) * lisse(a, b, t), lever: impulsion(a, b, t) * h });
  const [e0, e1] = ENVOL;
  const enVol = t > e0 && t < e1;
  let pieds;
  let f;
  let y;
  if (t <= e0) {
    pieds = PAS_BORD.map((p) => pas(p, 0, BORD, 0.09));
    f = (pieds[0].f + pieds[1].f) / 2;
    const c = ACCROUPI * (lisse(14.25, 14.6, t) - lisse(14.62, e0, t));
    y = HAUTEUR_SOCLE - c;
    pieds = pieds.map((p) => ({ f: p.f, y: HAUTEUR_SOCLE + p.lever }));
  } else if (enVol) {
    const tau = t - e0;
    const T = e1 - e0;
    const v0 = (-HAUTEUR_SOCLE + 0.5 * GRAVITE * T * T) / T;
    f = BORD + ((POSE - BORD) * tau) / T;
    y = HAUTEUR_SOCLE + v0 * tau - 0.5 * GRAVITE * tau * tau;
    const replie = 0.15 * Math.sin((Math.PI * tau) / T); // genoux repliés en vol
    pieds = [0, 1].map(() => ({ f, y: y + replie }));
  } else {
    pieds = PAS_SOL.map((p) => pas(p, POSE, RECUL_SOCLE, 0.07)).reverse(); // [gauche, droit]
    f = (pieds[0].f + pieds[1].f) / 2;
    const x = Math.min(1, (t - e1) / 0.22);
    const c = AMORTI * (Math.sin((Math.PI / 2) * x) - lisse(15.42, 15.95, t)) + 0.025 * (impulsion(...PAS_SOL[0], t) + impulsion(...PAS_SOL[1], t));
    y = 0 - c; // et non -c : -0 à la fin
    pieds = pieds.map((p) => ({ f: p.f, y: p.lever }));
  }
  return {
    f,
    y,
    pieds,
    enVol,
    impact: t >= e1,
    penche: 0.28 * (lisse(14.15, 14.6, t) - lisse(14.7, 14.95, t)) + 0.3 * (lisse(15.1, 15.3, t) - lisse(15.4, 16, t)),
    bras: 0.55 * (lisse(14.3, 14.7, t) - lisse(15.5, 16.2, t)),
    ecart: 0.35 * (lisse(14.5, 14.8, t) - lisse(15.3, 15.9, t)),
    tete: 0.38 * (lisse(13.95, 14.35, t) - lisse(14.85, 15.2, t)) + 0.18 * (lisse(15.2, 15.4, t) - lisse(15.6, 16.1, t)),
    ik: 1 - lisse(16.8, 17.3, t),
  };
}

// Clés de caméra : instant, angle autour de la statue (0 = de face, en degrés), distance, hauteur et
// point visé au-dessus des pieds de la statue.
const CLES = [
  [0, 30, 6.8, 1.9, 1.35],
  [6, 18, 4.6, 1.75, 1.55],
  [8.2, 8, 2.1, 1.65, 1.6],
  [12.2, -14, 2.3, 1.45, 1.45],
  [15.6, -80, 3.8, 1.5, 1.1],
  [DUREE, -80, 3.8, 1.5, 1.1],
];

function cle(t) {
  let i = 0;
  while (i < CLES.length - 2 && t > CLES[i + 1][0]) i++;
  const [a, b] = [CLES[i], CLES[i + 1]];
  const k = lisse(a[0], b[0], t);
  return a.slice(1).map((v, j) => v + (b[j + 1] - v) * k);
}

/** Tourne un os autour d'un axe du monde (indépendant des axes propres au squelette). */
const qa = new THREE.Quaternion();
const qb = new THREE.Quaternion();
const qc = new THREE.Quaternion();
function tournerMonde(os, axe, angle) {
  if (!os || !angle) return;
  os.getWorldQuaternion(qa);
  os.parent.getWorldQuaternion(qb);
  qc.setFromAxisAngle(axe, angle);
  os.quaternion.copy(qb.invert().multiply(qc.multiply(qa)));
  os.updateMatrixWorld(true);
}

/**
 * Le moteur d'animation ne réécrit pas un os dont la valeur n'a pas changé : sans retour à la pose
 * animée, les rotations ajoutées s'accumulent d'image en image (la statue tournait et se tordait).
 * `rendre` avant l'animation, `retenir` après, puis ajouter les rotations.
 */
export function memoireOs(liste) {
  const retenus = new Map();
  return {
    rendre() {
      for (const [o, q] of retenus) o.quaternion.copy(q);
      retenus.clear();
    },
    retenir() {
      for (const o of liste) if (o) retenus.set(o, o.quaternion.clone());
    },
  };
}

/** Petits éclats (pierre) ou grains (poussière) en instances, avec gravité et rebond. */
function creerParticules(scene, nombre, materiau, { taille, gravite, rebond, vie }) {
  const maille = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), materiau, nombre);
  maille.frustumCulled = false;
  maille.castShadow = false;
  maille.name = 'eveil_particules';
  const p = Array.from({ length: nombre }, () => ({ vie: 0, pos: new THREE.Vector3(), vit: new THREE.Vector3(), r: 0, rot: 0 }));
  const m = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Vector3();
  const axe = new THREE.Vector3(1, 0.4, 0.2).normalize();
  let suivante = 0;
  for (let i = 0; i < nombre; i++) maille.setMatrixAt(i, m.makeScale(0, 0, 0));
  scene.add(maille);
  return {
    emettre(point, elan = 0.6) {
      const a = p[suivante++ % nombre];
      a.vie = vie * (0.6 + Math.random() * 0.6);
      a.pos.copy(point);
      a.vit.set((Math.random() - 0.5) * elan, Math.random() * elan * 0.6, (Math.random() - 0.5) * elan);
      a.r = taille[0] + Math.random() * (taille[1] - taille[0]);
      a.rot = Math.random() * 6;
    },
    animer(dt, solA) {
      for (let i = 0; i < nombre; i++) {
        const a = p[i];
        if (a.vie <= 0) continue;
        a.vie -= dt;
        a.vit.y -= gravite * dt;
        a.pos.addScaledVector(a.vit, dt);
        const sol = solA(a.pos);
        if (a.pos.y < sol + a.r) {
          a.pos.y = sol + a.r;
          a.vit.y = Math.abs(a.vit.y) * rebond;
          a.vit.x *= 0.5;
          a.vit.z *= 0.5;
        } else a.rot += dt * 4;
        const s = a.vie > 0 ? a.r * Math.min(1, a.vie * 2) : 0;
        maille.setMatrixAt(i, m.compose(a.pos, q.setFromAxisAngle(axe, a.rot), e.set(s, s * 0.8, s)));
      }
      maille.instanceMatrix.needsUpdate = true;
    },
    liberer() {
      scene.remove(maille);
      maille.geometry.dispose();
      maille.dispose?.();
    },
  };
}

/**
 * @param {object} o
 * @param {THREE.Scene} o.scene
 * @param {THREE.PerspectiveCamera} o.camera
 * @param {object} o.personnage objet renvoyé par chargerPersonnage (statue)
 * @param {HTMLElement} o.conteneur
 * @param {{ x: number, y: number, z: number, orientation: number }} o.arrivee point où la statue rend la main
 * @param {{ definirAmbiance: (nuit: number) => void }} o.ambiance
 * @param {() => { position: THREE.Vector3, quaternion: THREE.Quaternion }} o.poseJeu pose de la caméra du jeu
 * @param {boolean} [o.reduit] mouvement réduit : simple fondu au noir
 * @param {() => void} [o.surFin]
 */
export function creerEveil({ scene, camera, personnage, conteneur, arrivee, ambiance, poseJeu, reduit = false, surFin = () => {} }) {
  const o = arrivee.orientation;
  const avant = new THREE.Vector3(Math.sin(o), 0, Math.cos(o));
  const droite = new THREE.Vector3(-Math.cos(o), 0, Math.sin(o));
  const haut = new THREE.Vector3(0, 1, 0);
  const base = arrivee.y;
  const centre = new THREE.Vector3(arrivee.x, base, arrivee.z).addScaledVector(avant, -RECUL_SOCLE);

  // Socle : dé de marbre gris, plinthe et corniche.
  const socle = new THREE.Group();
  socle.name = 'eveil_socle';
  const pierre = new THREE.MeshStandardMaterial({ color: 0xcfc8bb, roughness: 0.55 });
  for (const [l, h, y] of [[1.2, 0.12, 0.06], [0.95, HAUTEUR_SOCLE - 0.22, HAUTEUR_SOCLE / 2], [1.1, 0.1, HAUTEUR_SOCLE - 0.05]]) {
    const bloc = new THREE.Mesh(new THREE.BoxGeometry(l, h, l), pierre);
    bloc.position.y = y;
    bloc.castShadow = false; // ombres figées (rendu.js) : une ombre resterait après la disparition du socle
    bloc.receiveShadow = true;
    socle.add(bloc);
  }
  socle.position.copy(centre);
  socle.rotation.y = o;
  scene.add(socle);

  const eclats = creerParticules(scene, 90, new THREE.MeshStandardMaterial({ color: 0xe6e0d4, roughness: 0.6 }), {
    taille: [0.012, 0.03], gravite: 9.8, rebond: 0.3, vie: 4,
  });
  const poussiere = creerParticules(
    scene, 220,
    new THREE.MeshBasicMaterial({ color: 0xc9c1b2, transparent: true, opacity: 0.45, depthWrite: false }),
    { taille: [0.004, 0.011], gravite: 0.35, rebond: 0, vie: 3.5 },
  );
  const solA = (p) => {
    const dx = Math.abs(p.x - centre.x);
    const dz = Math.abs(p.z - centre.z);
    const enfonce = HAUTEUR_SOCLE * phases(t).socle;
    return dx < 0.55 && dz < 0.55 ? base + HAUTEUR_SOCLE - enfonce : base;
  };

  // Interface : bandes noires, bouton « Passer », fondu.
  const calque = document.createElement('div');
  calque.className = 'eveil';
  calque.innerHTML = `<div class="eveil-bande haut"></div><div class="eveil-bande bas"></div>
    <p class="eveil-titre" aria-hidden="true">Minuit au musée</p>
    <button type="button" class="eveil-passer">Passer <kbd>Échap</kbd></button>`;
  conteneur.append(calque);
  conteneur.classList.add('en-eveil');
  const etat = conteneur.querySelector('[data-etat]');
  if (etat) etat.textContent = 'Introduction : la nuit tombe et la statue du musée s’éveille. Échap pour passer.';
  requestAnimationFrame(() => calque.classList.add('ouvert'));

  const os = (n) => personnage.os(`Bip01 ${n}`);
  const OS = {
    tete: os('Head'), cou: os('Neck'), buste: os('Spine2'), bassin: os('Pelvis'),
    bras: [os('R UpperArm'), os('L UpperArm')], avantBras: [os('R Forearm'), os('L Forearm')],
    clavicules: [os('R Clavicle'), os('L Clavicle')], cuisse: os('L Thigh'), mollet: os('L Calf'),
    doigts: ['R', 'L'].flatMap((c) => [1, 2, 3, 4].flatMap((d) => [os(`${c} Finger${d}`), os(`${c} Finger${d}1`)])),
  };
  OS.jambes = ['L', 'R'].map((c) => ({ cuisse: os(`${c} Thigh`), mollet: os(`${c} Calf`), pied: os(`${c} Foot`) }));
  const os_jambes = OS.jambes.flatMap((j) => [j.cuisse, j.mollet, j.pied]);
  const points = [OS.tete, OS.buste, OS.bassin, ...OS.bras, ...OS.avantBras, OS.cuisse, OS.mollet].filter(Boolean);
  const tmp = new THREE.Vector3();
  const memoire = memoireOs([...Object.values(OS).flat().filter((x) => x?.isObject3D), ...os_jambes]);

  /** Pose sculptée (bras droit levé, comme l'Auguste de Prima Porta) et mouvements de l'éveil. */
  function poser(ph, temps) {
    const r = personnage.racine;
    r.updateMatrixWorld(true);
    const s = ph.statue;
    tournerMonde(OS.bras[0], droite, 1.75 * s);
    tournerMonde(OS.bras[0], avant, 0.25 * s);
    tournerMonde(OS.avantBras[0], droite, 0.3 * s);
    tournerMonde(OS.avantBras[1], droite, 1.1 * s);
    tournerMonde(OS.tete, haut, -0.25 * s + ph.tete * 0.45 * Math.sin(temps * 7));
    tournerMonde(OS.tete, droite, -0.08 * s + ph.tete * 0.12);
    tournerMonde(OS.buste, haut, 0.06 * s);
    for (const [i, c] of OS.clavicules.entries()) tournerMonde(c, avant, (i ? -1 : 1) * ph.epaules * 0.25 * Math.sin(temps * 5 + i));
    for (const d of OS.doigts) tournerMonde(d, droite, ph.doigts * (0.7 + 0.5 * Math.sin(temps * 9)));
    tournerMonde(OS.cuisse, droite, ph.jambe * 0.6);
    tournerMonde(OS.mollet, droite, -ph.jambe * 0.9);
    // Tremblement : petites secousses du tronc et de la tête.
    const k = ph.tremble * (reduit ? 0 : 1);
    if (k) {
      tournerMonde(OS.buste, avant, k * 0.05 * Math.sin(temps * 41));
      tournerMonde(OS.tete, droite, k * 0.06 * Math.sin(temps * 37 + 1));
    }
  }

  // Jambes : cinématique inverse à deux os (cuisse, mollet), genou vers l'avant, pied gardé à plat.
  // `ref` : position de chaque cheville dans la pose de repos, relative à la racine (mesurée une fois).
  let ref = null;
  const vH = new THREE.Vector3();
  const vK = new THREE.Vector3();
  const vA = new THREE.Vector3();
  const vD = new THREE.Vector3();
  const vP = new THREE.Vector3();
  const vC = new THREE.Vector3();
  const vU = new THREE.Vector3();
  const qP = new THREE.Quaternion();
  const qR = new THREE.Quaternion();
  function tournerQ(o2, de, vers) {
    qc.setFromUnitVectors(de.normalize(), vers.normalize());
    o2.getWorldQuaternion(qa);
    o2.parent.getWorldQuaternion(qb);
    o2.quaternion.copy(qb.invert().multiply(qc.multiply(qa)));
    o2.updateMatrixWorld(true);
  }
  function ik(j, cible, poids) {
    if (!j.cuisse || !j.mollet || !j.pied || poids <= 0) return;
    j.cuisse.getWorldPosition(vH);
    j.mollet.getWorldPosition(vK);
    j.pied.getWorldPosition(vA);
    j.pied.getWorldQuaternion(qP);
    vC.copy(vA).lerp(cible, poids);
    const l1 = vH.distanceTo(vK);
    const l2 = vK.distanceTo(vA);
    vD.subVectors(vC, vH);
    const D = THREE.MathUtils.clamp(vD.length(), Math.abs(l1 - l2) + 1e-3, (l1 + l2) * 0.999);
    vD.normalize();
    const a = (l1 * l1 - l2 * l2 + D * D) / (2 * D);
    const h = Math.sqrt(Math.max(0, l1 * l1 - a * a));
    vP.copy(avant).addScaledVector(vD, -avant.dot(vD)).normalize();
    const genou = vU.copy(vH).addScaledVector(vD, a).addScaledVector(vP, h);
    tournerQ(j.cuisse, vK.clone().sub(vH), genou.clone().sub(vH));
    j.mollet.getWorldPosition(vK);
    j.pied.getWorldPosition(vA);
    tournerQ(j.mollet, vA.clone().sub(vK), vC.copy(vH).addScaledVector(vD, D).sub(vK));
    j.pied.parent.getWorldQuaternion(qR);
    j.pied.quaternion.copy(qR.invert().multiply(qP));
    j.pied.updateMatrixWorld(true);
  }
  /** Cible de la cheville d'un pied : position au sol (avancée f, hauteur y de la plante) plus son décalage de repos. */
  const cibleCheville = (i, p, cible) =>
    cible.set(ref[i].x, 0, ref[i].z).applyAxisAngle(haut, o).add(centre).addScaledVector(avant, p.f).setY(base + p.y + ref[i].y);

  function descendre(d) {
    const r = personnage.racine;
    r.updateMatrixWorld(true);
    if (!ref) {
      ref = OS.jambes.map((j) => (j.pied ? r.worldToLocal(j.pied.getWorldPosition(new THREE.Vector3())) : new THREE.Vector3()));
    }
    tournerMonde(OS.buste, droite, -d.penche);
    tournerMonde(OS.tete, droite, -d.tete);
    for (const [i, b] of OS.bras.entries()) {
      tournerMonde(b, droite, d.bras);
      tournerMonde(b, avant, (i ? 1 : -1) * d.ecart);
    }
    const cible = new THREE.Vector3();
    for (const [i, j] of OS.jambes.entries()) ik(j, cibleCheville(i, d.pieds[i], cible), d.ik);
  }

  /** Diagnostic : hauteur de la plante de chaque pied au-dessus de son support (socle ou sol), en m. */
  function hauteurPieds() {
    if (!ref) return null;
    return OS.jambes.map((j, i) => {
      const p = j.pied.getWorldPosition(new THREE.Vector3());
      return Math.round((p.y - ref[i].y - solA(p)) * 1000) / 1000;
    });
  }

  // Reflet de lune sur le marbre : la statue reste lisible la nuit sans lumière supplémentaire (pas de
  // recompilation en cours de jeu). La texture sert aussi de carte émissive : veines et creux conservés.
  const marbres = [];
  personnage.racine.traverse((m) => {
    for (const mat of [m.material].flat()) {
      if (!mat?.map || !mat.emissive || marbres.includes(mat)) continue;
      mat.emissiveMap = mat.map;
      mat.needsUpdate = true;
      marbres.push(mat);
    }
  });
  const eclairerMarbre = (force) => {
    for (const mat of marbres) mat.emissive.setRGB(0.5, 0.66, 1).multiplyScalar(force);
  };
  eclairerMarbre(0);

  let t = 0;
  let fige = false;
  let fini = false;
  let reserve = { eclats: 0, poussiere: 0 };
  let eclatement = false;
  let impact = false;
  let vue = null; // diagnostic : vue fixe de profil ou de face
  const depart = new THREE.Vector3();
  const regard = new THREE.Vector3();
  const pose = new THREE.PerspectiveCamera(); // lookAt d'une caméra : regard selon -Z

  function placerStatue(ph) {
    const r = personnage.racine;
    const d = descente(t);
    r.position.copy(centre).addScaledVector(avant, d.f);
    r.position.y = base + d.y;
    personnage.orienter(o);
    r.rotation.y = o;
    if (ph.tremble && !reduit) {
      r.position.x += (Math.random() - 0.5) * 0.012 * ph.tremble;
      r.position.z += (Math.random() - 0.5) * 0.012 * ph.tremble;
    }
    r.visible = true;
  }

  function cameraEn(ph, dt) {
    const [angle, dist, h, vise] = vue ? [vue === 'profil' ? -90 : 0, 3.6, 0, 0] : cle(t);
    const a = o + THREE.MathUtils.degToRad(angle);
    const r = personnage.racine.position;
    depart.set(r.x + Math.sin(a) * dist, r.y + h, r.z + Math.cos(a) * dist);
    regard.set(r.x, r.y + vise, r.z);
    if (vue) {
      depart.copy(centre).addScaledVector(avant, 0.7).addScaledVector(droite, 0).setY(base + 1.1);
      depart.add(new THREE.Vector3(Math.sin(a) * 3.8, 0, Math.cos(a) * 3.8));
      regard.copy(centre).addScaledVector(avant, 0.7).setY(base + 0.95);
    }
    if (ph.tremble && !reduit) {
      const k = ph.tremble * 0.018;
      depart.x += (Math.random() - 0.5) * k;
      depart.y += (Math.random() - 0.5) * k;
    }
    pose.position.copy(depart);
    pose.lookAt(regard);
    if (ph.jeu > 0 && !vue) {
      const jeu = poseJeu();
      pose.position.lerp(jeu.position, ph.jeu);
      pose.quaternion.slerp(jeu.quaternion, ph.jeu);
    }
    camera.position.copy(pose.position);
    camera.quaternion.copy(pose.quaternion);
    void dt;
  }

  function finir() {
    if (fini) return;
    fini = true;
    ambiance.definirAmbiance(1);
    memoire.rendre(); // la statue reprend le jeu avec ses os d'origine
    eclairerMarbre(0.05); // un reste de lune pour la suivre des yeux dans les salles sombres
    socle.removeFromParent();
    for (const m of socle.children) m.geometry.dispose();
    pierre.dispose();
    eclats.liberer();
    poussiere.liberer();
    conteneur.classList.remove('en-eveil');
    calque.remove();
    window.removeEventListener('keydown', clavier, true);
    if (etat) etat.textContent = 'Vous êtes la statue. Z, Q, S, D ou les flèches pour marcher.';
    surFin();
  }
  function clavier(e) {
    if (e.key === 'Escape') {
      e.preventDefault();
      e.stopPropagation();
      finir();
    }
  }
  window.addEventListener('keydown', clavier, true);
  calque.querySelector('.eveil-passer').addEventListener('click', finir);

  if (reduit) {
    // Mouvement réduit : la statue est déjà descendue ; fondu depuis le noir, la nuit tombée.
    calque.classList.add('fondu');
    ambiance.definirAmbiance(1);
    setTimeout(finir, 1400);
  } else ambiance.definirAmbiance(0);

  return {
    actif: () => !fini,
    passer: finir,
    temps: () => t,
    /** Diagnostic (captures) : fige ou relance le temps de la séquence. */
    figer(oui, angle = null) {
      fige = Boolean(oui);
      vue = angle;
    },
    /** Diagnostic : hauteur des pieds au-dessus du socle ou du sol. */
    pieds: () => ({ t, pieds: hauteurPieds(), descente: descente(t) }),
    /** Une image : statue, particules, ambiance et caméra. */
    animer(dt) {
      if (fini) return;
      if (reduit) {
        t = DUREE;
        memoire.rendre();
        personnage.jouerSeul('repos', dt);
        personnage.racine.position.set(arrivee.x, base, arrivee.z);
        cameraEn(phases(DUREE), dt);
        return;
      }
      if (fige) dt = 0;
      t += dt;
      const ph = phases(t);
      ambiance.definirAmbiance(ph.nuit);
      eclairerMarbre(ph.nuit * (0.16 - 0.11 * ph.jeu));
      calque.classList.toggle('ouvert', ph.bandes);
      calque.classList.toggle('nuit', ph.nuit > 0.5 && t < 7.5);
      placerStatue(ph);
      memoire.rendre();
      // Pas de cycle de marche : la descente est pilotée pied par pied (descendre).
      personnage.jouerSeul('repos', dt, ph.statue > 0.98 ? 0 : 1);
      memoire.retenir();
      poser(ph, t);
      if (t >= PAS_BORD[0][0]) descendre(descente(t));
      if (!impact && t >= ENVOL[1]) {
        impact = true;
        for (let i = 0; i < 70; i++) {
          tmp.copy(personnage.racine.position).add(new THREE.Vector3((Math.random() - 0.5) * 0.7, 0.02, (Math.random() - 0.5) * 0.7));
          poussiere.emettre(tmp, 0.9);
        }
        for (let i = 0; i < 12; i++) {
          tmp.copy(personnage.racine.position).add(new THREE.Vector3((Math.random() - 0.5) * 0.4, 0.03, (Math.random() - 0.5) * 0.4));
          eclats.emettre(tmp, 1.2);
        }
      }

      // Poussière et éclats, de plus en plus nombreux ; gerbe au moment où elle se libère.
      reserve.eclats += dt * ph.tremble * 22;
      reserve.poussiere += dt * (ph.tremble * 70 + (ph.socle > 0 && ph.socle < 1 ? 60 : 0));
      if (!eclatement && t > 12.4) {
        eclatement = true;
        reserve.eclats += 35;
        reserve.poussiere += 80;
      }
      while (reserve.eclats >= 1 && points.length) {
        reserve.eclats--;
        points[Math.floor(Math.random() * points.length)].getWorldPosition(tmp);
        eclats.emettre(tmp.add(new THREE.Vector3((Math.random() - 0.5) * 0.2, (Math.random() - 0.5) * 0.15, (Math.random() - 0.5) * 0.2)), 0.9);
      }
      while (reserve.poussiere >= 1 && points.length) {
        reserve.poussiere--;
        if (ph.socle > 0) tmp.copy(centre).add(new THREE.Vector3((Math.random() - 0.5) * 1.3, 0.05, (Math.random() - 0.5) * 1.3));
        else points[Math.floor(Math.random() * points.length)].getWorldPosition(tmp);
        poussiere.emettre(tmp.add(new THREE.Vector3((Math.random() - 0.5) * 0.25, (Math.random() - 0.5) * 0.2, (Math.random() - 0.5) * 0.25)), 0.25);
      }
      eclats.animer(dt, solA);
      poussiere.animer(dt, solA);
      socle.position.y = base - HAUTEUR_SOCLE * ph.socle;
      cameraEn(ph, dt);
      if (t >= DUREE) finir();
    },
  };
}
