import assert from 'node:assert/strict';
import { test } from 'node:test';
import { franchit, normaleVers } from '../src/trois/passages.js';

const porte = { x: 6, z: -4, nx: -1, nz: 0, demiLargeur: 0.7 };

test('on franchit une porte en avançant vers elle, de près et en face', () => {
  assert.equal(franchit(porte, [5.5, -4], [0.05, 0]), true);
  assert.equal(franchit(porte, [5.5, -4], [0.05, 0.05]), true);
  assert.equal(franchit(porte, [4.5, -4], [0.05, 0]), false, 'trop loin');
  assert.equal(franchit(porte, [5.5, -2.8], [0.05, 0]), false, 'à côté');
  assert.equal(franchit(porte, [5.5, -4], [-0.05, 0]), false, 'en s’éloignant');
  assert.equal(franchit(porte, [5.5, -4], [0.002, 0.05]), false, 'en longeant le mur');
  assert.equal(franchit(porte, [5.5, -4], [0, 0]), false, 'immobile');
});

test('normale d’axe vers l’intérieur', () => {
  assert.deepEqual(normaleVers([6, -4]), [-1, 0]);
  assert.deepEqual(normaleVers([-3, 6]), [0, -1]);
});
