# Skills, commandes et mods Claude Code du projet

Aucun de ces outils n'est nécessaire pour lancer le site (`cd site; npm install; npm run dev`).

## Fournis par le dépôt

Disponibles après `git pull` et redémarrage de Claude Code dans le projet.

| Commande | Usage |
|---|---|
| `/speckit-constitution` | modifier les règles du projet |
| `/speckit-specify` | créer ou modifier une spécification |
| `/speckit-clarify` | faire préciser les zones floues d'une spécification |
| `/speckit-plan` | produire le plan technique |
| `/speckit-tasks` | produire la liste des tâches |
| `/speckit-analyze` | vérifier la cohérence entre spec, plan et tâches |
| `/speckit-checklist` | produire une liste de contrôle |
| `/speckit-implement` | exécuter les tâches |
| `/speckit-converge` | ajouter aux tâches ce qui reste à construire |

La fonctionnalité active est `specs/001-musee-virtuel/`. `/speckit-tasks` et `/speckit-specify`
réécrivent des documents : relire le diff avant de commiter.

## À installer soi-même (facultatif)

Installés sur la machine qui a construit les salles. Ils s'installent dans le dossier personnel
`~/.claude/skills/`. Lire le contenu d'un skill tiers avant de l'installer : il peut exécuter du code.

| Skill | Sert à | Origine |
|---|---|---|
| `blender-core`, `blender-pbr-materials`, `blender-lighting-lookdev`, `blender-rendering`, `blender-asset-qa` | scripts Blender, matériaux, lumière, rendu, contrôle des maillages | `github.com/EL4CTEO/blender-skills` |
| `archviz`, `set-dressing` | architecture intérieure, mise en scène | `github.com/arjun988/blender-skills` |
| `blender-film`, `blender-car-film`, `blender-forest` | plans cinématiques, pont vers un Blender ouvert | `github.com/mromidev/claude-blender-skills` |
| `graphify` | plan du code (`graphify query`, `graphify update .`) | paquet Python `graphifyy` |

Utile seulement pour modifier ou revérifier les salles : **Blender 5.3**, `blender-asset-qa` pour le
contrôle qualité.

Attention : le pont de `blender-film` (`tools/bridge.py`) exécute **sans authentification** tout code
Python reçu sur `127.0.0.1:9876`. Ne le lancer qu'en connaissance de cause et le fermer après usage.

## Réglages personnels, non partagés

Ils ne sont pas dans le dépôt : ne pas supposer qu'un collègue les a.

| Outil | Rôle |
|---|---|
| `/boucle <sujet>` | boucle construction puis vérification indépendante (`max=`, `seuil=`) |
| `/musee-boucle` | ancienne version, limitée au musée |
| agents `tache-simple`, `tache-standard`, `tache-complexe` | répartition des tâches entre Haiku, Sonnet et Opus |
| mod `barre-usage` (0.5.0) | barre sous la saisie : session, coût, limite de 5 h, semaine ; par agent : modèle, tokens, durée, dernière action, alerte de silence |

Sans `/boucle`, la méthode reste applicable à la main : un agent construit, un autre agent qui n'a pas vu
ses explications juge selon `musee/GRILLE.md` (8/10 partout, aucun défaut bloquant, 3 itérations).
Le travail Blender était confié au modèle Opus.
