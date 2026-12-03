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
