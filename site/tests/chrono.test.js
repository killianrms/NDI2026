import assert from 'node:assert/strict';
import { test } from 'node:test';
import { annonce, calculerFin, formater, lireParametre, prochaineFin, secondesRestantes } from '../src/chrono/logique.js';

const local = (...a) => new Date(...a);

test('avant 8 h 01 : fin le jour même', () => {
  assert.deepEqual(prochaineFin(local(2026, 11, 4, 3, 0)), local(2026, 11, 4, 8, 1));
  assert.deepEqual(prochaineFin(local(2026, 11, 4, 8, 0, 59, 999)), local(2026, 11, 4, 8, 1));
});

test('à 8 h 01 ou après : fin le lendemain, y compris en fin d’année', () => {
  assert.deepEqual(prochaineFin(local(2026, 11, 4, 8, 1)), local(2026, 11, 5, 8, 1));
  assert.deepEqual(prochaineFin(local(2026, 11, 31, 22, 0)), local(2027, 0, 1, 8, 1));
});

test('changement d’heure : la fin reste à 8 h 01 locale', () => {
  for (const veille of [local(2026, 2, 28, 12, 0), local(2026, 9, 24, 12, 0)]) {
    const fin = prochaineFin(veille);
    assert.equal(fin.getHours(), 8);
    assert.equal(fin.getMinutes(), 1);
  }
});

test('paramètre d’URL', () => {
  assert.deepEqual(lireParametre(''), { desactive: false, secondes: null });
  assert.deepEqual(lireParametre('?chrono=10'), { desactive: false, secondes: 10 });
  assert.deepEqual(lireParametre('?chrono=off'), { desactive: true, secondes: null });
  assert.deepEqual(lireParametre('?chrono=abc'), { desactive: false, secondes: null });
  const maintenant = local(2026, 11, 4, 3, 0);
  assert.equal(secondesRestantes(calculerFin(maintenant, lireParametre('?chrono=10')), maintenant), 10);
});

test('temps restant, format et annonces', () => {
  const fin = local(2026, 11, 4, 8, 1);
  assert.equal(secondesRestantes(fin, local(2026, 11, 4, 8, 0, 59, 500)), 1);
  assert.equal(secondesRestantes(fin, local(2026, 11, 4, 9, 0)), 0);
  assert.equal(formater(0), '00:00:00');
  assert.equal(formater(3600 * 23 + 59 * 60 + 5), '23:59:05');
  assert.match(annonce(61, 60), /une minute/);
  assert.match(annonce(301, 299), /cinq minutes/);
  assert.equal(annonce(59, 58), null);
  assert.equal(annonce(Infinity, 0), null);
});
