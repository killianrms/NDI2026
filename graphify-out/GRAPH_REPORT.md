# Graph Report - NDI2026  (2026-12-04)

## Corpus Check
- 118 files · ~156,695 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 8 file(s) not represented in the graph (top: (none) 6, .toml 1, .css 1)

## Summary
- 1459 nodes · 3537 edges · 62 communities (50 shown, 12 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 142 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `0e47975e`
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
- pari/page.js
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
- visite.js
- accueil.js
- eveil.js
- scene.js
- deplacement.js
- chapiteau
- hubert3d.js
- personnage_statue.py
- voute_berceau
- etape_philae
- cartel_mural
- trajet.js
- personnage.js
- etape_comete
- etape_rosetta
- mat_roche
- etape_trajectoire
- collisions_murs
- rendu.js
- dans
- double_face
- mat_fond_peint
- oeuvre_json
- texture_ciel
- el

## God Nodes (most connected - your core abstractions)
1. `monterVisite()` - 62 edges
2. `el()` - 57 edges
3. `creerMonde()` - 35 edges
4. `pageCinematique()` - 32 edges
5. `pageCasino()` - 25 edges
6. `pagePari()` - 22 edges
7. `afficher()` - 21 edges
8. `construire()` - 20 edges
9. `animationsReduites()` - 19 edges
10. `construire()` - 18 edges

## Surprising Connections (you probably didn't know these)
- `finir()` --indirect_call--> `observer()`  [INFERRED]
  site/src/defis/casino/page.js → site/src/trois/visite.js
- `finir()` --indirect_call--> `tirer()`  [INFERRED]
  site/src/defis/casino/page.js → site/src/defis/pari/logique.js
- `afficherPanneau()` --indirect_call--> `panneau()`  [INFERRED]
  site/src/defis/p2p/compagnon.js → site/src/trois/salle-remplacement.js
- `placerCamera()` --indirect_call--> `ecart()`  [INFERRED]
  site/src/trois/visite.js → site/src/mascotte/dialogue.js
- `SALLES_PLACEES` --calls--> `trouverSalle()`  [EXTRACTED]
  site/src/trois/visite.js → site/src/salles/registre.js

## Import Cycles
- None detected.

## Communities (62 total, 12 thin omitted)

### Community 0 - "main.js"
Cohesion: 0.13
Nodes (27): SALLES_PLACEES, accueillir(), afficher(), chrono, contexteCommun(), fiche, hubert, JEUX (+19 more)

### Community 1 - "salle_savants.py"
Cohesion: 0.10
Nodes (24): appliquer(), bibliotheque(), boiserie(), boite(), _bulle(), bvh_monde(), cyl(), ellipsoides_union() (+16 more)

### Community 2 - "plan-monde.js"
Cohesion: 0.17
Nodes (24): COQUE, dansSalle(), DEPART_HALL, DISPOSITION, ENTREES, FACE_NEF, FACE_SALLE, FICHIERS_HALL (+16 more)

### Community 3 - "web.py"
Cohesion: 0.06
Nodes (27): appliquer_tuiles(), basse_resolution_textes(), _charger(), collision(), convertir_en_mesh(), _ecrire(), grouper(), lin() (+19 more)

### Community 4 - "kit.py"
Cohesion: 0.07
Nodes (31): banc(), piece(), boite(), camera(), cartel_lutrin(), ligne(), collection(), construire_salle() (+23 more)

### Community 5 - "salle_2014.py"
Cohesion: 0.18
Nodes (6): _dist_cou(), etape_lumieres(), etape_mobilier(), etape_rochers(), etape_support(), _rocher()

### Community 6 - "preparer-images.mjs"
Cohesion: 0.05
Nodes (48): destination, site, source, synchroniser(), trouver(), CANDIDATS, dodo(), ouvrirNavigateur() (+40 more)

### Community 7 - "creerHubert"
Cohesion: 0.16
Nodes (20): surveillerChrono(), hibou(), URL_LOGO, creerHubert(), boutonsPour(), dessiner(), ouvrir(), remplir() (+12 more)

### Community 8 - "salle_hasards.py"
Cohesion: 0.06
Nodes (20): agrandir(), _boite_petri(), _bouteille_mangee(), _champ_morsures(), _chenilles(), ecrire_json(), _enzyme(), etape_architecture() (+12 more)

### Community 9 - "donnees.js"
Cohesion: 0.32
Nodes (18): champ(), cle(), enListe(), estObjet(), estZEnHaut(), fusionnerOeuvres(), idCourt(), lireCouleur() (+10 more)

### Community 10 - "monterVisite"
Cohesion: 0.11
Nodes (33): creerCorps(), marquerVu(), mouvementReduit(), indiceDe(), lancerVisite(), monterVisite(), allerA(), allerVersOeuvre() (+25 more)

### Community 11 - "affichage.js"
Cohesion: 0.33
Nodes (10): creerChrono(), battre(), lirePreference(), annonce(), calculerFin(), formater(), HEURE_FIN, lireParametre() (+2 more)

### Community 12 - "eclairage.js"
Cohesion: 0.13
Nodes (23): AMBRE, borne(), creerBillboards(), creerEclairage(), ajouterFlaque(), ajouterLampe(), ajouterRayon(), lampePres() (+15 more)

### Community 13 - "os"
Cohesion: 0.06
Nodes (19): lin(), args(), cameras(), lumieres_interieures(), main(), monde(), rendre(), vestibules() (+11 more)

### Community 14 - "salle_forte.py"
Cohesion: 0.06
Nodes (25): cercle(), controles(), _coussin_empreinte(), creux(), dist_seg(), etape_architecture(), etape_lien(), etape_lumieres() (+17 more)

### Community 15 - "image-ndi.yml"
Cohesion: 0.10
Nodes (20): concurrency, cancel-in-progress, group, GHCR_TOKEN, jobs, publier, name, on (+12 more)

### Community 16 - "compagnon.js"
Cohesion: 0.13
Nodes (38): abonnes, afficherPanneau(), ajouterLigne(), arreter(), demarrer(), ecouter(), envoyer(), etat() (+30 more)

### Community 17 - "cinematique.test.js"
Cohesion: 0.16
Nodes (26): creerMolette(), glissement(), touche(), TOUCHES, borner(), construireEtapes(), periode(), pointsCles() (+18 more)

### Community 18 - "commun.py"
Cohesion: 0.14
Nodes (6): _bruit(), ciel_zenithal(), pans_coupes(), paroi_rocheuse(), spec(), suspensions()

### Community 19 - "salle-remplacement.js"
Cohesion: 0.06
Nodes (52): three, trystero, vite, dependencies, three@^0.187.0, trystero@0.27.0, devDependencies, vite@^8.4.1 (+44 more)

### Community 21 - "casino/page.js"
Cohesion: 0.10
Nodes (47): CARTE_QUANTIQUE, chancesBandit(), conseilIA(), dureeChute(), ecrireSolde(), effondrer(), FENETRE_CHANGEMENT, GAINS_BANDIT (+39 more)

### Community 22 - "hubert_hibou.py"
Cohesion: 0.08
Nodes (31): aigrettes_et_bec(), aile(), bec_et_serres(), bezier(), construire(), corps(), couronne(), cuisson() (+23 more)

### Community 23 - "chargement.test.js"
Cohesion: 0.36
Nodes (7): DELAI_BOUTON, DELAI_MAX, etatChargement(), creerEcranChargement(), actualiser(), depart, etat()

### Community 24 - "camera3d.js"
Cohesion: 0.19
Nodes (18): borne(), creerCamera3d(), aller(), poser(), projeter(), redimensionner(), surPlace(), vueHall() (+10 more)

### Community 25 - "pari/page.js"
Cohesion: 0.16
Nodes (31): annonceCroupier(), avisCroupier(), bilanParSalle(), cartes(), CHANCE_BLUFF, chanceJuste(), cle(), cote() (+23 more)

### Community 26 - "chargeur.test.js"
Cohesion: 0.23
Nodes (8): camera, renderer, salle, { scene }, chargerDonnees(), chargerGlb(), telecharger(), salle

### Community 27 - "el"
Cohesion: 0.24
Nodes (15): cleDecouverte(), cleStockage(), comparer(), consigner(), DECISIONS, derniereDecision(), ecrireJournal(), etatResultat() (+7 more)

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
Cohesion: 0.07
Nodes (43): arc_pt(), ascenseur(), balustrade(), balustre_mesh(), _boite_bm(), boussoles(), bx(), collisions() (+35 more)

### Community 33 - "salle_type.py"
Cohesion: 0.09
Nodes (22): exporter_glb(), main(), get(), main(), mat_panorama(), telecharger_hdri(), rendre(), rendre() (+14 more)

### Community 34 - "plan.js"
Cohesion: 0.16
Nodes (24): ans(), ecart(), phrases(), PRESENT, questions(), repliques(), MENTION_FICTION, MENTION_REEL (+16 more)

### Community 35 - "monde.js"
Cohesion: 0.15
Nodes (31): hallCompatible(), obstaclesA(), AMBIANCE_HALL, AMBIANCE_PROVISOIRE, bloc(), construireHall(), creerMonde(), charger() (+23 more)

### Community 36 - "math"
Cohesion: 0.05
Nodes (27): _finir_mesh(), galet(), tour(), colonne_mesh(), lampadaire(), lampadaire_mesh(), profil_globe(), revolution() (+19 more)

### Community 37 - "visite.js"
Cohesion: 0.26
Nodes (10): amortir(), amortirSansTraverser(), facteur(), RAIDEURS, creerOmbreContact(), eveilsVus, horsVisite(), idDe() (+2 more)

### Community 38 - "accueil.js"
Cohesion: 0.30
Nodes (8): ORDRE_SALLES, pageMenu(), pageAccueil(), planNef(), svg(), chargerManifeste(), repertoire(), vitrines()

### Community 39 - "eveil.js"
Cohesion: 0.12
Nodes (26): ambianceDe(), creerAmbiance(), definirAmbiance(), JOUR, lisse(), NUIT, cle(), CLES (+18 more)

### Community 40 - "scene.js"
Cohesion: 0.29
Nodes (11): salleAuGabarit(), enveloppeConvexe(), lumieresDe(), analyser(), collisionsDe(), construireScene(), creerLumiere(), eclairer() (+3 more)

### Community 41 - "deplacement.js"
Cohesion: 0.13
Nodes (14): boiteDe(), boites, deplacer(), repousser(), avancerCorps(), REGLAGES, SOLS_VIDES, creerSols() (+6 more)

### Community 42 - "chapiteau"
Cohesion: 0.29
Nodes (3): chapiteau(), _retirer(), retirer_plafond()

### Community 43 - "hubert3d.js"
Cohesion: 0.15
Nodes (24): ARRIVEE, cibleSuivi(), DISTANCE_SAUT, ecartAngle(), lacetVers(), PLACE, placeExamen(), vol() (+16 more)

### Community 44 - "personnage_statue.py"
Cohesion: 0.07
Nodes (29): anneau(), catmull(), cheveux(), construire(), garder(), corps_sculpte(), couronne(), cuisson() (+21 more)

### Community 45 - "voute_berceau"
Cohesion: 0.50
Nodes (3): voute_berceau(), point(), z_de()

### Community 46 - "etape_philae"
Cohesion: 0.29
Nodes (5): _clip(), etape_philae(), P(), panneau(), prisme()

### Community 48 - "trajet.js"
Cohesion: 0.26
Nodes (12): distance(), itineraire(), lisser(), longueur(), melange(), parLaNef(), passage(), point() (+4 more)

### Community 49 - "personnage.js"
Cohesion: 0.52
Nodes (4): chargerPersonnage(), CLIPS, estStatue(), urlTenue()

### Community 50 - "etape_comete"
Cohesion: 0.33
Nodes (5): _cou(), etape_comete(), falaises(), _lisse(), _lobe()

### Community 55 - "rendu.js"
Cohesion: 0.33
Nodes (8): creerRendu(), construire(), surveiller(), ORDRE, preferenceQualite(), qualiteAuto(), QUALITES, qualiteValide()

### Community 61 - "el"
Cohesion: 0.31
Nodes (14): el(), pageEnquete(), afficherEtapes(), afficherJournal(), afficherResultat(), comparaison(), formulaire(), ligneEtape() (+6 more)

## Knowledge Gaps
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `monterVisite()` connect `monterVisite` to `plan-monde.js`, `monde.js`, `visite.js`, `eveil.js`, `deplacement.js`, `hubert3d.js`, `trajet.js`, `personnage.js`, `rendu.js`, `camera3d.js`?**
  _High betweenness centrality (0.027) - this node is a cross-community bridge._
- **Are the 6 inferred relationships involving `monterVisite()` (e.g. with `allerA()` and `allerVersOeuvre()`) actually correct?**
  _`monterVisite()` has 6 INFERRED edges - model-reasoned connections that need verification._
- **Should `main.js` be split into smaller, more focused modules?**
  _Cohesion score 0.13306451612903225 - nodes in this community are weakly interconnected._
- **Why does `three` connect `salle-remplacement.js` to `monde.js`, `visite.js`, `eveil.js`, `scene.js`, `hubert3d.js`, `eclairage.js`, `personnage.js`, `rendu.js`, `camera3d.js`, `chargeur.test.js`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **Should `salle_savants.py` be split into smaller, more focused modules?**
  _Cohesion score 0.09523809523809523 - nodes in this community are weakly interconnected._
- **Why does `el()` connect `el` to `main.js`, `plan.js`, `accueil.js`, `creerHubert`, `compagnon.js`, `cinematique.test.js`, `casino/page.js`, `chargement.test.js`, `pari/page.js`, `el`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `web.py` be split into smaller, more focused modules?**
  _Cohesion score 0.058001397624039136 - nodes in this community are weakly interconnected._