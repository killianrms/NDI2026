// Photographie une salle Three.js (provisoire, ou GLB s'il est arrivé) pour la visite guidée.
// Piloté par scripts/preparer-images.mjs.
import * as THREE from 'three';
import { chargerDonnees, chargerGlb } from '../src/salles/chargeur.js';
import { trouverSalle } from '../src/salles/registre.js';
import { construireScene, monterScene } from '../src/trois/scene.js';

const LARGEUR = 1920;
const HAUTEUR = 1080;

const salle = trouverSalle(new URLSearchParams(location.search).get('salle'));
const [donnees, glb] = await Promise.all([chargerDonnees(salle, { base: '/' }), chargerGlb(salle, { base: '/' })]);
const analyse = await construireScene(donnees, glb);
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(LARGEUR, HAUTEUR);
document.body.append(renderer.domElement);
const { scene } = monterScene(renderer, analyse, donnees);

const camera = new THREE.PerspectiveCamera(40, LARGEUR / HAUTEUR, 0.05, 200);
const [dx, dz] = analyse.depart.position;
const [cx, cz] = analyse.depart.cible;

function cadrer(cle) {
  if (cle === 'ensemble') {
    const recul = new THREE.Vector2(dx - cx, dz - cz).normalize().multiplyScalar(1.3);
    camera.fov = 56;
    camera.position.set(dx + recul.x, 2.35, dz + recul.y);
    camera.lookAt(cx, 1.35, cz);
    return null;
  }
  const trouve = analyse.oeuvres.find((o) => o.oeuvre.id === cle);
  if (!trouve) throw new Error(`œuvre introuvable dans la scène : ${cle}`);
  const boite = new THREE.Box3().setFromObject(trouve.objet);
  const centre = boite.getCenter(new THREE.Vector3());
  const taille = Math.max(...boite.getSize(new THREE.Vector3()).toArray());
  const distance = THREE.MathUtils.clamp(taille * 2.7, 1.8, 4);
  let face = new THREE.Vector3(dx - centre.x, 0, dz - centre.z).normalize().multiplyScalar(0.35);
  face.z += 1;
  face.normalize();
  // Cadre mural d'un fait réel : vu de face, pour que son texte reste lisible.
  if (trouve.oeuvre.reel) face = trouve.objet.getWorldDirection(new THREE.Vector3()).setY(0).normalize();
  camera.fov = 38;
  camera.position.copy(centre).addScaledVector(face, distance);
  camera.position.y += distance * 0.24;
  // On vise à gauche de l'œuvre : elle se place à droite, la carte de texte à gauche.
  const droite = new THREE.Vector3().crossVectors(face.clone().negate(), new THREE.Vector3(0, 1, 0)).normalize();
  const decalage = distance * Math.tan(THREE.MathUtils.degToRad(19)) * camera.aspect * 0.24;
  const vise = centre.clone().addScaledVector(droite, -decalage);
  vise.y -= distance * 0.04;
  camera.lookAt(vise);
  return centre;
}

window.capturer = (cle) => {
  const centre = cadrer(cle);
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  renderer.render(scene, camera);
  let foyer = [0.5, 0.55];
  if (centre) {
    const p = centre.clone().project(camera);
    foyer = [(p.x + 1) / 2, (1 - p.y) / 2].map((v) => Math.round(THREE.MathUtils.clamp(v, 0, 1) * 100) / 100);
  }
  return { foyer, image: renderer.domElement.toDataURL('image/png') };
};
window.capturePrete = true;
