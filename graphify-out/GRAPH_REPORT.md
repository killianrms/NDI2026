# Graph Report - NDI2026  (2026-12-04)

## Corpus Check
- 95 files · ~122,192 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 5 file(s) not represented in the graph (top: (none) 4, .css 1)

## Summary
- 1101 nodes · 2626 edges · 58 communities (53 shown, 5 thin omitted)
- Extraction: 95% EXTRACTED · 5% INFERRED · 0% AMBIGUOUS · INFERRED: 121 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `bcaca070`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- main.js
- salle_savants.py
- plan-monde.js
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
- bx
- salle-remplacement.js
- tube
- os
- tube
- camera3d.js
- salle_lepine.py
- live_2014.py
- el
- publier.ps1
- commun.py
- salle_casino.py
- numpy
- hall.py
- salle_type.py
- plan.js
- monde.js
- math
- registre.js
- el
- eveil.js
- scene.js
- deplacement.js
- prisme
- numpy
- construire
- galet
- boiserie
- creerMonde
- trajet.js
- visite.js
- deplacer
- eveil.test.js
- rendu.js
- personnage.js
- random
- fetch_assets.py
- contour_arc

## God Nodes (most connected - your core abstractions)
1. `lancerVisite()` - 50 edges
2. `el()` - 36 edges
3. `pageCinematique()` - 33 edges
4. `creerMonde()` - 32 edges
5. `afficher()` - 19 edges
6. `construire()` - 18 edges
7. `versLocal()` - 17 edges
8. `pageEnquete()` - 17 edges
9. `construire()` - 16 edges
10. `creerCamera3d()` - 16 edges

## Surprising Connections (you probably didn't know these)
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/salles/registre.js
- `placerCamera()` --indirect_call--> `ecart()`  [INFERRED]
  site/src/trois/visite.js → site/src/mascotte/dialogue.js
- `anomalie()` --calls--> `etatResultat()`  [EXTRACTED]
  site/src/main.js → site/src/enquete/logique.js
- `anomalie()` --calls--> `lireJournal()`  [EXTRACTED]
  site/src/main.js → site/src/enquete/logique.js
- `contexteCommun()` --calls--> `animationsReduites()`  [EXTRACTED]
  site/src/main.js → site/src/visite-guidee/preference.js

## Import Cycles
- None detected.

## Communities (58 total, 5 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.16
Nodes (26): SALLES_PLACEES, accueillir(), afficher(), anomalie(), chrono, contexteCommun(), fiche, hubert (+18 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.10
Nodes (22): appliquer(), _arn(), boite(), _bulle(), bvh_monde(), _crispr(), cyl(), ellipsoides_union() (+14 more)

### Community 2 - "plan-monde.js"
Cohesion: 0.15
Nodes (25): COQUE, DEPART_HALL, DISPOSITION, ENTREES, FACE_NEF, FACE_SALLE, GABARIT, HAUTEUR_HALL (+17 more)

### Community 3 - "web.py"
Cohesion: 0.07
Nodes (13): appliquer_tuiles(), basse_resolution_textes(), _charger(), collision(), convertir_en_mesh(), grouper(), lin(), maillage_partage() (+5 more)

### Community 4 - "kit.py"
Cohesion: 0.07
Nodes (31): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+23 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.06
Nodes (20): _clip(), _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_mobilier(), etape_philae() (+12 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.06
Nodes (38): destination, site, source, synchroniser(), trouver(), CANDIDATS, dodo(), ouvrirNavigateur() (+30 more)

### Community 7 - "creerHubert"
Cohesion: 0.17
Nodes (19): surveillerChrono(), hibou(), creerHubert(), boutonsPour(), dessiner(), ouvrir(), remplir(), ecrire() (+11 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.07
Nodes (18): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), _chenilles(), ecrire_json(), _enzyme(), etape_batterie() (+10 more)

### Community 9 - "donnees.js"
Cohesion: 0.22
Nodes (22): chargerDonnees(), chargerGlb(), telecharger(), champ(), cle(), enListe(), estObjet(), estZEnHaut() (+14 more)

### Community 10 - "lancerVisite"
Cohesion: 0.16
Nodes (24): mouvementReduit(), indiceDe(), lancerVisite(), allerA(), allerVersOeuvre(), animerPlan(), avancer(), cadrerPlan() (+16 more)

### Community 11 - "affichage.js"
Cohesion: 0.33
Nodes (10): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+2 more)

### Community 12 - "package.json"
Cohesion: 0.10
Nodes (19): three, vite, dependencies, three@^0.187.0, devDependencies, vite@^8.4.1, name, private (+11 more)

### Community 13 - "os"
Cohesion: 0.27
Nodes (7): args(), cameras(), lumieres_interieures(), main(), monde(), rendre(), vestibules()

### Community 14 - "salle_forte.py"
Cohesion: 0.08
Nodes (17): controles(), creux(), dist_seg(), ecrire_json(), etape_architecture(), etape_lumieres(), etape_materiaux(), etape_mobilier() (+9 more)

### Community 15 - "texture_photo"
Cohesion: 0.28
Nodes (5): etape_materiaux(), _sortie(), texture_photo(), textures_feuille(), textures_parquet()

### Community 16 - "bmesh"
Cohesion: 0.14
Nodes (10): cercle(), _coussin_empreinte(), etape_lien(), etape_passeport(), etape_porte_coffre(), _lasers(), _marqueur(), revol() (+2 more)

### Community 17 - "cinematique.test.js"
Cohesion: 0.14
Nodes (31): creerMolette(), glissement(), touche(), TOUCHES, borner(), construireEtapes(), periode(), pointsCles() (+23 more)

### Community 18 - "bx"
Cohesion: 0.43
Nodes (8): boussoles(), bx(), exposition(), livres(), maquettes(), piedestal(), sculpture_equilibre(), vitrine()

### Community 19 - "salle-remplacement.js"
Cohesion: 0.12
Nodes (31): boite(), cylindre(), FORMES, lumineux(), maille(), mat(), tige(), verre() (+23 more)

### Community 21 - "tube"
Cohesion: 0.21
Nodes (7): fenetre(), horloge(), murs_de_bout(), murs_hauts(), sphere_armillaire(), anneau(), tube()

### Community 22 - "os"
Cohesion: 0.24
Nodes (4): exporter_glb(), main(), ecrire_json(), main()

### Community 23 - "tube"
Cohesion: 0.33
Nodes (4): escalier(), lampadaire(), profil_globe(), sol_praticable()

### Community 24 - "camera3d.js"
Cohesion: 0.18
Nodes (20): borne(), creerCamera3d(), aller(), poser(), projeter(), redimensionner(), surPlace(), vueHall() (+12 more)

### Community 25 - "salle_lepine.py"
Cohesion: 0.10
Nodes (8): brique(), chat(), chaussettes(), decor(), fusee(), helicoptere(), parapluie(), telephone()

### Community 26 - "live_2014.py"
Cohesion: 0.38
Nodes (3): etape(), _scene(), _vues()

### Community 27 - "el"
Cohesion: 0.20
Nodes (21): cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal(), etatResultat() (+13 more)

### Community 29 - "commun.py"
Cohesion: 0.08
Nodes (14): cartel_mural(), collisions_murs(), construire(), dans(), fenetres(), insecable(), mat_fond_peint(), oeuvre_json() (+6 more)

### Community 30 - "salle_casino.py"
Cohesion: 0.12
Nodes (10): bandit(), blackjack(), cartes_ia(), decor(), _ecran_texte(), go(), pile_ou_face(), poker() (+2 more)

### Community 31 - "numpy"
Cohesion: 0.17
Nodes (9): _ecrire(), _lire(), _melanger_normales(), _normale_depuis_hauteur(), _normaliser(), textures_carrelage(), textures_depuis_asset(), _vers_lin() (+1 more)

### Community 32 - "hall.py"
Cohesion: 0.14
Nodes (17): ascenseur(), balustrade(), balustre_mesh(), collisions(), colonnades(), colonne_mesh(), construire(), ecrire_json() (+9 more)

### Community 33 - "salle_type.py"
Cohesion: 0.22
Nodes (9): _architecture(), _cameras(), _chemins(), construire(), _json(), _lumiere_web(), _lumieres(), _oeuvres() (+1 more)

### Community 34 - "plan.js"
Cohesion: 0.31
Nodes (12): ans(), ecart(), phrases(), PRESENT, questions(), repliques(), MENTION_FICTION, creerPlan() (+4 more)

### Community 35 - "monde.js"
Cohesion: 0.13
Nodes (14): hallCompatible(), AMBIANCE_HALL, AMBIANCE_PROVISOIRE, bloc(), construireHall(), chargerHall(), dessinerPlan(), fusionnerParMateriau() (+6 more)

### Community 36 - "math"
Cohesion: 0.13
Nodes (11): sculpture_envol(), sculpture_ruban(), sculpture_vague(), accord(), decor(), encyclopedie(), higgs(), replantation() (+3 more)

### Community 37 - "registre.js"
Cohesion: 0.22
Nodes (12): CASINO_FUTUR, COLLECTIFS, CONCOURS_LEPINE, reel(), SALLE_FORTE, SAVANTS_FOUS, enSoulignes(), fichiers() (+4 more)

### Community 38 - "el"
Cohesion: 0.30
Nodes (13): SALLES, pageMenu(), reglageChrono(), entree(), pageAccueil(), el(), fleche(), pageFin() (+5 more)

### Community 39 - "eveil.js"
Cohesion: 0.14
Nodes (20): cle(), CLES, creerEveil(), cameraEn(), clavier(), finir(), placerStatue(), poser() (+12 more)

### Community 40 - "scene.js"
Cohesion: 0.20
Nodes (13): camera, renderer, salle, { scene }, salleAuGabarit(), enveloppeConvexe(), analyser(), collisionsDe() (+5 more)

### Community 41 - "deplacement.js"
Cohesion: 0.21
Nodes (10): avancerCorps(), creerCorps(), obstaclesA(), REGLAGES, SOLS_VIDES, creerSols(), MARCHE_MAX, PENTE_MIN (+2 more)

### Community 42 - "prisme"
Cohesion: 0.16
Nodes (9): arc_pt(), _boite_bm(), croisee(), engrenages(), finir(), panorama(), prisme(), surface_voute() (+1 more)

### Community 43 - "numpy"
Cohesion: 0.27
Nodes (9): bruit(), en_marbre(), image_depuis(), luminance_de(), marbre(), materiau_drape(), materiau_or(), principled() (+1 more)

### Community 44 - "construire"
Cohesion: 0.16
Nodes (8): construire(), bande(), tronc(), copie_partielle(), lier(), objet_bmesh(), poids(), somme()

### Community 45 - "galet"
Cohesion: 0.40
Nodes (3): _finir_mesh(), galet(), tour()

### Community 46 - "boiserie"
Cohesion: 0.24
Nodes (3): boiserie(), etape_architecture(), etape_tableau()

### Community 47 - "creerMonde"
Cohesion: 0.33
Nodes (13): creerMonde(), charger(), installerLumieres(), ombresDeContact(), preparerSalle(), rafraichirOmbres(), reglerOmbres(), suivre() (+5 more)

### Community 48 - "trajet.js"
Cohesion: 0.29
Nodes (10): distance(), itineraire(), lisser(), longueur(), melange(), parLaNef(), passage(), point() (+2 more)

### Community 49 - "visite.js"
Cohesion: 0.26
Nodes (9): amortir(), amortirSansTraverser(), facteur(), RAIDEURS, creerOmbreContact(), horsVisite(), idDe(), SALLES_PLACEES (+1 more)

### Community 50 - "deplacer"
Cohesion: 0.31
Nodes (6): boiteDe(), boites, deplacer(), repousser(), mur, marcher()

### Community 51 - "eveil.test.js"
Cohesion: 0.39
Nodes (6): ambianceDe(), creerAmbiance(), definirAmbiance(), JOUR, lisse(), NUIT

### Community 52 - "rendu.js"
Cohesion: 0.33
Nodes (8): creerRendu(), construire(), surveiller(), ORDRE, preferenceQualite(), qualiteAuto(), QUALITES, qualiteValide()

### Community 53 - "personnage.js"
Cohesion: 0.52
Nodes (4): chargerPersonnage(), CLIPS, estStatue(), urlTenue()

### Community 54 - "random"
Cohesion: 0.33
Nodes (3): bibliotheque(), etape_decor(), tableau_periodique()

## Knowledge Gaps
- **5 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `three` connect `package.json` to `monde.js`, `eveil.js`, `scene.js`, `visite.js`, `salle-remplacement.js`, `rendu.js`, `personnage.js`, `camera3d.js`?**
  _High betweenness centrality (0.020) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `lancerVisite()` (e.g. with `allerA()` and `allerVersOeuvre()`) actually correct?**
  _`lancerVisite()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0960960960960961 - nodes in this community are weakly interconnected._
- **Why does `creerMonde()` connect `creerMonde` to `plan-monde.js`, `monde.js`, `scene.js`, `donnees.js`, `deplacement.js`, `lancerVisite`, `visite.js`, `salle-remplacement.js`, `camera3d.js`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07389162561576355 - nodes in this community are weakly interconnected._
- **Why does `lancerVisite()` connect `lancerVisite` to `eveil.js`, `deplacement.js`, `creerMonde`, `visite.js`, `deplacer`, `eveil.test.js`, `rendu.js`, `personnage.js`, `camera3d.js`?**
  _High betweenness centrality (0.015) - this node is a cross-community bridge._
- **Should `kit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06775510204081632 - nodes in this community are weakly interconnected._