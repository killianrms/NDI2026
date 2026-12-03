import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { CLIPS, urlTenue } from '../src/trois/personnage.js';

test('tenue choisie dans l’adresse', () => {
  assert.equal(urlTenue('/modeles/visiteur.glb', ''), '/modeles/visiteur.glb');
  assert.equal(urlTenue('/modeles/visiteur.glb', '?visiteur=2'), '/modeles/visiteur-2.glb');
});

for (const nom of ['visiteur', 'visiteur-2']) {
  test(`${nom}.glb : poids, animations et textures`, () => {
    const glb = readFileSync(new URL(`../public/modeles/${nom}.glb`, import.meta.url));
    assert.ok(glb.length < 8 * 1024 * 1024);
    const longueur = glb.readUInt32LE(12);
    const json = JSON.parse(glb.subarray(20, 20 + longueur).toString('utf8'));
    assert.deepEqual(json.animations.map((a) => a.name).sort(), [...CLIPS].sort());
    assert.ok(json.nodes.some((n) => n.extras?.vitesse_marche > 0 && n.extras.vitesse_course > 0));
    const binaire = glb.subarray(20 + longueur + 8);
    for (const image of json.images) {
      const vue = json.bufferViews[image.bufferView];
      const d = binaire.subarray(vue.byteOffset ?? 0, (vue.byteOffset ?? 0) + vue.byteLength);
      let l;
      let h;
      if (image.mimeType === 'image/png') [l, h] = [d.readUInt32BE(16), d.readUInt32BE(20)];
      else {
        let i = 2;
        while (d[i + 1] < 0xc0 || d[i + 1] > 0xc2) i += 2 + d.readUInt16BE(i + 2);
        [h, l] = [d.readUInt16BE(i + 5), d.readUInt16BE(i + 7)];
      }
      assert.ok(l <= 2048 && h <= 2048, `${image.name} : ${l} x ${h}`);
    }
  });
}
