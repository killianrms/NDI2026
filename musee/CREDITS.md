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
