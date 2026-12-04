# Musée des réussites de l'Humanité (site)

Musée virtuel avec une visite cinématique (3D ou images fixes) et une visite libre en 3D. Les découvertes exposées sont imaginées et signalées comme telles.

## Lancement

```sh
npm install
npm run dev       # copie les salles, prépare les images, démarre le serveur de développement
npm test          # tests : chrono, chargeur, collisions, déplacement, plan du musée, enquête, Hubert, visite cinématique
npm run build     # copie les salles, prépare les images, construit dist/
npm run preview   # sert dist/
npm run salles    # copie seule : ../musee/web vers public/salles
npm run images    # images fixes de la visite cinématique (ajouter -- --force pour tout refaire)
```

La copie n'échoue pas si les fichiers sont absents : le site affiche alors une salle provisoire avec les mêmes œuvres. Un fichier déjà copié dans `public/salles` reste en place tant qu'on ne le supprime pas.

## Commandes de la visite 3D

| Action | Clavier et souris | Écran tactile |
|---|---|---|
| Avancer, reculer | Z / S (W / S), flèches haut et bas | boutons ▲ ▼ |
| Pas de côté | Q / D (A / D) | boutons ◀ ▶ |
| Courir | Maj (maintenue) | bouton « Courir » (bascule) |
| Sauter | Espace (sauf sur un bouton ou un lien) | bouton « Sauter » |
| Vue troisième personne ou subjective | V | bouton « Vue » |
| Qualité du rendu | menu « Qualité » du bandeau | idem |
| Tourner | souris (cliquer dans la salle), flèches gauche et droite | glisser le doigt, boutons ⟲ ⟳ |
| Examiner une œuvre (plan rapproché) | E (centre de l'écran) ou clic | toucher l'œuvre ou « Examiner l'œuvre » |
| Réplique suivante, quitter le plan | Entrée ou flèche droite ; Échap ou E | « Suite », « Quitter » |
| Changer de salle | marcher, par le hall central | marcher |
| Raccourci : liste des salles | M, Échap pour fermer | « Changer de salle » |
| Appeler ou réduire Hubert | H (Échap pour réduire) | bouton hibou |

## Chrono

Compte à rebours jusqu'à la prochaine occurrence de 8 h 01 (heure locale), puis écran de fin. Il se désactive dans les réglages de la visite cinématique (sommaire), de l'accueil et des salles (choix mémorisé, valable aussi en 3D) ou depuis l'écran de fin.

Paramètres de test, à placer avant le `#` :

- `/?chrono=10` : fin dans 10 secondes ;
- `/?chrono=off` : chrono désactivé.

## Hubert, le hibou-guide

Mascotte originale (dessin SVG dans `src/mascotte/dessin.js`), en texte uniquement, sans son ni service d’IA : tous les conseils sont écrits à l’avance dans `src/mascotte/logique.js`.

| Situation | Aide proposée |
|---|---|
| Accueil | conseille un mode selon l’appareil (3D disponible, tactile, mouvement réduit) et l’ouvre |
| Visiteur 3D immobile ou bloqué | conduit devant une œuvre ou ramène au départ |
| Plan rapproché d’une œuvre | raconte la fiche, répond aux questions, signale l’œuvre concernée par l’anomalie |
| Chrono à 5 minutes puis 1 minute | désactive le chrono |
| Anomalie du registre | ouvre l’enquête, puis guide ses étapes |

**Mode Clippy** (bonus du défi CESI, dans « Fréquence ») : Hubert devient volontairement envahissant, comme les mascottes d’antan. Il s’ouvre d’office à chaque occasion, ignore le silence, relance toutes les 20 s (« On dirait que vous visitez un musée ! ») et son bouton sautille, sans jamais prendre le focus et sans animation si les animations sont réduites. Un bandeau rappelle que c’est voulu et propose « Revenir au réglage sobre ».

Il se réduit, se met en silence (aucune intervention spontanée) et sa fréquence se règle (délai minimal entre deux aides de même nature, et délai d’immobilité). Les préférences sont mémorisées sur l’appareil. Il ne prend jamais le focus de lui-même ; son clignement d’yeux respecte `prefers-reduced-motion`.

## Détective de données

Adresse : `#/enquete/hasards-heureux`, accessible depuis l’accueil, la visite cinématique, la 3D et Hubert. Défi BGH « Data Detective ». Un seul résultat, le total des découvertes de la salle : 5 affiché, une fiche recopiée (F-05, copie de F-04 sans majuscules ni trait d’union) étant comptée deux fois. On consulte les fiches et la règle, on rejoue le calcul fiche par fiche, on compare avec le résultat corrigé (4), puis on accepte la correction ou on laisse l’anomalie à vérifier, motif obligatoire. Le journal des décisions (date, choix, motif, valeurs) reste consultable sur l’appareil ; les fiches sources ne sont jamais modifiées. Les données sont dans `enquete`, dans le registre des salles.

## Casino du Futur et « Fait réel ou imaginé ? » (défi CGI « All in sur l’expérience utilisateur »)

Jetons fictifs uniquement (100 au départ, rechargeables, mémorisés sur l’appareil, partagés entre les tables). Aucun argent réel, aucun achat.

- `#/jeux/pari` : **Fait réel ou imaginé ?**, la table du musée. Une carte tirée parmi les 36 œuvres des six salles n’affiche que son titre et sa salle ; on mise sur sa nature. Au revers : la vraie mention, l’année, le cartel, la source des faits réels et un lien vers l’œuvre dans sa salle. Le jeu apprend à distinguer les vraies réussites (2006 à 2026) des projections, ce qui est le propos même du musée. Il est proposé dans la fiche de chaque œuvre, sur l’accueil et au casino.
  - *La maison apprend de vous* : un modèle bêta par salle et par nature (fait réel ou imaginé) estime vos chances de trouver. Elle fixe sa cote à partir de ces chances (juste, moins 10 % de marge) et tire plus souvent les cartes qui vous piègent. Le tableau « Ce que la maison sait de vous » montre ce qu’elle a retenu, et un bouton l’efface.
  - *Le croupier IA* : un classifieur bayésien naïf, entraîné sur les titres des autres œuvres et jamais sur la carte jouée (validation croisée), donne son avis contre 2 jetons. Il voit juste 34 fois sur 36 et se trompe sur des noms propres (« Le boson de Higgs », « L’Accord de Paris »). Après 3 bonnes réponses d’affilée, il bluffe une fois sur 4 ; le bluff est toujours révélé avec la réponse.
- `#/jeux/casino` : quatre machines aux vraies chances affichées (bandit manchot solaire, roulette climatique, pile ou face martien, blackjack quantique dont l’IA simule 3 000 parties par tour).
- **Jouer dans le musée** : en visite 3D, la fiche d’une machine du Casino propose d’y jouer sur place (« Tirer le levier de cette machine », « S’asseoir à cette table »…). Le jeu s’ouvre dans une table par-dessus la salle, qui reste visible, et Échap ramène devant la machine. Même chose pour le Cyber Escape Challenge dans la Salle Forte et pour « Fait réel ou imaginé ? » depuis n’importe quelle œuvre. Hors 3D, ces boutons ouvrent la page du jeu.
- Animations : rouleaux qui défilent puis se calent un par un, roue partagée selon la prévision qui tourne jusqu’au temps tiré, cartes qui se retournent et carte quantique qui hésite, carte du pari distribuée face cachée, jetons qui montent vers le solde. Uniquement des transformations et de l’opacité en CSS, coupées si les animations sont réduites ; les pages de jeu n’ont pas de 3D et ne chargent ni Three.js ni Trystero.
- Bonus casino : la page introuvable est une roulette tombée sur le zéro (« Rien ne va plus »).

## Cyber Escape Challenge (défi AMAN Technologies)

Adresse : `#/jeux/cyber`, sur l’accueil et dans la fiche des œuvres de la Salle Forte (en 3D, la mission s’ouvre par-dessus la salle). Mission : retrouver le Lien Neuronal 1 volé dans la Salle Forte, en trouvant les trois failles empruntées par le voleur. Chaque énigme se vérifie à part, puis le coffre se rouvre et les trois leçons s’affichent.

| Énigme | Catégorie | Ce que fait le joueur |
|---|---|---|
| Le courriel piégé | sécurité web et ingénierie sociale | coche les 4 pièges d’un hameçonnage (domaine, urgence, lien trompeur, double extension) |
| Le code deviné | investigation numérique | lit le journal des badges et repère l’attaque par force brute |
| CVE-2044-0420 (imaginée, gravité 10) | cryptographie | repère dans un registre la transaction qui rejoue une signature déjà utilisée |

## Visiter à plusieurs (pair à pair, défi « Débranchez le serveur ! »)

Adresse : `#/ensemble` (lien d’invitation : `#/ensemble/<code>`). Une personne ouvre un salon, le musée lui donne un code facile à dicter (`vitrine-1244`), l’autre le saisit. **En visite 3D, les compagnons se voient** : chacun apparaît dans le musée sous les traits du second visiteur (`visiteur-2.glb`), son pseudo au-dessus de la tête, et marche en même temps que la personne (position envoyée 5 fois par seconde en marchant, toutes les 2 s à l’arrêt, une fois par seconde au plus par le chemin de secours, glissement entre deux nouvelles ; `src/trois/compagnons3d.js`). Sur toutes les pages, le panneau **Compagnons** montre aussi où se trouve chacun (salle, visite 3D ou cinématique, jeu), propose « Rejoindre », permet de **suivre** son compagnon automatiquement et de discuter. Jusqu’à 6 personnes par salon.

**Comment l’information circule.** Les navigateurs se connectent directement en WebRTC (bibliothèque [Trystero](https://github.com/dmotz/trystero) 0.27.0, MIT). Pour se trouver, ils publient leur offre de connexion sur des relais Nostr publics : c’est la seule étape qui passe par un tiers, et elle est chiffrée avec le code du salon (option `password`). Une fois connectés, le lieu de chacun (un état par personne) et les messages vont de navigateur à navigateur. Nous n’avons écrit ni hébergé aucun serveur.

**Pourquoi pas de serveur.**

- *Code économisé* : pas d’API, de base de données, de comptes ni de WebSocket à maintenir. Toute la fonction tient dans `src/defis/p2p/` (logique pure testée, module réseau d’une quarantaine de lignes, panneau et page).
- *Coût d’infrastructure* : 0 €. Le site reste statique (même hébergement que le reste), les relais de signalisation sont publics et gratuits, et les données ne transitent par aucune machine à nous. La bibliothèque (53 ko compressés) n’est téléchargée qu’à l’ouverture d’un salon : un visiteur seul ne la charge jamais.
- *Pouvoir rendu aux visiteurs* : aucun compte, aucune trace côté musée. La discussion est enregistrée **dans le navigateur de chacun** (local-first, `localStorage`, 200 derniers messages par salon) et chacun l’efface d’un bouton. Le pseudo est mémorisé sur l’appareil, l’identité réseau est neuve à chaque onglet.

**Limites, assumées.**

- *Modération* : aucune. Rien ne filtre les messages ; seule la connaissance du code donne accès. La page le dit et conseille de ne le partager qu’avec des personnes de confiance. Toutes les données reçues sont validées et nettoyées (longueur, caractères de contrôle, adresses limitées aux pages du musée) et affichées comme du texte, jamais comme du HTML.
- *Persistance* : quand tout le monde a quitté le salon, il n’existe plus. Un absent ne reçoit pas les messages envoyés sans lui ; chacun n’a que l’historique de ce qu’il a vu.
- *Confiance* : chacun déclare lui-même son pseudo et son lieu, rien ne les certifie. Les relais publics voient qu’un salon existe (sans pouvoir lire son contenu) et peuvent être indisponibles. Certains réseaux bloquent la liaison directe : Wi-Fi d’école qui isole les appareils, partage de connexion d’un téléphone (Windows le classe en réseau public), pare-feu d’entreprise. Les deux navigateurs se trouvent, mais ne peuvent pas se relier. Le site bascule alors seul sur un **chemin de secours** (`src/defis/p2p/secours.js`) : lieux et messages passent par les mêmes relais Nostr publics que la signalisation, chiffrés en AES-GCM avec une clé tirée du code du salon (PBKDF2), dans des événements éphémères que les relais ne conservent pas. Toujours sans serveur à nous ni compte ; le panneau l’annonce. Essai sur une machine : ajouter `?secours` avant le `#` sur deux onglets coupe la liaison directe. La page du salon propose aussi « Tester ma connexion » (horloge, relais ouverts, chemins réseau).

**Relais TURN (facultatif).** Pour un débit plus élevé sur ces réseaux, on peut aussi ajouter un relais TURN : il ne fait que transmettre des paquets chiffrés de bout en bout, sans pouvoir les lire, et ne sert que si la liaison directe échoue. Il se règle au build dans `site/.env.production` : `VITE_TURN_URLS` (adresses séparées par des virgules), `VITE_TURN_USER`, `VITE_TURN_PASS`. Ces identifiants finissent dans le JavaScript public : n’utiliser qu’un compte gratuit et plafonné. Le relais public sans compte (Open Relay) ne répond plus en décembre 2026.

**Essai sur une seule machine** : deux onglets suffisent (chaque onglet a sa propre identité). Les deux partagent le stockage local, le journal évite donc d’enregistrer deux fois le même message.

## Visite cinématique

`#/visite` (ou `#/visite/<salle>`, et l'ancien `#/accessible/<salle>`) : une page fixe, une scène plein écran. Chaque geste (molette, glissement, flèches, PageUp et PageDown, Espace, boutons) mène au point de vue suivant : hall, entrée de salle, œuvres, épilogue. Origine et Fin vont aux extrémités, M ouvre le sommaire, « Passer la salle » saute à la suivante.

- Les étapes sont déduites du registre et des JSON (`src/cinematique/parcours.js`) ; les points de vue, de la boîte englobante de chaque œuvre (`src/trois/cadrage.js`) ; le trajet entre salles passe par les sas et le hall d'après `disposition.js` (`src/cinematique/trajet.js`).
- Devant une œuvre, la caméra tourne lentement sur l'arc resté dégagé. La fiche (titre, année, « Découverte imaginée », cartel, points clés) se dévoile à l'arrivée. Un tableau facultatif `points` dans le JSON d'une œuvre ajoute des lignes « À retenir ».
- Sans WebGL, en cas d'échec, pendant le chargement ou avec « Images fixes à la place de la 3D » : images de `public/visite` et mêmes textes.
- « Réduire les animations » (activé d'office si le système le demande) : coupes franches, sans rotation ni apparition progressive, dans tout le site.
- Clavier et lecteur d'écran : titre, annonce de chaque point de vue, description de l'œuvre dans la fiche. La page ne défile pas ; seule la fiche défile, et Tab atteint toujours l'accueil, le sommaire et les boutons.

## Plan rapproché en visite libre

E, un clic ou « Examiner l'œuvre » : bandes noires, la caméra glisse vers l'œuvre puis tourne lentement, et Hubert en raconte la fiche en répliques courtes avec des questions préparées (`src/mascotte/dialogue.js`, `src/ui/plan.js`). Le texte complet est disponible d'un coup. Ce dialogue s'ouvre même si Hubert est réduit ou silencieux. Échap ou E rend exactement la place et le regard d'avant.

### Images

`npm run images` écrit des WebP (640, 1280 et 1920 px) et `manifeste.json` dans `public/visite`, à conserver avec le site. Il lit `../musee/rendus` sans rien y modifier et ne refait que les salles dont les sources ont changé. Il utilise Chrome ou Edge déjà installé (ou `CHROME_PATH`) ; sans navigateur, les images existantes sont gardées.

| Fichier dans `musee/rendus/<salle>/it<N>/` | Plan |
|---|---|
| `ensemble.png` | vue d’ensemble |
| `piece_<identifiant>.png` ou `piece_<premier mot>.png` | œuvre |
| `piece.png` | œuvre désignée par `rendus.principale` dans le registre |

Dossiers acceptés : `hasards`, `savants_fous` (ou `savants`), `concours_lepine` (ou `lepine`), `collectifs`, `salle_forte` (ou `forte`). Pour chaque plan, l’itération la plus récente qui contient le fichier l’emporte ; une image en cours d’écriture est ignorée. S’il y a une vue d’ensemble rendue mais pas le plan d’une œuvre, un détail de l’ensemble est recadré. Sans aucun rendu, la salle 3D (provisoire, ou GLB arrivé) est photographiée.

Textes alternatifs : un titre `## hasards/it2/ensemble.png` suivi du texte, dans `musee/rendus/alt.md` ou dans l’`alt.md` du dossier de la salle. À défaut : `rendus.altEnsemble` du registre pour l’ensemble, texte alternatif de l’œuvre pour son plan. Quand une nouvelle itération change la vue d’ensemble, relire ce texte.

## Structure

```
scripts/copier-salles.mjs     copie des fichiers de salles
src/main.js                   navigation (#/, #/visite/<salle>, #/3d/<salle>, #/salles, #/enquete/<salle>, #/jeux/cyber|casino|pari, #/ensemble ; autre adresse : page introuvable)
src/salles/registre.js        registre des salles, parcours
src/salles/disposition.js     dimensions et positions du musée (données pures)
src/salles/contenus.js        textes et palettes des salles provisoires
src/salles/chargeur.js        lecture des fichiers, sans jamais lever d'erreur
src/salles/donnees.js         normalisation tolérante du JSON
src/chrono/                   logique (pure) et affichage
src/cinematique/              parcours, trajet et gestes (purs), caméra 3D
src/visite-guidee/            images fixes de repli, préférence d’animation
scripts/preparer-images.mjs   images de la visite guidée (outils/capture.* pour les captures)
src/enquete/                  détective de données : calcul et journal
src/defis/                    Cyber Escape Challenge (cyber), casino, Fait réel ou imaginé (pari), visite à plusieurs (p2p)
src/mascotte/                 Hubert : conseils, préférences, panneau, dessin
src/trois/                    visite 3D, monde continu (plan-monde.js pur, monde.js), collisions, salle provisoire,
                              déplacement et sols (purs), personnage, rendu (WebGPU, repli WebGL 2)
public/modeles/               personnages du visiteur (MIT, voir la licence jointe)
src/ui/                       accueil, salles, visite cinématique, plan rapproché, enquête, écran de fin
tests/                        tests node:test
```

## Les salles

> **Mise à jour (disposition `nef-6`, gabarit `nef-15x20`)** : six salles autour d'une nef rectangulaire, avec Le Casino du Futur. Le contrat à jour est dans `../CLAUDE.md`, `../musee/carte/GABARIT-SALLES.md` et `../musee/carte/DISPOSITION-NEF.md` ; les passages ci-dessous qui parlent du pentagone, des sas et du gabarit 12 x 12 m décrivent l'ancienne version.

Les cinq salles se visitent en 3D et en visite cinématique : Les Savants Fous, Le Concours Lépine du Futur, Les Collectifs, Les Hasards Heureux et La Salle Forte. `#/3d` s'ouvre sur Les Hasards Heureux (`principale` dans le registre), `#/3d/<id>` dans la salle demandée, `#/3d/hall` dans le hall.

Tant qu'une salle n'a pas son fichier GLB, le site affiche une salle provisoire : formes simples (`src/trois/formes.js`), palette et textes (`src/salles/contenus.js`). Chaque texte alternatif décrit la forme affichée : modifier les deux ensemble.

### Remplacement par les vrais fichiers

Déposer `<id>.glb` et `<id>.json` dans `../musee/web`, puis `npm run salles` (ou `npm run build`). Noms attendus : `savants_fous`, `concours_lepine`, `collectifs`, `hasards_heureux`, `salle_forte`. La copie accepte aussi les tirets ou le nom complet de la salle (par exemple `les_savants_fous`) et renomme. Aucun code à changer. Si le JSON décrit des œuvres aux identifiants différents, il remplace les provisoires qu'il ne reprend pas.

## Un seul monde continu

Un hall pentagonal, les cinq salles autour (la salle principale face au départ). On passe de l'une à l'autre en marchant : aucune porte, aucun rechargement, aucun saut de caméra. L'adresse, le titre, le bandeau, le menu, l'enquête et Hubert suivent le lieu où l'on se trouve ; le chrono continue. La touche M ou un lien `#/3d/<id>` reste un raccourci d'accessibilité qui place au départ de la salle.

- **Gabarit imposé aux salles** : intérieur 12 x 12 m, une ouverture dans le mur droit (+X) entre z = -5,2 et -3,4 (hauteur 2,7 m), sas en L jusqu'à z = -8 (`plan-monde.js`). Les GLB ne changent pas : à l'affichage, le site retire `Sas_bout`, `Sas_lisere_bout`, `col_sas_bout` et le texte `Suite`, puis branche le sas sur le hall.
- **Collisions** : `col_*` de chaque GLB, murs du hall générés. Un GLB sans aucun `col_*` reçoit les murs du gabarit.
- **Chargement progressif** : la salle d'arrivée d'abord, les autres ensuite ; l'entrée d'une salle pas encore chargée est bloquée.
- **Performance** : l'intérieur d'une salle n'est affiché que si l'on y est ou si on peut le voir par son entrée ; le nombre de lumières est constant (une salle éclairée à la fois, 3 projecteurs dont 2 avec ombres et 6 ponctuelles au plus, plus le hall), ce qui évite de recompiler les shaders.
- **Rendu** : courbe AgX renforcée en contraste et saturation (`scene.js`), ombres de contact sous les meubles.

## Déplacement, personnage et rendu

- **Caméra douce** (`src/trois/amorti.js`) : regard, rotation au clavier, position et épaule amortis indépendamment de la fréquence d'images ; rapprochement immédiat devant un mur. Presque aucun retard en mouvement réduit.
- **Déplacement** (`src/trois/deplacement.js`, pur et testé) : accélération et freinage progressifs, course, saut avec gravité, vitesse recalée sur le déplacement réel (pas d'élan contre un mur). Balancement de tête discret en vue subjective, léger fléchissement à la réception.
- **Personnage** (`src/trois/personnage.js`, `public/modeles/visiteur.glb`) : repos, marche, course, saut. Caméra d'épaule amortie, raccourcie (et relevée) devant un mur, jamais dans un obstacle. Sans le fichier, la visite passe en vue subjective.
- **Moteur** (`src/trois/rendu.js`) : Vulkan n'est pas accessible depuis une page web ; on utilise `WebGPURenderer` (`three/webgpu`), qui passe par WebGPU (lui-même sur Vulkan, Direct3D 12 ou Metal) et se replie seul sur WebGL 2. Forcer le repli : `?rendu=webgl`.
- **Chaîne d'images** (TSL, identique sur les deux moteurs) : ombres PCF adoucies (projecteurs des salles, soleil de la verrière), occlusion ambiante (GTAO, demi-résolution), reflets d'environnement, bloom léger, profondeur de champ discrète (mise au point sur le personnage ou sur ce qui est visé), courbe AgX et étalonnage (contraste, saturation, ombres froides, hautes lumières chaudes), vignettage, grain de film. L'interface HTML n'est pas concernée.
- **Qualité** : Élevée (tout), Moyenne (sans occlusion ni profondeur de champ), Basse (densité de pixels 1, ombres figées, sans bloom). Choix automatique prudent (Élevée seulement avec WebGPU, 8 cœurs et 8 Go annoncés), abaissé d'un cran si la moyenne passe sous 30 images/s ; un choix manuel est mémorisé. Forcer : `?qualite=basse|moyenne|elevee`.
- **Mouvement réduit** (`prefers-reduced-motion`) : grain figé, sans balancement, sans élargissement du champ à la course, caméra sans retard.
- Diagnostic dans la console : `document.querySelector('.visite').visite.infos()` (moteur, qualité, sols) et `.etat()` (position, vue, vitesse).

### Personnage : source et licence

Par défaut, le visiteur est **la statue** (`public/modeles/statue.glb`) : un empereur romain en marbre veiné, couronné de lauriers dorés, en tunique et toge, généré par `musee/scripts/personnage_statue.py` à partir du visiteur Rocketbox `Male_Adult_08` (mêmes squelette et animations, même licence MIT). Les humains restent accessibles : `?visiteur=1` (visiteuse), `?visiteur=2` (visiteur).

**Éveil** (`src/trois/eveil.js`) : en arrivant par le hall (`#/3d` ou `#/3d/hall`), une fois le chargement des salles terminé (à chaque chargement de page), la statue est sur son socle en plein jour ; la nuit tombe, elle tremble, bouge tête, doigts, épaules, bras et jambe, perd poussière et éclats, descend de son socle, puis le visiteur prend la main (environ 17 s, bandes noires, Échap ou « Passer »). Mouvement réduit : simple fondu. `?eveil=1` force la séquence, `?eveil=0` la retire.

**Ambiance** (`src/trois/ambiance.js`) : une valeur `nuit` de 0 (jour) à 1 (nuit), appliquée pour l'instant à l'exposition et à la teinte de la chaîne d'images (`rendu.ambiance`). Console : `document.querySelector('.visite').visite.definirAmbiance(0.5)`.

Deux visiteurs humains en civil, issus de la bibliothèque **Microsoft Rocketbox** (dépôt GitHub `microsoft/Microsoft-Rocketbox`), licence **MIT** (ce n'est pas du CC0 : la mention de droits et le texte de la licence, `public/modeles/LICENCE-Rocketbox.txt`, doivent accompagner les fichiers).

- `public/modeles/visiteur.glb` (par défaut) : `Female_Adult_01`, chemisier rose et jean ;
- `public/modeles/visiteur-2.glb` (`?visiteur=2` dans l'adresse) : `Male_Adult_08`, chemise bleue et pantalon sombre.

Modifications : textures réduites (2048 px au plus, cartes spéculaires écartées), matériaux simplifiés, animations de la même bibliothèque (`idle_neutral_01`, `walk_fast_02`, `run_fast_01`) reportées sur le squelette et rendues sur place. La bibliothèque n'ayant pas de saut, `envol`, `air` et `reception` sont des poses composées pour le musée. Conversion faite avec Blender.

## Disposition du musée et hall modélisé

Toutes les dimensions et positions sont dans un seul module sans Three.js : [`src/salles/disposition.js`](src/salles/disposition.js). Mètres, repère glTF (Y vers le haut, nord = -Z, soit +Y dans Blender), centre du hall à l'origine, sol à y = 0. Conversion Blender : (x, y, z) Blender = (x, -z, y) glTF.

Hall de secours : pentagone régulier de côté 15,2 m (face des côtés à 10,46 m du centre, sommets à 12,93 m), 4,5 m de haut. Le premier côté est au nord ; chaque salle tourne autour de Y de l'angle indiqué (même signe que la rotation Z dans Blender).

| Salle | Origine de la salle (x ; z) | Rotation (°) | Milieu de l'entrée (x ; z) | Coins du seuil au sol (x ; z) |
|---|---|---|---|---|
| hasards-heureux | 1,10 ; -18,46 | 180 | -6,15 ; -10,46 | (-5,20 ; -10,46) (-7,10 ; -10,46) (-7,10 ; -10,76) (-5,20 ; -10,76) |
| salle-forte | 17,90 ; -4,66 | 108 | 8,05 ; -9,08 | (8,34 ; -8,18) (7,75 ; -9,98) (8,04 ; -10,08) (8,63 ; -8,27) |
| savants-fous | 9,96 ; 15,58 | 36 | 11,12 ; 4,85 | (10,36 ; 5,41) (11,89 ; 4,29) (12,07 ; 4,53) (10,53 ; 5,65) |
| concours-lepine | -11,74 ; 14,29 | -36 | -1,17 ; 12,08 | (-1,94 ; 11,52) (-0,40 ; 12,64) (-0,58 ; 12,88) (-2,12 ; 11,76) |
| collectifs | -17,22 ; -6,75 | -108 | -11,85 ; 2,62 | (-11,56 ; 1,71) (-12,14 ; 3,52) (-12,43 ; 3,43) (-11,84 ; 1,62) |

Chaque entrée fait 1,9 m de large et 2,7 m de haut. Le seuil (0,3 m, vers la salle) appartient au hall : sol, jambages et linteau.

### Fichiers facultatifs `musee/web/hall.glb` et `hall.json`

Copiés par `npm run salles`. Le hall modélisé n'est chargé que si `hall.json` déclare `"disposition": "pentagone-5"` (valeur de `DISPOSITION` dans `disposition.js`) : sans ce champ ou avec une autre valeur, le hall de secours reste, en visite libre comme en visite cinématique. Si la déclaration est bonne et `hall.glb` lisible, il remplace le sol, les murs et le plafond du hall de secours ; sinon celui-ci reste. Les salles, leurs positions et les enseignes des entrées ne changent pas.

- Le GLB est exprimé dans le repère du musée ci-dessus (pas de déplacement à l'import).
- Si ses `col_*` ferment l'un des cinq seuils, le site écarte tout le hall modélisé et garde le hall de secours (message dans la console).
- Ne rien construire dans l'emprise des salles, au-delà du seuil de chaque entrée.
- Prévoir la face des murs d'entrée 2 cm devant la ligne du seuil. Le site pose l'enseigne (2,5 x 0,83 m, centrée à 3,2 m) 4 cm devant cette ligne et l'encadrement lumineux de l'entrée 3 cm devant : laisser cette place libre.
- `col_*` : collisions, une boîte par obstacle. Elles doivent fermer tout le tour de la place, jambages compris, sinon le visiteur peut sortir du musée. Sans aucun `col_*`, les murs invisibles du pentagone sont conservés.
- `sol_*` : sols praticables en hauteur (escaliers, rampes, mezzanine), voir les conventions ci-dessous.
- `depart_visiteur` : départ dans le hall (regard vers `depart.cible` du JSON, sinon vers le plan).
- `plan_hall` (facultatif, objet vide) : position et orientation du pupitre du plan (face lisible vers +Z glTF), par défaut en (0 ; 1). Son emprise de 1,8 x 0,7 m est ajoutée aux collisions.
- Le dôme et le ciel doivent être dans le GLB (matériaux émissifs) : le fond de la scène est sombre.
- `hall.json` : `disposition` (obligatoire, voir plus haut), puis les mêmes champs qu'une salle, tous facultatifs : `lumieres` (3 ponctuelles ou projecteurs au plus, traités comme ponctuels, et 1 directionnelle pour le soleil de la verrière, sans ombre), `rendu_threejs` (`toneMappingExposure`, `ambiance`), `depart`. Les lumières incluses dans le GLB l'emportent sur celles du JSON.

## Conventions du GLB

- `oeuvre_*` : groupe cliquable, de même nom que l'`id` de l'œuvre (ou que son champ `noeud` dans le JSON) ;
- `depart_visiteur` : position de départ (le regard est tourné vers les œuvres, ou vers `depart.cible` du JSON) ;
- `col_*` : collisions, rendues invisibles. Utiliser une boîte par obstacle (l'empreinte au sol est convexe : un seul maillage entourant toute la salle ne convient pas). Une boîte ne bloque que si elle occupe la tranche du corps au-dessus des pieds du visiteur (de +0,25 m à +1,75 m) : une rambarde de mezzanine bloque celui qui est sur la mezzanine, pas celui qui passe dessous ;
- `sol_*` : sols praticables, rendus invisibles (un maillage simple suffit : dessus des marches, plan incliné d'une rampe, dalle de mezzanine). Seules comptent les faces tournées vers le haut et de pente inférieure à 60°. Le sol par défaut reste le plan y = 0, partout. Le visiteur monte d'une surface à l'autre si l'écart ne dépasse pas **0,35 m** (marche franchissable) ; une surface plus haute, à moins de 1,75 m au-dessus des pieds, l'arrête comme un mur. Il descend une rampe ou un escalier collé au sol (écarts de 0,35 m au plus) ; au-delà il tombe, et aucune chute ne traverse une surface `sol_*`. Prévoir des `col_*` (rambardes) au bord des parties hautes ;
- yeux à 1,6 m au-dessus du sol courant ; le point de départ peut être sur une surface `sol_*`.

## Format du JSON

Format attendu (d'autres noms de champs courants sont acceptés, voir `donnees.js`) :

```json
{
  "oeuvres": [{ "id": "oeuvre_batterie_sel", "annee": 2038, "titre": "…", "cartel": "…", "texte_alternatif": "…" }],
  "lumieres": [{ "type": "point", "position": [0, 3, 0], "couleur": "#ffffff", "energie": 100 }],
  "depart": { "position": [0, 0, 2], "cible": [0, 1, -2] }
}
```

Sont aussi lus : `cartel_noeud` (nœud du GLB qui ouvre la même fiche), `angle` (cône total d’un spot, en radians), `penombre`, `ombre`, et `rendu_threejs` (tone mapping AgX, exposition, ambiance).

Positions dans le repère glTF (Y vers le haut) ; ajouter `"repere": "blender"` si elles sont en Z vers le haut. `energie` ou `puissance` sont lues en watts, `intensite` telle quelle. Les lumières du JSON ne servent que si le GLB n'en contient pas.
