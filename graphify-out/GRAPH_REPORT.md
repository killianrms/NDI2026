# Graph Report - NDI2026  (2026-12-04)

## Corpus Check
- 103 files · ~138,265 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 6, .toml 1, .css 1)

## Summary
- 1255 nodes · 2942 edges · 67 communities (53 shown, 14 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 127 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `08f8c31e`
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
- monterVisite
- affichage.js
- eclairage.js
- os
- salle_forte.py
- image-ndi.yml
- bmesh
- cinematique.test.js
- commun.py
- salle-remplacement.js
- package.json
- os
- chargement.test.js
- camera3d.js
- salle_lepine.py
- live_2014.py
- el
- publier.ps1
- coupole
- salle_casino.py
- repere_mur
- hall.py
- salle_type.py
- plan.js
- monde.js
- math
- registre.js
- accueil.js
- eveil.js
- scene.js
- deplacement.js
- chapiteau
- hubert3d.js
- personnage_statue.py
- voute_berceau
- boiserie
- cartel_mural
- trajet.js
- visite.js
- deplacer
- prisme
- tube
- texture_photo
- collisions_murs
- dans
- double_face
- mat_fond_peint
- oeuvre_json
- texture_ciel
- bx
- escalier
- random
- fetch_assets.py
- contour_arc
- etape_tableau

## God Nodes (most connected - your core abstractions)
1. `monterVisite()` - 60 edges
2. `el()` - 39 edges
3. `creerMonde()` - 35 edges
4. `pageCinematique()` - 33 edges
5. `construire()` - 20 edges
6. `afficher()` - 19 edges
7. `construire()` - 18 edges
8. `versLocal()` - 18 edges
9. `deplacer()` - 18 edges
10. `pageEnquete()` - 17 edges

## Surprising Connections (you probably didn't know these)
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/salles/registre.js
- `placerCamera()` --indirect_call--> `ecart()`  [INFERRED]
  site/src/trois/visite.js → site/src/mascotte/dialogue.js
- `demarrerEveil()` --indirect_call--> `stockage()`  [INFERRED]
  site/src/trois/visite.js → site/tests/eveil.test.js
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/cinematique/camera3d.js → site/src/salles/registre.js
- `chargerHall()` --indirect_call--> `creerLumiere()`  [INFERRED]
  site/src/trois/monde.js → site/src/trois/scene.js

## Import Cycles
- None detected.

## Communities (67 total, 14 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.15
Nodes (26): accueillir(), afficher(), anomalie(), chrono, contexteCommun(), fiche, hubert, marquerNavigation() (+18 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.10
Nodes (22): appliquer(), _arn(), boite(), _bulle(), bvh_monde(), _crispr(), cyl(), ellipsoides_union() (+14 more)

### Community 2 - "plan-monde.js"
Cohesion: 0.17
Nodes (23): COQUE, DEPART_HALL, DISPOSITION, ENTREES, FACE_NEF, FACE_SALLE, FICHIERS_HALL, GABARIT (+15 more)

### Community 3 - "web.py"
Cohesion: 0.06
Nodes (25): appliquer_tuiles(), basse_resolution_textes(), _charger(), collision(), convertir_en_mesh(), _ecrire(), _finir_mesh(), galet() (+17 more)

### Community 4 - "kit.py"
Cohesion: 0.07
Nodes (31): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+23 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.06
Nodes (20): _clip(), _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_mobilier(), etape_philae() (+12 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.06
Nodes (42): synchroniser(), trouver(), CANDIDATS, dodo(), ouvrirNavigateur(), fermer(), trouverNavigateur(), choisirRendus() (+34 more)

### Community 7 - "creerHubert"
Cohesion: 0.17
Nodes (19): surveillerChrono(), hibou(), creerHubert(), boutonsPour(), dessiner(), ouvrir(), remplir(), ecrire() (+11 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.06
Nodes (20): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), _chenilles(), ecrire_json(), _enzyme(), etape_architecture() (+12 more)

### Community 9 - "donnees.js"
Cohesion: 0.22
Nodes (22): chargerDonnees(), chargerGlb(), telecharger(), champ(), cle(), enListe(), estObjet(), estZEnHaut() (+14 more)

### Community 10 - "monterVisite"
Cohesion: 0.12
Nodes (31): marquerVu(), mouvementReduit(), indiceDe(), lancerVisite(), monterVisite(), allerA(), allerVersOeuvre(), animerPlan() (+23 more)

### Community 11 - "affichage.js"
Cohesion: 0.33
Nodes (10): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+2 more)

### Community 12 - "eclairage.js"
Cohesion: 0.13
Nodes (23): AMBRE, borne(), creerBillboards(), creerEclairage(), ajouterFlaque(), ajouterLampe(), ajouterRayon(), lampePres() (+15 more)

### Community 13 - "os"
Cohesion: 0.27
Nodes (7): args(), cameras(), lumieres_interieures(), main(), monde(), rendre(), vestibules()

### Community 14 - "salle_forte.py"
Cohesion: 0.07
Nodes (18): controles(), creux(), dist_seg(), ecrire_json(), etape_architecture(), etape_lumieres(), etape_materiaux(), etape_mobilier() (+10 more)

### Community 15 - "image-ndi.yml"
Cohesion: 0.10
Nodes (20): concurrency, cancel-in-progress, group, GHCR_TOKEN, jobs, publier, name, on (+12 more)

### Community 16 - "bmesh"
Cohesion: 0.14
Nodes (10): cercle(), _coussin_empreinte(), etape_lien(), etape_passeport(), etape_porte_coffre(), _lasers(), _marqueur(), revol() (+2 more)

### Community 17 - "cinematique.test.js"
Cohesion: 0.15
Nodes (30): creerMolette(), glissement(), touche(), TOUCHES, borner(), construireEtapes(), periode(), pointsCles() (+22 more)

### Community 18 - "commun.py"
Cohesion: 0.14
Nodes (6): _bruit(), ciel_zenithal(), pans_coupes(), paroi_rocheuse(), spec(), suspensions()

### Community 19 - "salle-remplacement.js"
Cohesion: 0.12
Nodes (31): boite(), cylindre(), FORMES, lumineux(), maille(), mat(), tige(), verre() (+23 more)

### Community 21 - "package.json"
Cohesion: 0.11
Nodes (18): vite, dependencies, three@^0.187.0, devDependencies, vite@^8.4.1, name, private, scripts (+10 more)

### Community 22 - "os"
Cohesion: 0.22
Nodes (5): exporter_glb(), main(), rendre(), ecrire_json(), main()

### Community 23 - "chargement.test.js"
Cohesion: 0.36
Nodes (7): DELAI_BOUTON, DELAI_MAX, etatChargement(), creerEcranChargement(), actualiser(), depart, etat()

### Community 24 - "camera3d.js"
Cohesion: 0.14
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

### Community 29 - "coupole"
Cohesion: 0.22
Nodes (4): construire(), coupole(), fenetres(), _paroi()

### Community 30 - "salle_casino.py"
Cohesion: 0.12
Nodes (10): bandit(), blackjack(), cartes_ia(), decor(), _ecran_texte(), go(), pile_ou_face(), poker() (+2 more)

### Community 31 - "repere_mur"
Cohesion: 0.22
Nodes (5): arcades(), _poser(), repere_mur(), rideaux(), vitrine_murale()

### Community 32 - "hall.py"
Cohesion: 0.14
Nodes (17): ascenseur(), balustrade(), balustre_mesh(), collisions(), colonnades(), colonne_mesh(), construire(), ecrire_json() (+9 more)

### Community 33 - "salle_type.py"
Cohesion: 0.22
Nodes (9): _architecture(), _cameras(), _chemins(), construire(), _json(), _lumiere_web(), _lumieres(), _oeuvres() (+1 more)

### Community 34 - "plan.js"
Cohesion: 0.24
Nodes (14): ans(), ecart(), phrases(), PRESENT, questions(), repliques(), MENTION_FICTION, MENTION_REEL (+6 more)

### Community 35 - "monde.js"
Cohesion: 0.12
Nodes (29): hallCompatible(), AMBIANCE_HALL, AMBIANCE_PROVISOIRE, bloc(), construireHall(), creerMonde(), charger(), chargerHall() (+21 more)

### Community 36 - "math"
Cohesion: 0.13
Nodes (11): sculpture_envol(), sculpture_ruban(), sculpture_vague(), accord(), decor(), encyclopedie(), higgs(), replantation() (+3 more)

### Community 37 - "registre.js"
Cohesion: 0.16
Nodes (15): destination, site, source, CASINO_FUTUR, COLLECTIFS, CONCOURS_LEPINE, reel(), SALLE_FORTE (+7 more)

### Community 38 - "accueil.js"
Cohesion: 0.25
Nodes (15): ORDRE_SALLES, pageMenu(), reglageChrono(), pageAccueil(), planNef(), svg(), el(), chargerManifeste() (+7 more)

### Community 39 - "eveil.js"
Cohesion: 0.12
Nodes (26): ambianceDe(), creerAmbiance(), definirAmbiance(), JOUR, lisse(), NUIT, cle(), CLES (+18 more)

### Community 40 - "scene.js"
Cohesion: 0.17
Nodes (16): three, camera, renderer, salle, { scene }, salleAuGabarit(), enveloppeConvexe(), lumieresDe() (+8 more)

### Community 41 - "deplacement.js"
Cohesion: 0.21
Nodes (10): avancerCorps(), creerCorps(), obstaclesA(), REGLAGES, SOLS_VIDES, creerSols(), MARCHE_MAX, PENTE_MIN (+2 more)

### Community 42 - "chapiteau"
Cohesion: 0.29
Nodes (3): chapiteau(), _retirer(), retirer_plafond()

### Community 43 - "hubert3d.js"
Cohesion: 0.22
Nodes (15): ARRIVEE, cibleSuivi(), DISTANCE_SAUT, ecartAngle(), lacetVers(), PLACE, placeExamen(), vol() (+7 more)

### Community 44 - "personnage_statue.py"
Cohesion: 0.07
Nodes (29): anneau(), catmull(), cheveux(), construire(), garder(), corps_sculpte(), couronne(), cuisson() (+21 more)

### Community 45 - "voute_berceau"
Cohesion: 0.50
Nodes (3): voute_berceau(), point(), z_de()

### Community 48 - "trajet.js"
Cohesion: 0.25
Nodes (13): distance(), itineraire(), lisser(), longueur(), melange(), parLaNef(), passage(), point() (+5 more)

### Community 49 - "visite.js"
Cohesion: 0.18
Nodes (13): amortir(), amortirSansTraverser(), facteur(), RAIDEURS, chargerPersonnage(), CLIPS, estStatue(), urlTenue() (+5 more)

### Community 50 - "deplacer"
Cohesion: 0.31
Nodes (6): boiteDe(), boites, deplacer(), repousser(), mur, marcher()

### Community 51 - "prisme"
Cohesion: 0.16
Nodes (9): arc_pt(), _boite_bm(), croisee(), engrenages(), finir(), panorama(), prisme(), surface_voute() (+1 more)

### Community 52 - "tube"
Cohesion: 0.21
Nodes (7): fenetre(), horloge(), murs_de_bout(), murs_hauts(), sphere_armillaire(), anneau(), tube()

### Community 53 - "texture_photo"
Cohesion: 0.28
Nodes (5): etape_materiaux(), _sortie(), texture_photo(), textures_feuille(), textures_parquet()

### Community 61 - "bx"
Cohesion: 0.43
Nodes (8): boussoles(), bx(), exposition(), livres(), maquettes(), piedestal(), sculpture_equilibre(), vitrine()

### Community 62 - "escalier"
Cohesion: 0.33
Nodes (4): escalier(), lampadaire(), profil_globe(), sol_praticable()

### Community 63 - "random"
Cohesion: 0.33
Nodes (3): bibliotheque(), etape_decor(), tableau_periodique()

## Knowledge Gaps
- **14 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `three` connect `scene.js` to `monde.js`, `preparer-images.mjs`, `eveil.js`, `hubert3d.js`, `eclairage.js`, `visite.js`, `salle-remplacement.js`, `package.json`, `camera3d.js`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `monterVisite()` (e.g. with `allerA()` and `allerVersOeuvre()`) actually correct?**
  _`monterVisite()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0960960960960961 - nodes in this community are weakly interconnected._
- **Why does `monterVisite()` connect `monterVisite` to `monde.js`, `preparer-images.mjs`, `eveil.js`, `deplacement.js`, `hubert3d.js`, `trajet.js`, `visite.js`, `deplacer`, `camera3d.js`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06285714285714286 - nodes in this community are weakly interconnected._
- **Why does `creerMonde()` connect `monde.js` to `plan-monde.js`, `scene.js`, `donnees.js`, `deplacement.js`, `monterVisite`, `eclairage.js`, `trajet.js`, `visite.js`, `salle-remplacement.js`, `camera3d.js`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Should `kit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06775510204081632 - nodes in this community are weakly interconnected._