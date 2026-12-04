// Cartes des salles : une image quand elle existe, sinon un aplat aux couleurs de la salle.
import { el } from './dom.js';
import { chargerManifeste } from './manifeste.js';

export function vitrines(salles, base) {
  const cartes = salles.map((salle, i) => {
    const cadre = el('span', { class: 'cadre', 'aria-hidden': 'true' });
    cadre.style.setProperty('--teinte', salle.palette?.mur ?? '#4b4660');
    cadre.style.setProperty('--eclat', salle.palette?.accent ?? '#c9a45c');
    const lien = el('a', { class: 'vitrine', href: `#/visite/${salle.id}` },
      cadre,
      el('span', { class: 'surtitre' }, `Salle ${i + 1}`),
      el('strong', {}, salle.nom),
      el('span', { class: 'entree-texte' }, `${salle.theme}.`),
    );
    return { salle, cadre, noeud: el('li', {}, lien) };
  });
  chargerManifeste(base).then((manifeste) => {
    for (const { salle, cadre } of cartes) {
      const source = manifeste?.salles?.[salle.id]?.ensemble?.sources?.[0];
      if (source) cadre.append(el('img', { src: `${base}${source.src}`, alt: '', loading: 'lazy', decoding: 'async' }));
    }
  });
  return el('ol', { class: 'vitrines' }, ...cartes.map((c) => c.noeud));
}

/**
 * Répertoire de l'accueil : une ligne par salle, dans l'ordre du plan (numéros de salle), avec la
 * couleur de la salle comme repère, sa vue d'ensemble quand elle existe, son nom et son thème.
 */
export function repertoire(salles, base, ordre) {
  const rang = new Map(ordre.map((id, i) => [id, i + 1]));
  const triees = [...salles].sort((a, b) => (rang.get(a.id) ?? 99) - (rang.get(b.id) ?? 99));
  const lignes = triees.map((salle) => {
    const vignette = el('span', { class: 'repertoire-vignette', 'aria-hidden': 'true' });
    const lien = el('a', { class: 'repertoire-salle', href: `#/visite/${salle.id}` },
      el('span', { class: 'repertoire-numero' }, String(rang.get(salle.id) ?? '')),
      el('span', { class: 'repertoire-nom' }, salle.nom),
      el('span', { class: 'repertoire-theme' }, salle.theme),
      vignette,
    );
    lien.style.setProperty('--couleur-salle', salle.palette?.mur ?? '#555');
    return { salle, vignette, noeud: el('li', {}, lien) };
  });
  chargerManifeste(base).then((manifeste) => {
    for (const { salle, vignette } of lignes) {
      const source = manifeste?.salles?.[salle.id]?.ensemble?.sources?.[0];
      if (source) vignette.append(el('img', { src: `${base}${source.src}`, alt: '', loading: 'lazy', decoding: 'async' }));
    }
  });
  return el('ol', { class: 'repertoire-liste' }, ...lignes.map((l) => l.noeud));
}
