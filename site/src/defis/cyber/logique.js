// Mission cyber de la Salle Forte : données et vérification des trois énigmes, sans DOM.
// Deux failles d'aujourd'hui (hameçonnage, force brute) et une faille imaginée de 2044.

export const MISSION = {
  titre: 'Cyber Escape Challenge : retrouver le Lien Neuronal 1',
  recit: 'Cette nuit, le Lien Neuronal 1 a disparu de sa vitrine. Le voleur n’a rien forcé : il est passé par trois failles. Retrouvez-les une à une pour rouvrir le coffre.',
};

// ---------------------------------------------------------------- énigme 1 : hameçonnage

export const COURRIEL = {
  categorie: 'Sécurité web et ingénierie sociale',
  intro: 'À 1 h 52, le gardien de nuit a reçu ce message, puis a cliqué. Sélectionnez tous les éléments qui auraient dû l’alerter.',
  elements: [
    { id: 'expediteur', texte: 'De : Service sécurité <securite@musee-reussites-badge.co>', piege: true,
      explication: 'L’adresse ressemble à celle du musée, mais le domaine est différent : musee-reussites-badge.co.' },
    { id: 'objet', texte: 'Objet : Votre badge expire dans 10 minutes', piege: true,
      explication: 'L’urgence artificielle pousse à agir sans réfléchir.' },
    { id: 'salut', texte: 'Bonjour,', piege: false,
      explication: 'Une formule de politesse banale ne prouve rien, dans un sens comme dans l’autre.' },
    { id: 'lien', texte: 'Renouvelez-le ici : https://musee-reussites.fr/badge (le lien mène en réalité à badge-renouvel.xyz)', piege: true,
      explication: 'Le texte affiché et l’adresse réelle du lien ne correspondent pas : survolez toujours un lien avant de cliquer.' },
    { id: 'piece', texte: 'Pièce jointe : badge_nouveau.pdf.exe', piege: true,
      explication: 'Une double extension cache un programme (.exe) derrière un faux document.' },
    { id: 'signature', texte: 'L’équipe de la direction', piege: false,
      explication: 'Une signature vague est courante, mais seule elle ne suffit pas à conclure.' },
  ],
};

export function verifierCourriel(choisis) {
  const attendus = COURRIEL.elements.filter((e) => e.piege).map((e) => e.id);
  const ensemble = new Set(choisis);
  const manques = attendus.filter((id) => !ensemble.has(id));
  const exces = [...ensemble].filter((id) => !attendus.includes(id));
  return { reussi: manques.length === 0 && exces.length === 0, manques, exces };
}

// ---------------------------------------------------------------- énigme 2 : force brute

export const JOURNAL = {
  categorie: 'Investigation numérique (forensique)',
  intro: 'Le journal des badges de la nuit. Le voleur a deviné un code. Quel badge a-t-il utilisé ?',
  lignes: [
    { heure: '01:58:02', porte: 'Salle Forte', badge: 'Gardien 07', resultat: 'accepté' },
    { heure: '02:10:11', porte: 'Salle Forte', badge: 'Conservatrice 02', resultat: 'refusé' },
    { heure: '02:10:14', porte: 'Salle Forte', badge: 'Conservatrice 02', resultat: 'refusé' },
    { heure: '02:10:17', porte: 'Salle Forte', badge: 'Conservatrice 02', resultat: 'refusé' },
    { heure: '02:10:20', porte: 'Salle Forte', badge: 'Conservatrice 02', resultat: 'refusé' },
    { heure: '02:10:23', porte: 'Salle Forte', badge: 'Conservatrice 02', resultat: 'refusé' },
    { heure: '02:10:26', porte: 'Salle Forte', badge: 'Conservatrice 02', resultat: 'accepté' },
    { heure: '02:31:40', porte: 'Hall', badge: 'Gardien 07', resultat: 'accepté' },
  ],
  choix: ['Gardien 07', 'Conservatrice 02', 'Aucun : la porte était ouverte'],
  reponse: 'Conservatrice 02',
  explication: 'Six essais en quinze secondes, puis un succès : c’est une attaque par force brute. La conservatrice était en congé. Un blocage après trois échecs et une double authentification l’auraient arrêtée.',
};

export const verifierJournal = (choix) => ({ reussi: choix === JOURNAL.reponse });

// ---------------------------------------------------------------- énigme 3 : faille de 2044 (imaginée)

export const REGISTRE = {
  categorie: 'Cryptographie : signatures et rejeu',
  faille: 'CVE-2044-0420 (faille imaginée, gravité 10 sur 10)',
  intro: 'En 2044, chaque œuvre appartient au registre du musée, tenu sur une chaîne de blocs. La faille CVE-2044-0420 permet de rejouer une signature déjà utilisée. Quelle transaction est le rejeu qui a sorti le Lien Neuronal 1 du registre ?',
  transactions: [
    { id: 'T-1', oeuvre: 'Lien Neuronal 1', de: 'Musée', vers: 'Atelier de restauration', numero: 41, signature: '7f3a…c9' },
    { id: 'T-2', oeuvre: 'Lien Neuronal 1', de: 'Atelier de restauration', vers: 'Musée', numero: 42, signature: '2b8e…11' },
    { id: 'T-3', oeuvre: 'Passeport Martien', de: 'Musée', vers: 'Exposition itinérante', numero: 43, signature: 'd04c…7a' },
    { id: 'T-4', oeuvre: 'Lien Neuronal 1', de: 'Musée', vers: 'Portefeuille 0x9e…f2', numero: 41, signature: '7f3a…c9' },
  ],
  reponse: 'T-4',
  explication: 'T-4 recopie le numéro d’ordre 41 et la signature de T-1 : le registre a accepté deux fois la même autorisation. La parade : refuser tout numéro d’ordre déjà vu (un nonce unique par transaction), comme les chaînes de blocs actuelles le font déjà.',
};

export const verifierRegistre = (choix) => ({ reussi: choix === REGISTRE.reponse });

export const LECONS = [
  'Vérifier l’expéditeur et l’adresse réelle d’un lien avant de cliquer.',
  'Bloquer un compte après quelques échecs et exiger une double authentification.',
  'Refuser une autorisation déjà utilisée : chaque transaction porte un numéro unique.',
];
