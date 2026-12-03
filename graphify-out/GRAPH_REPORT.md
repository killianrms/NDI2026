# Graph Report - NDI2026  (2026-12-03)

## Corpus Check
- 80 files · ~83,856 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 4, .css 1)

## Summary
- 846 nodes · 2109 edges · 29 communities (24 shown, 5 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 77 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `4134bdec`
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
- donnees.js
- lancerVisite
- affichage.js
- package.json
- os
- salle_forte.py
- salle_savants.py
- math
- cinematique.js
- hall.py
- formes.js
- prisme
- json
- tube
- mat_roche
- live_2014.py
- etape_trajectoire
- publier.ps1

## God Nodes (most connected - your core abstractions)
1. `lancerVisite()` - 44 edges
2. `el()` - 36 edges
3. `creerMonde()` - 32 edges
4. `pageCinematique()` - 32 edges
5. `versLocal()` - 20 edges
6. `afficher()` - 19 edges
7. `construire()` - 17 edges
8. `pageEnquete()` - 17 edges
9. `creerCamera3d()` - 16 edges
10. `normaliserSalle()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `placerCamera()` --indirect_call--> `ecart()`  [INFERRED]
  site/src/trois/visite.js → site/src/mascotte/dialogue.js
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/salles/registre.js
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/cinematique/camera3d.js → site/src/salles/registre.js
- `creerCamera3d()` --calls--> `creerRendu()`  [EXTRACTED]
  site/src/cinematique/camera3d.js → site/src/trois/rendu.js
- `lancerVisite()` --calls--> `preparerVol()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/cinematique/trajet.js

## Import Cycles
- None detected.

## Communities (29 total, 5 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.10
Nodes (46): SALLES_PLACEES, cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal() (+38 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.14
Nodes (17): appliquer(), boite(), _bulle(), bvh_monde(), cyl(), ellipsoides_union(), etape_implant(), etape_memoire() (+9 more)

### Community 2 - "monde.js"
Cohesion: 0.06
Nodes (90): three, creerCamera3d(), aller(), poser(), projeter(), redimensionner(), surPlace(), vueHall() (+82 more)

### Community 3 - "web.py"
Cohesion: 0.07
Nodes (23): appliquer_tuiles(), basse_resolution_textes(), _charger(), collision(), convertir_en_mesh(), _ecrire(), exporter_glb(), grouper() (+15 more)

### Community 4 - "kit.py"
Cohesion: 0.07
Nodes (31): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+23 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.08
Nodes (18): _clip(), _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_mobilier(), etape_philae() (+10 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.06
Nodes (46): destination, site, source, trouver(), CANDIDATS, dodo(), ouvrirNavigateur(), fermer() (+38 more)

### Community 7 - "creerHubert"
Cohesion: 0.17
Nodes (19): surveillerChrono(), hibou(), creerHubert(), boutonsPour(), dessiner(), ouvrir(), remplir(), ecrire() (+11 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.08
Nodes (16): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), ecrire_json(), etape_batterie(), dist_lignes(), poser_brin() (+8 more)

### Community 9 - "donnees.js"
Cohesion: 0.16
Nodes (26): camera, renderer, salle, { scene }, chargerDonnees(), chargerGlb(), telecharger(), champ() (+18 more)

### Community 10 - "lancerVisite"
Cohesion: 0.07
Nodes (50): amortir(), amortirSansTraverser(), facteur(), RAIDEURS, avancerCorps(), creerCorps(), REGLAGES, SOLS_VIDES (+42 more)

### Community 11 - "affichage.js"
Cohesion: 0.33
Nodes (10): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+2 more)

### Community 12 - "package.json"
Cohesion: 0.11
Nodes (18): vite, dependencies, three@^0.187.0, devDependencies, vite@^8.4.1, name, private, scripts (+10 more)

### Community 13 - "os"
Cohesion: 0.16
Nodes (8): main(), args(), cameras(), lumieres_interieures(), main(), monde(), rendre(), vestibules()

### Community 14 - "salle_forte.py"
Cohesion: 0.10
Nodes (13): controles(), creux(), dist_seg(), ecrire_json(), etape_lumieres(), etape_materiaux(), etape_mobilier(), etape_moniteur() (+5 more)

### Community 15 - "salle_savants.py"
Cohesion: 0.10
Nodes (13): bibliotheque(), boiserie(), ecrire_json(), etape_architecture(), etape_decor(), etape_lumieres(), etape_materiaux(), etape_panneau_reel() (+5 more)

### Community 16 - "math"
Cohesion: 0.11
Nodes (14): _finir_mesh(), galet(), tour(), cercle(), _coussin_empreinte(), etape_lien(), etape_passeport(), etape_porte_coffre() (+6 more)

### Community 17 - "cinematique.js"
Cohesion: 0.09
Nodes (53): creerMolette(), glissement(), touche(), TOUCHES, borner(), construireEtapes(), periode(), pointsCles() (+45 more)

### Community 18 - "hall.py"
Cohesion: 0.12
Nodes (29): ascenseur(), balustrade(), balustre_mesh(), boussoles(), bx(), collisions(), colonnades(), colonne_mesh() (+21 more)

### Community 19 - "formes.js"
Cohesion: 0.22
Nodes (9): boite(), cylindre(), FORMES, lumineux(), maille(), mat(), tige(), verre() (+1 more)

### Community 21 - "prisme"
Cohesion: 0.31
Nodes (6): arc_pt(), finir(), murs_de_bout(), prisme(), surface_voute(), voute()

### Community 22 - "json"
Cohesion: 0.32
Nodes (3): get(), main(), telecharger_textures()

### Community 23 - "tube"
Cohesion: 0.29
Nodes (5): horloge(), murs_hauts(), sphere_armillaire(), anneau(), tube()

### Community 26 - "live_2014.py"
Cohesion: 0.60
Nodes (3): etape(), _scene(), _vues()

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `three` connect `monde.js` to `donnees.js`, `lancerVisite`, `formes.js`, `package.json`?**
  _High betweenness centrality (0.036) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `lancerVisite()` (e.g. with `allerA()` and `allerVersOeuvre()`) actually correct?**
  _`lancerVisite()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `main.js` be split into smaller, more focused modules?**
  _Cohesion score 0.0962962962962963 - nodes in this community are weakly interconnected._
- **Why does `lancerVisite()` connect `lancerVisite` to `monde.js`?**
  _High betweenness centrality (0.024) - this node is a cross-community bridge._
- **Are the 4 inferred relationships involving `creerMonde()` (e.g. with `charger()` and `chargerHall()`) actually correct?**
  _`creerMonde()` has 4 INFERRED edges - model-reasoned connections that need verification._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14285714285714285 - nodes in this community are weakly interconnected._
- **Why does `creerMonde()` connect `monde.js` to `donnees.js`, `lancerVisite`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._