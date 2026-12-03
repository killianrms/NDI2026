# Feature Specification: Musée virtuel des réussites de l'Humanité (2006-2046)

**Created**: 2026-12-03 | **Amended**: 2026-12-04 | **Status**: En cours
**Sources**: `musee/PLAN-6-SALLES.md` (salles et œuvres), `musee/DEFIS.md` (défis)

## User Scenarios

- **US1 (P1)** : un visiteur marche, court et saute avec un personnage, de la nef centrale aux 6 salles,
  sans porte ni rechargement, et examine les œuvres (plan cinématique avec Hubert).
- **US2 (P1)** : visite cinématique à page fixe, la caméra glissant d'un point de vue à l'autre, utilisable
  au clavier et sans 3D (images fixes et texte).
- **US3 (P1)** : chaque salle a un décor Blender unique, la nef a un dôme et des fenêtres sur l'extérieur.
- **US4 (P2)** : Hubert aide selon la situation (défi CESI) ; le visiteur répare un registre faux (défi BGH).
- **US5 (P2)** : mission Cyber Escape dans La Salle Forte (défi Aman).
- **US6 (P2)** : jeux à jetons fictifs avec IA dans Le Casino du Futur, vraies chances affichées (défi CGI).
- **US7 (P2)** : collaboration pair-à-pair dans Les Collectifs (défi AXOPEN).

## Requirements

- **FR-001** : passage d'une salle à l'autre en marchant, escalier et terrasses praticables.
- **FR-002** : visite accessible équivalente en contenu ; mouvement réduit respecté.
- **FR-003** : mention « Découverte imaginée », ou « Fait réel » avec sa source.
- **FR-004** : compte à rebours jusqu'à 8 h 01, désactivable.
- **FR-005** : le site fonctionne même si des fichiers de salle manquent.
- **FR-006** : site déposé sur un hébergement pérenne (choix de l'équipe à faire).

## Success Criteria

- Les 6 salles sont visitables en 3D et en version accessible.
- `npm test` et `npm run build` réussissent.
- Les défis sélectionnés (5 au plus) sont démontrables.
