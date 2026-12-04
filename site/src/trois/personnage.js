// Personnage du visiteur : par défaut la statue romaine en marbre (statue.glb, générée par
// musee/scripts/personnage_statue.py), sinon un des deux humains Microsoft Rocketbox (licence MIT, voir README).
// Chargement, animations et orientation.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const TAILLE = 1.75; // m
const FONDU = 0.22; // s entre deux animations
// Noms des animations dans les GLB, qui sont aussi les états joués.
export const CLIPS = ['repos', 'marche', 'course', 'envol', 'air', 'reception'];

/**
 * Personnage au choix dans l'adresse, à partir de l'URL du visiteur humain (`…/visiteur.glb`) :
 * statue par défaut, `?visiteur=1` pour la visiteuse, `?visiteur=2` pour le visiteur.
 */
export function urlTenue(url, recherche = globalThis.location?.search ?? '') {
  const choix = new URLSearchParams(recherche).get('visiteur');
  if (choix === '2') return url.replace(/\.glb$/, '-2.glb');
  if (choix === '1') return url;
  return url.replace(/visiteur\.glb$/, 'statue.glb');
}

/** Vrai quand le personnage chargé est la statue (séquence d'éveil possible). */
export const estStatue = (url, recherche) => /statue\.glb$/.test(urlTenue(url, recherche));

/** Charge le personnage ; renvoie null si le fichier manque (la visite passe alors en première personne). */
export async function chargerPersonnage(url) {
  let gltf;
  try {
    gltf = await new GLTFLoader().loadAsync(urlTenue(url));
  } catch (erreur) {
    console.warn('Personnage indisponible : vue à la première personne seulement.', erreur);
    return null;
  }
  const modele = gltf.scene;
  modele.updateMatrixWorld(true); // la boîte d'un maillage animé dépend de ses os
  const boite = new THREE.Box3().setFromObject(modele);
  const echelle = TAILLE / Math.max(0.1, boite.max.y - boite.min.y);
  modele.scale.setScalar(echelle);
  modele.position.y = -boite.min.y * echelle;
  modele.traverse((o) => {
    if (o.isMesh) {
      o.castShadow = true;
      o.receiveShadow = true;
      o.frustumCulled = false; // la boîte d'un maillage animé ne suit pas ses os
    }
  });
  const racine = new THREE.Group();
  racine.name = 'visiteur';
  racine.add(modele);

  const mixer = new THREE.AnimationMixer(modele);
  const actions = {};
  for (const cle of CLIPS) {
    const clip = THREE.AnimationClip.findByName(gltf.animations, cle);
    if (!clip) continue;
    const action = mixer.clipAction(clip);
    if (cle === 'envol' || cle === 'reception') {
      action.setLoop(THREE.LoopOnce, 1);
      action.clampWhenFinished = true;
    }
    actions[cle] = action;
  }
  // Vitesse au sol de chaque cycle (extras du GLB), pour que les pieds ne glissent pas.
  let allures = { vitesse_marche: 1.9, vitesse_course: 5.4 };
  modele.traverse((o) => {
    if (o.userData.vitesse_marche) allures = o.userData;
  });
  const vMarche = allures.vitesse_marche * echelle;
  const vCourse = allures.vitesse_course * echelle;

  let courante = null;
  function jouer(cle, vitesse = 1) {
    const action = actions[cle] ?? actions.repos;
    if (!action) return;
    action.timeScale = vitesse;
    if (courante === action) return;
    action.reset().setEffectiveWeight(1).fadeIn(FONDU).play();
    courante?.fadeOut(FONDU);
    courante = action;
  }
  jouer('repos');

  let orientation = 0;
  let reception = 0;
  let envol = 0;

  return {
    racine,
    /**
     * @param {{ x: number, y: number, z: number, vx: number, vz: number, vy: number, auSol: boolean }} corps
     * @param {{ saute: boolean, atterri: boolean }} evenements
     */
    animer(corps, evenements, dt, { marche, course }) {
      racine.position.set(corps.x, corps.y, corps.z);
      const vitesse = Math.hypot(corps.vx, corps.vz);
      if (vitesse > 0.15) {
        const voulue = Math.atan2(corps.vx, corps.vz);
        let ecart = voulue - orientation;
        ecart = Math.atan2(Math.sin(ecart), Math.cos(ecart));
        orientation += ecart * Math.min(1, dt * 10);
      }
      racine.rotation.y = orientation;

      if (evenements.saute) envol = 0.25;
      if (evenements.atterri) reception = corps.atterrissage > 6 ? 0.35 : 0.18;
      envol = Math.max(0, envol - dt);
      reception = Math.max(0, reception - dt);
      if (!corps.auSol) jouer(envol > 0 ? 'envol' : 'air');
      else if (reception > 0 && vitesse < 1) jouer('reception', 1.4);
      else if (vitesse < 0.25) jouer('repos');
      else if (vitesse < (marche + course) / 2) jouer('marche', THREE.MathUtils.clamp(vitesse / vMarche, 0.5, 1.45));
      else jouer('course', THREE.MathUtils.clamp(vitesse / vCourse, 0.7, 1.2));
      mixer.update(dt);
    },
    orientation: () => orientation,
    /** Os du squelette par son nom Blender (`Bip01 Head`) ; null s'il manque. */
    os: (nom) => modele.getObjectByName(nom.replace(/ /g, '_')) ?? modele.getObjectByName(nom),
    /** Joue une animation hors de la marche pilotée (séquence d'éveil) ; vitesse 0 : pose figée. */
    jouerSeul(cle, dt, vitesse = 1) {
      jouer(cle, vitesse);
      mixer.update(dt);
    },
    orienter(angle) {
      orientation = angle;
    },
    liberer() {
      mixer.stopAllAction();
      racine.traverse((o) => {
        o.geometry?.dispose();
        for (const m of [o.material].flat()) {
          if (!m) continue;
          for (const v of Object.values(m)) if (v?.isTexture) v.dispose();
          m.dispose();
        }
      });
    },
  };
}
