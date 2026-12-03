// Salle provisoire au gabarit `nef-15x20`, utilisée tant qu'aucun GLB de la salle ne déclare ce
// gabarit. Mêmes conventions que les vrais fichiers (oeuvre_*, col_*, depart_visiteur) ; chaque
// salle a sa propre architecture (sol, plafond, fenêtres du fond, vue extérieure, lumière).
// Les œuvres détaillées d'un ancien GLB (12 x 12 m) sont reprises quand elles sont fournies.
import * as THREE from 'three';
import { FORMES, maille, mat } from './formes.js';
import { COQUE, GABARIT } from './plan-monde.js';

const { demiLargeur: L, demiProfondeur: P, mur: M } = GABARIT;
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
  return new THREE.Mesh(
    new THREE.PlaneGeometry(largeur, largeur / 3),
    new THREE.MeshBasicMaterial({ map: enTexture(toile), toneMapped: false }),
  );
}

function enTexture(toile, repetition = null) {
  const texture = new THREE.CanvasTexture(toile);
  texture.colorSpace = THREE.SRGBColorSpace;
  texture.anisotropy = 8;
  if (repetition) {
    texture.wrapS = texture.wrapT = THREE.RepeatWrapping;
    texture.repeat.set(...repetition);
  }
  return texture;
}

function peindre(largeur, hauteur, dessin) {
  const toile = document.createElement('canvas');
  toile.width = largeur;
  toile.height = hauteur;
  dessin(toile.getContext('2d'), largeur, hauteur);
  return toile;
}

/** Hasard déterministe : la même salle se dessine toujours de la même façon. */
function graine(n) {
  let s = n;
  return () => {
    s = (s * 16807) % 2147483647;
    return s / 2147483647;
  };
}

// ------------------------------------------------------------------ motifs (sols, murs)

const MOTIFS = {
  damier: ([a, b]) => peindre(256, 256, (c) => {
    for (let i = 0; i < 2; i++) for (let j = 0; j < 2; j++) {
      c.fillStyle = (i + j) % 2 ? b : a;
      c.fillRect(i * 128, j * 128, 128, 128);
    }
  }),
  parquet: ([a, b]) => peindre(512, 512, (c) => {
    const h = graine(7);
    for (let y = 0; y < 512; y += 32) for (let x = (y / 32) % 2 ? -96 : 0; x < 512; x += 192) {
      c.fillStyle = h() > 0.5 ? a : b;
      c.fillRect(x, y, 190, 30);
    }
  }),
  dalles: ([a, b]) => peindre(256, 256, (c) => {
    c.fillStyle = b;
    c.fillRect(0, 0, 256, 256);
    c.fillStyle = a;
    c.fillRect(4, 4, 248, 248);
  }),
  planches: ([a, b]) => peindre(512, 512, (c) => {
    const h = graine(3);
    for (let x = 0; x < 512; x += 64) {
      c.fillStyle = h() > 0.5 ? a : b;
      c.fillRect(x, 0, 62, 512);
    }
  }),
  acier: ([a, b]) => peindre(256, 256, (c) => {
    c.fillStyle = a;
    c.fillRect(0, 0, 256, 256);
    c.strokeStyle = b;
    c.lineWidth = 3;
    c.strokeRect(2, 2, 252, 252);
    c.fillStyle = b;
    for (const x of [16, 240]) for (const y of [16, 240]) c.fillRect(x - 5, y - 5, 10, 10);
  }),
  moquette: ([a, b]) => peindre(256, 256, (c) => {
    c.fillStyle = a;
    c.fillRect(0, 0, 256, 256);
    c.strokeStyle = b;
    c.lineWidth = 6;
    c.beginPath();
    c.moveTo(128, 8); c.lineTo(248, 128); c.lineTo(128, 248); c.lineTo(8, 128); c.closePath();
    c.stroke();
    c.fillStyle = b;
    c.beginPath();
    c.arc(128, 128, 22, 0, 7);
    c.fill();
  }),
  briques: ([a, b]) => peindre(256, 256, (c) => {
    c.fillStyle = b;
    c.fillRect(0, 0, 256, 256);
    c.fillStyle = a;
    for (let y = 0; y < 256; y += 32) for (let x = (y / 32) % 2 ? -32 : 0; x < 256; x += 64) c.fillRect(x + 2, y + 2, 60, 28);
  }),
  damas: ([a, b]) => peindre(256, 256, (c) => {
    c.fillStyle = a;
    c.fillRect(0, 0, 256, 256);
    c.fillStyle = b;
    for (const [x, y] of [[64, 64], [192, 192]]) {
      c.beginPath();
      c.ellipse(x, y, 26, 46, 0, 0, 7);
      c.fill();
    }
  }),
};

function surface(motif, couleurs, l, h, densite = 1) {
  const texture = enTexture(MOTIFS[motif](couleurs), [Math.max(1, l * densite), Math.max(1, h * densite)]);
  return mat('#ffffff', { map: texture, roughness: 0.8 });
}

// ------------------------------------------------------------------ vues extérieures

const ciel = (c, l, h, haut, bas) => {
  const g = c.createLinearGradient(0, 0, 0, h);
  g.addColorStop(0, haut);
  g.addColorStop(1, bas);
  c.fillStyle = g;
  c.fillRect(0, 0, l, h);
};
const collines = (c, l, h, y, couleur, ampl, freq, phase = 0) => {
  c.fillStyle = couleur;
  c.beginPath();
  c.moveTo(0, h);
  for (let x = 0; x <= l; x += 8) c.lineTo(x, y - Math.sin(x * freq + phase) * ampl - Math.sin(x * freq * 2.7) * ampl * 0.3);
  c.lineTo(l, h);
  c.fill();
};
const etoiles = (c, l, h, n, s = 5) => {
  const r = graine(s);
  c.fillStyle = '#ffffff';
  for (let i = 0; i < n; i++) c.fillRect(r() * l, r() * h * 0.6, 2, 2);
};
const immeubles = (c, l, h, base, couleur, fenetre, s, haut = 160) => {
  const r = graine(s);
  for (let x = 0; x < l;) {
    const w = 40 + r() * 70;
    const hi = 50 + r() * haut;
    c.fillStyle = couleur;
    c.fillRect(x, base - hi, w, hi + (h - base));
    c.fillStyle = fenetre;
    for (let fy = base - hi + 10; fy < base - 8; fy += 18) for (let fx = x + 8; fx < x + w - 8; fx += 14) if (r() > 0.45) c.fillRect(fx, fy, 6, 9);
    x += w + 4;
  }
};

const VUES = {
  verger: (c, l, h) => {
    ciel(c, l, h, '#5ea8ec', '#d9efff');
    collines(c, l, h, h * 0.62, '#7fb85a', 18, 0.01);
    collines(c, l, h, h * 0.74, '#5d9a3e', 10, 0.017, 2);
    const r = graine(11);
    for (let i = 0; i < 26; i++) {
      const x = r() * l;
      const y = h * 0.74 + r() * h * 0.2;
      c.fillStyle = '#6b4a2a';
      c.fillRect(x - 3, y - 6, 6, 18);
      c.fillStyle = '#3f7d2c';
      c.beginPath();
      c.arc(x, y - 14, 16, 0, 7);
      c.fill();
    }
    c.fillStyle = '#fff6c8';
    c.beginPath();
    c.arc(l * 0.78, h * 0.18, 34, 0, 7);
    c.fill();
  },
  nuit: (c, l, h) => {
    ciel(c, l, h, '#060a1e', '#1f2c55');
    etoiles(c, l, h, 220);
    c.fillStyle = '#f3f0d8';
    c.beginPath();
    c.arc(l * 0.24, h * 0.2, 30, 0, 7);
    c.fill();
    c.fillStyle = '#060a1e';
    c.beginPath();
    c.arc(l * 0.24 + 12, h * 0.19, 27, 0, 7);
    c.fill();
    collines(c, l, h, h * 0.72, '#141a2c', 22, 0.008, 1);
    c.fillStyle = '#c9ccd6';
    c.beginPath();
    c.arc(l * 0.66, h * 0.66, 46, Math.PI, 0);
    c.fill();
    c.fillRect(l * 0.66 - 46, h * 0.66, 92, 40);
    c.fillStyle = '#060a1e';
    c.fillRect(l * 0.66 - 6, h * 0.66 - 46, 12, 30);
  },
  ville: (c, l, h) => {
    ciel(c, l, h, '#9cc4e4', '#f2e6cf');
    immeubles(c, l, h, h * 0.82, '#8f7f74', '#3b3430', 21, 120);
    immeubles(c, l, h, h * 0.9, '#6d5b52', '#f2d98c', 4, 90);
    c.fillStyle = '#5b5f66';
    c.fillRect(l * 0.15, h * 0.25, 10, h * 0.6);
    c.fillRect(l * 0.15 - 30, h * 0.3, 70, 6);
  },
  foret: (c, l, h) => {
    ciel(c, l, h, '#f6b36b', '#fde3b8');
    c.fillStyle = '#fff1c4';
    c.beginPath();
    c.arc(l * 0.5, h * 0.55, 40, 0, 7);
    c.fill();
    collines(c, l, h, h * 0.6, '#87866a', 26, 0.006, 3);
    const r = graine(13);
    for (const [base, couleur] of [[0.72, '#3c5a33'], [0.86, '#27432a']]) {
      for (let i = 0; i < 60; i++) {
        const x = r() * l;
        const y = h * base + r() * 20;
        const t = 30 + r() * 40;
        c.fillStyle = couleur;
        c.beginPath();
        c.moveTo(x, y - t); c.lineTo(x + t * 0.35, y); c.lineTo(x - t * 0.35, y); c.closePath();
        c.fill();
      }
    }
    c.strokeStyle = '#f4f4f0';
    c.lineWidth = 3;
    for (const x of [0.2, 0.32, 0.8]) {
      const bx = l * x;
      const by = h * 0.58;
      c.beginPath();
      c.moveTo(bx, by); c.lineTo(bx, by - 70);
      for (let k = 0; k < 3; k++) {
        const a = (k * Math.PI * 2) / 3 + 0.4;
        c.moveTo(bx, by - 70); c.lineTo(bx + Math.cos(a) * 26, by - 70 + Math.sin(a) * 26);
      }
      c.stroke();
    }
  },
  orage: (c, l, h) => {
    ciel(c, l, h, '#0b0f1a', '#2b3040');
    immeubles(c, l, h, h * 0.86, '#0d1018', '#ffd36b', 9, 220);
    c.strokeStyle = 'rgba(180,200,255,0.25)';
    c.lineWidth = 18;
    for (const [x, a] of [[0.3, -0.3], [0.7, 0.25]]) {
      c.beginPath();
      c.moveTo(l * x, h * 0.86);
      c.lineTo(l * x + Math.sin(a) * h, 0);
      c.stroke();
    }
  },
  neons: (c, l, h) => {
    ciel(c, l, h, '#1a0630', '#7a2a6a');
    etoiles(c, l, h, 80, 17);
    c.fillStyle = '#e87b4a';
    c.beginPath();
    c.arc(l * 0.8, h * 0.25, 46, 0, 7);
    c.fill();
    immeubles(c, l, h, h * 0.86, '#1d0f2a', '#ff5fd1', 31, 200);
    c.fillStyle = '#29f0ff';
    for (const x of [0.12, 0.42, 0.63]) c.fillRect(l * x, h * 0.55, 60, 6);
  },
};

// ------------------------------------------------------------------ styles des six salles

/**
 * fenetres : [x0, x1, y0, y1] dans le mur du fond ; plafond : plat, caissons, verriere, sheds,
 * pignon ; decor : éléments propres à la salle. Les hauteurs laissent la place du titre.
 */
const STYLES = {
  'hasards-heureux': {
    hauteur: 6, sol: ['damier', ['#b8664a', '#f1e9dd'], 1], murs: '#d99a7c', plafond: 'verriere',
    fenetres: [[-5.6, -3.4, 1, 4.4], [-1.1, 1.1, 1, 4.4], [3.4, 5.6, 1, 4.4]], meneaux: [1, 3], vue: 'verger',
    lumiere: 0xfff1e0, intensite: 30, ambiance: { ciel: '#fff3e6', sol: '#7a4a3a', intensite: 0.7 }, decor: 'labo',
  },
  'savants-fous': {
    hauteur: 6, sol: ['parquet', ['#9a6a3c', '#83552e'], 0.5], murs: '#355c6b', plafond: 'caissons',
    fenetres: [[-2.6, 2.6, 1.2, 4.5], [-6.2, -5, 2.6, 4.2], [5, 6.2, 2.6, 4.2]], meneaux: [4, 3], vue: 'nuit',
    lumiere: 0xf4f0ff, intensite: 26, ambiance: { ciel: '#dfe8ff', sol: '#3b3326', intensite: 0.6 }, decor: 'cabinet',
  },
  'concours-lepine': {
    hauteur: 6, sol: ['dalles', ['#e0c27a', '#a88a4a'], 0.5], murs: '#8a3b55', plafond: 'sheds',
    fenetres: [[-6.6, 6.6, 2, 4.5]], meneaux: [12, 2], vue: 'ville',
    lumiere: 0xfff8ec, intensite: 32, ambiance: { ciel: '#fff4dd', sol: '#5a3a2a', intensite: 0.75 }, decor: 'atelier',
  },
  collectifs: {
    hauteur: 5.6, sol: ['planches', ['#a97c50', '#94693f'], 0.5], murs: '#4f6d3f', plafond: 'pignon',
    fenetres: [[-7.1, 7.1, 0.25, 4.1]], meneaux: [8, 2], vue: 'foret',
    lumiere: 0xfff0d0, intensite: 28, ambiance: { ciel: '#e9f6dc', sol: '#4a3a22', intensite: 0.75 }, decor: 'serre',
  },
  'salle-forte': {
    hauteur: 5, sol: ['acier', ['#4a4e5c', '#2c303a'], 1], murs: '#2c3147', plafond: 'plat',
    fenetres: [-5, -2.5, 0, 2.5, 5].map((x) => [x - 0.2, x + 0.2, 1.6, 3.6]), meneaux: [0, 0], barreaux: true, vue: 'orage',
    lumiere: 0xcfe0ff, intensite: 20, ambiance: { ciel: '#9fb4ff', sol: '#1a1c26', intensite: 0.5 }, decor: 'coffre',
  },
  'casino-futur': {
    hauteur: 6, sol: ['moquette', ['#7a1830', '#d9a93a'], 0.8], murs: '#5a1424', plafond: 'caissons',
    fenetres: [[-5.4, -2.6, 1.2, 4.6], [2.6, 5.4, 1.2, 4.6]], meneaux: [2, 3], vue: 'neons',
    lumiere: 0xffd8a0, intensite: 24, ambiance: { ciel: '#ffd6a8', sol: '#3a0c14', intensite: 0.55 }, decor: 'casino',
  },
};
const STYLE_PAR_DEFAUT = STYLES['savants-fous'];

// ------------------------------------------------------------------ construction

function pave(materiau, x0, y0, z0, x1, y1, z1, nom = '') {
  const [minX, maxX] = [Math.min(x0, x1), Math.max(x0, x1)];
  const [minY, maxY] = [Math.min(y0, y1), Math.max(y0, y1)];
  const [minZ, maxZ] = [Math.min(z0, z1), Math.max(z0, z1)];
  return maille(new THREE.BoxGeometry(maxX - minX, maxY - minY, maxZ - minZ), materiau,
    (minX + maxX) / 2, (minY + maxY) / 2, (minZ + maxZ) / 2, nom);
}

function triangle(materiau, a, b, c) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute([...a, ...b, ...c], 3));
  g.computeVertexNormals();
  return new THREE.Mesh(g, materiau);
}

/** Mur du fond percé de fenêtres (vitre, meneaux, appui) et vue extérieure peinte derrière. */
function murDuFond(salle, style, materiauMur, hauteur) {
  const z0 = -P - M;
  const fenetres = [...style.fenetres].sort((a, b) => a[0] - b[0]);
  let x = -L - M;
  for (const [x0, x1, y0, y1] of fenetres) {
    if (x0 > x) salle.add(pave(materiauMur, x, 0, z0, x0, hauteur, -P));
    salle.add(pave(materiauMur, x0, 0, z0, x1, y0, -P), pave(materiauMur, x0, y1, z0, x1, hauteur, -P));
    x = x1;
  }
  salle.add(pave(materiauMur, x, 0, z0, L + M, hauteur, -P));

  const vitre = mat('#cfe8ff', { transparent: true, opacity: 0.12, roughness: 0.05, depthWrite: false });
  const cadre = mat('#2a2622', { roughness: 0.6, metalness: 0.3 });
  const [colonnes, rangs] = style.meneaux;
  for (const [x0, x1, y0, y1] of fenetres) {
    salle.add(pave(vitre, x0, y0, -P - 0.17, x1, y1, -P - 0.13, 'vitre'));
    salle.add(pave(cadre, x0 - 0.05, y0 - 0.08, -P - 0.05, x1 + 0.05, y0, -P + 0.12)); // appui
    for (let k = 1; k < colonnes; k++) {
      const mx = x0 + ((x1 - x0) * k) / colonnes;
      salle.add(pave(cadre, mx - 0.03, y0, -P - 0.2, mx + 0.03, y1, -P - 0.1));
    }
    for (let k = 1; k < rangs; k++) {
      const my = y0 + ((y1 - y0) * k) / rangs;
      salle.add(pave(cadre, x0, my - 0.03, -P - 0.2, x1, my + 0.03, -P - 0.1));
    }
    if (style.barreaux) {
      for (let k = 1; k < 4; k++) {
        const by = y0 + ((y1 - y0) * k) / 4;
        salle.add(pave(cadre, x0, by - 0.02, -P - 0.12, x1, by + 0.02, -P - 0.08));
      }
    }
  }

  // Boîte de vue : fond peint, côtés, sol et ciel, sans lumière (matériaux non éclairés).
  const D = 9;
  const H = hauteur + 8;
  const fond = enTexture(peindre(1024, 640, (c, l, h) => VUES[style.vue](c, l, h)));
  const peint = (couleur) => new THREE.MeshBasicMaterial({ color: couleur, toneMapped: false });
  const vue = new THREE.Group();
  vue.name = 'vue_exterieure';
  const arriere = new THREE.Mesh(new THREE.PlaneGeometry(2 * (L + M), H), new THREE.MeshBasicMaterial({ map: fond, toneMapped: false }));
  arriere.position.set(0, H / 2 - 1, z0 - D);
  const bas = fond.image.getContext('2d').getImageData(4, fond.image.height - 4, 1, 1).data;
  const haut = fond.image.getContext('2d').getImageData(4, 4, 1, 1).data;
  const couleur = (d) => new THREE.Color(`rgb(${d[0]},${d[1]},${d[2]})`);
  const sol = new THREE.Mesh(new THREE.PlaneGeometry(2 * (L + M), D), peint(couleur(bas)));
  sol.rotation.x = -Math.PI / 2;
  sol.position.set(0, -1, z0 - D / 2);
  const dessus = new THREE.Mesh(new THREE.PlaneGeometry(2 * (L + M), D), peint(couleur(haut)));
  dessus.rotation.x = Math.PI / 2;
  dessus.position.set(0, H - 1, z0 - D / 2);
  const cotes = new THREE.MeshBasicMaterial({ map: fond, toneMapped: false });
  for (const s of [-1, 1]) {
    const cote = new THREE.Mesh(new THREE.PlaneGeometry(D, H), cotes);
    cote.rotation.y = -s * Math.PI / 2;
    cote.position.set(s * (L + M), H / 2 - 1, z0 - D / 2);
    vue.add(cote);
  }
  vue.add(arriere, sol, dessus);
  salle.add(vue);
}

/** Plafond propre à la salle ; les toits à pente ferment aussi le haut des murs. */
function plafond(salle, style, palette, materiauMur, hauteur) {
  const dessous = mat(palette.plafond, { roughness: 0.95 });
  const poutre = mat('#3a2c22', { roughness: 0.7 });
  const lumineux = (couleur, force = 0.9) => mat(couleur, { emissive: couleur, emissiveIntensity: force });
  const X = L + M;
  const Z = P + M;
  const type = style.plafond;
  if (type === 'plat' || type === 'caissons' || type === 'verriere') {
    salle.add(pave(dessous, -X, hauteur, -Z, X, hauteur + 0.2, Z, 'plafond'));
  }
  if (type === 'caissons') {
    for (let x = -L + 2.5; x < L; x += 2.5) salle.add(pave(poutre, x - 0.1, hauteur - 0.35, -P, x + 0.1, hauteur, P));
    for (let z = -P + 2.5; z < P; z += 2.5) salle.add(pave(poutre, -L, hauteur - 0.35, z - 0.1, L, hauteur, z + 0.1));
  }
  if (type === 'verriere') {
    salle.add(pave(lumineux('#dff1ff', 0.8), -2, hauteur - 0.02, -P + 1, 2, hauteur, P - 1, 'verriere'));
    for (let z = -P + 1; z <= P - 1; z += 1.5) salle.add(pave(poutre, -2.1, hauteur - 0.12, z - 0.05, 2.1, hauteur, z + 0.05));
  }
  if (type === 'sheds') {
    // Dents de scie : pente opaque vers le nord, vitrage vertical lumineux.
    const dents = 4;
    const pas = (2 * P) / dents;
    const montee = 1.6;
    const pente = Math.hypot(pas, montee);
    for (let k = 0; k < dents; k++) {
      const z1 = -P + k * pas;
      const toit = pave(dessous, -X, -0.1, -pente / 2, X, 0.1, pente / 2);
      toit.position.set(0, hauteur + montee / 2, z1 + pas / 2);
      toit.rotation.x = Math.atan2(montee, pas);
      salle.add(toit);
      salle.add(pave(lumineux('#eaf4ff', 0.7), -L, hauteur, z1 + pas - 0.04, L, hauteur + montee, z1 + pas, 'shed_vitre'));
      for (const s of [-1, 1]) {
        salle.add(triangle(materiauMur, [s * X, hauteur, z1], [s * X, hauteur, z1 + pas], [s * X, hauteur + montee, z1 + pas]));
        salle.add(triangle(materiauMur, [s * L, hauteur, z1], [s * L, hauteur + montee, z1 + pas], [s * L, hauteur, z1 + pas]));
      }
      salle.add(pave(mat('#5b5f66', { metalness: 0.6, roughness: 0.4 }), -L, hauteur - 0.3, z1 + pas - 0.1, L, hauteur, z1 + pas + 0.1));
    }
  }
  if (type === 'pignon') {
    // Toit à deux pentes, faîtage dans l'axe de la salle, fermes en bois.
    const montee = 2.4;
    const pente = Math.hypot(X, montee);
    for (const s of [-1, 1]) {
      const pan = pave(dessous, -pente / 2, -0.1, -Z, pente / 2, 0.1, Z);
      pan.position.set((s * X) / 2, hauteur + montee / 2, 0);
      pan.rotation.z = -s * Math.atan2(montee, X);
      salle.add(pan);
    }
    for (const z of [-P, P]) {
      salle.add(triangle(materiauMur, [-X, hauteur, z], [X, hauteur, z], [0, hauteur + montee, z]));
      salle.add(triangle(materiauMur, [X, hauteur, z], [-X, hauteur, z], [0, hauteur + montee, z]));
    }
    for (let z = -P + 2.5; z < P; z += 2.5) {
      salle.add(pave(poutre, -L, hauteur - 0.15, z - 0.08, L, hauteur, z + 0.08));
      salle.add(pave(poutre, -0.08, hauteur, z - 0.08, 0.08, hauteur + montee - 0.15, z + 0.08));
    }
  }
}

/** Éléments qui donnent son caractère à chaque salle (sans gêner les passages ni les œuvres). */
function decor(salle, style, palette, hauteur) {
  const ajouterCol = (minX, minZ, maxX, maxZ, haut = 1.2) =>
    salle.add(pave(mat('#000'), minX, 0, minZ, maxX, haut, maxZ, 'col_decor'));
  const lumineux = (couleur, force = 1) => mat(couleur, { emissive: couleur, emissiveIntensity: force });
  const bande = (materiau, y0, y1) => {
    for (const s of [-1, 1]) {
      const plaque = maille(new THREE.PlaneGeometry(2 * P, y1 - y0), materiau, s * (L - 0.01), (y0 + y1) / 2, 0);
      plaque.rotation.y = -s * Math.PI / 2;
      salle.add(plaque);
    }
  };
  switch (style.decor) {
    case 'labo': {
      bande(surface('dalles', ['#f7f4ee', '#c9c2b6'], 2 * P, 1.4, 4), 0, 1.4);
      // Paillasse au fond à gauche, avec ses flacons.
      salle.add(pave(mat('#f1e9dd'), -L, 0, -P + 0.1, -L + 0.8, 0.92, -6.2), pave(mat('#3a3a3a'), -L, 0.92, -P + 0.1, -L + 0.85, 0.96, -6.2));
      const couleurs = ['#7fe0d4', '#ffb347', '#e05a5a', '#9be36b'];
      for (let k = 0; k < 8; k++) {
        salle.add(maille(new THREE.CylinderGeometry(0.06, 0.08, 0.28, 12), mat(couleurs[k % 4], { transparent: true, opacity: 0.75 }), -L + 0.4, 1.1, -P + 0.5 + k * 0.42));
      }
      ajouterCol(-L, -P, -L + 0.9, -6.1);
      break;
    }
    case 'cabinet': {
      bande(surface('planches', ['#6b4426', '#5e3a20'], 2 * P, 1.2, 2), 0, 1.2);
      for (const s of [-1, 1]) {
        salle.add(pave(mat('#5e3a20'), s * L - s * 0.5, 0, -P, s * L, 3.2, -P + 1.6));
        const h = graine(s + 9);
        for (let r = 0; r < 5; r++) for (let k = 0; k < 6; k++) {
          salle.add(pave(mat(['#8a2f2f', '#2f5a8a', '#c9a24b', '#3c6e3c'][Math.floor(h() * 4)]),
            s * L - s * 0.48, 0.3 + r * 0.6, -P + 0.1 + k * 0.25, s * L - s * 0.18, 0.3 + r * 0.6 + 0.35 + h() * 0.12, -P + 0.3 + k * 0.25));
        }
        ajouterCol(Math.min(s * L, s * L - s * 0.5), -P, Math.max(s * L, s * L - s * 0.5), -P + 1.6, 3);
      }
      break;
    }
    case 'atelier': {
      bande(surface('briques', ['#9a4a3a', '#d9cbb8'], 2 * P, 1.8, 3), 0, 1.8);
      const acier = mat('#4c5560', { metalness: 0.7, roughness: 0.4 });
      for (const s of [-1, 1]) for (const z of [-6.5, 0, 6.5]) {
        salle.add(pave(acier, s * L - s * 0.3, 0, z - 0.15, s * L, hauteur, z + 0.15));
        ajouterCol(Math.min(s * L, s * L - s * 0.3), z - 0.15, Math.max(s * L, s * L - s * 0.3), z + 0.15, hauteur);
      }
      // Marquage jaune au sol autour de l'allée.
      for (const x of [-5.4, 5.4]) salle.add(pave(lumineux('#ffd21f', 0.15), x - 0.05, 0, -P + 0.5, x + 0.05, 0.012, P - 0.5));
      break;
    }
    case 'serre': {
      const terre = mat('#5a3a22');
      const feuilles = mat('#3f7d2c', { roughness: 0.9 });
      for (const [x, z] of [[-6.4, -8.6], [6.4, -8.6], [-6.4, 8.6], [6.4, 8.6]]) {
        salle.add(pave(mat('#7a5a3a'), x - 0.6, 0, z - 0.6, x + 0.6, 0.5, z + 0.6), pave(terre, x - 0.55, 0.5, z - 0.55, x + 0.55, 0.52, z + 0.55));
        salle.add(maille(new THREE.CylinderGeometry(0.06, 0.09, 1.4), mat('#6b4a2a'), x, 1.2, z));
        salle.add(maille(new THREE.ConeGeometry(0.7, 1.8, 10), feuilles, x, 2.6, z));
        ajouterCol(x - 0.6, z - 0.6, x + 0.6, z + 0.6);
      }
      break;
    }
    case 'coffre': {
      bande(surface('acier', ['#3a4058', '#22263a'], 2 * P, hauteur, 1), 0.4, hauteur);
      bande(surface('damier', ['#ffd21f', '#1a1a1a'], 2 * P, 0.4, 5), 0, 0.4);
      // Porte de coffre ronde, scellée dans le mur droit.
      const porte = new THREE.Group();
      porte.position.set(L - 0.02, 2, -5);
      porte.rotation.y = -Math.PI / 2;
      const acier = mat('#a9b0bd', { metalness: 0.85, roughness: 0.3 });
      porte.add(maille(new THREE.CylinderGeometry(1.4, 1.4, 0.12, 48), acier, 0, 0, 0.06).rotateX(Math.PI / 2));
      porte.add(maille(new THREE.TorusGeometry(1.4, 0.1, 12, 48), mat('#6b7180', { metalness: 0.9, roughness: 0.3 }), 0, 0, 0.1));
      for (let k = 0; k < 3; k++) {
        const bras = maille(new THREE.BoxGeometry(1.4, 0.08, 0.08), acier, 0, 0, 0.22);
        bras.rotation.z = (k * Math.PI) / 3;
        porte.add(bras);
      }
      salle.add(porte);
      // Faisceaux de surveillance devant les fenêtres.
      for (const y of [0.5, 1.0]) salle.add(pave(lumineux('#ff3b3b', 1.2), -L, y - 0.01, -P + 0.9, L, y + 0.01, -P + 0.92));
      ajouterCol(-L, -P, L, -P + 0.95, 1.2);
      break;
    }
    case 'casino': {
      bande(surface('damas', ['#5a1424', '#7a2234'], 2 * P, hauteur - 1, 1.5), 1, hauteur);
      bande(mat('#3a0c14'), 0, 1);
      const or = mat('#d9a93a', { metalness: 0.8, roughness: 0.3 });
      for (const s of [-1, 1]) {
        salle.add(pave(or, s * L - s * 0.06, 0.98, -P, s * L, 1.06, P));
        salle.add(pave(lumineux(s < 0 ? '#ff4fd8' : '#29f0ff', 1.4), s * L - s * 0.08, hauteur - 0.55, -P, s * L, hauteur - 0.5, P));
      }
      // Lustres : couronnes dorées et globes lumineux.
      for (const z of [4, -4]) {
        const lustre = new THREE.Group();
        lustre.position.set(0, hauteur - 1.3, z);
        lustre.add(maille(new THREE.TorusGeometry(0.7, 0.04, 8, 32), or).rotateX(Math.PI / 2));
        lustre.add(maille(new THREE.CylinderGeometry(0.02, 0.02, 1.0), or, 0, 0.65, 0));
        for (let k = 0; k < 10; k++) {
          const a = (k / 10) * Math.PI * 2;
          lustre.add(maille(new THREE.SphereGeometry(0.08, 12, 8), lumineux('#ffe2a0', 1.5), Math.cos(a) * 0.7, 0.08, Math.sin(a) * 0.7));
        }
        lustre.add(maille(new THREE.SphereGeometry(0.16, 16, 12), lumineux('#fff0c8', 1.2), 0, -0.25, 0));
        salle.add(lustre);
      }
      // Rideaux rouges de part et d'autre des fenêtres.
      const rideau = mat('#8e1022', { roughness: 0.9 });
      for (const [x0, x1, , y1] of style.fenetres) {
        salle.add(pave(rideau, x0 - 0.55, 0, -P + 0.05, x0 - 0.1, y1 + 0.3, -P + 0.35), pave(rideau, x1 + 0.1, 0, -P + 0.05, x1 + 0.55, y1 + 0.3, -P + 0.35));
      }
      break;
    }
    default:
  }
}

/** Emplacements des socles (œuvres imaginées), face à l'entrée. */
function emplacements(n) {
  const quatre = [[-3.2, 1], [3.2, 1], [-3.2, -5], [3.2, -5]];
  if (n <= 1) return [[0, -3]];
  if (n === 2) return [[-3.2, -2], [3.2, -2]];
  if (n === 3) return [[-3.2, 0], [3.2, 0], [0, -6]];
  return [...quatre, [0, -7.4], [0, 4.5]].slice(0, n);
}

/** Cadres muraux des œuvres réelles, en alternant les murs gauche et droit. */
const placeCadre = (k) => [k % 2 ? 1 : -1, 3 - Math.floor(k / 2) * 6.5];

function lignes(c, texte, x, y, largeur, interligne) {
  const mots = String(texte).split(' ');
  let ligne = '';
  for (const mot of mots) {
    const essai = ligne ? `${ligne} ${mot}` : mot;
    if (c.measureText(essai).width > largeur && ligne) {
      c.fillText(ligne, x, y);
      y += interligne;
      ligne = mot;
    } else ligne = essai;
  }
  if (ligne) c.fillText(ligne, x, y);
  return y + interligne;
}

/** Œuvre réelle : cadre doré, panneau crème avec titre, année, « Fait réel » et source. */
function cadreReel(oeuvre, accent) {
  const toile = peindre(1024, 720, (c, l, h) => {
    c.fillStyle = '#f6f1e4';
    c.fillRect(0, 0, l, h);
    c.fillStyle = '#17181c';
    c.textAlign = 'left';
    c.textBaseline = 'top';
    c.font = 'bold 120px system-ui, sans-serif';
    c.fillText(String(oeuvre.annee ?? ''), 60, 50);
    c.fillStyle = accent;
    c.fillRect(60, 200, 300, 64);
    c.fillStyle = '#17181c';
    c.font = 'bold 40px system-ui, sans-serif';
    c.fillText('Fait réel', 80, 212);
    c.font = 'bold 56px system-ui, sans-serif';
    let y = lignes(c, oeuvre.titre, 60, 300, 900, 66);
    c.font = 'italic 36px system-ui, sans-serif';
    c.fillStyle = '#4a4540';
    lignes(c, `Source : ${oeuvre.source ?? 'à préciser'}`, 60, y + 30, 900, 44);
  });
  const g = new THREE.Group();
  const or = mat('#c9a24b', { metalness: 0.75, roughness: 0.3 });
  g.add(pave(or, -1, 0.95, -0.04, 1, 2.45, 0.04));
  const panneauReel = maille(new THREE.PlaneGeometry(1.84, 1.3), new THREE.MeshBasicMaterial({ map: enTexture(toile), toneMapped: false }), 0, 1.7, 0.045);
  g.add(panneauReel);
  return g;
}

/** Petit pupitre de cartel devant un socle (texte de la forme simple). */
function pupitre(oeuvre, z) {
  const affiche = panneau(
    [[oeuvre.titre, 'bold 54px'], [String(oeuvre.annee ?? ''), '46px'], [oeuvre.reel ? 'Fait réel' : 'Découverte imaginée', 'italic 40px']],
    { largeur: 1.2 },
  );
  affiche.position.set(0, 1.0, z);
  affiche.rotation.x = -0.6;
  return affiche;
}

/**
 * @param {object} donnees salle normalisée
 * @param {Map<string, THREE.Object3D>} [extraits] œuvres reprises d'un ancien GLB, par identifiant :
 *   objet centré au sol, face vers +Z, cartel éventuel compris
 */
export function construireSalleRemplacement(donnees, extraits = new Map()) {
  const palette = { ...PALETTE, ...donnees.palette };
  const style = STYLES[donnees.id] ?? STYLE_PAR_DEFAUT;
  const hauteur = style.hauteur;
  const salle = new THREE.Group();
  salle.name = 'salle_remplacement';
  salle.userData.ambiance = style.ambiance;

  const [motif, couleurs, densite] = style.sol;
  salle.add(pave(surface(motif, couleurs, 2 * L, 2 * P, densite), -L - M, -0.1, -P - M, L + M, 0, P + M, 'sol'));
  const mur = mat(style.murs ?? palette.mur, { roughness: 0.9 });
  // Murs visibles (le fond est percé de fenêtres) ; collisions : les boîtes pleines du gabarit.
  for (const [nom, minX, minY, minZ, maxX, , maxZ] of COQUE) {
    // Le mur d'entrée est avancé de 3 cm : sa face ne se confond pas avec celle du mur de la nef.
    const avance = nom.startsWith('Mur_entree') ? 0.03 : 0;
    if (nom !== 'Mur_fond') salle.add(pave(mur, minX, minY, minZ - avance, maxX, hauteur, maxZ, nom));
    if (minY < 1.75) salle.add(pave(mur, minX, minY, minZ, maxX, 3, maxZ, `col_${nom.toLowerCase()}`));
  }
  murDuFond(salle, style, mur, hauteur);
  plafond(salle, style, palette, mur, hauteur);
  decor(salle, style, palette, hauteur);

  const titre = panneau([[donnees.nom, 'bold 62px'], [donnees.theme ?? '', 'italic 40px']], {
    largeur: 3.6, fond: palette.plafond, encre: '#ffffff', bord: palette.accent,
  });
  titre.position.set(0, hauteur - 0.75, -P + 0.04);
  salle.add(titre);

  const reelles = donnees.oeuvres.filter((o) => o.reel);
  const imaginees = donnees.oeuvres.filter((o) => !o.reel);
  reelles.forEach((oeuvre, k) => {
    const [s, z] = placeCadre(k);
    const g = cadreReel(oeuvre, palette.accent);
    g.name = oeuvre.noeud ?? oeuvre.id;
    g.position.set(s * (L - 0.05), 0, z);
    g.rotation.y = -s * Math.PI / 2;
    salle.add(g);
  });

  const projecteurs = [];
  const socle = new THREE.BoxGeometry(1, 0.9, 1);
  emplacements(imaginees.length).forEach(([x, z], i) => {
    const oeuvre = imaginees[i];
    const repris = extraits.get(oeuvre.id);
    const place = new THREE.Group();
    place.position.set(x, 0, z);
    if (repris) {
      // Objet détaillé de l'ancien GLB, socle et cartel compris : collisions d'après son volume.
      place.add(repris);
      place.updateMatrixWorld(true);
      for (const partie of repris.children.flatMap((p) => p.children)) {
        const b = new THREE.Box3().setFromObject(partie);
        if (b.isEmpty()) continue;
        place.add(pave(mat('#000'), b.min.x - x, 0, b.min.z - z, b.max.x - x, Math.min(2, b.max.y), b.max.z - z, `col_${partie.name || 'oeuvre'}`));
      }
    } else {
      if (oeuvre.altSecours) oeuvre.alt = oeuvre.altSecours;
      const forme = (FORMES[oeuvre.forme] ?? FORMES.generique)();
      forme.name = oeuvre.noeud ?? oeuvre.id;
      forme.position.y = 0.9;
      place.add(maille(socle, mat(palette.socle), 0, 0.45, 0, `socle_${i}`), maille(socle, mur, 0, 0.45, 0, `col_socle_${i}`), forme);
      place.add(pupitre(oeuvre, 0.75));
    }
    salle.add(place);
    projecteurs.push([x, z]);
  });

  // Lumières : deux projecteurs à ombre et un troisième sur les premières œuvres, six plafonniers.
  projecteurs.slice(0, 3).forEach(([x, z], k) => {
    const spot = new THREE.SpotLight(style.lumiere, 45, 16, 0.42, 0.55);
    spot.position.set(x * 0.8, hauteur - 0.4, z + 3);
    spot.target.position.set(x, 1.1, z);
    spot.castShadow = k < 2;
    salle.add(spot, spot.target);
  });
  for (const x of [-3.6, 3.6]) {
    for (const z of [6, 0, -6]) {
      const plafonnier = new THREE.PointLight(style.lumiere, style.intensite, 14);
      plafonnier.position.set(x, hauteur - 0.8, z);
      salle.add(plafonnier);
    }
  }

  const depart = new THREE.Object3D();
  depart.name = 'depart_visiteur';
  depart.position.set(GABARIT.depart[0], 0, GABARIT.depart[1]);
  salle.add(depart);
  return salle;
}
