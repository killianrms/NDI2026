# Feature Specification: Musée virtuel des réussites de l'Humanité (2026-2046)

**Created**: 2026-12-03 | **Status**: En cours
**Sources**: `musee/PLAN-5-SALLES.md` (salles et œuvres), `musee/DEFIS.md` (défis)

## User Scenarios

- **US1 (P1)** : un visiteur se promène à pied, en continu, entre les 5 salles et examine les œuvres.
- **US2 (P1)** : un visiteur fait la même visite sans 3D, au défilement et au clavier, avec des plans cinématiques.
- **US3 (P1)** : chaque salle a son décor Blender validé.
- **US4 (P2)** : Hubert aide selon la situation (défi CESI) ; le visiteur répare un registre faux (défi BGH).
- **US5 (P2)** : mission Cyber Escape dans La Salle Forte (défi Aman).
- **US6 (P2)** : mécanique inspirée du casino avec IA au Concours Lépine, sans argent réel (défi CGI).
- **US7 (P2)** : collaboration pair-à-pair dans Les Collectifs (défi AXOPEN).

## Requirements

- **FR-001** : passage d'une salle à l'autre en marchant, sans porte à actionner ni rechargement.
- **FR-002** : visite accessible équivalente en contenu.
- **FR-003** : mention « Découverte imaginée » sur chaque œuvre.
- **FR-004** : compte à rebours jusqu'à 8 h 01, désactivable.
- **FR-005** : le site fonctionne même si des salles Blender manquent.
- **FR-006** : site déposé sur un hébergement pérenne (choix de l'équipe à faire).

## Success Criteria

- Les 5 salles sont visitables en 3D et en version accessible.
- `npm test` et `npm run build` réussissent.
- Les défis sélectionnés (5 au plus) sont démontrables.
