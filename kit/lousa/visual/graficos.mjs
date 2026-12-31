// Gráficos 2D (barras, linha do tempo, trajetória). Mesma pele das peças: contorno tinta fino + sombra em 2 tons.
// Cada gráfico tem duas partes: `xxx(o)` devolve a string SVG já no estado FINAL; `animarXxx(tl, id, t0, o)` acrescenta os tweens GSAP
// (global `gsap` da página) a partir de t0, partindo do estado vazio, e devolve o instante em que termina. Sem aleatório, sem data, sem timer.
// Convenções: entrada ease-out "power3.out", nada nasce de escala 0 (parte de 0.95 com opacidade 0), cascata de 0,07 s.
// Coordenadas: barras = canto superior esquerdo da caixa (x,y); linhaDoTempo = ponta esquerda da linha (x,y); trajetória = pontos absolutos.
import { COR } from "./cores.mjs";
import { bloco, R, C } from "./desenho.mjs";
import { bola } from "./objetos.mjs";

const CASC = 0.07, OUT = "power3.out", INOUT = "power2.inOut";
const f1 = (n) => +n.toFixed(2);
const $ = (id) => "#" + id;
const el = (id) => document.getElementById(id);
const txt = (cls, attrs, s) => `<text ${attrs} text-anchor="middle" ${cls}>${s}</text>`;
const MONT = (px, cor = COR.claro) => `font-family="Rotulo" font-weight="800" font-size="${px}" fill="${cor}"`;
const TITULO = (px, cor = COR.claro) => `font-family="Titulo" font-size="${px}" fill="${cor}"`;
// ---------- 1. barras ----------
function geoBarras(o) {
  const { x, y, w = 700, h = 380, itens } = o, n = itens.length, slot = w / n, bw = Math.min(slot * 0.56, 150);
  const max = o.max ?? Math.max(...itens.map((i) => i.valor)), base = y + h - 44, area = h - 104;
  return { x, y, w, h, n, slot, bw, base, itens: itens.map((it, i) => ({ ...it, cx: x + slot * (i + 0.5), alt: Math.max(6, (it.valor / max) * area) })) };
}
export function barras(o) {
  const g = geoBarras(o), id = o.id;
  let s = `<g id="${id}"><path id="${id}-eixo" d="M${g.x},${g.base + 4}H${g.x + g.w}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="0" fill="none" stroke="${COR.claro}" stroke-width="6" stroke-linecap="round"/>`;
  g.itens.forEach((it, i) => {
    const r = R(f1(it.cx - g.bw / 2), f1(g.base - it.alt), g.bw, f1(it.alt), 10);
    s += `<g id="${id}-b${i}">${bloco(`${id}b${i}`, r, it.cor ?? COR.destaque)}</g>` +
      txt("", `id="${id}-v${i}" x="${f1(it.cx)}" y="${f1(g.base - it.alt - 14)}" ${TITULO(40)}`, `${it.valor}${it.sufixo ? " " + it.sufixo : ""}`) +
      txt("", `id="${id}-r${i}" x="${f1(it.cx)}" y="${g.base + 38}" ${MONT(24)}`, it.rotulo);
  });
  return s + "</g>";
}
export function animarBarras(tl, id, t0, o) {
  const g = geoBarras({ ...o, id });
  tl.fromTo($(`${id}-eixo`), { opacity: 0, strokeDashoffset: 1 }, { opacity: 1, strokeDashoffset: 0, duration: 0.4, ease: OUT }, t0);
  let fim = t0 + 0.4;
  g.itens.forEach((it, i) => {
    const t = t0 + 0.2 + i * CASC, dur = 0.8;
    tl.fromTo($(`${id}-b${i}`), { scaleY: 0.02, opacity: 0, transformOrigin: "50% 100%" }, { scaleY: 1, opacity: 1, transformOrigin: "50% 100%", duration: dur, ease: OUT }, t);
    tl.fromTo($(`${id}-v${i}`), { y: it.alt * 0.98, opacity: 0 }, { y: 0, opacity: 1, duration: dur, ease: OUT }, t);
    const odo = { v: 0 }, suf = it.sufixo ? " " + it.sufixo : "";
    tl.fromTo(odo, { v: 0 }, { v: it.valor, duration: dur, ease: OUT, onUpdate: () => { const e = el(`${id}-v${i}`); if (e) e.textContent = `${Math.round(odo.v)}${suf}`; } }, t);
    tl.fromTo($(`${id}-r${i}`), { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.4, ease: OUT }, t);
    fim = Math.max(fim, t + dur);
  });
  return fim;
}

// ---------- 2. linha do tempo ----------
const posMarco = (o, i, n) => o.x + 40 + (n === 1 ? 0 : (i * ((o.w ?? 1400) - 80)) / (n - 1));
export function linhaDoTempo(o) {
  const { id, x, y, w = 1400, marcos, cor = COR.destaque } = o, n = marcos.length;
  let s = `<g id="${id}"><path id="${id}-linha" d="M${x},${y}H${x + w}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="0" fill="none" stroke="${COR.claro}" stroke-width="12" stroke-linecap="round"/>`;
  marcos.forEach((m, i) => {
    const mx = f1(posMarco({ x, w }, i, n));
    s += `<g id="${id}-m${i}">${bloco(`${id}m${i}`, C(mx, y, 22), cor, { d: [-3, -3] })}</g>` +
      txt("", `id="${id}-t${i}" x="${mx}" y="${y - 44}" ${MONT(26)}`, m.rotulo) +
      (m.sub ? txt("", `id="${id}-u${i}" x="${mx}" y="${y + 66}" font-family="Texto" font-weight="500" font-size="22" fill="${COR.claro}"`, m.sub) : "");
  });
  return s + "</g>";
}
export function animarLinhaDoTempo(tl, id, t0, o) {
  const { x, y, w = 1400, marcos } = o, n = marcos.length, dur = o.durLinha ?? 1.6;
  tl.fromTo($(`${id}-linha`), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: dur, ease: "none" }, t0);
  marcos.forEach((m, i) => {
    const t = t0 + (dur * (posMarco({ x, w }, i, n) - x)) / w; // a ponta da linha chega no marco
    tl.fromTo($(`${id}-m${i}`), { opacity: 0, scale: 0.95 }, { opacity: 1, scale: 1.12, duration: 0.12, ease: OUT }, t);
    tl.to($(`${id}-m${i}`), { scale: 1, duration: 0.14, ease: INOUT }, t + 0.12);
    const sai = [$(`${id}-t${i}`), m.sub ? $(`${id}-u${i}`) : null].filter(Boolean);
    tl.fromTo(sai, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.3, ease: OUT }, t + 0.05);
  });
  return t0 + dur + 0.35;
}

// ---------- 3. trajetória de arremesso ----------
// parábola de (x1,y1) a (x2,y2) com o ápice `altura` px acima do ponto mais alto dos dois: x linear, y = y1 + d·u − k·u(1−u)
export function pontoParabola(o, u) {
  const { x1, y1, x2, y2, altura = 220 } = o, d = y2 - y1, m = altura + Math.max(0, -d);
  const k = d + 2 * m + 2 * Math.sqrt(m * (d + m));
  return { x: x1 + (x2 - x1) * u, y: y1 + d * u - k * u * (1 - u) };
}
const BOLA_TAM = 56, VOLTAS = 540; // graus de giro até o fim
const poseBola = (o, u) => { const p = pontoParabola(o, u); return `translate(${f1(p.x)} ${f1(p.y)})`; };
export function trajetoria(o) {
  const { id, pontos = 14 } = o;
  let s = `<g id="${id}">`;
  for (let i = 1; i <= pontos; i++) { const p = pontoParabola(o, i / (pontos + 1)); s += `<circle id="${id}-p${i}" cx="${f1(p.x)}" cy="${f1(p.y)}" r="5" fill="${COR.claro}" stroke="${COR.tinta}" stroke-width="1.5"/>`; }
  return s + `<g id="${id}-bola" transform="${poseBola(o, 1)}">${bola({ id: `${id}-b`, tam: BOLA_TAM })}</g></g>`;
}
export function animarTrajetoria(tl, id, t0, o) {
  const dur = o.dur ?? 1.2, pontos = o.pontos ?? 14, a = { u: 0 };
  tl.fromTo($(`${id}-bola`), { opacity: 0 }, { opacity: 1, duration: 0.15, ease: OUT }, t0);
  tl.fromTo(a, { u: 0 }, {
    u: 1, duration: dur, ease: "none",
    onUpdate: () => {
      const b = el(`${id}-bola`), g = el(`${id}-b-gira`); if (!b || !g) return;
      b.setAttribute("transform", poseBola(o, a.u)); g.setAttribute("transform", `rotate(${f1(VOLTAS * a.u)})`);
    },
  }, t0);
  for (let i = 1; i <= pontos; i++) tl.fromTo($(`${id}-p${i}`), { opacity: 0, scale: 0.95 }, { opacity: 1, scale: 1, duration: 0.15, ease: OUT }, t0 + (dur * i) / (pontos + 1));
  return t0 + dur;
}

export const GRAFICOS = { barras, linhaDoTempo, trajetoria };
