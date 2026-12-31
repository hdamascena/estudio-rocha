// WHITEBOARD (quadro branco com mão de marcador) e STICKERS (adesivos com borda branca que pulam na palavra).
// Desenho à mão: traço preto (tinta) que se desenha com a mão na ponta, movimento quantizado de 2 em 2 quadros (15 por s), cor só no fim.
import { COR } from "./cores.mjs";
import { semente, escuro } from "./desenho.mjs";
import { aCadaQuadro } from "./rig.mjs";

const f = (n) => +n.toFixed(1);
const ESC = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");

// ---------- peças do quadro ----------
export const quadroBranco = ({ id, x, y, w, h }) =>
  `<g id="${id}" transform="translate(${x} ${y})"><rect x="8" y="12" width="${w}" height="${h}" rx="22" fill="${COR.fundo}" opacity=".35"/><rect width="${w}" height="${h}" rx="22" fill="${COR.quadro}" stroke="${COR.tinta}" stroke-width="4"/><rect x="${w * 0.04}" y="${h - 22}" width="${w * 0.92}" height="10" rx="5" fill="#d5dbe8"/></g>`;

// linha tremida que passa por pontos (Catmull-Rom → Bézier). fechado = volta ao começo e passa um pouco (laço de mão)
function caminho(pts, fechado) {
  const P = fechado ? [...pts, pts[0], pts[1]] : pts;
  let d = `M${f(P[0][0])},${f(P[0][1])}`;
  for (let i = 0; i < P.length - 1; i++) {
    const p0 = P[i - 1] || P[i], p1 = P[i], p2 = P[i + 1], p3 = P[i + 2] || p2;
    d += ` C${f(p1[0] + (p2[0] - p0[0]) / 6)},${f(p1[1] + (p2[1] - p0[1]) / 6)} ${f(p2[0] - (p3[0] - p1[0]) / 6)},${f(p2[1] - (p3[1] - p1[1]) / 6)} ${f(p2[0])},${f(p2[1])}`;
  }
  return d;
}
const traco = (id, d, cor = COR.tinta, w = 6) => `<path id="${id}" d="${d}" pathLength="1" stroke-dasharray="1 1" stroke-dashoffset="1" fill="none" stroke="${cor}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
export function elipseMao(cx, cy, rx, ry, seed = 1, n = 14) {
  const r = semente(seed), pts = [];
  for (let k = 0; k < n; k++) { const a = -Math.PI * 0.6 + (2 * Math.PI * k) / n, v = 1 + (r() - 0.5) * 0.06; pts.push([cx + rx * v * Math.cos(a), cy + ry * v * Math.sin(a)]); }
  return caminho(pts, true);
}
export function linhaMao(x1, y1, x2, y2, seed = 1, n = 5, amp = 2.5) {
  const r = semente(seed), pts = [];
  for (let k = 0; k <= n; k++) { const u = k / n; pts.push([x1 + (x2 - x1) * u + (r() - 0.5) * amp, y1 + (y2 - y1) * u + (r() - 0.5) * amp]); }
  return caminho(pts, false);
}
const texto = (id, x, y, t, { tam = 34, cor = COR.fundo, anc = "middle", peso = 800 } = {}) =>
  `<g id="${id}" data-texto="1"><clipPath id="${id}-c"><rect id="${id}-r" x="${x - 2000}" y="${y - tam * 1.2}" width="0" height="${tam * 1.7}"/></clipPath><text clip-path="url(#${id}-c)" x="${x}" y="${y}" font-family="Rotulo" font-weight="${peso}" font-size="${tam}" fill="${cor}" text-anchor="${anc}">${ESC(t)}</text></g>`;

// sublinhado e círculo de destaque desenhados à mão (traço na cor de medida por padrão, como o HUD)
export const sublinhado = ({ id, x, y, w, cor = COR.medida, seed = 3 }) => traco(id, linhaMao(x, y, x + w, y + 4, seed, 6, 4), cor, 8);
export const circuloDestaque = ({ id, cx, cy, rx, ry, cor = COR.medida, seed = 5 }) => traco(id, elipseMao(cx, cy, rx * 1.08, ry * 1.12, seed), cor, 7);

// mão segurando o marcador (ponta do marcador em 0,0). pele = o tom de quem desenha.
export const maoMarcador = ({ id, pele = "#d29a6c" }) => `<g id="${id}" opacity="0"><g transform="rotate(-28)">
<rect x="-7" y="-92" width="14" height="78" rx="5" fill="${COR.roupa}" stroke="${COR.tinta}" stroke-width="3"/><rect x="-7" y="-92" width="14" height="16" rx="4" fill="${COR.destaque}" stroke="${COR.tinta}" stroke-width="3"/>
<path d="M-5,-16 L0,0 L5,-16Z" fill="${COR.tinta}"/>
<circle cx="14" cy="-46" r="24" fill="${pele}" stroke="${COR.tinta}" stroke-width="3.5"/><circle cx="-6" cy="-34" r="9" fill="${pele}" stroke="${COR.tinta}" stroke-width="3"/><path d="M18,-32 Q30,-40 30,-56" fill="none" stroke="${escuro(pele)}" stroke-width="3" stroke-linecap="round"/>
<rect x="18" y="-24" width="30" height="40" rx="10" transform="rotate(-30 18 -24)" fill="#f4f7ff" stroke="${COR.tinta}" stroke-width="3"/></g></g>`;

// ---------- ciclo de N etapas desenhado (nós, setas, rótulos; cor só no fim) ----------
export function cicloDesenhado({ id, cx, cy, rx = 300, ry = 190, etapas, rNo = 62, centro }) {
  const N = etapas.length, ang = (k) => -Math.PI / 2 + (2 * Math.PI * k) / N, P = (k, rr = 1) => [cx + rx * rr * Math.cos(ang(k)), cy + ry * rr * Math.sin(ang(k))];
  let fundos = "", tracos = "", textos = "";
  const ordem = [];
  etapas.forEach((e, k) => {
    const [x, y] = P(k);
    fundos += `<circle id="${id}-f${k}" cx="${f(x)}" cy="${f(y)}" r="${rNo - 4}" fill="${k === N - 1 ? COR.medida : COR.destaque}" opacity="0"/>`;
    tracos += traco(`${id}-n${k}`, elipseMao(x, y, rNo, rNo, 11 + k), COR.tinta, 6);
    textos += texto(`${id}-t${k}`, x, y + rNo + 40, e, { tam: 30 });
    textos += texto(`${id}-num${k}`, x, y + 14, String(k + 1), { tam: 40 });
    ordem.push(`${id}-n${k}`, `${id}-num${k}`, `${id}-t${k}`);
    // seta do nó k ao seguinte, por fora do nó (ponta no fim)
    const a1 = ang(k) + 0.42, a2 = ang(k + 1) - 0.42, m = (a1 + a2) / 2;
    const p1 = [cx + rx * Math.cos(a1), cy + ry * Math.sin(a1)], p2 = [cx + rx * Math.cos(a2), cy + ry * Math.sin(a2)], pm = [cx + rx * 1.08 * Math.cos(m), cy + ry * 1.1 * Math.sin(m)];
    const dx = p2[0] - pm[0], dy = p2[1] - pm[1], L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, cor = COR.tinta; // cor só no fim, pelos fundos
    tracos += traco(`${id}-s${k}`, caminho([p1, pm, p2], false), cor, 6);
    tracos += traco(`${id}-p${k}`, `M${f(p2[0] - ux * 22 - uy * 14)},${f(p2[1] - uy * 22 + ux * 14)} L${f(p2[0])},${f(p2[1])} L${f(p2[0] - ux * 22 + uy * 14)},${f(p2[1] - uy * 22 - ux * 14)}`, cor, 6);
    ordem.push(`${id}-s${k}`, `${id}-p${k}`);
  });
  if (centro) { textos += texto(`${id}-c`, cx, cy + 14, centro, { tam: 44, cor: COR.tinta }); ordem.push(`${id}-c`); }
  return { svg: `<g id="${id}">${fundos}${tracos}${textos}</g>`, ordem, fundos: etapas.map((_, k) => `${id}-f${k}`) };
}

// ---------- ficha / tabela desenhada ----------
export function fichaDesenhada({ id, x, y, w = 900, linhas, col = 0.4, alt = 70, tam = 30 }) {
  const H = alt * linhas.length, xc = x + w * col;
  let tracos = traco(`${id}-b`, caminho([[x, y], [x + w, y + 2], [x + w - 2, y + H], [x + 1, y + H - 1], [x, y]], false), COR.tinta, 6) + traco(`${id}-v`, linhaMao(xc, y, xc, y + H, 7), COR.tinta, 5);
  let textos = "", fundos = `<rect id="${id}-f" x="${x}" y="${y}" width="${w * col}" height="${H}" fill="${COR.destaque}" opacity="0"/>`;
  const ordem = [`${id}-b`, `${id}-v`];
  linhas.forEach(([a, b], k) => {
    if (k) { tracos += traco(`${id}-h${k}`, linhaMao(x, y + k * alt, x + w, y + k * alt, 20 + k), COR.tinta, 4); ordem.push(`${id}-h${k}`); }
    textos += texto(`${id}-a${k}`, x + 22, y + k * alt + alt * 0.62, a, { tam, anc: "start" }) + texto(`${id}-c${k}`, xc + 22, y + k * alt + alt * 0.62, b, { tam: tam * 0.9, anc: "start", peso: 800, cor: COR.textoSec });
    ordem.push(`${id}-a${k}`, `${id}-c${k}`);
  });
  return { svg: `<g id="${id}">${fundos}${tracos}${textos}</g>`, ordem, fundos: [`${id}-f`] };
}

// ---------- motor do desenho à mão ----------
// passos: [{ el: id, t, dur }] em ordem; mão: id do maoMarcador. Como uma mão de verdade (fase 2):
// - o traço sai devagar, corre no meio e freia no fim (mínimo solavanco); o texto vai letra a letra, com a ponta subindo e descendo;
// - entre um traço e o próximo a mão levanta e vai em arco, não em linha reta;
// - nas pausas longas (fim de um grupo, ver agenda) a mão se afasta um pouco do quadro e para: é quem desenha olhando o que fez.
// Devolve o instante em que a mão termina de sair.
// sai: pausa entre passos maior que isso (s) e a mão sai de cena até `saida` e volta, para não ficar parada em cima do que escreveu
export function desenharComMao(passos, { mao, saida = { x: 1900, y: 1150 }, entrada = { x: 1900, y: 1150 }, quant = 30, sai = 1.4 } = {}) {
  const els = passos.map((p) => ({ ...p, node: document.getElementById(p.el) }));
  els.forEach((p) => {
    if (!p.node) throw new Error(`desenharComMao: #${p.el} não existe`);
    if (p.node.getAttribute("data-texto")) { const tx = p.node.querySelector("text"), bb = tx.getBBox(); p.tipo = "texto"; p.bb = bb; p.rect = document.getElementById(p.el + "-r"); p.rect.setAttribute("x", bb.x - 2); }
    else { p.tipo = "traco"; p.L = p.node.getTotalLength(); }
  });
  const m = document.getElementById(mao), c01 = (u) => Math.max(0, Math.min(1, u)), ease = (u) => u * u * u * (10 - 15 * u + 6 * u * u);
  const ponta = (p, u) => {
    if (p.tipo === "texto") { const n = Math.max(1, p.node.textContent.length); return { x: p.bb.x + p.bb.width * u, y: p.bb.y + p.bb.height * (0.85 - 0.22 * Math.abs(Math.sin(Math.PI * u * n))) }; }
    const q = p.node.getPointAtLength(u * p.L), c = p.node.getCTM(), r = new DOMPoint(q.x, q.y).matrixTransform(c);
    return { x: r.x, y: r.y };
  };
  const ini = els[0].t, fim = els[els.length - 1].t + els[els.length - 1].dur;
  aCadaQuadro((t) => {
    const tq = Math.floor(t * quant + 1e-6) / quant, fr = Math.floor(t * quant);
    let pos = null;
    for (const p of els) {
      const u = c01((tq - p.t) / p.dur), e = p.tipo === "texto" ? u * 0.85 + ease(u) * 0.15 : ease(u);
      if (p.tipo === "texto") p.rect.setAttribute("width", (p.bb.width + 4) * e);
      else p.node.setAttribute("stroke-dashoffset", (1 - e).toFixed(4));
      if (tq >= p.t && tq <= p.t + p.dur) pos = ponta(p, e);
    }
    if (!pos) { // entre passos: vai da ponta do anterior ao começo do próximo; antes do primeiro entra, depois do último sai
      const prox = els.find((p) => p.t > tq), ant = [...els].reverse().find((p) => p.t + p.dur < tq);
      const a = ant ? ponta(ant, 1) : entrada, b = prox ? ponta(prox, 0) : saida;
      const t0 = ant ? ant.t + ant.dur : ini - 0.4, t1 = prox ? prox.t : fim + 0.5, gap = t1 - t0;
      let de = a, tv = t0;
      if (ant && prox && gap > sai) { // pausa longa: sai de cena em 0,45 s e volta nos últimos 0,45 s
        const ida = ease(c01((tq - t0) / 0.45)), volta = ease(c01((tq - (t1 - 0.45)) / 0.45));
        pos = tq < t1 - 0.45 ? { x: a.x + (saida.x - a.x) * ida, y: a.y + (saida.y - a.y) * ida } : { x: saida.x + (b.x - saida.x) * volta, y: saida.y + (b.y - saida.y) * volta };
      } else if (ant && prox && gap > 0.3) { // pausa para olhar: afasta 0,25 s, segura, volta nos últimos 0,3 s
        const olha = { x: a.x + 40, y: a.y - 55 }, u1 = ease(c01((tq - t0) / 0.25));
        if (tq < t1 - 0.3) { pos = { x: a.x + (olha.x - a.x) * u1, y: a.y + (olha.y - a.y) * u1 }; }
        de = olha; tv = t1 - 0.3;
      }
      if (!pos) { // arco: a mão levanta no meio do caminho, mais quanto maior a distância
        const u = ease(c01((tq - tv) / Math.max(0.01, t1 - tv))), d = Math.hypot(b.x - de.x, b.y - de.y), alto = Math.min(70, 0.3 * d) * Math.sin(Math.PI * u);
        pos = { x: de.x + (b.x - de.x) * u, y: de.y + (b.y - de.y) * u - alto };
      }
    }
    const r = semente(Math.floor(fr / 2)), j = [(r() - 0.5) * 1.6, (r() - 0.5) * 1.6]; // tremido leve de mão, novo a cada 2 quadros
    m.setAttribute("transform", `translate(${f(pos.x + j[0])} ${f(pos.y + j[1])})`);
    m.setAttribute("opacity", tq < ini - 0.4 || tq > fim + 0.5 ? 0 : 1);
  });
  return fim + 0.5;
}
// cor só no fim: preenchimentos aparecem juntos, em cascata curta
export function colorir(tl, ids, t, { opacidade = 1 } = {}) {
  ids.forEach((id, k) => tl.fromTo("#" + id, { opacity: 0 }, { opacity: opacidade, duration: 0.3, ease: "power2.out", immediateRender: false }, t + k * 0.07));
  return t + ids.length * 0.07 + 0.3;
}
// distribui os passos de uma peça desenhada entre t0 e t1. O tempo de cada um vem do tamanho: traço pelo comprimento, texto pelo
// número de letras. Entre passos a mão leva `gap`; ao fim de cada grupo (o número no fim do id muda: nó 1, nó 2...) para `pausa` s
// para olhar. Chame depois de pôr o SVG na página (mede os traços).
export function agenda(ordem, t0, t1, { pesoTexto = 0.6, gap = 0.1, pausa = 0.38 } = {}) {
  const grupo = (id) => (/(\d+)$/.exec(id) || [])[1];
  const peso = (id) => {
    const n = document.getElementById(id);
    if (!n) return /-(t|a|c|num)\d*$/.test(id) ? pesoTexto : 1;
    if (n.getAttribute("data-texto")) return 0.22 + 0.055 * n.textContent.length;
    return Math.max(0.35, Math.min(1.6, (n.getTotalLength?.() || 300) / 380));
  };
  const pesos = ordem.map(peso), folgas = ordem.map((id, k) => (k === ordem.length - 1 ? 0 : grupo(ordem[k + 1]) !== grupo(id) ? pausa : gap));
  const tot = pesos.reduce((a, b) => a + b, 0), livre = t1 - t0 - folgas.reduce((a, b) => a + b, 0);
  if (livre <= 0) throw new Error(`agenda: ${ordem.length} passos não cabem em ${(t1 - t0).toFixed(2)} s`);
  let t = t0; const dt = livre / tot;
  return ordem.map((el, k) => { const p = { el, t: +t.toFixed(3), dur: +(pesos[k] * dt).toFixed(3) }; t += pesos[k] * dt + folgas[k]; return p; });
}

// ---------- STICKERS ----------
// adesivo: qualquer desenho com borda branca recortada (filtro), sombra curta e leve giro. Entra com "pop" e overshoot na palavra.
export function adesivo({ id, conteudo, x, y, rot = -6, borda = 8 }) {
  return `<g transform="translate(${x} ${y})"><filter id="${id}-fx" x="-40%" y="-40%" width="180%" height="180%"><feMorphology in="SourceAlpha" operator="dilate" radius="${borda}" result="d"/><feFlood flood-color="#ffffff"/><feComposite in2="d" operator="in" result="b"/><feOffset in="d" dx="5" dy="8" result="o"/><feFlood flood-color="${COR.fundo}" flood-opacity=".5"/><feComposite in2="o" operator="in" result="s"/><feMerge><feMergeNode in="s"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter><g id="${id}" opacity="0" data-rot="${rot}"><g filter="url(#${id}-fx)">${conteudo}</g></g></g>`;
}
export function adesivoTexto({ id, texto: t, x, y, cor = COR.destaque, tam = 54, rot = -5 }) {
  const w = Math.round(t.length * tam * 0.66 + tam * 1.1), h = Math.round(tam * 1.55), claro = cor === COR.fundo || cor === COR.roupa;
  return adesivo({ id, x, y, rot, conteudo: `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="${h / 2}" fill="${cor}" stroke="${COR.tinta}" stroke-width="4"/><text x="0" y="${tam * 0.36}" text-anchor="middle" font-family="Titulo" font-size="${tam}" fill="${claro ? COR.claro : COR.fundo}">${ESC(t.toUpperCase())}</text>` });
}
export function animarAdesivo(tl, id, t, { sai } = {}) {
  const el = "#" + id, rot = +(document.getElementById(id)?.getAttribute("data-rot") || 0);
  tl.fromTo(el, { opacity: 0, scale: 0.95, rotation: 0, y: 18, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1.16, rotation: rot * 1.6, y: -4, duration: 0.16, ease: "power2.out", immediateRender: false }, t);
  tl.to(el, { scale: 1, rotation: rot, y: 0, duration: 0.32, ease: "back.out(3)" }, t + 0.16);
  if (sai) tl.to(el, { opacity: 0, scale: 0.95, duration: 0.25, ease: "power2.out" }, sai - 0.25);
  return t + 0.48;
}
