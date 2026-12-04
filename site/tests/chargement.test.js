import { test } from 'node:test';
import assert from 'node:assert/strict';
import { DELAI_BOUTON, DELAI_MAX, etatChargement } from '../src/trois/chargement.js';

const depart = { total: 6, hall: false, pretes: 0, echecs: 0, ecoule: 0 };
const etat = (e) => etatChargement({ ...depart, ...e });

test('chargement : progression d’après le hall et les salles', () => {
  assert.equal(etat({}).progression, 0);
  assert.equal(etat({ hall: true, pretes: 3 }).progression, 4 / 7);
  assert.equal(etat({ hall: true, pretes: 6 }).progression, 1);
});

test('chargement : fini quand le hall et toutes les salles sont rendus, échecs compris', () => {
  assert.ok(!etat({ hall: true, pretes: 5 }).fini);
  assert.ok(etat({ hall: true, pretes: 6 }).fini);
  assert.ok(etat({ hall: true, pretes: 5, echecs: 1 }).fini);
});

test('chargement : sorties de secours (bouton puis délai maximal)', () => {
  assert.ok(!etat({ hall: true, ecoule: DELAI_BOUTON - 1 }).bouton);
  assert.ok(etat({ hall: true, ecoule: DELAI_BOUTON }).bouton);
  assert.ok(etat({ hall: true, force: true }).fini);
  assert.ok(etat({ hall: true, ecoule: DELAI_MAX }).fini);
  assert.ok(!etat({ force: true, ecoule: DELAI_MAX }).fini);
});
