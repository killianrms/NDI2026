import assert from 'node:assert/strict';
import test from 'node:test';
import { deplacer } from '../src/trois/collisions.js';
import {
  APOTHEME, COQUE, DEPART_HALL, HALL, PLACES, entree, entreesLibres, foyer, lieuDe, obstaclePlan, obstaclesGabarit, obstaclesHall,
  salleVisible, versLocal, versMonde,
} from '../src/trois/plan-monde.js';

const obstacles = [...obstaclesHall(), obstaclePlan(), ...PLACES.flatMap(obstaclesGabarit)];

/** Marche en ligne droite vers un point, par petites images, et rend la position atteinte. */
function marcher(depart, but) {
  let p = depart;
  for (let i = 0; i < 600; i++) {
    const d = Math.hypot(but[0] - p[0], but[1] - p[1]);
    if (d < 0.05) break;
    const pas = Math.min(0.1, d);
    p = deplacer(p, [((but[0] - p[0]) / d) * pas, ((but[1] - p[1]) / d) * pas], obstacles);
  }
  return p;
}
const proche = (a, b, tolerance = 0.15) =>
  assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) < tolerance, `${a} loin de ${b}`);

test('le repère d’une salle fait l’aller-retour et son entrée est sur un côté du hall', () => {
  for (const place of PLACES) {
    proche(versLocal(place, versMonde(place, [1.5, -2])), [1.5, -2], 1e-9);
    const [x, z] = entree(place);
    assert.ok(Math.abs(x * place.normale[0] + z * place.normale[1] - APOTHEME) < 1e-9);
  }
});

test('deux salles ne se touchent jamais', () => {
  for (const a of PLACES) {
    for (const b of PLACES) {
      if (a === b) continue;
      for (let x = -6.3; x <= 8.5; x += 0.37) {
        for (let z = -8; z <= 6.3; z += 0.37) {
          const [bx, bz] = versLocal(b, versMonde(a, [x, z]));
          assert.ok(!(bx >= -6.3 && bx <= 8.5 && bz >= -8 && bz <= 6.3), `salles ${a.i} et ${b.i}`);
        }
      }
    }
  }
});

test('on va à pied du hall à chacune des cinq salles et on revient', () => {
  for (const place of PLACES) {
    const trajet = [
      entree(place, 1),
      versMonde(place, [7.25, -4.3]),
      versMonde(place, [3, -4.3]),
      versMonde(place, [0, 2]),
    ];
    let p = [DEPART_HALL.x, DEPART_HALL.z];
    // Le pupitre du plan est au milieu : on le contourne.
    for (const but of [[3, DEPART_HALL.z], [3, -1.5], ...trajet]) {
      p = marcher(p, but);
      proche(p, but);
    }
    assert.equal(lieuDe(p), place.i);
    for (const but of [...trajet].reverse().slice(1).concat([[3, -1.5]])) {
      p = marcher(p, but);
      proche(p, but);
    }
    assert.equal(lieuDe(p, place.i), HALL);
  }
});

test('aucun trou : tout ce qu’on atteint depuis le hall reste dans le hall, les sas et les salles', () => {
  const pas = 0.2;
  const libre = (p) => {
    const q = deplacer(p, [0, 0], obstacles);
    return Math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-6;
  };
  const vus = new Set(['0,25']);
  const file = [[0, 25]];
  const atteintes = new Set();
  while (file.length) {
    const [i, j] = file.pop();
    for (const [a, b] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) {
      const cle = `${a},${b}`;
      if (vus.has(cle)) continue;
      vus.add(cle);
      const p = [a * pas, b * pas];
      assert.ok(Math.hypot(...p) < 35, `fuite hors du musée près de ${p}`);
      if (!libre(p)) continue;
      file.push([a, b]);
      const dedans = PLACES.every(({ normale }) => p[0] * normale[0] + p[1] * normale[1] <= APOTHEME + 0.31);
      const salle = PLACES.find((place) => {
        const [x, z] = versLocal(place, p);
        return (Math.abs(x) <= 6 && Math.abs(z) <= 6) || (x >= 5.9 && x <= 8.2 && z >= -8.01 && z <= -3.4);
      });
      assert.ok(dedans || salle, `point hors plan : ${p}`);
      if (salle) atteintes.add(salle.i);
    }
  }
  assert.equal(atteintes.size, PLACES.length);
});

test('le lieu ne change qu’après le seuil', () => {
  const place = PLACES[2];
  const seuil = versMonde(place, [7.25, -7.85]);
  assert.equal(lieuDe(seuil, HALL), HALL);
  assert.equal(lieuDe(seuil, place.i), place.i);
  assert.equal(lieuDe(versMonde(place, [7.25, -7.4]), HALL), place.i);
});

test('l’intérieur d’une salle n’est visible du hall que dans l’axe de l’entrée', () => {
  const place = PLACES[0];
  assert.equal(salleVisible(place, versMonde(place, [3, -9])), false);
  assert.equal(salleVisible(place, versMonde(place, [9.5, -10])), true);
  assert.equal(foyer(versMonde(place, [9.5, -10]), HALL, 3), 0);
  assert.equal(foyer([0, 0], 4, 0), 4);
});

test('les collisions de secours couvrent tous les murs du gabarit', () => {
  assert.equal(obstaclesGabarit(PLACES[0]).length, COQUE.filter((b) => b[2] < 1.75).length);
});

test('un hall modélisé qui ferme une entrée est écarté', () => {
  assert.equal(entreesLibres(obstaclesHall()), true);
  const [x, z] = entree(PLACES[1]);
  assert.equal(entreesLibres([...obstaclesHall(), [[x - 1, z - 1], [x + 1, z - 1], [x + 1, z + 1], [x - 1, z + 1]]]), false);
});
