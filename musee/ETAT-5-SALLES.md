# Boucle des 5 salles (max 3 itérations, seuil 8/10, GRILLE.md)

Accord de Clément (2026-12-03) : salles construites 2 par 2 avec Opus, un vérificateur par salle, puis carte Blender complète.

| Lot | Salle | Statut |
|---|---|---|
| Pilote | Les Hasards Heureux | it. 1 REFUSEE (8, 8, 8, 7, 7) ; it. 2 REFUSEE (8, 7, 8, 7, 8) ; it. 3 **VALIDEE** (8, 8, 8, 8, 9 ; 0 bloquant) |
| 1 | La Salle Forte | it. 1 REFUSEE (8, 7, 8, 7, 9 ; 0 bloquant) : eclats de verre, objet vole masque, texture de Mars |
| 1 | Les Savants Fous | it. 1 REFUSEE (8, 7, 8, 7, 8 ; 0 bloquant) : buste, livres, cadrages |
| 2 | Le Concours Lépine du Futur | ATTEND le lot 1 |
| 2 | Les Collectifs | ATTEND le lot 1 |
| Fin | Carte `musee/carte/musee.blend` (salles liées autour d'un hall) | ATTEND les 5 salles |

Règles : kit commun figé après le pilote ; sol à 0 et portes identiques ; rendus GPU un par un avec le fichier de verrou `musee/.rendu.lock` ; un `.glb` par salle pour le site.
