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
