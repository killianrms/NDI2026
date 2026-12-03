# Graph Report - NDI2026  (2026-12-03)

## Corpus Check
- 61 files · ~62,955 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 4, .css 1)

## Summary
- 664 nodes · 1497 edges · 20 communities (18 shown, 2 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 66 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `3aa5560f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.js
- salle_savants.py
- monde.js
- web.py
- kit.py
- salle_2014.py
- preparer-images.mjs
- creerHubert
- salle_hasards.py
- registre.js
- lancerVisite
- affichage.js
- package.json
- os
- salle_forte.py
- texture_photo
- math
- random
- etape_tableau
- etape_lumieres

## God Nodes (most connected - your core abstractions)
1. `el()` - 33 edges
2. `creerMonde()` - 24 edges
3. `pageGuidee()` - 22 edges
4. `lancerVisite()` - 21 edges
5. `afficher()` - 17 edges
6. `pageEnquete()` - 17 edges
7. `creerHubert()` - 14 edges
8. `normaliserSalle()` - 13 edges
9. `etape_memoire()` - 12 edges
10. `etape_photosynthese()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `trouver()` --calls--> `nomsPossibles()`  [EXTRACTED]
  site/scripts/copier-salles.mjs → site/src/salles/registre.js
- `salleDemandee()` --calls--> `salleParDefaut()`  [EXTRACTED]
  site/src/main.js → site/src/salles/registre.js
- `afficher()` --calls--> `salleParDefaut()`  [EXTRACTED]
  site/src/main.js → site/src/salles/registre.js
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/salles/registre.js
- `pageGuidee()` --calls--> `voisines()`  [EXTRACTED]
  site/src/ui/guidee.js → site/src/salles/registre.js

## Import Cycles
- None detected.

## Communities (20 total, 2 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.06
Nodes (70): cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal(), etatResultat() (+62 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.14
Nodes (18): appliquer(), boite(), _bulle(), bvh_monde(), cyl(), ellipsoides_union(), etape_implant(), etape_memoire() (+10 more)

### Community 2 - "monde.js"
Cohesion: 0.06
Nodes (68): three, camera, renderer, salle, { scene }, chargerGlb(), APOTHEME, COQUE (+60 more)

### Community 3 - "web.py"
Cohesion: 0.06
Nodes (25): appliquer_tuiles(), basse_resolution_textes(), cartel(), ligne(), poser(), _charger(), collision(), convertir_en_mesh() (+17 more)

### Community 4 - "kit.py"
Cohesion: 0.08
Nodes (28): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+20 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.06
Nodes (20): _clip(), _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_mobilier(), etape_philae() (+12 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.08
Nodes (31): CANDIDATS, dodo(), ouvrirNavigateur(), fermer(), trouverNavigateur(), choisirRendus(), dossiersPossibles(), enSoulignes() (+23 more)

### Community 7 - "creerHubert"
Cohesion: 0.17
Nodes (20): surveillerChrono(), hibou(), creerHubert(), boutonsPour(), dessiner(), dessinerFiche(), ouvrir(), remplir() (+12 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.08
Nodes (16): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), ecrire_json(), etape_batterie(), dist_lignes(), poser_brin() (+8 more)

### Community 9 - "registre.js"
Cohesion: 0.10
Nodes (36): destination, site, source, trouver(), chargerDonnees(), telecharger(), COLLECTIFS, CONCOURS_LEPINE (+28 more)

### Community 10 - "lancerVisite"
Cohesion: 0.15
Nodes (17): deplacer(), repousser(), horsVisite(), idDe(), indiceDe(), lancerVisite(), allerA(), allerVersOeuvre() (+9 more)

### Community 11 - "affichage.js"
Cohesion: 0.23
Nodes (11): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+3 more)

### Community 12 - "package.json"
Cohesion: 0.11
Nodes (18): vite, dependencies, three@^0.187.0, devDependencies, vite@^8.4.1, name, private, scripts (+10 more)

### Community 13 - "os"
Cohesion: 0.07
Nodes (13): exporter_glb(), main(), get(), main(), etape(), _scene(), _vues(), controles() (+5 more)

### Community 14 - "salle_forte.py"
Cohesion: 0.08
Nodes (14): cercle(), creux(), dist_seg(), etape_lumieres(), etape_materiaux(), etape_mobilier(), etape_moniteur(), etape_panneau_reel() (+6 more)

### Community 15 - "texture_photo"
Cohesion: 0.15
Nodes (7): boiserie(), etape_architecture(), etape_materiaux(), _sortie(), texture_photo(), textures_feuille(), textures_parquet()

### Community 16 - "math"
Cohesion: 0.33
Nodes (6): _finir_mesh(), galet(), tour(), _coussin_empreinte(), etape_lien(), _marqueur()

### Community 17 - "random"
Cohesion: 0.22
Nodes (4): _vitre_brisee(), _vitrine(), bibliotheque(), etape_decor()

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `three` connect `monde.js` to `package.json`?**
  _High betweenness centrality (0.040) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `creerMonde()` (e.g. with `charger()` and `chargerHall()`) actually correct?**
  _`creerMonde()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `main.js` be split into smaller, more focused modules?**
  _Cohesion score 0.06435137895812053 - nodes in this community are weakly interconnected._
- **Why does `lancerVisite()` connect `lancerVisite` to `monde.js`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `pageGuidee()` (e.g. with `cadrer()` and `passer()`) actually correct?**
  _`pageGuidee()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13793103448275862 - nodes in this community are weakly interconnected._
- **Why does `chargerDonnees()` connect `registre.js` to `main.js`, `monde.js`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._