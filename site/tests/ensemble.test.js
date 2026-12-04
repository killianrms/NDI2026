import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  ajouterAuJournal, decrireLieu, etatValide, lieuRejoignable, lireJournal, MAX_JOURNAL, messageValide, normaliserCode, nouveauCode, poseValide,
} from '../src/defis/p2p/logique.js';
import { SALLES } from '../src/salles/registre.js';

function memoire() {
  const m = new Map();
  return { getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k) };
}

test('codes de salon : création et variantes de saisie', () => {
  const code = nouveauCode(() => 0.5);
  assert.match(code, /^[a-z]+-\d{4}$/);
  assert.equal(normaliserCode(code), code);
  assert.equal(normaliserCode('  Hibou 4821 '), 'hibou-4821');
  assert.equal(normaliserCode('COMÈTE_0042'), 'comete-0042');
  assert.equal(normaliserCode('ab'), null);
});

test('lieu d’un compagnon : description et lieu rejoignable', () => {
  assert.equal(decrireLieu('#/3d/salle-forte', SALLES), 'visite en 3D : La Salle Forte');
  assert.equal(decrireLieu('#/jeux/casino', SALLES), 'joue aux machines du casino');
  assert.equal(decrireLieu('#/', SALLES), 'est à l’accueil');
  assert.equal(lieuRejoignable('#/3d/salle-forte'), true);
  assert.equal(lieuRejoignable('#/ensemble/hibou-4821'), false);
});

test('données reçues d’un pair : rien n’est pris tel quel', () => {
  assert.equal(messageValide({ texte: '  ', auteur: 'A' }), null);
  assert.equal(messageValide('bonjour'), null);
  const m = messageValide({ texte: 'x'.repeat(500), auteur: 'B\u0000ob', quand: 'hier' });
  assert.equal(m.texte.length, 280);
  assert.equal(m.auteur, 'B ob');
  assert.ok(Number.isFinite(m.quand));
  assert.equal(etatValide({ pseudo: 'Léa', lieu: 'javascript:alert(1)' }).lieu, '#/');
});

test('discussion gardée dans le navigateur, bornée', () => {
  const stockage = memoire();
  for (let i = 0; i < MAX_JOURNAL + 5; i++) ajouterAuJournal('hibou-0001', { texte: `m${i}`, auteur: 'A', quand: i }, stockage);
  const journal = lireJournal('hibou-0001', stockage);
  assert.equal(journal.length, MAX_JOURNAL);
  assert.equal(journal.at(-1).texte, `m${MAX_JOURNAL + 4}`);
  assert.deepEqual(lireJournal('autre-0001', stockage), []);
});

test('position 3D d’un compagnon : bornée au musée, sinon refusée', () => {
  assert.deepEqual(poseValide({ pseudo: 'Léa', x: 1.5, y: 0, z: -8, auSol: true }), { pseudo: 'Léa', x: 1.5, y: 0, z: -8, auSol: true });
  assert.equal(poseValide({ pseudo: 'Léa', x: Infinity, y: 0, z: 0 }), null);
  assert.equal(poseValide({ pseudo: 'Léa', x: 1e6, y: 0, z: 0 }), null);
  assert.equal(poseValide({ pseudo: '', x: 0, y: 0, z: 0 }), null);
  assert.equal(poseValide('x'), null);
});
