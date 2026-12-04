// Couche 3D de la visite cinématique : même monde et même rendu que la visite libre,
// une caméra qui vole d'un point de vue au suivant puis tourne lentement autour de l'œuvre.
import * as THREE from 'three';
import { trouverSalle } from '../salles/registre.js';
import { cadrerOeuvre, tourner } from '../trois/cadrage.js';
import { creerMonde } from '../trois/monde.js';
import { GABARIT, HALL, PLACES, versLocal, versMonde } from '../trois/plan-monde.js';
import { creerAmbiance } from '../trois/ambiance.js';
import { QUALITES, creerRendu } from '../trois/rendu.js';
import { preparerVol } from './trajet.js';

const SALLES_PLACEES = PLACES.map((place) => trouverSalle(place.id));
const borne = (n, m) => Math.max(-m, Math.min(m, n));

export async function creerCamera3d({ conteneur, base, calme }) {
  const rendu = await creerRendu();
  const { renderer, canvas } = rendu;
  const monde = creerMonde({ renderer, salles: SALLES_PLACEES, base });
  const liberer = () => {
    monde.liberer();
    rendu.liberer();
  };
  try {
    await monde.chargerHall();
  } catch (erreur) {
    liberer();
    throw erreur;
  }

  const camera = new THREE.PerspectiveCamera(45, 1, 0.05, 260);
  canvas.setAttribute('aria-hidden', 'true'); // le contenu est porté par le texte
  conteneur.append(canvas);

  let largeur = 1;
  let hauteur = 1;
  const decalage = { x: 0, y: 0, vx: 0, vy: 0 }; // centre de la zone libre à côté de la fiche

  function projeter() {
    camera.aspect = largeur / hauteur;
    camera.fov = largeur < hauteur ? 62 : 45;
    camera.setViewOffset(largeur, hauteur, -decalage.x, decalage.y, largeur, hauteur);
    camera.updateProjectionMatrix();
  }
  function redimensionner() {
    largeur = conteneur.clientWidth || 1;
    hauteur = conteneur.clientHeight || 1;
    renderer.setSize(largeur, hauteur);
    projeter();
  }
  const observateur = new ResizeObserver(redimensionner);
  observateur.observe(conteneur);
  redimensionner();

  function vueHall() {
    const d = monde.departHall();
    return {
      position: [d.x, 2.3, d.z],
      cible: [d.x - Math.sin(d.lacet) * 8, 2.3 + Math.tan(d.tangage) * 8, d.z - Math.cos(d.lacet) * 8],
      orbite: null,
    };
  }

  function vueSalle(i) {
    const salle = monde.salle(i);
    const [cx, cz] = salle.depart.cible;
    const [lx, lz] = versLocal(PLACES[i], salle.depart.position);
    const [px, pz] = versMonde(PLACES[i], [borne(lx, GABARIT.demiLargeur - 0.3), borne(lz, GABARIT.demiProfondeur - 0.3)]);
    return { position: [px, 2.35, pz], cible: [cx, 1.2, cz], orbite: null };
  }

  const vues = new Map();
  function vueOeuvre(i, id) {
    const cle = `${i}/${id}/${camera.aspect < 1}`;
    if (!vues.has(cle)) {
      const vue = cadrerOeuvre({
        salle: monde.salle(i), id, place: PLACES[i], fov: camera.fov, aspect: camera.aspect,
        occulteurs: monde.occulteurs(i),
      });
      vues.set(cle, vue ?? vueSalle(i));
    }
    return vues.get(cle);
  }

  let courante = vueHall(); // pose affichée { position, cible }
  let arrivee = courante;
  let vol = null;
  let temps = 0; // temps passé sur le point de vue
  let demande = 0;
  let mort = false;

  /** Va au point de vue d'une étape. Renvoie la durée du vol (s), ou null si une autre demande l'a remplacée. */
  async function aller(etape, { coupe = false } = {}) {
    const rang = ++demande;
    const i = etape.salle ? PLACES.findIndex((p) => p.id === etape.salle.id) : -1;
    if (etape.salle && i < 0) throw new Error(`Salle sans emplacement : ${etape.salle.id}`);
    if (i >= 0) await monde.charger(i);
    if (rang !== demande || mort) return null;
    arrivee = i < 0 ? vueHall() : etape.type === 'oeuvre' ? vueOeuvre(i, etape.oeuvre.id) : vueSalle(i);
    temps = 0;
    if (coupe || calme()) {
      vol = null;
      courante = arrivee;
      const [x, , z] = arrivee.position;
      monde.situer(i < 0 ? HALL : i);
      monde.suivre([x, z], 1);
      return 0;
    }
    vol = { trajet: preparerVol(courante, arrivee), t: 0 };
    return vol.trajet.duree;
  }

  function surPlace() {
    if (calme()) return arrivee;
    if (arrivee.orbite) return tourner(arrivee, temps);
    // Sans œuvre à contourner : un très léger travelling latéral.
    const [x, y, z] = arrivee.position;
    return { position: [x + Math.sin(temps * 0.18) * 0.12, y, z], cible: arrivee.cible };
  }

  function poser(dt) {
    if (vol) {
      vol.t += dt / vol.trajet.duree;
      courante = vol.trajet.a(vol.t);
      if (vol.t >= 1 || calme()) {
        vol = null;
        courante = arrivee;
        temps = 0;
      }
    } else {
      temps += dt;
      courante = surPlace();
    }
    camera.position.set(...courante.position);
    camera.lookAt(...courante.cible);
    if (Math.abs(decalage.vx - decalage.x) + Math.abs(decalage.vy - decalage.y) > 0.5) {
      const k = calme() ? 1 : 1 - Math.exp(-dt * 4);
      decalage.x += (decalage.vx - decalage.x) * k;
      decalage.y += (decalage.vy - decalage.y) * k;
      projeter();
    }
  }

  rendu.preparer(monde.scene, camera, (niveau) => monde.reglerOmbres(QUALITES[niveau]));
  // Visite cinématique : le musée de nuit, grain de pellicule et flou de profondeur.
  const ambiance = creerAmbiance(rendu);
  ambiance.surChangement((n) => monde.definirNuit(n));
  ambiance.definirAmbiance(1);
  rendu.cinema(true, 0.7);
  let dernier = performance.now();
  renderer.setAnimationLoop((instant) => {
    const dt = Math.min(0.1, Math.max(0, (instant - dernier) / 1000));
    dernier = instant;
    poser(dt);
    monde.suivre([courante.position[0], courante.position[2]], dt);
    const d = Math.hypot(...courante.position.map((p, i) => p - courante.cible[i]));
    rendu.mise.distance.value = d;
    rendu.mise.longueur.value = Math.max(6, d * 3);
    rendu.rendre(dt, instant / 1000);
  });

  conteneur.diagnostic = () => ({
    moteur: rendu.webgpu ? 'WebGPU' : 'WebGL 2',
    pose: courante,
    enVol: Boolean(vol),
    orbite: arrivee.orbite,
    ...monde.diagnostic(),
  });

  // Les salles arrivent une à une.
  (async () => {
    for (let i = 0; i < SALLES_PLACEES.length && !mort; i++) {
      await monde.charger(i).catch((erreur) => console.error(erreur));
    }
  })();

  return {
    aller,
    /** Décale le sujet de (x vers la droite, y vers le haut) pixels pour laisser place à la fiche. */
    cadrer(x, y) {
      decalage.vx = x;
      decalage.vy = y;
    },
    arreter() {
      mort = true;
      demande++;
      observateur.disconnect();
      renderer.setAnimationLoop(null);
      delete conteneur.diagnostic;
      liberer();
      canvas.remove();
    },
  };
}
