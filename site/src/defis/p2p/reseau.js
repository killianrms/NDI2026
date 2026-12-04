// Visite à plusieurs : connexion directe entre navigateurs (WebRTC) avec Trystero.
// Aucun serveur à nous : des relais Nostr publics servent seulement à se présenter (signalisation),
// chiffrée avec le code du salon. Ensuite, lieux et messages vont de navigateur à navigateur.
// La bibliothèque n'est chargée qu'à la demande : les visiteurs seuls ne la téléchargent jamais.

import { etatValide, messageValide } from './logique.js';

export const APP_ID = 'ndi2026-musee-reussites';
export const MAX_PERSONNES = 6;

/**
 * Relais TURN, utilisé seulement quand le réseau bloque la liaison directe (Wi-Fi qui isole les appareils,
 * pare-feu d'entreprise). Il ne fait que transmettre des paquets chiffrés de bout en bout (DTLS) : il ne lit rien.
 * Renseigné au moment de la construction : VITE_TURN_URLS (adresses séparées par des virgules),
 * VITE_TURN_USER et VITE_TURN_PASS. Vide par défaut : liaison directe seulement.
 */
const env = import.meta.env ?? {};
export const RELAIS_TURN = env.VITE_TURN_URLS
  ? [{ urls: env.VITE_TURN_URLS.split(',').map((u) => u.trim()), username: env.VITE_TURN_USER, credential: env.VITE_TURN_PASS }]
  : [];

/** Messages lisibles pour les erreurs de connexion qui comptent pour le visiteur. */
const ERREURS = {
  'peer-connect-failed': 'Votre compagnon est trouvé, mais le réseau bloque la liaison directe entre vos appareils.',
  'handshake-failed': 'Votre compagnon est trouvé, mais la liaison n’a pas pu s’établir.',
  'decrypt-failed': 'Un appareil a essayé d’entrer avec un code différent.',
  'relay-failed': 'Les relais publics qui servent à se trouver ne répondent pas : vérifiez votre connexion.',
  'room-full': `Le salon est complet (${MAX_PERSONNES} personnes au plus).`,
};

/**
 * Rejoint le salon `code`. Les rappels reçoivent des données déjà validées.
 * Rend { partager(etat), envoyer(message), quitter() }.
 */
export async function rejoindre(code, { surPersonnes, surMessage, surErreur = () => {} }) {
  const { joinRoom } = await import('trystero');
  // identity « none » : une identité neuve par onglet, rien n'est gardé dans le navigateur.
  const options = { appId: APP_ID, password: code, identity: 'none', maxUsers: MAX_PERSONNES };
  if (RELAIS_TURN.length) options.turnConfig = RELAIS_TURN;
  const salon = joinRoom(options, code);
  salon.onError((e) => {
    console.warn('Visite à plusieurs :', e.code, e);
    if (ERREURS[e.code]) surErreur({ code: e.code, texte: ERREURS[e.code], relais: Boolean(e.turnConfigured) });
  });
  const etat = salon.makeUserState('etat', { pseudo: '', lieu: '#/' });
  const message = salon.makeAction('message');

  const personnes = () => Object.entries(etat.getAll())
    .filter(([id]) => {
      const meta = etat.getMeta(id);
      return meta && !meta.self && meta.online;
    })
    .map(([id, valeur]) => ({ id, ...etatValide(valeur) }))
    .filter((p) => p.pseudo);
  const signaler = () => surPersonnes(personnes());

  etat.onChange((valeur, { self }) => {
    if (!self) signaler();
  });
  salon.onPeerJoin(signaler);
  salon.onPeerLeave(signaler);
  message.onMessage((donnee) => {
    const m = messageValide(donnee);
    if (m) surMessage(m);
  });

  return {
    partager: (valeur) => etat.set(valeur),
    envoyer: (m) => message.send(m),
    quitter: () => salon.leave(),
  };
}

/**
 * Diagnostic lisible, à lancer sur chaque appareil quand deux compagnons ne se voient pas :
 * horloge (les relais ignorent les annonces décalées de plus de 60 s), relais de rencontre ouverts,
 * et types de chemins réseau trouvés (local, public via STUN, relais TURN).
 */
export async function diagnostic() {
  const lignes = [];
  try {
    const r = await fetch(location.href.split('#')[0], { method: 'HEAD', cache: 'no-store' });
    const serveur = Date.parse(r.headers.get('date') ?? '');
    if (Number.isFinite(serveur)) {
      const ecart = Math.round((Date.now() - serveur) / 1000);
      lignes.push({ ok: Math.abs(ecart) < 30, texte: `Horloge : ${ecart === 0 ? 'à l’heure' : `décalée de ${ecart} s`}${Math.abs(ecart) >= 30 ? ' : remettez l’appareil à l’heure automatique, sinon les relais ignorent ses annonces.' : '.'}` });
    }
  } catch {
    lignes.push({ ok: false, texte: 'Horloge : impossible de la comparer à celle du site.' });
  }
  try {
    const { getRelaySockets } = await import('trystero');
    const sockets = Object.entries(getRelaySockets());
    const ouverts = sockets.filter(([, s]) => s.readyState === 1).length;
    lignes.push({ ok: ouverts > 0, texte: sockets.length ? `Relais de rencontre : ${ouverts} ouverts sur ${sockets.length}.` : 'Relais de rencontre : rejoignez d’abord un salon.' });
  } catch {
    lignes.push({ ok: false, texte: 'Relais de rencontre : bibliothèque non chargée.' });
  }
  try {
    const pc = new RTCPeerConnection({ iceServers: [{ urls: 'stun:stun.l.google.com:19302' }, ...RELAIS_TURN] });
    pc.createDataChannel('diagnostic');
    const types = new Set();
    pc.onicecandidate = (e) => {
      const type = e.candidate?.candidate.split(' ')[7];
      if (type) types.add(type);
    };
    await pc.setLocalDescription(await pc.createOffer());
    await new Promise((r) => setTimeout(r, 4000));
    pc.close();
    const noms = { host: 'local', srflx: 'public (STUN)', relay: 'relais TURN' };
    lignes.push({ ok: types.has('srflx') || types.has('relay'), texte: `Chemins réseau trouvés : ${[...types].map((t) => noms[t] ?? t).join(', ') || 'aucun'}.${types.has('relay') ? '' : RELAIS_TURN.length ? ' Le relais TURN ne répond pas.' : ' Aucun relais TURN configuré.'}` });
  } catch {
    lignes.push({ ok: false, texte: 'Chemins réseau : WebRTC indisponible dans ce navigateur.' });
  }
  const nav = ['Edg', 'Firefox', 'Chrome', 'Safari'].map((n) => navigator.userAgent.match(new RegExp(`${n}/[\\d.]+`))?.[0]).find(Boolean);
  lignes.push({ ok: true, texte: `Navigateur : ${nav ?? navigator.userAgent}.` });
  return lignes;
}
