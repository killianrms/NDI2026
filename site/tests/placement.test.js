import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ATTENTE_RETOUR, choisirPlace, noter, placesExamen, recouvrement } from '../src/mascotte/placement.js';
import { PLACE, REPLIS, cibleSuivi } from '../src/mascotte/vol.js';

const r = (x, y, c = 100) => ({ x0: x, y0: y, x1: x + c, y1: y + c });
const champ = { x0: 0, y0: 100, x1: 1000, y1: 700 };

test('recouvrement : rapporté au plus petit des deux', () => {
  assert.equal(recouvrement(r(0, 0), r(200, 200)), 0);
  assert.equal(recouvrement(r(0, 0), r(25, 25, 50)), 1);
  assert.equal(recouvrement(r(0, 0), r(50, 0)), 0.5);
  assert.equal(recouvrement(r(0, 0), null), 0);
});

test('note : cartel, œuvre, hors champ et derrière la caméra', () => {
  const ecran = { cartels: [r(400, 400)], oeuvres: [r(600, 200)], champ };
  assert.ok(noter(r(100, 200), ecran).valide);
  assert.ok(!noter(r(420, 420), ecran).valide);
  assert.ok(!noter(r(620, 220), ecran).valide);
  assert.ok(!noter(r(100, 50), ecran).valide, 'sous la bande noire');
  assert.ok(!noter(r(950, 200), ecran).valide, 'sort du champ');
  assert.ok(!noter(null, ecran).valide);
});

test('choix : première place libre, et la moins gênante en dernier recours', () => {
  const ecran = { cartels: [r(400, 400)], champ };
  assert.equal(choisirPlace([r(400, 400), r(100, 200)], ecran).choix, 1);
  assert.equal(choisirPlace([r(100, 200), r(700, 200)], ecran).choix, 0);
  assert.equal(choisirPlace([r(400, 400), r(450, 450)], ecran).choix, 1);
});

test('hystérésis : pas d’aller-retour entre deux places', () => {
  const rects = [r(300, 400), r(700, 200)];
  let etat = choisirPlace(rects, { cartels: [r(380, 400)], champ });
  assert.equal(etat.choix, 1);
  // Le cartel se dégage de justesse : on ne revient pas, même après l'attente.
  etat = choisirPlace(rects, { cartels: [r(400, 400)], champ }, etat, ATTENTE_RETOUR + 1);
  assert.equal(etat.choix, 1);
  // Bien dégagé : retour, mais seulement après l'attente.
  const loin = { cartels: [r(600, 600)], champ };
  assert.equal(choisirPlace(rects, loin, { choix: 1, depuis: 0 }, 0.1).choix, 1);
  assert.equal(choisirPlace(rects, loin, { choix: 1, depuis: 0 }, ATTENTE_RETOUR).choix, 0);
  // Aucune place ne convient : on ne change que pour un gain net.
  const presque = [r(405, 400), r(400, 400)];
  assert.equal(choisirPlace(presque, { cartels: [r(401, 400)], champ }, { choix: 0, depuis: 5 }, 0.1).choix, 0);
});

test('examen : la place habituelle d’abord, les replis dans le champ, y compris en portrait', () => {
  for (const zone of [champ, { x0: 0, y0: 90, x1: 390, y1: 500 }]) {
    const places = placesExamen(zone, 45, { x: 300, y: 300 });
    assert.deepEqual(places[0], { x: 300, y: 300, echelle: 1 });
    for (const p of places.slice(1)) {
      const d = 45 * p.echelle;
      assert.ok(p.x - d >= zone.x0 && p.x + d <= zone.x1 && p.y - d >= zone.y0 && p.y + d <= zone.y1);
    }
    assert.ok(places.at(-1).echelle < 1, 'plus petit en dernier recours');
  }
});

test('suivi : les replis passent à droite, plus à gauche et plus haut', () => {
  const corps = { x: 0, y: 0, z: 0 };
  for (const vue of ['tierce', 'premiere']) {
    const places = REPLIS[vue].map((p) => cibleSuivi(corps, 0, vue, p));
    const base = cibleSuivi(corps, 0, vue);
    assert.deepEqual(cibleSuivi(corps, 0, vue, PLACE[vue]), base);
    assert.ok(places.some((p) => p.x > 0), 'à droite');
    assert.ok(places.some((p) => p.x < base.x), 'plus à gauche');
    assert.ok(places.some((p) => p.y > base.y), 'plus haut');
  }
});
