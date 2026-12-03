# Graph Report - NDI2026  (2026-12-03)

## Corpus Check
- 57 files · ~48,920 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 4, .css 1)

## Summary
- 572 nodes · 1247 edges · 18 communities (16 shown, 2 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 47 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `711dd928`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.js
- salle_savants.py
- visite.js
- web.py
- kit.py
- salle_2014.py
- preparer-images.mjs
- creerHubert
- salle_hasards.py
- registre.js
- donnees.js
- guidee.js
- package.json
- os
- __init__.py
- etape_batterie

## God Nodes (most connected - your core abstractions)
1. `el()` - 33 edges
2. `pageGuidee()` - 22 edges
3. `lancerVisite()` - 21 edges
4. `pageEnquete()` - 17 edges
5. `afficher()` - 15 edges
6. `creerHubert()` - 14 edges
7. `normaliserSalle()` - 13 edges
8. `etape_memoire()` - 12 edges
9. `etape_comete()` - 11 edges
10. `etape_photosynthese()` - 11 edges

## Surprising Connections (you probably didn't know these)
- `trouver()` --calls--> `nomsPossibles()`  [EXTRACTED]
  site/scripts/copier-salles.mjs → site/src/salles/registre.js
- `afficher()` --calls--> `salleParDefaut()`  [EXTRACTED]
  site/src/main.js → site/src/salles/registre.js
- `afficher()` --calls--> `pageGuidee()`  [EXTRACTED]
  site/src/main.js → site/src/ui/guidee.js
- `creerHubert()` --calls--> `el()`  [EXTRACTED]
  site/src/mascotte/hubert.js → site/src/ui/dom.js
- `boutonsPour()` --calls--> `el()`  [EXTRACTED]
  site/src/mascotte/hubert.js → site/src/ui/dom.js

## Import Cycles
- None detected.

## Communities (18 total, 2 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.09
Nodes (48): cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal(), etatResultat() (+40 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.07
Nodes (33): _finir_mesh(), galet(), maillage_partage(), tour(), appliquer(), bibliotheque(), boiserie(), boite() (+25 more)

### Community 2 - "visite.js"
Cohesion: 0.07
Nodes (42): three, deplacer(), enveloppeConvexe(), repousser(), boite(), cylindre(), FORMES, lumineux() (+34 more)

### Community 3 - "web.py"
Cohesion: 0.07
Nodes (24): appliquer_tuiles(), basse_resolution_textes(), cartel(), ligne(), poser(), _charger(), collision(), convertir_en_mesh() (+16 more)

### Community 4 - "kit.py"
Cohesion: 0.08
Nodes (28): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+20 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.06
Nodes (20): _clip(), _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_mobilier(), etape_philae() (+12 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.09
Nodes (31): CANDIDATS, dodo(), ouvrirNavigateur(), fermer(), trouverNavigateur(), choisirRendus(), dossiersPossibles(), enSoulignes() (+23 more)

### Community 7 - "creerHubert"
Cohesion: 0.11
Nodes (30): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+22 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.09
Nodes (13): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), ecrire_json(), etape_lumieres(), etape_mobilier(), etape_panneau_reel() (+5 more)

### Community 9 - "registre.js"
Cohesion: 0.12
Nodes (18): destination, site, source, trouver(), COLLECTIFS, CONCOURS_LEPINE, SALLE_FORTE, SAVANTS_FOUS (+10 more)

### Community 10 - "donnees.js"
Cohesion: 0.19
Nodes (23): camera, renderer, salle, { scene }, chargerDonnees(), chargerGlb(), telecharger(), champ() (+15 more)

### Community 11 - "guidee.js"
Cohesion: 0.22
Nodes (16): bouton(), chargerManifeste(), illustration(), image(), pageGuidee(), appliquerPreference(), cadrer(), sommaire() (+8 more)

### Community 12 - "package.json"
Cohesion: 0.11
Nodes (18): vite, dependencies, three@^0.187.0, devDependencies, vite@^8.4.1, name, private, scripts (+10 more)

### Community 13 - "os"
Cohesion: 0.23
Nodes (6): exporter_glb(), main(), get(), main(), ecrire_json(), main()

### Community 16 - "__init__.py"
Cohesion: 0.38
Nodes (3): etape(), _scene(), _vues()

### Community 17 - "etape_batterie"
Cohesion: 0.40
Nodes (3): etape_batterie(), dist_lignes(), poser_brin()

## Knowledge Gaps
- **2 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `three` connect `visite.js` to `donnees.js`, `package.json`?**
  _High betweenness centrality (0.039) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `pageGuidee()` (e.g. with `cadrer()` and `passer()`) actually correct?**
  _`pageGuidee()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Should `main.js` be split into smaller, more focused modules?**
  _Cohesion score 0.09095716552088842 - nodes in this community are weakly interconnected._
- **Why does `lancerVisite()` connect `visite.js` to `registre.js`, `donnees.js`?**
  _High betweenness centrality (0.019) - this node is a cross-community bridge._
- **Are the 3 inferred relationships involving `lancerVisite()` (e.g. with `allerVersOeuvre()` and `redimensionner()`) actually correct?**
  _`lancerVisite()` has 3 INFERRED edges - model-reasoned connections that need verification._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06666666666666667 - nodes in this community are weakly interconnected._
- **Why does `SALLES` connect `registre.js` to `main.js`, `guidee.js`, `preparer-images.mjs`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._