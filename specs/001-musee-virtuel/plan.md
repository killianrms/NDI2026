# Implementation Plan: Musée virtuel

**Date**: 2026-12-03 | **Amended**: 2026-12-04 | **Spec**: [spec.md](spec.md)

## Technical Context

- **Langages** : JavaScript (ES modules), Python (scripts Blender)
- **Dépendances** : Three.js (WebGPU avec repli WebGL 2), Vite ; Blender 5.3
- **Tests** : `node --test` dans `site/tests/`
- **Cible** : site statique, ordinateur et mobile

## Constitution Check

Voir `.specify/memory/constitution.md` (2.0.0). Points sensibles : contrat des salles (III), équivalence
accessible (I) pour chaque nouveau défi, poids des fichiers 3D (chargement progressif).

## Project Structure

```text
musee/scripts/  -> musee/salles/*.blend, musee/web/*.glb|json, musee/rendus/
musee/carte/    -> nef : DISPOSITION-NEF.md, GABARIT-SALLES.md, musee.blend
site/scripts/copier-salles.mjs      musee/web -> site/public/salles
site/scripts/preparer-images.mjs    musee/rendus -> site/public/visite
site/src/salles/        registre des œuvres, disposition (positions)
site/src/trois/         moteur : monde, déplacement, collisions, sols, personnage, rendu
site/src/cinematique/   visite guidée à caméra
site/src/{ui, mascotte, enquete, chrono}
site/public/modeles/    personnages (licence jointe)
```

Détail du contrat et des commandes : `CLAUDE.md` et `site/README.md`.
Plan du code : `graphify-out/GRAPH_REPORT.md`.
