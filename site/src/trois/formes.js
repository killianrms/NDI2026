// Formes simples des œuvres des salles provisoires. Origine au centre du dessus du socle,
// face visible vers +Z, hauteur d'environ un mètre au maximum.
import * as THREE from 'three';

export function mat(couleur, options = {}) {
  return new THREE.MeshStandardMaterial({ color: couleur, roughness: 0.75, ...options });
}

export function maille(geometrie, materiau, x = 0, y = 0, z = 0, nom = '') {
  const m = new THREE.Mesh(geometrie, materiau);
  m.position.set(x, y, z);
  m.name = nom;
  return m;
}

const boite = (l, h, p) => new THREE.BoxGeometry(l, h, p);
const cylindre = (r1, r2, h, n = 24) => new THREE.CylinderGeometry(r1, r2, h, n);
const sphere = (r) => new THREE.SphereGeometry(r, 24, 16);
const cone = (r, h, n = 24) => new THREE.ConeGeometry(r, h, n);
const anneau = (r, e, arc = Math.PI * 2) => new THREE.TorusGeometry(r, e, 10, 40, arc);
const lumineux = (couleur) => mat(couleur, { emissive: couleur, emissiveIntensity: 0.7 });
const verre = (couleur, opacite) => mat(couleur, { transparent: true, opacity: opacite, roughness: 0.15, depthWrite: false });

function groupe(...enfants) {
  return new THREE.Group().add(...enfants);
}

function ajuster(m, { rotation, echelle } = {}) {
  if (rotation) m.rotation.set(...rotation);
  if (echelle) m.scale.set(...echelle);
  return m;
}

/** Tige reliant deux points. */
function tige(a, b, epaisseur, materiau) {
  const debut = new THREE.Vector3(...a);
  const sens = new THREE.Vector3(...b).sub(debut);
  const m = maille(cylindre(epaisseur, epaisseur, sens.length(), 8), materiau);
  m.position.copy(debut).addScaledVector(sens, 0.5);
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), sens.normalize());
  return m;
}

function vitrine(contenu) {
  const rouge = lumineux(0xff3b3b);
  return contenu.add(
    maille(boite(0.84, 0.95, 0.84), verre(0xbfe4ff, 0.12), 0, 0.48, 0),
    tige([-0.44, 0.2, 0.44], [0.44, 0.2, 0.44], 0.006, rouge),
    tige([-0.44, 0.78, 0.44], [0.44, 0.78, 0.44], 0.006, rouge),
  );
}

export const FORMES = {
  bouteille() {
    const plastique = verre(0x7fd4e8, 0.65);
    const g = groupe(
      maille(cylindre(0.2, 0.2, 0.55), plastique, 0, 0.28),
      maille(cylindre(0.07, 0.2, 0.18), plastique, 0, 0.645),
      maille(cylindre(0.08, 0.08, 0.07), mat(0xe8e0c8), 0, 0.77),
    );
    const bacterie = mat(0x5fd16a, { emissive: 0x1d5a24 });
    for (let i = 0; i < 18; i++) {
      const a = i * 2.4;
      g.add(maille(sphere(0.03 + (i % 3) * 0.015), bacterie, Math.cos(a) * 0.22, 0.05 + (i % 7) * 0.05, Math.sin(a) * 0.22));
    }
    return g;
  },
  batterie() {
    const g = groupe(
      maille(cylindre(0.26, 0.26, 0.62, 32), mat(0x8d97a8, { metalness: 0.6, roughness: 0.35 }), 0, 0.31),
      maille(cylindre(0.07, 0.07, 0.1), lumineux(0x4db8ff), 0, 0.67),
    );
    const sel = mat(0xffffff, { roughness: 0.3 });
    for (let i = 0; i < 12; i++) {
      const a = (i / 12) * Math.PI * 2;
      const cristal = maille(new THREE.OctahedronGeometry(0.035 + (i % 3) * 0.012), sel, Math.cos(a) * 0.18, 0.65, Math.sin(a) * 0.18);
      g.add(ajuster(cristal, { rotation: [i, i * 0.7, 0] }));
    }
    return g;
  },
  implant_polyglotte() {
    const peau = mat(0xf0eeea);
    return groupe(
      maille(cylindre(0.09, 0.14, 0.18), peau, 0, 0.09),
      ajuster(maille(sphere(0.24), peau, 0, 0.4), { echelle: [0.9, 1.15, 1] }),
      maille(boite(0.05, 0.09, 0.07), lumineux(0xd9a520), 0.215, 0.38, 0.06),
      ...[[0xe5484d, -0.34, 0.72], [0xf5c518, 0.1, 0.86], [0x3b82f6, 0.36, 0.62]].flatMap(([c, x, y]) => [
        ajuster(maille(sphere(0.11), mat(c), x, y, 0.08), { echelle: [1.2, 0.85, 0.45] }),
        ajuster(maille(cone(0.03, 0.09), mat(c), x * 0.82, y - 0.11, 0.08), { rotation: [0, 0, Math.PI] }),
      ]),
    );
  },
  feuille() {
    const vert = mat(0x3fae55, { side: THREE.DoubleSide });
    const argent = mat(0xdfe6ea, { metalness: 0.7, roughness: 0.3 });
    const g = groupe(
      maille(cylindre(0.025, 0.035, 0.3), vert, 0, 0.15),
      ajuster(maille(sphere(0.3), vert, 0, 0.52), { echelle: [0.85, 1, 0.12] }),
      tige([0, 0.25, 0.05], [0, 0.8, 0.05], 0.009, argent),
      maille(sphere(0.09), lumineux(0xffd23f), 0.3, 0.95, 0),
    );
    for (const y of [0.38, 0.52, 0.66]) {
      g.add(tige([0, y, 0.05], [-0.17, y + 0.1, 0.045], 0.006, argent), tige([0, y, 0.05], [0.17, y + 0.1, 0.045], 0.006, argent));
    }
    for (let i = 0; i < 5; i++) g.add(maille(sphere(0.022 + i * 0.006), verre(0xd8f6ff, 0.7), -0.33 - (i % 2) * 0.07, 0.4 + i * 0.12));
    return g;
  },
  seringue() {
    const metal = mat(0xcfd6dd, { metalness: 0.8, roughness: 0.25 });
    const blanc = mat(0xf4f4f4);
    const s = groupe(
      maille(cylindre(0.11, 0.11, 0.52), verre(0xdff3ff, 0.3), 0, 0),
      maille(cylindre(0.085, 0.085, 0.34), lumineux(0x2f7fe0), 0, -0.07),
      maille(cylindre(0.13, 0.13, 0.025), blanc, 0, 0.27),
      maille(cylindre(0.025, 0.025, 0.2), blanc, 0, 0.37),
      maille(cylindre(0.09, 0.09, 0.03), blanc, 0, 0.48),
      maille(cylindre(0.035, 0.06, 0.08), metal, 0, -0.3),
      maille(cylindre(0.008, 0.008, 0.24, 8), metal, 0, -0.45),
    );
    s.rotation.z = -0.85;
    s.position.y = 0.52;
    return groupe(s, maille(boite(0.3, 0.05, 0.2), metal, 0, 0.025), tige([0, 0.05, -0.12], [0, 0.5, -0.12], 0.015, metal));
  },
  memoire() {
    const or = mat(0xd9a520, { metalness: 0.7, roughness: 0.3 });
    const rose = mat(0xe88fa8);
    const g = groupe(maille(boite(0.44, 0.07, 0.44), mat(0x1d2230), 0, 0.08));
    for (let i = -3; i <= 3; i++) {
      g.add(
        maille(boite(0.03, 0.02, 0.09), or, i * 0.055, 0.07, 0.26),
        maille(boite(0.03, 0.02, 0.09), or, i * 0.055, 0.07, -0.26),
        maille(boite(0.09, 0.02, 0.03), or, 0.26, 0.07, i * 0.055),
        maille(boite(0.09, 0.02, 0.03), or, -0.26, 0.07, i * 0.055),
      );
    }
    for (const cote of [-1, 1]) {
      g.add(ajuster(maille(sphere(0.17), rose, cote * 0.1, 0.55), { echelle: [0.72, 0.9, 1.1] }));
      for (let i = 0; i < 7; i++) {
        g.add(maille(sphere(0.055), rose, cote * (0.13 + (i % 2) * 0.05), 0.46 + (i % 3) * 0.09, -0.12 + i * 0.04));
      }
    }
    g.add(tige([0, 0.12, 0], [0, 0.42, 0], 0.012, lumineux(0x7ce6d6)));
    return g;
  },
  chaussettes() {
    const orange = mat(0xf08232);
    const blanc = mat(0xffffff);
    const chaussette = (sens) => {
      const s = groupe(
        maille(cylindre(0.085, 0.085, 0.48), orange, 0, 0.35),
        ajuster(maille(new THREE.CapsuleGeometry(0.09, 0.17, 6, 16), orange, 0.09, 0.1), { rotation: [0, 0, Math.PI / 2] }),
        maille(cylindre(0.09, 0.09, 0.05), blanc, 0, 0.57),
        maille(cylindre(0.09, 0.09, 0.04), blanc, 0, 0.46),
        maille(cylindre(0.09, 0.09, 0.04), blanc, 0, 0.36),
      );
      s.position.x = -sens * 0.29;
      if (sens < 0) s.rotation.y = Math.PI;
      return s;
    };
    return groupe(chaussette(1), chaussette(-1), maille(anneau(0.1, 0.018), lumineux(0x57e389), 0, 0.5));
  },
  parapluie() {
    const noir = mat(0x16161a);
    const g = groupe(
      maille(cylindre(0.022, 0.022, 0.46), noir, 0, 0.33),
      ajuster(maille(anneau(0.07, 0.022, Math.PI), noir, 0.07, 0.1), { rotation: [0, 0, Math.PI] }),
      ajuster(maille(anneau(0.08, 0.016), mat(0xcfd6dd, { metalness: 0.8, roughness: 0.25 }), 0, 0.57), { rotation: [Math.PI / 2, 0, 0] }),
      maille(new THREE.SphereGeometry(0.4, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2), verre(0x8fd8ff, 0.4), 0, 0.58),
    );
    for (let i = 0; i < 9; i++) {
      const a = (i / 9) * Math.PI * 2;
      g.add(ajuster(maille(sphere(0.022), lumineux(0x3b82f6), Math.cos(a) * 0.45, 0.55 + (i % 3) * 0.17, Math.sin(a) * 0.3), { echelle: [1, 1.7, 1] }));
    }
    return g;
  },
  brique() {
    const rouge = mat(0xb4513a);
    const vert = mat(0x62c46a);
    const g = groupe(
      maille(boite(0.56, 0.17, 0.26), rouge, -0.04, 0.085),
      maille(boite(0.56, 0.17, 0.26), rouge, 0.06, 0.265),
      maille(boite(0.56, 0.17, 0.26), rouge, -0.04, 0.445),
    );
    for (const [x, h] of [[-0.2, 0.2], [0, 0.32], [0.16, 0.15]]) {
      g.add(
        tige([x, 0.53, 0], [x, 0.53 + h, 0], 0.012, vert),
        ajuster(maille(sphere(0.06), vert, x - 0.05, 0.53 + h), { echelle: [1, 0.35, 0.6], rotation: [0, 0, -0.5] }),
        ajuster(maille(sphere(0.06), vert, x + 0.05, 0.53 + h), { echelle: [1, 0.35, 0.6], rotation: [0, 0, 0.5] }),
      );
    }
    return g;
  },
  chat() {
    const gris = mat(0x8b8f99);
    const g = groupe(
      ajuster(maille(sphere(0.2), gris, 0, 0.23), { echelle: [0.95, 1.15, 0.9] }),
      maille(sphere(0.15), gris, 0, 0.55, 0.03),
      tige([0.14, 0.08, -0.1], [0.34, 0.2, -0.1], 0.035, gris),
      tige([0.34, 0.2, -0.1], [0.33, 0.52, -0.1], 0.03, gris),
      ajuster(maille(anneau(0.115, 0.018), mat(0xc0392b), 0, 0.43, 0.03), { rotation: [Math.PI / 2, 0, 0] }),
      maille(boite(0.07, 0.06, 0.04), lumineux(0x57e389), 0, 0.41, 0.17),
      ajuster(maille(sphere(0.12), lumineux(0xf4f4f4), -0.33, 0.82, 0), { echelle: [1.25, 0.8, 0.4] }),
    );
    for (const c of [-1, 1]) {
      g.add(
        ajuster(maille(cone(0.058, 0.12, 12), gris, c * 0.09, 0.7, 0.02), { rotation: [0, 0, -c * 0.3] }),
        maille(sphere(0.024), lumineux(0x57e389), c * 0.055, 0.58, 0.165),
        maille(sphere(0.055), gris, c * 0.09, 0.045, 0.15),
      );
    }
    return g;
  },
  reseau() {
    const cable = lumineux(0xffd23f);
    const g = groupe(maille(cylindre(0.05, 0.07, 0.22), cable, 0, 0.11));
    for (const [x, z] of [[-0.29, -0.24], [0.29, -0.24], [-0.29, 0.24], [0.29, 0.24]]) {
      g.add(
        maille(boite(0.2, 0.17, 0.18), mat(0xf2e3c6), x, 0.085, z),
        ajuster(maille(cone(0.17, 0.14, 4), mat(0xa8452f), x, 0.24, z), { rotation: [0, Math.PI / 4, 0] }),
        ajuster(maille(boite(0.13, 0.012, 0.11), mat(0x2457c5, { metalness: 0.5, roughness: 0.2 }), x, 0.26, z + 0.075), { rotation: [0.86, 0, 0] }),
        tige([x, 0.03, z], [0, 0.18, 0], 0.012, cable),
      );
    }
    return g;
  },
  encyclopedie() {
    const brun = mat(0x7a4a2a);
    const page = mat(0xf7f1df);
    const bleu = lumineux(0x4fd6ff);
    const g = new THREE.Group();
    for (const c of [-1, 1]) {
      g.add(
        ajuster(maille(boite(0.38, 0.03, 0.46), brun, c * 0.19, 0.06, 0), { rotation: [0, 0, c * 0.2] }),
        ajuster(maille(boite(0.35, 0.05, 0.42), page, c * 0.175, 0.1, 0), { rotation: [0, 0, c * 0.2] }),
      );
    }
    g.add(maille(new THREE.SphereGeometry(0.2, 14, 10), mat(0x4fd6ff, { wireframe: true, emissive: 0x2aa8d0 }), 0, 0.55));
    g.add(ajuster(maille(anneau(0.28, 0.008), bleu, 0, 0.55), { rotation: [Math.PI / 2.4, 0.2, 0] }));
    return g;
  },
  foret() {
    const tronc = mat(0x6b4426);
    const g = groupe(ajuster(maille(sphere(0.42), mat(0x5a3d28), 0, 0), { echelle: [1, 0.22, 0.85] }));
    [[-0.25, -0.1, 0.5], [0, -0.18, 0.72], [0.24, -0.06, 0.4], [-0.1, 0.14, 0.32], [0.13, 0.16, 0.25]].forEach(([x, z, h], i) => {
      g.add(
        maille(cylindre(0.018, 0.028, h * 0.5, 8), tronc, x, 0.05 + h * 0.25, z),
        maille(cone(0.07 + h * 0.1, h * 0.65), mat(i % 2 ? 0x2f8f46 : 0x57b455), x, 0.05 + h * 0.75, z),
      );
    });
    g.add(
      tige([0.36, 0.05, 0.22], [0.42, 0.42, 0.22], 0.014, tronc),
      maille(boite(0.09, 0.11, 0.02), mat(0xb8c0c8, { metalness: 0.7, roughness: 0.3 }), 0.355, 0.04, 0.22),
    );
    return g;
  },
  lien_neuronal() {
    const or = lumineux(0xe0b04a);
    const g = groupe(
      ajuster(maille(sphere(0.27), mat(0x2a1f3d), 0, 0.06), { echelle: [1, 0.28, 1] }),
      maille(cylindre(0.17, 0.17, 0.06, 40), mat(0xd7dde5, { metalness: 0.85, roughness: 0.2 }), 0, 0.52),
      maille(cylindre(0.06, 0.06, 0.075), lumineux(0x4db8ff), 0, 0.52),
    );
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2;
      g.add(tige([Math.cos(a) * 0.11, 0.49, Math.sin(a) * 0.11], [Math.cos(a) * 0.22, 0.12, Math.sin(a) * 0.22], 0.005, or));
    }
    return vitrine(g);
  },
  passeport() {
    const or = lumineux(0xe0b04a);
    return vitrine(groupe(
      maille(boite(0.4, 0.55, 0.06), mat(0x9c3b27), 0, 0.37, -0.1),
      maille(boite(0.36, 0.51, 0.065), mat(0xf3ead2), 0.012, 0.37, -0.115),
      maille(anneau(0.11, 0.012), or, 0, 0.42, -0.062),
      maille(cylindre(0.065, 0.065, 0.015), lumineux(0xe8682c), 0, 0.42, -0.066).rotateX(Math.PI / 2),
      maille(boite(0.22, 0.022, 0.01), or, 0, 0.21, -0.064),
      maille(sphere(0.1), mat(0xc1552e), 0.2, 0.11, 0.2),
    ));
  },
  // Casino du Futur : chaque texte alternatif est dans contenus.js (CASINO_FUTUR).
  bandit_manchot() {
    const or = mat(0xd9a93a, { metalness: 0.7, roughness: 0.3 });
    const g = groupe(
      maille(boite(0.6, 0.85, 0.45), mat(0xb3162b, { roughness: 0.4 }), 0, 0.43),
      maille(boite(0.5, 0.26, 0.02), mat(0x111116), 0, 0.56, 0.225),
      maille(boite(0.66, 0.05, 0.5), or, 0, 0.87),
      ajuster(maille(boite(0.62, 0.03, 0.42), lumineux(0x2d5fd6), 0, 0.97), { rotation: [-0.35, 0, 0] }),
      tige([0, 0.89, -0.18], [0, 0.97, -0.05], 0.015, or),
      tige([0.31, 0.5, 0], [0.42, 0.85, 0], 0.02, or),
      maille(sphere(0.06), lumineux(0xe02020), 0.42, 0.88, 0),
    );
    const symboles = [lumineux(0xffd21f), lumineux(0xd81b2a), lumineux(0xe0b04a)];
    [-0.16, 0, 0.16].forEach((x, i) => {
      g.add(maille(boite(0.13, 0.2, 0.01), mat(0xf4f1ea), x, 0.56, 0.232));
      const s = i === 0 ? sphere(0.045) : i === 1 ? sphere(0.035) : boite(0.05, 0.09, 0.01);
      g.add(maille(s, symboles[i], x, 0.56, 0.245));
    });
    return g;
  },
  poker() {
    const g = groupe(
      maille(cylindre(0.08, 0.12, 0.5), mat(0x3b2416), 0, 0.25),
      maille(cylindre(0.45, 0.45, 0.06, 40), mat(0x5a3a22, { roughness: 0.5 }), 0, 0.53),
      maille(cylindre(0.4, 0.4, 0.065, 40), mat(0x1f6b3a, { roughness: 0.95 }), 0, 0.535),
      ajuster(maille(boite(0.5, 0.28, 0.02), lumineux(0x3aa0ff), 0, 1.05, -0.05), { rotation: [-0.2, 0, 0] }),
      tige([0, 0.57, -0.05], [0, 0.9, -0.05], 0.01, mat(0x9aa3ad, { metalness: 0.8 })),
    );
    for (const x of [-0.1, 0.1]) g.add(ajuster(maille(boite(0.12, 0.005, 0.17), mat(0xf7f5ef), x, 0.57, 0.18), { rotation: [0, x * 1.5, 0] }));
    [[-0.25, 0xc62828], [0.25, 0x1e5bd6]].forEach(([x, c]) => {
      for (let k = 0; k < 4; k++) g.add(maille(cylindre(0.05, 0.05, 0.015), mat(c), x, 0.575 + k * 0.016, 0.05));
    });
    return g;
  },
  roulette() {
    const g = groupe(
      maille(cylindre(0.1, 0.14, 0.45), mat(0x2b1a12), 0, 0.22),
      maille(cylindre(0.46, 0.42, 0.12, 48), mat(0x3e2616, { roughness: 0.45 }), 0, 0.5),
    );
    const couleurs = [0xffd21f, 0x9aa1ab, 0x2f7de0];
    for (let k = 0; k < 12; k++) {
      const secteur = new THREE.CylinderGeometry(0.36, 0.36, 0.02, 8, 1, false, (k * Math.PI) / 6, Math.PI / 6);
      g.add(maille(secteur, mat(couleurs[k % 3], { roughness: 0.4 }), 0, 0.57));
    }
    g.add(
      maille(cylindre(0.06, 0.08, 0.08), mat(0xd9a93a, { metalness: 0.7, roughness: 0.3 }), 0, 0.61),
      maille(sphere(0.03), mat(0xffffff, { roughness: 0.2 }), 0.25, 0.6, 0.05),
      ajuster(maille(sphere(0.14), mat(0xffffff), 0.25, 1.05, 0.05), { echelle: [1.5, 0.7, 1] }),
      ajuster(maille(sphere(0.1), mat(0xffffff), 0.12, 1.07, 0.05), { echelle: [1.3, 0.8, 1] }),
    );
    return g;
  },
  blackjack() {
    const carte = (x, a) => ajuster(maille(boite(0.32, 0.46, 0.01), mat(0xf7f5ef, { roughness: 0.4 }), x, 0.3, 0), { rotation: [0, 0, a] });
    const violet = lumineux(0xa55cff);
    const g = groupe(carte(-0.2, 0.08), carte(0.2, -0.08));
    g.add(maille(new THREE.CircleGeometry(0.07, 3), mat(0x111111), -0.2, 0.34, 0.006));
    g.add(maille(sphere(0.05), mat(0x111111), -0.2, 0.28, 0.006));
    for (const d of [-0.04, 0.05]) {
      const bord = new THREE.EdgesGeometry(new THREE.BoxGeometry(0.32, 0.46, 0.01));
      const ligne = new THREE.LineSegments(bord, new THREE.LineBasicMaterial({ color: 0xc58cff }));
      ligne.position.set(0.2 + d, 0.3 + d * 0.6, 0.03);
      ligne.rotation.z = -0.08 + d;
      g.add(ligne);
    }
    g.add(maille(boite(0.3, 0.02, 0.01), violet, 0.2, 0.3, 0.008));
    return g;
  },
  piece() {
    const or = mat(0xe0b04a, { metalness: 0.85, roughness: 0.25 });
    return groupe(
      maille(cylindre(0.32, 0.36, 0.08, 32), mat(0xb5442a, { roughness: 1 }), 0, 0.04),
      maille(cylindre(0.2, 0.2, 0.04, 40), or, 0, 0.55).rotateX(Math.PI / 2),
      maille(anneau(0.12, 0.008), lumineux(0xffd27a), 0, 0.55, 0.025),
      maille(anneau(0.34, 0.012), lumineux(0xff8a3a), 0, 0.55, 0).rotateX(Math.PI / 2.4),
    );
  },
  generique() {
    return groupe(maille(new THREE.IcosahedronGeometry(0.3), mat(0xe0b04a, { metalness: 0.4 }), 0, 0.35));
  },
};
