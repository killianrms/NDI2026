// Lecture tolérante du JSON d'une salle : plusieurs noms de champs sont acceptés,
// et tout ce qui manque est complété par les textes de secours du registre.

const sansAccents = (texte) =>
  String(texte)
    .normalize('NFD')
    .replace(/\p{Diacritic}/gu, '')
    .toLowerCase();

const cle = (nom) => sansAccents(nom).replace(/[^a-z0-9]/g, '');

const estObjet = (v) => v !== null && typeof v === 'object' && !Array.isArray(v);

/** Première valeur non vide parmi les noms de champs proposés (casse et accents ignorés). */
function champ(objet, ...noms) {
  if (!estObjet(objet)) return undefined;
  const index = new Map(Object.keys(objet).map((k) => [cle(k), objet[k]]));
  for (const nom of noms) {
    const valeur = index.get(cle(nom));
    if (valeur !== undefined && valeur !== null && valeur !== '') return valeur;
  }
  return undefined;
}

const texte = (v) => {
  if (Array.isArray(v)) return v.filter((x) => typeof x === 'string').join('\n') || undefined;
  return typeof v === 'string' && v.trim() ? v.trim() : undefined;
};

const liste = (v) => (Array.isArray(v) ? v.map(texte).filter(Boolean).slice(0, 4) : undefined);

/** Liste à partir d'un tableau ou d'un dictionnaire { id: objet }. */
function enListe(v) {
  if (Array.isArray(v)) return v.filter(estObjet);
  if (estObjet(v)) {
    return Object.entries(v)
      .filter(([, o]) => estObjet(o))
      .map(([id, o]) => ({ id, ...o }));
  }
  return [];
}

export function lireVecteur(v, zEnHaut = false) {
  let p = null;
  if (Array.isArray(v)) p = v.slice(0, 3);
  else if (estObjet(v)) p = [champ(v, 'x'), champ(v, 'y'), champ(v, 'z')];
  if (!p || p.length < 3) return null;
  p = p.map(Number);
  if (!p.every(Number.isFinite)) return null;
  // Repère Blender (Z vers le haut) vers repère glTF (Y vers le haut).
  return zEnHaut ? [p[0], p[2], 0 - p[1]] : p;
}

function lireCouleur(v) {
  if (typeof v === 'string' && /^#?[0-9a-f]{6}$/i.test(v)) return '#' + v.replace('#', '');
  if (Array.isArray(v) && v.length >= 3) {
    const n = v.slice(0, 3).map(Number);
    if (!n.every(Number.isFinite)) return '#ffffff';
    const echelle = Math.max(...n) > 1 ? 1 : 255;
    return (
      '#' +
      n
        .map((x) => Math.round(Math.min(255, Math.max(0, x * echelle))))
        .map((x) => x.toString(16).padStart(2, '0'))
        .join('')
    );
  }
  return '#ffffff';
}

function estZEnHaut(racine) {
  const repere = champ(racine, 'repere', 'axes', 'coordonnees', 'coordinate_system', 'up_axis', 'up');
  if (typeof repere !== 'string') return false;
  const r = sansAccents(repere);
  if (r.includes('gltf') || r.includes('three') || r.startsWith('y')) return false;
  return r.includes('blender') || r.startsWith('z') || /z.?up/.test(r);
}

const idCourt = (id) => cle(id).replace(/^oeuvre/, '');

function normaliserOeuvre(brute) {
  const cartelBrut = champ(brute, 'cartel');
  const source = estObjet(cartelBrut) ? { ...brute, ...cartelBrut } : brute;
  const annee = Number(champ(source, 'annee', 'an', 'year', 'date'));
  const estReel = champ(brute, 'reel', 'fait_reel');
  const fiction = champ(brute, 'fiction');
  const mention = sansAccents(champ(brute, 'mention') ?? '');
  let reel;
  if (estReel === true || mention.includes('fait reel')) reel = true;
  else if (estReel === false || fiction === true || mention.includes('imagin')) reel = false;
  return {
    reel,
    source: texte(champ(brute, 'source', 'sources', 'reference')),
    id: texte(champ(brute, 'id', 'objet', 'nom_objet', 'object', 'name')),
    annee: Number.isFinite(annee) && annee > 0 ? annee : undefined,
    titre: texte(champ(source, 'titre', 'title', 'nom')),
    noeud: texte(champ(brute, 'noeud', 'node')),
    points: liste(champ(source, 'points_cles', 'points')),
    cartelNoeud: texte(champ(brute, 'cartel_noeud', 'noeud_cartel')),
    cartel: texte(
      typeof cartelBrut === 'string' ? cartelBrut : champ(source, 'texte_cartel', 'texte', 'text', 'description'),
    ),
    alt: texte(
      champ(source, 'texte_alternatif', 'alternative_textuelle', 'texte_alt', 'alt', 'alt_text',
        'alternative', 'description_accessible'),
    ),
  };
}

function fusionnerOeuvres(secours, brutes) {
  const resultat = secours.map((o) => ({ ...o }));
  const reprises = new Set();
  const nouvelles = [];
  for (const brute of brutes.map(normaliserOeuvre)) {
    const cible = resultat.find(
      (o) =>
        (brute.id && idCourt(o.id) === idCourt(brute.id)) || (brute.titre && cle(o.titre) === cle(brute.titre)),
    );
    const definis = Object.fromEntries(Object.entries(brute).filter(([, v]) => v !== undefined));
    if (cible) {
      // L'identifiant du registre est conservé ; `noeud` désigne l'objet dans la scène.
      if (brute.id && brute.id !== cible.id) definis.noeud ??= brute.id;
      delete definis.id;
      // Texte de la forme simple du registre, si la salle provisoire ne peut pas reprendre l'objet du GLB.
      if (definis.alt && cible.forme) definis.altSecours = cible.alt;
      Object.assign(cible, definis);
      reprises.add(cible);
    } else if (brute.id && brute.titre) {
      nouvelles.push({ cartel: '', alt: '', ...definis });
    }
  }
  // Si le fichier de la salle apporte d'autres œuvres, les provisoires qu'il ignore disparaissent.
  return nouvelles.length ? [...resultat.filter((o) => reprises.has(o)), ...nouvelles] : resultat;
}

function normaliserLumiere(brute, zEnHautGlobal) {
  const zEnHaut = zEnHautGlobal || estZEnHaut(brute);
  const type = sansAccents(champ(brute, 'type', 'genre', 'kind') ?? 'point');
  let genre = 'point';
  if (/spot|projecteur/.test(type)) genre = 'spot';
  else if (/sun|soleil|direction/.test(type)) genre = 'directionnelle';
  else if (/area|surface|zone|rect/.test(type)) genre = 'surface';
  else if (/ambi|hemi|world|monde/.test(type)) genre = 'ambiante';

  const watts = Number(champ(brute, 'watts', 'puissance_w', 'puissance', 'energie', 'energy', 'power'));
  const directe = Number(champ(brute, 'intensite', 'intensity', 'candela'));
  let intensite = null;
  if (Number.isFinite(directe)) intensite = directe;
  else if (Number.isFinite(watts)) {
    intensite = genre === 'directionnelle' || genre === 'ambiante' ? watts : watts / (4 * Math.PI);
  }

  return {
    genre,
    couleur: lireCouleur(champ(brute, 'couleur', 'color', 'colour')),
    intensite: intensite === null ? null : Math.min(200, Math.max(0, intensite)),
    position: lireVecteur(champ(brute, 'position', 'pos', 'location'), zEnHaut),
    cible: lireVecteur(champ(brute, 'cible', 'target', 'vise'), zEnHaut),
    portee: Number(champ(brute, 'portee', 'distance', 'range')) || 0,
    // Angle total du cône (spot_size de Blender).
    angle: Number(champ(brute, 'angle', 'spot_size')) || null,
    penombre: Number(champ(brute, 'penombre', 'spot_blend') ?? 0.5),
    ombre: champ(brute, 'ombre', 'shadow') === true,
  };
}

/** Réglages de rendu conseillés par la salle, tous facultatifs. */
function normaliserRendu(brut) {
  const reglages = champ(brut, 'renderer') ?? brut;
  const ambiance = champ(brut, 'ambiance');
  const exposition = Number(champ(reglages, 'toneMappingExposure', 'exposition'));
  const force = Number(champ(ambiance, 'intensite', 'intensity'));
  return {
    agx: /agx/i.test(String(champ(reglages, 'toneMapping') ?? '')),
    exposition: exposition > 0 ? Math.min(exposition, 4) : 1,
    ambiance: Number.isFinite(force)
      ? {
          ciel: lireCouleur(champ(ambiance, 'ciel', 'sky')),
          sol: lireCouleur(champ(ambiance, 'sol', 'ground')),
          intensite: Math.min(3, Math.max(0, force)),
        }
      : null,
  };
}

function normaliserDepart(brut, zEnHautGlobal) {
  if (!brut) return null;
  if (Array.isArray(brut)) {
    const position = lireVecteur(brut, zEnHautGlobal);
    return position ? { position, cible: null } : null;
  }
  const zEnHaut = zEnHautGlobal || estZEnHaut(brut);
  const position = lireVecteur(champ(brut, 'position', 'pos', 'location') ?? brut, zEnHaut);
  if (!position) return null;
  return { position, cible: lireVecteur(champ(brut, 'cible', 'regarde', 'target', 'look_at'), zEnHaut) };
}

/**
 * @param {object} salle entrée du registre
 * @param {unknown} json contenu du fichier JSON, ou null s'il est absent
 */
export function normaliserSalle(salle, json) {
  let racine = estObjet(json) ? json : {};
  const imbriquee = champ(racine, 'salle', 'room');
  if (estObjet(imbriquee)) racine = { ...racine, ...imbriquee };
  const zEnHaut = estZEnHaut(racine);
  const oeuvres = fusionnerOeuvres(salle.oeuvres ?? [], enListe(champ(racine, 'oeuvres', 'artworks', 'works', 'objets')));
  return {
    id: salle.id,
    nom: salle.nom,
    theme: salle.theme,
    palette: salle.palette,
    disposition: texte(champ(racine, 'disposition')), // lu pour hall.json seulement
    gabarit: texte(champ(racine, 'gabarit')), // `nef-15x20` attendu (disposition.js)
    oeuvres: oeuvres.sort((a, b) => (a.annee ?? 0) - (b.annee ?? 0)),
    lumieres: enListe(champ(racine, 'lumieres', 'lights', 'eclairages')).map((l) => normaliserLumiere(l, zEnHaut)),
    rendu: normaliserRendu(champ(racine, 'rendu_threejs', 'rendu')),
    depart: normaliserDepart(
      champ(racine, 'depart_visiteur', 'depart', 'position_depart', 'position_de_depart', 'start', 'spawn'),
      zEnHaut,
    ),
  };
}
