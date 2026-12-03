# Tasks: Musée virtuel

État au 2026-12-03 à 21 h 30. Inscrire son nom devant une tâche avant de la commencer.

## Phase 1 : socle (fait)

- [x] T001 Site Vite + Three.js, chrono, visite accessible dans `site/`
- [x] T002 Contrat des salles et copie dans `site/scripts/copier-salles.mjs`
- [x] T003 Salles provisoires pour les salles sans GLB dans `site/src/trois/salle-remplacement.js`

## Phase 3 : US1 visite 3D continue

- [ ] T004 [US1] (agent de Clément, en cours) Hall central et marche continue dans `site/src/trois/` : en place, 38 tests et build réussis à 21 h 27, rapport final attendu

## Phase 4 : US2 visite accessible

- [x] T005 [US2] Visite guidée au défilement dans `site/src/ui/guidee.js`
- [ ] T006 [US2] Tester lecteur d'écran, contrastes, mobile, Firefox, Safari sur `site/`

## Phase 5 : US3 salles Blender

- [x] T007 [US3] Les Hasards Heureux, validée, dans `musee/scripts/salle_hasards.py`
- [x] T008 [P] [US3] La Salle Forte dans `musee/scripts/salle_forte.py` : livrée (itération 1)
- [x] T009 [P] [US3] Les Savants Fous dans `musee/scripts/salle_savants.py` : livrée (itération 1)
- [ ] T010 [US3] (agent de Clément, en cours) Vérifier les Savants Fous puis La Salle Forte selon `musee/GRILLE.md`
- [ ] T011 [P] [US3] Le Concours Lépine dans `musee/scripts/salle_lepine.py`
- [ ] T012 [P] [US3] Les Collectifs dans `musee/scripts/salle_collectifs.py`
- [ ] T013 [US3] (agent de Clément) Hall à dôme de verre style grande gare et carte complète dans `musee/scripts/hall.py`, `carte.py`, `musee/carte/musee.blend` ; détails réalistes dans une seconde passe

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
- [ ] T018 [P] [US6] Casino et IA dans `site/src/defis/casino/`
- [ ] T019 [P] [US7] Pair-à-pair dans `site/src/defis/p2p/`, serveur minimal justifié dans le README

## Phase finale : rendu (équipe)

- [ ] T020 Choisir le sujet et les 5 défis sur la page d'équipe `musee/DEFIS.md`
- [ ] T021 Choisir l'hébergement pérenne et déployer `site/dist/`
- [ ] T022 Parcours complet et vérification finale de `site/`
