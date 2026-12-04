import assert from 'node:assert/strict';
import { test } from 'node:test';
import { REPLIQUES_CLIPPY, conseiller, normaliserPreferences, palierChrono, peutIntervenir, repliqueClippy } from '../src/mascotte/logique.js';

test('préférences par défaut et valeurs invalides', () => {
  assert.deepEqual(normaliserPreferences(null), { reduit: false, silence: false, frequence: 'parfois' });
  assert.equal(normaliserPreferences(null, { petitEcran: true }).reduit, true);
  assert.equal(normaliserPreferences({ frequence: 'toString', reduit: 'oui' }).frequence, 'parfois');
});

test('silence et fréquence', () => {
  const p = normaliserPreferences({ frequence: 'rarement' });
  assert.equal(peutIntervenir(p, -Infinity, 0), true);
  assert.equal(peutIntervenir(p, 0, 60_000), false);
  assert.equal(peutIntervenir(p, 0, 60_000, true), true);
  assert.equal(peutIntervenir({ ...p, frequence: 'souvent' }, 0, 60_000), true);
  assert.equal(peutIntervenir({ ...p, silence: true }, -Infinity, 0, true), false);
});

test('paliers du chrono', () => {
  assert.deepEqual([301, 300, 61, 60, 1, 0].map(palierChrono), [null, 'cinq', 'cinq', 'une', 'une', null]);
});

test('conseils distincts selon la situation, avec des actions utiles', () => {
  const cas = ['accueil', 'menu', 'salle', '3d', 'immobile', 'coince', 'fiche', 'chrono', 'enquete', 'fin'];
  assert.equal(new Set(cas.map((s) => conseiller(s, {}).texte)).size, cas.length);
  assert.deepEqual(conseiller('accueil', { webgl: false }).actions.map((a) => a.id), ['accessible']);
  assert.deepEqual(conseiller('coince').actions.map((a) => a.id), ['depart', 'oeuvre']);
  assert.ok(conseiller('fiche', { anomalie: true, suspecte: true }).actions.some((a) => a.id === 'enquete'));
});

test('mode Clippy : choisi et mémorisé, il ignore le silence et n’attend jamais', () => {
  const p = normaliserPreferences({ frequence: 'clippy', silence: true });
  assert.equal(p.frequence, 'clippy');
  assert.equal(peutIntervenir(p, 0, 1), true);
  assert.equal(peutIntervenir({ ...p, frequence: 'parfois' }, 0, 1), false);
  assert.equal(repliqueClippy(REPLIQUES_CLIPPY.length), REPLIQUES_CLIPPY[0]);
  assert.equal(repliqueClippy(-1), REPLIQUES_CLIPPY.at(-1));
});
