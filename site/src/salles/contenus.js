// Textes et palettes des salles provisoires. Chaque texte alternatif décrit la forme
// construite dans src/trois/formes.js : les deux se modifient ensemble.

const oeuvre = (id, annee, titre, forme, cartel, alt) => ({ id: `oeuvre_${id}`, annee, titre, forme, cartel, alt });

/**
 * Œuvre réelle (musee/PLAN-6-SALLES.md) : présentée dans un cadre mural (forme `cadre`), avec la
 * mention « Fait réel » et sa source. Le cartel ne dit rien de plus que le plan.
 */
export const reel = (id, annee, titre, cartel, source) => ({
  id: `oeuvre_${id}`, annee, titre, forme: 'cadre', reel: true, source, cartel,
  alt: `Au mur, un cadre doré entoure un panneau crème. Il porte le titre « ${titre} », l’année ${annee}, la mention « Fait réel » et la source : ${source}.`,
});

export const SAVANTS_FOUS = {
  palette: { mur: '#355c6b', sol: '#bfae8e', plafond: '#16272e', socle: '#e8eef0', accent: '#7ce6d6' },
  oeuvres: [
    reel('crispr_cas9', 2012, 'Les ciseaux génétiques CRISPR-Cas9',
      'Les ciseaux génétiques CRISPR-Cas9 sont décrits en 2012. Ce travail reçoit le prix Nobel de chimie en 2020.',
      'Jinek et al. (dont Charpentier et Doudna), Science, juin 2012 ; Nobel de chimie 2020'),
    reel('image_trou_noir', 2019, 'La première image d’un trou noir (M87*)',
      'La première image d’un trou noir, nommé M87*, est publiée le 10 avril 2019 par l’Event Horizon Telescope.',
      'Event Horizon Telescope, 10 avril 2019'),
    reel('vaccin_arn_messager', 2020, 'Le premier vaccin à ARN messager autorisé',
      'Le premier vaccin à ARN messager est autorisé au Royaume-Uni le 2 décembre 2020. Le Vaccin Universel imaginé de 2037 en serait la suite.',
      'autorisation au Royaume-Uni, 2 décembre 2020'),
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
    reel('telephone_tactile', 2007, 'Le téléphone à écran tactile multipoint grand public',
      'Le 9 janvier 2007 est présenté un téléphone grand public à écran tactile multipoint.',
      'présentation du 9 janvier 2007'),
    reel('helicoptere_mars', 2021, 'Le premier hélicoptère à voler sur une autre planète',
      'Le 19 avril 2021, pendant la mission Mars 2020, un hélicoptère vole sur Mars : c’est le premier hélicoptère à voler sur une autre planète.',
      'vol du 19 avril 2021, mission Mars 2020'),
    reel('fusee_rattrapee', 2024, 'Le propulseur de fusée rattrapé au vol',
      'Lors d’un vol d’essai, le 13 octobre 2024, un propulseur de fusée est rattrapé au vol par les bras de sa tour.',
      'vol d’essai du 13 octobre 2024'),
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
    reel('boson_higgs', 2012, 'Le boson de Higgs',
      'Le boson de Higgs est trouvé par des milliers de chercheurs de dizaines de pays. Le CERN l’annonce le 4 juillet 2012.',
      'annonce du CERN, 4 juillet 2012'),
    reel('accord_paris', 2015, 'L’Accord de Paris sur le climat',
      'L’Accord de Paris sur le climat est adopté par les 196 parties de la COP21, le 12 décembre 2015.',
      'COP21, 12 décembre 2015'),
    reel('telescope_webb', 2022, 'Les premières images du télescope spatial James Webb',
      'Les premières images du télescope spatial James Webb sont publiées le 12 juillet 2022.',
      'NASA, ESA, ASC, 12 juillet 2022'),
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
    reel('premier_bloc', 2009, 'Le premier bloc de la première chaîne de blocs',
      'Le 3 janvier 2009 naît le premier bloc de la première chaîne de blocs : une monnaie protégée par la cryptographie, sans banque.',
      'bloc de genèse, 3 janvier 2009'),
    reel('rgpd', 2018, 'Le règlement européen sur la protection des données (RGPD)',
      'Le règlement européen sur la protection des données entre en application le 25 mai 2018.',
      'entrée en application le 25 mai 2018'),
    oeuvre('lien_neuronal_1', 2044, 'Lien Neuronal 1', 'lien_neuronal',
      'Premier lien entre cerveau et ordinateur proposé au grand public, il permet d’écrire par la pensée. Son usage reste un choix libre, réversible à tout moment.',
      'Sous une vitrine de verre, un disque métallique à centre bleu lumineux flotte au-dessus d’un coussin sombre. De fins filaments dorés en descendent, et deux faisceaux rouges de surveillance entourent la vitrine.'),
    oeuvre('premier_passeport_martien', 2045, 'Le Premier Passeport Martien', 'passeport',
      'Remis à une habitante de la première base martienne, il ne ferme aucune frontière. Il rappelle que ses titulaires restent des citoyens de l’Humanité.',
      'Sous une vitrine de verre, un livret rouge brique dressé, orné d’un anneau doré et d’un disque orange. Devant lui repose une petite planète Mars, et deux faisceaux rouges de surveillance entourent la vitrine.'),
  ],
};

export const CASINO_FUTUR = {
  palette: { mur: '#5a1424', sol: '#7a1830', plafond: '#14080c', socle: '#1f5a36', accent: '#ffcc33' },
  oeuvres: [
    reel('ia_jeu_televise', 2011, 'Une IA gagne un grand jeu télévisé de questions-réponses',
      'En février 2011, une IA gagne un grand jeu télévisé de questions-réponses face aux deux meilleurs champions.',
      'février 2011'),
    reel('ia_go', 2016, 'Une IA bat un des meilleurs joueurs mondiaux de go',
      'À Séoul, en mars 2016, une IA bat un des meilleurs joueurs mondiaux de go, 4 parties à 1.',
      'Séoul, mars 2016'),
    reel('ia_poker', 2017, 'Une IA bat quatre joueurs professionnels de poker',
      'À Pittsburgh, en janvier 2017, une IA bat quatre joueurs professionnels de poker en face à face.',
      'Pittsburgh, janvier 2017'),
    oeuvre('bandit_manchot_solaire', 2028, 'Le Bandit Manchot Solaire', 'bandit_manchot',
      'Ses rouleaux tournent plus vite quand il fait beau : un panneau solaire sur le dessus fournit toute son énergie. On y joue avec des jetons fictifs, jamais avec de l’argent.',
      'Sur un socle, une machine à sous rouge et dorée surmontée d’un panneau solaire bleu. Sa vitre noire montre trois rouleaux blancs portant un disque jaune, une boule rouge et un rectangle doré ; un levier à boule rouge dépasse sur le côté droit.'),
    oeuvre('poker_transparent', 2031, 'Le Poker Transparent', 'poker',
      'Une IA affiche en direct, au-dessus de la table, les vraies chances de chaque main. Plus personne ne joue sans savoir ce qu’il risque.',
      'Sur un socle, une petite table ronde de feutre vert bordée de bois. Deux cartes blanches sont posées entre une pile de jetons rouges et une pile de jetons bleus ; au-dessus, un écran bleu lumineux tient sur une tige.'),
    oeuvre('roulette_climatique', 2035, 'La Roulette Climatique', 'roulette',
      'On n’y parie pas sur un numéro mais sur la météo du lendemain : soleil, nuage ou pluie. La bille tombe, et le ciel tranche.',
      'Sur un socle, une roulette en bois sombre dont le plateau tourne, partagé en secteurs jaunes, gris et bleus. Au centre, un moyeu doré ; une bille blanche est posée dans un secteur, sous un petit nuage blanc.'),
    oeuvre('blackjack_quantique', 2042, 'Le Blackjack Quantique', 'blackjack',
      'Une carte reste dans deux états tant qu’on ne la regarde pas. La partie ne se décide qu’au moment où l’on retourne la carte.',
      'Sur un socle, deux cartes à jouer blanches dressées : la première porte un symbole noir, la seconde est barrée d’un trait violet lumineux et doublée de deux contours violets décalés, comme si elle hésitait entre deux positions.'),
    oeuvre('pile_ou_face_martien', 2046, 'Le Pile ou Face Martien', 'piece',
      'Sur Mars, la pièce tombe lentement : on peut changer d’avis pendant la chute. Une chance sur deux, comme sur Terre.',
      'Sur un socle, une grosse pièce dorée dressée sur la tranche au-dessus d’un petit sol rouge, avec un anneau orangé qui suggère sa chute ralentie.'),
  ],
};
