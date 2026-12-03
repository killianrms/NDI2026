// Visite à la première personne dans le musée continu.
import * as THREE from 'three';
import { trouverSalle } from '../salles/registre.js';
import { deplacer } from './collisions.js';
import { creerMonde } from './monde.js';
import { HALL, PLACES, versLocal } from './plan-monde.js';

const HAUTEUR_YEUX = 1.6;
const VITESSE = 2.6; // m/s
const ROTATION = 1.9; // rad/s
const PORTEE = 6; // distance maximale pour examiner une œuvre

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
};

const SALLES_PLACEES = PLACES.map((place) => trouverSalle(place.id));
const indiceDe = (id) => {
  const i = SALLES_PLACEES.findIndex((s) => s.id === id);
  return i < 0 ? HALL : i;
};
const idDe = (lieu) => (lieu === HALL ? HALL : SALLES_PLACEES[lieu].id);

// Dernière position, pour reprendre sa place après un détour (enquête, fiche accessible).
let memoire = null;

// Les touches tapées dans le panneau d'Hubert ou un champ ne déplacent pas le visiteur.
const horsVisite = (cible) => cible instanceof Element && cible.closest('.hubert, .salles-3d, input, select, textarea');

/**
 * @param {object} options
 * @param {string} options.depart identifiant d'une salle, ou `hall`
 * @param {(id: string) => void} [options.surLieu] appelé quand le visiteur change de salle en marchant
 */
export async function lancerVisite({
  conteneur, depart: idDepart, base, surOeuvre, estSuspendue, surLieu = () => {}, surEvenement = () => {},
  delaiImmobile = () => 25_000,
}) {
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  const monde = creerMonde({ renderer, salles: SALLES_PLACEES, base });
  const { scene } = monde;
  const liberer = () => {
    monde.liberer();
    renderer.dispose();
    renderer.forceContextLoss();
  };
  let lieu = indiceDe(idDepart);
  try {
    await monde.chargerHall();
    if (lieu !== HALL) await monde.charger(lieu);
  } catch (erreur) {
    liberer();
    throw erreur;
  }

  const camera = new THREE.PerspectiveCamera(70, 1, 0.05, 200);
  camera.rotation.order = 'YXZ';
  let x;
  let z;
  let lacet;
  let tangage;

  /** Point de départ d'une salle (chargée) ou du hall. */
  function departDe(ou) {
    if (ou === HALL) return monde.departHall();
    const { position: [px, pz], cible: [cx, cz] } = monde.salle(ou).depart;
    return { x: px, z: pz, lacet: Math.atan2(px - cx, pz - cz), tangage: -0.1 };
  }
  function installer(ou, pose = departDe(ou)) {
    lieu = ou;
    monde.situer(ou);
    ({ x, z, lacet, tangage } = pose);
  }
  installer(lieu, memoire?.id === idDe(lieu) ? memoire.pose : undefined);

  let activite = performance.now();
  let immobileSignale = false;
  let blocage = 0;
  const actif = () => {
    activite = performance.now();
    immobileSignale = false;
  };

  const canvas = renderer.domElement;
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
      `${nom} en 3D. Se déplacer avec Z, Q, S, D ou les flèches, E pour examiner une œuvre, M pour la liste des salles. La visite accessible propose le même contenu sans 3D.`,
    );
    const provisoire = lieu !== HALL && monde.salle(lieu)?.remplacement;
    etat.textContent = provisoire ? 'Salle provisoire : formes simples en attendant le modèle définitif.' : '';
  }

  const arret = new AbortController();
  const options = { signal: arret.signal };
  const actives = new Set();
  const rayon = new THREE.Raycaster();
  rayon.far = PORTEE;
  const centre = new THREE.Vector2(0, 0);

  function placerCamera() {
    camera.position.set(x, HAUTEUR_YEUX, z);
    camera.rotation.set(tangage, lacet, 0);
  }

  function viser(point = centre) {
    camera.updateMatrixWorld();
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

  const relacher = () => actives.clear();

  const salleDe = (oeuvre) =>
    SALLES_PLACEES.find((_, i) => monde.salle(i)?.oeuvres.some((o) => o.oeuvre === oeuvre));

  function ouvrir(oeuvre) {
    if (!oeuvre) return;
    relacher();
    if (document.pointerLockElement) document.exitPointerLock();
    surOeuvre(oeuvre, salleDe(oeuvre)?.id);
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
      if (estSuspendue() || e.ctrlKey || e.metaKey || e.altKey || horsVisite(e.target)) return;
      actif();
      if (e.code === 'KeyE') {
        e.preventDefault();
        if (!e.repeat) ouvrir(viser());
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
        if (e.button === 0) ouvrir(viser());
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
      const oeuvre = viser(
        new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1),
      );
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
    lacet += (actions.has('tournerGauche') - actions.has('tournerDroite')) * ROTATION * dt;
    const f = actions.has('avant') - actions.has('arriere');
    const s = actions.has('droite') - actions.has('gauche');
    if (!f && !s) return;
    const pas = (VITESSE * dt) / Math.hypot(f, s);
    const deplacement = [
      (-Math.sin(lacet) * f + Math.cos(lacet) * s) * pas,
      (-Math.cos(lacet) * f - Math.sin(lacet) * s) * pas,
    ];
    [x, z] = deplacer([x, z], deplacement, monde.obstacles());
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
        if (e.detail === 0) avancer(new Set([TOUCHES[code]]), 0.2);
      },
      options,
    );
  }
  examiner.addEventListener('click', () => ouvrir(viser()), options);

  function revenirAuDepart() {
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
    const avant = { x, z, lacet, tangage };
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
            const [sx, sz] = versLocal(PLACES[lieu], [px, pz]);
            if (Math.abs(sx) > 5.7 || Math.abs(sz) > 5.7) continue;
            const [lx, lz] = deplacer([px, pz], [0, 0], monde.obstacles());
            if (Math.hypot(lx - px, lz - pz) > 0.01) continue;
            x = px;
            z = pz;
            lacet = angle;
            tangage = Math.atan2(c.y - HAUTEUR_YEUX, distance);
            placerCamera();
            monde.suivre([x, z], 0);
            if (viser() !== oeuvre) continue;
            actif();
            canvas.focus({ preventScroll: true });
            return oeuvre;
          }
        }
      }
    }
    ({ x, z, lacet, tangage } = avant);
    placerCamera();
    etat.textContent = 'Je n’ai pas trouvé de point de vue dégagé. Utilisez la visite accessible pour lire les œuvres.';
    return null;
  }

  /** Signale à Hubert un visiteur bloqué contre un obstacle, ou immobile. */
  function observer(actions, dt, avantX, avantZ, instant) {
    const marche = actions.has('avant') !== actions.has('arriere') || actions.has('gauche') !== actions.has('droite');
    const bloque = marche && Math.hypot(x - avantX, z - avantZ) < VITESSE * dt * 0.2;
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
    camera.fov = l < h ? 85 : 70;
    camera.updateProjectionMatrix();
  }
  const observateur = new ResizeObserver(redimensionner);
  observateur.observe(conteneur);
  redimensionner();

  let dernier = performance.now();
  let affichee = null;
  examiner.disabled = true;
  renderer.setAnimationLoop((instant) => {
    const dt = Math.min(0.1, Math.max(0, (instant - dernier) / 1000));
    dernier = instant;
    if (estSuspendue()) actif();
    else {
      const actions = new Set([...actives].map((c) => TOUCHES[c]));
      const [avantX, avantZ] = [x, z];
      avancer(actions, dt);
      observer(actions, dt, avantX, avantZ, performance.now());
    }
    placerCamera();
    const ici = monde.suivre([x, z], dt);
    if (ici !== lieu) {
      lieu = ici;
      decrire();
      surLieu(idDe(lieu));
    }
    const vue = viser();
    if (vue !== affichee) {
      affichee = vue;
      viseur.classList.toggle('actif', Boolean(vue));
      invite.textContent = vue ? `E : examiner « ${vue.titre} »` : '';
      examiner.disabled = !vue;
    }
    renderer.render(scene, camera);
  });

  placerCamera();
  monde.suivre([x, z], 1);
  decrire();
  canvas.focus({ preventScroll: true });

  // Les autres salles arrivent une à une, la visite restant utilisable.
  (async () => {
    for (let i = 0; i < SALLES_PLACEES.length && !arret.signal.aborted; i++) {
      try {
        await monde.charger(i);
        if (lieu === i) decrire();
      } catch (erreur) {
        console.error(erreur);
      }
    }
  })();

  // État consultable pour le diagnostic.
  conteneur.visite = {
    etat: () => ({
      x, z, lacet, tangage,
      lieu: idDe(lieu),
      remplacement: lieu === HALL ? false : Boolean(monde.salle(lieu)?.remplacement),
      vise: viser()?.id ?? null,
    }),
    infos: () => ({
      ...monde.diagnostic(),
      salles: SALLES_PLACEES.map((s) => s.id),
      oeuvres: lieu === HALL ? [] : monde.salle(lieu).oeuvres.map((o) => o.oeuvre.id),
      obstacles: monde.obstacles(),
      shaders: renderer.info.programs.length,
      appels: renderer.info.render.calls,
      triangles: renderer.info.render.triangles,
    }),
    placer: (nx, nz, nl, nt = 0) => {
      x = nx;
      z = nz;
      lacet = nl;
      tangage = nt;
      placerCamera();
    },
  };

  return {
    revenirAuDepart,
    allerVersOeuvre,
    allerA,
    arreter() {
      memoire = { id: idDe(lieu), pose: { x, z, lacet, tangage } };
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
