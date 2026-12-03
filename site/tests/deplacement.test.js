import { test } from 'node:test';
import assert from 'node:assert/strict';
import { REGLAGES, avancerCorps, creerCorps, obstaclesA } from '../src/trois/deplacement.js';
import { creerSols } from '../src/trois/sols.js';

const DT = 1 / 60;
const simuler = (corps, entree, secondes, monde) => {
  const evenements = [];
  for (let t = 0; t < secondes; t += DT) evenements.push(avancerCorps(corps, entree, DT, monde));
  return evenements;
};
// Pavé horizontal (deux triangles) à la hauteur y.
const dalle = (minX, minZ, maxX, maxZ, y) => [
  [[minX, y, minZ], [minX, y, maxZ], [maxX, y, maxZ]],
  [[minX, y, minZ], [maxX, y, maxZ], [maxX, y, minZ]],
];
// Rampe montant de y0 (x = minX) à y1 (x = maxX).
const rampe = (minX, maxX, minZ, maxZ, y0, y1) => [
  [[minX, y0, minZ], [minX, y0, maxZ], [maxX, y1, maxZ]],
  [[minX, y0, minZ], [maxX, y1, maxZ], [maxX, y1, minZ]],
];
const VIDE = { obstacles: [] };

test('accélère progressivement puis freine', () => {
  const c = creerCorps(0, 0);
  avancerCorps(c, { dx: 0, dz: -1 }, DT, VIDE);
  assert.ok(Math.hypot(c.vx, c.vz) < REGLAGES.marche / 2, 'pas de vitesse maximale immédiate');
  simuler(c, { dx: 0, dz: -1 }, 1, VIDE);
  assert.ok(Math.abs(Math.hypot(c.vx, c.vz) - REGLAGES.marche) < 0.05);
  simuler(c, { dx: 0, dz: 0 }, 0.05, VIDE);
  assert.ok(Math.hypot(c.vx, c.vz) > 0.1, 'freinage progressif');
  simuler(c, { dx: 0, dz: 0 }, 0.5, VIDE);
  assert.equal(Math.hypot(c.vx, c.vz), 0);
});

test('la course va plus vite que la marche', () => {
  const c = creerCorps(0, 0);
  simuler(c, { dx: 1, dz: 0, course: true }, 1.5, VIDE);
  assert.ok(Math.abs(c.vx - REGLAGES.course) < 0.05);
});

test('saut : décolle, retombe au sol, un seul saut en l’air', () => {
  const c = creerCorps(0, 0);
  avancerCorps(c, { dx: 0, dz: 0, saut: true }, DT, VIDE);
  assert.equal(c.auSol, false);
  let max = 0;
  let atterri = false;
  for (let i = 0; i < 120; i++) {
    const e = avancerCorps(c, { dx: 0, dz: 0, saut: true }, DT, VIDE);
    max = Math.max(max, c.y);
    if (e.atterri) {
      atterri = true;
      break;
    }
  }
  assert.ok(atterri);
  assert.ok(max > 0.5 && max < 0.8, `hauteur ${max}`);
  assert.equal(c.y, 0);
});

test('monte une marche de 0,3 m, bloqué par 0,5 m', () => {
  const sols = creerSols([...dalle(1, -2, 3, 2, 0.3), ...dalle(1, 3, 3, 7, 0.5)]);
  const a = creerCorps(0, 0);
  simuler(a, { dx: 1, dz: 0 }, 1, { obstacles: [], sols });
  assert.ok(a.x > 1.5 && Math.abs(a.y - 0.3) < 1e-9, `x=${a.x} y=${a.y}`);
  const b = creerCorps(0, 5);
  simuler(b, { dx: 1, dz: 0 }, 1, { obstacles: [], sols });
  assert.ok(b.x < 1 && b.y === 0, `x=${b.x} y=${b.y}`);
});

test('escalier puis mezzanine, et redescente collée à la rampe', () => {
  const marches = [];
  for (let i = 0; i < 10; i++) marches.push(...dalle(1 + i * 0.3, -1, 1.3 + i * 0.3, 1, (i + 1) * 0.3));
  const sols = creerSols([...marches, ...dalle(4, -1, 8, 1, 3), ...rampe(8, 14, -1, 1, 3, 0).map((t) => t)]);
  const c = creerCorps(0, 0);
  simuler(c, { dx: 1, dz: 0 }, 2.5, { obstacles: [], sols });
  assert.ok(Math.abs(c.y - 3) < 1e-9 && c.x > 4, `x=${c.x} y=${c.y}`);
  // Descente de la rampe : jamais en l'air, jamais sous la surface.
  for (let i = 0; i < 200 && c.x < 13.5; i++) {
    avancerCorps(c, { dx: 1, dz: 0 }, DT, { obstacles: [], sols });
    if (c.x > 8.2 && c.x < 13.8) {
      const attendu = 3 * (1 - (c.x - 8) / 6);
      assert.ok(c.y >= attendu - 1e-6, `sous la rampe en x=${c.x}`);
      assert.ok(c.auSol, `décollé en x=${c.x}`);
    }
  }
});

test('une chute rapide ne traverse pas une dalle fine', () => {
  const sols = creerSols(dalle(-2, -2, 2, 2, 1));
  const c = creerCorps(0, 0, 6);
  c.auSol = false;
  c.vy = -40;
  for (let i = 0; i < 30; i++) avancerCorps(c, { dx: 0, dz: 0 }, 0.1, { obstacles: [], sols });
  assert.equal(c.y, 1);
});

test('les obstacles col_* dépendent du niveau des pieds', () => {
  const rampeHaute = Object.assign([[0, 0], [1, 0], [1, 1], [0, 1]], { bas: 3, haut: 4 });
  const mur = [[0, 0], [1, 0], [1, 1]];
  assert.deepEqual(obstaclesA([rampeHaute, mur], 0), [mur]);
  assert.deepEqual(obstaclesA([rampeHaute, mur], 3), [rampeHaute, mur]);
});
