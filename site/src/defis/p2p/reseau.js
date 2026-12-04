// Visite à plusieurs : connexion directe entre navigateurs (WebRTC) avec Trystero.
// Aucun serveur à nous : des relais Nostr publics servent seulement à se présenter (signalisation),
// chiffrée avec le code du salon. Ensuite, lieux et messages vont de navigateur à navigateur.
// La bibliothèque n'est chargée qu'à la demande : les visiteurs seuls ne la téléchargent jamais.

import { etatValide, messageValide, poseValide } from './logique.js';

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
export async function rejoindre(code, { surPersonnes, surMessage, surPose = () => {}, surErreur = () => {} }) {
  const [{ joinRoom, getRelaySockets }, { ouvrirSecours, BATTEMENT_MS }] = await Promise.all([import('trystero'), import('./secours.js')]);
  // `?secours` dans l'adresse coupe la liaison directe : sert à essayer le chemin de secours sur une machine.
  const forcerSecours = new URLSearchParams(location.search).has('secours');
  // identity « none » : une identité neuve par onglet, rien n'est gardé dans le navigateur.
  const options = { appId: APP_ID, password: code, identity: 'none', maxUsers: MAX_PERSONNES };
  if (RELAIS_TURN.length) options.turnConfig = RELAIS_TURN;
  if (forcerSecours) options.rtcConfig = { iceServers: [], iceTransportPolicy: 'relay' };
  const salon = joinRoom(options, code);

  // ---- chemin de secours par les relais (voir secours.js)
  const monId = Math.random().toString(36).slice(2, 10);
  let dernierEtat = { pseudo: '', lieu: '#/' };
  let secoursActif = false;
  let battement = 0;
  const parSecours = new Map(); // id -> { pseudo, lieu, vu }
  const dejaRecus = new Set();
  let relais = Object.keys(getRelaySockets());
  if (!relais.length) {
    await new Promise((r) => setTimeout(r, 800));
    relais = Object.keys(getRelaySockets());
  }
  // Rien avant de connaître le pseudo : sinon les autres verraient passer un « Anonyme ».
  const publierEtat = () => (dernierEtat.pseudo ? secours.publier({ t: 'etat', id: monId, ...dernierEtat }).catch(() => {}) : null);
  function activerSecours(annoncer) {
    if (secoursActif) return;
    secoursActif = true;
    publierEtat();
    battement = setInterval(() => {
      publierEtat();
      const limite = Date.now() - BATTEMENT_MS * 3;
      for (const [id, p] of parSecours) if (p.vu < limite) parSecours.delete(id);
      signaler();
    }, BATTEMENT_MS);
    if (annoncer) surErreur({ code: 'secours', texte: 'La liaison directe est bloquée par le réseau : vos positions et vos messages passent par les relais publics, chiffrés avec le code du salon.' });
  }
  function recevoirMessage(donnee) {
    const m = messageValide(donnee);
    if (!m) return;
    const cle = `${m.auteur}|${m.quand}|${m.texte}`;
    if (dejaRecus.has(cle)) return;
    dejaRecus.add(cle);
    surMessage(m);
  }
  const secours = await ouvrirSecours({
    appId: APP_ID, code, relais,
    surDonnee: (d) => {
      if (!d || typeof d.id !== 'string' || d.id === monId) return;
      activerSecours(false);
      if (d.t === 'etat') {
        const e = typeof d.pseudo === 'string' && d.pseudo.trim() ? etatValide(d) : null;
        // Un nouvel appareil se présente : on lui répond aussitôt, sans attendre le battement.
        if (e && !parSecours.has(d.id)) publierEtat();
        if (e) parSecours.set(d.id, { ...e, vu: Date.now() });
      } else if (d.t === 'pose') {
        const p = poseValide(d.p);
        if (p) surPose(p);
        return;
      } else if (d.t === 'depart') parSecours.delete(d.id);
      else if (d.t === 'message') recevoirMessage(d.m);
      signaler();
    },
  });

  salon.onError((e) => {
    console.warn('Visite à plusieurs :', e.code, e);
    if (e.code === 'peer-connect-failed' || e.code === 'handshake-failed') activerSecours(true);
    else if (ERREURS[e.code]) surErreur({ code: e.code, texte: ERREURS[e.code], relais: Boolean(e.turnConfigured) });
  });
  if (forcerSecours) activerSecours(true);
  // Sans attendre que le navigateur renonce à la liaison directe (15 à 30 s) : après 3 s sans compagnon
  // relié directement, on se présente aussi par les relais. Si la liaison directe arrive ensuite, elle
  // prend le relais et les doublons sont écartés.
  const attente = setTimeout(() => {
    if (!directes().length) activerSecours(false);
  }, 3000);
  // Page fermée ou rechargée : on prévient les autres pour ne pas laisser de compagnon fantôme.
  const auRevoir = () => {
    if (secoursActif) secours.publier({ t: 'depart', id: monId }).catch(() => {});
  };
  addEventListener('pagehide', auRevoir);
  const etat = salon.makeUserState('etat', { pseudo: '', lieu: '#/' });
  const message = salon.makeAction('message');

  const directes = () => Object.entries(etat.getAll())
    .filter(([id]) => {
      const meta = etat.getMeta(id);
      return meta && !meta.self && meta.online;
    })
    .map(([id, valeur]) => ({ id, ...etatValide(valeur) }))
    .filter((p) => p.pseudo);
  // Une personne jointe des deux façons n'apparaît qu'une fois : la liaison directe l'emporte.
  const personnes = () => {
    const liste = directes();
    for (const [id, p] of parSecours) if (!liste.some((q) => q.pseudo === p.pseudo)) liste.push({ id: `secours-${id}`, pseudo: p.pseudo, lieu: p.lieu });
    return liste;
  };
  const signaler = () => surPersonnes(personnes());

  etat.onChange((valeur, { self }) => {
    if (!self) signaler();
  });
  salon.onPeerJoin(signaler);
  salon.onPeerLeave(signaler);
  message.onMessage(recevoirMessage);
  const pose = salon.makeAction('pose');
  pose.onMessage((d) => {
    const p = poseValide(d);
    if (p) surPose(p);
  });
  let dernierePoseSecours = 0;

  return {
    partager: (valeur) => {
      dernierEtat = valeur;
      if (secoursActif) publierEtat();
      return etat.set(valeur);
    },
    /** Position 3D : à chaque appel en liaison directe, une fois par seconde au plus par les relais. */
    envoyerPose: (p) => {
      pose.send(p).catch(() => {});
      if (secoursActif && Date.now() - dernierePoseSecours >= 1000) {
        dernierePoseSecours = Date.now();
        secours.publier({ t: 'pose', id: monId, p }).catch(() => {});
      }
    },
    envoyer: async (m) => {
      dejaRecus.add(`${m.auteur}|${m.quand}|${m.texte}`);
      if (secoursActif) await secours.publier({ t: 'message', id: monId, m });
      return message.send(m);
    },
    quitter: () => {
      clearTimeout(attente);
      removeEventListener('pagehide', auRevoir);
      clearInterval(battement);
      if (secoursActif) secours.publier({ t: 'depart', id: monId }).catch(() => {});
      setTimeout(() => secours.fermer(), 300);
      salon.leave();
    },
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
