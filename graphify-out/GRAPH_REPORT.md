# Graph Report - NDI2026  (2026-12-04)

## Corpus Check
- 119 files · ~162,572 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 6, .toml 1, .css 1)

## Summary
- 1509 nodes · 3656 edges · 67 communities (58 shown, 9 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 145 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `c9c47ff2`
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
- compagnon.js
- cinematique.test.js
- commun.py
- salle-remplacement.js
- casino/page.js
- hubert_hibou.py
- chargement.test.js
- camera3d.js
- prisme
- chargeur.test.js
- el
- publier.ps1
- coupole
- salle_casino.py
- repere_mur
- hall.py
- salle_type.py
- creerPlan
- monde.js
- math
- visite.js
- el
- eveil.js
- scene.js
- deplacement.js
- chapiteau
- hubert3d.js
- personnage_statue.py
- voute_berceau
- bmesh
- cartel_mural
- trajet.js
- personnage.js
- salle_lepine.py
- registre.js
- etape_passeport
- plan.js
- collisions_murs
- rendu.js
- dans
- double_face
- mat_fond_peint
- oeuvre_json
- texture_ciel
- colonne_mesh
- revue.test.js
- creerMonde
- horloge
- guidee.test.js
- navigateur.mjs

## God Nodes (most connected - your core abstractions)
1. `el()` - 63 edges
2. `monterVisite()` - 62 edges
3. `creerMonde()` - 35 edges
4. `pageCinematique()` - 32 edges
5. `pageCasino()` - 30 edges
6. `creerPlan()` - 25 edges
7. `pagePari()` - 24 edges
8. `animationsReduites()` - 22 edges
9. `afficher()` - 21 edges
10. `construire()` - 20 edges

## Surprising Connections (you probably didn't know these)
- `finir()` --indirect_call--> `observer()`  [INFERRED]
  site/src/defis/casino/page.js → site/src/trois/visite.js
- `afficherPanneau()` --indirect_call--> `panneau()`  [INFERRED]
  site/src/defis/p2p/compagnon.js → site/src/trois/salle-remplacement.js
- `repliquer()` --indirect_call--> `repondre()`  [INFERRED]
  site/src/ui/plan.js → site/src/defis/pari/page.js
- `demarrer3d()` --indirect_call--> `toile()`  [INFERRED]
  site/src/ui/cinematique.js → site/src/trois/eclairage.js
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/salles/registre.js

## Import Cycles
- None detected.

## Communities (67 total, 9 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.13
Nodes (29): SALLES_PLACEES, accueillir(), afficher(), chrono, contexteCommun(), enJeu(), fiche, hubert (+21 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.06
Nodes (18): _arn(), bibliotheque(), boiserie(), bvh_monde(), _crispr(), etape_architecture(), etape_decor(), etape_lumieres() (+10 more)

### Community 2 - "plan-monde.js"
Cohesion: 0.17
Nodes (23): COQUE, dansSalle(), DEPART_HALL, ENTREES, FACE_NEF, FACE_SALLE, GABARIT, HAUTEUR_HALL (+15 more)

### Community 3 - "web.py"
Cohesion: 0.07
Nodes (24): appliquer_tuiles(), basse_resolution_textes(), _charger(), collision(), convertir_en_mesh(), _ecrire(), exporter_glb(), grouper() (+16 more)

### Community 4 - "kit.py"
Cohesion: 0.07
Nodes (31): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+23 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.06
Nodes (19): _clip(), _cou(), _dist_cou(), etape_comete(), falaises(), etape_lumieres(), etape_philae(), P() (+11 more)

### Community 6 - "preparer-images.mjs"
Cohesion: 0.13
Nodes (21): trouverNavigateur(), rangIteration(), dataUrl(), empreinte(), encoder(), fichierManifeste, force, generer() (+13 more)

### Community 7 - "creerHubert"
Cohesion: 0.18
Nodes (18): hibou(), URL_LOGO, creerHubert(), boutonsPour(), dessiner(), ouvrir(), remplir(), ecrire() (+10 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.06
Nodes (20): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), _chenilles(), ecrire_json(), _enzyme(), etape_architecture() (+12 more)

### Community 9 - "donnees.js"
Cohesion: 0.35
Nodes (17): champ(), cle(), enListe(), estObjet(), estZEnHaut(), fusionnerOeuvres(), idCourt(), lireCouleur() (+9 more)

### Community 10 - "monterVisite"
Cohesion: 0.10
Nodes (32): placeExamen(), creerCorps(), mouvementReduit(), creerOmbreContact(), horsVisite(), idDe(), indiceDe(), monterVisite() (+24 more)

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
Nodes (18): controles(), creux(), dist_seg(), ecrire_json(), etape_architecture(), etape_lumieres(), etape_materiaux(), etape_mobilier() (+10 more)

### Community 15 - "image-ndi.yml"
Cohesion: 0.10
Nodes (20): concurrency, cancel-in-progress, group, GHCR_TOKEN, jobs, publier, name, on (+12 more)

### Community 16 - "compagnon.js"
Cohesion: 0.07
Nodes (60): trystero, vite, devDependencies, vite@^8.4.1, name, private, scripts, build (+52 more)

### Community 17 - "cinematique.test.js"
Cohesion: 0.17
Nodes (26): creerMolette(), glissement(), touche(), TOUCHES, borner(), construireEtapes(), periode(), pointsCles() (+18 more)

### Community 18 - "commun.py"
Cohesion: 0.14
Nodes (6): _bruit(), ciel_zenithal(), pans_coupes(), paroi_rocheuse(), spec(), suspensions()

### Community 19 - "salle-remplacement.js"
Cohesion: 0.12
Nodes (31): boite(), cylindre(), FORMES, lumineux(), maille(), mat(), tige(), verre() (+23 more)

### Community 21 - "casino/page.js"
Cohesion: 0.06
Nodes (83): CARTE_QUANTIQUE, chancesBandit(), conseilIA(), dureeChute(), ecrireSolde(), effondrer(), FENETRE_CHANGEMENT, GAINS_BANDIT (+75 more)

### Community 22 - "hubert_hibou.py"
Cohesion: 0.07
Nodes (34): aigrettes_et_bec(), aile(), bec_et_serres(), bezier(), construire(), corps(), couronne(), cuisson() (+26 more)

### Community 23 - "chargement.test.js"
Cohesion: 0.27
Nodes (8): DELAI_BOUTON, DELAI_MAX, etatChargement(), lancerVisite(), creerEcranChargement(), actualiser(), depart, etat()

### Community 24 - "camera3d.js"
Cohesion: 0.20
Nodes (19): borne(), creerCamera3d(), aller(), poser(), projeter(), redimensionner(), surPlace(), vueHall() (+11 more)

### Community 25 - "prisme"
Cohesion: 0.10
Nodes (14): arc_pt(), _boite_bm(), contour_arc(), croisee(), fenetre(), murs_de_bout(), panorama(), percer_fenetres() (+6 more)

### Community 26 - "chargeur.test.js"
Cohesion: 0.29
Nodes (7): camera, renderer, salle, { scene }, chargerDonnees(), chargerGlb(), telecharger()

### Community 27 - "el"
Cohesion: 0.18
Nodes (23): cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal(), etatResultat() (+15 more)

### Community 29 - "coupole"
Cohesion: 0.22
Nodes (4): construire(), coupole(), fenetres(), _paroi()

### Community 30 - "salle_casino.py"
Cohesion: 0.10
Nodes (14): lin(), bandit(), blackjack(), cartes_ia(), decor(), _ecran_texte(), go(), materiaux() (+6 more)

### Community 31 - "repere_mur"
Cohesion: 0.22
Nodes (5): arcades(), _poser(), repere_mur(), rideaux(), vitrine_murale()

### Community 32 - "hall.py"
Cohesion: 0.09
Nodes (32): ascenseur(), balayage_bm(), balustrade(), balustre_mesh(), boussoles(), bx(), collisions(), colonnades() (+24 more)

### Community 33 - "salle_type.py"
Cohesion: 0.13
Nodes (13): get(), main(), telecharger_hdri(), telecharger_textures(), _architecture(), _cameras(), _chemins(), construire() (+5 more)

### Community 34 - "creerPlan"
Cohesion: 0.25
Nodes (18): fleche(), borner(), creerPlan(), arreterFrappe(), avancer(), dire(), ecrire(), indiquer() (+10 more)

### Community 35 - "monde.js"
Cohesion: 0.11
Nodes (18): DISPOSITION, FICHIERS_HALL, hallCompatible(), AMBIANCE_HALL, AMBIANCE_PROVISOIRE, bloc(), construireHall(), chargerHall() (+10 more)

### Community 36 - "math"
Cohesion: 0.13
Nodes (11): _finir_mesh(), galet(), tour(), accord(), decor(), encyclopedie(), higgs(), replantation() (+3 more)

### Community 37 - "visite.js"
Cohesion: 0.38
Nodes (8): amortir(), amortirSansTraverser(), facteur(), RAIDEURS, eveilsVus, placerCamera(), SALLES_PLACEES, TOUCHES

### Community 38 - "el"
Cohesion: 0.14
Nodes (23): ORDRE_SALLES, pageMenu(), pageAccueil(), planNef(), svg(), liste(), boutonAnimations(), el() (+15 more)

### Community 39 - "eveil.js"
Cohesion: 0.11
Nodes (29): ambianceDe(), creerAmbiance(), definirAmbiance(), JOUR, lisse(), NUIT, cle(), CLES (+21 more)

### Community 40 - "scene.js"
Cohesion: 0.19
Nodes (15): salleAuGabarit(), boiteDe(), boites, deplacer(), enveloppeConvexe(), repousser(), analyser(), collisionsDe() (+7 more)

### Community 41 - "deplacement.js"
Cohesion: 0.22
Nodes (9): avancerCorps(), obstaclesA(), REGLAGES, SOLS_VIDES, creerSols(), MARCHE_MAX, PENTE_MIN, simuler() (+1 more)

### Community 42 - "chapiteau"
Cohesion: 0.29
Nodes (3): chapiteau(), _retirer(), retirer_plafond()

### Community 43 - "hubert3d.js"
Cohesion: 0.15
Nodes (23): ARRIVEE, cibleSuivi(), DISTANCE_SAUT, ecartAngle(), lacetVers(), PLACE, vol(), aileGeometrie() (+15 more)

### Community 44 - "personnage_statue.py"
Cohesion: 0.07
Nodes (30): anneau(), catmull(), cheveux(), construire(), garder(), corps_sculpte(), couronne(), cuisson() (+22 more)

### Community 45 - "voute_berceau"
Cohesion: 0.50
Nodes (3): voute_berceau(), point(), z_de()

### Community 46 - "bmesh"
Cohesion: 0.16
Nodes (18): _coussin_empreinte(), etape_lien(), _marqueur(), appliquer(), boite(), _bulle(), cyl(), ellipsoides_union() (+10 more)

### Community 48 - "trajet.js"
Cohesion: 0.25
Nodes (13): distance(), itineraire(), lisser(), longueur(), melange(), parLaNef(), passage(), point() (+5 more)

### Community 49 - "personnage.js"
Cohesion: 0.27
Nodes (8): three, dependencies, three@^0.187.0, trystero@0.27.0, chargerPersonnage(), CLIPS, estStatue(), urlTenue()

### Community 50 - "salle_lepine.py"
Cohesion: 0.11
Nodes (8): brique(), chat(), chaussettes(), decor(), fusee(), helicoptere(), parapluie(), telephone()

### Community 51 - "registre.js"
Cohesion: 0.18
Nodes (12): CASINO_FUTUR, COLLECTIFS, CONCOURS_LEPINE, reel(), SALLE_FORTE, SAVANTS_FOUS, enSoulignes(), fichiers() (+4 more)

### Community 52 - "etape_passeport"
Cohesion: 0.14
Nodes (7): cercle(), etape_passeport(), etape_porte_coffre(), _lasers(), revol(), _vitre_brisee(), _vitrine()

### Community 53 - "plan.js"
Cohesion: 0.25
Nodes (11): ans(), ecart(), phrases(), PRESENT, questions(), repliques(), MENTION_FICTION, MENTION_REEL (+3 more)

### Community 55 - "rendu.js"
Cohesion: 0.33
Nodes (8): creerRendu(), construire(), surveiller(), ORDRE, preferenceQualite(), qualiteAuto(), QUALITES, qualiteValide()

### Community 61 - "colonne_mesh"
Cohesion: 0.19
Nodes (6): banc_meshes(), colonne_mesh(), lampadaire_mesh(), revolution(), spirale(), tube_bm()

### Community 62 - "revue.test.js"
Cohesion: 0.24
Nodes (6): destination, site, source, synchroniser(), trouver(), muet

### Community 63 - "creerMonde"
Cohesion: 0.27
Nodes (13): creerMonde(), charger(), installerLumieres(), ombresDeContact(), preparerSalle(), rafraichirOmbres(), reglerOmbres(), suivre() (+5 more)

### Community 64 - "horloge"
Cohesion: 0.24
Nodes (8): corniche_ornee(), engrenages(), finir(), horloge(), anneau_plat(), cercle(), objet(), plaque_bm()

### Community 65 - "guidee.test.js"
Cohesion: 0.39
Nodes (6): choisirRendus(), dossiersPossibles(), enSoulignes(), lireAlternatives(), nomsPlan(), hasards

### Community 66 - "navigateur.mjs"
Cohesion: 0.32
Nodes (4): CANDIDATS, dodo(), ouvrirNavigateur(), fermer()

## Knowledge Gaps
- **9 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `three` connect `personnage.js` to `monde.js`, `visite.js`, `eveil.js`, `scene.js`, `hubert3d.js`, `eclairage.js`, `compagnon.js`, `salle-remplacement.js`, `rendu.js`, `camera3d.js`, `chargeur.test.js`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `monterVisite()` (e.g. with `allerA()` and `allerVersOeuvre()`) actually correct?**
  _`monterVisite()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `main.js` be split into smaller, more focused modules?**
  _Cohesion score 0.1310483870967742 - nodes in this community are weakly interconnected._
- **Why does `monterVisite()` connect `monterVisite` to `plan-monde.js`, `visite.js`, `eveil.js`, `scene.js`, `deplacement.js`, `hubert3d.js`, `trajet.js`, `personnage.js`, `rendu.js`, `chargement.test.js`, `camera3d.js`, `creerMonde`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06342780026990553 - nodes in this community are weakly interconnected._
- **Why does `el()` connect `el` to `creerPlan`, `creerHubert`, `compagnon.js`, `cinematique.test.js`, `casino/page.js`, `plan.js`, `chargement.test.js`, `el`?**
  _High betweenness centrality (0.011) - this node is a cross-community bridge._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.0666049953746531 - nodes in this community are weakly interconnected._