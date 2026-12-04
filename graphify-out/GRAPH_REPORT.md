# Graph Report - NDI2026  (2026-12-04)

## Corpus Check
- 109 files · ~147,021 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 6, .toml 1, .css 1)

## Summary
- 1358 nodes · 3204 edges · 64 communities (54 shown, 10 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0a73b491`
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
- etape_passeport
- cinematique.test.js
- commun.py
- salle-remplacement.js
- casino/page.js
- hubert_hibou.py
- chargement.test.js
- camera3d.js
- salle_lepine.py
- chargeur.test.js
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
- creerMonde
- cartel_mural
- trajet.js
- personnage.js
- deplacer
- prisme
- tube
- salle_collectifs.py
- collisions_murs
- rendu.js
- dans
- double_face
- mat_fond_peint
- oeuvre_json
- texture_ciel
- visite3d.js
- prisme
- etape_tableau

## God Nodes (most connected - your core abstractions)
1. `monterVisite()` - 60 edges
2. `el()` - 45 edges
3. `creerMonde()` - 35 edges
4. `pageCinematique()` - 32 edges
5. `pageCasino()` - 26 edges
6. `afficher()` - 21 edges
7. `construire()` - 20 edges
8. `animationsReduites()` - 19 edges
9. `construire()` - 18 edges
10. `versLocal()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `demarrerEveil()` --indirect_call--> `stockage()`  [INFERRED]
  site/src/trois/visite.js → site/tests/eveil.test.js
- `finir()` --indirect_call--> `observer()`  [INFERRED]
  site/src/defis/casino/page.js → site/src/trois/visite.js
- `placerCamera()` --indirect_call--> `ecart()`  [INFERRED]
  site/src/trois/visite.js → site/src/mascotte/dialogue.js
- `demarrer3d()` --indirect_call--> `toile()`  [INFERRED]
  site/src/ui/cinematique.js → site/src/trois/eclairage.js
- `demarrer3d()` --indirect_call--> `animationsReduites()`  [INFERRED]
  site/src/ui/cinematique.js → site/src/visite-guidee/preference.js

## Import Cycles
- None detected.

## Communities (64 total, 10 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.16
Nodes (25): accueillir(), afficher(), anomalie(), chrono, contexteCommun(), fiche, hubert, marquerNavigation() (+17 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.09
Nodes (24): appliquer(), bibliotheque(), boiserie(), boite(), _bulle(), bvh_monde(), cyl(), ellipsoides_union() (+16 more)

### Community 2 - "plan-monde.js"
Cohesion: 0.16
Nodes (25): COQUE, dansSalle(), DEPART_HALL, DISPOSITION, ENTREES, FACE_NEF, FACE_SALLE, FICHIERS_HALL (+17 more)

### Community 3 - "web.py"
Cohesion: 0.05
Nodes (32): appliquer_tuiles(), basse_resolution_textes(), _charger(), collision(), convertir_en_mesh(), _ecrire(), exporter_glb(), _finir_mesh() (+24 more)

### Community 4 - "kit.py"
Cohesion: 0.07
Nodes (31): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+23 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.07
Nodes (18): _clip(), _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_philae(), P() (+10 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.06
Nodes (39): destination, site, source, synchroniser(), trouver(), CANDIDATS, dodo(), ouvrirNavigateur() (+31 more)

### Community 7 - "creerHubert"
Cohesion: 0.17
Nodes (19): surveillerChrono(), hibou(), creerHubert(), boutonsPour(), dessiner(), ouvrir(), remplir(), ecrire() (+11 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.06
Nodes (20): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), _chenilles(), ecrire_json(), _enzyme(), etape_architecture() (+12 more)

### Community 9 - "donnees.js"
Cohesion: 0.32
Nodes (18): champ(), cle(), enListe(), estObjet(), estZEnHaut(), fusionnerOeuvres(), idCourt(), lireCouleur() (+10 more)

### Community 10 - "monterVisite"
Cohesion: 0.11
Nodes (34): preparerVol(), amortir(), amortirSansTraverser(), facteur(), RAIDEURS, creerCorps(), obstaclesA(), marquerVu() (+26 more)

### Community 11 - "affichage.js"
Cohesion: 0.33
Nodes (10): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+2 more)

### Community 12 - "eclairage.js"
Cohesion: 0.13
Nodes (23): AMBRE, borne(), creerBillboards(), creerEclairage(), ajouterFlaque(), ajouterLampe(), ajouterRayon(), lampePres() (+15 more)

### Community 13 - "os"
Cohesion: 0.11
Nodes (13): main(), args(), cameras(), lumieres_interieures(), main(), monde(), rendre(), vestibules() (+5 more)

### Community 14 - "salle_forte.py"
Cohesion: 0.07
Nodes (21): controles(), _coussin_empreinte(), creux(), dist_seg(), ecrire_json(), etape_architecture(), etape_lien(), etape_lumieres() (+13 more)

### Community 15 - "image-ndi.yml"
Cohesion: 0.10
Nodes (20): concurrency, cancel-in-progress, group, GHCR_TOKEN, jobs, publier, name, on (+12 more)

### Community 16 - "etape_passeport"
Cohesion: 0.29
Nodes (4): cercle(), etape_passeport(), etape_porte_coffre(), revol()

### Community 17 - "cinematique.test.js"
Cohesion: 0.18
Nodes (24): creerMolette(), glissement(), touche(), TOUCHES, borner(), construireEtapes(), periode(), pointsCles() (+16 more)

### Community 18 - "commun.py"
Cohesion: 0.14
Nodes (6): _bruit(), ciel_zenithal(), pans_coupes(), paroi_rocheuse(), spec(), suspensions()

### Community 19 - "salle-remplacement.js"
Cohesion: 0.12
Nodes (31): boite(), cylindre(), FORMES, lumineux(), maille(), mat(), tige(), verre() (+23 more)

### Community 21 - "casino/page.js"
Cohesion: 0.10
Nodes (48): CARTE_QUANTIQUE, chancesBandit(), conseilIA(), dureeChute(), ecrireSolde(), effondrer(), FENETRE_CHANGEMENT, GAINS_BANDIT (+40 more)

### Community 22 - "hubert_hibou.py"
Cohesion: 0.09
Nodes (25): aile(), bec_et_serres(), bezier(), construire(), corps(), couronne(), cuisson(), ecailles() (+17 more)

### Community 23 - "chargement.test.js"
Cohesion: 0.31
Nodes (8): DELAI_BOUTON, DELAI_MAX, etatChargement(), lancerVisite(), creerEcranChargement(), actualiser(), depart, etat()

### Community 24 - "camera3d.js"
Cohesion: 0.16
Nodes (18): borne(), creerCamera3d(), aller(), poser(), projeter(), redimensionner(), surPlace(), vueHall() (+10 more)

### Community 25 - "salle_lepine.py"
Cohesion: 0.20
Nodes (3): brique(), helicoptere(), telephone()

### Community 26 - "chargeur.test.js"
Cohesion: 0.18
Nodes (11): camera, renderer, salle, { scene }, SALLES_PLACEES, chargerDonnees(), chargerGlb(), telecharger() (+3 more)

### Community 27 - "el"
Cohesion: 0.21
Nodes (22): cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal(), etatResultat() (+14 more)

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
Cohesion: 0.12
Nodes (23): ascenseur(), balustrade(), balustre_mesh(), boussoles(), bx(), collisions(), colonnades(), colonne_mesh() (+15 more)

### Community 33 - "salle_type.py"
Cohesion: 0.13
Nodes (12): get(), main(), telecharger_textures(), _architecture(), _cameras(), _chemins(), construire(), _json() (+4 more)

### Community 34 - "plan.js"
Cohesion: 0.18
Nodes (19): ans(), ecart(), phrases(), PRESENT, questions(), repliques(), MENTION_FICTION, MENTION_REEL (+11 more)

### Community 35 - "monde.js"
Cohesion: 0.14
Nodes (17): hallCompatible(), AMBIANCE_HALL, AMBIANCE_PROVISOIRE, bloc(), construireHall(), chargerHall(), dalle(), dansPolygone() (+9 more)

### Community 36 - "math"
Cohesion: 0.06
Nodes (24): engrenages(), exposition(), finir(), lampadaire(), profil_globe(), sculpture_envol(), sculpture_equilibre(), sculpture_ruban() (+16 more)

### Community 37 - "registre.js"
Cohesion: 0.24
Nodes (11): CASINO_FUTUR, COLLECTIFS, CONCOURS_LEPINE, reel(), SALLE_FORTE, SAVANTS_FOUS, enSoulignes(), fichiers() (+3 more)

### Community 38 - "accueil.js"
Cohesion: 0.28
Nodes (9): ORDRE_SALLES, SALLES, pageMenu(), pageAccueil(), planNef(), svg(), chargerManifeste(), repertoire() (+1 more)

### Community 39 - "eveil.js"
Cohesion: 0.06
Nodes (45): three, vite, dependencies, three@^0.187.0, devDependencies, vite@^8.4.1, name, private (+37 more)

### Community 40 - "scene.js"
Cohesion: 0.22
Nodes (11): salleAuGabarit(), boites, enveloppeConvexe(), analyser(), collisionsDe(), construireScene(), eclairer(), empreinte() (+3 more)

### Community 41 - "deplacement.js"
Cohesion: 0.12
Nodes (15): avancerCorps(), REGLAGES, SOLS_VIDES, doitEveiller(), creerSols(), MARCHE_MAX, PENTE_MIN, creerOmbreContact() (+7 more)

### Community 42 - "chapiteau"
Cohesion: 0.29
Nodes (3): chapiteau(), _retirer(), retirer_plafond()

### Community 43 - "hubert3d.js"
Cohesion: 0.15
Nodes (24): ARRIVEE, cibleSuivi(), DISTANCE_SAUT, ecartAngle(), lacetVers(), PLACE, placeExamen(), vol() (+16 more)

### Community 44 - "personnage_statue.py"
Cohesion: 0.07
Nodes (31): anneau(), catmull(), cheveux(), construire(), garder(), corps_sculpte(), couronne(), cuisson() (+23 more)

### Community 45 - "voute_berceau"
Cohesion: 0.50
Nodes (3): voute_berceau(), point(), z_de()

### Community 46 - "creerMonde"
Cohesion: 0.31
Nodes (14): creerMonde(), charger(), installerLumieres(), ombresDeContact(), preparerSalle(), rafraichirOmbres(), reglerOmbres(), suivre() (+6 more)

### Community 48 - "trajet.js"
Cohesion: 0.26
Nodes (11): distance(), itineraire(), lisser(), longueur(), melange(), parLaNef(), passage(), point() (+3 more)

### Community 49 - "personnage.js"
Cohesion: 0.52
Nodes (4): chargerPersonnage(), CLIPS, estStatue(), urlTenue()

### Community 50 - "deplacer"
Cohesion: 0.40
Nodes (5): boiteDe(), deplacer(), repousser(), distanceLibre(), marcher()

### Community 51 - "prisme"
Cohesion: 0.20
Nodes (6): arc_pt(), _boite_bm(), croisee(), panorama(), surface_voute(), voute()

### Community 52 - "tube"
Cohesion: 0.25
Nodes (6): horloge(), maquettes(), murs_hauts(), sphere_armillaire(), anneau(), tube()

### Community 53 - "salle_collectifs.py"
Cohesion: 0.27
Nodes (4): accord(), decor(), replantation(), _sphere()

### Community 55 - "rendu.js"
Cohesion: 0.33
Nodes (8): creerRendu(), construire(), surveiller(), ORDRE, preferenceQualite(), qualiteAuto(), QUALITES, qualiteValide()

### Community 61 - "visite3d.js"
Cohesion: 0.60
Nodes (5): legendeTouches(), majVisite3d(), menuSalles(), pageVisite3d(), touche()

### Community 65 - "prisme"
Cohesion: 0.22
Nodes (5): contour_arc(), fenetre(), murs_de_bout(), percer_fenetres(), prisme()

## Knowledge Gaps
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `monterVisite()` connect `monterVisite` to `eveil.js`, `deplacement.js`, `hubert3d.js`, `creerMonde`, `personnage.js`, `deplacer`, `rendu.js`, `casino/page.js`, `chargement.test.js`, `camera3d.js`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Are the 5 inferred relationships involving `monterVisite()` (e.g. with `allerA()` and `allerVersOeuvre()`) actually correct?**
  _`monterVisite()` has 5 INFERRED edges - model-reasoned connections that need verification._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08974358974358974 - nodes in this community are weakly interconnected._
- **Why does `three` connect `eveil.js` to `monde.js`, `scene.js`, `deplacement.js`, `hubert3d.js`, `eclairage.js`, `personnage.js`, `salle-remplacement.js`, `rendu.js`, `camera3d.js`, `chargeur.test.js`?**
  _High betweenness centrality (0.025) - this node is a cross-community bridge._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.05027322404371585 - nodes in this community are weakly interconnected._
- **Should `kit.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06775510204081632 - nodes in this community are weakly interconnected._
- **Should `salle_2014.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07051282051282051 - nodes in this community are weakly interconnected._