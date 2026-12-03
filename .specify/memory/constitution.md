# Constitution du projet NDI2026, musée virtuel

## Core Principles

### I. Accessibilité d'abord
Chaque contenu de la visite 3D MUST être atteignable sans 3D, au clavier, avec un texte alternatif
fidèle à ce qui est affiché. `prefers-reduced-motion` MUST être respecté. Raison : le sujet demande un
musée ouvert et accessible à tous.

### II. La fiction est signalée
Chaque découverte imaginée MUST porter la mention « Découverte imaginée ». Un fait présenté comme réel
MUST être vérifié. Les marques réelles sont évitées.

### III. Le contrat des salles est stable
Les noms de fichiers, de nœuds (`oeuvre_*`, `col_*`, `depart_visiteur`), le gabarit 12 x 12 m et le
format JSON décrits dans `CLAUDE.md` MUST NOT changer sans modifier le site et les salles dans le même
commit. Un fichier de salle absent MUST laisser le site fonctionner avec une salle provisoire.

### IV. Tout est régénérable
`.blend`, `.glb`, `.json`, rendus et images du site MUST être produits par des scripts, jamais retouchés
à la main.

### V. Qualité vérifiée
`npm test` et `npm run build` MUST réussir avant un commit. Une salle Blender MUST être jugée par un
vérificateur indépendant selon `musee/GRILLE.md` : 8/10 sur chaque critère, aucun défaut bloquant,
3 itérations au maximum.

### VI. Simple et livrable
Entre deux solutions, la plus simple qui tient l'échéance du 4 décembre 2026 à 8 h 01 l'emporte.

## Contraintes techniques

- Site statique : Vite et Three.js ; pas de dépendance lourde ni de service d'IA sans accord. Un serveur
  minimal n'est admis que s'il est justifié dans le README (défi pair-à-pair).
- Salles : Blender 5.3 ; au plus 6 lumières temps réel (2 avec ombres), `.glb` sous 12 Mo, textures
  2048 px au plus ; assets CC0 crédités dans `musee/CREDITS.md`.
- Aucune donnée personnelle collectée, aucun jeu d'argent réel.
- Textes en français, sans le caractère tiret cadratin (U+2014).

## Méthode de travail

- Les tâches sont suivies dans `specs/001-musee-virtuel/tasks.md` ; une personne par salle ou module.
- Le kit `musee/kit/` est figé : un besoin propre à une salle va dans son script.
- La mise en ligne et le dépôt du rendu demandent l'accord de l'équipe.

## Governance

Cette constitution prime sur les habitudes de chacun. Un amendement est proposé à l'équipe, appliqué
dans un commit dédié, avec une version sémantique mise à jour. Chaque relecture vérifie les principes
I à V.

**Version**: 1.0.0 | **Ratified**: 2026-12-03 | **Last Amended**: 2026-12-03
