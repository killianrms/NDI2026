// Table de jeu ouverte par-dessus la visite 3D : on joue devant la machine, sans quitter le musée.
// La boîte de dialogue native gère le piège à focus, l'arrière-plan inerte et Échap.
import { el } from './dom.js';

export function creerTable(dialogue) {
  let retour = null;
  let surFermeture = null;
  const titre = el('h2', { id: 'table-titre' });
  const corps = el('div', { class: 'table-corps' });
  const fermer = el('button', { type: 'button', class: 'bouton secondaire' }, 'Revenir dans la salle (Échap)');
  fermer.addEventListener('click', () => dialogue.close());
  dialogue.replaceChildren(el('div', { class: 'table-entete' }, titre, fermer), corps);
  dialogue.addEventListener('close', () => {
    corps.replaceChildren();
    const fin = surFermeture;
    surFermeture = null;
    fin?.();
    if (retour?.isConnected) retour.focus({ preventScroll: true });
    retour = null;
  });

  return {
    /** Ouvre `contenu` (un jeu) sous le titre donné ; `quand` est appelé à la fermeture. */
    ouvrir(contenu, nom, { focusRetour = document.activeElement, quand } = {}) {
      if (dialogue.open) dialogue.close();
      retour = focusRetour;
      surFermeture = quand;
      titre.textContent = nom;
      corps.replaceChildren(contenu);
      corps.scrollTop = 0;
      dialogue.showModal();
      // Le titre de la page de jeu devient un sous-titre : le nom est déjà dans l'en-tête.
      contenu.querySelector('h1')?.setAttribute('aria-level', '3');
      (contenu.querySelector('.jeu-commandes .bouton:not([disabled]), button:not([disabled]):not([hidden])') ?? fermer).focus();
    },
    fermer() {
      retour = null;
      if (dialogue.open) dialogue.close();
    },
    estOuverte: () => dialogue.open,
  };
}
