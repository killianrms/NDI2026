// Hubert, le hibou-guide : préférences, rythme des interventions et conseils.
// Tout est écrit à l'avance : aucun service extérieur n'est appelé.

export const FREQUENCES = {
  souvent: { libelle: 'Souvent', pause: 10_000, immobile: 12_000 },
  parfois: { libelle: 'Parfois', pause: 45_000, immobile: 25_000 },
  rarement: { libelle: 'Rarement', pause: 180_000, immobile: 75_000 },
  // Bonus du défi CESI : la mascotte d'antan, volontairement envahissante, pour comparer avec le réglage sobre.
  clippy: { libelle: 'Mode Clippy (insistant, pour comparer)', pause: 0, immobile: 5_000, relance: 20_000 },
};

/** Répliques du mode Clippy : il veut aider, tout le temps, même quand rien ne l'exige. */
export const REPLIQUES_CLIPPY = [
  'On dirait que vous visitez un musée ! Voulez-vous de l’aide pour visiter un musée ?',
  'Vous regardez une œuvre ! Je peux vous expliquer ce qu’est une œuvre.',
  'Cela fait vingt secondes que je n’ai rien dit. Tout va bien ? Vraiment ?',
  'Astuce : pour avancer, il faut avancer. Voulez-vous que je vous le redise ?',
  'Je remarque que vous n’avez pas cliqué sur moi. Est-ce un oubli ?',
  'Hou hou ! Je suis toujours là ! Juste au cas où.',
];
export const repliqueClippy = (rang) => REPLIQUES_CLIPPY[((rang % REPLIQUES_CLIPPY.length) + REPLIQUES_CLIPPY.length) % REPLIQUES_CLIPPY.length];

export function normaliserPreferences(brut, { petitEcran = false } = {}) {
  const p = brut && typeof brut === 'object' ? brut : {};
  return {
    reduit: typeof p.reduit === 'boolean' ? p.reduit : petitEcran,
    silence: p.silence === true,
    frequence: Object.hasOwn(FREQUENCES, p.frequence) ? p.frequence : 'parfois',
  };
}

/** Hubert peut-il intervenir de lui-même ? Le silence prime (sauf en mode Clippy, qui l'ignore exprès) ; l'urgence ignore la pause. */
export function peutIntervenir(preferences, derniere, maintenant, urgent = false) {
  if (preferences.silence && preferences.frequence !== 'clippy') return false;
  return urgent || maintenant - derniere >= FREQUENCES[preferences.frequence].pause;
}

/** Palier d'alerte du chrono : 'cinq', 'une' ou null. */
export function palierChrono(reste) {
  if (reste <= 0 || reste > 300) return null;
  return reste <= 60 ? 'une' : 'cinq';
}

const conseil = (texte, ...actions) => ({ texte, actions });
const action = (id, libelle) => ({ id, libelle });

const ENQUETER = action('enquete', 'Examiner les données');
const OEUVRE = action('oeuvre', 'Me conduire devant une œuvre');
const DEPART = action('depart', 'Revenir au point de départ');

export function conseiller(situation, c = {}) {
  switch (situation) {
    case 'accueil': {
      const raison = !c.webgl
        ? 'Votre appareil ne semble pas pouvoir afficher la 3D : la visite cinématique vous montre alors des images et leurs textes.'
        : c.mouvementReduit
          ? 'Vous préférez limiter les animations : la visite cinématique passe alors d’une vue à l’autre sans mouvement.'
          : c.tactile
            ? 'En visite libre, vous marcherez avec les boutons à l’écran. La visite cinématique vous guide d’un simple glissement.'
            : 'En visite libre, vous marchez au clavier. La visite cinématique vous guide, texte à l’appui.';
      return conseil(
        `Hou hou ! Je suis Hubert, je reviens de 2046 pour vous guider. ${raison}`,
        action('accessible', 'Ouvrir la visite cinématique'),
        ...(c.webgl ? [action('3d', 'Ouvrir la visite 3D')] : []),
      );
    }
    case 'menu':
      return conseil(
        'Six salles sont ouvertes. Je vous conseille Les Hasards Heureux : un souvenir y demande une enquête.',
        action('salle', 'Entrer dans Les Hasards Heureux'),
      );
    case 'salle':
      if (c.enquete === false) {
        return conseil('Molette, glissement, flèches ou « Suivant » : la caméra passe d’un point de vue à l’autre. Chaque œuvre porte sa mention : « Fait réel », avec sa source, ou « Découverte imaginée ».',
          action('salles', 'Voir la liste des salles'));
      }
      return c.anomalie
        ? conseil('Un souvenir se brouille : le registre de cette salle compte une découverte de façon suspecte. Voulez-vous vérifier ?', ENQUETER)
        : conseil('Le registre de la salle est corrigé. Votre décision reste consultable dans le journal de l’enquête.',
            action('enquete', 'Revoir le journal'));
    case '3d':
      return conseil(
        `${c.tactile ? 'Utilisez les boutons pour marcher et glissez le doigt pour regarder.' : 'Marchez avec ZQSD ou WASD, tournez avec les flèches, examinez avec E.'} Les salles donnent sur le hall central : on passe de l’une à l’autre en marchant${c.tactile ? '' : ', et M ouvre la liste des salles'}.${c.anomalie ? ' Au fait, le registre de la salle contient une anomalie à vérifier.' : ''}`,
        OEUVRE,
        ...(c.anomalie ? [ENQUETER] : []),
      );
    case 'immobile':
      return conseil('Vous êtes immobile depuis un moment. Je peux vous conduire devant une œuvre.', OEUVRE, DEPART);
    case 'coince':
      return conseil('Il y a un obstacle devant vous. Tournez-vous ou reculez, ou laissez-moi vous dégager.', DEPART, OEUVRE);
    case 'fiche':
      return c.anomalie && c.suspecte
        ? conseil('Cette découverte semble apparaître deux fois dans le registre de la salle. Les sources vous diront la vérité.', ENQUETER)
        : conseil(`${c.reel ? 'C’est un fait réel : sa source est citée.' : 'Cette découverte est imaginée.'} Le texte complet de la fiche est disponible ci-dessous. Pour revenir à la salle, appuyez sur Échap ou sur Quitter.`);
    case 'chrono':
      return conseil(
        c.palier === 'une'
          ? 'Plus qu’une minute avant la fermeture ! Vous pouvez retirer la limite de temps.'
          : 'Moins de cinq minutes avant la fermeture. Vous pouvez retirer la limite de temps.',
        action('sans-chrono', 'Désactiver le chrono'),
      );
    case 'enquete':
      if (c.decision === 'acceptee') return conseil('Correction consignée. Vous pouvez changer d’avis : une nouvelle décision s’ajoutera au journal.');
      if (c.decision === 'a-verifier') return conseil('L’anomalie reste à vérifier. Comparez les sources des fiches signalées par le rejeu, puis revenez décider.');
      return c.rejoue
        ? conseil('Comparez les deux résultats, choisissez, puis écrivez votre motif. Aucune des deux réponses n’efface les sources.')
        : conseil('Lisez d’abord les sources et la règle, puis appuyez sur « Rejouer le calcul » pour trouver où le total s’écarte.');
    case 'fin':
      return conseil('Le musée a fermé, mais rien ne presse : « Continuer sans chrono » rouvre la visite.');
    default:
      return conseil('Je suis là si vous avez besoin d’aide.');
  }
}
