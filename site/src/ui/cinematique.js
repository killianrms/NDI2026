// Visite cinématique : une page fixe, la caméra va d'un point de vue au suivant et les fiches
// apparaissent. Sans 3D, les images fixes et les mêmes textes prennent le relais.
import { creerMolette, glissement, touche } from '../cinematique/gestes.js';
import { borner, construireEtapes, pointsCles, rangDeSalle, salleSuivante, titreEtape } from '../cinematique/parcours.js';
import { chargerDonnees } from '../salles/chargeur.js';
import { MENTION_FICTION, MENTION_REEL, SALLES, mentionDe } from '../salles/registre.js';
import { construirePlans } from '../visite-guidee/plans.js';
import { animationsReduites, appliquerAnimations } from '../visite-guidee/preference.js';
import { reglageChrono } from './accessible.js';
import { boutonAnimations, el, fleche } from './dom.js';
import { encartEnquete } from './enquete.js';
import { chargerManifeste } from './manifeste.js';

const CLE_3D = 'musee.cinema3d';
// Dernier point de vue, pour reprendre après un détour (enquête, visite libre).
let memoire = null;

function veut3d() {
  try {
    return localStorage.getItem(CLE_3D) !== 'non';
  } catch {
    return true;
  }
}

const bouton = (contenu, attributs, action) => {
  const b = el('button', { type: 'button', ...attributs }, contenu);
  b.addEventListener('click', action);
  return b;
};

const liste = (points) =>
  points.length
    ? el('dl', { class: 'reperes' }, ...points.map(([nom, valeur]) => el('div', {}, el('dt', {}, nom), el('dd', {}, valeur))))
    : null;

/**
 * @param {object} options
 * @param {string} [options.depart] identifiant d'une salle ; sinon le hall
 * @param {(salle: object|null) => void} [options.surSalle] la visite change de salle
 */
export async function pageCinematique({ depart, chrono, base, webgl, surSalle = () => {} }) {
  const ouvertes = SALLES.filter((s) => s.ouverte);
  const [donnees, manifeste] = await Promise.all([
    Promise.all(ouvertes.map((s) => chargerDonnees(s, { base }))),
    chargerManifeste(base),
  ]);
  const salles = donnees.map((d, i) => ({ ...d, registre: ouvertes[i] }));
  const etapes = construireEtapes(salles);
  const plans = new Map(salles.map((s) => [s.id, construirePlans(s, manifeste)]));
  const planDe = (e) => (e.salle ? plans.get(e.salle.id).find((p) => p.cle === (e.oeuvre?.id ?? 'ensemble')) : null);

  let rang = depart ? rangDeSalle(etapes, depart) : 0;
  if (memoire !== null && (!depart || etapes[borner(memoire, etapes)].salle?.id === depart)) rang = borner(memoire, etapes);

  const arret = new AbortController();
  const options = { signal: arret.signal };

  // Scène : images fixes dessous, 3D par-dessus quand elle est prête.
  const images = el('div', { class: 'cine-images' });
  const toile = el('div', { class: 'cine-toile' });
  const scene = el('div', { class: 'cine-scene' }, images, toile);

  const titre = el('h1', { tabindex: '-1' }, 'Visite cinématique');
  const lieu = el('p', { class: 'cine-lieu' });
  const compteur = el('p', { class: 'cine-compteur', 'aria-hidden': 'true' });
  const jauge = el('span', {});
  const progression = el('div', { class: 'cine-progression', 'aria-hidden': 'true' }, jauge);

  const contenu = el('div', { class: 'cine-contenu' });
  const replier = bouton('Réduire la fiche', { class: 'cine-replier', 'aria-expanded': 'true' }, () => {
    const repliee = fiche.classList.toggle('repliee');
    replier.setAttribute('aria-expanded', String(!repliee));
    replier.textContent = repliee ? 'Lire la fiche' : 'Réduire la fiche';
    cadrer();
  });
  const fiche = el('section', { class: 'cine-fiche', 'aria-label': 'Fiche du point de vue', tabindex: '0' }, replier, contenu);

  const precedent = bouton(el('span', { class: 'paire' }, fleche('gauche'), el('span', {}, 'Précédent')),
    { class: 'cine-bouton', 'data-pas': 'precedent' }, () => aller(rang - 1));
  const suivant = bouton(el('span', { class: 'paire' }, el('span', {}, 'Suivant'), fleche('droite')),
    { class: 'cine-bouton principal', 'data-pas': 'suivant' }, () => aller(rang + 1));
  const passer = bouton('Passer la salle', { class: 'cine-bouton discret' }, () => aller(salleSuivante(etapes, rang)));
  const annonce = el('p', { class: 'hors-ecran', role: 'status' });
  const etat = el('p', { class: 'cine-etat', role: 'status' });

  // Sommaire : une boîte de dialogue native (Échap et focus gérés par le navigateur).
  const liens = [];
  const lienEtape = (i, texte, classe) => {
    const b = bouton(texte, { class: classe }, () => {
      sommaire.close();
      aller(i);
    });
    liens[i] = b;
    return b;
  };
  const case3d = el('input', { type: 'checkbox' });
  case3d.checked = !veut3d();
  const sommaire = el(
    'dialog',
    { class: 'cine-sommaire', 'aria-labelledby': 'titre-sommaire' },
    el('div', { class: 'cine-sommaire-tete' },
      el('h2', { id: 'titre-sommaire' }, 'Sommaire'),
      bouton('Fermer', { class: 'cine-bouton', autofocus: true }, () => sommaire.close()),
    ),
    el('nav', { 'aria-label': 'Sommaire des salles' },
      lienEtape(0, 'Hall central', 'cine-entree salle'),
      el('ol', {},
        ...etapes.flatMap((e, i) => (e.type !== 'salle' ? [] : [
          el('li', {},
            lienEtape(i, e.salle.nom, 'cine-entree salle'),
            el('ol', {}, ...etapes.map((o, j) => (o.type === 'oeuvre' && o.salle === e.salle
              ? el('li', {}, lienEtape(j, o.oeuvre.titre, 'cine-entree')) : null))),
          ),
        ])),
      ),
      lienEtape(etapes.length - 1, 'Fin du parcours', 'cine-entree salle'),
    ),
    el('div', { class: 'cine-reglages' },
      webgl ? el('label', { class: 'reglage' }, case3d, el('span', {}, 'Images fixes à la place de la 3D')) : null,
      reglageChrono(chrono),
    ),
  );
  const ouvrirSommaire = () => {
    if (sommaire.open) return sommaire.close();
    sommaire.showModal();
    liens[rang]?.scrollIntoView({ block: 'nearest' });
  };
  sommaire.addEventListener('keydown', (e) => {
    if (e.key?.toLowerCase() !== 'm' || e.ctrlKey || e.metaKey) return;
    e.stopPropagation();
    sommaire.close();
  });

  const page = el(
    'div',
    { class: 'cine' },
    scene,
    el(
      'header',
      { class: 'cine-tete' },
      el('a', { class: 'cine-retour', href: '#/' }, fleche('gauche'), 'Accueil'),
      el('div', { class: 'cine-titres' }, titre, lieu),
      el('div', { class: 'cine-outils' },
        bouton('Sommaire', { class: 'cine-bouton', 'data-sommaire': true, 'aria-haspopup': 'dialog', title: 'Touche M' }, ouvrirSommaire),
        boutonAnimations(),
      ),
      progression,
    ),
    fiche,
    el('nav', { class: 'cine-commandes', 'aria-label': 'Parcours' }, precedent, compteur, suivant, passer),
    etat,
    annonce,
    sommaire,
  );

  let camera = null;
  let chargement3d = false;
  let salleAffichee;
  let minuterie = 0;

  function illustrer(e) {
    const plan = planDe(e);
    let vue;
    if (plan?.image) {
      const { sources, largeur, hauteur } = plan.image;
      vue = el('img', {
        class: `cine-image${plan.genre === 'detail' ? ' detail' : ''}`,
        alt: plan.alt,
        width: largeur,
        height: hauteur,
        sizes: '100vw',
        decoding: 'async',
        srcset: sources.map((s) => `${base}${s.src} ${s.w}w`).join(', '),
        src: `${base}${sources[Math.floor(sources.length / 2)].src}`,
      });
      vue.style.objectPosition = vue.style.transformOrigin = `${plan.foyer[0] * 100}% ${plan.foyer[1] * 100}%`;
      vue.addEventListener('error', () => vue.classList.add('absente'));
    } else {
      vue = el('div', { class: 'cine-image decor', role: 'img', 'aria-label': plan?.alt ?? 'Décor du musée : une nef et ses arcades.' });
    }
    // L'image précédente reste dessous le temps du fondu.
    while (images.children.length > (animationsReduites() ? 0 : 1)) images.firstChild.remove();
    images.append(vue);
  }

  function remplir(e) {
    const blocs = [];
    const ajouter = (...n) => blocs.push(...n.filter(Boolean));
    if (e.type === 'hall') {
      const oeuvres = salles.reduce((n, s) => n + s.oeuvres.length, 0);
      ajouter(
        el('p', { class: 'surtitre' }, 'Parcours des collections'),
        el('h2', {}, 'Hall central'),
        el('p', { class: 'cartel' }, `${salles.length} salles et ${oeuvres} œuvres, faits réels et découvertes imaginées. Avancez d’un point de vue à l’autre à votre rythme : molette, glissement, flèches ou boutons.`),
      );
    } else if (e.type === 'salle') {
      ajouter(
        el('p', { class: 'surtitre' }, `Salle ${e.rangSalle + 1} sur ${salles.length}`),
        el('h2', {}, e.salle.nom),
        el('p', { class: 'meta' }, el('span', { class: 'mention' }, `${MENTION_REEL} et ${MENTION_FICTION.toLowerCase()}`)),
        liste(pointsCles(e)),
        encartEnquete(e.salle.registre),
        el('p', { class: 'liens' }, el('a', { href: `#/3d/${e.salle.id}` }, 'Visiter librement cette salle en 3D')),
      );
    } else if (e.type === 'oeuvre') {
      ajouter(
        el('p', { class: 'surtitre' }, e.salle.nom),
        el('h2', {}, e.oeuvre.titre),
        el('p', { class: 'meta' }, el('span', { class: 'mention' }, mentionDe(e.oeuvre)),
          e.oeuvre.annee ? el('span', { class: 'millesime' }, el('span', { class: 'hors-ecran' }, 'Année : '), String(e.oeuvre.annee)) : null),
        el('p', { class: 'cartel' }, e.oeuvre.cartel),
        e.oeuvre.reel && e.oeuvre.source && !/Source\s*:/.test(e.oeuvre.cartel ?? '') ? el('p', { class: 'source' }, `Source : ${e.oeuvre.source}`) : null,
        liste(pointsCles(e)),
        e.oeuvre.alt ? el('details', {}, el('summary', {}, 'Description de l’œuvre'), el('p', {}, e.oeuvre.alt)) : null,
      );
    } else {
      const enquete = salles.find((s) => s.registre.enquete);
      ajouter(
        el('p', { class: 'surtitre' }, 'Épilogue'),
        el('h2', {}, 'Fin du parcours'),
        el('p', { class: 'cartel' }, 'Merci de votre visite. Les faits réels citent leur source ; les autres découvertes sont imaginées.'),
        el('p', {}, bouton('Recommencer le parcours', { class: 'bouton' }, () => aller(0))),
        el('ul', { class: 'liens' },
          el('li', {}, el('a', { href: '#/3d' }, 'Visiter librement le musée en 3D')),
          enquete ? el('li', {}, el('a', { href: `#/enquete/${enquete.id}` }, 'Mener l’enquête du registre')) : null,
          el('li', {}, el('a', { href: '#/salles' }, 'Revoir les salles')),
          el('li', {}, el('a', { href: '#/' }, 'Retour à l’accueil')),
        ),
      );
    }
    if (e.salle && !camera) ajouter(el('details', {}, el('summary', {}, 'Description de l’image'), el('p', {}, planDe(e)?.alt ?? '')));
    blocs.forEach((b, i) => b.style.setProperty('--i', i));
    const avaitFocus = contenu.contains(document.activeElement);
    contenu.replaceChildren(...blocs);
    if (avaitFocus) fiche.focus({ preventScroll: true });
    fiche.scrollTop = 0;
  }

  /** La fiche se retire pendant le vol et ses lignes arrivent une à une à l'approche. */
  function reveler(delai) {
    clearTimeout(minuterie);
    if (animationsReduites()) return fiche.classList.add('montre');
    fiche.classList.remove('montre');
    minuterie = setTimeout(() => fiche.classList.add('montre'), delai);
  }

  async function montrer3d(e) {
    if (!camera) return reveler(80);
    const demande = rang;
    fiche.classList.remove('montre');
    try {
      const duree = await camera.aller(e);
      if (duree === null || demande !== rang) return;
      toile.classList.add('visible');
      etat.textContent = '';
      reveler(Math.max(80, duree * 700));
    } catch (erreur) {
      console.error(erreur);
      toile.classList.remove('visible'); // l'image fixe reste
      etat.textContent = 'Vue en image fixe.';
      reveler(80);
    }
  }

  function cadrer() {
    if (!camera) return;
    const large = matchMedia('(min-width: 52rem) and (min-aspect-ratio: 1/1)').matches;
    if (large) camera.cadrer((fiche.offsetLeft + fiche.offsetWidth) / 2, 0);
    else camera.cadrer(0, Math.max(0, scene.clientHeight - fiche.offsetTop - 60) / 2);
  }

  function afficher() {
    const e = etapes[rang];
    memoire = e.type === 'fin' ? 0 : rang;
    page.dataset.etape = e.type;
    page.dataset.cle = e.cle;
    lieu.textContent = e.salle?.nom ?? titreEtape(e);
    compteur.textContent = `${rang + 1} / ${etapes.length}`;
    jauge.style.transform = `scaleX(${(rang + 1) / etapes.length})`;
    precedent.setAttribute('aria-disabled', String(rang === 0));
    suivant.setAttribute('aria-disabled', String(rang === etapes.length - 1));
    passer.hidden = rang >= etapes.length - 1;
    passer.textContent = e.salle ? 'Passer la salle' : 'Aller aux salles';
    liens.forEach((l, i) => (i === rang ? l.setAttribute('aria-current', 'step') : l.removeAttribute('aria-current')));
    illustrer(e);
    remplir(e);
    appliquerAnimations();
    annonce.textContent = `Point de vue ${rang + 1} sur ${etapes.length} : ${titreEtape(e)}.`;
    const idSalle = e.salle?.id ?? null;
    if (idSalle !== salleAffichee) {
      salleAffichee = idSalle;
      surSalle(e.salle?.registre ?? null);
    }
    cadrer();
    montrer3d(e);
  }

  function aller(i) {
    const suivante = borner(i, etapes);
    if (suivante === rang) return;
    rang = suivante;
    afficher();
  }

  // Molette : la fiche garde son défilement tant qu'il lui reste de la course.
  const peutDefiler = (cible, sens) => {
    const zone = cible instanceof Element ? cible.closest('.cine-fiche') : null;
    if (!zone || zone.scrollHeight <= zone.clientHeight + 1) return false;
    return sens > 0 ? zone.scrollTop + zone.clientHeight < zone.scrollHeight - 2 : zone.scrollTop > 1;
  };
  const molette = creerMolette();
  page.addEventListener('wheel', (e) => {
    if (e.ctrlKey || sommaire.open || peutDefiler(e.target, Math.sign(e.deltaY))) return;
    e.preventDefault();
    const pas = molette(e.deltaY * (e.deltaMode === 1 ? 16 : 1), e.timeStamp);
    if (pas) aller(rang + pas);
  }, { ...options, passive: false });

  let doigt = null;
  page.addEventListener('pointerdown', (e) => {
    if (e.target.closest('button, a, input, label, summary, .cine-fiche, dialog')) return;
    doigt = { id: e.pointerId, x: e.clientX, y: e.clientY };
  }, options);
  window.addEventListener('pointerup', (e) => {
    if (!doigt || e.pointerId !== doigt.id) return;
    const pas = glissement(e.clientX - doigt.x, e.clientY - doigt.y);
    doigt = null;
    if (pas) aller(rang + pas);
  }, options);
  window.addEventListener('pointercancel', () => (doigt = null), options);

  window.addEventListener('keydown', (e) => {
    if (e.defaultPrevented || e.ctrlKey || e.metaKey || e.altKey || document.querySelector('dialog[open]')) return;
    const cible = e.target instanceof Element ? e.target : null;
    if (cible?.closest('.hubert, input, select, textarea')) return;
    // Sur un bouton ou un lien, Espace garde son rôle d'activation.
    if (e.key === ' ' && cible?.closest('button, a, summary')) return;
    const pas = touche(e.key, e.shiftKey);
    if (!pas) return;
    const sens = pas === 'debut' ? -1 : pas === 'fin' ? 1 : pas;
    if (peutDefiler(cible, sens)) return;
    e.preventDefault();
    if (e.repeat) return;
    aller(pas === 'debut' ? 0 : pas === 'fin' ? etapes.length - 1 : rang + pas);
  }, options);
  window.addEventListener('resize', cadrer, options);

  async function demarrer3d() {
    if (!webgl || !veut3d() || chargement3d) return;
    chargement3d = true;
    etat.textContent = 'Ouverture des salles en 3D…';
    try {
      const { creerCamera3d } = await import('../cinematique/camera3d.js');
      const nouvelle = await creerCamera3d({ conteneur: toile, base, calme: animationsReduites });
      if (arret.signal.aborted || case3d.checked) return nouvelle.arreter();
      camera = nouvelle;
      page.classList.add('en-relief');
      remplir(etapes[rang]);
      fiche.classList.add('montre');
      cadrer();
      const duree = await camera.aller(etapes[rang], { coupe: true });
      if (duree !== null) {
        toile.classList.add('visible');
        etat.textContent = '';
      }
    } catch (erreur) {
      console.error(erreur);
      etat.textContent = 'La 3D n’est pas disponible : visite en images fixes.';
    } finally {
      chargement3d = false;
    }
  }

  case3d.addEventListener('change', () => {
    try {
      localStorage.setItem(CLE_3D, case3d.checked ? 'non' : 'oui');
    } catch {
      /* le choix vaut pour cette page */
    }
    if (case3d.checked) {
      camera?.arreter();
      camera = null;
      toile.classList.remove('visible');
      page.classList.remove('en-relief');
      etat.textContent = '';
      remplir(etapes[rang]);
    } else demarrer3d();
  });

  if (!webgl) etat.textContent = 'La 3D n’est pas disponible : visite en images fixes.';

  page.demarrer = () => {
    afficher();
    demarrer3d();
  };
  page.allerSalle = (id) => aller(id ? rangDeSalle(etapes, id) : 0);
  page.quitter = () => {
    arret.abort();
    clearTimeout(minuterie);
    camera?.arreter();
    camera = null;
  };
  return page;
}
