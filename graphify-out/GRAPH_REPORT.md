# Graph Report - NDI2026  (2026-12-04)

## Corpus Check
- 91 files · ~115,991 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 4, .css 1)

## Summary
- 1029 nodes · 2492 edges · 50 communities (43 shown, 7 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 114 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d0b3d0e2`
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
- texture_photo
- bmesh
- cinematique.test.js
- hall.py
- salle-remplacement.js
- prisme
- os
- tube
- mat_roche
- math
- live_2014.py
- el
- publier.ps1
- commun.py
- salle_casino.py
- numpy
- construire
- salle_type.py
- plan.js
- etape_philae
- salle_collectifs.py
- registre.js
- accueil.js
- dom.js
- etape_passeport
- salle_lepine.py
- voute
- etape_batterie
- mat_asset
- galet
- etape_tableau
- appliquer_tuiles
- lin
- texture_ciel

## God Nodes (most connected - your core abstractions)
1. `lancerVisite()` - 45 edges
2. `el()` - 36 edges
3. `pageCinematique()` - 33 edges
4. `creerMonde()` - 32 edges
5. `afficher()` - 19 edges
6. `construire()` - 18 edges
7. `versLocal()` - 17 edges
8. `pageEnquete()` - 17 edges
9. `creerCamera3d()` - 16 edges
10. `versMonde()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/cinematique/camera3d.js → site/src/salles/registre.js
- `placerCamera()` --indirect_call--> `ecart()`  [INFERRED]
  site/src/trois/visite.js → site/src/mascotte/dialogue.js
- `salles` --calls--> `normaliserSalle()`  [EXTRACTED]
  site/tests/cinematique.test.js → site/src/salles/donnees.js
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/salles/registre.js
- `demarrer3d()` --indirect_call--> `animationsReduites()`  [INFERRED]
  site/src/ui/cinematique.js → site/src/visite-guidee/preference.js

## Import Cycles
- None detected.

## Communities (50 total, 7 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.16
Nodes (24): accueillir(), afficher(), chrono, contexteCommun(), fiche, hubert, marquerNavigation(), media() (+16 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.08
Nodes (25): appliquer(), bibliotheque(), boiserie(), boite(), _bulle(), bvh_monde(), cyl(), ellipsoides_union() (+17 more)

### Community 2 - "monde.js"
Cohesion: 0.06
Nodes (84): borne(), creerCamera3d(), aller(), poser(), projeter(), redimensionner(), surPlace(), vueHall() (+76 more)

### Community 3 - "web.py"
Cohesion: 0.10
Nodes (9): basse_resolution_textes(), collision(), convertir_en_mesh(), exporter_glb(), grouper(), maillage_partage(), tube_variable(), verifier_materiaux() (+1 more)

### Community 4 - "kit.py"
Cohesion: 0.07
Nodes (31): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+23 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.14
Nodes (11): _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_mobilier(), etape_rochers(), etape_support() (+3 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.05
Nodes (47): destination, site, source, synchroniser(), trouver(), CANDIDATS, dodo(), ouvrirNavigateur() (+39 more)

### Community 7 - "creerHubert"
Cohesion: 0.17
Nodes (19): surveillerChrono(), hibou(), creerHubert(), boutonsPour(), dessiner(), ouvrir(), remplir(), ecrire() (+11 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.08
Nodes (15): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), _chenilles(), ecrire_json(), _enzyme(), etape_lumieres() (+7 more)

### Community 9 - "donnees.js"
Cohesion: 0.17
Nodes (25): camera, renderer, salle, { scene }, chargerDonnees(), chargerGlb(), telecharger(), champ() (+17 more)

### Community 10 - "lancerVisite"
Cohesion: 0.06
Nodes (59): dansSalle(), amortir(), amortirSansTraverser(), facteur(), RAIDEURS, AMPLITUDES, cadrerOeuvre(), elementsDe() (+51 more)

### Community 11 - "affichage.js"
Cohesion: 0.33
Nodes (10): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+2 more)

### Community 12 - "package.json"
Cohesion: 0.10
Nodes (19): three, vite, dependencies, three@^0.187.0, devDependencies, vite@^8.4.1, name, private (+11 more)

### Community 13 - "os"
Cohesion: 0.14
Nodes (7): args(), cameras(), lumieres_interieures(), main(), monde(), rendre(), vestibules()

### Community 14 - "salle_forte.py"
Cohesion: 0.08
Nodes (14): controles(), creux(), dist_seg(), etape_architecture(), etape_lumieres(), etape_materiaux(), etape_mobilier(), etape_moniteur() (+6 more)

### Community 15 - "texture_photo"
Cohesion: 0.28
Nodes (5): etape_materiaux(), _sortie(), texture_photo(), textures_feuille(), textures_parquet()

### Community 16 - "bmesh"
Cohesion: 0.19
Nodes (6): etape_trajectoire(), _coussin_empreinte(), etape_lien(), _marqueur(), _vitre_brisee(), _vitrine()

### Community 17 - "cinematique.test.js"
Cohesion: 0.18
Nodes (25): creerMolette(), glissement(), touche(), TOUCHES, borner(), construireEtapes(), periode(), pointsCles() (+17 more)

### Community 18 - "hall.py"
Cohesion: 0.19
Nodes (18): ascenseur(), balustrade(), balustre_mesh(), boussoles(), bx(), colonnades(), colonne_mesh(), enveloppe() (+10 more)

### Community 19 - "salle-remplacement.js"
Cohesion: 0.12
Nodes (31): boite(), cylindre(), FORMES, lumineux(), maille(), mat(), tige(), verre() (+23 more)

### Community 21 - "prisme"
Cohesion: 0.18
Nodes (6): contour_arc(), fenetre(), murs_de_bout(), murs_hauts(), percer_fenetres(), prisme()

### Community 22 - "os"
Cohesion: 0.20
Nodes (9): main(), get(), main(), telecharger_hdri(), ecrire_json(), main(), verifier_glb(), ecrire_json() (+1 more)

### Community 23 - "tube"
Cohesion: 0.24
Nodes (7): escalier(), lampadaire(), profil_globe(), sol_praticable(), sphere_armillaire(), anneau(), tube()

### Community 25 - "math"
Cohesion: 0.07
Nodes (15): _boite_bm(), croisee(), engrenages(), finir(), encyclopedie(), higgs(), reseau(), chat() (+7 more)

### Community 26 - "live_2014.py"
Cohesion: 0.38
Nodes (3): etape(), _scene(), _vues()

### Community 27 - "el"
Cohesion: 0.19
Nodes (24): cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal(), etatResultat() (+16 more)

### Community 29 - "commun.py"
Cohesion: 0.10
Nodes (12): cartel_mural(), collisions_murs(), construire(), dans(), fenetres(), mat_fond_peint(), oeuvre_json(), _paroi() (+4 more)

### Community 30 - "salle_casino.py"
Cohesion: 0.12
Nodes (10): bandit(), blackjack(), cartes_ia(), decor(), _ecran_texte(), go(), pile_ou_face(), poker() (+2 more)

### Community 31 - "numpy"
Cohesion: 0.23
Nodes (9): _ecrire(), _lire(), _melanger_normales(), _normale_depuis_hauteur(), _normaliser(), textures_carrelage(), textures_depuis_asset(), _vers_lin() (+1 more)

### Community 32 - "construire"
Cohesion: 0.13
Nodes (10): collisions(), construire(), ecrire_json(), entrees_gltf(), horloge(), main(), mat_panorama(), materiaux() (+2 more)

### Community 33 - "salle_type.py"
Cohesion: 0.22
Nodes (9): _architecture(), _cameras(), _chemins(), construire(), _json(), _lumiere_web(), _lumieres(), _oeuvres() (+1 more)

### Community 34 - "plan.js"
Cohesion: 0.30
Nodes (13): ans(), ecart(), phrases(), PRESENT, questions(), repliques(), MENTION_FICTION, fleche() (+5 more)

### Community 35 - "etape_philae"
Cohesion: 0.15
Nodes (7): _clip(), etape_philae(), P(), panneau(), prisme(), etape_rosetta(), _mat_or()

### Community 36 - "salle_collectifs.py"
Cohesion: 0.21
Nodes (5): accord(), decor(), replantation(), _sphere(), webb()

### Community 37 - "registre.js"
Cohesion: 0.27
Nodes (9): CASINO_FUTUR, COLLECTIFS, CONCOURS_LEPINE, reel(), SALLE_FORTE, SAVANTS_FOUS, MENTION_REEL, ouvertes() (+1 more)

### Community 38 - "accueil.js"
Cohesion: 0.40
Nodes (7): SALLES, pageMenu(), reglageChrono(), entree(), pageAccueil(), chargerManifeste(), vitrines()

### Community 39 - "dom.js"
Cohesion: 0.38
Nodes (8): boutonAnimations(), majVisite3d(), menuSalles(), pageVisite3d(), touche(), animationsReduites(), appliquerAnimations(), reduireAnimations()

### Community 40 - "etape_passeport"
Cohesion: 0.22
Nodes (5): cercle(), etape_passeport(), etape_porte_coffre(), _lasers(), revol()

### Community 41 - "salle_lepine.py"
Cohesion: 0.20
Nodes (3): brique(), helicoptere(), telephone()

### Community 42 - "voute"
Cohesion: 0.33
Nodes (4): arc_pt(), panorama(), surface_voute(), voute()

### Community 43 - "etape_batterie"
Cohesion: 0.40
Nodes (3): etape_batterie(), dist_lignes(), poser_brin()

### Community 44 - "mat_asset"
Cohesion: 0.40
Nodes (3): _charger(), mat_asset(), mat_web()

### Community 45 - "galet"
Cohesion: 0.40
Nodes (3): _finir_mesh(), galet(), tour()

## Knowledge Gaps
- **7 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `three` connect `package.json` to `monde.js`, `preparer-images.mjs`, `donnees.js`, `lancerVisite`, `salle-remplacement.js`?**
  _High betweenness centrality (0.022) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `lancerVisite()` (e.g. with `allerA()` and `allerVersOeuvre()`) actually correct?**
  _`lancerVisite()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08478513356562137 - nodes in this community are weakly interconnected._
- **Why does `lancerVisite()` connect `lancerVisite` to `monde.js`, `preparer-images.mjs`?**
  _High betweenness centrality (0.021) - this node is a cross-community bridge._
- **Should `monde.js` be split into smaller, more focused modules?**
  _Cohesion score 0.05994051704415466 - nodes in this community are weakly interconnected._
- **Why does `construire()` connect `salle_type.py` to `os`?**
  _High betweenness centrality (0.008) - this node is a cross-community bridge._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._