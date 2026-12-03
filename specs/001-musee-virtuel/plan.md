# Implementation Plan: Musée virtuel

**Date**: 2026-12-03 | **Spec**: [spec.md](spec.md)

## Technical Context

- **Langages** : JavaScript (ES modules), Python (scripts Blender)
- **Dépendances** : Three.js, Vite ; Blender 5.3
- **Tests** : `node --test` dans `site/tests/`
- **Cible** : site statique, ordinateur et mobile

## Constitution Check

Voir `.specify/memory/constitution.md`. Points sensibles : contrat des salles (III) et équivalence
accessible (I) pour chaque nouveau défi.

## Project Structure

```text
musee/scripts/  -> musee/salles/*.blend, musee/web/*.glb|json, musee/rendus/
site/scripts/copier-salles.mjs      musee/web -> site/public/salles
site/scripts/preparer-images.mjs    musee/rendus -> site/public/visite
site/src/{main.js, salles, trois, ui, visite-guidee, enquete, mascotte, chrono}
```

Détail du contrat et des commandes : `CLAUDE.md` et `site/README.md`.
Plan du code : `graphify-out/GRAPH_REPORT.md`.
