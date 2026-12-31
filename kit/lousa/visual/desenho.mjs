// Primitivas do acabamento do elenco: contorno escuro fino POR FORA da forma e sombra simples em 2 tons (luz do alto à esquerda).
// Tudo devolve string de SVG; nada de DOM aqui (roda no node e no navegador).
import { COR } from "./cores.mjs";

export const TINTA = COR.tinta;
export const LINHA = 3.2; // espessura do contorno em unidades do personagem (~300 de altura)

const hex = (c) => c.replace("#", "").match(/../g).map((x) => parseInt(x, 16));
const toHex = (a) => "#" + a.map((v) => Math.max(0, Math.min(255, Math.round(v))).toString(16).padStart(2, "0")).join("");
export const mix = (a, b, t) => { const A = hex(a), B = hex(b); return toHex(A.map((v, i) => v + (B[i] - v) * t)); };
export const escuro = (c, k = 0.22) => mix(c, TINTA, k);

// Formas: funções (attrs) => string. Assim a mesma forma vira recorte, preenchimento e contorno.
export const E = (cx, cy, rx, ry, rot = 0) => (a) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}"${rot ? ` transform="rotate(${rot} ${cx} ${cy})"` : ""} ${a}/>`;
export const C = (cx, cy, r) => (a) => `<circle cx="${cx}" cy="${cy}" r="${r}" ${a}/>`;
export const P = (d) => (a) => `<path d="${d}" ${a}/>`;
export const R = (x, y, w, h, r = 0) => (a) => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" ${a}/>`;
// membro vertical afinado (coxa, canela, braço): largura w1 em y1 e w2 em y2, pontas arredondadas, barriga opcional (b = quanto incha no 1/3 de cima)
export const membro = (x, y1, y2, w1, w2, b = 0) => {
  const a = w1 / 2, c = w2 / 2, h = y2 - y1, m = y1 + h * 0.35, wm = Math.max(a, c) + b, f = (n) => +n.toFixed(1);
  return P(`M${f(x - a)},${f(y1)} Q${f(x - wm)},${f(m)} ${f(x - c)},${f(y2)} A${f(c)},${f(c)} 0 0 0 ${f(x + c)},${f(y2)} Q${f(x + wm)},${f(m)} ${f(x + a)},${f(y1)} A${f(a)},${f(a)} 0 0 0 ${f(x - a)},${f(y1)}Z`);
};

let _n = 0;
export const novoId = (p) => `${p}-k${_n++}`;
export const zerar = () => { _n = 0; };

// União de formas com contorno só por fora e sombra em 2 tons.
// formas: [forma] · base/sombra: cores · d: deslocamento da luz (o tom base é empurrado para cima/esquerda; sobra sombra embaixo/direita)
export function bloco(pid, formas, base, { sombra = escuro(base), d = [-6, -5], linha = LINHA, semSombra = false } = {}) {
  const fs = Array.isArray(formas) ? formas : [formas];
  const contorno = linha ? fs.map((f) => f(`fill="${TINTA}" stroke="${TINTA}" stroke-width="${linha * 2}" stroke-linejoin="round"`)).join("") : "";
  if (semSombra) return contorno + fs.map((f) => f(`fill="${base}"`)).join("");
  const id = novoId(pid);
  return `${contorno}${fs.map((f) => f(`fill="${sombra}"`)).join("")}<clipPath id="${id}">${fs.map((f) => f("")).join("")}</clipPath><g clip-path="url(#${id})"><g transform="translate(${d[0]} ${d[1]})">${fs.map((f) => f(`fill="${base}"`)).join("")}</g></g>`;
}

// Traço (linha de desenho, boca, sobrancelha, costura)
export const traco = (d, cor = TINTA, w = LINHA, extra = "") => `<path d="${d}" fill="none" stroke="${cor}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`;

// Detalhe recortado dentro de uma forma (listras, gola), sem contorno próprio
export function dentro(pid, forma, conteudo) {
  const id = novoId(pid);
  return `<clipPath id="${id}">${forma("")}</clipPath><g clip-path="url(#${id})">${conteudo}</g>`;
}

// Gerador determinístico (mulberry32) para o gerador de figurantes e para tremidos de desenho à mão
export function semente(s) {
  let a = typeof s === "number" ? s >>> 0 : [...String(s)].reduce((h, c) => (Math.imul(h ^ c.charCodeAt(0), 2654435761) >>> 0), 2166136261);
  return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
