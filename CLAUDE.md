# NDI2026 : musée des réussites de l'Humanité

Nuit de l'Info, rendu le **4 décembre 2026 à 8 h 01**. Musée virtuel 2006-2046 en 6 salles (`musee/PLAN-6-SALLES.md`).
Réponds en français. N'utilise jamais le caractère tiret cadratin (U+2014).

## À lire avant de modifier

1. `.specify/memory/constitution.md` : règles non négociables.
2. `specs/001-musee-virtuel/tasks.md` : qui fait quoi, ce qui reste.
3. `graphify-out/GRAPH_REPORT.md` : plan du code (`graphify query "..."` pour interroger, `graphify update .` après modification, sans coût).
4. `site/README.md` : détail du site et du format des salles.
5. `docs/OUTILS-CLAUDE.md` : skills, commandes et mods utilisés.

## Carte du dépôt

| Dossier | Contenu | Qui écrit |
|---|---|---|
| `musee/scripts/` | scripts Blender qui génèrent les salles | auteur de la salle |
| `musee/kit/` | kit commun Blender, **figé** | personne sans accord d'équipe |
| `musee/salles/`, `musee/web/`, `musee/rendus/` | fichiers **générés** | uniquement les scripts |
| `site/src/`, `site/tests/` | site Vite + Three.js | équipe web |
| `site/public/salles/` | copie générée par `npm run salles` | jamais à la main |
| `site/public/visite/` | images générées par `npm run images` | jamais à la main |

## Contrat entre les salles Blender et le site (ne pas casser)

Fichiers : `musee/web/<id>.glb` et `<id>.json`, avec `<id>` parmi `hasards_heureux`, `salle_forte`,
`savants_fous`, `concours_lepine`, `collectifs`, `casino_futur` (`casino-futur` côté site).

Gabarit `nef-15x20` (détail : `musee/carte/GABARIT-SALLES.md`, valeurs dans `site/src/salles/disposition.js`) :
- salle de 15 x 20 m (x de -7,5 à 7,5, z de -10 à 10), sol à 0, hauteur libre 6 m ; entrée unique centrée
  dans le mur +Z (4 x 3,4 m, sans porte ni sas) ; fenêtres dans le mur du fond (-Z) avec vue extérieure ;
- le JSON déclare `"gabarit": "nef-15x20"`. **Sans ce champ, le GLB n'est pas affiché** : le site montre une
  salle provisoire au gabarit (architecture propre à chaque salle) et y reprend les groupes `oeuvre_*` et
  `cartel_*` de l'ancien GLB 12 x 12 m (les anciens GLB restent donc utiles, ne pas les supprimer) ;
- `depart_visiteur` en (0 ; 0 ; 8), regard vers -Z ;
- `oeuvre_*` : groupe cliquable, **même nom** que l'`id` de l'œuvre dans le JSON et dans `site/src/salles/registre.js` ;
- `col_*` : une boîte de collision par obstacle ; passages d'au moins 1,5 m ;
- `sol_*` : surfaces praticables (marches de 0,35 m au plus) ;
- aucune lumière, textures de 2048 px au plus, fichier sous 15 Mo.

Dans le JSON : `gabarit`, `oeuvres[]` (`id`, `annee`, `titre`, `cartel`, `texte_alternatif`, et pour une œuvre
réelle `reel: true` et `source`), 6 lumières au plus (2 avec ombres), `depart`. Le texte alternatif décrit
exactement ce qui est affiché. Mentions : « Fait réel » avec sa source, sinon « Découverte imaginée »
(`mentionDe` dans `site/src/salles/registre.js`) ; aucun fait réel au-delà du plan 6 salles.

Règles :
- Ne renomme jamais un nœud, un identifiant ou un fichier sans modifier les deux côtés dans le même commit.
- Ne retouche pas un `.glb` ou un `.blend` à la main : modifie le script, puis régénère.
- Une salle validée ne se reconstruit pas sans raison (`musee/ETAT-5-SALLES.md`).

## Musée continu et hall

Disposition `nef-6` : nef rectangulaire (x de -10 à 10, z de -27 à 27), trois entrées par mur long, salles
posées sur la face x = ±10,5 (`musee/carte/DISPOSITION-NEF.md`). Toutes les positions sont dans
`site/src/salles/disposition.js` (un seul endroit à modifier, à garder en accord avec le hall Blender).
`musee/web/hall.glb` n'est chargé que si `hall.json` déclare `"disposition": "nef-6"` et que ses `col_*`
laissent les six entrées libres ; sinon le site affiche une nef de secours. `col_*` en 3D, `sol_*` praticables
(escalier, terrasses), `Nef_ciel` hors ombres et brouillard, plan lointain des caméras à 260 m.

## Commandes

```sh
cd site
npm install
npm run dev      # copie les salles, prépare les images, démarre
npm test         # doit passer avant tout commit
npm run build    # doit réussir avant tout commit
```

Régénérer une salle (Blender 5.3, en arrière-plan) :

```sh
blender -b --factory-startup -P musee/scripts/salle_hasards.py
blender -b --factory-startup --python-exit-code 1 -P musee/scripts/verifier_glb.py -- musee/web/hasards_heureux.glb
```

`verifier_glb.py` ne connaît pour l'instant que les œuvres des Hasards Heureux.

## Travail à plusieurs

- Une personne (ou un agent) par salle ou par module : annonce-le dans `tasks.md`.
- `git pull` avant de commencer ; petits commits.
- Rendus GPU un par un par machine (`musee/.rendu.lock`).
- Aucune mise en ligne ni dépôt du rendu sans accord de l'équipe.

## Publier

`.\scripts\publier.ps1 "type: message"` vérifie (tests, construction), commite tout, récupère le travail des
autres puis pousse, après confirmation. `-Simulation` vérifie sans rien commiter.

Publication par Claude (accord donné le 2026-12-03 sur la machine de Clément) : quand un lot est terminé et
vérifié (`npm test` et `npm run build` réussis, salle jugée ou livrée sans défaut bloquant), Claude publie
**uniquement ses fichiers** avec `-Chemins` et `-Oui`, et un message qui dit ce qui change réellement,
défauts connus compris, sans ligne de co-auteur. Jamais de travail en cours, de `push --force` ni de mise en ligne du site.
