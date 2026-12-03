# Gabarit agrandi des salles (`nef-15x20`)

Remplace le gabarit 12 x 12 m à porte latérale. Repère glTF (Y vers le haut), origine au centre de la
salle, au sol.

- Intérieur : largeur 15 m (x de -7,5 à 7,5), profondeur 20 m (z de -10 à 10), hauteur libre 6 m
  (plus haut possible par une verrière). Murs de 0,3 m au plus vers les côtés (salles voisines proches).
- Entrée : une seule, centrée dans le mur +Z, large de 4 m, haute de 3,4 m, sans porte ni sas.
- Fenêtres : dans le mur du fond (-Z), qui donne sur l'extérieur. Les murs latéraux sont aveugles
  (mitoyens). La vue extérieure appartient à la salle (décor lointain ou fond peint), sans lumière dans le GLB.
- `depart_visiteur` : (0 ; 0 ; 8), regard vers -Z.
- Mêmes conventions qu'avant : `oeuvre_*`, `col_*`, `sol_*`, passages d'au moins 1,5 m.
- JSON : champ racine `"gabarit": "nef-15x20"`. Le site ignore un GLB de salle sans ce champ et affiche
  une salle provisoire au nouveau gabarit.
- Budgets : `.glb` sous 15 Mo, textures 2048 px au plus, 6 lumières temps réel au plus (2 avec ombres).
- Chaque salle a une architecture propre (plan, plafond, sol, matières, fenêtres, couleur).

Hall : `hall.json` déclare `"disposition": "nef-6"`. Positions des 6 entrées dans
`DISPOSITION-NEF.md` ; l'entrée de chaque salle est posée sur le seuil côté salle (x = -10,5 ou +10,5),
la salle s'étendant vers l'extérieur de la nef.
