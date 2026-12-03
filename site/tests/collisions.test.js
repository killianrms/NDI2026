import assert from 'node:assert/strict';
import { test } from 'node:test';
import { deplacer, enveloppeConvexe } from '../src/trois/collisions.js';

const mur = enveloppeConvexe([[-5, -1], [5, -1], [5, -0.9], [-5, -0.9], [0, -0.95]]);

test('un mur fin arrête le visiteur, même avec un grand pas', () => {
  const [, z] = deplacer([0, 0], [0, -4], [mur]);
  assert.ok(Math.abs(z - -0.6) < 1e-6, String(z));
});

test('glissement le long du mur', () => {
  const [x, z] = deplacer([0, -0.5], [1, -1], [mur]);
  assert.ok(x > 0.9);
  assert.ok(Math.abs(z - -0.6) < 1e-6);
});

test('un visiteur placé dans un obstacle en est sorti par le bord le plus proche', () => {
  const bloc = enveloppeConvexe([[-1, -1], [1, -1], [1, 1], [-1, 1]]);
  const [x, z] = deplacer([0.9, 0], [0, 0], [bloc]);
  assert.ok(Math.abs(x - 1.3) < 1e-6 && Math.abs(z) < 1e-6, `${x} ${z}`);
});

test('limites de la salle', () => {
  const [x] = deplacer([0, 0], [100, 0], [], { limites: { minX: -2, maxX: 2, minZ: -2, maxZ: 2 } });
  assert.ok(Math.abs(x - 1.7) < 1e-9);
});
