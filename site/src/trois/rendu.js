// Moteur de rendu de la visite : WebGPU quand le navigateur le permet, WebGL 2 sinon
// (repli automatique de WebGPURenderer), et chaîne d'images « cinéma » en TSL, commune aux deux.
import { animationsReduites } from '../visite-guidee/preference.js';
import { NoToneMapping, PCFShadowMap, RenderPipeline, Vector3, WebGPURenderer } from 'three/webgpu';
import {
  agxToneMapping, clamp, float, length, luminance, max, mix, mrt, normalView,
  output, pass, pow, rand, screenSize, screenUV, smoothstep, sRGBTransferOETF, uniform, vec2, vec3, vec4,
} from 'three/tsl';
import { ao } from 'three/addons/tsl/display/GTAONode.js';
import { bloom } from 'three/addons/tsl/display/BloomNode.js';
import { dof } from 'three/addons/tsl/display/DepthOfFieldNode.js';

/**
 * Réglages par niveau. `ratio` plafonne la densité de pixels. Les ombres sont figées à tous les
 * niveaux (`ombresVivantes: false`) : les recalculer à chaque image redessinait tout le musée deux
 * ou trois fois de plus (près de 2 500 appels de dessin, 30 ms par image). Le personnage a une
 * ombre de contact à la place (visite.js).
 */
export const QUALITES = {
  elevee: { nom: 'Élevée', ratio: 1.5, ombres: 2048, ombresVivantes: false, ao: true, dof: true, bloom: true },
  moyenne: { nom: 'Moyenne', ratio: 1.25, ombres: 1024, ombresVivantes: false, ao: false, dof: false, bloom: true },
  basse: { nom: 'Basse', ratio: 1, ombres: 512, ombresVivantes: false, ao: false, dof: false, bloom: false },
};
const ORDRE = ['basse', 'moyenne', 'elevee'];
const CLE = 'musee.qualite';

// Réglage du système, ou bouton « Réduire les animations ».
export const mouvementReduit = () => animationsReduites();

/** Niveau demandé s'il existe vraiment (pas « toString » ni « constructor »), sinon « auto ». */
export const qualiteValide = (v) => (typeof v === 'string' && Object.hasOwn(QUALITES, v) ? v : 'auto');

export function preferenceQualite() {
  try {
    return qualiteValide(new URLSearchParams(location.search).get('qualite') ?? localStorage.getItem(CLE));
  } catch {
    return 'auto';
  }
}

/** Choix automatique prudent : élevée seulement sur un ordinateur bien doté avec WebGPU. */
export function qualiteAuto(webgpu) {
  const coeurs = navigator.hardwareConcurrency ?? 4;
  const memoire = navigator.deviceMemory ?? 4; // inconnu (Firefox, Safari) : prudence
  const tactile = matchMedia('(pointer: coarse)').matches;
  if ((tactile && (memoire <= 4 || coeurs <= 6)) || coeurs <= 2) return 'basse';
  if (webgpu && !tactile && coeurs >= 8 && memoire >= 8) return 'elevee';
  return 'moyenne';
}

/**
 * @param {{ forcerWebGL?: boolean }} [options]
 */
export async function creerRendu({ forcerWebGL = new URLSearchParams(location.search).get('rendu') === 'webgl' } = {}) {
  const renderer = new WebGPURenderer({ antialias: true, forceWebGL: forcerWebGL, powerPreference: 'high-performance' });
  await renderer.init();
  const webgpu = Boolean(renderer.backend?.isWebGPUBackend);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = PCFShadowMap;
  renderer.toneMapping = NoToneMapping; // appliqué dans la chaîne d'images

  const choix = preferenceQualite();
  let auto = choix === 'auto';
  let niveau = auto ? qualiteAuto(webgpu) : choix;

  // Paramètres animés depuis la visite.
  const exposition = uniform(1);
  // Ambiance (jour ou nuit, ambiance.js) : facteur d'exposition et teinte appliquée avant la courbe.
  const ambiance = { exposition: 1, teinte: uniform(new Vector3(1, 1, 1)) };
  const instant = uniform(0);
  const grain = uniform(mouvementReduit() ? 0.022 : 0.035);
  const mise = { distance: uniform(3), longueur: uniform(6), bokeh: uniform(0.7) };

  let pipeline = null;
  let scene = null;
  let camera = null;
  let surQualite = () => {};

  function construire() {
    const q = QUALITES[niveau];
    renderer.setPixelRatio(Math.min(devicePixelRatio, q.ratio));
    pipeline?.dispose();
    pipeline = new RenderPipeline(renderer);
    pipeline.outputColorTransform = false;

    const passe = pass(scene, camera);
    if (q.ao) passe.setMRT(mrt({ output, normal: normalView })); // texture en demi-flottants : normale signée
    let couleur = passe.getTextureNode('output');
    if (q.ao) {
      const occlusion = ao(passe.getTextureNode('depth'), passe.getTextureNode('normal'), camera);
      occlusion.resolutionScale = 0.5;
      occlusion.radius.value = 0.35;
      occlusion.distanceExponent.value = 1.5;
      couleur = vec4(couleur.rgb.mul(mix(float(1), occlusion.getTextureNode().r, 0.85)), 1);
    }
    if (q.dof) couleur = dof(couleur, passe.getViewZNode(), mise.distance, mise.longueur, mise.bokeh);
    let lumiere = couleur.rgb.mul(ambiance.teinte);
    if (q.bloom) lumiere = lumiere.add(bloom(couleur, 0.12, 0.3, 1).rgb);

    // Courbe AgX, puis l'étalonnage des images Blender : contraste, saturation, ombres froides, hautes lumières chaudes.
    let c = max(agxToneMapping(lumiere, exposition), vec3(0));
    c = pow(c.div(0.18), vec3(1.14)).mul(0.18);
    const gris = luminance(c);
    c = mix(vec3(gris), c, 1.25);
    c = c.add(vec3(-0.012, -0.002, 0.016).mul(float(1).sub(gris)).mul(0.6)).add(vec3(0.016, 0.006, -0.012).mul(gris));
    c = clamp(c, 0, 1);
    // Vignettage doux, indépendant du format.
    const centre = screenUV.sub(0.5).mul(vec2(screenSize.x.div(screenSize.y), 1));
    c = c.mul(mix(float(0.7), float(1), smoothstep(0.95, 0.3, length(centre))));
    // Grain de film, plus visible dans les tons moyens, après l'encodage sRGB.
    let s = sRGBTransferOETF(c);
    const bruit = rand(screenUV.mul(screenSize).add(vec2(instant.mul(97.3), instant.mul(41.7)))).sub(0.5);
    s = s.add(bruit.mul(grain).mul(float(1).sub(luminance(s).sub(0.5).abs().mul(1.2))));
    pipeline.outputNode = vec4(s, 1);
  }

  // Bascule automatique vers le niveau inférieur si les images sont trop lentes.
  let cumul = 0;
  let images = 0;
  let attente = 3; // secondes avant la première mesure (compilation des shaders)
  function surveiller(dt) {
    if (!auto || niveau === 'basse') return;
    attente -= dt;
    if (attente > 0) return;
    cumul += dt;
    images++;
    if (cumul < 4) return;
    const moyenne = cumul / images;
    cumul = 0;
    images = 0;
    if (moyenne > 1 / 30) {
      niveau = ORDRE[ORDRE.indexOf(niveau) - 1];
      attente = 4;
      construire();
      surQualite(niveau);
    }
  }

  return {
    renderer,
    webgpu,
    exposition,
    ambiance,
    mise,
    canvas: renderer.domElement,
    qualite: () => QUALITES[niveau],
    niveau: () => niveau,
    auto: () => auto,
    /** À appeler une fois la scène et la caméra prêtes. */
    preparer(s, c, rappel = () => {}) {
      scene = s;
      camera = c;
      surQualite = rappel;
      construire();
      surQualite(niveau);
    },
    /** `auto` ou un nom de QUALITES ; le choix est mémorisé sur l'appareil. */
    regler(valeur) {
      auto = valeur === 'auto';
      niveau = auto ? qualiteAuto(webgpu) : valeur;
      try {
        localStorage.setItem(CLE, valeur);
      } catch {
        /* stockage indisponible */
      }
      attente = 3;
      construire();
      surQualite(niveau);
    },
    /**
     * Envoie au GPU les textures d'un objet pas encore ajouté à la scène, une par image : envoyées
     * toutes ensemble à sa première apparition, elles figeaient l'image 200 à 800 ms.
     * (`compileAsync` n'est pas utilisé : vers la cible de la passe, il produit des erreurs de
     * validation WebGPU avec three r187, et vers l'écran il ne prépare pas les bons pipelines.)
     */
    async prechauffer(objet) {
      const textures = new Set();
      objet.traverse((o) => {
        for (const m of [o.material].flat()) {
          if (m) for (const v of Object.values(m)) if (v?.isTexture) textures.add(v);
        }
      });
      for (const texture of textures) {
        renderer.initTexture(texture);
        await new Promise((ok) => requestAnimationFrame(() => ok()));
      }
    },
    rendre(dt, secondes) {
      exposition.value = renderer.toneMappingExposure * ambiance.exposition;
      if (!mouvementReduit()) instant.value = secondes % 100;
      pipeline.render();
      surveiller(dt);
    },
    liberer() {
      pipeline?.dispose();
      renderer.dispose();
    },
  };
}
