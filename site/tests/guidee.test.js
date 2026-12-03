import assert from 'node:assert/strict';
import { test } from 'node:test';
import { choisirRendus, dossiersPossibles, lireAlternatives, nomsPlan } from '../scripts/lib/rendus.mjs';
import { normaliserSalle } from '../src/salles/donnees.js';
import { trouverSalle } from '../src/salles/registre.js';
import { cadreFixe, construirePlans, mouvement, progression } from '../src/visite-guidee/plans.js';

const hasards = trouverSalle('hasards-heureux');
const iteration = (rang, ...noms) => ({ rang, fichiers: noms.map((nom) => ({ nom, chemin: `it${rang}/${nom}` })) });

test('chaque plan vient de l’itération la plus récente qui le contient', () => {
  const c = choisirRendus(hasards, [iteration(1, 'ensemble.png', 'piece.png'), iteration(10, 'piece_plastique.png'), iteration(2, 'ensemble.png')]);
  assert.equal(c.ensemble.chemin, 'it2/ensemble.png');
  assert.equal(c.oeuvres.oeuvre_batterie_sel.chemin, 'it1/piece.png');
  assert.equal(c.oeuvres.oeuvre_plastique_mangeable.chemin, 'it10/piece_plastique.png');
  assert.deepEqual(choisirRendus(hasards, []), { ensemble: null, oeuvres: {} });
});

test('dossiers et noms de plans acceptés', () => {
  assert.equal(dossiersPossibles(hasards)[0], 'hasards');
  assert.ok(dossiersPossibles(trouverSalle('salle-forte')).includes('salle_forte'));
  assert.ok(dossiersPossibles(trouverSalle('concours-lepine')).includes('lepine'));
  const savants = trouverSalle('savants-fous');
  assert.deepEqual(nomsPlan(savants, savants.oeuvres[0]), ['piece_implant_polyglotte']);
});

test('textes alternatifs lus dans alt.md', () => {
  const t = lireAlternatives('# Titre\n\n## hasards/it2/ensemble.png\n\nUne salle\nclaire.\n\n## vide.png\n');
  assert.deepEqual([...t], [['hasards/it2/ensemble.png', 'Une salle claire.']]);
});

test('un plan d’ensemble puis un plan par œuvre, même sans aucune image', () => {
  const donnees = normaliserSalle(trouverSalle('savants-fous'), null);
  const plans = construirePlans(donnees, null);
  assert.equal(plans.length, 5);
  assert.deepEqual(plans.map((p) => p.genre), ['ensemble', 'oeuvre', 'oeuvre', 'oeuvre', 'oeuvre']);
  assert.ok(plans.every((p) => p.image === null && p.alt.length > 20));
  const detail = { origine: 'detail', sources: [{ w: 640, src: 'a.webp' }], foyer: [0.3, 0.6] };
  const avec = construirePlans(donnees, { salles: { 'savants-fous': { oeuvres: { [donnees.oeuvres[0].id]: detail, [donnees.oeuvres[1].id]: { sources: [] } } } } });
  assert.deepEqual([avec[1].genre, avec[1].cote, avec[2].image], ['detail', 'droite', null]);
});

test('mouvement borné : avancée entre 0 et 1, aucun bord découvert, repos si réduit', () => {
  assert.equal(progression(900, 1500, 800), 0);
  assert.equal(progression(-1500, 1500, 800), 1);
  assert.equal(progression(0, 0, 0), 0);
  for (const genre of ['ensemble', 'oeuvre', 'detail']) {
    for (let p = 0; p <= 1; p += 0.05) {
      for (const rang of [1, 2]) {
        const m = mouvement(p, genre, rang);
        assert.ok(m.opacite >= 0.29 && m.opacite <= 1);
        assert.ok(Math.abs(m.x) / 100 <= (m.echelle - 1) / 2 + 1e-9, `${genre} ${p}`);
      }
    }
    assert.equal(cadreFixe(genre).x, 0);
    assert.equal(cadreFixe(genre).opacite, 1);
  }
});
