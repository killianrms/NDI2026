# Boucle des 5 salles (max 3 itérations, seuil 8/10, GRILLE.md)

Accord de Clément (2026-12-03) : salles construites 2 par 2 avec Opus, un vérificateur par salle, puis carte Blender complète.

| Lot | Salle | Statut |
|---|---|---|
| Pilote | Les Hasards Heureux | it. 1 REFUSEE (8, 8, 8, 7, 7) ; it. 2 REFUSEE (8, 7, 8, 7, 8) ; it. 3 **VALIDEE** (8, 8, 8, 8, 9 ; 0 bloquant) ; it. 4 (gabarit nef-15x20) REFUSEE (7, 6, 7, 6, 6 ; 3 bloquants : etiquettes sous les fenetres, sel enfonce dans la casserole, tasse flottante) ; it. 5 corrigee, A JUGER |
| 1 | La Salle Forte | it. 1 REFUSEE (8, 7, 8, 7, 9 ; 0 bloquant) : eclats de verre, objet vole masque, texture de Mars ; it. 2 REFUSEE (7, 7, 6, 7, 8 ; 3 bloquants : mention de fiction jamais lisible de pres, RGPD enfonce, BLOC 0 deborde) ; it. 3 REFUSEE (8, 8, 7, 8, 7 ; 0 bloquant) ; it. 4 **VALIDEE** (8, 8, 8, 8, 9 ; 0 bloquant) |
| 1 | Les Savants Fous | it. 1 REFUSEE (8, 7, 8, 7, 8 ; 0 bloquant) : buste, livres, cadrages ; it. 2 REFUSEE (8, 7, 7, 6, 7 ; 4 bloquants : cartels illisibles en gros plan, cable dans la fiole, ciseaux et goutte flottants, bulle contre le buste) ; it. 3 REFUSEE (8, 8, 8, 7, 7 ; 2 bloquants : cartels coupes) ; it. 4 REFUSEE (8, 7, 8, 7, 7 ; 1 bloquant : tiges de l'ARN) ; it. 5 PUBLIEE SOUS LE SEUIL (8, 7, 8, 7, 8 ; 0 bloquant) : buste et cerveau sommaires, aplats plastiques |
| 2 | Le Concours Lépine du Futur | it. 1 REFUSEE (7, 6, 6, 5, 7 ; 3 bloquants : texte du podium, crosse flottante, sable hors vitrine) ; it. 2 corrigee, A JUGER |
| 2 | Les Collectifs | it. 1 REFUSEE (7, 5, 6, 5, 7 ; 3 bloquants : continents, panneaux dans les toits, arbres imbriques) ; it. 2 corrigee, A JUGER |
| 2 | Le Casino du Futur | it. 1 REFUSEE (6, 5, 6, 5, 5 ; 5 bloquants : ecrans et textes flottants, cartes flottantes, texte double) ; it. 2 corrigee, A JUGER ; jeux jouables : T018 |
| Fin | Carte `musee/carte/musee.blend` (salles liées autour d'un hall) | ATTEND les 5 salles |

Depuis le 2026-12-03 à 23 h : gabarit `nef-15x20` (`musee/carte/GABARIT-SALLES.md`), outils communs dans
`musee/scripts/commun.py` (entrée de 4 m, fenêtres et fond peint, vitrines et cartels « FAIT RÉEL ») et
`musee/scripts/salle_type.py` (constructeur des nouvelles salles). Musée 2006-2046 : chaque salle a des œuvres
réelles avec leur source (`musee/PLAN-6-SALLES.md`). Blender tourne sur le serveur GPU de Julian
(`blender-distant.sh`, non versionné).

Règles : kit commun figé après le pilote ; sol à 0 et portes identiques ; rendus GPU un par un avec le fichier de verrou `musee/.rendu.lock` ; un `.glb` par salle pour le site.

## Salles thématiques (T043, nuit du 4 décembre)

| Salle | Volume | Verdict |
|---|---|---|
| La Salle Forte | chambre forte creusée dans la roche | it. 6 **VALIDEE** (8, 8, 8, 8, 8 ; 0 bloquant) |
| Les Savants Fous | voûte en berceau et arcades | it. 7 PUBLIEE SOUS LE SEUIL (7, 7, 7, 6, 7 ; 0 bloquant) : buste et cerveau sommaires, voûte un peu sombre |
| Les Hasards Heureux | coupole à oculus, paillasse de cuisine-laboratoire | it. 6 PUBLIEE SOUS LE SEUIL (8, 7, 8, 7, 7 ; 0 bloquant) : salle peu meublée, sac des chenilles sommaire |
| Le Concours Lépine du Futur | chapiteau rayé sur mât central | it. 4 PUBLIEE SOUS LE SEUIL (7, 7, 7, 6, 8 ; 0 bloquant) : chaussettes et booster sommaires |
| Les Collectifs | serre à verrière | it. 4 PUBLIEE SOUS LE SEUIL (7, 6, 7, 6, 7 ; 0 bloquant) : globe et arbres en jouet, verrière peu voûtée |
| Le Casino du Futur | octogone sous coupole, rideaux de velours | it. 5 PUBLIEE SOUS LE SEUIL (7, 6, 7, 6, 7 ; 0 bloquant) : rideaux plats, carte quantique peu lisible |
