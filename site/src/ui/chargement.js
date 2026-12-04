import { etatChargement } from '../trois/chargement.js';
import { el } from './dom.js';

const FONDU = 600; // ms, comme dans style.css

/** Écran de chargement posé sur la visite 3D. `etat` est complété par visite.js. */
export function creerEcranChargement(conteneur, { total, reduit = false }) {
  const etat = { total, hall: false, pretes: 0, echecs: 0, force: false };
  const debut = performance.now();
  const barre = el('progress', { max: '1', value: '0', 'aria-label': 'Chargement du musée' });
  const texte = el('p', { role: 'status' }, 'Ouverture du hall…');
  const bouton = el('button', { type: 'button', class: 'bouton', hidden: true }, 'Entrer maintenant');
  const ecran = el(
    'div',
    { class: reduit ? 'chargement sans-animation' : 'chargement' },
    el('h2', {}, 'Musée des réussites de l’Humanité'),
    barre,
    texte,
    bouton,
    el('p', { class: 'chargement-liens' }, el('a', { href: '#/' }, 'Accueil'), el('a', { href: '#/visite' }, 'Visite cinématique')),
  );
  conteneur.append(ecran);

  function actualiser() {
    const e = etatChargement({ ...etat, ecoule: performance.now() - debut });
    barre.value = e.progression;
    const message = etat.hall ? `Salles prêtes : ${etat.pretes} sur ${total}` : 'Ouverture du hall…';
    const suite = etat.force && !e.fini ? ' Entrée dès que le hall est prêt.' : '';
    if (texte.textContent !== message + suite) texte.textContent = message + suite;
    // Une fois affiché, le bouton reste : le retirer ferait perdre le focus.
    if (e.bouton) bouton.hidden = false;
    return e;
  }
  const minuterie = setInterval(actualiser, 250);
  bouton.addEventListener('click', () => {
    etat.force = true;
    actualiser();
  });

  const retirer = () => {
    clearInterval(minuterie);
    ecran.remove();
  };
  return {
    etat,
    actualiser,
    retirer,
    /** Disparition en fondu (immédiate en mouvement réduit). */
    fermer() {
      clearInterval(minuterie);
      barre.value = 1;
      ecran.classList.add('parti');
      return new Promise((ok) => setTimeout(() => {
        const avaitLeFocus = ecran.contains(document.activeElement);
        retirer();
        ok(avaitLeFocus);
      }, reduit ? 0 : FONDU));
    },
  };
}
