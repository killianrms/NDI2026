// Casino du Futur : quatre machines jouables avec des jetons fictifs. Chaque jeu affiche ses vraies
// chances ; le Blackjack quantique ajoute une IA qui calcule vos chances pour chaque décision.
import { el } from '../../ui/dom.js';
import { animationsReduites } from '../../visite-guidee/preference.js';
import {
  CARTE_QUANTIQUE, FENETRE_CHANGEMENT, GAINS_BANDIT, MARGE_ROULETTE, METEOS, MULTIPLICATEUR_PIECE, SOLDE_INITIAL, SYMBOLES,
  chancesBandit, conseilIA, dureeChute, ecrireSolde, effondrer, issue, jeuCroupier, jouerMeteo, lancerPiece,
  lireSolde, multiplicateurMeteo, prevoir, tirerBandit, tirerCarte, total,
} from './logique.js';

const pct = (p) => `${Math.round(p * 100)} %`;
const pause = (ms) => new Promise((r) => setTimeout(r, animationsReduites() ? 0 : ms));

/** Machines jouables une à une depuis la salle en 3D (identifiants utilisés par la fiche des œuvres). */
export const MACHINES = ['bandit', 'roulette', 'piece', 'blackjack'];

export function pageCasino({ seule = null } = {}) {
  let solde = lireSolde();
  const affichageSolde = el('strong', { class: 'jetons-valeur' });
  const recharger = el('button', { type: 'button', class: 'bouton secondaire' }, `Reprendre ${SOLDE_INITIAL} jetons`);
  const blocSolde = el('div', { class: 'jetons' }, el('span', {}, 'Votre solde : '), affichageSolde, recharger);

  function majSolde(delta = 0) {
    solde = Math.max(0, solde + delta);
    ecrireSolde(solde);
    affichageSolde.textContent = `${solde} jetons`;
    recharger.hidden = solde >= 5;
    if (delta > 0) envolerJetons(blocSolde, delta);
  }
  recharger.addEventListener('click', () => majSolde(SOLDE_INITIAL - solde));

  /** Retire la mise si le solde le permet ; sinon annonce qu'il faut reprendre des jetons. */
  function miser(mise, sortie) {
    if (mise > solde) {
      sortie.textContent = `Il vous reste ${solde} jetons, pas assez pour miser ${mise}. Reprenez des jetons pour continuer.`;
      return false;
    }
    majSolde(-mise);
    return true;
  }

  const choixMise = (nom) => el('label', { class: 'jeu-mise' }, 'Mise ',
    el('select', { name: nom }, ...[5, 10, 20].map((v) => el('option', { value: String(v) }, `${v} jetons`))));
  const lireMise = (bloc) => Number(bloc.querySelector('select').value);

  // ------------------------------------------------ bandit manchot solaire
  const cb = chancesBandit();
  const rouleaux = [0, 1, 2].map(() => el('span', { class: 'rouleau', 'aria-hidden': 'true' }, '☀'));
  const sortieBandit = el('p', { class: 'jeu-sortie', role: 'status' });
  const miseBandit = choixMise('mise-bandit');
  const levier = el('button', { type: 'button', class: 'bouton' }, 'Tirer le levier');
  levier.addEventListener('click', async () => {
    const mise = lireMise(miseBandit);
    if (!miser(mise, sortieBandit)) return;
    levier.disabled = true;
    sortieBandit.textContent = 'Les rouleaux tournent…';
    const { rouleaux: r, gain } = tirerBandit(mise);
    // Les rouleaux défilent puis s'arrêtent un par un, de gauche à droite.
    const defile = animationsReduites() ? 0 : setInterval(() => {
      for (const x of rouleaux) if (x.classList.contains('tourne')) x.textContent = SYMBOLES[Math.floor(Math.random() * SYMBOLES.length)].signe;
    }, 70);
    for (const x of rouleaux) x.classList.add('tourne');
    for (let i = 0; i < 3; i++) {
      await pause(500 + i * 250);
      rouleaux[i].classList.remove('tourne');
      rouleaux[i].textContent = r[i].signe;
      rouleaux[i].classList.add('arret');
      setTimeout(() => rouleaux[i].classList.remove('arret'), 300);
    }
    clearInterval(defile);
    if (gain) for (const x of rouleaux) x.classList.add('gagne');
    setTimeout(() => rouleaux.forEach((x) => x.classList.remove('gagne')), 1200);
    majSolde(gain);
    sortieBandit.textContent = `${r.map((s) => s.nom).join(', ')}. ${gain ? `Gagné : ${gain} jetons.` : 'Perdu.'}`;
    levier.disabled = false;
  });
  const bandit = el('article', { class: 'jeu', 'aria-labelledby': 'jeu-bandit' },
    el('h2', { id: 'jeu-bandit' }, 'Le Bandit Manchot Solaire'),
    el('p', {}, 'Trois rouleaux, quatre symboles. Trois soleils rapportent ', String(GAINS_BANDIT.soleil),
      ' fois la mise, trois autres symboles identiques ', String(GAINS_BANDIT.autre), ' fois.'),
    el('p', { class: 'jeu-chances' }, `Chances : 1 sur ${cb.total} pour les trois soleils. Pour 100 jetons misés, la machine en rend ${Math.round(cb.retour * 100)} en moyenne.`),
    el('div', { class: 'rouleaux' }, ...rouleaux),
    el('div', { class: 'jeu-commandes' }, miseBandit, levier),
    sortieBandit,
  );

  // ------------------------------------------------ roulette climatique
  let prevision = prevoir();
  const listePrevision = el('fieldset', { class: 'meteo-choix' });
  const COULEURS = { soleil: '#e5b84a', pluie: '#4f7fa8', nuages: '#9aa5a0', neige: '#eef0ec' };
  const roue = el('div', { class: 'roue', 'aria-hidden': 'true' });
  const bille = el('div', { class: 'roue-repere', 'aria-hidden': 'true' });
  let angleRoue = 0;
  /** La roue est partagée selon la prévision : chaque temps occupe sa part de chances. */
  function dessinerRoue() {
    let debut = 0;
    const parts = METEOS.map((m) => {
      const fin = debut + prevision[m.id] * 360;
      const part = `${COULEURS[m.id]} ${debut}deg ${fin}deg`;
      debut = fin;
      return part;
    });
    roue.style.background = `conic-gradient(${parts.join(', ')})`;
  }
  /** Tourne pour amener le temps tiré sous le repère (en haut). */
  function tournerVers(temps, previsionTirage) {
    let debut = 0;
    for (const m of METEOS) {
      const largeur = previsionTirage[m.id] * 360;
      if (m.id === temps) {
        const cible = debut + largeur * (0.2 + Math.random() * 0.6);
        angleRoue += 360 * 4 + ((360 - cible - (angleRoue % 360)) + 360) % 360;
        roue.style.transform = `rotate(${angleRoue}deg)`;
        return;
      }
      debut += largeur;
    }
  }
  const sortieMeteo = el('p', { class: 'jeu-sortie', role: 'status' });
  const miseMeteo = choixMise('mise-meteo');
  function afficherPrevision() {
    listePrevision.replaceChildren(el('legend', {}, 'Votre pari pour demain'),
      ...METEOS.map((m, i) => el('label', { class: 'reglage' },
        el('input', { type: 'radio', name: 'pari-meteo', value: m.id, checked: i === 0 }),
        el('span', { class: 'pastille-meteo', style: `background:${COULEURS[m.id]}`, 'aria-hidden': 'true' }),
        el('span', {}, `${m.nom} : ${pct(prevision[m.id])} de chances, gain ${String(multiplicateurMeteo(prevision[m.id])).replace('.', ',')} fois la mise`))));
    dessinerRoue();
  }
  afficherPrevision();
  const parier = el('button', { type: 'button', class: 'bouton' }, 'Parier');
  parier.addEventListener('click', async () => {
    const mise = lireMise(miseMeteo);
    if (!miser(mise, sortieMeteo)) return;
    const pari = listePrevision.querySelector('input:checked').value;
    parier.disabled = true;
    sortieMeteo.textContent = 'La roue tourne, la nuit passe…';
    const { temps, gain } = jouerMeteo(pari, mise, prevision);
    tournerVers(temps, prevision);
    await pause(2600);
    majSolde(gain);
    sortieMeteo.textContent = `Le lendemain : ${METEOS.find((m) => m.id === temps).nom.toLowerCase()}. ${gain ? `Gagné : ${gain} jetons.` : 'Perdu.'} Nouvelle prévision affichée.`;
    await pause(1600); // le résultat reste sous le repère avant la nouvelle prévision
    prevision = prevoir();
    afficherPrevision();
    parier.disabled = false;
  });
  const roulette = el('article', { class: 'jeu', 'aria-labelledby': 'jeu-meteo' },
    el('h2', { id: 'jeu-meteo' }, 'La Roulette Climatique'),
    el('p', {}, 'On ne parie pas sur un numéro mais sur le temps de demain. Les chances viennent de la prévision du jour.'),
    el('p', { class: 'jeu-chances' }, `Chaque gain est calculé sur les vraies chances, moins ${Math.round(MARGE_ROULETTE * 100)} % gardés par la maison.`),
    el('div', { class: 'roue-cadre' }, roue, bille),
    listePrevision,
    el('div', { class: 'jeu-commandes' }, miseMeteo, parier),
    sortieMeteo,
  );

  // ------------------------------------------------ pile ou face martien
  let choixPiece = 'pile';
  const boutonsPiece = ['pile', 'face'].map((c) => {
    const b = el('button', { type: 'button', class: 'bouton secondaire bascule', 'aria-pressed': String(c === choixPiece) },
      c === 'pile' ? 'Pile' : 'Face');
    b.addEventListener('click', () => {
      if (b.disabled) return;
      choixPiece = c;
      for (const x of boutonsPiece) x.setAttribute('aria-pressed', String(x === b));
    });
    return b;
  });
  const piece = el('div', { class: 'piece', 'aria-hidden': 'true' }, el('span', {}, 'P'));
  const sortiePiece = el('p', { class: 'jeu-sortie', role: 'status' });
  const misePiece = choixMise('mise-piece');
  const ralenti = 3;
  const chute = dureeChute();
  const lancer = el('button', { type: 'button', class: 'bouton' }, 'Lancer la pièce');
  lancer.addEventListener('click', async () => {
    const mise = lireMise(misePiece);
    if (!miser(mise, sortiePiece)) return;
    lancer.disabled = true;
    const duree = chute * ralenti * 1000;
    sortiePiece.textContent = 'La pièce tombe lentement : vous pouvez encore changer d’avis.';
    piece.style.setProperty('--duree', `${duree}ms`);
    piece.classList.remove('tombe');
    void piece.offsetWidth;
    piece.classList.add('tombe');
    await new Promise((r) => setTimeout(r, duree * FENETRE_CHANGEMENT));
    for (const b of boutonsPiece) b.disabled = true;
    sortiePiece.textContent = `Les jeux sont faits : ${choixPiece}.`;
    await new Promise((r) => setTimeout(r, duree * (1 - FENETRE_CHANGEMENT)));
    const { face, gain } = lancerPiece(choixPiece, mise);
    piece.firstChild.textContent = face === 'pile' ? 'P' : 'F';
    majSolde(gain);
    sortiePiece.textContent = `${face === 'pile' ? 'Pile' : 'Face'}. ${gain ? `Gagné : ${gain} jetons.` : 'Perdu.'}`;
    for (const b of boutonsPiece) b.disabled = false;
    lancer.disabled = false;
  });
  const pile = el('article', { class: 'jeu', 'aria-labelledby': 'jeu-piece' },
    el('h2', { id: 'jeu-piece' }, 'Le Pile ou Face Martien'),
    el('p', {}, `Sur Mars, la pesanteur est presque trois fois plus faible : lâchée à 1,5 m, la pièce met ${String(chute.toFixed(1)).replace('.', ',')} s à tomber, ici ralentie trois fois. Vous pouvez changer d’avis pendant les deux premiers tiers de la chute.`),
    el('p', { class: 'jeu-chances' }, `Une chance sur deux. Un gain rapporte ${String(MULTIPLICATEUR_PIECE).replace('.', ',')} fois la mise : la maison garde 5 % en moyenne.`),
    piece,
    el('div', { class: 'jeu-commandes' }, el('div', { class: 'boutons', role: 'group', 'aria-label': 'Votre choix' }, ...boutonsPiece), misePiece, lancer),
    sortiePiece,
  );

  // ------------------------------------------------ blackjack quantique (jeu inventé)
  let main = [];
  let visible = 0;
  let miseBJ = 0;
  const zoneJoueur = el('p', { class: 'bj-main' });
  const zoneCroupier = el('p', { class: 'bj-main' });
  const tapisJoueur = el('div', { class: 'bj-tapis', 'aria-hidden': 'true' });
  const tapisCroupier = el('div', { class: 'bj-tapis', 'aria-hidden': 'true' });
  /** Cartes dessinées : seules les nouvelles se retournent, la carte quantique scintille. */
  function poserCartes(tapis, cartes, cachee = false) {
    const valeurs = [...cartes.map((c) => (c === CARTE_QUANTIQUE ? 'Q?' : c === 11 ? 'A' : String(c))), ...(cachee ? ['?'] : [])];
    while (tapis.children.length > valeurs.length) tapis.lastChild.remove();
    valeurs.forEach((v, i) => {
      let carte = tapis.children[i];
      if (!carte) {
        carte = el('span', { class: 'bj-carte retourne' });
        tapis.append(carte);
        requestAnimationFrame(() => requestAnimationFrame(() => carte.classList.remove('retourne')));
      } else if (carte.textContent !== v && carte.textContent !== '') {
        carte.classList.add('retourne');
        setTimeout(() => carte.classList.remove('retourne'), 180);
      }
      carte.textContent = v;
      carte.classList.toggle('quantique', v === 'Q?');
      carte.classList.toggle('dos', v === '?');
    });
  }
  const conseil = el('div', { class: 'bj-conseil', 'aria-live': 'polite' });
  const sortieBJ = el('p', { class: 'jeu-sortie', role: 'status' });
  const miseBlackjack = choixMise('mise-bj');
  const distribuer = el('button', { type: 'button', class: 'bouton' }, 'Distribuer');
  const tirer = el('button', { type: 'button', class: 'bouton secondaire', disabled: true }, 'Tirer une carte');
  const rester = el('button', { type: 'button', class: 'bouton secondaire', disabled: true }, 'Rester');
  const observer = el('button', { type: 'button', class: 'bouton secondaire', disabled: true }, 'Observer la carte quantique');

  const nomCarte = (c) => (c === CARTE_QUANTIQUE ? 'carte quantique (10 ou as)' : c === 11 ? 'as' : String(c));
  function afficherMains(croupier = null) {
    const quantique = main.includes(CARTE_QUANTIQUE);
    zoneJoueur.textContent = `Vous : ${main.map(nomCarte).join(', ')}. Total : ${quantique ? `${total(main)} ou ${total(main.map((c) => (c === CARTE_QUANTIQUE ? 11 : c)))}` : total(main)}.`;
    zoneCroupier.textContent = croupier
      ? `Croupier : ${croupier.map(nomCarte).join(', ')}. Total : ${total(croupier)}.`
      : `Croupier : ${nomCarte(visible)} et une carte cachée.`;
    poserCartes(tapisJoueur, main);
    poserCartes(tapisCroupier, croupier ?? [visible], !croupier);
  }
  function afficherConseil() {
    const c = conseilIA(main, visible, 3000);
    const ligne = (nom, r) => el('li', {}, `${nom} : ${pct(r.gagne)} de gagner, ${pct(r.egalite)} d’égalité, ${pct(r.perdu)} de perdre`);
    conseil.replaceChildren(
      el('p', {}, el('strong', {}, 'Conseil de l’IA'), ' (3 000 parties simulées)'),
      el('ul', {}, ligne('Tirer une carte', c.tirer), ligne('Rester', c.rester)),
      el('p', {}, `Meilleur choix selon l’IA : ${c.meilleur === 'tirer' ? 'tirer une carte' : 'rester'}.`),
    );
  }
  function finir(croupier) {
    const resultat = issue(main, croupier);
    const gain = resultat === 'gagne' ? miseBJ * 2 : resultat === 'egalite' ? miseBJ : 0;
    majSolde(gain);
    afficherMains(croupier);
    sortieBJ.textContent = resultat === 'gagne' ? `Gagné : ${gain} jetons.` : resultat === 'egalite' ? 'Égalité : mise rendue.' : 'Perdu.';
    for (const b of [tirer, rester, observer]) b.disabled = true;
    distribuer.disabled = false;
  }
  distribuer.addEventListener('click', () => {
    miseBJ = lireMise(miseBlackjack);
    if (!miser(miseBJ, sortieBJ)) return;
    main = [tirerCarte(), CARTE_QUANTIQUE];
    visible = tirerCarte();
    sortieBJ.textContent = 'Votre seconde carte est quantique : un 10 et un as à la fois, tant que personne ne la regarde.';
    afficherMains();
    afficherConseil();
    distribuer.disabled = true;
    for (const b of [tirer, rester, observer]) b.disabled = false;
  });
  tirer.addEventListener('click', () => {
    main = [...main, tirerCarte()];
    if (total(main) > 21) return finir(jeuCroupier(visible));
    afficherMains();
    afficherConseil();
  });
  observer.addEventListener('click', () => {
    main = effondrer(main);
    observer.disabled = true;
    sortieBJ.textContent = `Observée, la carte devient un ${main[1] === 11 ? 'as' : '10'}.`;
    afficherMains();
    afficherConseil();
  });
  rester.addEventListener('click', () => {
    main = effondrer(main);
    finir(jeuCroupier(visible));
  });
  const blackjack = el('article', { class: 'jeu jeu-invente', 'aria-labelledby': 'jeu-bj' },
    el('h2', { id: 'jeu-bj' }, 'Le Blackjack Quantique'),
    el('p', { class: 'mention' }, 'Jeu imaginé'),
    el('p', {}, 'Approchez de 21 sans le dépasser, contre le croupier qui tire jusqu’à 17. Une de vos cartes reste à la fois un 10 et un as tant que vous ne l’observez pas : elle ne choisit qu’à la fin, une chance sur deux.'),
    el('p', { class: 'jeu-chances' }, 'Une IA simule des milliers de parties à chaque tour et affiche vos chances pour chaque décision.'),
    tapisCroupier, zoneCroupier, tapisJoueur, zoneJoueur,
    el('div', { class: 'jeu-commandes' }, miseBlackjack, distribuer, tirer, observer, rester),
    sortieBJ,
    conseil,
  );

  majSolde(0);
  const machines = { bandit, roulette, piece: pile, blackjack };
  if (seule && machines[seule]) {
    return el('div', { class: 'page casino casino-seule' }, blocSolde, machines[seule],
      el('p', { class: 'jeu-chances' }, 'Jetons fictifs, jamais d’argent réel. Votre solde est le même à toutes les tables.'));
  }
  return el('div', { class: 'page large casino' },
    el('h1', { tabindex: '-1' }, 'Le Casino du Futur'),
    el('p', { class: 'chapeau' }, 'Ici, on joue avec des jetons fictifs, jamais avec de l’argent. Chaque machine affiche ses vraies chances : à la longue, la maison gagne toujours.'),
    blocSolde,
    el('p', { class: 'casino-pari' }, el('a', { class: 'bouton', href: '#/jeux/pari' }, 'Fait réel ou imaginé ?'),
      el('span', {}, ' La table du musée : misez sur la nature d’une œuvre, contre une maison qui apprend de vous.')),
    el('div', { class: 'jeux' }, bandit, roulette, pile, blackjack),
    el('p', {}, el('a', { href: '#/visite/casino-futur' }, 'Revenir à la salle du Casino')),
  );
}

/** Petits jetons qui montent vers le solde après un gain (rien si les animations sont réduites). */
export function envolerJetons(cible, gain) {
  if (animationsReduites() || !cible.isConnected) return;
  const vol = el('span', { class: 'jetons-vol', 'aria-hidden': 'true' }, `+${gain}`);
  cible.append(vol);
  vol.addEventListener('animationend', () => vol.remove());
}
