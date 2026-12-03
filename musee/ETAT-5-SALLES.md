# Boucle des 5 salles (max 3 itérations, seuil 8/10, GRILLE.md)

Accord de Clément (2026-12-03) : salles construites 2 par 2 avec Opus, un vérificateur par salle, puis carte Blender complète.

| Lot | Salle | Statut |
|---|---|---|
| Pilote | Les Hasards Heureux | it. 1 REFUSEE (8, 8, 8, 7, 7) ; it. 2 REFUSEE (8, 7, 8, 7, 8) ; it. 3 **VALIDEE** (8, 8, 8, 8, 9 ; 0 bloquant) ; it. 4 (Julian, gabarit nef-15x20, 2 oeuvres reelles, fenetres) A JUGER |
| 1 | La Salle Forte | it. 1 REFUSEE (8, 7, 8, 7, 9 ; 0 bloquant) : eclats de verre, objet vole masque, texture de Mars ; it. 2 (Julian, gabarit nef-15x20, 2 oeuvres reelles, fenetres, portique) A JUGER |
| 1 | Les Savants Fous | it. 1 REFUSEE (8, 7, 8, 7, 8 ; 0 bloquant) : buste, livres, cadrages ; it. 2 (Julian, gabarit nef-15x20, 3 oeuvres reelles, fenetres, pendule, tableau periodique) A JUGER |
| 2 | Le Concours Lépine du Futur | it. 1 (Julian, `salle_lepine.py`, 3 oeuvres reelles, 4 imaginees) A JUGER |
| 2 | Les Collectifs | it. 1 (Julian, `salle_collectifs.py`, 3 oeuvres reelles, 3 imaginees) A JUGER |
| 2 | Le Casino du Futur | it. 1 (Julian, `salle_casino.py`, 3 oeuvres reelles, 5 jeux imagines) A JUGER ; jeux jouables : T018 |
| Fin | Carte `musee/carte/musee.blend` (salles liées autour d'un hall) | ATTEND les 5 salles |

Depuis le 2026-12-03 à 23 h : gabarit `nef-15x20` (`musee/carte/GABARIT-SALLES.md`), outils communs dans
`musee/scripts/commun.py` (entrée de 4 m, fenêtres et fond peint, vitrines et cartels « FAIT RÉEL ») et
`musee/scripts/salle_type.py` (constructeur des nouvelles salles). Musée 2006-2046 : chaque salle a des œuvres
réelles avec leur source (`musee/PLAN-6-SALLES.md`). Blender tourne sur le serveur GPU de Julian
(`blender-distant.sh`, non versionné).

Règles : kit commun figé après le pilote ; sol à 0 et portes identiques ; rendus GPU un par un avec le fichier de verrou `musee/.rendu.lock` ; un `.glb` par salle pour le site.
