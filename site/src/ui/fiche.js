// Fiche d'une œuvre. La boîte de dialogue native gère le piège à focus et Échap.
import { MENTION_FICTION } from '../salles/registre.js';

export function creerFiche(dialogue) {
  const champ = (nom) => dialogue.querySelector(`[data-fiche-${nom}]`);
  let retour = null;

  dialogue.addEventListener('close', () => {
    if (retour?.isConnected) retour.focus({ preventScroll: true });
    retour = null;
  });

  return {
    ouvrir(oeuvre, focusRetour = document.activeElement) {
      if (dialogue.open) return;
      retour = focusRetour;
      champ('mention').textContent = MENTION_FICTION;
      champ('titre').textContent = oeuvre.titre;
      champ('annee').textContent = oeuvre.annee ? `Année : ${oeuvre.annee}` : '';
      champ('texte').textContent = oeuvre.cartel;
      const alt = champ('alt');
      alt.textContent = oeuvre.alt ?? '';
      alt.hidden = alt.previousElementSibling.hidden = !oeuvre.alt;
      dialogue.showModal();
    },
    fermer() {
      retour = null;
      if (dialogue.open) dialogue.close();
    },
    estOuverte: () => dialogue.open,
  };
}
