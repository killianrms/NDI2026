// « Fait réel ou imaginé ? » : une carte œuvre, une mise, la cote de la maison et l'avis (payant) du croupier.
import { SALLES } from '../../salles/registre.js';
import { el } from '../../ui/dom.js';
import { SOLDE_INITIAL, ecrireSolde, lireSolde } from '../casino/logique.js';
import { envolerJetons } from '../casino/page.js';
import {
  CHANCE_BLUFF, SERIE_BLUFF, annonceCroupier, bilanParSalle, cartes, chanceJuste, cote, ecrireProfil, jouer, lireProfil,
  oublierProfil, profilVide, tirer,
} from './logique.js';

export const PRIX_AVIS = 2;
const NOMS = { reel: 'Fait réel', imagine: 'Découverte imaginée' };
const pct = (p) => `${Math.round(p * 100)} %`;
/** replaceChildren sans les valeurs absentes (sinon « null » s'affiche). */
const remplacer = (parent, ...enfants) => parent.replaceChildren(...enfants.filter(Boolean));

export function pagePari() {
  const paquet = cartes(SALLES);
  let solde = lireSolde();
  let profil = lireProfil();
  let carte = null;
  let coteCarte = 1;
  let avis = null;
  let jouee = false;

  const affichageSolde = el('strong', { class: 'jetons-valeur' });
  const recharger = el('button', { type: 'button', class: 'bouton secondaire' }, `Reprendre ${SOLDE_INITIAL} jetons`);
  const blocSolde = el('div', { class: 'jetons' }, el('span', {}, 'Votre solde : '), affichageSolde, recharger);
  const mise = el('select', { name: 'pari-mise' }, ...[5, 10, 20].map((v) => el('option', { value: String(v) }, `${v} jetons`)));
  const salleCarte = el('p', { class: 'pari-salle' });
  const titreCarte = el('p', { class: 'pari-titre' });
  const carteVue = el('section', { class: 'pari-carte', 'aria-labelledby': 'pari-carte-titre' });
  const coteTexte = el('p', { class: 'jeu-chances' });
  const boutonReel = el('button', { type: 'button', class: 'bouton' }, 'Miser : fait réel');
  const boutonImagine = el('button', { type: 'button', class: 'bouton' }, 'Miser : découverte imaginée');
  const boutonAvis = el('button', { type: 'button', class: 'bouton secondaire' }, `Demander l’avis du croupier (${PRIX_AVIS} jetons)`);
  const croupier = el('div', { class: 'pari-croupier', 'aria-live': 'polite' });
  const sortie = el('div', { class: 'pari-sortie', role: 'status' });
  const suivante = el('button', { type: 'button', class: 'bouton', hidden: true }, 'Carte suivante');
  const bilan = el('div', { class: 'pari-bilan' });

  function majSolde(delta = 0) {
    solde = Math.max(0, solde + delta);
    ecrireSolde(solde);
    affichageSolde.textContent = `${solde} jetons`;
    recharger.hidden = solde >= 5;
    if (delta > 0) envolerJetons(blocSolde, delta);
  }
  recharger.addEventListener('click', () => majSolde(SOLDE_INITIAL - solde));

  function nouvelleCarte() {
    carte = tirer(paquet, profil);
    coteCarte = cote(chanceJuste(profil, carte));
    avis = null;
    jouee = false;
    // La carte arrive face cachée puis se retourne (classe retirée à l'image suivante).
    carteVue.classList.remove('jouee', 'perdue', 'gagnee');
    carteVue.classList.add('distribuee');
    requestAnimationFrame(() => requestAnimationFrame(() => carteVue.classList.remove('distribuee')));
    salleCarte.textContent = carte.salleNom;
    titreCarte.textContent = carte.titre;
    coteTexte.textContent = `Cote de la maison : ${String(coteCarte).replace('.', ',')} contre 1. Elle estime que vous avez ${pct(chanceJuste(profil, carte))} de chances de trouver.`;
    croupier.replaceChildren();
    sortie.replaceChildren();
    for (const b of [boutonReel, boutonImagine, boutonAvis]) b.disabled = false;
    suivante.hidden = true;
  }

  boutonAvis.addEventListener('click', () => {
    if (avis || jouee) return;
    if (solde < PRIX_AVIS) {
      croupier.replaceChildren(el('p', {}, `Le croupier demande ${PRIX_AVIS} jetons. Reprenez des jetons pour l’écouter.`));
      return;
    }
    majSolde(-PRIX_AVIS);
    avis = annonceCroupier(paquet, carte, profil.serie);
    boutonAvis.disabled = true;
    remplacer(croupier,
      el('p', {}, el('strong', {}, 'Le croupier : '), `« Je dirais ${NOMS[avis.annonce].toLowerCase()}, sûr à ${pct(avis.confiance)}. »`),
      profil.serie >= SERIE_BLUFF ? el('p', { class: 'pari-note' }, `Vous enchaînez ${profil.serie} bonnes réponses : il bluffe parfois quand on gagne trop.`) : null,
    );
  });

  function repondre(reponse) {
    if (jouee) return;
    const m = Number(mise.value);
    if (m > solde) {
      sortie.replaceChildren(el('p', { class: 'ko' }, `Il vous reste ${solde} jetons, pas assez pour miser ${m}.`));
      return;
    }
    jouee = true;
    majSolde(-m);
    const r = jouer(profil, carte, reponse, m, coteCarte);
    profil = r.profil;
    ecrireProfil(profil);
    majSolde(r.gain);
    for (const b of [boutonReel, boutonImagine, boutonAvis]) b.disabled = true;
    const verdict = carte.reel ? 'reel' : 'imagine';
    carteVue.classList.add('jouee', r.juste ? 'gagnee' : 'perdue');
    sortie.replaceChildren(
      el('p', { class: r.juste ? 'ok' : 'ko' }, r.juste ? `Gagné : ${r.gain} jetons.` : `Perdu : c’était une ${NOMS[verdict].toLowerCase()}.`.replace('une fait réel', 'un fait réel')),
      el('div', { class: 'pari-revers' },
        el('p', {}, el('span', { class: 'mention' }, NOMS[verdict]), ' ', el('span', { class: 'millesime' }, String(carte.annee))),
        el('p', {}, carte.cartel),
        carte.source ? el('p', { class: 'pari-note' }, `Source : ${carte.source}.`) : el('p', { class: 'pari-note' }, 'Œuvre imaginée pour le musée : aucune source, c’est une projection.'),
        avis ? el('p', { class: 'pari-note' }, avis.bluff
          ? `Le croupier bluffait : il pensait « ${NOMS[avis.pense].toLowerCase()} » mais a annoncé l’inverse.`
          : `Le croupier pensait « ${NOMS[avis.pense].toLowerCase()} » et l’a dit franchement${avis.pense === verdict ? '.' : ' : il s’est trompé.'}`) : null,
        el('p', {}, el('a', { href: `#/visite/${carte.salleId}` }, `Voir l’œuvre dans ${carte.salleNom}`))),
    );
    suivante.hidden = false;
    suivante.focus();
    majBilan();
  }
  boutonReel.addEventListener('click', () => repondre('reel'));
  boutonImagine.addEventListener('click', () => repondre('imagine'));
  suivante.addEventListener('click', () => {
    nouvelleCarte();
    titreCarte.focus();
  });

  function majBilan() {
    const lignes = bilanParSalle(profil, SALLES);
    const oublier = el('button', { type: 'button', class: 'bouton secondaire' }, 'Effacer ce que la maison sait de moi');
    oublier.addEventListener('click', () => {
      oublierProfil();
      profil = profilVide();
      majBilan();
      if (!jouee) nouvelleCarte();
    });
    remplacer(bilan,
      el('h2', {}, 'Ce que la maison sait de vous'),
      el('p', {}, profil.parties
        ? `${profil.justes} bonnes réponses sur ${profil.parties}. La maison tire plus souvent les cartes des salles où vous vous trompez, et y paie mieux.`
        : 'Rien pour l’instant. À chaque réponse, la maison note par salle si vous avez trouvé, puis ajuste ses tirages et ses cotes.'),
      lignes.length ? el('div', { class: 'defilement' }, el('table', {},
        el('caption', {}, 'Vos réponses par salle'),
        el('thead', {}, el('tr', {}, ...['Salle', 'Trouvées', 'Jouées'].map((t) => el('th', { scope: 'col' }, t)))),
        el('tbody', {}, ...lignes.map((l) => el('tr', {}, el('th', { scope: 'row' }, l.nom), el('td', {}, String(l.justes)), el('td', {}, String(l.total))))))) : null,
      el('p', { class: 'pari-note' }, 'Ces données restent dans votre navigateur.'),
      profil.parties ? el('div', { class: 'boutons' }, oublier) : null,
    );
  }

  carteVue.append(el('h2', { id: 'pari-carte-titre', class: 'hors-ecran' }, 'La carte tirée'),
    salleCarte, el('div', { tabindex: '-1' }, titreCarte), coteTexte);
  majSolde(0);
  nouvelleCarte();
  majBilan();
  return el('div', { class: 'page large pari' },
    el('h1', { tabindex: '-1' }, 'Fait réel ou imaginé ?'),
    el('p', { class: 'chapeau' }, `Le musée mêle de vraies réussites (2006 à 2026) et des découvertes imaginées (2027 à 2046). Une carte, un titre : misez sur sa nature. Jetons fictifs, aucun argent réel.`),
    blocSolde,
    el('div', { class: 'pari-table' },
      carteVue,
      el('section', { class: 'pari-commandes', 'aria-label': 'Votre mise' },
        el('label', { class: 'jeu-mise' }, 'Mise ', mise),
        el('div', { class: 'boutons' }, boutonReel, boutonImagine),
        el('div', { class: 'boutons' }, boutonAvis),
        croupier, sortie, suivante)),
    el('details', { class: 'pari-regles' },
      el('summary', {}, 'Comment jouent la maison et le croupier'),
      el('ul', {},
        el('li', {}, 'La maison retient, salle par salle, vos bonnes et mauvaises réponses. Elle en tire vos chances de trouver, fixe sa cote à partir d’elles en gardant 10 % de marge, et tire plus souvent les cartes qui vous piègent.'),
        el('li', {}, 'Le croupier n’a jamais vu la réponse de la carte jouée. Il a appris sur les titres des autres œuvres : les faits réels ont des titres descriptifs, les inventions des noms de produit. Il voit juste 34 fois sur 36, mais se trompe sur des noms propres comme le boson de Higgs.'),
        el('li', {}, `Après ${SERIE_BLUFF} bonnes réponses d’affilée, il bluffe une fois sur ${Math.round(1 / CHANCE_BLUFF)} : il annonce l’inverse de ce qu’il pense. Le bluff est toujours révélé.`))),
    bilan,
    el('p', {}, el('a', { href: '#/jeux/casino' }, 'Les autres machines du casino'), ' ou ', el('a', { href: '#/visite/casino-futur' }, 'revenir à la salle du Casino')),
  );
}
