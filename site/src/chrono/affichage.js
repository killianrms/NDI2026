// Barre de chrono en haut d'écran.
import { annonce, calculerFin, formater, lireParametre, secondesRestantes } from './logique.js';

const CLE = 'musee.chronoDesactive';

function lirePreference() {
  try {
    return localStorage.getItem(CLE) === 'oui';
  } catch {
    return false;
  }
}

function ecrirePreference(desactive) {
  try {
    localStorage.setItem(CLE, desactive ? 'oui' : 'non');
  } catch {
    /* stockage indisponible : le choix vaut pour cette page */
  }
}

export function creerChrono({ barre, valeur, annonces, surFin, surBattement = () => {}, recherche = location.search }) {
  const parametre = lireParametre(recherche);
  let desactive = parametre.desactive || (parametre.secondes === null && lirePreference());
  let fin = calculerFin(new Date(), parametre);
  let precedent = Infinity;
  let termine = false;

  function battre() {
    barre.hidden = desactive;
    if (desactive || termine) return;
    const reste = secondesRestantes(fin);
    valeur.textContent = formater(reste);
    const message = annonce(precedent, reste);
    if (message) annonces.textContent = message;
    precedent = reste;
    surBattement(reste);
    if (reste === 0) {
      termine = true;
      surFin();
    }
  }

  setInterval(battre, 250);

  return {
    demarrer: battre,
    estDesactive: () => desactive,
    estTermine: () => termine && !desactive,
    definir(valeurDesactive) {
      desactive = valeurDesactive;
      // À la réactivation après la fin, on vise le prochain 8 h 01.
      if (!desactive && (termine || secondesRestantes(fin) === 0)) {
        fin = calculerFin(new Date(), { secondes: null });
        termine = false;
      }
      precedent = Infinity;
      ecrirePreference(desactive);
      battre();
    },
  };
}
