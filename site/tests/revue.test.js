import assert from 'node:assert/strict';
import { mkdir, mkdtemp, readFile, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { ecrireJournal, lireJournal } from '../src/enquete/logique.js';
import { nomsPossibles } from '../src/salles/registre.js';
import { qualiteValide } from '../src/trois/rendu.js';
import { synchroniser } from '../scripts/lib/copie.mjs';

const muet = { log() {}, warn() {} };

test('copie des salles : une source disparue retire la copie périmée', async () => {
  const racine = await mkdtemp(join(tmpdir(), 'copie-'));
  const source = join(racine, 'web');
  const destination = join(racine, 'salles');
  await mkdir(source);
  await mkdir(destination);
  const salle = { id: 'x', nom: 'Salle X', fichiers: { glb: 'x.glb', json: 'x.json' } };
  await writeFile(join(source, 'x.json'), '{}');
  await writeFile(join(destination, 'x.glb'), 'ancien');
  const bilan = await synchroniser({ source, destination, salles: [salle], nomsPossibles, journal: muet });
  assert.deepEqual(bilan, { copies: ['x.json'], retires: ['x.glb'], absents: [] });
  assert.equal(await readFile(join(destination, 'x.json'), 'utf8'), '{}');
  await assert.rejects(stat(join(destination, 'x.glb')));
  await rm(racine, { recursive: true, force: true });
});

test('journal d’enquête : après une écriture refusée, la mémoire de session fait foi', () => {
  const ancien = JSON.stringify([{ choix: 'a-verifier' }]);
  const plein = { getItem: () => ancien, setItem() { throw new Error('quota'); } };
  const journal = [{ choix: 'a-verifier' }, { choix: 'acceptee' }];
  assert.equal(ecrireJournal('quota', journal, plein), false);
  assert.equal(lireJournal('quota', plein).length, 2);
  const libre = new Map();
  const ok = { getItem: (k) => libre.get(k) ?? null, setItem: (k, v) => libre.set(k, v) };
  assert.equal(ecrireJournal('quota', journal.slice(0, 1), ok), true);
  assert.equal(lireJournal('quota', ok).length, 1);
});

test('préférence de qualité : seules les clés propres sont acceptées', () => {
  assert.equal(qualiteValide('basse'), 'basse');
  for (const v of ['toString', 'constructor', '__proto__', null, 42]) assert.equal(qualiteValide(v), 'auto');
});
