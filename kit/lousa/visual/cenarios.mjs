// Cenários e tokens de estilo 2D / 2.5D: servem a qualquer assunto. Todas as cores saem de COR, então seguem o tema da marca.
// Cada cenário devolve string SVG pura, com camadas nomeadas para paralaxe GSAP (`<id>-fundo`, `<id>-meio`, `<id>-piso`, ...).
// `data-piso` e `data-caixa` são lidos pela conferência da estrutura corporal (skill estrutura-corporal-2d).
import { COR } from "./cores.mjs";
import { mix, TINTA } from "./desenho.mjs";

export const ESTILOS_TOKENS = {
  editorial: {
    nome: "Editorial 2.5D", tecnica: "2.5D",
    fundo: mix(COR.claro, COR.branco, 0.4), corTexto: COR.fundo, corDestaque: COR.destaque, corAcento: COR.ouro, piso: mix(COR.claro, COR.fundo, 0.22),
    curvaCamera: "cubic-bezier(.695, 0, .29, 1)", curvaEntrada: "cubic-bezier(.35, 0, 0, 1)",
  },
  lousa: {
    nome: "Lousa com textura", tecnica: "2D",
    fundo: mix(COR.claro, COR.branco, 0.6), corTexto: COR.fundo, corDestaque: COR.fundo, corAcento: COR.ouro, piso: mix(COR.claro, COR.branco, 0.6),
    curvaCamera: "cubic-bezier(.35, 0, 0, 1)", curvaEntrada: "cubic-bezier(.825, 0, .15, 1)",
  },
  cinema: {
    nome: "Palco de cinema", tecnica: "2.5D",
    fundo: COR.fundo, corTexto: COR.claro, corDestaque: COR.destaque, corAcento: COR.medida, piso: mix(COR.fundo, COR.destaque, 0.22),
    rimFilter: "url(#rim-destaque)",
    curvaCamera: "cubic-bezier(.695, 0, .29, 1)", curvaEntrada: "cubic-bezier(.825, 0, .15, 1)",
  },
};

export const estiloPalco = (nome) => ESTILOS_TOKENS[nome] || ESTILOS_TOKENS.editorial;

function dims(formato = "16x9") {
  return formato === "9x16" ? { W: 1080, H: 1920 } : { W: 1920, H: 1080 };
}

// ---------- 1. editorial (parede iluminada, janelas com feixes de luz e piso) ----------
export function cenarioEditorial({ id = "cen-ed", formato = "16x9", pisoY } = {}) {
  const { W, H } = dims(formato), T = ESTILOS_TOKENS.editorial;
  const py = pisoY ?? Math.round(H * 0.67);
  const nJan = formato === "9x16" ? 3 : 5;
  const jw = Math.round((W - 220) / nJan);
  let janelas = "", feixes = "";
  for (let i = 0; i < nJan; i++) {
    const jx = 110 + i * jw + 18, jl = jw - 36;
    janelas += `<rect x="${jx}" y="132" width="${jl}" height="220" rx="6" fill="${COR.branco}" stroke="${mix(T.piso, COR.fundo, 0.25)}" stroke-width="4"/>`
      + `<line x1="${jx + jl / 2}" y1="132" x2="${jx + jl / 2}" y2="352" stroke="${T.piso}" stroke-width="3"/>`;
    feixes += `<polygon points="${jx},352 ${jx + jl},352 ${jx + jl + 260},${py} ${jx + 180},${py}" fill="${COR.branco}" opacity=".3"/>`;
  }
  return `<g id="${id}">
    <defs>
      <linearGradient id="${id}-parede" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${mix(T.fundo, COR.fundo, 0.12)}"/><stop offset="100%" stop-color="${T.fundo}"/>
      </linearGradient>
    </defs>
    <g id="${id}-fundo">
      <rect x="-120" y="0" width="${W + 240}" height="${py}" fill="url(#${id}-parede)"/>
    </g>
    <g id="${id}-meio">
      ${janelas}${feixes}
      <rect x="-120" y="${py - 26}" width="${W + 240}" height="26" fill="${mix(T.piso, COR.fundo, 0.15)}"/>
    </g>
    <g id="${id}-piso">
      <rect x="-160" y="${py}" width="${W + 320}" height="${H - py + 120}" fill="${T.piso}" data-piso="1"/>
      <rect x="-160" y="${py + 28}" width="${W + 320}" height="${H - py}" fill="${mix(T.piso, COR.fundo, 0.08)}" data-piso="1"/>
    </g>
  </g>`;
}

// ---------- 2. lousa (papel com pontos, prancheta com fita e nota) ----------
export function cenarioLousa({ id = "cen-lo", formato = "16x9", titulo = "", comNota = true } = {}) {
  const { W, H } = dims(formato), T = ESTILOS_TOKENS.lousa;
  const vert = formato === "9x16";
  const cx = vert ? 76 : 110, cy = vert ? 240 : 120;
  const cw = vert ? W - 152 : 1160, ch = 760;
  const fita = mix(COR.ouro, COR.branco, 0.6);

  const nota = comNota ? `<g id="${id}-nota" transform="translate(${cx - 24} ${cy + ch - 130}) rotate(-4)">
    <rect x="8" y="8" width="290" height="175" rx="14" fill="${COR.fundo}"/>
    <rect x="0" y="0" width="290" height="175" rx="14" fill="${COR.branco}" stroke="${TINTA}" stroke-width="3"/>
    ${[52, 84, 116].map((y, i) => `<line x1="30" y1="${y}" x2="${i === 2 ? 180 : 260}" y2="${y}" stroke="${COR.destaque}" stroke-width="8" stroke-linecap="round"/>`).join("")}
    <rect x="-18" y="2" width="66" height="22" rx="2" fill="${fita}" opacity=".92" transform="rotate(-32 15 13)"/>
    <rect x="242" y="148" width="66" height="22" rx="2" fill="${fita}" opacity=".92" transform="rotate(-32 275 159)"/>
  </g>` : "";

  return `<g id="${id}">
    <defs>
      <pattern id="${id}-pontos" width="32" height="32" patternUnits="userSpaceOnUse">
        <circle cx="16" cy="16" r="1.9" fill="${mix(COR.claro, COR.fundo, 0.15)}"/>
      </pattern>
    </defs>
    <g id="${id}-fundo">
      <rect x="0" y="0" width="${W}" height="${H}" fill="${T.fundo}" data-piso="1"/>
      <rect x="0" y="0" width="${W}" height="${H}" fill="url(#${id}-pontos)"/>
      <rect x="0" y="${H - 18}" width="${W}" height="18" fill="${COR.fundo}"/>
    </g>
    <g id="${id}-prancheta" data-caixa="1">
      <rect x="${cx - 18}" y="${cy - 18}" width="${cw}" height="${ch}" rx="20" fill="${COR.branco}" stroke="${TINTA}" stroke-width="3" transform="rotate(-2.4 ${cx + cw / 2} ${cy + ch / 2})"/>
      <rect x="${cx + 14}" y="${cy + 14}" width="${cw}" height="${ch}" rx="20" fill="${COR.fundo}"/>
      <rect x="${cx}" y="${cy}" width="${cw}" height="${ch}" rx="20" fill="${COR.branco}" stroke="${TINTA}" stroke-width="3.2"/>
      <path d="M${cx + 20},${cy} L${cx + cw - 20},${cy} Q${cx + cw},${cy} ${cx + cw},${cy + 20} L${cx + cw},${cy + 62} L${cx},${cy + 62} L${cx},${cy + 20} Q${cx},${cy} ${cx + 20},${cy}Z" fill="${COR.fundo}"/>
      ${[COR.branco, COR.destaque, COR.ouro].map((c, i) => `<circle cx="${cx + 34 + i * 26}" cy="${cy + 31}" r="8" fill="${c}"/>`).join("")}
      <text x="${cx + 120}" y="${cy + 40}" font-family="Rotulo" font-weight="800" font-size="22" fill="${COR.claro}" letter-spacing="2">${titulo}</text>
    </g>
    ${nota}
  </g>`;
}

// ---------- 3. cinema (palco escuro, holofotes e luz de recorte; no 16x9, área limpa de título à esquerda) ----------
export function cenarioCinema({ id = "cen-ci", formato = "16x9", pisoY } = {}) {
  const { W, H } = dims(formato), T = ESTILOS_TOKENS.cinema;
  const py = pisoY ?? Math.round(H * 0.72);
  const spots = formato === "9x16"
    ? [[220, 80, 320], [540, 60, 420], [860, 80, 320]]
    : [[680, 70, 380], [1080, 50, 480], [1500, 70, 420], [1820, 90, 340]];
  const feixes = spots.map(([sx, sy, spread], i) =>
    `<polygon points="${sx - 18},${sy} ${sx + 18},${sy} ${sx + spread},${py + 120} ${sx - spread},${py + 120}" fill="url(#${id}-feixe)" opacity="${i === 1 ? 0.24 : 0.16}"/>`
    + `<ellipse cx="${sx}" cy="${sy}" rx="22" ry="10" fill="${COR.claro}" opacity=".9"/>`
  ).join("");

  return `<g id="${id}">
    <defs>
      <linearGradient id="${id}-bg" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${COR.fundo}"/><stop offset="65%" stop-color="${mix(COR.fundo, COR.destaque, 0.14)}"/><stop offset="100%" stop-color="${COR.fundo}"/>
      </linearGradient>
      <linearGradient id="${id}-feixe" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0%" stop-color="${COR.claro}" stop-opacity=".95"/><stop offset="100%" stop-color="${COR.destaque}" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="${id}-vinheta" x1="0" y1="0" x2="1" y2="0">
        <stop offset="0%" stop-color="${COR.fundo}" stop-opacity=".96"/><stop offset="36%" stop-color="${COR.fundo}" stop-opacity=".75"/><stop offset="62%" stop-color="${COR.fundo}" stop-opacity="0"/>
      </linearGradient>
      <filter id="rim-destaque" x="-20%" y="-20%" width="140%" height="140%">
        <feDropShadow dx="0" dy="0" stdDeviation="8" flood-color="${COR.destaque}" flood-opacity=".55"/>
      </filter>
    </defs>
    <g id="${id}-fundo">
      <rect x="-120" y="0" width="${W + 240}" height="${H}" fill="url(#${id}-bg)"/>
    </g>
    <g id="${id}-meio">${feixes}</g>
    <g id="${id}-piso">
      <rect x="-120" y="${py}" width="${W + 240}" height="${H - py + 80}" fill="${T.piso}" data-piso="1"/>
      <rect x="-120" y="${py + 20}" width="${W + 240}" height="${H - py}" fill="${mix(T.piso, COR.fundo, 0.3)}" data-piso="1"/>
    </g>
    ${formato === "16x9" ? `<rect x="0" y="0" width="${W}" height="${H}" fill="url(#${id}-vinheta)" pointer-events="none"/>` : ""}
  </g>`;
}
