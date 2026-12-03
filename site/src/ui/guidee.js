// Visite guidée au défilement d'une salle. Le défilement reste celui du navigateur :
// on se contente de le lire pour déplacer le cadrage des images fixes.
import { chargerDonnees } from '../salles/chargeur.js';
import { MENTION_FICTION, SALLES, voisines } from '../salles/registre.js';
import { cadreFixe, construirePlans, mouvement, progression } from '../visite-guidee/plans.js';
import { animationsReduites, reduireAnimations } from '../visite-guidee/preference.js';
import { reglageChrono } from './accessible.js';
import { el } from './dom.js';
import { encartEnquete } from './enquete.js';

async function chargerManifeste(base) {
  try {
    const reponse = await fetch(`${base}visite/manifeste.json`, { cache: 'no-cache' });
    return reponse.ok ? await reponse.json() : null;
  } catch {
    return null;
  }
}

function illustration(plan, salle) {
  const { mur = '#4b4660', sol = '#8a6b4f', accent = '#ffd166' } = salle.palette ?? {};
  const fond = el('div', { class: 'plan-image illustration', role: 'img', 'aria-label': plan.alt });
  fond.style.background = `radial-gradient(circle at 50% 55%, ${accent} 0 9%, transparent 9.5%), linear-gradient(${mur} 0 62%, ${sol} 62%)`;
  return fond;
}

function image(plan, salle, base, premier) {
  if (!plan.image) return illustration(plan, salle);
  const { sources, largeur, hauteur } = plan.image;
  const img = el('img', {
    class: 'plan-image',
    alt: plan.alt,
    width: largeur,
    height: hauteur,
    sizes: plan.genre === 'detail' ? '200vw' : '(orientation: portrait) 134vw, 100vw',
    loading: premier ? 'eager' : 'lazy',
    decoding: 'async',
    srcset: sources.map((s) => `${base}${s.src} ${s.w}w`).join(', '),
    src: `${base}${sources[Math.floor(sources.length / 2)].src}`,
  });
  img.addEventListener('error', () => img.replaceWith(illustration(plan, salle)));
  return img;
}

function sommaire(courante) {
  return el(
    'nav',
    { 'aria-label': 'Sommaire des salles' },
    el(
      'ol',
      { class: 'sommaire' },
      ...SALLES.filter((s) => s.ouverte).map((s) =>
        el('li', {}, el('a', { href: `#/accessible/${s.id}`, 'aria-current': s.id === courante.id ? 'page' : undefined }, s.nom)),
      ),
    ),
  );
}

function bouton(texte, action, classe = 'bouton secondaire') {
  const b = el('button', { type: 'button', class: classe }, texte);
  b.addEventListener('click', action);
  return b;
}

export async function pageGuidee(salle, chrono, base) {
  const [donnees, manifeste] = await Promise.all([chargerDonnees(salle, { base }), chargerManifeste(base)]);
  const plans = construirePlans(donnees, manifeste);
  const { precedente, suivante } = voisines(salle.id);
  const titreApres = el('h2', { tabindex: '-1' }, 'Après la visite de la salle');
  const sections = [];
  const doux = () => (animationsReduites() ? 'auto' : 'smooth');

  function allerAu(rang) {
    const section = sections[rang];
    const carte = section.querySelector('.carte-plan');
    section.querySelector('h2').focus({ preventScroll: true });
    carte.scrollIntoView({ block: carte.offsetHeight > innerHeight * 0.75 ? 'start' : 'center', behavior: doux() });
  }

  function passer() {
    titreApres.focus({ preventScroll: true });
    titreApres.scrollIntoView({ block: 'start', behavior: doux() });
  }

  const nomPlan = (plan) => plan.oeuvre?.titre ?? 'Vue d’ensemble';

  plans.forEach((plan, rang) => {
    const { oeuvre } = plan;
    const idTitre = `plan-${plan.cle}`;
    const dernier = rang === plans.length - 1;
    const carte = el(
      'div',
      { class: 'carte-plan' },
      el('p', { class: 'repere' }, `Plan ${rang + 1} sur ${plans.length}`),
      el('h2', { id: idTitre, tabindex: '-1' }, nomPlan(plan)),
      el('p', { class: 'mention' }, MENTION_FICTION),
      oeuvre?.annee ? el('p', { class: 'annee' }, `Année : ${oeuvre.annee}`) : null,
      el('p', {}, oeuvre ? oeuvre.cartel : `${donnees.nom} : ${donnees.theme.toLowerCase()}. ${donnees.oeuvres.length} œuvres à découvrir.`),
      el('details', {}, el('summary', {}, 'Description de l’image'), el('p', {}, plan.alt)),
      oeuvre?.alt && oeuvre.alt !== plan.alt
        ? el('details', {}, el('summary', {}, 'Description de l’œuvre'), el('p', {}, oeuvre.alt))
        : null,
      el(
        'p',
        { class: 'boutons' },
        rang > 0 ? bouton('Plan précédent', () => allerAu(rang - 1)) : null,
        dernier ? bouton('Terminer la séquence', passer, 'bouton') : bouton('Plan suivant', () => allerAu(rang + 1), 'bouton'),
      ),
    );
    const section = el(
      oeuvre ? 'article' : 'section',
      { class: `plan plan-${plan.genre} ${plan.cote}`, 'aria-labelledby': idTitre },
      el('div', { class: 'plan-fond' }, image(plan, salle, base, rang === 0)),
      el('div', { class: 'plan-texte' }, carte),
    );
    section.style.setProperty('--fx', `${plan.foyer[0] * 100}%`);
    section.style.setProperty('--fy', `${plan.foyer[1] * 100}%`);
    sections.push(section);
  });

  const reduire = el('button', { type: 'button', class: 'bouton secondaire bascule' }, 'Réduire les animations');
  const page = el(
    'div',
    { class: 'guidee' },
    el(
      'div',
      { class: 'page' },
      el('nav', { 'aria-label': 'Retour' }, el('a', { href: '#/accessible' }, 'Retour aux salles')),
      el('h1', { tabindex: '-1' }, donnees.nom),
      el('p', { class: 'chapeau' }, `${donnees.theme}. Visite guidée : faites défiler à votre rythme, rien ne démarre seul.`),
      sommaire(salle),
      el('p', { class: 'boutons' }, bouton('Commencer la séquence', () => allerAu(0), 'bouton'), bouton('Passer la séquence', passer), reduire),
      reglageChrono(chrono),
      el(
        'nav',
        { 'aria-label': 'Plans de la salle' },
        el('ol', { class: 'sommaire' }, ...plans.map((p, i) => el('li', {}, bouton(nomPlan(p), () => allerAu(i), 'lien')))),
      ),
      encartEnquete(salle),
    ),
    el('div', { class: 'sequence' }, ...sections),
    el(
      'div',
      { class: 'page' },
      titreApres,
      el(
        'nav',
        { 'aria-label': 'Salles voisines', class: 'retours' },
        el('a', { href: `#/accessible/${precedente.id}` }, `Salle précédente : ${precedente.nom}`),
        el('a', { href: `#/accessible/${suivante.id}` }, `Salle suivante : ${suivante.nom}`),
        el('a', { href: `#/3d/${salle.id}` }, 'Voir cette salle en 3D'),
      ),
      salle.enquete ? el('p', {}, el('a', { href: `#/enquete/${salle.id}` }, 'Mener l’enquête sur le registre de la salle')) : null,
      el('p', {}, el('a', { href: '#/accessible' }, 'Retour aux salles')),
    ),
  );

  const arret = new AbortController();
  let demande = 0;

  function cadrer() {
    demande = 0;
    const calme = animationsReduites();
    sections.forEach((section, rang) => {
      const { top, height } = section.getBoundingClientRect();
      if (!calme && (top > innerHeight * 1.5 || top + height < -innerHeight * 0.5)) return;
      const genre = plans[rang].genre;
      const m = calme ? cadreFixe(genre) : mouvement(progression(top, height, innerHeight), genre, rang);
      section.style.setProperty('--s', m.echelle.toFixed(4));
      section.style.setProperty('--x', `${m.x.toFixed(3)}%`);
      section.style.setProperty('--o', m.opacite.toFixed(3));
    });
  }
  const planifier = () => {
    demande ||= requestAnimationFrame(cadrer);
  };

  function appliquerPreference() {
    const calme = animationsReduites();
    page.classList.toggle('calme', calme);
    reduire.setAttribute('aria-pressed', String(calme));
    cadrer();
  }
  reduire.addEventListener('click', () => {
    reduireAnimations(!animationsReduites());
    appliquerPreference();
  });

  window.addEventListener('scroll', planifier, { passive: true, signal: arret.signal });
  window.addEventListener('resize', planifier, { signal: arret.signal });
  matchMedia('(prefers-reduced-motion: reduce)').addEventListener('change', appliquerPreference, { signal: arret.signal });
  appliquerPreference();

  page.demarrer = planifier;
  page.quitter = () => {
    arret.abort();
    cancelAnimationFrame(demande);
  };
  return page;
}
