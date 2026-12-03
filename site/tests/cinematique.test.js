import assert from 'node:assert/strict';
import { test } from 'node:test';
import { creerMolette, glissement, touche } from '../src/cinematique/gestes.js';
import { construireEtapes, pointsCles, rangDeSalle, salleSuivante } from '../src/cinematique/parcours.js';
import { itineraire, preparerVol } from '../src/cinematique/trajet.js';
import { phrases, questions, repliques } from '../src/mascotte/dialogue.js';
import { DISPOSITION, FICHIERS_HALL, hallCompatible } from '../src/salles/disposition.js';
import { normaliserSalle } from '../src/salles/donnees.js';
import { SALLES } from '../src/salles/registre.js';
import { amortir, amortirSansTraverser } from '../src/trois/amorti.js';
import { deplacer } from '../src/trois/collisions.js';
import { HALL, PLACES, lieuDe, obstaclesGabarit, obstaclesHall, versLocal, versMonde } from '../src/trois/plan-monde.js';

const salles = SALLES.map((s) => normaliserSalle(s, null));

test('les étapes suivent les données : hall, salles, œuvres, fin', () => {
  const etapes = construireEtapes(salles);
  const oeuvres = salles.reduce((n, s) => n + s.oeuvres.length, 0);
  assert.equal(etapes.length, salles.length + oeuvres + 2);
  assert.equal(etapes[0].type, 'hall');
  assert.equal(etapes.at(-1).type, 'fin');
  assert.equal(new Set(etapes.map((e) => e.cle)).size, etapes.length);
  assert.deepEqual(construireEtapes([]).map((e) => e.type), ['hall', 'fin']);
  assert.equal(salleSuivante(etapes, 1), rangDeSalle(etapes, salles[1].id));
  assert.equal(salleSuivante(etapes, etapes.length - 2), etapes.length - 1);
  assert.equal(rangDeSalle(etapes, 'inconnue'), 0);
});

test('points clés tirés des données, champ « points » facultatif', () => {
  const id = SALLES[0].oeuvres[0].id;
  const salle = normaliserSalle(SALLES[0], { oeuvres: [{ id, points_cles: ['Un fait'] }] });
  const points = pointsCles(construireEtapes([salle]).find((e) => e.oeuvre?.id === id));
  assert.ok(points.some(([n, v]) => n === 'À retenir' && v === 'Un fait'));
  assert.ok(points.some(([n]) => n === 'Année'));
});

test('molette : un pas par geste, malgré l’inertie ; glissement et clavier', () => {
  const m = creerMolette();
  assert.deepEqual([m(10, 0), m(40, 16), m(80, 32), m(20, 200), m(5, 350)], [0, 1, 0, 0, 0]);
  assert.equal(m(-100, 900), -1);
  assert.equal(m(100, 1000), 0);
  assert.equal(glissement(0, -80), 1);
  assert.equal(glissement(90, 10), -1);
  assert.equal(glissement(10, 20), 0);
  assert.deepEqual([touche('PageDown'), touche('ArrowUp'), touche(' ', true), touche('Home'), touche('a')], [1, -1, -1, 'debut', 0]);
});

test('d’une salle à l’autre, la caméra passe par les entrées et la nef sans toucher les murs', () => {
  const dans = (place) => {
    const [x, z] = versMonde(place, [0, 2]);
    return [x, 2, z];
  };
  for (const a of PLACES) {
    for (const b of PLACES) {
      if (a === b) continue;
      const vol = preparerVol({ position: dans(a), cible: [0, 1, 0] }, { position: dans(b), cible: [0, 1, 0] });
      const murs = [...obstaclesHall(), ...obstaclesGabarit(a), ...obstaclesGabarit(b)];
      for (let t = 0; t <= 1; t += 0.002) {
        const [x, , z] = vol.a(t).position;
        const [qx, qz] = deplacer([x, z], [0, 0], murs, { rayon: 0.08 });
        assert.ok(Math.hypot(qx - x, qz - z) < 1e-4, `${a.id} vers ${b.id} à t=${t.toFixed(3)} : ${versLocal(a, [x, z])}`);
      }
      assert.deepEqual(vol.a(1).position.map((n) => n.toFixed(4)), dans(b).map((n) => n.toFixed(4)));
    }
  }
  const a = PLACES[0];
  assert.equal(itineraire(dans(a), dans(a)).length, 2);
  assert.ok(itineraire([0, 2, 0], dans(a)).slice(1, -1).some(([x, , z]) => lieuDe([x, z]) === HALL));
});

test('amortissement indépendant de la fréquence d’images, jamais à travers un mur', () => {
  const apres = (hz) => {
    let v = 0;
    for (let i = 0; i < hz / 2; i++) v = amortir(v, 1, 1 / hz, 12);
    return v;
  };
  assert.ok(Math.abs(apres(30) - apres(144)) < 1e-9);
  assert.equal(amortirSansTraverser(2.7, 1, 0.016, 3), 1);
  assert.ok(amortirSansTraverser(1, 2.7, 0.016, 3) < 1.2);
});

test('Hubert raconte la fiche sans rien perdre ni inventer', () => {
  const salle = salles.find((s) => s.id === 'hasards-heureux');
  const oeuvre = salle.oeuvres.find((o) => !o.reel);
  const lignes = repliques(oeuvre, { salle });
  assert.ok(lignes[0].includes(oeuvre.titre));
  assert.ok(lignes[1].includes(String(oeuvre.annee)) && lignes[1].includes('Découverte imaginée'));
  const vrai = salle.oeuvres.find((o) => o.reel);
  assert.ok(repliques(vrai, { salle })[1].includes('Fait réel') && repliques(vrai, { salle })[1].includes(vrai.source));
  assert.ok(questions(vrai, { salle }).find((x) => x.id === 'vrai').reponse.startsWith('Oui'));
  for (const phrase of phrases(oeuvre.cartel)) assert.ok(lignes.includes(phrase));
  assert.deepEqual(phrases('Un. Deux ! Trois'), ['Un.', 'Deux !', 'Trois']);
  const q = questions(oeuvre, { salle, anomalie: true, suspecte: true });
  assert.equal(q.find((x) => x.id === 'regarder').reponse, oeuvre.alt);
  assert.equal(q.find((x) => x.id === 'registre').action.id, 'enquete');
  assert.ok(!questions(oeuvre, { salle }).some((x) => x.id === 'registre'));
});

test('le hall modélisé n’est chargé que s’il déclare la disposition du site', () => {
  const lu = (json) => hallCompatible(normaliserSalle(FICHIERS_HALL, json));
  assert.equal(lu({ disposition: DISPOSITION }), true);
  assert.equal(DISPOSITION, 'nef-6');
  assert.equal(lu({ disposition: 'pentagone-5' }), false);
  assert.equal(lu({ lumieres: [] }), false);
  assert.equal(lu(null), false);
});
