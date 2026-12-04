import { ENTREES, ORDRE_SALLES } from '../salles/disposition.js';
import { SALLES } from '../salles/registre.js';
import { el } from './dom.js';
import { repertoire } from './vitrines.js';

const SVG = 'http://www.w3.org/2000/svg';

function svg(balise, attributs = {}, ...enfants) {
  const noeud = document.createElementNS(SVG, balise);
  for (const [nom, valeur] of Object.entries(attributs)) noeud.setAttribute(nom, valeur);
  noeud.append(...enfants);
  return noeud;
}

/**
 * Plan de la nef, vu de dessus : l'entrée en bas, l'horloge en haut, trois salles de chaque côté,
 * placées comme dans le musée (disposition.js). Chaque salle est un lien vers sa visite guidée.
 */
function planNef(salles) {
  const parId = new Map(salles.map((s) => [s.id, { salle: s }]));
  const numeros = new Map(ENTREES.map((e, i) => [e.id, i + 1]));
  const L = 400;
  const H = 520;
  const nef = { x: 140, y: 30, l: 120, h: 460 };
  const plan = svg('svg', { viewBox: `0 0 ${L} ${H}`, class: 'plan-nef', role: 'group', 'aria-labelledby': 'plan-nef-titre' });
  plan.append(svg('title', { id: 'plan-nef-titre' }, 'Plan du musée : la nef et ses six salles'));
  plan.append(svg('rect', { class: 'plan-nef-corps', x: nef.x, y: nef.y, width: nef.l, height: nef.h }));
  // horloge du fond de la nef, arrêtée à 8 h 01
  const hx = L / 2;
  const hy = nef.y + 34;
  plan.append(svg('circle', { class: 'plan-horloge', cx: hx, cy: hy, r: 15 }),
    svg('line', { class: 'plan-aiguille', x1: hx, y1: hy, x2: hx, y2: hy - 11 }),
    svg('line', { class: 'plan-aiguille', x1: hx, y1: hy, x2: hx + 6, y2: hy - 3 }));
  // escalier et entrée
  for (let k = 0; k < 6; k++) {
    plan.append(svg('line', { class: 'plan-marche', x1: hx - 26, x2: hx + 26, y1: 140 + k * 9, y2: 140 + k * 9 }));
  }
  plan.append(svg('text', { class: 'plan-legende', x: hx, y: nef.y + nef.h - 14, 'text-anchor': 'middle' }, 'Entrée'));
  plan.append(svg('path', { class: 'plan-entree', d: `M${hx - 18} ${nef.y + nef.h} h36` }));

  for (const e of ENTREES) {
    const info = parId.get(e.id);
    if (!info) continue;
    const { salle } = info;
    const largeur = 118;
    const hauteur = 128;
    const x = e.cote < 0 ? nef.x - largeur - 10 : nef.x + nef.l + 10;
    // z = 16 au sud (près de l'entrée), -16 au nord (près de l'horloge)
    const cy = nef.y + nef.h / 2 + (e.z / 16) * 150;
    const y = cy - hauteur / 2;
    const n = numeros.get(e.id);
    const lien = svg('a', { href: `#/visite/${salle.id}`, class: 'plan-salle' });
    lien.append(svg('title', {}, `Salle ${n}, ${salle.nom} : visiter`));
    const bloc = svg('rect', { x, y, width: largeur, height: hauteur, rx: 3 });
    bloc.style.setProperty('--couleur-salle', salle.palette?.mur ?? '#555');
    const porte = e.cote < 0 ? x + largeur : x;
    lien.append(bloc,
      svg('line', { class: 'plan-porte', x1: porte, x2: porte, y1: cy - 14, y2: cy + 14 }),
      svg('text', { class: 'plan-numero', x: x + 12, y: y + 30 }, String(n)));
    const mots = salle.nom.replace(/^(Les|Le|La) /, '').split(' ');
    const lignes = [];
    for (const m of mots) {
      const derniere = lignes[lignes.length - 1];
      if (derniere && (derniere + ' ' + m).length <= 11) lignes[lignes.length - 1] = `${derniere} ${m}`;
      else lignes.push(m);
    }
    lignes.slice(0, 3).forEach((ligne, k) => {
      lien.append(svg('text', { class: 'plan-nom', x: x + 12, y: y + 66 + k * 17 }, ligne));
    });
    plan.append(lien);
  }
  return plan;
}

export function pageAccueil(chrono, base) {
  const ouvertes = SALLES.filter((s) => s.ouverte);
  return el(
    'div',
    { class: 'accueil' },
    el(
      'section',
      { class: 'hall', 'aria-labelledby': 'titre-musee' },
      el(
        'div',
        { class: 'hall-texte' },
        el('h1', { id: 'titre-musee', tabindex: '-1' }, 'Musée des réussites de l’Humanité'),
        el('p', { class: 'hall-periode' }, 'De 2006 à 2046'),
        el('p', { class: 'hall-chapeau' },
          'Six salles autour d’une nef. Jusqu’en 2026, des faits réels et sourcés ; après, des découvertes imaginées, signalées comme telles.'),
        el(
          'div',
          { class: 'hall-choix' },
          el('a', { class: 'hall-bouton', href: '#/visite' }, 'Suivre la visite cinématique'),
          el('a', { class: 'hall-bouton secondaire', href: '#/3d' }, 'Marcher librement en 3D'),
        ),
        el('p', { class: 'hall-aide' },
          'Visite cinématique : la caméra vous mène d’œuvre en œuvre, au défilement, au clavier ou au toucher, et se lit au lecteur d’écran. La visite libre demande une carte graphique.'),
      ),
      el('figure', { class: 'hall-plan' }, planNef(ouvertes),
        el('figcaption', {}, 'Choisissez une salle sur le plan pour commencer par elle.')),
    ),
    el(
      'section',
      { class: 'repertoire', 'aria-labelledby': 'titre-repertoire' },
      el('h2', { id: 'titre-repertoire' }, 'Répertoire des salles'),
      repertoire(ouvertes, base, ORDRE_SALLES),
      el('h2', { id: 'titre-jeux' }, 'Jouer'),
      el('ul', { class: 'jeux-accueil' },
        el('li', {}, el('a', { href: '#/jeux/cyber' }, 'Cyber Escape Challenge de la Salle Forte'),
          el('span', {}, ' : retrouver une œuvre volée en déjouant trois failles, d’aujourd’hui et de 2044.')),
        el('li', {}, el('a', { href: '#/jeux/pari' }, 'Fait réel ou imaginé ?'),
          el('span', {}, ' : misez vos jetons sur la nature d’une œuvre, face à une maison qui apprend de vous et un croupier qui bluffe.')),
        el('li', {}, el('a', { href: '#/enquete/hasards-heureux' }, 'Enquête des Hasards Heureux'),
          el('span', {}, ' : le registre annonce 5 découvertes, la salle en expose 4. Retrouvez le doublon et décidez.')),
        el('li', {}, el('a', { href: '#/jeux/casino' }, 'Machines du Casino du Futur'),
          el('span', {}, ' : quatre jeux à jetons fictifs, dont un blackjack quantique conseillé par une IA.'))),
      el('h2', { id: 'titre-ensemble' }, 'Venir à plusieurs'),
      el('ul', { class: 'jeux-accueil' },
        el('li', {}, el('a', { href: '#/ensemble' }, 'Visiter à plusieurs'),
          el('span', {}, ' : chacun sur son écran, on voit où est l’autre, on le rejoint et on discute, de navigateur à navigateur.'))),
    ),
  );
}
