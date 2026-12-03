// Ce que Hubert raconte devant une œuvre. Tout vient de la fiche ou est écrit à l'avance :
// aucun fait réel n'est inventé, aucun service extérieur n'est appelé.
import { MENTION_FICTION, MENTION_REEL } from '../salles/registre.js';
import { conseiller } from './logique.js';

/** Année de référence du musée : le présent d'où partent les visiteurs. */
export const PRESENT = 2026;

/** Découpe un texte en phrases courtes, sans rien perdre. */
export function phrases(texte) {
  return String(texte ?? '').split(/\n+|(?<=[.!?…])\s+(?=[A-ZÀ-Ý0-9«])/u).map((p) => p.trim()).filter(Boolean);
}

const ecart = (annee) => Math.max(0, annee - PRESENT);
const ans = (n) => (n > 1 ? `${n} ans` : `${n} an`);

export function repliques(oeuvre, { salle } = {}) {
  const liste = [`Hou hou ! Arrêtons-nous devant « ${oeuvre.titre} ».`];
  liste.push(oeuvre.reel
    ? `${oeuvre.annee ? `Année : ${oeuvre.annee}. ` : ''}${MENTION_REEL}${oeuvre.source ? `, source : ${oeuvre.source}` : ''}.`
    : `${oeuvre.annee ? `Année : ${oeuvre.annee}. ` : ''}${MENTION_FICTION} : le musée la raconte depuis le futur.`);
  liste.push(...phrases(oeuvre.cartel));
  if (oeuvre.annee && !oeuvre.reel) {
    liste.push(`Petit calcul de hibou : un enfant de dix ans en ${PRESENT} aurait ${ans(10 + ecart(oeuvre.annee))} au moment de cette histoire.`);
  } else if (salle) {
    liste.push(`Cette œuvre appartient à la salle « ${salle.nom} » : ${salle.theme.toLowerCase()}.`);
  }
  return liste;
}

/** Questions proposées, avec leurs réponses ; `action` désigne un bouton facultatif. */
export function questions(oeuvre, { salle, anomalie = false, suspecte = false } = {}) {
  const liste = [
    {
      id: 'vrai',
      question: 'Est-ce que c’est vrai ?',
      reponse: oeuvre.reel
        ? `Oui, c’est un fait réel. Source : ${oeuvre.source ?? 'à préciser'}.`
        : 'Non. Cette découverte est imaginée : elle n’a pas eu lieu. Les œuvres marquées « Fait réel » citent leur source.',
    },
  ];
  if (oeuvre.alt) liste.push({ id: 'regarder', question: 'Que faut-il regarder ?', reponse: oeuvre.alt });
  if (oeuvre.annee) {
    const n = ecart(oeuvre.annee);
    liste.push({
      id: 'quand',
      question: 'C’est pour quand ?',
      reponse: oeuvre.reel || !n ? `Cela s’est passé en ${oeuvre.annee}.` : `L’histoire se situe en ${oeuvre.annee}, soit ${ans(n)} après ${PRESENT}.`,
    });
  }
  if (anomalie && suspecte) {
    const conseil = conseiller('fiche', { anomalie, suspecte });
    liste.push({ id: 'registre', question: 'Un souvenir se brouille ?', reponse: conseil.texte, action: conseil.actions[0] });
  } else if (salle) {
    liste.push({ id: 'salle', question: 'Dans quelle salle sommes-nous ?', reponse: `Dans « ${salle.nom} » : ${salle.theme.toLowerCase()}.` });
  }
  return liste;
}
