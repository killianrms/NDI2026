# Disposition de la nef centrale (hall, itération 3, disposition `nef-6`)

Source : `musee/scripts/hall.py` (constantes en tête de fichier). Fichiers : `musee/web/hall.glb`, `hall.json`.
Ce document sert à aligner le site et les six salles sur la nef. Les salles ne sont pas modifiées ici.

## Repère

- glTF / Three.js : mètres, **Y vers le haut**, nord = **-Z**. Blender : (x, y, z) Blender = (x, -z, y) glTF.
- Origine : centre de la nef, au niveau du sol. **Sol de la nef à y = 0.**
- Le visiteur entre au sud (+Z) et regarde vers le nord (-Z) : allée centrale, escalier, horloge.

## Dimensions (glTF)

| Élément | Valeur |
|---|---|
| Intérieur de la nef | x de -10 à 10 (20 m), z de -27 à 27 (54 m) |
| Murs longs | épaisseur 0,5 m : face nef x = ±10, face salle x = ±10,5 |
| Murs de bout | z = ±27 à ±27,5 |
| Corniche, naissance de la voûte | y = 13 ; voûte en berceau de rayon 10, sommet y = 23, interrompue par la croisée |
| Croisée sous coupole | carré x et z de -10 à 10 ; pendentifs de y = 13 à 23 ; tambour vitré y = 23 à 26,8 ; dôme vitré de rayon 10 (sommet 36,65) ; lanterne jusqu'à y = 40,55 ; lunettes vitrées est et ouest au-dessus de la corniche |
| Fenêtres | murs longs : 12 baies en plein cintre par mur (2,5 x 5,15 m, appui y = 5,5, centres z = -20 à 24 par pas de 4) ; murs de bout : 2 baies (3,6 m, appui y = 5,2, x = ±6,6) ; lunettes vitrées des bouts |
| Colonnades | x = ±7, colonnes tous les 4 m de z = 22 à z = -18, plus 4 colonnes en z = -20,2 |
| Bas-côtés (de plain-pied) | x de ±7 à ±10, plafond y = 4 (dessous des terrasses), poutres à y = 3,6 au droit des colonnes |
| Terrasses (mezzanine en U) | y = 4,5 : latérales x de ±7 à ±10 sur toute la longueur ; nord z de -20,2 à -27 |
| Escalier monumental | axe x = 0, largeur 6 m, de z = -9,04 à z = -20,2 ; 26 marches de 0,173 m (giron 0,38 m), palier à y = 2,25 (z de -13,6 à -15,64) |
| Ascenseur (alternative à l'escalier) | cabine x 7,6 à 9,6, z -22,4 à -24,6 ; porte côté ouest ; paliers `ascenseur_bas` (6,9 ; 0 ; -23,5) et `ascenseur_haut` (y = 4,5) |
| Horloge | cadran de 5,4 m de diamètre, centre (0 ; 17,4 ; -26,9), dans la lunette nord, à 8 h 01 |
| Départ | `depart_visiteur` en (0 ; 0 ; 23), regard vers -Z, cible (0 ; 12 ; -26) pour voir la coupole |
| Pupitre du plan | `plan_hall` en (-3,4 ; 0 ; 21,5) |

## Les six entrées (toutes de plain-pied, y = 0)

Largeur **4,0 m**, hauteur **3,4 m**, seuil dans l'épaisseur du mur (0,5 m). La salle commence sur la face
extérieure du mur (x = ±10,5). Un nœud vide `entree_<id>` est posé au centre du seuil côté salle ; son axe
local +Z glTF (Y Blender) pointe vers la salle.

| id | Nom | Mur | Centre du seuil côté nef | Centre côté salle | Direction vers la salle |
|---|---|---|---|---|---|
| `hasards_heureux` | Les Hasards Heureux | ouest | (-10 ; 0 ; 16) | (-10,5 ; 0 ; 16) | -X |
| `savants_fous` | Les Savants Fous | ouest | (-10 ; 0 ; 0) | (-10,5 ; 0 ; 0) | -X |
| `concours_lepine` | Le Concours Lépine du Futur | ouest | (-10 ; 0 ; -16) | (-10,5 ; 0 ; -16) | -X |
| `collectifs` | Les Collectifs | est | (10 ; 0 ; 16) | (10,5 ; 0 ; 16) | +X |
| `salle_forte` | La Salle Forte | est | (10 ; 0 ; 0) | (10,5 ; 0 ; 0) | +X |
| `casino_futur` | Le Casino du Futur | est | (10 ; 0 ; -16) | (10,5 ; 0 ; -16) | +X |

Ouverture n : z de (centre - 2) à (centre + 2). Entraxe des salles 16 m : une salle de 12 x 12 m centrée sur
son entrée laisse 4 m entre deux salles voisines. Emprise libre conseillée pour chaque salle : x de ±10,5 à
±22,5, z du centre - 7 au centre + 7.

Pour brancher une salle du gabarit actuel (ouverture de 1,9 m dans son mur +X, sas en L jusqu'à z = -8 de
son repère) : tourner la salle pour que la sortie de son sas regarde la nef, poser cette sortie sur la face
x = ±10,5 au droit d'une entrée ; le site doit alors fermer le reste de l'ouverture (4 m) ou la salle
élargir son sas. Ce choix appartient au site et aux auteurs des salles.

## Contrat avec le moteur web

- Aucune lumière dans le .glb ; textures 1024 px sauf le panorama (2048 x 1024) ; fichier de 9,0 Mo environ (limite 15 Mo).
- `col_*` : boîtes d'obstacle **en 3D**. Les balustrades des terrasses (`col_Balustrade_*`, y de 4,5 à 5,7)
  sont au-dessus des bas-côtés : un test en 2D seul fermerait l'accès aux six salles. Tester la hauteur.
- `sol_*` : surfaces praticables invisibles (marches fusionnées en rampes `sol_escalier_volee_1`, `_palier`,
  `_volee_2`, terrasses `sol_terrasse_nord`, `_est`, `_ouest`). Marche franchissable 0,35 m au plus : les
  pieds suivent la plus haute surface sous le visiteur qui ne dépasse pas les pieds de plus de 0,35 m.
  Les limons de l'escalier (`col_limon_*`) empêchent d'y entrer par les côtés.
- Accessibilité : les six salles et toute l'exposition sont de plain-pied. Les terrasses sont facultatives,
  joignables par l'escalier ou l'ascenseur (téléportation entre `ascenseur_bas` et `ascenseur_haut`).
- `Nef_ciel` : sphère panoramique émissive de 90 m de rayon centrée à l'origine (parc à la lumière dorée et ciel, HDRI Poly Haven
  CC0 Park Bench ramené en JPEG), vue par les fenêtres, la verrière et la coupole. Plan lointain de caméra à 200 m au moins ; hors
  brouillard et ombres. Masquée dans les rendus Cycles (le fond d'environnement est le même HDRI). Masquer `col_*` et `sol_*`.
- Les vestibules colorés de la carte (`Vest_*`, `scripts/carte.py`) ne sont pas dans `hall.glb` : les salles réelles
  se posent derrière chaque entrée.
- `hall.json` : 1 soleil directionnel avec ombres et 3 ponctuelles, réglages du rendu, départ, entrées.
