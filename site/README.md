# Musée des réussites de l'Humanité (site)

Musée virtuel avec une visite en 3D et une visite accessible sans 3D. Les découvertes exposées sont imaginées et signalées comme telles.

## Lancement

```sh
npm install
npm run dev       # copie les salles, prépare les images, démarre le serveur de développement
npm test          # tests : chrono, chargeur, collisions, portes, enquête, Hubert, visite guidée
npm run build     # copie les salles, prépare les images, construit dist/
npm run preview   # sert dist/
npm run salles    # copie seule : ../musee/web vers public/salles
npm run images    # images de la visite guidée (ajouter -- --force pour tout refaire)
```

La copie n'échoue pas si les fichiers sont absents : le site affiche alors une salle provisoire avec les mêmes œuvres. Un fichier déjà copié dans `public/salles` reste en place tant qu'on ne le supprime pas.

## Commandes de la visite 3D

| Action | Clavier et souris | Écran tactile |
|---|---|---|
| Avancer, reculer | Z / S (W / S), flèches haut et bas | boutons ▲ ▼ |
| Pas de côté | Q / D (A / D) | boutons ◀ ▶ |
| Tourner | souris (cliquer dans la salle), flèches gauche et droite | glisser le doigt, boutons ⟲ ⟳ |
| Examiner une œuvre | E (centre de l'écran) ou clic | toucher l'œuvre ou « Examiner l'œuvre » |
| Fermer la fiche | Échap | bouton « Fermer » |
| Franchir une porte | marcher vers elle, E ou clic | toucher la porte ou « Franchir la porte » |
| Liste des salles | M, Échap pour fermer | « Changer de salle » |
| Appeler ou réduire Hubert | H (Échap pour réduire) | bouton hibou |

## Chrono

Compte à rebours jusqu'à la prochaine occurrence de 8 h 01 (heure locale), puis écran de fin. Il se désactive dans la visite accessible (choix mémorisé, valable aussi en 3D) ou depuis l'écran de fin.

Paramètres de test, à placer avant le `#` :

- `/?chrono=10` : fin dans 10 secondes ;
- `/?chrono=off` : chrono désactivé.

## Hubert, le hibou-guide

Mascotte originale (dessin SVG dans `src/mascotte/dessin.js`), en texte uniquement, sans son ni service d’IA : tous les conseils sont écrits à l’avance dans `src/mascotte/logique.js`.

| Situation | Aide proposée |
|---|---|
| Accueil | conseille un mode selon l’appareil (3D disponible, tactile, mouvement réduit) et l’ouvre |
| Visiteur 3D immobile ou bloqué | conduit devant une œuvre ou ramène au départ |
| Fiche d’œuvre ouverte | aide dans la fiche, signale l’œuvre concernée par l’anomalie |
| Chrono à 5 minutes puis 1 minute | désactive le chrono |
| Anomalie du registre | ouvre l’enquête, puis guide ses étapes |

Il se réduit, se met en silence (aucune intervention spontanée) et sa fréquence se règle (délai minimal entre deux aides de même nature, et délai d’immobilité). Les préférences sont mémorisées sur l’appareil. Il ne prend jamais le focus de lui-même ; son clignement d’yeux respecte `prefers-reduced-motion`.

## Détective de données

Adresse : `#/enquete/hasards-heureux`, accessible depuis la salle accessible, la 3D et Hubert. Un seul résultat, le total des découvertes de la salle : 3 affiché, une fiche recopiée étant comptée deux fois. On consulte les fiches et la règle, on rejoue le calcul, on compare avec le résultat corrigé (2), puis on accepte la correction ou on laisse l’anomalie à vérifier, motif obligatoire. Le journal des décisions (date, choix, motif, valeurs) reste consultable sur l’appareil ; les fiches sources ne sont jamais modifiées. Les données sont dans `enquete`, dans le registre des salles.

## Visite accessible : la visite guidée

`#/accessible/<salle>` présente une séquence par salle : un plan d’ensemble puis un plan par œuvre, avec titre, année, cartel et mention « Découverte imaginée » sur une carte opaque (contraste conforme AA quelle que soit l’image). Le défilement reste celui du navigateur : il est seulement lu pour zoomer, déplacer et fondre des images fixes. Rien ne démarre seul.

- Navigation : sommaire des salles, liste des plans, « Plan précédent » et « Plan suivant », « Passer la séquence ».
- Un titre par plan, un texte alternatif par image, chargement différé.
- « Réduire les animations » (activé d’office si le système le demande) : plans immobiles, l’un sous l’autre.
- Le chrono, l’enquête et Hubert restent disponibles.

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
src/main.js                   navigation (#/, #/3d/<salle>, #/accessible/<salle>, #/enquete/<salle>)
src/salles/registre.js        registre des salles, parcours
src/salles/contenus.js        textes et palettes des salles provisoires
src/salles/chargeur.js        lecture des fichiers, sans jamais lever d'erreur
src/salles/donnees.js         normalisation tolérante du JSON
src/chrono/                   logique (pure) et affichage
src/visite-guidee/            plans, mouvements, préférence d’animation
scripts/preparer-images.mjs   images de la visite guidée (outils/capture.* pour les captures)
src/enquete/                  détective de données : calcul et journal
src/mascotte/                 Hubert : conseils, préférences, panneau, dessin
src/trois/                    visite 3D, collisions, préparation de scène, salle provisoire
src/ui/                       accueil, visite accessible, fiche, enquête, écran de fin
tests/                        tests node:test
```

## Les cinq salles

Les cinq salles se visitent en 3D et en visite accessible : Les Savants Fous, Le Concours Lépine du Futur, Les Collectifs, Les Hasards Heureux et La Salle Forte. La 3D s'ouvre sur Les Hasards Heureux (`principale` dans le registre).

Tant qu'une salle n'a pas son fichier GLB, le site affiche une salle provisoire : formes simples (`src/trois/formes.js`), palette et textes (`src/salles/contenus.js`). Chaque texte alternatif décrit la forme affichée : modifier les deux ensemble.

### Remplacement par les vrais fichiers

Déposer `<id>.glb` et `<id>.json` dans `../musee/web`, puis `npm run salles` (ou `npm run build`). Noms attendus : `savants_fous`, `concours_lepine`, `collectifs`, `hasards_heureux`, `salle_forte`. La copie accepte aussi les tirets ou le nom complet de la salle (par exemple `les_savants_fous`) et renomme. Aucun code à changer. Si le JSON décrit des œuvres aux identifiants différents, il remplace les provisoires qu'il ne reprend pas.

### Passages entre salles

Les salles forment une boucle. On franchit une porte en marchant vers elle, avec E, par un clic ou avec le bouton tactile. La touche M (ou « Changer de salle ») ouvre la liste des salles ; Échap la ferme. Le chrono continue d'une salle à l'autre.

Les portes sont ajoutées par le site, y compris aux GLB réels :

1. un nœud `porte_precedente` ou `porte_suivante` du GLB fixe la position (au sol, contre un mur d'axe) ;
2. sinon, la porte est posée contre le mur trouvé selon le gabarit commun : suivante dans le mur droit (+X) vers z = -4,3 (dans les Hasards Heureux, au fond du sas), précédente sur le mur d'entrée (+Z) vers x = -3.

Une salle d'un autre gabarit doit fournir les deux nœuds ou laisser ces emplacements libres.

## Conventions du GLB

- `oeuvre_*` : groupe cliquable, de même nom que l'`id` de l'œuvre (ou que son champ `noeud` dans le JSON) ;
- `depart_visiteur` : position de départ (le regard est tourné vers les œuvres, ou vers `depart.cible` du JSON) ;
- `col_*` : collisions, rendues invisibles. Utiliser une boîte par obstacle (l'empreinte au sol est convexe : un seul maillage entourant toute la salle ne convient pas). Les volumes de moins de 25 cm de haut ou situés au-dessus de la tête ne bloquent pas ;
- le sol est supposé à la hauteur 0 (yeux à 1,6 m).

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
