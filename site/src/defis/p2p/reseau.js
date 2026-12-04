// Visite à plusieurs : connexion directe entre navigateurs (WebRTC) avec Trystero.
// Aucun serveur à nous : des relais Nostr publics servent seulement à se présenter (signalisation),
// chiffrée avec le code du salon. Ensuite, lieux et messages vont de navigateur à navigateur.
// La bibliothèque n'est chargée qu'à la demande : les visiteurs seuls ne la téléchargent jamais.

import { etatValide, messageValide } from './logique.js';

export const APP_ID = 'ndi2026-musee-reussites';
export const MAX_PERSONNES = 6;

/**
 * Rejoint le salon `code`. Les rappels reçoivent des données déjà validées.
 * Rend { partager(etat), envoyer(message), quitter() }.
 */
export async function rejoindre(code, { surPersonnes, surMessage }) {
  const { joinRoom } = await import('trystero');
  // identity « none » : une identité neuve par onglet, rien n'est gardé dans le navigateur.
  const salon = joinRoom({ appId: APP_ID, password: code, identity: 'none', maxUsers: MAX_PERSONNES }, code);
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
