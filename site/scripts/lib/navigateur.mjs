// Pilotage d'un Chrome ou d'un Edge déjà installé, sans dépendance (protocole DevTools).
import { spawn } from 'node:child_process';
import { existsSync } from 'node:fs';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';

const CANDIDATS = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome',
  '/usr/bin/chromium',
  '/usr/bin/chromium-browser',
];

export const trouverNavigateur = () => CANDIDATS.find((chemin) => chemin && existsSync(chemin)) ?? null;

const dodo = (ms) => new Promise((r) => setTimeout(r, ms));

export async function ouvrirNavigateur(executable) {
  const profil = await mkdtemp(join(tmpdir(), 'musee-images-'));
  const processus = spawn(
    executable,
    ['--headless=new', '--remote-debugging-port=0', `--user-data-dir=${profil}`, '--use-angle=swiftshader',
      '--enable-unsafe-swiftshader', '--no-first-run', 'about:blank'],
    { stdio: 'ignore' },
  );

  async function fermer() {
    const fini = new Promise((r) => processus.once('exit', r));
    if (processus.exitCode === null) {
      processus.kill();
      await Promise.race([fini, dodo(3000)]);
    }
    await rm(profil, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }).catch(() => {});
  }

  try {
    let page;
    for (let i = 0; i < 100 && !page; i++) {
      await dodo(200);
      try {
        const [port] = (await readFile(join(profil, 'DevToolsActivePort'), 'utf8')).split('\n');
        page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((t) => t.type === 'page');
      } catch {
        /* le navigateur démarre */
      }
    }
    if (!page) throw new Error('le navigateur ne répond pas');
    const socket = new WebSocket(page.webSocketDebuggerUrl);
    await new Promise((ok, echec) => {
      socket.onopen = ok;
      socket.onerror = echec;
    });
    let numero = 0;
    const attentes = new Map();
    socket.onmessage = (message) => {
      const d = JSON.parse(message.data);
      attentes.get(d.id)?.(d);
      attentes.delete(d.id);
    };
    const envoyer = (method, params = {}) =>
      new Promise((ok, echec) => {
        const id = ++numero;
        const delai = setTimeout(() => echec(new Error(`${method} : délai dépassé`)), 180_000);
        attentes.set(id, (d) => {
          clearTimeout(delai);
          if (d.error) echec(new Error(d.error.message));
          else ok(d.result);
        });
        socket.send(JSON.stringify({ id, method, params }));
      });
    async function js(expression) {
      const r = await envoyer('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
      return r.result.value;
    }
    return {
      js,
      async aller(url, condition) {
        await envoyer('Page.navigate', { url });
        for (let i = 0; i < 600; i++) {
          await dodo(200);
          if (await js(condition).catch(() => false)) return;
        }
        throw new Error(`page non prête : ${url}`);
      },
      async fermer() {
        socket.close();
        await fermer();
      },
    };
  } catch (erreur) {
    await fermer();
    throw erreur;
  }
}
