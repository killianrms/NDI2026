import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cleDecouverte, comparer, consigner, ecrireJournal, etatResultat, lireJournal, rejouer } from '../src/enquete/logique.js';
import { trouverSalle } from '../src/salles/registre.js';

const { fiches } = trouverSalle('hasards-heureux').enquete;

test('une seule incohérence : la batterie comptée deux fois', () => {
  assert.deepEqual(comparer(fiches), { initial: 3, corrige: 2, ecart: 1, doublons: [{ ref: 'F-03', de: 'F-02' }] });
  assert.deepEqual(rejouer(fiches).map((e) => [e.initial, e.corrige]), [[1, 1], [2, 2], [3, 2]]);
});

test('règle : accents, casse et traits d’union ignorés, pas l’année', () => {
  assert.equal(cleDecouverte({ titre: 'Été-Là', annee: 1 }), cleDecouverte({ titre: 'ete la', annee: 1 }));
  assert.notEqual(cleDecouverte({ titre: 'a', annee: 1 }), cleDecouverte({ titre: 'a', annee: 2 }));
});

test('décision : motif obligatoire, journal cumulatif, sources intactes', () => {
  const copie = structuredClone(fiches);
  assert.equal(consigner([], fiches, { choix: null, motif: 'x' }).champ, 'choix');
  assert.equal(consigner([], fiches, { choix: 'acceptee', motif: '  ' }).champ, 'motif');
  assert.deepEqual(etatResultat(fiches, []), { valeur: 3, statut: 'Non vérifié', resolu: false });
  const a = consigner([], fiches, { choix: 'a-verifier', motif: 'Source à revoir' }).journal;
  assert.equal(etatResultat(fiches, a).valeur, 3);
  assert.equal(etatResultat(fiches, a).statut, 'Anomalie à vérifier');
  const b = consigner(a, fiches, { choix: 'acceptee', motif: 'Même page citée' }).journal;
  assert.equal(b.length, 2);
  assert.deepEqual(etatResultat(fiches, b), { valeur: 2, statut: 'Corrigé', resolu: true });
  assert.deepEqual(fiches, copie);
});

test('stockage en panne ou corrompu : aucun plantage', () => {
  const panne = { getItem() { throw new Error(); }, setItem() { throw new Error(); } };
  assert.deepEqual(lireJournal('x', panne), []);
  assert.equal(ecrireJournal('x', [{ choix: 'acceptee' }], panne), false);
  assert.equal(lireJournal('x', panne).length, 1);
  assert.deepEqual(lireJournal('y', { getItem: () => '{oups' }), []);
});
