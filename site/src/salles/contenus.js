// Textes et palettes des salles provisoires. Chaque texte alternatif décrit la forme
// construite dans src/trois/formes.js : les deux se modifient ensemble.

const oeuvre = (id, annee, titre, forme, cartel, alt) => ({ id: `oeuvre_${id}`, annee, titre, forme, cartel, alt });

export const SAVANTS_FOUS = {
  palette: { mur: '#355c6b', sol: '#bfae8e', plafond: '#16272e', socle: '#e8eef0', accent: '#7ce6d6' },
  oeuvres: [
    oeuvre('implant_polyglotte', 2033, 'L’Implant Polyglotte', 'implant_polyglotte',
      'Une puce grosse comme un grain de riz, posée derrière l’oreille, traduit les langues à mesure qu’on les entend. Dans cette histoire imaginée, deux inconnus peuvent enfin discuter sans interprète.',
      'Sur un socle, une tête blanche lisse sans visage détaillé, avec une petite puce dorée sur le côté. Trois bulles de parole, rouge, jaune et bleue, flottent autour d’elle.'),
    oeuvre('photosynthese_artificielle', 2035, 'La Photosynthèse Artificielle', 'feuille',
      'Cette feuille fabriquée capte la lumière et le gaz carbonique pour produire de quoi alimenter une maison. Elle rejette de l’oxygène, comme sa cousine des jardins.',
      'Sur un socle, une grande feuille verte dressée sur sa tige, parcourue de nervures argentées. Un petit soleil jaune brille au-dessus et des bulles claires montent à côté.'),
    oeuvre('vaccin_universel', 2037, 'Le Vaccin Universel', 'seringue',
      'Une seule injection apprend au corps à reconnaître des familles entières de virus. Ses inventeurs imaginés l’ont offert à tous les pays.',
      'Sur un socle, une seringue géante penchée, au tube transparent rempli d’un liquide bleu. Elle porte un piston blanc d’un côté et une fine aiguille métallique de l’autre.'),
    oeuvre('implant_memoire', 2041, 'L’Implant de Mémoire', 'memoire',
      'Pensé pour les personnes qui perdent leurs souvenirs, cet implant les aide à les retrouver. Chacun reste seul maître de ce qu’il garde.',
      'Sur un socle, une puce carrée sombre bordée de broches dorées. Au-dessus d’elle flotte un cerveau rose stylisé, fait de deux moitiés bosselées.'),
  ],
};

export const CONCOURS_LEPINE = {
  palette: { mur: '#8a3b55', sol: '#e0c27a', plafond: '#2b1520', socle: '#fff3d6', accent: '#ffb347' },
  oeuvres: [
    oeuvre('chaussette_auto_appariante', 2029, 'La Chaussette Auto-Appariante', 'chaussettes',
      'Tissées avec un fil légèrement aimanté, deux chaussettes d’une même paire se retrouvent au fond de la machine. La chaussette orpheline appartient désormais à la légende.',
      'Sur un socle, deux chaussettes orange à bandes blanches, debout face à face. Un anneau lumineux vert flotte entre elles.'),
    oeuvre('parapluie_bulle_air', 2031, 'Le Parapluie à Bulle d’Air', 'parapluie',
      'Ce manche souffle un dôme d’air qui écarte la pluie sans toile ni baleines. Il laisse voir le ciel même sous l’averse.',
      'Sur un socle, un manche noir à poignée recourbée surmonté d’un anneau métallique. Au-dessus s’arrondit une grande bulle transparente bleutée, entourée de gouttes.'),
    oeuvre('brique_qui_pousse', 2034, 'La Brique qui Pousse', 'brique',
      'Faite de terre, de champignons et de graines, cette brique grandit quand on l’arrose. Un mur fissuré se répare alors tout seul.',
      'Sur un socle, trois briques rouges empilées en quinconce. De petites pousses vertes à deux feuilles sortent du dessus.'),
    oeuvre('traducteur_chat_humain', 2036, 'Le Traducteur Chat-Humain', 'chat',
      'Ce collier analyse miaulements et mouvements de queue pour les transformer en phrases. La première traduite réclamait un deuxième repas.',
      'Sur un socle, un chat gris assis, avec des oreilles pointues, des yeux verts et la queue dressée. Il porte un collier à boîtier lumineux et une bulle de parole blanche flotte près de sa tête.'),
  ],
};

export const COLLECTIFS = {
  palette: { mur: '#4f6d3f', sol: '#a97c50', plafond: '#1c2a17', socle: '#f1ead8', accent: '#d4f06b' },
  oeuvres: [
    oeuvre('reseau_electrique_citoyen', 2032, 'Le Réseau Électrique Citoyen', 'reseau',
      'Des milliers de voisins relient leurs toits solaires et partagent le courant selon les besoins. Les plans, ouverts à tous, sont recopiés de village en village.',
      'Sur un socle, quatre petites maisons aux toits pointus portant un panneau solaire bleu, disposées en cercle. Des câbles jaunes lumineux les relient à une borne centrale.'),
    oeuvre('encyclopedie_holographique_libre', 2039, 'L’Encyclopédie Holographique Libre', 'encyclopedie',
      'Écrite et corrigée par des millions de bénévoles, elle fait apparaître chaque savoir en volume. Elle est gratuite, dans toutes les langues, y compris les langues des signes.',
      'Sur un socle, un grand livre ouvert à couverture brune et pages claires. Au-dessus flotte un globe bleu fait de lignes lumineuses, cerclé d’un anneau.'),
    oeuvre('grande_replantation', 2040, 'La Grande Replantation', 'foret',
      'En une saison, des habitants de tous âges plantent un milliard d’arbres choisis avec les forestiers. Chacun veille ensuite sur sa parcelle.',
      'Sur un socle, une butte de terre portant cinq arbres de tailles différentes, aux troncs bruns et feuillages verts. Une petite pelle est plantée à côté.'),
  ],
};

export const SALLE_FORTE = {
  palette: { mur: '#2c3147', sol: '#4a4e5c', plafond: '#0d0f18', socle: '#c9a24b', accent: '#ff5d5d' },
  oeuvres: [
    oeuvre('lien_neuronal_1', 2044, 'Lien Neuronal 1', 'lien_neuronal',
      'Premier lien entre cerveau et ordinateur proposé au grand public, il permet d’écrire par la pensée. Son usage reste un choix libre, réversible à tout moment.',
      'Sous une vitrine de verre, un disque métallique à centre bleu lumineux flotte au-dessus d’un coussin sombre. De fins filaments dorés en descendent, et deux faisceaux rouges de surveillance entourent la vitrine.'),
    oeuvre('premier_passeport_martien', 2045, 'Le Premier Passeport Martien', 'passeport',
      'Remis à une habitante de la première base martienne, il ne ferme aucune frontière. Il rappelle que ses titulaires restent des citoyens de l’Humanité.',
      'Sous une vitrine de verre, un livret rouge brique dressé, orné d’un anneau doré et d’un disque orange. Devant lui repose une petite planète Mars, et deux faisceaux rouges de surveillance entourent la vitrine.'),
  ],
};
