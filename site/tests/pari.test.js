import assert from 'node:assert/strict';
import { test } from 'node:test';
import {
  annonceCroupier, cartes, chanceJuste, cote, jouer, MARGE, profilVide, tirer,
} from '../src/defis/pari/logique.js';
import { SALLES } from '../src/salles/registre.js';

const paquet = cartes(SALLES);

test('pari : une carte par œuvre, faits réels et inventions mêlés', () => {
  assert.ok(paquet.length >= 30);
  assert.ok(paquet.some((c) => c.reel) && paquet.some((c) => !c.reel));
  assert.ok(paquet.filter((c) => c.reel).every((c) => c.source && c.annee <= 2026));
});

test('pari : le croupier devine sans connaître la carte jouée, et voit juste le plus souvent', () => {
  const justes = paquet.filter((c) => (annonceCroupier(paquet, c, 0).pense === 'reel') === c.reel).length;
  assert.ok(justes / paquet.length >= 0.8, `${justes} sur ${paquet.length}`);
  const sansBluff = annonceCroupier(paquet, paquet[0], 0, () => 0);
  assert.equal(sansBluff.bluff, false);
  const bluff = annonceCroupier(paquet, paquet[0], 5, () => 0);
  assert.equal(bluff.bluff, true);
  assert.notEqual(bluff.annonce, bluff.pense);
});

test('pari : la maison apprend, baisse sa cote où l’on réussit et tire là où l’on se trompe', () => {
  let profil = profilVide();
  const forte = paquet.find((c) => c.salleId === 'salle-forte' && c.reel);
  const p0 = chanceJuste(profil, forte);
  for (let i = 0; i < 4; i++) profil = jouer(profil, forte, 'reel', 10, cote(p0)).profil;
  assert.ok(chanceJuste(profil, forte) > p0);
  assert.ok(cote(chanceJuste(profil, forte)) < cote(p0));
  assert.equal(profil.serie, 4);
  const piege = paquet.find((c) => c.salleId === 'collectifs' && !c.reel);
  for (let i = 0; i < 4; i++) profil = jouer(profil, piege, 'reel', 10, 1.5).profil;
  assert.equal(profil.serie, 0);
  let tiragesPiege = 0;
  let x = 7;
  const alea = () => ((x = (x * 16807) % 2147483647) - 1) / 2147483646;
  for (let i = 0; i < 400; i++) if (tirer(paquet, { ...profil, vues: [] }, alea).salleId === 'collectifs') tiragesPiege += 1;
  const part = paquet.filter((c) => c.salleId === 'collectifs').length / paquet.length;
  assert.ok(tiragesPiege / 400 > part, `${tiragesPiege} tirages sur 400`);
});

test('pari : cote juste moins la marge, gain seulement si l’on trouve', () => {
  assert.equal(cote(0.5), Math.round(((1 - MARGE) / 0.5) * 10) / 10);
  const c = paquet.find((k) => !k.reel);
  assert.equal(jouer(profilVide(), c, 'imagine', 10, 2).gain, 20);
  assert.equal(jouer(profilVide(), c, 'reel', 10, 2).gain, 0);
});
