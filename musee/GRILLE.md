# Grille de validation d'une salle

Le vérificateur ne construit rien. Il regarde les rendus sans lire les explications des agents constructeurs.

Rendus jugés par salle : 2 caméras fixes (vue d'ensemble, pièce maîtresse), 1920x1080, Cycles.

## Notes sur 10

| Critère | 8/10 signifie |
|---|---|
| Architecture | Échelle crédible, verticales droites, arêtes adoucies, aucun vide dans les murs |
| Matériaux | Textures PBR à la bonne échelle, rugosité variée, aucun aplat plastique |
| Lumière | Source lisible, ombres de contact, ni zones brûlées ni zones bouchées |
| Pièce maîtresse | Reconnaissable sans lire le cartel, finition au niveau du décor |
| Composition | Point focal clair, circulation dégagée, thème et année compris en 3 secondes |

## Défauts bloquants

Objet flottant, intersection visible, texture manquante (rose), bruit ou lucioles visibles, texte illisible,
salle imaginée sans mention de fiction, passage trop étroit pour un fauteuil roulant.

## Verdict

- Validée : toutes les notes à 8 ou plus et aucun défaut bloquant.
- Sinon : liste des 3 corrections les plus utiles, renvoyée aux constructeurs.
- 6 itérations au maximum par salle ; ensuite la salle est déclarée non validée avec ses défauts restants.

Format écrit dans la conversation :
`SALLE 2014 | itération 2 | archi 8 | mat 7 | lumière 8 | pièce 9 | compo 8 | bloquants : 0 | REFUSÉE`
