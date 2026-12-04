import assert from 'node:assert/strict';
import { test } from 'node:test';
import { ARRIVEE, PLACE, cibleSuivi, ecartAngle, placeExamen, vol } from '../src/mascotte/vol.js';

const pres = (a, b, e = 1e-9) => assert.ok(Math.abs(a - b) < e, `${a} ≠ ${b}`);

test('suivi : à gauche et un peu derrière en vue tierce, devant à gauche en vue subjective', () => {
  const corps = { x: 2, y: 0.5, z: 3 };
  const t = cibleSuivi(corps, 0, 'tierce'); // regard vers -Z, gauche = -X
  pres(t.x, 2 - PLACE.tierce.gauche);
  pres(t.z, 3 - PLACE.tierce.avant);
  assert.ok(t.z > corps.z, 'derrière le visiteur');
  pres(t.y, 0.5 + PLACE.tierce.hauteur);
  const p = cibleSuivi(corps, 0, 'premiere');
  assert.ok(p.z < corps.z && p.x < corps.x, 'devant à gauche');
  // Rotation d'un quart de tour : regard vers -X, gauche = +Z.
  const q = cibleSuivi({ x: 0, y: 0, z: 0 }, Math.PI / 2, 'tierce');
  pres(q.z, PLACE.tierce.gauche);
  pres(q.x, -PLACE.tierce.avant);
});

test('examen : entre la caméra et l’œuvre, sur le côté, hors de l’axe', () => {
  const camera = [0, 1.6, 3];
  const oeuvre = [0, 1.6, 0];
  const h = placeExamen(camera, oeuvre);
  assert.ok(h.z < 3 && h.z > 0, 'entre les deux');
  assert.ok(h.x > 0.5, 'décalé à droite de l’image');
  const angle = Math.atan2(h.x, 3 - h.z);
  assert.ok(angle > 0.4 && angle < 0.75, `angle ${angle}`);
  assert.ok(h.y >= 1.6);
});

test('examen en portrait : Hubert reste dans le champ horizontal', () => {
  const aspect = 390 / 780;
  const h = placeExamen([0, 1.6, 3], [0, 1.6, 0], { aspect, fov: 62 });
  assert.ok(h.x > 0, 'toujours à droite');
  assert.ok(h.x / (3 - h.z) < Math.tan((31 * Math.PI) / 180) * aspect, 'dans l’image');
});

test('vol d’arrivée : part haut et finit exactement à la place de suivi', () => {
  const fin = { x: 1, y: 1.5, z: 2 };
  const d = vol(fin, 0, 0);
  assert.ok(d.y > fin.y + 2);
  assert.deepEqual(vol(fin, 0, 1), fin);
  assert.deepEqual(vol(fin, 0, 2), fin);
  assert.ok(ARRIVEE.debut + ARRIVEE.duree < 17.5);
});

test('écart d’angle', () => {
  pres(ecartAngle(3, -3), 2 * Math.PI - 6);
  pres(ecartAngle(0, Math.PI / 2), Math.PI / 2);
});
