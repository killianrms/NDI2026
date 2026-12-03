import assert from 'node:assert/strict';
import { test } from 'node:test';
import { cleDecouverte, comparer, consigner, ecrireJournal, etatResultat, lireJournal, rejouer } from '../src/enquete/logique.js';
import { trouverSalle } from '../src/salles/registre.js';

const { fiches } = trouverSalle('hasards-heureux').enquete;

test('une seule incohérence : la batterie comptée deux fois', () => {
  assert.deepEqual(comparer(fiches), { initial: 5, corrige: 4, ecart: 1, doublons: [{ ref: 'F-05', de: 'F-04' }] });
  assert.deepEqual(rejouer(fiches).map((e) => [e.initial, e.corrige]), [[1, 1], [2, 2], [3, 3], [4, 4], [5, 4]]);
  // Le registre corrigé compte exactement les œuvres de la salle.
  assert.equal(comparer(fiches).corrige, trouverSalle('hasards-heureux').oeuvres.length);
});

test('règle : accents, casse et traits d’union ignorés, pas l’année', () => {
  assert.equal(cleDecouverte({ titre: 'Été-Là', annee: 1 }), cleDecouverte({ titre: 'ete la', annee: 1 }));
  assert.notEqual(cleDecouverte({ titre: 'a', annee: 1 }), cleDecouverte({ titre: 'a', annee: 2 }));
});

test('décision : motif obligatoire, journal cumulatif, sources intactes', () => {
  const copie = structuredClone(fiches);
  assert.equal(consigner([], fiches, { choix: null, motif: 'x' }).champ, 'choix');
  assert.equal(consigner([], fiches, { choix: 'acceptee', motif: '  ' }).champ, 'motif');
  assert.deepEqual(etatResultat(fiches, []), { valeur: 5, statut: 'Non vérifié', resolu: false });
  const a = consigner([], fiches, { choix: 'a-verifier', motif: 'Source à revoir' }).journal;
  assert.equal(etatResultat(fiches, a).valeur, 5);
  assert.equal(etatResultat(fiches, a).statut, 'Anomalie à vérifier');
  const b = consigner(a, fiches, { choix: 'acceptee', motif: 'Même page citée' }).journal;
  assert.equal(b.length, 2);
  assert.deepEqual(etatResultat(fiches, b), { valeur: 4, statut: 'Corrigé', resolu: true });
  assert.deepEqual(fiches, copie);
});

test('stockage en panne ou corrompu : aucun plantage', () => {
  const panne = { getItem() { throw new Error(); }, setItem() { throw new Error(); } };
  assert.deepEqual(lireJournal('x', panne), []);
  assert.equal(ecrireJournal('x', [{ choix: 'acceptee' }], panne), false);
  assert.equal(lireJournal('x', panne).length, 1);
  assert.deepEqual(lireJournal('y', { getItem: () => '{oups' }), []);
});
