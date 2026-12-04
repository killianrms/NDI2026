// Visite à plusieurs, chemin de secours : quand le réseau bloque la liaison directe (partage de connexion,
// Wi-Fi qui isole les appareils), lieux et messages passent par les mêmes relais Nostr publics que la
// signalisation. Rien n'est lisible par eux : chaque message est chiffré (AES-GCM) avec une clé tirée du
// code du salon. Les événements sont « éphémères » (types 20000 à 29999) : les relais ne les gardent pas.
// Toujours aucun serveur à nous, aucun compte.

import { schnorr } from '@noble/secp256k1';

const HEX = (octets) => Array.from(octets, (o) => o.toString(16).padStart(2, '0')).join('');
const B64 = (octets) => btoa(String.fromCharCode(...octets));
const DE_B64 = (texte) => Uint8Array.from(atob(texte), (c) => c.charCodeAt(0));
const maintenant = () => Math.floor(Date.now() / 1000);
const TOLERANCE_HORLOGE = 120; // secondes : on accepte les événements un peu décalés
export const BATTEMENT_MS = 15_000;

async function sha256(texte) {
  return new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(texte)));
}

/** Sujet (étiquette publique, sans rien révéler du code) et type d'événement éphémère du salon. */
export async function sujetDe(appId, code) {
  const sujet = HEX(await sha256(`${appId}|secours|${code}`)).slice(0, 40);
  return { sujet, type: 20000 + (parseInt(sujet.slice(0, 6), 16) % 10000) };
}

async function cleDe(appId, code) {
  const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(code), 'PBKDF2', false, ['deriveKey']);
  return crypto.subtle.deriveKey(
    { name: 'PBKDF2', salt: new TextEncoder().encode(`${appId}|secours`), iterations: 100_000, hash: 'SHA-256' },
    base, { name: 'AES-GCM', length: 256 }, false, ['encrypt', 'decrypt'],
  );
}

/**
 * Ouvre le chemin de secours sur les relais donnés. `surDonnee(objet)` reçoit chaque message déchiffré
 * d'un autre appareil. Rend { publier(objet), fermer() }.
 */
export async function ouvrirSecours({ appId, code, relais, surDonnee }) {
  const { sujet, type } = await sujetDe(appId, code);
  const cle = await cleDe(appId, code);
  const { secretKey: secret, publicKey } = schnorr.keygen();
  const auteur = HEX(publicKey);
  const abonnement = HEX(crypto.getRandomValues(new Uint8Array(8)));
  const vus = new Set();
  const sockets = [];
  // Trames récentes, renvoyées à chaque relais qui s'ouvre : rien n'est perdu pendant la connexion.
  const recentes = [];
  let ferme = false;

  async function recevoir(evenement) {
    if (!evenement || evenement.pubkey === auteur || vus.has(evenement.id)) return;
    vus.add(evenement.id);
    if (vus.size > 500) vus.delete(vus.values().next().value);
    try {
      const [iv, chiffre] = evenement.content.split('.').map(DE_B64);
      const clair = await crypto.subtle.decrypt({ name: 'AES-GCM', iv }, cle, chiffre);
      surDonnee(JSON.parse(new TextDecoder().decode(clair)));
    } catch {
      // autre salon, message altéré ou mauvais code : ignoré
    }
  }

  function connecter(url, essai = 0) {
    if (ferme) return;
    let ws;
    try {
      ws = new WebSocket(url);
    } catch {
      return;
    }
    sockets.push(ws);
    ws.onopen = () => {
      ws.send(JSON.stringify(['REQ', abonnement, { kinds: [type], '#x': [sujet], since: maintenant() - TOLERANCE_HORLOGE }]));
      const limite = Date.now() - 10_000;
      for (const r of recentes) if (r.quand > limite) ws.send(r.trame);
    };
    ws.onmessage = (m) => {
      try {
        const [nature, , evenement] = JSON.parse(m.data);
        if (nature === 'EVENT') recevoir(evenement);
      } catch {
        // message de relais illisible
      }
    };
    ws.onclose = () => {
      sockets.splice(sockets.indexOf(ws), 1);
      if (!ferme && essai < 5) setTimeout(() => connecter(url, essai + 1), 2000 * (essai + 1));
    };
  }
  relais.forEach((url) => connecter(url));

  return {
    async publier(objet) {
      const iv = crypto.getRandomValues(new Uint8Array(12));
      const chiffre = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, cle, new TextEncoder().encode(JSON.stringify(objet))));
      const corps = { pubkey: auteur, created_at: maintenant(), kind: type, tags: [['x', sujet]], content: `${B64(iv)}.${B64(chiffre)}` };
      const id = await sha256(JSON.stringify([0, corps.pubkey, corps.created_at, corps.kind, corps.tags, corps.content]));
      const signe = { ...corps, id: HEX(id), sig: HEX(await schnorr.signAsync(id, secret)) };
      const trame = JSON.stringify(['EVENT', signe]);
      recentes.push({ trame, quand: Date.now() });
      if (recentes.length > 20) recentes.shift();
      for (const ws of sockets) if (ws.readyState === 1) ws.send(trame);
    },
    ouverts: () => sockets.filter((ws) => ws.readyState === 1).length,
    fermer() {
      ferme = true;
      for (const ws of sockets) {
        try {
          ws.send(JSON.stringify(['CLOSE', abonnement]));
          ws.close();
        } catch {
          // déjà fermée
        }
      }
    },
  };
}
