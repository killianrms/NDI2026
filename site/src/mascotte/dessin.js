// Logo d'Hubert : portrait du hibou sculpté (rendu Blender, musee/scripts/hubert_hibou.py --logo),
// fond transparent. Enveloppé dans un <svg> pour garder les tailles déjà réglées en CSS (… svg).
const BASE = import.meta.env?.BASE_URL ?? '/';
const SVG_NS = 'http://www.w3.org/2000/svg';
export const URL_LOGO = `${BASE}modeles/hibou-logo.png`;

export function hibou() {
  const svg = document.createElementNS(SVG_NS, 'svg');
  svg.setAttribute('viewBox', '0 0 64 64');
  svg.setAttribute('width', '56');
  svg.setAttribute('height', '56');
  svg.setAttribute('aria-hidden', 'true');
  svg.setAttribute('focusable', 'false');
  svg.classList.add('hibou-logo');
  const image = document.createElementNS(SVG_NS, 'image');
  image.setAttribute('href', URL_LOGO);
  image.setAttribute('width', '64');
  image.setAttribute('height', '64');
  image.setAttribute('preserveAspectRatio', 'xMidYMid meet');
  svg.append(image);
  return svg;
}
