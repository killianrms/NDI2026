# Tasks: Musée virtuel

État au 2026-12-04 à 0 h 45. Inscrire son nom devant une tâche avant de la commencer.

## Phase 1 : socle (fait)

- [x] T001 Site Vite + Three.js, chrono, visite accessible dans `site/`
- [x] T002 Contrat des salles et copie dans `site/scripts/copier-salles.mjs`
- [x] T003 Salles provisoires pour les salles sans GLB dans `site/src/trois/salle-remplacement.js`

## Phase 3 : US1 visite 3D continue

- [x] T004 [US1] Musée continu sans porte dans `site/src/trois/`, positions dans `site/src/salles/disposition.js`

## Phase 4 : US2 visite accessible

- [x] T005 [US2] Visite guidée au défilement (remplacée par la visite cinématique, T035, `site/src/cinematique/`)
- [ ] T006 [US2] Tester lecteur d'écran, contrastes, mobile, Firefox, Safari sur `site/`

## Phase 5 : US3 salles Blender

- [x] T007 [US3] Les Hasards Heureux, validée, dans `musee/scripts/salle_hasards.py`
- [x] T008 [P] [US3] La Salle Forte dans `musee/scripts/salle_forte.py` : livrée (itération 1)
- [x] T009 [P] [US3] Les Savants Fous dans `musee/scripts/salle_savants.py` : livrée (itération 1)
- [x] T010 [US3] Vérification it. 1 faite : Savants Fous et Salle Forte refusées sans défaut bloquant (`musee/ETAT-5-SALLES.md`) ; suite en T025
- [x] T011 [P] [US3] Le Concours Lépine dans `musee/scripts/salle_lepine.py` : livrée par Julian, à juger
- [x] T012 [P] [US3] Les Collectifs dans `musee/scripts/salle_collectifs.py` : livrée par Julian, à juger
- [x] T013 [US3] Carte it. 1 : `musee/scripts/hall.py`, `carte.py`, `musee/carte/musee.blend`, rendus `musee/rendus/carte/it1/` (5 côtés, salles encore derrière des portes)

## Phase 5 bis : 6 salles, musée 2006-2046 (décision de Julian, 22 h, `musee/PLAN-6-SALLES.md`)

Julian et Claude reprennent toutes les salles Blender (T010 à T012 compris), rendues sur le serveur GPU de
Julian. L'équipe des défis garde les jeux, Hubert, le P2P et le cyber.

- [x] T023 (Clément pour le site) Contrat à 6 salles : identifiant `casino_futur`, nef `nef-6` (remplace le hall
  hexagonal), mention « Fait réel » et champ `source` ; salles livrées, site branché
- [x] T024 (Julian + Claude) Œuvres réelles 2006-2026 ajoutées dans chaque salle, dates vérifiées sur leur source
- [x] T025 (Julian + Claude) Les Savants Fous it. 2 et La Salle Forte it. 2 : corrections du vérificateur et œuvres réelles
- [x] T026 (Julian + Claude) Les Hasards Heureux reconstruite avec ses 2 œuvres réelles
- [x] T027 (Julian + Claude) Le Concours Lépine (T011) puis Les Collectifs (T012)
- [x] T028 (Julian + Claude) Le Casino du Futur dans `musee/scripts/salle_casino.py` (décor et objets ; les jeux jouables vont dans T018)

Salles au gabarit `nef-15x20` poussées par Julian le 2026-12-03 (T024 à T028). Seuls les Hasards Heureux ont été
jugés sur une itération antérieure : voir `musee/ETAT-5-SALLES.md`.

- [ ] T037 Juger les 6 salles avec un vérificateur indépendant (`musee/GRILLE.md`)

## Pour le Claude de Julian (2026-12-04, nuit) : deux agents sur le même dépôt

Répartition : le Claude de Julian tient les salles (`musee/scripts/salle_*.py`, `salle_type.py`, `commun.py`) ;
le Claude de Clément tient `site/`, la nef (`hall.py`, `carte.py`) et le personnage. Faire `git pull` avant de
retoucher une salle, petits commits, ne jamais régénérer un GLB avec un script plus ancien que `origin/main`.

Fait par le Claude de Clément dans tes salles, à relire (annulable par `git revert`) : les cartels et sources
des œuvres réelles de Hasards, Savants, Lépine, Collectifs et Casino sont ramenés à la formulation de
`musee/PLAN-6-SALLES.md` (règle : aucun fait réel au-delà du plan) ; date fausse retirée pour les chenilles ;
l'écran poker affiche « IA contre 4 ». Scripts, `.blend`, `.glb` et `.json` régénérés.

- [ ] T040 (Claude de Julian) Salle Forte : mêmes écarts au plan (nom propre, « BLOC 0 », référence du règlement
  dans le cartel RGPD) à simplifier ou à faire ajouter au plan avec une source ; non modifiée
- [ ] T041 (Claude de Julian) Refaire les rendus des œuvres réelles des 5 salles (anciens cartels visibles)
- [ ] T042 Vérifier en ligne les faits non contrôlés (téléphone 2007, vol sur Mars, Higgs, CRISPR, trou noir,
  quiz 2011, go 2016, PNAS 2018, bloc 2009, RGPD) et relire les œuvres imaginées

- [ ] T043 (Claude de Julian) Salles uniques, plus de boîtes rectangulaires : dans l'enveloppe `nef-15x20`
  (contrat inchangé : entrée de 4 m en +Z, `col_*`, `sol_*`, identifiants), donner à chaque salle son propre
  volume : rotonde à coupole, octogone, voûte en berceau, estrades et niveaux, alcôves, pans obliques,
  verrière percée. Prévoir de vraies ouvertures (fenêtres, verrière) et des luminaires modélisés : le site
  ajoute la nuit, le clair de lune et des rayons à travers ces ouvertures. Livrer salle par salle

Lots du Claude de Clément : T044 superposition de textures du mur côté hall et saccades (fait) ; T045 personnage
statue (buste de César au corps sculpté) et animation d'éveil (fait, modèle à améliorer, T047) ; T046 nuit, clair de lune, rayons, brume, grain ; T048 montage
de caméra en visite libre.

- [x] T046 (Claude de Clément) Nuit, clair de lune, rayons, brume, occlusion sous les terrasses, écran de chargement
- [x] T049 (Claude de Clément) Hubert en 3D : suit le visiteur, rejoint la statue à l'éveil, ne parle qu'au clic
- [ ] T048 (Claude de Clément) Montage de caméra en visite libre

## Après la carte it. 1

- [x] T030 Salles ouvertes sans porte : remplacée par la nef et le gabarit `nef-15x20`
- [ ] T031 (Clément) Publier la nef à dôme et fenêtres (`musee/web/hall.glb`, it. 3) avec le branchement du site
- [ ] T032 Passe de détails réalistes du hall (pierre, oculus, charpente)
- [x] T038 (Clément) Personnages détaillés (Rocketbox, licence MIT jointe) : publiés avec T036
- [ ] T039 Choisir la vue extérieure des fenêtres de la nef (photo de Londres actuelle, à remplacer ?)

## Lots pris par Clément à 22 h (ne pas y toucher sans en parler)

- [x] T033 (Clément) Moteur 3D : marche, course, saut, sols en hauteur (`sol_*`), personnage CC0, WebGPU avec repli WebGL 2, rendu cinéma (`site/src/trois/`)
- [x] T034 (Clément) Nef centrale à 6 accès : `musee/scripts/hall.py`, `carte.py`, rendus `musee/rendus/carte/it2/`, cotes dans `musee/carte/DISPOSITION-NEF.md`. Reste T036
- [x] T035 (Clément) Visite cinématique à caméra pilotée par le défilement et refonte de l'interface (`site/src/ui/`, `site/src/visite-guidee/`)
- [x] T036 (Clément, avec Julian pour les salles) Brancher la nef dans le site : `disposition.js` à 6 entrées, escalier `sol_*`, salles raccordées aux ouvertures de 4 m

## IMPORTANT pour Julian (22 h 50) : nouveau gabarit des salles

Lire `musee/carte/GABARIT-SALLES.md` avant de construire : salles de 15 x 20 x 6 m, entrée centrale de 4 m
sans sas, fenêtres au fond, champ JSON `"gabarit": "nef-15x20"`, chaque salle unique et aussi détaillée que
possible. Les salles Blender (T024 à T028) restent à Julian. Clément fait la nef, le dôme, les fenêtres,
le branchement au site (T023 côté site, T036) et le personnage : ne pas modifier `site/` ni
`musee/scripts/hall.py` sans en parler.

## Reprise sans les agents de Clément

Si un lot « en cours » n'avance plus (limite d'usage), il est libre après accord avec Clément :
- salle : relire son script, la régénérer, puis la faire vérifier (`musee/GRILLE.md`) ;
- site : `cd site; npm test; npm run build`, puis parcourir `#/3d/hall` et les 6 salles ;
- carte et hall : respecter `site/src/salles/disposition.js`.

Les lots T006, T017, T018, T019 et T037 sont libres et indépendants.

## Phase 6 : US4 Hubert et détective (CESI, BGH)

- [x] T014 [US4] Mascotte dans `site/src/mascotte/`
- [x] T015 [US4] Enquête dans `site/src/enquete/`
- [ ] T016 [US4] Relire les critères officiels des deux défis (`musee/DEFIS.md`)

## Phases 7 à 9 : défis restants

- [ ] T017 [P] [US5] Cyber Escape dans `site/src/defis/cyber/`
- [ ] T018 [P] [US6] Casino et IA dans `site/src/defis/casino/` : jeux jouables de la salle Le Casino du Futur, jetons fictifs, vraies chances de gain affichées (`musee/PLAN-6-SALLES.md`)
- [ ] T029 [US4] Hubert : mignon, reste près du personnage, parle et réagit aux œuvres, fenêtre de discussion en bas de l'écran
- [ ] T019 [P] [US7] Pair-à-pair dans `site/src/defis/p2p/`, serveur minimal justifié dans le README

## Phase finale : rendu (équipe)

- [ ] T020 Choisir le sujet et les 5 défis sur la page d'équipe `musee/DEFIS.md`
- [ ] T021 Choisir l'hébergement pérenne et déployer `site/dist/`
- [ ] T022 Parcours complet et vérification finale de `site/`
