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

## Ce qui transite où

Le site est entièrement statique : **nous n'écrivons et n'hébergeons aucun back-end**.

| Composant | Rôle | Justification |
|---|---|---|
| Hébergement statique (nginx) | sert les fichiers du site | aucun échange entre visiteurs |
| WebRTC avec [Trystero](https://github.com/dmotz/trystero) | positions, lieux et messages, de navigateur à navigateur | chemin normal |
| Relais Nostr publics | signalisation, chiffrée avec le code du salon | présentation des navigateurs |
| Chemin de secours par les mêmes relais | **seulement si le réseau bloque la liaison directe** : échanges chiffrés (AES-GCM, clé tirée du code par PBKDF2), événements éphémères | composant ambigu, assumé : les relais transportent alors des données qu'ils ne peuvent pas lire. Le panneau l'annonce au visiteur. |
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
