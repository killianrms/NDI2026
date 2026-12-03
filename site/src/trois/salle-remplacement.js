// Salle provisoire, utilisée tant que le fichier GLB d'une salle est absent. Elle suit les
// mêmes conventions que les vrais fichiers (oeuvre_*, col_*, depart_visiteur, 12 m de côté).
import * as THREE from 'three';
import { FORMES, maille, mat } from './formes.js';

const LARGEUR = 12;
const PROFONDEUR = 12;
const HAUTEUR = 4.2;
const PALETTE = { mur: '#7b6f86', sol: '#8a6b4f', plafond: '#2c2933', socle: '#e9e4da', accent: '#ffd166' };

/** Texte sur un panneau plat, lisible quel que soit l'éclairage. */
export function panneau(lignes, { largeur = 1.9, fond = '#f6f1e4', encre = '#17181c', bord = fond } = {}) {
  const toile = document.createElement('canvas');
  toile.width = 768;
  toile.height = 256;
  const c = toile.getContext('2d');
  c.fillStyle = bord;
  c.fillRect(0, 0, 768, 256);
  c.fillStyle = fond;
  c.fillRect(12, 12, 744, 232);
  c.fillStyle = encre;
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  lignes.forEach(([texte, police], i) => {
    c.font = `${police} system-ui, sans-serif`;
    c.fillText(texte, 384, (256 / (lignes.length + 1)) * (i + 1), 720);
  });
  const texture = new THREE.CanvasTexture(toile);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  return new THREE.Mesh(
    new THREE.PlaneGeometry(largeur, largeur / 3),
    new THREE.MeshBasicMaterial({ map: texture, toneMapped: false }),
  );
}

export function construireSalleRemplacement(donnees) {
  const palette = { ...PALETTE, ...donnees.palette };
  const salle = new THREE.Group();
  salle.name = 'salle_remplacement';
  const mur = mat(palette.mur);
  const accent = mat(palette.accent, { emissive: palette.accent, emissiveIntensity: 0.5 });
  const l = LARGEUR / 2;
  const p = PROFONDEUR / 2;
  salle.add(
    maille(new THREE.BoxGeometry(LARGEUR, 0.1, PROFONDEUR), mat(palette.sol), 0, -0.05, 0, 'sol'),
    maille(new THREE.BoxGeometry(LARGEUR, 0.1, PROFONDEUR), mat(palette.plafond), 0, HAUTEUR + 0.05, 0, 'plafond'),
  );
  for (const [nom, lx, lz, x, z] of [
    ['nord', LARGEUR, 0.2, 0, -p - 0.1],
    ['sud', LARGEUR, 0.2, 0, p + 0.1],
    ['ouest', 0.2, PROFONDEUR, -l - 0.1, 0],
    ['est', 0.2, PROFONDEUR, l + 0.1, 0],
  ]) {
    const geometrie = new THREE.BoxGeometry(lx, HAUTEUR, lz);
    salle.add(
      maille(geometrie, mur, x, HAUTEUR / 2, z, `mur_${nom}`),
      maille(geometrie, mur, x, HAUTEUR / 2, z, `col_mur_${nom}`),
    );
  }
  salle.add(maille(new THREE.BoxGeometry(LARGEUR, 0.08, 0.04), accent, 0, 4.02, -p + 0.03));

  const titre = panneau([[donnees.nom, 'bold 62px'], ['Découvertes imaginées', 'italic 40px']], {
    largeur: 3.6, fond: palette.plafond, encre: '#ffffff', bord: palette.accent,
  });
  titre.position.set(0, 3.2, -p + 0.04);
  salle.add(titre);

  const n = donnees.oeuvres.length;
  const ecart = n > 1 ? Math.min(5.2, 8.4 / (n - 1)) : 0;
  const socle = new THREE.BoxGeometry(0.95, 0.9, 0.95);
  donnees.oeuvres.forEach((oeuvre, i) => {
    const x = (i - (n - 1) / 2) * ecart;
    const z = -2;
    salle.add(
      maille(socle, mat(palette.socle), x, 0.45, z, `socle_${i}`),
      maille(socle, mur, x, 0.45, z, `col_socle_${i}`),
    );
    const groupe = (FORMES[oeuvre.forme] ?? FORMES.generique)();
    groupe.name = oeuvre.noeud ?? oeuvre.id;
    groupe.position.add(new THREE.Vector3(x, 0.9, z));
    const affiche = panneau(
      [[oeuvre.titre, 'bold 54px'], [String(oeuvre.annee ?? ''), '46px'], ['Découverte imaginée', 'italic 40px']],
      { largeur: Math.min(2.4, ecart ? ecart - 0.25 : 2.4) },
    );
    affiche.position.set(x, 2.05, -p + 0.04);
    const lampe = new THREE.PointLight(0xfff1d6, 6, 6);
    lampe.position.set(x, 2.7, z + 0.9);
    salle.add(groupe, affiche, lampe);
  });

  const depart = new THREE.Object3D();
  depart.name = 'depart_visiteur';
  depart.position.set(0, 0, 3.8);
  salle.add(depart);
  for (const z of [2.5, -2.5]) {
    const plafonnier = new THREE.PointLight(0xffffff, 18, 18);
    plafonnier.position.set(0, 3.8, z);
    salle.add(plafonnier);
  }
  return salle;
}
