# Crédits des ressources

## Textures (Poly Haven, licence CC0 1.0 : https://polyhaven.com/license)

Téléchargées en 2k JPG par `musee/scripts/fetch_assets.py` dans `musee/assets/<nom>/`.

| Ressource | Auteur(s) | URL | Licence | Usage |
|---|---|---|---|---|
| Concrete Floor 02 | Rob Tuytel | https://polyhaven.com/a/concrete_floor_02 | CC0 | Sol, socle |
| Plastered Wall 04 | Rob Tuytel | https://polyhaven.com/a/plastered_wall_04 | CC0 | Murs |
| Dark Rock | Amal Kumar | https://polyhaven.com/a/dark_rock | CC0 | Surface de la comète |
| Rock Boulder Dry | Dimitrios Savva, Rico Cilliers | https://polyhaven.com/a/rock_boulder_dry | CC0 | Relief de la comète |
| Fine Grained Wood | Rob Tuytel | https://polyhaven.com/a/fine_grained_wood | CC0 | Bancs, mains courantes, table tactile |

## Autres éléments

- Police : police intégrée de Blender.
- Modèles (comète, atterrisseur Philae, mobilier, architecture) : créés par script pour ce projet.
- Aucun logo ni marque.

## Source des faits (cartel de la salle 2014)

- https://en.wikipedia.org/wiki/Philae_(spacecraft) : atterrissage le 12 novembre 2014, rebonds, immobilisation à l'ombre,
  environ 64 heures sur la première batterie ; départ de Rosetta le 2 mars 2004, arrivée le 6 août 2014.

## Salle « Les Hasards Heureux » (2030 et 2038, découvertes imaginées)

- Textures : aucun nouveau téléchargement. Les textures Poly Haven CC0 déjà présentes (Plastered Wall 04, Concrete Floor 02,
  Fine Grained Wood, et Rock Boulder Dry pour le grain du sel renversé, voir le tableau plus haut) sont recolorées
  et réduites en 512 ou 1024 px par `musee/kit/web.py`, dans
  `musee/assets/_genere/` (fichiers régénérés à chaque construction).
- Carrelage en damier du sol et faïence « métro » du mur : générés par script (`kit/web.py`, `textures_carrelage`),
  avec le grain de Concrete Floor 02 (CC0).
- Modèles (boîte de culture, tasse, bouteille rongée, colonies, casserole, spaghettis, cristaux de sel, électrodes,
  ampoule, jauge, salière, suspensions, étagère et verrerie) : créés par script pour ce projet
  (`musee/scripts/salle_hasards.py`). Police intégrée de Blender. Aucun logo ni marque.
- Les deux œuvres (Plastique Mangeable, 2030 ; Super-Batterie au Sel, 2038) sont des fictions, signalées comme telles
  sur les cartels, sur le mur du fond et dans `web/hasards_heureux.json`.

### Sources des faits réels (panneau « D'autres hasards, bien réels »)

- https://en.wikipedia.org/wiki/Saccharin : Constantin Fahlberg, 1879, goût sucré remarqué sur ses mains au repas.
- https://en.wikipedia.org/wiki/History_of_penicillin : Alexander Fleming, 1928, moisissure sur une boîte de culture
  laissée pendant ses vacances.
- https://en.wikipedia.org/wiki/Microwave_oven : Percy Spencer, 1945, barre chocolatée fondue près d'un magnétron de radar.

## Salle « Les Savants Fous » (2033 à 2041, découvertes imaginées)

- Textures : aucun nouveau téléchargement. Textures Poly Haven CC0 déjà présentes (Plastered Wall 04, Concrete Floor 02,
  Fine Grained Wood) recolorées par `musee/scripts/salle_savants.py` dans `musee/assets/_genere_savants/`.
- Parquet (à partir de Fine Grained Wood), cellules de la feuille artificielle (grain de Concrete Floor 02) et trois
  petites photos dessinées : générés par script.
- Modèles (buste, bulles, fiole, feuille, lampe-soleil, maison, seringue, virus, puce, cerveau, tableau noir,
  bibliothèques, lambris) : créés par script pour ce projet. Police intégrée de Blender. Aucun logo ni marque.
- Les quatre œuvres (Implant Polyglotte, 2033 ; Photosynthèse Artificielle, 2035 ; Vaccin Universel, 2037 ; Implant de
  Mémoire, 2041) sont des fictions, signalées sur le tableau du mur du fond, sur les cartels et dans `web/savants_fous.json`.

### Faits réels (panneau « De vraies découvertes »)

Connaissances générales établies (sources de référence : articles Wikipédia correspondants) :
- Jan Ingenhousz, 1779 : les plantes rejettent de l'oxygène à la lumière (https://en.wikipedia.org/wiki/Jan_Ingenhousz).
- Edward Jenner, 1796 : inoculation contre la variole, premier vaccin (https://en.wikipedia.org/wiki/Edward_Jenner).
- Louis Pasteur, 1885 : vaccination de Joseph Meister contre la rage (https://en.wikipedia.org/wiki/Louis_Pasteur).
- 1953 : structure en double hélice de l'ADN, Watson et Crick, à partir notamment des clichés de Rosalind Franklin
  (https://en.wikipedia.org/wiki/Rosalind_Franklin).

## Salle « La Salle Forte » (2044 et 2045, œuvres imaginées)

- Textures : aucun nouveau téléchargement. Textures Poly Haven CC0 déjà présentes (Plastered Wall 04, Concrete Floor 02,
  Fine Grained Wood, Dark Rock pour la surface de Mars) recolorées et réduites par `musee/kit/web.py`, dans
  `musee/assets/_genere_forte/` (dossier propre à la salle, régénéré à chaque construction).
- Dalles du sol, panneaux blindés du mur du fond et ruban jaune et noir : générés par script (`musee/scripts/salle_forte.py`).
- Modèles (porte de chambre forte, vitrines, vitre brisée, coussin à empreinte, plaque « Avant le vol », marqueurs, lasers,
  balise, passeport, globe de Mars, caméras, écran d'alerte) : créés par script pour ce projet. Police intégrée de Blender.
  Aucun logo ni marque.
- Les deux œuvres (Lien Neuronal 1, 2044 ; Premier Passeport Martien, 2045) et le vol sont des fictions, signalées sur les
  cartels, sur le mur du fond et dans `web/salle_forte.json`.

### Sources des faits réels (panneau « Avant 2044, des faits bien réels »)

- https://en.wikipedia.org/wiki/Mona_Lisa : volée au Louvre en 1911 par Vincenzo Peruggia, retrouvée à Florence en 1913.
- https://en.wikipedia.org/wiki/Hans_Berger : premier enregistrement de l'électroencéphalogramme humain en 1924.
- https://en.wikipedia.org/wiki/Perseverance_(rover) : atterrissage dans le cratère Jezero le 18 février 2021.

## Hall central et carte du musée (`scripts/hall.py`, `scripts/carte.py`)

| Ressource | Auteur(s) | URL | Licence | Usage |
|---|---|---|---|---|
| Sandstone Blocks 08 | Rob Tuytel | https://polyhaven.com/a/sandstone_blocks_08 | CC0 | Murs en pierre claire du hall |
| Slab Tiles | Dario Barresi, Dimitrios Savva | https://polyhaven.com/a/slab_tiles | CC0 | Grain et relief des dalles en damier de la nef (carrelage généré par script) |
| Kloofendal 48d Partly Cloudy (Pure Sky) | Greg Zaal, Jarod Guest | https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky | CC0 | Ciel des rendus de l'itération 2 (remplacé à l'itération 3) |
| Park Bench | Greg Zaal | https://polyhaven.com/a/park_bench | CC0 | Parc, étang et ciel au soleil bas vus par les fenêtres et la coupole : fond d'environnement des rendus Cycles et panorama émissif `Nef_ciel` (2048 x 1024, teinte dorée ajoutée par script) du hall web. Remplace le 2026-12-04 l'HDRI Canary Wharf (Andreas Mischok, CC0), retiré car il montrait un quartier d'affaires et une enseigne lisible |

- Téléchargées en 2k (textures JPG, HDRI .hdr) par les scripts ; textures recolorées en 1024 px dans `musee/assets/_genere_hall/`.
- Nef (itération 2, 2026-12-03) : architecture, colonnades, verrière en berceau, horloge, escalier, ascenseur,
  sculptures (« La Vague », « L'Envol », « Le Ruban », « L'Équilibre », « La Sphère des Réussites ») et vitrines
  sont de la géométrie propre créée par script ; aucune œuvre réelle reproduite. Références d'architecture
  consultées seulement (aucune image copiée) : nef sous verrière et horloge dans la lunette d'une ancienne gare
  parisienne devenue musée (nef de 138 x 40 x 32 m, site officiel du musée), galerie à colonnes et escaliers
  d'un musée des beaux-arts de Montpellier. Aucun nom de musée dans la scène. Police intégrée de Blender.
- Itération 3 (2026-12-03) : croisée sous coupole vitrée (pendentifs, tambour, dôme, lanterne), fenêtres hautes et baies,
  cartouche de l'inscription : géométrie propre créée par script. Seule ressource ajoutée : un HDRI de vue extérieure, aujourd'hui Park Bench ci-dessus.

## Personnage principal : la statue (`site/public/modeles/statue.glb`)

- Base : visiteur `Male_Adult_08` de la bibliothèque **Microsoft Rocketbox** (dépôt GitHub `microsoft/Microsoft-Rocketbox`),
  licence **MIT** (pas du CC0) : la mention de droits et le texte `site/public/modeles/LICENCE-Rocketbox.txt` accompagnent
  le fichier. Squelette, animations (`repos`, `marche`, `course`, `envol`, `air`, `reception`) et allures repris de
  `visiteur-2.glb`.
- Tête : **Marble Bust 01** de **Poly Haven** (https://polyhaven.com/a/marble_bust_01), licence **CC0 1.0**
  (https://polyhaven.com/license). glTF 1k téléchargé par le script (données seules) ; tête et cou découpés, posés et
  liés à l'os de la tête, texture couleur éclaircie (1024 px), carte de normales 1k reprise.
- Transformation par `musee/scripts/personnage_statue.py` (Blender) : seules les mains Rocketbox sont gardées ; corps nu
  musclé, toge drapée, sandales, couronne de lauriers et fibule dorées créés par le script ; marbre veiné procédural et
  occlusion cuits dans une texture.
