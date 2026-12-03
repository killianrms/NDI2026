// Dessin original d'Hubert, hibou venu de 2046.
const SVG = `
<svg viewBox="0 0 64 64" width="56" height="56" aria-hidden="true" focusable="false">
  <path d="M32 3v8" stroke="#7fe0d4" stroke-width="2.5" stroke-linecap="round"/>
  <circle cx="32" cy="4" r="3" fill="#7fe0d4"/>
  <path d="M11 9l12 8h18l12-8-3 17c3 5 4 10 4 14 0 13-10 21-22 21S10 53 10 40c0-4 1-9 4-14z" fill="#8a6bd1"/>
  <ellipse cx="32" cy="47" rx="13" ry="12" fill="#e9dcff"/>
  <path d="M25 44l3 3 3-3M33 44l3 3 3-3M29 51l3 3 3-3" fill="none" stroke="#8a6bd1" stroke-width="2"/>
  <g class="yeux">
    <circle cx="23" cy="28" r="9" fill="#fff" stroke="#7fe0d4" stroke-width="3"/>
    <circle cx="41" cy="28" r="9" fill="#fff" stroke="#7fe0d4" stroke-width="3"/>
    <circle cx="24" cy="29" r="3.8" fill="#17130a"/>
    <circle cx="40" cy="29" r="3.8" fill="#17130a"/>
  </g>
  <path d="M32 33l-4 4 4 6 4-6z" fill="#ffd166"/>
  <path d="M23 60v3M27 60v3M37 60v3M41 60v3" stroke="#ffd166" stroke-width="2.5" stroke-linecap="round"/>
</svg>`;

export function hibou() {
  const modele = document.createElement('template');
  modele.innerHTML = SVG.trim(); // contenu constant, aucune donnée externe
  return modele.content.firstChild;
}
