// Visite à plusieurs : les compagnons apparaissent dans le musée en 3D, avec leur pseudo au-dessus de la tête.
// Leur position arrive par le réseau quelques fois par seconde ; entre deux nouvelles, on glisse vers elle
// pour que la marche reste fluide. Un compagnon sans nouvelle depuis 6 s disparaît.
import * as THREE from 'three';
import { REGLAGES } from './deplacement.js';
import { chargerPersonnage } from './personnage.js';

const SILENCE_MS = 6000;
const TELEPORTATION = 6; // au-delà (m), on saute directement à la nouvelle position
const LISSAGE = 8; // plus grand : suit plus vite

function etiquette(texte) {
  const toile = document.createElement('canvas');
  toile.width = 256;
  toile.height = 64;
  const c = toile.getContext('2d');
  c.font = '600 30px Georgia, serif';
  const largeur = Math.min(240, c.measureText(texte).width + 28);
  c.fillStyle = 'rgba(27, 47, 42, 0.85)';
  c.beginPath();
  c.roundRect((256 - largeur) / 2, 8, largeur, 48, 24);
  c.fill();
  c.fillStyle = '#e5c88f';
  c.textAlign = 'center';
  c.textBaseline = 'middle';
  c.fillText(texte, 128, 33, 220);
  const texture = new THREE.CanvasTexture(toile);
  texture.colorSpace = THREE.SRGBColorSpace;
  const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, transparent: true, depthWrite: false }));
  sprite.scale.set(1.2, 0.3, 1);
  sprite.position.y = 2.15;
  sprite.renderOrder = 10;
  return sprite;
}

/** Silhouette de repli si le modèle du personnage manque. */
function silhouette() {
  const racine = new THREE.Group();
  const corps = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 1.1, 4, 12), new THREE.MeshStandardMaterial({ color: 0xc9a35c, roughness: 0.6 }));
  corps.position.y = 0.85;
  racine.add(corps);
  return { racine, animer: (c) => racine.position.set(c.x, c.y, c.z), liberer: () => { corps.geometry.dispose(); corps.material.dispose(); } };
}

export function creerCompagnons3d(visite, base, journaliser = () => {}) {
  const presents = new Map(); // pseudo -> { avatar, cible, corps, vu, chargement }

  async function creer(pseudo) {
    const entree = { avatar: null, cible: null, corps: null, vu: Date.now() };
    presents.set(pseudo, entree);
    const avatar = (await chargerPersonnage(`${base}modeles/visiteur-2.glb`)) ?? silhouette();
    if (presents.get(pseudo) !== entree) {
      avatar.liberer();
      return;
    }
    avatar.racine.name = `compagnon_${pseudo}`;
    journaliser('avatar créé', pseudo, avatar.os ? 'personnage' : 'silhouette de repli');
    avatar.racine.add(etiquette(pseudo));
    visite.scene.add(avatar.racine);
    entree.avatar = avatar;
  }

  function retirer(pseudo) {
    const e = presents.get(pseudo);
    journaliser('avatar retiré', pseudo);
    presents.delete(pseudo);
    if (!e?.avatar) return;
    visite.scene.remove(e.avatar.racine);
    e.avatar.racine.traverse((o) => {
      if (o.isSprite) {
        o.material.map?.dispose();
        o.material.dispose();
      }
    });
    e.avatar.liberer();
  }

  const arreterImages = visite.chaqueImage((dt) => {
    const maintenant = Date.now();
    for (const [pseudo, e] of presents) {
      if (maintenant - e.vu > SILENCE_MS) {
        retirer(pseudo);
        continue;
      }
      if (!e.avatar || !e.cible) continue;
      const c = e.corps;
      const k = 1 - Math.exp(-LISSAGE * dt);
      const nx = c.x + (e.cible.x - c.x) * k;
      const nz = c.z + (e.cible.z - c.z) * k;
      const ny = c.y + (e.cible.y - c.y) * k;
      c.vx = dt > 0 ? (nx - c.x) / dt : 0;
      c.vz = dt > 0 ? (nz - c.z) / dt : 0;
      Object.assign(c, { x: nx, y: ny, z: nz, auSol: e.cible.auSol });
      e.avatar.animer(c, { saute: false, atterri: false }, dt, REGLAGES);
    }
  });

  return {
    /** Nouvelle position d'un compagnon (déjà validée). */
    placer(pseudo, pose) {
      let e = presents.get(pseudo);
      if (!e) {
        creer(pseudo);
        e = presents.get(pseudo);
      }
      e.vu = Date.now();
      e.cible = pose;
      journaliser('position', pseudo, pose.x.toFixed(1), pose.z.toFixed(1), e.avatar ? 'affiché' : 'en chargement');
      if (!e.corps || Math.hypot(pose.x - e.corps.x, pose.z - e.corps.z) > TELEPORTATION) {
        e.corps = { x: pose.x, y: pose.y, z: pose.z, vx: 0, vz: 0, vy: 0, auSol: true, atterrissage: 0 };
      }
    },
    /** Retire ceux qui ne sont plus dans la visite en 3D. */
    garder(pseudos) {
      for (const p of [...presents.keys()]) if (!pseudos.has(p)) retirer(p);
    },
    liberer() {
      arreterImages();
      for (const p of [...presents.keys()]) retirer(p);
    },
  };
}
