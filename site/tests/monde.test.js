import assert from 'node:assert/strict';
import test from 'node:test';
import { ENTREES, FACE_NEF, GABARIT, NEF, OUVERTURES, dansSalle } from '../src/salles/disposition.js';
import { deplacer } from '../src/trois/collisions.js';
import {
  COQUE, DEPART_HALL, HALL, PLACES, entree, entreesLibres, foyer, lieuDe, obstaclePlan, obstaclesGabarit, obstaclesHall,
  salleVisible, versLocal, versMonde,
} from '../src/trois/plan-monde.js';

const obstacles = [...obstaclesHall(), obstaclePlan(), ...PLACES.flatMap(obstaclesGabarit)];
const { demiLargeur: L, demiProfondeur: P, mur: M } = GABARIT;

/** Marche en ligne droite vers un point, par petites images, et rend la position atteinte. */
function marcher(depart, but) {
  let p = depart;
  for (let i = 0; i < 900; i++) {
    const d = Math.hypot(but[0] - p[0], but[1] - p[1]);
    if (d < 0.05) break;
    const pas = Math.min(0.1, d);
    p = deplacer(p, [((but[0] - p[0]) / d) * pas, ((but[1] - p[1]) / d) * pas], obstacles);
  }
  return p;
}
const proche = (a, b, tolerance = 0.15) =>
  assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) < tolerance, `${a} loin de ${b}`);

test('six entrées aux positions de DISPOSITION-NEF.md, salles posées sur la face x = ±10,5', () => {
  assert.equal(PLACES.length, 6);
  const attendu = { 'hasards-heureux': [-10, 16], 'savants-fous': [-10, 0], 'concours-lepine': [-10, -16],
    collectifs: [10, 16], 'salle-forte': [10, 0], 'casino-futur': [10, -16] };
  for (const place of PLACES) {
    proche(versLocal(place, versMonde(place, [1.5, -2])), [1.5, -2], 1e-9);
    proche(entree(place), attendu[place.id], 1e-9);
    // L'entrée de la salle (z local = 10) est sur la face côté salle du mur de la nef.
    proche(versMonde(place, [0, P]), [attendu[place.id][0] * 1.05, attendu[place.id][1]], 1e-9);
    // Le fond de la salle (fenêtres) donne vers l'extérieur de la nef.
    assert.ok(Math.abs(versMonde(place, [0, -P])[0]) > Math.abs(versMonde(place, [0, P])[0]));
  }
  assert.deepEqual(ENTREES.map((e) => e.id).sort(), Object.keys(attendu).sort());
  assert.equal(OUVERTURES[0].largeur, 4);
});

test('deux salles ne se touchent jamais et restent hors de la nef', () => {
  for (const a of PLACES) {
    for (let x = -L - M; x <= L + M; x += 0.37) {
      for (let z = -P - M; z <= P; z += 0.37) {
        const [wx, wz] = versMonde(a, [x, z]);
        assert.ok(Math.abs(wx) >= NEF.demiLargeur + NEF.mur - 1e-9, `salle ${a.id} dans la nef`);
        for (const b of PLACES) {
          if (a === b) continue;
          const [bx, bz] = versLocal(b, [wx, wz]);
          assert.ok(!(Math.abs(bx) <= L + M && bz >= -P - M && bz <= P + M), `salles ${a.i} et ${b.i}`);
        }
      }
    }
  }
});

test('on va à pied du hall à chacune des six salles et on revient', () => {
  for (const place of PLACES) {
    const trajet = [entree(place, 1.5), versMonde(place, [0, P - 1]), versMonde(place, [3, -4])];
    let p = [DEPART_HALL.x, DEPART_HALL.z];
    for (const but of [[0, 19], ...trajet]) {
      p = marcher(p, but);
      proche(p, but);
    }
    assert.equal(lieuDe(p), place.i);
    for (const but of [...trajet].reverse().slice(1).concat([[0, 19]])) {
      p = marcher(p, but);
      proche(p, but);
    }
    assert.equal(lieuDe(p, place.i), HALL);
  }
});

test('aucun trou : tout ce qu’on atteint depuis le hall reste dans la nef et les salles', () => {
  const pas = 0.25;
  const libre = (p) => {
    const q = deplacer(p, [0, 0], obstacles);
    return Math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-6;
  };
  const vus = new Set(['0,80']);
  const file = [[0, 80]];
  const atteintes = new Set();
  while (file.length) {
    const [i, j] = file.pop();
    for (const [a, b] of [[i + 1, j], [i - 1, j], [i, j + 1], [i, j - 1]]) {
      const cle = `${a},${b}`;
      if (vus.has(cle)) continue;
      vus.add(cle);
      const p = [a * pas, b * pas];
      assert.ok(Math.abs(p[0]) < 33 && Math.abs(p[1]) < 30, `fuite hors du musée près de ${p}`);
      if (!libre(p)) continue;
      file.push([a, b]);
      const nef = Math.abs(p[0]) <= NEF.demiLargeur + NEF.mur && Math.abs(p[1]) <= NEF.demiLongueur;
      const salle = PLACES.find((place) => dansSalle(versLocal(place, p), 0));
      assert.ok(nef || salle, `point hors plan : ${p}`);
      if (salle) atteintes.add(salle.i);
    }
  }
  assert.equal(atteintes.size, PLACES.length);
});

test('le lieu ne change qu’après le seuil (épaisseur du mur de la nef)', () => {
  const place = PLACES[2];
  const seuil = versMonde(place, [0, P + 0.25]);
  assert.equal(lieuDe(seuil, HALL), HALL);
  assert.equal(lieuDe(seuil, place.i), place.i);
  assert.equal(lieuDe(versMonde(place, [0, P - 0.2]), HALL), place.i);
  assert.equal(lieuDe(versMonde(place, [0, FACE_NEF + 0.3]), place.i), HALL);
});

test('l’intérieur d’une salle n’est visible de la nef que par son entrée', () => {
  const place = PLACES[0];
  assert.equal(salleVisible(place, versMonde(place, [6, FACE_NEF + 0.5])), false);
  assert.equal(salleVisible(place, versMonde(place, [0.5, FACE_NEF + 6])), true);
  assert.equal(foyer(versMonde(place, [0.5, FACE_NEF + 6]), HALL, 2), 0);
  assert.equal(foyer([0, 0], 4, 0), 4);
});

test('les collisions de secours couvrent tous les murs du gabarit à hauteur de visiteur', () => {
  assert.equal(obstaclesGabarit(PLACES[0]).length, COQUE.filter((b) => b[2] < 1.75).length);
});

test('un hall modélisé qui ferme une entrée est écarté', () => {
  assert.equal(entreesLibres(obstaclesHall()), true);
  const [x, z] = entree(PLACES[1]);
  assert.equal(entreesLibres([...obstaclesHall(), [[x - 1, z - 1], [x + 1, z - 1], [x + 1, z + 1], [x - 1, z + 1]]]), false);
});
