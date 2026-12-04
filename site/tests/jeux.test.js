import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  CARTE_QUANTIQUE, chancesBandit, conseilIA, dureeChute, effondrer, issue, jouerMeteo, lancerPiece,
  multiplicateurMeteo, prevoir, tirerBandit, total,
} from '../src/defis/casino/logique.js';
import { COURRIEL, verifierCourriel, verifierJournal, verifierRegistre } from '../src/defis/cyber/logique.js';

/** Générateur pseudo-aléatoire reproductible pour les tests. */
function graine(n = 1) {
  let x = n;
  return () => ((x = (x * 16807) % 2147483647) - 1) / 2147483646;
}

test('bandit : chances exactes et retour inférieur à la mise', () => {
  const c = chancesBandit();
  assert.equal(c.total, 64);
  assert.ok(c.retour < 1, 'la maison garde une part');
  const triple = () => 0; // trois soleils
  assert.equal(tirerBandit(10, triple).gain, 300);
});

test('roulette : prévision qui somme à 100 % et gain sous la mise équitable', () => {
  const alea = graine(7);
  for (let i = 0; i < 20; i++) {
    const p = prevoir(alea);
    assert.ok(Math.abs(Object.values(p).reduce((a, b) => a + b, 0) - 1) < 1e-9);
    for (const v of Object.values(p)) assert.ok(multiplicateurMeteo(v) * v < 1);
  }
  const p = { soleil: 1, pluie: 0, nuages: 0, neige: 0 };
  assert.equal(jouerMeteo('soleil', 10, p, () => 0.5).temps, 'soleil');
});

test('pièce martienne : chute plus lente que sur Terre, gain de 1,9 fois', () => {
  assert.ok(dureeChute() > dureeChute(1.5, 9.81) * 1.5);
  assert.equal(lancerPiece('pile', 10, () => 0.1).gain, 19);
  assert.equal(lancerPiece('face', 10, () => 0.1).gain, 0);
});

test('blackjack quantique : as réduit, carte quantique effondrée, conseil de l’IA cohérent', () => {
  assert.equal(total([11, 11, 9]), 21);
  assert.deepEqual(effondrer([5, CARTE_QUANTIQUE], () => 0.9), [5, 11]);
  assert.equal(issue([10, 11], [10, 7]), 'gagne');
  assert.equal(issue([10, 9, 5], [10, 7]), 'perdu');
  const c = conseilIA([10, 9], 6, 2000, graine(3));
  assert.equal(c.meilleur, 'rester', 'à 19, tirer est une mauvaise idée');
  for (const r of [c.tirer, c.rester]) assert.ok(Math.abs(r.gagne + r.egalite + r.perdu - 1) < 1e-9);
});

test('mission cyber : chaque énigme a une seule bonne réponse', () => {
  const pieges = COURRIEL.elements.filter((e) => e.piege).map((e) => e.id);
  assert.equal(verifierCourriel(pieges).reussi, true);
  assert.equal(verifierCourriel([...pieges, 'salut']).reussi, false);
  assert.equal(verifierCourriel(pieges.slice(1)).reussi, false);
  assert.equal(verifierJournal('Conservatrice 02').reussi, true);
  assert.equal(verifierJournal('Gardien 07').reussi, false);
  assert.equal(verifierRegistre('T-4').reussi, true);
  assert.equal(verifierRegistre('T-1').reussi, false);
});
