# Constitution du projet NDI2026, musée virtuel

## Core Principles

### I. Accessibilité d'abord
Chaque contenu de la visite 3D MUST être atteignable sans 3D, au clavier, avec un texte alternatif
fidèle à ce qui est affiché. `prefers-reduced-motion` MUST être respecté. Raison : le sujet demande un
musée ouvert et accessible à tous.

### II. La fiction est signalée
Chaque œuvre imaginée MUST porter la mention « Découverte imaginée ». Une œuvre réelle (2006-2026) MUST
porter la mention « Fait réel » et sa source, vérifiée. Les marques réelles sont évitées.

### III. Le contrat des salles est stable
Les noms de fichiers et de nœuds (`oeuvre_*`, `cartel_*`, `col_*`, `sol_*`, `depart_visiteur`), le gabarit
`nef-15x20`, la disposition `nef-6` et le format JSON décrits dans `CLAUDE.md` MUST NOT changer sans
accord entre l'auteur des salles et l'équipe web. Un fichier absent ou incompatible MUST laisser le site
fonctionner avec une salle ou une nef de secours. Chaque salle MUST avoir une architecture propre.

### IV. Tout est régénérable
`.blend`, `.glb`, `.json`, rendus et images du site MUST être produits par des scripts, jamais retouchés
à la main.

### V. Qualité vérifiée
`npm test` et `npm run build` MUST réussir avant un commit. Une salle Blender SHOULD être jugée par un
vérificateur indépendant selon `musee/GRILLE.md` (8/10 sur chaque critère, aucun défaut bloquant,
3 itérations au maximum) ; une salle publiée sous le seuil MUST l'indiquer, sans défaut bloquant. Le
code du site SHOULD passer une revue (`/code-review`) avant le dépôt. Ce qui n'a pas été vérifié MUST
être dit.

### VI. Simple et livrable
Entre deux solutions, la plus simple qui tient l'échéance du 4 décembre 2026 à 8 h 01 l'emporte.

## Contraintes techniques

- Site statique : Vite et Three.js, rendu WebGPU avec repli WebGL 2 ; pas de dépendance lourde ni de
  service d'IA sans accord. Un serveur minimal n'est admis que s'il est justifié dans le README (défi
  pair-à-pair).
- Salles et nef : Blender 5.3 ; au plus 6 lumières temps réel par salle (2 avec ombres), `.glb` sous
  15 Mo, textures 2048 px au plus.
- Assets : CC0 de préférence, crédités ; une autre licence libre (MIT par exemple) n'est admise que si
  elle permet la redistribution dans le dépôt et que son texte accompagne les fichiers.
- Aucune donnée personnelle collectée, aucun jeu d'argent réel.
- Textes en français, sans le caractère tiret cadratin (U+2014).

## Méthode de travail

- Les tâches sont suivies dans `specs/001-musee-virtuel/tasks.md` ; une personne par salle ou module.
- Le kit `musee/kit/` n'est modifié qu'avec l'accord de l'équipe : un besoin propre à une salle va dans
  son script.
- Les commits ne contiennent que leur message, sans ligne de co-auteur ; pas de `push --force`.
- La mise en ligne et le dépôt du rendu demandent l'accord de l'équipe.

## Governance

Cette constitution prime sur les habitudes de chacun. Un amendement est proposé à l'équipe, appliqué
dans un commit dédié, avec une version sémantique mise à jour. Chaque relecture vérifie les principes
I à V.

**Version**: 2.0.0 | **Ratified**: 2026-12-03 | **Last Amended**: 2026-12-04
