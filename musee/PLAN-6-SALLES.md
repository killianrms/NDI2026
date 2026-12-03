# Musée 2006-2046 : plan en 6 salles (décision de Julian, 2026-12-03, 22 h)

Remplace `PLAN-5-SALLES.md`. Changements :

- le musée couvre **2006 à 2046** : chaque salle mêle des réalisations **réelles** (2006-2026) et des
  inventions **imaginées** (2027-2046) ;
- une **6e salle, Le Casino du Futur**, dans un style casino : jeux réels et jeux inventés, jouables avec
  des jetons fictifs (défi CGI), chaque jeu affichant ses vraies chances de gain.

Mentions : une œuvre imaginée porte « Découverte imaginée » ; une œuvre réelle porte « Fait réel » et sa
source. Les marques sont évitées (on décrit l'objet, pas le produit). Dates réelles à vérifier sur la source
citée avant d'écrire le cartel définitif.

## Les salles

Légende : **R** réel, **I** imaginé (déjà prévu), **N** imaginé (nouveau).

### Les Hasards Heureux : découvertes accidentelles

| | Année | Œuvre | Source à citer |
|---|---|---|---|
| R | 2017 | La chenille qui mange le plastique : une apicultrice-chercheuse retire des chenilles de fausse teigne de ses ruches, les met dans un sac plastique, qui se retrouve troué | Bombelli, Howe, Bertocchini, *Current Biology*, avril 2017 |
| R | 2018 | L'enzyme améliorée par accident : en étudiant une enzyme qui digère le plastique PET, des chercheurs la rendent plus efficace sans le vouloir | Austin et al., *PNAS*, avril 2018 |
| I | 2030 | Le Plastique Mangeable | |
| I | 2038 | La Super-Batterie au Sel | |

Les deux œuvres réelles annoncent le Plastique Mangeable de 2030 : la salle raconte une filiation.

### Les Savants Fous : découvertes scientifiques (défi BGH)

| | Année | Œuvre | Source à citer |
|---|---|---|---|
| R | 2012 | Les ciseaux génétiques CRISPR-Cas9 | Jinek et al. (dont Charpentier et Doudna), *Science*, juin 2012 ; Nobel de chimie 2020 |
| R | 2019 | La première image d'un trou noir (M87*) | Event Horizon Telescope, 10 avril 2019 |
| R | 2020 | Le premier vaccin à ARN messager autorisé | autorisation au Royaume-Uni, 2 décembre 2020 |
| I | 2033 | L'Implant Polyglotte | |
| I | 2035 | La Photosynthèse Artificielle | |
| I | 2037 | Le Vaccin Universel (suite de l'ARN messager) | |
| I | 2041 | L'Implant de Mémoire | |

### Le Concours Lépine du Futur : inventions géniales et loufoques

| | Année | Œuvre | Source à citer |
|---|---|---|---|
| R | 2007 | Le téléphone à écran tactile multipoint grand public | présentation du 9 janvier 2007 |
| R | 2021 | Le premier hélicoptère à voler sur une autre planète (Mars) | vol du 19 avril 2021, mission Mars 2020 |
| R | 2024 | Le propulseur de fusée rattrapé au vol par les bras de sa tour | vol d'essai du 13 octobre 2024 |
| I | 2029 | La Chaussette Auto-Appariante | |
| I | 2031 | Le Parapluie à Bulle d'Air | |
| I | 2034 | La Brique qui Pousse | |
| I | 2036 | Le Traducteur Chat-Humain | |

### Les Collectifs : réussites collectives, ouvertes et citoyennes (défi AXOPEN, visite à deux)

| | Année | Œuvre | Source à citer |
|---|---|---|---|
| R | 2012 | Le boson de Higgs, trouvé par des milliers de chercheurs de dizaines de pays | annonce du CERN, 4 juillet 2012 |
| R | 2015 | L'Accord de Paris sur le climat, adopté par les 196 parties | COP21, 12 décembre 2015 |
| R | 2022 | Les premières images du télescope spatial James Webb | NASA, ESA, ASC, 12 juillet 2022 |
| I | 2032 | Le Réseau Électrique Citoyen | |
| I | 2039 | L'Encyclopédie Holographique Libre | |
| I | 2040 | La Grande Replantation | |

### La Salle Forte : trésors sous haute sécurité (défi Aman, cyber)

| | Année | Œuvre | Source à citer |
|---|---|---|---|
| R | 2009 | Le premier bloc de la première chaîne de blocs : une monnaie protégée par la cryptographie, sans banque | bloc de genèse, 3 janvier 2009 |
| R | 2018 | Le règlement européen sur la protection des données (RGPD) | entrée en application le 25 mai 2018 |
| I | 2044 | Lien Neuronal 1 (volé) | |
| I | 2045 | Le Premier Passeport Martien | |

### Le Casino du Futur : jeux et intelligences artificielles (défi CGI), nouvelle salle

Style casino : moquette à motifs, tables de feutre vert, lustres, néons, machines à sous. On joue avec des
jetons fictifs donnés à l'entrée ; aucun argent réel. Chaque jeu affiche ses vraies chances de gain.

| | Année | Œuvre | Source à citer |
|---|---|---|---|
| R | 2011 | Une IA gagne un grand jeu télévisé de questions-réponses face aux deux meilleurs champions | février 2011 |
| R | 2016 | Une IA bat un des meilleurs joueurs mondiaux de go, 4 parties à 1 | Séoul, mars 2016 |
| R | 2017 | Une IA bat quatre joueurs professionnels de poker en face à face | Pittsburgh, janvier 2017 |
| N | 2028 | Le Bandit Manchot Solaire : la machine tourne plus vite quand il fait beau | |
| N | 2031 | Le Poker Transparent : une IA affiche en direct les vraies chances de chaque main | |
| N | 2035 | La Roulette Climatique : on parie sur la météo du lendemain | |
| N | 2042 | Le Blackjack Quantique : une carte reste dans deux états tant qu'on ne la regarde pas | |
| N | 2046 | Le Pile ou Face Martien : la pièce tombe lentement, on peut changer d'avis pendant la chute | |

Côté Blender : la salle et ses objets. Côté site (équipe des défis) : les jeux jouables.

## Conséquences techniques

- Contrat : un 6e identifiant `casino_futur` (`casino-futur` côté site) ; hall en hexagone
  (`NOMBRE_COTES = 6` dans `site/src/salles/disposition.js`) ; mention « Fait réel » à côté de
  `MENTION_FICTION` dans le registre (champ `reel: true` et `source` dans le JSON des œuvres).
  À faire dans un seul commit, site et salles ensemble.
- 12 x 12 m pour 7 œuvres : les œuvres réelles peuvent être plus petites (vitrines murales, cadres) que les
  pièces imaginées.
- Hasards Heureux (validée) est reconstruite pour une bonne raison : ajout des œuvres réelles.

## Hubert (équipe des défis)

Mignon. Il reste près du personnage, parle, réagit aux œuvres, avec une fenêtre de discussion en bas de
l'écran.
