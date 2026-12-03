import { CASINO_FUTUR, COLLECTIFS, CONCOURS_LEPINE, SALLE_FORTE, SAVANTS_FOUS, reel } from './contenus.js';

// Registre des salles, dans l'ordre du parcours. `oeuvres` contient les textes de la salle
// provisoire ; les fichiers <id>.glb et <id>.json les remplacent dès qu'ils sont copiés.
// Données pures, sans Three.js : ce module sert aussi au script de copie et aux tests.

export const MENTION_FICTION = 'Découverte imaginée';
export const MENTION_REEL = 'Fait réel';

/** Mention d'une œuvre : « Fait réel » (avec sa source) ou « Découverte imaginée ». */
export const mentionDe = (oeuvre) => (oeuvre?.reel ? MENTION_REEL : MENTION_FICTION);

const enSoulignes = (texte) =>
  texte.normalize('NFD').replace(/\p{Diacritic}/gu, '').toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');

function fichiers(id) {
  const nom = enSoulignes(id);
  return { glb: `${nom}.glb`, json: `${nom}.json` };
}

/** Noms acceptés dans musee/web pour un fichier d'une salle, le nom attendu en premier. */
export function nomsPossibles(salle, fichier) {
  const extension = fichier.slice(fichier.lastIndexOf('.'));
  const nom = enSoulignes(salle.nom);
  return [...new Set([fichier, salle.id + extension, nom + extension, nom.replace(/^(les|le|la)_/, '') + extension])];
}

export const SALLES = [
  {
    id: 'savants-fous',
    nom: 'Les Savants Fous',
    theme: 'Découvertes scientifiques',
    ouverte: true,
    fichiers: fichiers('savants-fous'),
    ...SAVANTS_FOUS,
  },
  {
    id: 'concours-lepine',
    nom: 'Le Concours Lépine du Futur',
    theme: 'Inventions géniales et loufoques',
    ouverte: true,
    fichiers: fichiers('concours-lepine'),
    ...CONCOURS_LEPINE,
  },
  {
    id: 'collectifs',
    nom: 'Les Collectifs',
    theme: 'Réussites collectives, ouvertes et citoyennes',
    ouverte: true,
    fichiers: fichiers('collectifs'),
    ...COLLECTIFS,
  },
  {
    id: 'hasards-heureux',
    nom: 'Les Hasards Heureux',
    theme: 'Découvertes accidentelles',
    ouverte: true,
    // Salle ouverte par défaut en 3D.
    principale: true,
    // Images de la visite guidée, tirées des rendus de musee/rendus/<dossier>/it<N>/.
    rendus: {
      dossier: 'hasards',
      principale: 'oeuvre_batterie_sel', // sujet du rendu « piece »
      foyers: { oeuvre_batterie_sel: [0.36, 0.55], oeuvre_plastique_mangeable: [0.5, 0.55] },
      details: { oeuvre_plastique_mangeable: [0.28, 0.68], oeuvre_batterie_sel: [0.74, 0.65] },
      altEnsemble:
        'Salle claire au sol en damier rouge brique et blanc. Sur le mur du fond, orange, le titre « Les Hasards Heureux » entre les années 2030 et 2038, au-dessus d’étagères de flacons. À gauche, un socle porte la boîte de culture et une tasse renversée ; à droite, un autre porte la casserole de pâtes, une ampoule allumée et une jauge à 100 %. Un cartel incliné précède chaque socle, et une porte à droite mène à la salle suivante.',
    },
    fichiers: fichiers('hasards-heureux'),
    palette: { mur: '#d99a7c', sol: '#b8664a', plafond: '#3a2a26', socle: '#f1e9dd', accent: '#7fe0d4' },
    // Fil « souvenirs qui s'effacent » : un registre dont le total ne tombe plus juste.
    enquete: {
      titre: 'Le souvenir qui se brouille',
      resultat: 'Découvertes accidentelles recensées dans la salle',
      regle:
        'Le résultat compte des découvertes, pas des fiches. Deux fiches désignent la même découverte si elles ont la même année et le même titre, sans tenir compte des majuscules, des accents, des traits d’union ni des espaces. Chaque découverte compte une seule fois.',
      calculInitial: 'Le calcul affiché compte une unité par fiche, sans chercher les doublons.',
      fiches: [
        {
          ref: 'F-01',
          titre: 'La chenille qui mange le plastique',
          annee: 2017,
          source: 'Bombelli, Howe, Bertocchini, Current Biology, avril 2017',
          note: 'Fait réel.',
        },
        {
          ref: 'F-02',
          titre: 'L’enzyme améliorée par accident',
          annee: 2018,
          source: 'Austin et al., PNAS, avril 2018',
          note: 'Fait réel.',
        },
        {
          ref: 'F-03',
          titre: 'Le Plastique Mangeable',
          annee: 2030,
          source: 'Carnet de laboratoire, page 4',
          note: 'Café renversé sur une culture de bactéries.',
        },
        {
          ref: 'F-04',
          titre: 'La Super-Batterie au Sel',
          annee: 2038,
          source: 'Carnet de cuisine, page 12',
          note: 'Recette de pâtes ratée.',
        },
        {
          ref: 'F-05',
          titre: 'la super batterie au sel',
          annee: 2038,
          source: 'Bulletin du musée, qui recopie le carnet de cuisine, page 12',
          note: 'Titre saisi sans majuscules ni trait d’union.',
        },
      ],
    },
    oeuvres: [
      reel('chenille_plastique', 2017, 'La chenille qui mange le plastique',
        'Une apicultrice-chercheuse retire des chenilles de fausse teigne de ses ruches et les met dans un sac plastique, qui se retrouve troué. Cette découverte annonce le Plastique Mangeable imaginé de 2030.',
        'Bombelli, Howe, Bertocchini, Current Biology, avril 2017'),
      reel('enzyme_pet', 2018, 'L’enzyme améliorée par accident',
        'En étudiant une enzyme qui digère le plastique PET, des chercheurs la rendent plus efficace sans le vouloir.',
        'Austin et al., PNAS, avril 2018'),
      {
        id: 'oeuvre_plastique_mangeable',
        annee: 2030,
        titre: 'Le Plastique Mangeable',
        cartel:
          'Un chercheur a renversé son café sur une culture de bactéries, qui se sont mises à dévorer le plastique.',
        alt: 'Sur un socle, une bouteille en plastique entourée de petites billes vertes qui représentent les bactéries.',
        forme: 'bouteille',
      },
      {
        id: 'oeuvre_batterie_sel',
        annee: 2038,
        titre: 'La Super-Batterie au Sel',
        cartel: 'Découverte en ratant une recette de pâtes.',
        alt: 'Sur un socle, un grand cylindre métallique couronné de cristaux de sel blancs, avec une borne lumineuse bleue.',
        forme: 'batterie',
      },
    ],
  },
  {
    id: 'salle-forte',
    nom: 'La Salle Forte',
    theme: 'Les œuvres les plus précieuses, sous haute sécurité',
    ouverte: true,
    fichiers: fichiers('salle-forte'),
    ...SALLE_FORTE,
  },
  {
    id: 'casino-futur',
    nom: 'Le Casino du Futur',
    theme: 'Jeux et intelligences artificielles',
    ouverte: true,
    fichiers: fichiers('casino-futur'),
    ...CASINO_FUTUR,
  },
];

const ouvertes = () => SALLES.filter((salle) => salle.ouverte);

export function trouverSalle(id) {
  return SALLES.find((salle) => salle.id === id) ?? null;
}

export function salleParDefaut() {
  return ouvertes().find((salle) => salle.principale) ?? ouvertes()[0] ?? null;
}

/** Salles précédente et suivante du parcours (visite guidée), qui forme une boucle. */
export function voisines(id) {
  const liste = ouvertes();
  const i = liste.findIndex((salle) => salle.id === id);
  if (i < 0 || liste.length < 2) return {};
  return {
    precedente: liste[(i - 1 + liste.length) % liste.length],
    suivante: liste[(i + 1) % liste.length],
  };
}
