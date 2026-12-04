# Musée des réussites de l'Humanité

Nuit de l'Info 2026. Un musée virtuel en 3D, de 2006 à 2046, visité depuis une nef de verre : six salles, 36 œuvres.
Chaque œuvre est annoncée soit comme « Fait réel » (avec sa source), soit comme « Découverte imaginée ».

- **Site en ligne** : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/
- **Code** : https://github.com/killianrms/NDI2026

## Ce qu'on peut faire

- **Visite libre en 3D** : on incarne une statue de marbre qui s'éveille à la tombée de la nuit et descend de son socle.
- **Hubert**, la chouette de marbre, suit le visiteur et raconte les œuvres dans un dialogue à choix quand on clique dessus (ou touche H).
- **Visite cinématique** accessible (`#/visite`), avec images fixes de repli, clavier et lecteur d'écran.
- **Visite à plusieurs** en pair à pair (`#/ensemble`).
- **Jeux** : Cyber Escape Challenge, casino à jetons fictifs, « Fait réel ou imaginé ? », enquête sur les données.

## Les défis

| Défi | Où le voir | Ce que nous avons fait |
|---|---|---|
| Cyber Escape Challenge (Aman Technologies) | `#/jeux/cyber`, Salle Forte | Mission en trois énigmes (hameçonnage, journal de badges, signature rejouée), chacune vérifiable. |
| Data Detective (BGH Experts & Conseils) | `#/enquete/hasards-heureux` | Un total faux (5 au lieu de 4) : fiches sources et règle visibles, calcul rejoué, correction acceptée ou anomalie signalée avec motif, journal consultable. |
| Débranchez le serveur ! (AXOPEN) | `#/ensemble` | Salons de 6 personnes entre navigateurs, avatars visibles en 3D, discussion. Détails ci-dessous. |
| All in sur l'expérience utilisateur (CGI) | `#/jeux/pari`, `#/jeux/casino` | « Fait réel ou imaginé ? » : la maison apprend vos faiblesses (modèle bêta), un croupier bayésien donne son avis et bluffe parfois. Quatre machines aux chances affichées. Aucun argent réel. |
| Mascotte d'antan (CESI Arras) | partout | Hubert : réagit au contexte, aide utile, réduction, silence, fréquence mémorisée, clavier, mouvement réduit, et un « mode Clippy » pour comparer. |

## Cyber Escape Challenge : mode d'emploi

Accès : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/jeux/cyber (ou depuis les œuvres de la Salle Forte, touche **E**).
Mission : retrouver le Lien Neuronal 1 volé en trouvant les trois failles empruntées par le voleur.
Chaque énigme se vérifie à part ; à la fin le coffre se rouvre et les trois leçons s'affichent.

| Énigme | Catégorie | Ce que fait le joueur |
|---|---|---|
| Le courriel piégé | web et ingénierie sociale | repère les pièges d'un hameçonnage |
| Le code deviné | investigation numérique | lit un journal de badges et reconnaît l'attaque |
| CVE-2044-0420 (imaginée) | cryptographie | repère la transaction qui rejoue une signature |

## Data Detective : mode d'emploi

Accès : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/enquete/hasards-heureux

1. Le total des découvertes de la salle affiche 5.
2. Consulter les fiches sources et la règle de calcul.
3. Rejouer le calcul fiche par fiche : une fiche recopiée est comptée deux fois.
4. Comparer le résultat initial (5) et le résultat corrigé (4).
5. Accepter la correction, ou laisser l'anomalie à vérifier avec un motif obligatoire.
6. Le journal des décisions (date, choix, motif, valeurs) reste consultable sur l'appareil ; les fiches ne sont jamais modifiées.

**Où trouver le contrôle** : sur cette page (aussi par le lien « Mener l’enquête sur ce résultat » de la salle Les Hasards Heureux).
**Rejouer le cas** : « Rejouer le calcul » pas à pas ou « Tout afficher », puis « Recommencer le calcul ». Pour repartir de zéro (journal vide), ouvrir la page en navigation privée.

### Trois captures

![Résultat à vérifier : 5, avec les fiches sources et la règle](docs/data-detective/1-resultat.png)
*1. Le résultat : 5 découvertes, « Non vérifié », avec les fiches sources et la règle.*

![Calcul rejoué : la fiche F-05 est un doublon de F-04](docs/data-detective/2-incoherence.png)
*2. L’incohérence : en rejouant le calcul, la fiche F-05 répète F-04 ; 5 devient 4.*

![Journal : correction acceptée avec date et motif](docs/data-detective/3-decision.png)
*3. La décision enregistrée : correction acceptée, datée, avec son motif.*

## Défi CESI : Mascotte

**Concept.** Hubert, chouette de marbre originale revenue de 2046, guide le musée : il vole près du visiteur,
aide selon le contexte et se tait quand on le veut. Texte seul, sans son ni service externe.

**Important : Hubert est discret par défaut** (réduit et silencieux, il ne parle que si on clique sur lui).
Pour voir ses interventions spontanées : bouton hibou à droite de l’écran (ou touche **H**), « Réglages d’Hubert »,
**décocher « Silence »**.

**Scénario de 3 minutes** (après avoir décoché « Silence ») :

| # | Situation | Comment la reproduire | Réaction |
|---|---|---|---|
| 1 | Tâche principale : visiter et examiner une œuvre | ouvrir https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/?eveil=0#/3d/hasards-heureux , attendre le chargement, appuyer sur **E** devant une œuvre, puis cliquer sur Hubert | il se place sans cacher le cartel et explique l’œuvre dans un dialogue à choix |
| 2 | Blocage | en visite 3D, avancer (**Z** ou **W**) contre un mur et continuer | « Il y a un obstacle devant vous » et propose de vous dégager (pastille « ! » s’il est réduit) |
| 3 | Inactivité | ne rien toucher environ 30 secondes en visite 3D | propose de conduire devant une œuvre |
| 4 | Anomalie dans les données | ouvrir https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/visite/hasards-heureux | signale un souvenir qui se brouille et ouvre l’enquête |
| 5 | Accueil | ouvrir https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/ puis Hubert | conseille un mode de visite adapté à l’appareil |

**Contrôle de l’intrusion** (panneau d’Hubert) : « Réduire » (ou Échap), case « Silence », liste « Fréquence »
(souvent, parfois, rarement). Silence et fréquence sont mémorisés (`localStorage`) : recharger la page pour le vérifier,
puis rappeler Hubert avec **H** ou son bouton. À chaque chargement il revient replié.

**Bonus mode Clippy** : « Fréquence » puis « Mode Clippy (insistant, pour comparer) ». Il s’ouvre d’office,
ignore le silence et relance toutes les 20 secondes ; « Revenir au réglage sobre » l’arrête.

**Accessibilité** : tout au clavier, jamais de prise de focus spontanée, compréhensible sans son, `prefers-reduced-motion` respecté.

## All in sur l'expérience utilisateur : guide du jury

### Où trouver la fonctionnalité et comment l'utiliser

#### « Fait réel ou imaginé ? » (fonctionnalité principale)

Accès direct : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/jeux/pari
Aussi depuis l'accueil, le Casino du Futur et la fiche de chaque œuvre.

1. Une carte tirée parmi les 36 œuvres du musée montre seulement son titre et sa salle.
2. Choisissez votre mise en jetons fictifs.
3. Si vous hésitez, demandez l'avis du croupier IA (2 jetons).
4. Pariez « fait réel » ou « découverte imaginée ».
5. La carte se retourne : réponse, année, cartel, source pour les faits réels, lien vers l'œuvre dans sa salle.
6. « Carte suivante ». Le tableau « Ce que la maison sait de vous » montre ce qu'elle a appris ; un bouton l'efface.

#### Les quatre machines du casino

Accès : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/jeux/casino
Bandit manchot solaire, roulette climatique, pile ou face martien, blackjack quantique.

#### Dans le musée en 3D

Entrez dans le Casino du Futur, approchez d'une machine, appuyez sur **E**, puis sur son bouton
(« Tirer le levier de cette machine », « S'asseoir à cette table »…). Le jeu s'ouvre par-dessus la salle ;
**Échap** ramène devant la machine.

### Mécaniques casino retenues et valeur apportée

- **Mécaniques** : pari avec mise, cote variable et marge de la maison, jetons, cartes, bluff, probabilités.
- **Valeur** : le jeu apprend à distinguer les réussites réelles (avec leur source) des projections, ce qui est le
  propos même du musée. Chaque manche renvoie vers l'œuvre : on parie, on vérifie, on va voir.
- **Hasard montré, pas caché** : les chances et le retour moyen des machines sont affichés.
  La cote de la table est juste au regard de vos chances estimées, moins 10 % de marge.
- **Aucun argent réel, aucun achat** : 100 jetons fictifs au départ, rechargeables, mémorisés sur l'appareil.
- **Accessibilité** : jeux jouables au clavier, annonces pour lecteur d'écran, animations coupées si l'on réduit les animations.

### Comment l'IA intervient

Tous les algorithmes sont écrits par nous en JavaScript et tournent **dans le navigateur** :
aucun service externe, aucune clé d'API, aucune donnée envoyée.

| Rôle | Algorithme | Fichier |
|---|---|---|
| Le croupier devine la réponse | Classifieur **bayésien naïf** (lissage de Laplace) sur les mots du titre et deux indices de forme. Entraîné sur les autres œuvres, **jamais sur la carte jouée**. En validation croisée il voit juste 34 fois sur 36 ; il se trompe sur « Le boson de Higgs » et « L'Accord de Paris sur le climat ». | `site/src/defis/pari/logique.js` |
| Le croupier bluffe | Après 3 bonnes réponses d'affilée, il annonce l'inverse une fois sur 4. Le bluff est toujours révélé avec la réponse. | même fichier |
| La maison apprend de vous | **Modèle bêta** par salle et par nature : estimation de vos chances de réussir. Elle fixe la cote et tire plus souvent les cartes qui vous piègent. | même fichier |
| Conseil au blackjack quantique | Simulation de **Monte-Carlo** (3 000 parties par décision) : chances de gagner en tirant ou en restant. | `site/src/defis/casino/logique.js` |

### Références casino supplémentaires

1. **Page introuvable** : essayez https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/zero : « Rien ne va plus », la bille est tombée sur le zéro.
2. **Le Casino du Futur**, une des six salles du musée, avec sa moquette à carreaux et ses néons.
3. **Le Bandit Manchot Solaire** (2028), jouable.
4. **La Roulette Climatique** (2035), jouable.
5. **Le Blackjack Quantique** (2042), jouable, avec sa carte à la fois dix et as.
6. **Le Pile ou Face Martien** (2046), jouable : la pesanteur de Mars laisse le temps de changer d'avis.
7. **Le Poker Transparent** (2031), exposé, qui mène à la table « Fait réel ou imaginé ? ».
8. **Trois faits réels** de machines gagnant à des jeux : le jeu télévisé (2011), le go (2016), le poker (2017).
9. **Jetons communs** à toutes les tables, avec jetons qui montent vers le solde.
10. **« Fait réel ou imaginé ? Parier »** proposé par Hubert, la chouette-guide, devant les œuvres.

Référence au thème : le casino parie sur les réussites de l'Humanité, passées et à venir.

## Débranchez le serveur : nos choix pour le pair à pair

| Choix | Pourquoi |
|---|---|
| WebRTC | seul moyen standard de relier deux navigateurs directement, sans extension ni installation |
| Trystero 0.27.0 (MIT) | gère la présentation des pairs et les salons sans serveur à écrire |
| Signalisation par relais Nostr publics | gratuits et déjà en ligne ; l'offre de connexion est chiffrée avec le code du salon |
| Salon identifié par un code facile à dicter | pas de compte ; on invite à voix haute ou par un lien |
| Aucune identité conservée côté réseau | une identité neuve par onglet |
| Historique en `localStorage` (200 messages par salon) | quelques kilo-octets de texte : IndexedDB ou OPFS n'étaient pas nécessaires |
| 6 personnes au plus | chaque navigateur se relie à tous les autres : au-delà, le maillage coûte trop |
| Données reçues toujours validées | un pair n'est pas digne de confiance : longueurs bornées, texte jamais interprété comme du HTML |
| Chargement à la demande | un visiteur seul ne télécharge pas la bibliothèque |
| Chemin de secours chiffré | certains réseaux (Wi-Fi d'école, pare-feu) bloquent la liaison directe |

Ce qui est partagé : position et avatar en 3D, salle ou page consultée, messages. Code : `site/src/defis/p2p/` et `site/src/trois/compagnons3d.js`.

### Ce qui transite où

Le site est entièrement statique : **nous n'écrivons et n'hébergeons aucun back-end**.

Accès : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/ensemble. Une personne ouvre un salon et donne le code (ou le lien) ; l'autre le saisit.
En visite 3D, les compagnons se voient avec leur pseudo ; le panneau « Compagnons » permet de rejoindre, suivre et discuter.

| Composant | Rôle | Justification |
|---|---|---|
| Hébergement statique (nginx) | sert les fichiers du site | aucun échange entre visiteurs |
| WebRTC avec [Trystero](https://github.com/dmotz/trystero) | positions, lieux et messages, de navigateur à navigateur | chemin normal |
| Relais Nostr publics | signalisation, chiffrée avec le code du salon | présentation des navigateurs |
| Chemin de secours par les mêmes relais | **quand aucune liaison directe n’est établie** (échec détecté, ou personne relié directement après 3 s) : échanges chiffrés (AES-GCM, clé tirée du code par PBKDF2), événements éphémères | composant ambigu, assumé : les relais transportent alors des données qu'ils ne peuvent pas lire. Quand le blocage est détecté, le panneau l’annonce au visiteur. |
| Relais TURN (facultatif, désactivé par défaut) | réseaux très fermés | ne transmet que des paquets chiffrés |

- **Code économisé** : ni API, ni base de données, ni comptes, ni WebSocket à maintenir. La fonction tient dans `site/src/defis/p2p/`.
- **Coût d'infrastructure** : 0 € de plus que le site statique.
- **Pouvoir rendu au visiteur** : aucun compte ; la discussion reste dans le navigateur de chacun (`localStorage`) et s'efface d'un bouton.
- **Limites** : aucune modération, pas de persistance quand le salon se vide, pseudos non certifiés, relais publics parfois indisponibles.

Pour essayer sur une machine : deux onglets, `#/ensemble`, même code. Ajouter `?secours` avant le `#` force le chemin de secours.

## Lancer le projet

```sh
cd site
npm install
npm run dev      # développement
npm test         # tests
npm run build    # construit site/dist
```

Avec Docker : `docker build -t musee . && docker run -p 8080:8080 musee`.
Chaque envoi sur `main` construit l'image et la déploie (`.github/workflows/image-ndi.yml`).

## Organisation

| Dossier | Contenu |
|---|---|
| `site/` | application web (Vite, Three.js, WebGPU avec repli WebGL 2). Détail : [site/README.md](site/README.md) |
| `musee/scripts/`, `musee/kit/` | scripts Blender qui génèrent les salles, le hall et les personnages |
| `musee/web/` | modèles exportés |
| `specs/` | spécification, plan et tâches |

## Crédits et licence

Ressources tierces : textures et buste antique Poly Haven (CC0), personnages à partir de Microsoft Rocketbox (MIT). Détail : [musee/CREDITS.md](musee/CREDITS.md).
Licence du projet : [LICENSE](LICENSE).
