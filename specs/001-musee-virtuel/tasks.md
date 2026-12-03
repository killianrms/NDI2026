# Tasks: Musée virtuel

État au 2026-12-03 à 21 h 50. Inscrire son nom devant une tâche avant de la commencer.

## Phase 1 : socle (fait)

- [x] T001 Site Vite + Three.js, chrono, visite accessible dans `site/`
- [x] T002 Contrat des salles et copie dans `site/scripts/copier-salles.mjs`
- [x] T003 Salles provisoires pour les salles sans GLB dans `site/src/trois/salle-remplacement.js`

## Phase 3 : US1 visite 3D continue

- [x] T004 [US1] Musée continu sans porte dans `site/src/trois/`, positions dans `site/src/salles/disposition.js`

## Phase 4 : US2 visite accessible

- [x] T005 [US2] Visite guidée au défilement dans `site/src/ui/guidee.js`
- [ ] T006 [US2] Tester lecteur d'écran, contrastes, mobile, Firefox, Safari sur `site/`

## Phase 5 : US3 salles Blender

- [x] T007 [US3] Les Hasards Heureux, validée, dans `musee/scripts/salle_hasards.py`
- [x] T008 [P] [US3] La Salle Forte dans `musee/scripts/salle_forte.py` : livrée (itération 1)
- [x] T009 [P] [US3] Les Savants Fous dans `musee/scripts/salle_savants.py` : livrée (itération 1)
- [x] T010 [US3] Vérification it. 1 faite : Savants Fous et Salle Forte refusées sans défaut bloquant (`musee/ETAT-5-SALLES.md`) ; suite en T025
- [ ] T011 [P] [US3] Le Concours Lépine dans `musee/scripts/salle_lepine.py`
- [ ] T012 [P] [US3] Les Collectifs dans `musee/scripts/salle_collectifs.py`
- [x] T013 [US3] Carte it. 1 : `musee/scripts/hall.py`, `carte.py`, `musee/carte/musee.blend`, rendus `musee/rendus/carte/it1/` (5 côtés, salles encore derrière des portes)

## Phase 5 bis : 6 salles, musée 2006-2046 (décision de Julian, 22 h, `musee/PLAN-6-SALLES.md`)

Julian et Claude reprennent toutes les salles Blender (T010 à T012 compris), rendues sur le serveur GPU de
Julian. L'équipe des défis garde les jeux, Hubert, le P2P et le cyber.

- [ ] T023 (Julian + Claude) Contrat à 6 salles : identifiant `casino_futur`, hall hexagonal dans
  `site/src/salles/disposition.js`, mention « Fait réel » et champ `source` ; site et salles dans le même commit
- [ ] T024 (Julian + Claude) Œuvres réelles 2006-2026 ajoutées dans chaque salle, dates vérifiées sur leur source
- [ ] T025 (Julian + Claude) Les Savants Fous it. 2 et La Salle Forte it. 2 : corrections du vérificateur et œuvres réelles
- [ ] T026 (Julian + Claude) Les Hasards Heureux reconstruite avec ses 2 œuvres réelles
- [ ] T027 (Julian + Claude) Le Concours Lépine (T011) puis Les Collectifs (T012)
- [ ] T028 (Julian + Claude) Le Casino du Futur dans `musee/scripts/salle_casino.py` (décor et objets ; les jeux jouables vont dans T018)

## Après la carte it. 1 (libre, à coordonner avec T023)

- [ ] T030 Salles réellement ouvertes sur la place : tourner les salles de 180° dans `disposition.js`, large arche (environ 6 x 4 m) à la place de `Mur_entree` et du sas, hall et collisions adaptés
- [ ] T031 Publier et essayer `musee/web/hall.glb` dans le site (produit sur la machine de Clément, non publié)
- [ ] T032 Passe de détails réalistes du hall (pierre, oculus, charpente)

## Lots pris par Clément à 22 h (ne pas y toucher sans en parler)

- [x] T033 (Clément) Moteur 3D : marche, course, saut, sols en hauteur (`sol_*`), personnage CC0, WebGPU avec repli WebGL 2, rendu cinéma (`site/src/trois/`)
- [x] T034 (Clément) Nef centrale à 6 accès : `musee/scripts/hall.py`, `carte.py`, rendus `musee/rendus/carte/it2/`, cotes dans `musee/carte/DISPOSITION-NEF.md`. Reste T036
- [x] T035 (Clément) Visite cinématique à caméra pilotée par le défilement et refonte de l'interface (`site/src/ui/`, `site/src/visite-guidee/`)
- [ ] T036 (Clément, avec Julian pour les salles) Brancher la nef dans le site : `disposition.js` à 6 entrées, escalier `sol_*`, salles raccordées aux ouvertures de 4 m

## IMPORTANT pour Julian (22 h 50) : nouveau gabarit des salles

Lire `musee/carte/GABARIT-SALLES.md` avant de construire : salles de 15 x 20 x 6 m, entrée centrale de 4 m
sans sas, fenêtres au fond, champ JSON `"gabarit": "nef-15x20"`, chaque salle unique et aussi détaillée que
possible. Les salles Blender (T024 à T028) restent à Julian. Clément fait la nef, le dôme, les fenêtres,
le branchement au site (T023 côté site, T036) et le personnage : ne pas modifier `site/` ni
`musee/scripts/hall.py` sans en parler.

## Reprise sans les agents de Clément

Si un lot « en cours » n'avance plus (limite d'usage), il est libre après accord avec Clément :
- salle : relire son script, la régénérer, puis la faire vérifier (`musee/GRILLE.md`) ;
- site : `cd site; npm test; npm run build`, puis parcourir `#/3d/hall` et les 5 salles ;
- carte et hall : respecter `site/src/salles/disposition.js`.

Les lots T011, T012, T017, T018, T019 et T006 sont libres et indépendants.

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
