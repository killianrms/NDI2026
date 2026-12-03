// Prépare les images de la visite guidée dans public/visite :
// 1. rendus Blender de ../musee/rendus (lecture seule), réduits et compressés en WebP ;
// 2. à défaut, captures des salles Three.js.
// Seules les salles dont les sources ont changé sont refaites. Sans navigateur Chrome ou Edge,
// les images existantes sont conservées et le script ne fait pas échouer la construction.
import { createHash } from 'node:crypto';
import { mkdir, readFile, readdir, rm, stat, writeFile } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { SALLES } from '../src/salles/registre.js';
import { ouvrirNavigateur, trouverNavigateur } from './lib/navigateur.mjs';
import { choisirRendus, dossiersPossibles, lireAlternatives, rangIteration } from './lib/rendus.mjs';

const site = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const rendus = resolve(site, '..', 'musee', 'rendus');
const sortie = join(site, 'public', 'visite');
const fichierManifeste = join(sortie, 'manifeste.json');
const LARGEURS = [640, 1280, 1920];
const QUALITE = 0.8;
// Tout changement de ces fichiers modifie les captures.
const SOURCES_CAPTURE = ['src/trois/formes.js', 'src/trois/salle-remplacement.js', 'src/trois/scene.js',
  'src/salles/contenus.js', 'src/salles/registre.js', 'src/salles/disposition.js', 'outils/capture.js'];
const force = process.argv.includes('--force');

const lister = (dossier) => readdir(dossier, { withFileTypes: true }).catch(() => []);
const lireTexte = (chemin) => readFile(chemin, 'utf8').catch(() => '');

/** Écarte une image en cours d'écriture par le rendu. */
async function imageComplete(chemin) {
  const octets = await readFile(chemin).catch(() => null);
  if (!octets || octets.length < 64) return false;
  if (/\.png$/i.test(chemin)) return octets.subarray(-8, -4).toString('latin1') === 'IEND';
  if (/\.jpe?g$/i.test(chemin)) return octets.at(-2) === 0xff && octets.at(-1) === 0xd9;
  return octets.readUInt32LE(4) + 8 <= octets.length;
}

async function iterations(salle) {
  for (const nom of dossiersPossibles(salle)) {
    const dossier = join(rendus, nom);
    const entrees = await lister(dossier);
    if (!entrees.length) continue;
    const resultat = [];
    const candidats = [{ rang: 0, chemin: dossier }];
    for (const e of entrees) {
      const rang = rangIteration(e.name);
      if (e.isDirectory() && rang !== null) candidats.push({ rang, chemin: join(dossier, e.name) });
    }
    for (const { rang, chemin } of candidats) {
      const fichiers = [];
      for (const e of await lister(chemin)) {
        const complet = join(chemin, e.name);
        if (e.isFile() && /\.(png|jpe?g|webp)$/i.test(e.name) && (await imageComplete(complet))) {
          fichiers.push({ nom: e.name, chemin: complet });
        }
      }
      resultat.push({ rang, fichiers });
    }
    if (resultat.some((i) => i.fichiers.length)) return { dossier, iterations: resultat };
  }
  return { dossier: null, iterations: [] };
}

async function empreinte(elements) {
  const h = createHash('sha256');
  for (const element of elements) h.update(String(element)).update('\n');
  return h.digest('hex').slice(0, 16);
}

const trace = async (chemin) => {
  const s = await stat(chemin).catch(() => null);
  return s ? `${relative(site, chemin)}:${s.size}:${Math.round(s.mtimeMs)}` : '';
};

async function planifier(salle) {
  const { dossier, iterations: liste } = await iterations(salle);
  const choix = choisirRendus(salle, liste);
  const alternatives = new Map([
    ...lireAlternatives(await lireTexte(join(rendus, 'alt.md'))),
    ...(dossier ? lireAlternatives(await lireTexte(join(dossier, 'alt.md'))) : []),
  ]);
  const altDe = (fichier) => alternatives.get(relative(rendus, fichier.chemin).replaceAll('\\', '/'));
  // Avec une vue d'ensemble rendue, une œuvre sans plan propre en est un détail ;
  // sinon les plans manquants sont capturés dans la scène 3D.
  const captures = [
    ...(choix.ensemble ? [] : ['ensemble']),
    // Un fait réel n'est pas dans les anciens rendus Blender : il est photographié, pas recadré.
    ...salle.oeuvres.filter((o) => !choix.oeuvres[o.id] && (!choix.ensemble || o.reel)).map((o) => o.id),
  ];
  const selection = [choix.ensemble, ...Object.values(choix.oeuvres)].filter(Boolean);
  const elements = [JSON.stringify(salle.rendus ?? null), salle.oeuvres.map((o) => o.id).join()];
  for (const f of selection) elements.push(await trace(f.chemin), altDe(f) ?? '');
  if (captures.length) {
    for (const f of SOURCES_CAPTURE) elements.push(await lireTexte(join(site, f)));
    for (const f of Object.values(salle.fichiers ?? {})) elements.push(await trace(join(site, 'public', 'salles', f)));
  }
  return { salle, choix, captures, altDe, signature: await empreinte(elements) };
}

async function encoder(navigateur, url, destination, prefixe) {
  const resultat = await navigateur.js(`(async () => {
    const image = await createImageBitmap(await (await fetch(${JSON.stringify(url)})).blob());
    const largeurs = [...new Set(${JSON.stringify(LARGEURS)}.map((l) => Math.min(l, image.width)))];
    const sorties = [];
    for (const w of largeurs) {
      const toile = new OffscreenCanvas(w, Math.round(image.height * w / image.width));
      const c = toile.getContext('2d');
      c.imageSmoothingQuality = 'high';
      c.drawImage(image, 0, 0, toile.width, toile.height);
      const blob = await toile.convertToBlob({ type: 'image/webp', quality: ${QUALITE} });
      const donnees = await new Promise((ok) => { const f = new FileReader(); f.onload = () => ok(f.result); f.readAsDataURL(blob); });
      sorties.push({ w, donnees: donnees.split(',')[1] });
    }
    return { largeur: image.width, hauteur: image.height, sorties };
  })()`);
  await mkdir(destination, { recursive: true });
  const sources = [];
  for (const { w, donnees } of resultat.sorties) {
    const nom = `${prefixe}-${w}.webp`;
    await writeFile(join(destination, nom), Buffer.from(donnees, 'base64'));
    sources.push({ w, src: relative(join(site, 'public'), join(destination, nom)).replaceAll('\\', '/') });
  }
  return { sources, largeur: resultat.largeur, hauteur: resultat.hauteur };
}

const dataUrl = async (chemin) => {
  const type = /\.png$/i.test(chemin) ? 'png' : /\.webp$/i.test(chemin) ? 'webp' : 'jpeg';
  return `data:image/${type};base64,${(await readFile(chemin)).toString('base64')}`;
};

async function generer(plan, navigateur, adresse) {
  const { salle, choix, captures, altDe } = plan;
  const destination = join(sortie, salle.id);
  await rm(destination, { recursive: true, force: true });
  const entree = { signature: plan.signature, ensemble: null, oeuvres: {} };
  const reglages = salle.rendus ?? {};

  async function depuisRendu(fichier, prefixe, extra) {
    await navigateur.aller('about:blank', 'true');
    const image = await encoder(navigateur, await dataUrl(fichier.chemin), destination, prefixe);
    console.log(`  ${salle.id} / ${prefixe} : ${relative(rendus, fichier.chemin).replaceAll('\\', '/')}`);
    return { origine: 'rendu', ...image, ...extra, ...(altDe(fichier) ? { alt: altDe(fichier) } : {}) };
  }

  if (choix.ensemble) {
    entree.ensemble = await depuisRendu(choix.ensemble, 'ensemble', { foyer: [0.5, 0.55], alt: reglages.altEnsemble });
  }
  for (const [i, oeuvre] of salle.oeuvres.entries()) {
    const fichier = choix.oeuvres[oeuvre.id];
    if (fichier) {
      entree.oeuvres[oeuvre.id] = await depuisRendu(fichier, oeuvre.id, { foyer: reglages.foyers?.[oeuvre.id] ?? [0.5, 0.55] });
    } else if (choix.ensemble && !oeuvre.reel) {
      const foyer = reglages.details?.[oeuvre.id] ?? [(i + 0.5) / salle.oeuvres.length, 0.62];
      const { sources, largeur, hauteur } = entree.ensemble;
      entree.oeuvres[oeuvre.id] = { origine: 'detail', sources, largeur, hauteur, foyer };
    }
  }

  if (captures.length) {
    await navigateur.aller(`${adresse}outils/capture.html?salle=${salle.id}`, 'Boolean(window.capturePrete)');
    for (const cle of captures) {
      const { foyer, image: url } = await navigateur.js(`window.capturer(${JSON.stringify(cle)})`);
      const image = { origine: 'capture', foyer, ...(await encoder(navigateur, url, destination, cle)) };
      if (cle === 'ensemble') entree.ensemble = image;
      else entree.oeuvres[cle] = image;
    }
    console.log(`  ${salle.id} : ${captures.length} plans capturés dans la scène 3D`);
  }
  return entree;
}

async function principal() {
  let manifeste = { salles: {} };
  try {
    manifeste = JSON.parse(await readFile(fichierManifeste, 'utf8'));
  } catch {
    /* première préparation */
  }
  const aFaire = [];
  for (const salle of SALLES.filter((s) => s.ouverte)) {
    const plan = await planifier(salle);
    const connu = manifeste.salles[salle.id];
    const present =
      connu &&
      (await Promise.all(
        [connu.ensemble, ...Object.values(connu.oeuvres)]
          .flatMap((i) => i?.sources ?? [])
          .map((s) => stat(join(site, 'public', s.src)).then(() => true, () => false)),
      )).every(Boolean);
    if (force || !present || connu.signature !== plan.signature) aFaire.push(plan);
  }
  if (!aFaire.length) {
    console.log('images de la visite guidée : à jour');
    return;
  }

  const executable = trouverNavigateur();
  if (!executable || typeof WebSocket === 'undefined') {
    console.warn('images non refaites : il faut Chrome ou Edge (variable CHROME_PATH) et Node 22 ou plus récent.');
    return;
  }

  let serveur = null;
  let navigateur = null;
  try {
    let adresse = null;
    if (aFaire.some((p) => p.captures.length)) {
      const { createServer } = await import('vite');
      // Cache séparé : un serveur de développement déjà lancé n'est pas perturbé.
      serveur = await createServer({
        root: site,
        cacheDir: join(tmpdir(), 'musee-vite-capture'),
        logLevel: 'error',
        server: { port: 4188, strictPort: false, hmr: false },
      });
      await serveur.listen();
      adresse = serveur.resolvedUrls.local[0];
    }
    navigateur = await ouvrirNavigateur(executable);
    await mkdir(sortie, { recursive: true });
    for (const plan of aFaire) {
      manifeste.salles[plan.salle.id] = await generer(plan, navigateur, adresse);
      await writeFile(fichierManifeste, JSON.stringify(manifeste, null, 1) + '\n');
    }
  } finally {
    await navigateur?.fermer();
    await serveur?.close();
  }
}

await principal().catch((erreur) => {
  console.warn(`images non refaites : ${erreur.message}`);
  process.exitCode = process.argv.includes('--strict') ? 1 : 0;
});
