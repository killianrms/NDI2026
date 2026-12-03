// Personnage du visiteur (modèle CC0, voir README) : chargement, animations et orientation.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const TAILLE = 1.75; // m
const FONDU = 0.22; // s entre deux animations
const CLIPS = {
  repos: 'Idle',
  marche: 'Walking_A',
  course: 'Running_A',
  envol: 'Jump_Start',
  air: 'Jump_Idle',
  reception: 'Jump_Land',
};

/** Charge le personnage ; renvoie null si le fichier manque (la visite passe alors en première personne). */
export async function chargerPersonnage(url) {
  let gltf;
  try {
    gltf = await new GLTFLoader().loadAsync(url);
  } catch (erreur) {
    console.warn('Personnage indisponible : vue à la première personne seulement.', erreur);
    return null;
  }
  const modele = gltf.scene;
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
  for (const [cle, nom] of Object.entries(CLIPS)) {
    const clip = THREE.AnimationClip.findByName(gltf.animations, nom);
    if (!clip) continue;
    const action = mixer.clipAction(clip);
    if (cle === 'envol' || cle === 'reception') {
      action.setLoop(THREE.LoopOnce, 1);
      action.clampWhenFinished = true;
    }
    actions[cle] = action;
  }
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
      else if (vitesse < (marche + course) / 2) jouer('marche', THREE.MathUtils.clamp(vitesse / marche, 0.5, 1.4));
      else jouer('course', THREE.MathUtils.clamp(vitesse / course, 0.7, 1.3));
      mixer.update(dt);
    },
    orientation: () => orientation,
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
