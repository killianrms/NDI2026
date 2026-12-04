import { test } from 'node:test';
import assert from 'node:assert/strict';
import { ambianceDe, creerAmbiance, JOUR, NUIT } from '../src/trois/ambiance.js';
import { DUREE, doitEveiller, phases, memoireOs } from '../src/trois/eveil.js';
import { Object3D } from 'three';

const stockage = (valeur = null) => ({ getItem: () => valeur, setItem() {} });

test('éveil : seulement par le hall, une fois par session, pour la statue', () => {
  assert.ok(doitEveiller({ depart: 'hall', stockage: stockage() }));
  assert.ok(!doitEveiller({ depart: 'hall', stockage: stockage('vu') }));
  assert.ok(!doitEveiller({ depart: 'salle-forte', stockage: stockage() }));
  assert.ok(!doitEveiller({ depart: 'hall', memoire: { id: 'hall' }, stockage: stockage() }));
  assert.ok(!doitEveiller({ depart: 'hall', statue: false, stockage: stockage() }));
  assert.ok(doitEveiller({ depart: 'salle-forte', recherche: '?eveil=1', stockage: stockage('vu') }));
  assert.ok(!doitEveiller({ depart: 'hall', recherche: '?eveil=0', stockage: stockage() }));
});

test('éveil : jour, nuit, tremblement, descente, puis la main au visiteur', () => {
  assert.ok(DUREE >= 15 && DUREE <= 20);
  assert.equal(phases(0).nuit, 0);
  assert.equal(phases(0).tremble, 0);
  assert.equal(phases(0).statue, 1);
  assert.equal(phases(8).nuit, 1);
  assert.ok(phases(11).tremble > phases(8).tremble);
  assert.equal(phases(14.5).statue, 0);
  assert.ok(phases(14.5).descente > 0 && phases(14.5).descente < 1);
  const fin = phases(DUREE);
  assert.equal(fin.descente, 1);
  assert.equal(fin.jeu, 1);
  assert.equal(fin.tremble, 0);
  for (let t = 0; t <= DUREE; t += 0.25) {
    for (const [nom, v] of Object.entries(phases(t))) if (typeof v === 'number') assert.ok(v >= 0 && v <= 1, `${nom} à ${t} s`);
  }
});

test('ambiance : 0 jour, 1 nuit, valeur bornée et appliquée au rendu', () => {
  assert.deepEqual(ambianceDe(0), JOUR);
  assert.deepEqual(ambianceDe(1), NUIT);
  assert.deepEqual(ambianceDe(7), NUIT);
  const teinte = [];
  const rendu = { ambiance: { exposition: 1, teinte: { value: { set: (...v) => teinte.splice(0, 3, ...v) } } } };
  const a = creerAmbiance(rendu);
  let vu = null;
  a.surChangement((n) => (vu = n));
  a.definirAmbiance(1);
  assert.equal(a.nuit(), 1);
  assert.equal(vu, 1);
  assert.equal(rendu.ambiance.exposition, NUIT.exposition);
  assert.deepEqual(teinte, NUIT.teinte);
});

test('les rotations de l’éveil ne s’accumulent pas d’une image à l’autre', () => {
  const os = new Object3D();
  const memoire = memoireOs([os, undefined]);
  for (let image = 0; image < 100; image++) {
    memoire.rendre(); // le moteur d’animation ne réécrit rien ici
    memoire.retenir();
    os.rotateY(0.25);
  }
  assert.ok(Math.abs(os.rotation.y - 0.25) < 1e-6);
  memoire.rendre();
  assert.equal(os.rotation.y, 0);
});
