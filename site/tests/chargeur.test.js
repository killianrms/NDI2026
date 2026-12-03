import assert from 'node:assert/strict';
import { test } from 'node:test';
import { chargerDonnees, chargerGlb } from '../src/salles/chargeur.js';
import { normaliserSalle } from '../src/salles/donnees.js';
import { SALLES, nomsPossibles, salleParDefaut, trouverSalle, voisines } from '../src/salles/registre.js';

const salle = trouverSalle('hasards-heureux');
const repond = (corps, ok = true) => async () => new Response(corps, { status: ok ? 200 : 404 });

test('fichier absent, page HTML ou réseau en panne : textes de secours', async () => {
  for (const fetchImpl of [
    repond('', false),
    repond('<!doctype html><html></html>'),
    async () => {
      throw new Error('réseau');
    },
  ]) {
    const d = await chargerDonnees(salle, { fetchImpl });
    assert.equal(d.jsonLu, false);
    assert.deepEqual(d.oeuvres.map((o) => o.annee), [2017, 2018, 2030, 2038]);
  }
});

test('GLB : seul un fichier au bon en-tête est accepté', async () => {
  assert.equal(await chargerGlb(salle, { fetchImpl: repond('<!doctype html><html></html>') }), null);
  assert.equal(await chargerGlb(salle, { fetchImpl: repond('', false) }), null);
  const glb = new Uint8Array(12);
  glb.set(new TextEncoder().encode('glTF'));
  assert.equal((await chargerGlb(salle, { fetchImpl: repond(glb) })).byteLength, 12);
});

test('noms de champs variés, dictionnaire d’œuvres et repère Blender', () => {
  const d = normaliserSalle(salle, {
    salle: {
      oeuvres: {
        batterie_sel: { 'année': '2039', title: 'Titre B', cartel: { texte: 'Texte B' }, 'texte alternatif': 'Alt B' },
      },
      lights: [{ type: 'SPOT', location: [1, 2, 3], color: [1, 0, 0], energy: 125.66 }],
      depart: { position: { x: 1, y: 2, z: 0 }, cible: [0, 0, 1] },
      repere: 'blender',
    },
  });
  const b = d.oeuvres.find((o) => o.id === 'oeuvre_batterie_sel');
  assert.deepEqual([b.annee, b.titre, b.cartel, b.alt], [2039, 'Titre B', 'Texte B', 'Alt B']);
  assert.equal(d.oeuvres.length, 4);
  assert.deepEqual(d.lumieres[0].position, [1, 3, -2]);
  assert.equal(d.lumieres[0].genre, 'spot');
  assert.equal(d.lumieres[0].couleur, '#ff0000');
  assert.ok(Math.abs(d.lumieres[0].intensite - 10) < 0.01);
  assert.deepEqual(d.depart, { position: [1, 0, -2], cible: [0, 1, 0] });
});

test('contenu inattendu : aucun plantage', () => {
  for (const json of [null, 42, [], { oeuvres: [null, 3, {}], lumieres: 'x', depart: 'y' }]) {
    const d = normaliserSalle(salle, json);
    assert.equal(d.oeuvres.length, 4);
    assert.equal(d.depart, null);
  }
});

test('réglages de rendu, spots et cartels', () => {
  const d = normaliserSalle(salle, {
    repere: 'gltf',
    oeuvres: [{ id: 'oeuvre_batterie_sel', cartel: 'Texte', cartel_noeud: 'cartel_batterie_sel' }],
    lumieres: [{ type: 'spot', position: [0, 3, 0], intensite: 12, angle: 0.454, penombre: 0.7, ombre: true }],
    rendu_threejs: { renderer: { toneMapping: 'AgXToneMapping' }, ambiance: { ciel: '#fff1dc', sol: '#b8664a', intensite: 0.35 } },
  });
  const b = d.oeuvres.find((o) => o.id === 'oeuvre_batterie_sel');
  assert.deepEqual([b.cartel, b.cartelNoeud], ['Texte', 'cartel_batterie_sel']);
  assert.deepEqual([d.lumieres[0].intensite, d.lumieres[0].angle, d.lumieres[0].ombre], [12, 0.454, true]);
  assert.equal(d.rendu.agx, true);
  assert.equal(d.rendu.ambiance.intensite, 0.35);
});

test('six salles ouvertes (plan 6 salles), œuvres complètes et identifiants uniques', () => {
  assert.deepEqual(SALLES.map((s) => [s.id, s.ouverte, s.oeuvres.length]), [
    ['savants-fous', true, 7], ['concours-lepine', true, 7], ['collectifs', true, 6],
    ['hasards-heureux', true, 4], ['salle-forte', true, 4], ['casino-futur', true, 8],
  ]);
  const oeuvres = SALLES.flatMap((s) => s.oeuvres);
  assert.equal(new Set(oeuvres.map((o) => o.id)).size, 36);
  for (const o of oeuvres) assert.ok(o.annee >= 2006 && o.annee <= 2046 && o.titre && o.cartel && o.alt && o.forme, o.id);
  // Faits réels : jusqu'en 2026, avec une source ; découvertes imaginées : après 2026, sans source.
  for (const o of oeuvres) {
    if (o.reel) assert.ok(o.annee <= 2026 && o.source && o.alt.includes('Fait réel'), o.id);
    else assert.ok(o.annee > 2026 && !o.source, o.id);
  }
  assert.equal(oeuvres.filter((o) => o.reel).length, 16);
  assert.doesNotMatch(JSON.stringify(SALLES), /neuralink|\u2014/i);
  assert.equal(salleParDefaut().id, 'hasards-heureux');
});

test('les portes forment une boucle qui passe par les six salles', () => {
  let id = 'savants-fous';
  const vues = [];
  for (let i = 0; i < 6; i++) {
    vues.push(id);
    assert.equal(voisines(voisines(id).suivante.id).precedente.id, id);
    id = voisines(id).suivante.id;
  }
  assert.equal(id, 'savants-fous');
  assert.equal(new Set(vues).size, 6);
  assert.deepEqual(voisines('inconnue'), {});
});

test('noms de fichiers attendus et variantes acceptées', () => {
  assert.deepEqual(trouverSalle('savants-fous').fichiers, { glb: 'savants_fous.glb', json: 'savants_fous.json' });
  assert.deepEqual(nomsPossibles(trouverSalle('salle-forte'), 'salle_forte.glb'), ['salle_forte.glb', 'salle-forte.glb', 'la_salle_forte.glb']);
  assert.ok(nomsPossibles(trouverSalle('savants-fous'), 'savants_fous.json').includes('les_savants_fous.json'));
});

test('un fichier de salle avec ses propres œuvres remplace les provisoires', () => {
  const d = normaliserSalle(trouverSalle('collectifs'), {
    oeuvres: [
      { id: 'oeuvre_reseau', noeud: 'oeuvre_reseau', titre: 'Le Réseau Électrique Citoyen' },
      { id: 'oeuvre_autre', titre: 'Autre', cartel: 'Texte' },
    ],
  });
  assert.deepEqual(d.oeuvres.map((o) => [o.id, o.noeud]).sort(), [
    ['oeuvre_autre', undefined], ['oeuvre_reseau_electrique_citoyen', 'oeuvre_reseau'],
  ]);
});
