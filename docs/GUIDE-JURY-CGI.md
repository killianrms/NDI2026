# Guide pour le jury : « All in sur l'expérience utilisateur » (CGI)

Projet : **Musée des réussites de l'Humanité** (Nuit de l'Info 2026)

- Site : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/
- Code : https://github.com/killianrms/NDI2026

## 1. Où trouver la fonctionnalité et comment l'utiliser

### « Fait réel ou imaginé ? » (fonctionnalité principale)

Accès direct : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/jeux/pari
Aussi depuis l'accueil, le Casino du Futur et la fiche de chaque œuvre.

1. Une carte tirée parmi les 36 œuvres du musée montre seulement son titre et sa salle.
2. Choisissez votre mise en jetons fictifs.
3. Si vous hésitez, demandez l'avis du croupier IA (2 jetons).
4. Pariez « fait réel » ou « découverte imaginée ».
5. La carte se retourne : réponse, année, cartel, source pour les faits réels, lien vers l'œuvre dans sa salle.
6. « Carte suivante ». Le tableau « Ce que la maison sait de vous » montre ce qu'elle a appris ; un bouton l'efface.

### Les quatre machines du casino

Accès : https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/jeux/casino
Bandit manchot solaire, roulette climatique, pile ou face martien, blackjack quantique.

### Dans le musée en 3D

Entrez dans le Casino du Futur, approchez d'une machine, appuyez sur **E**, puis sur son bouton
(« Tirer le levier de cette machine », « S'asseoir à cette table »…). Le jeu s'ouvre par-dessus la salle ;
**Échap** ramène devant la machine.

## 2. Mécaniques casino retenues et valeur apportée

- **Mécaniques** : pari avec mise, cote variable et marge de la maison, jetons, cartes, bluff, probabilités.
- **Valeur** : le jeu apprend à distinguer les réussites réelles (avec leur source) des projections, ce qui est le
  propos même du musée. Chaque manche renvoie vers l'œuvre : on parie, on vérifie, on va voir.
- **Hasard montré, pas caché** : les chances et le retour moyen des machines sont affichés.
  La cote de la table est juste au regard de vos chances estimées, moins 10 % de marge.
- **Aucun argent réel, aucun achat** : 100 jetons fictifs au départ, rechargeables, mémorisés sur l'appareil.
- **Accessibilité** : jeux jouables au clavier, annonces pour lecteur d'écran, animations coupées si l'on réduit les animations.

## 3. Comment l'IA intervient

Tous les algorithmes sont écrits par nous en JavaScript et tournent **dans le navigateur** :
aucun service externe, aucune clé d'API, aucune donnée envoyée.

| Rôle | Algorithme | Fichier |
|---|---|---|
| Le croupier devine la réponse | Classifieur **bayésien naïf** (lissage de Laplace) sur les mots du titre et deux indices de forme. Entraîné sur les autres œuvres, **jamais sur la carte jouée**. En validation croisée il voit juste 34 fois sur 36 ; il se trompe sur « Le boson de Higgs » et « L'Accord de Paris sur le climat ». | `site/src/defis/pari/logique.js` |
| Le croupier bluffe | Après 3 bonnes réponses d'affilée, il annonce l'inverse une fois sur 4. Le bluff est toujours révélé avec la réponse. | même fichier |
| La maison apprend de vous | **Modèle bêta** par salle et par nature : estimation de vos chances de réussir. Elle fixe la cote et tire plus souvent les cartes qui vous piègent. | même fichier |
| Conseil au blackjack quantique | Simulation de **Monte-Carlo** (3 000 parties par décision) : chances de gagner en tirant ou en restant. | `site/src/defis/casino/logique.js` |

## 4. Références casino supplémentaires

1. **Page introuvable** : essayez https://ndi-musee-default-dotiste.ndi.doit-mtp.fr/#/zero : « Rien ne va plus », la bille est tombée sur le zéro.
2. **Le Casino du Futur**, une des six salles du musée, avec sa moquette à carreaux, ses néons et son mur de jetons.
3. **Le Bandit Manchot Solaire** (2028), jouable.
4. **La Roulette Climatique** (2035), jouable.
5. **Le Blackjack Quantique** (2042), jouable, avec sa carte à la fois dix et as.
6. **Le Pile ou Face Martien** (2046), jouable : la pesanteur de Mars laisse le temps de changer d'avis.
7. **Le Poker Transparent** (2031), exposé, qui mène à la table « Fait réel ou imaginé ? ».
8. **Trois faits réels** de machines gagnant à des jeux : le jeu télévisé (2011), le go (2016), le poker (2017).
9. **Jetons communs** à toutes les tables, avec jetons qui montent vers le solde.
10. **« Fait réel ou imaginé ? Parier »** proposé par Hubert, la chouette-guide, devant les œuvres.

Référence au thème : le casino parie sur les réussites de l'Humanité, passées et à venir.

## 5. Lancer le projet

Le plus simple : le site en ligne. En local (Node.js 24) :

```sh
git clone https://github.com/killianrms/NDI2026.git
cd NDI2026/site
npm install
npm run dev
```

Tests de la logique des jeux : `npm test`.
