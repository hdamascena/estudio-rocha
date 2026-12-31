// Objetos 2D (cartoon vetorial: contorno fino tinta + sombra em 2 tons). Funções puras que devolvem string SVG (<g>).
// Cada peça é desenhada em torno de (0,0), ~100 de altura; o.tam = altura desejada, o.id = prefixo das partes animáveis (`${id}-parte`).
// Sem DOM, sem aleatório, sem data: mesmo resultado em node e no navegador.
import { COR } from "./cores.mjs";

const ST = `stroke="${COR.tinta}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"`;
const f1 = (n) => +n.toFixed(2);
const hash = (s) => { let h = 5381; for (const c of s) h = (h * 33 + c.charCodeAt(0)) >>> 0; return h.toString(36); };
// 2º tom: escurece uma cor #rrggbb
const esc = (hex, k = 0.78) => "#" + [1, 3, 5].map((i) => Math.round(parseInt(hex.slice(i, i + 2), 16) * k).toString(16).padStart(2, "0")).join("");
const lum = (hex) => [1, 3, 5].reduce((a, i, j) => a + parseInt(hex.slice(i, i + 2), 16) * [0.299, 0.587, 0.114][j], 0) / 255;
const ID = (o, parte) => (o.id ? ` id="${o.id}-${parte}"` : "");
// envelope: escala para a altura pedida e dá o id geral
const G = (o, h, body, extra = "") => {
  const s = (o.tam ?? h) / h;
  return `<g${o.id ? ` id="${o.id}"` : ""} transform="${extra}scale(${f1(s)})">${body}</g>`;
};
const P = (d, fill, ex = "") => `<path d="${d}" fill="${fill}" ${ST} ${ex}/>`;
const R = (x, y, w, h, rx, fill, ex = "") => `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${rx}" fill="${fill}" ${ST} ${ex}/>`;
const C = (x, y, r, fill, ex = "") => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" ${ST} ${ex}/>`;
const L = (x1, y1, x2, y2, stroke = COR.tinta, w = 3, ex = "") => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${w}" stroke-linecap="round" ${ex}/>`;
// forma com sombra: preenche d, escurece o retângulo sh=[x,y,w,h] só dentro da forma e põe o contorno por cima
const forma = (d, cor, sh, k = 0.78) => {
  if (!sh) return P(d, cor);
  const id = "c" + hash(d);
  return `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${cor}"/><rect x="${sh[0]}" y="${sh[1]}" width="${sh[2]}" height="${sh[3]}" fill="${esc(cor, k)}" clip-path="url(#${id})"/><path d="${d}" fill="none" ${ST}/>`;
};
const rr = (x, y, w, h, r) => `M${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h - r}Q${x + w},${y + h} ${x + w - r},${y + h}H${x + r}Q${x},${y + h} ${x},${y + h - r}V${y + r}Q${x},${y} ${x + r},${y}Z`;
const CINZA = "#9aa1ab";

// 1. bola lisa de uma cor (o.cor). `gira` é o grupo que gira; o brilho e o contorno não.
export function bola(o = {}) {
  const id = "c" + hash(`bola${o.id || ""}`), cor = o.cor ?? COR.destaque;
  return G(o, 100, `<clipPath id="${id}"><circle r="50"/></clipPath><circle r="50" fill="${cor}"/>` +
    `<g clip-path="url(#${id})"><g${ID(o, "gira")}></g><circle cx="9" cy="10" r="50" fill="none" stroke="${esc(cor, 0.7)}" stroke-width="12" opacity=".35"/></g>` +
    `<circle r="50" fill="none" ${ST}/>` +
    `<ellipse cx="-20" cy="-26" rx="10" ry="5.5" fill="#fff" opacity=".7" transform="rotate(-35 -20 -26)"/>`);
}

// 5. objetos de apoio
export function cone(o = {}) {
  return G(o, 100, forma("M-24,38L-9,-48H9L24,38Z", COR.destaque, [0, -60, 40, 120]) +
    `<path d="M-13.5,-22L13.5,-22L16,-8L-16,-8Z" fill="#fff"/><path d="M-18.4,6L18.4,6L20.9,20L-20.9,20Z" fill="#fff"/>` +
    `<path d="M-24,38L-9,-48H9L24,38Z" fill="none" ${ST}/>` + R(-36, 36, 72, 14, 4, COR.fundo));
}
export function apito(o = {}) {
  return G(o, 100,
    `<path d="M22,-22C20,-48 -20,-52 -30,-30" fill="none" stroke="${COR.tinta}" stroke-width="9" stroke-linecap="round"/><path d="M22,-22C20,-48 -20,-52 -30,-30" fill="none" stroke="${COR.destaque}" stroke-width="4" stroke-linecap="round"/>` +
    forma("M-50,-4H-6Q4,-24 24,-22Q54,-14 54,12Q54,40 26,40Q4,40 -4,24H-50Q-54,24 -54,10V0Q-54,-4 -50,-4Z", COR.claro, [-60, 14, 130, 40]) +
    C(22, 10, 9, COR.fundo) + `<path d="M-40,2H-14" stroke="${COR.tinta}" stroke-width="3" stroke-linecap="round"/>`, "translate(0 6) ");
}
export function prancheta(o = {}) {
  const n = o.linhas ?? 3;
  let ls = ""; for (let i = 0; i < n; i++) ls += L(-19, -20 + i * 14, i === n - 1 && n > 2 ? 6 : 19, -20 + i * 14);
  return G(o, 100, forma(rr(-35, -46, 70, 96, 7), COR.roupaLuz, [12, -50, 30, 110]) +
    R(-27, -36, 54, 80, 3, COR.branco) + ls + R(-15, -56, 30, 16, 5, CINZA) + `<rect x="3" y="-54" width="10" height="12" rx="3" fill="${esc(CINZA)}"/>`);
}
export function relogio(o = {}) {
  let ticks = ""; for (let i = 0; i < 12; i++) { const a = i * Math.PI / 6, r1 = i % 3 ? 27 : 24, r2 = 31; ticks += L(f1(Math.sin(a) * r1), f1(-Math.cos(a) * r1), f1(Math.sin(a) * r2), f1(-Math.cos(a) * r2), COR.tinta, i % 3 ? 2 : 3.5); }
  return G(o, 100,
    R(-8, -62, 16, 14, 4, COR.destaque) + R(-5, -52, 10, 12, 2, CINZA) + L(-26, -48, -34, -56, COR.tinta, 6) +
    forma("M0,-44A44,44 0 1 0 0.01,-44Z", COR.claro, [0, 0, 60, 60]) + C(0, 0, 34, COR.branco) + ticks +
    `<g${ID(o, "ponteiro")}><line x1="0" y1="6" x2="0" y2="-27" stroke="${COR.err}" stroke-width="4" stroke-linecap="round"/></g>` + C(0, 0, 4.5, COR.tinta, 'stroke="none"'), "translate(0 6) ");
}
export function mochila(o = {}) {
  return G(o, 100, `<path d="M-14,-40V-52Q-14,-58 0,-58Q14,-58 14,-52V-40" fill="none" stroke="${COR.tinta}" stroke-width="9" stroke-linecap="round"/><path d="M-14,-40V-52Q-14,-58 0,-58Q14,-58 14,-52V-40" fill="none" stroke="${COR.fundo}" stroke-width="4" stroke-linecap="round"/>` +
    forma(rr(-36, -42, 72, 92, 26), COR.destaque, [8, -50, 40, 110]) +
    `<path d="M-36,-8Q0,6 36,-8" fill="none" ${ST}/>` +
    forma(rr(-25, 12, 50, 32, 9), COR.roupaLuz, [6, 10, 30, 40]) + L(-17, 20, 17, 20, COR.claro, 2.5), "translate(0 4) ");
}
export function garrafinha(o = {}) {
  const id = "c" + hash("garrafa" + (o.id || ""));
  return G(o, 106, `<clipPath id="${id}"><path d="${rr(-19, -28, 38, 80, 11)}"/></clipPath>` +
    `<path d="${rr(-19, -28, 38, 80, 11)}" fill="${COR.claro}" fill-opacity=".5"/>` +
    `<rect${ID(o, "agua")} x="-19" y="6" width="38" height="46" fill="${COR.destaque}" fill-opacity=".85" clip-path="url(#${id})"/>` +
    `<path d="${rr(-19, -28, 38, 80, 11)}" fill="none" ${ST}/>` + R(-10, -40, 20, 14, 3, COR.claro, 'fill-opacity=".6"') +
    R(-13, -56, 26, 18, 5, COR.destaque) + L(-8, -20, -8, 30, "#fff", 4, 'opacity=".8"'), "translate(0 3) ");
}
export function checklist(o = {}) {
  const n = o.itens ?? 4, gap = Math.min(20, 66 / n);
  let it = "";
  for (let i = 0; i < n; i++) {
    const y = -22 + i * gap;
    it += R(-27, y - 5.5, 11, 11, 2, COR.branco, 'stroke-width="2.2"') + L(-6, y, 24, y, COR.tinta, 3);
    it += `<path${ID(o, "v" + i)} d="M-26,${y} L-21,${y + 6} L-10,${y - 12}" fill="none" stroke="${COR.ok}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" opacity="0"/>`;
  }
  return G(o, 100, forma(rr(-36, -50, 72, 100, 6), COR.branco, [18, -60, 40, 120], 0.85) + R(-36, -50, 72, 16, 6, COR.destaque) + it);
}
export function papel(o = {}) {
  let ls = ""; for (let i = 0; i < 5; i++) ls += L(-26, -22 + i * 14, i === 4 ? 6 : 26, -22 + i * 14, COR.tinta, 2.5, 'opacity=".55"');
  return G(o, 100, forma("M-38,-50H18L38,-30V50H-38Z", "#f3ecd6", [-60, 30, 120, 40], 0.88) +
    `<path d="M18,-50V-30H38Z" fill="${esc("#f3ecd6", 0.8)}" ${ST}/>` + ls);
}
export function caderno(o = {}) {
  let sp = ""; for (let i = 0; i < 6; i++) sp += `<rect x="-42" y="${-38 + i * 15}" width="16" height="7" rx="3.5" fill="${COR.claro}" ${ST} stroke-width="2.5"/>`;
  return G(o, 100, forma(rr(-36, -48, 72, 96, 6), COR.roupaLuz, [14, -60, 40, 120]) + R(-20, -26, 46, 34, 4, COR.branco) + L(-12, -16, 18, -16) + L(-12, -6, 8, -6) + sp);
}
export function notebook(o = {}) {
  return G(o, 90, R(-48, -46, 96, 66, 6, COR.roupaLuz) + R(-41, -39, 82, 52, 3, COR.fundo) +
    `<path d="M-41,-39H-4L-26,13H-41Z" fill="${COR.destaque}" fill-opacity=".35"/><rect x="-41" y="-39" width="82" height="52" rx="3" fill="none" ${ST} stroke-width="2"/>` +
    forma("M-58,20H58L66,38Q66,42 60,42H-60Q-66,42 -66,38Z", COR.claro, [-70, 32, 140, 14]) +
    L(-40, 27, 40, 27, CINZA, 3) + `<rect x="-12" y="32" width="24" height="5" rx="2.5" fill="${CINZA}"/>`, "translate(0 3) ");
}
export function fone(o = {}) {
  const band = "M-38,6C-38,-54 38,-54 38,6";
  return G(o, 100, `<path d="${band}" fill="none" stroke="${COR.tinta}" stroke-width="15" stroke-linecap="round"/><path d="${band}" fill="none" stroke="${COR.roupaLuz}" stroke-width="9" stroke-linecap="round"/>` +
    `<path d="M-40,34C-42,52 -30,52 -18,46" fill="none" stroke="${COR.tinta}" stroke-width="7" stroke-linecap="round"/><path d="M-40,34C-42,52 -30,52 -18,46" fill="none" stroke="${COR.roupaLuz}" stroke-width="3" stroke-linecap="round"/>` + C(-16, 46, 6, COR.fundo) +
    R(-52, -4, 24, 44, 10, COR.roupaLuz) + R(-34, 0, 12, 36, 6, COR.destaque) +
    R(28, -4, 24, 44, 10, COR.roupaLuz) + R(22, 0, 12, 36, 6, COR.destaque), "translate(0 -2) ");
}
export function cracha(o = {}) {
  const id = "c" + hash("cracha" + (o.id || ""));
  return G(o, 118, `<path d="M-18,-60L-3,-36M18,-60L3,-36" fill="none" stroke="${COR.tinta}" stroke-width="12" stroke-linecap="round"/><path d="M-18,-60L-3,-36M18,-60L3,-36" fill="none" stroke="${COR.destaque}" stroke-width="6" stroke-linecap="round"/>` +
    R(-8, -42, 16, 10, 3, CINZA) + `<clipPath id="${id}"><path d="${rr(-32, -32, 64, 84, 9)}"/></clipPath>` +
    `<path d="${rr(-32, -32, 64, 84, 9)}" fill="${COR.branco}"/><rect x="-32" y="-32" width="64" height="24" fill="${COR.destaque}" clip-path="url(#${id})"/><rect x="12" y="-8" width="20" height="60" fill="${esc(COR.branco, 0.88)}" clip-path="url(#${id})"/>` +
    `<path d="${rr(-32, -32, 64, 84, 9)}" fill="none" ${ST}/>` + C(0, 6, 11, COR.claro) + `<path d="M-18,38Q0,18 18,38Z" fill="${COR.claro}" ${ST}/>` + L(-16, 44, 16, 44, COR.tinta, 3, 'opacity=".5"'), "translate(0 8) ");
}
export function medalha(o = {}) {
  return G(o, 106, forma("M-30,-52H-8L10,2H-12Z", COR.destaque, null) + forma("M30,-52H8L-10,2H12Z", COR.branco, null) +
    forma("M0,-5A29,29 0 1 0 0.01,-5Z", COR.ouro, [0, 0, 40, 80]) +
    C(0, 24, 18, "none", `stroke="${esc(COR.ouro, 0.72)}"`) + `<path d="M0,13L3.4,21H11.4L5,26L7.4,34L0,29.2L-7.4,34L-5,26L-11.4,21H-3.4Z" fill="${esc(COR.ouro, 0.8)}"/>`, "translate(0 2) ");
}
// 6. balões
const rrTail = (w, h, cauda, r = 28) => {
  const x0 = -w / 2, x1 = w / 2, y0 = -h / 2, y1 = h / 2;
  const [b1, tip, b2] = cauda === "dir" ? [x1 - 96, x1 - 22, x1 - 44] : cauda === "esq" ? [x0 + 44, x0 + 22, x0 + 96] : [-26, 6, 26];
  const [a, c] = cauda === "dir" ? [b2, b1] : cauda === "esq" ? [b2, b1] : [b2, b1];
  return `M${x0 + r},${y0}H${x1 - r}Q${x1},${y0} ${x1},${y0 + r}V${y1 - r}Q${x1},${y1} ${x1 - r},${y1}H${Math.max(a, c)}L${tip},${y1 + 38}L${Math.min(a, c)},${y1}H${x0 + r}Q${x0},${y1} ${x0},${y1 - r}V${y0 + r}Q${x0},${y0} ${x0 + r},${y0}Z`;
};
const txt = (t, w) => (t ? `<text x="0" y="0" text-anchor="middle" dominant-baseline="central" font-family="Rotulo" font-weight="800" font-size="30" fill="${COR.fundo}">${t}</text>` : "");
export function balaoFala(o = {}) {
  const w = o.w ?? 360, h = o.h ?? 160, d = rrTail(w, h, o.cauda ?? "esq");
  return G(o, h + 38, `<path d="${d}" fill="${COR.branco}" ${ST} stroke-width="3.5"/>` + txt(o.texto, w), `translate(0 ${-19 * ((o.tam ?? h + 38) / (h + 38))}) `);
}
export function balaoPensa(o = {}) {
  const w = o.w ?? 360, h = o.h ?? 160, cauda = o.cauda ?? "esq", N = Math.max(8, Math.round(w / 38));
  const cs = []; for (let k = 0; k < N; k++) { const a = (2 * Math.PI * k) / N; cs.push([f1(Math.cos(a) * (w / 2 - 32)), f1(Math.sin(a) * (h / 2 - 30)), 34]); }
  const x0 = cauda === "dir" ? w / 2 - 50 : cauda === "esq" ? -w / 2 + 50 : 0, s = cauda === "dir" ? 1 : cauda === "esq" ? -1 : 0;
  const dots = [[x0, h / 2 + 12, 11], [x0 + s * 16, h / 2 + 30, 8], [x0 + s * 28, h / 2 + 44, 5.5]];
  const el = `<ellipse rx="${w / 2 - 34}" ry="${h / 2 - 30}"`;
  const all = (ex) => cs.concat(dots).map(([x, y, r]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="#fff" ${ex}/>`).join("") + `${el} fill="#fff" ${ex}/>`;
  return G(o, h + 50, `<g ${ST} stroke-width="3.5">${all("")}</g>${all("")}${txt(o.texto, w)}`, `translate(0 ${-25 * ((o.tam ?? h + 50) / (h + 50))}) `);
}

// 7. ícones
export function lampada(o = {}) {
  let raios = ""; for (let i = 0; i < 7; i++) { const a = (-90 + (i - 3) * 30) * Math.PI / 180; raios += L(f1(Math.cos(a) * 42), f1(-14 + Math.sin(a) * 42), f1(Math.cos(a) * 54), f1(-14 + Math.sin(a) * 54), COR.medida, 5); }
  return G(o, 112, `<g${ID(o, "luz")}>${raios}</g>` +
    forma("M-16,18C-16,6 -32,0 -32,-14A32,32 0 1 1 32,-14C32,0 16,6 16,18Z", COR.medida, [0, -60, 50, 100], 0.82) +
    `<path d="M-10,-20Q0,-6 10,-20" fill="none" stroke="${COR.tinta}" stroke-width="2.5" stroke-linecap="round" opacity=".6"/>` +
    `<path d="M-22,-24Q-20,-34 -12,-38" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" opacity=".8"/>` +
    R(-14, 18, 28, 9, 3, CINZA) + R(-12, 27, 24, 9, 3, esc(CINZA)) + R(-6, 36, 12, 7, 3, COR.tinta), "translate(0 5) ");
}
export function olho(o = {}) {
  const d = "M-52,0Q0,-48 52,0Q0,48 -52,0Z", id = "c" + hash("olho" + (o.id || ""));
  return G(o, 100, `<clipPath id="${id}"><path d="${d}"/></clipPath><path d="${d}" fill="${COR.branco}"/><rect x="-60" y="-50" width="120" height="30" fill="${esc(COR.branco, 0.86)}" clip-path="url(#${id})"/>` +
    `<g clip-path="url(#${id})">${C(0, 0, 25, COR.destaque)}${C(0, 0, 11, COR.tinta, 'stroke="none"')}<circle cx="-8" cy="-9" r="5" fill="#fff"/></g><path d="${d}" fill="none" ${ST}/>`);
}
export function ouvido(o = {}) {
  return G(o, 100, forma("M-6,48C-30,40 -34,20 -30,-8C-26,-38 -6,-52 14,-50C38,-48 46,-26 40,-4C34,18 18,18 14,32C10,48 6,52 -6,48Z", COR.laranjaClaro, [14, -60, 50, 120], 0.86) +
    `<path d="M4,-32C24,-36 30,-16 22,-4C16,6 4,6 4,22" fill="none" ${ST}/><path d="M-10,-20C-14,-6 -12,8 -4,16" fill="none" stroke="${COR.tinta}" stroke-width="3" stroke-linecap="round" opacity=".5"/>`);
}
export function seta(o = {}) {
  const cor = o.cor ?? COR.destaque;
  return G(o, 70, `<g transform="rotate(${o.ang ?? 0})">${forma("M-52,-15H6V-34L50,0L6,34V15H-52Z", cor, [-60, 2, 120, 40], 0.78)}</g>`);
}
const marca = (cor, tracos) => (o = {}) => G(o, 100, C(0, 0, 47, cor) + `<path d="${tracos}" fill="none" stroke="#fff" stroke-width="11" stroke-linecap="round" stroke-linejoin="round"/>`);
export const check = (o) => marca(COR.ok, "M-22,2L-6,18L24,-18")(o);
export const xis = (o) => marca(COR.err, "M-18,-18L18,18M18,-18L-18,18")(o);
export function estrela(o = {}) {
  const pts = []; for (let i = 0; i < 10; i++) { const a = (-90 + i * 36) * Math.PI / 180, r = i % 2 ? 22 : 50; pts.push(`${f1(Math.cos(a) * r)},${f1(Math.sin(a) * r)}`); }
  return G(o, 95, forma(`M${pts.join("L")}Z`, COR.ouro, [0, -60, 60, 120], 0.82), "translate(0 4) ");
}
export function coracao(o = {}) {
  return G(o, 82, forma("M0,40C-62,2 -46,-44 -21,-42C-8,-41 0,-32 0,-24C0,-32 8,-41 21,-42C46,-44 62,2 0,40Z", COR.errVivo, [0, -60, 70, 110], 0.8) +
    `<path d="M-30,-26C-38,-24 -42,-14 -40,-6" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" opacity=".7"/>`);
}
export function alvo(o = {}) {
  return G(o, 100, C(0, 0, 48, COR.err) + C(0, 0, 36, COR.branco) + C(0, 0, 24, COR.err) + C(0, 0, 11, COR.branco));
}

// 8. seta desenhada à mão: coordenadas absolutas (x1,y1) -> (x2,y2)
export function setaMao(o = {}) {
  const { x1 = 0, y1 = 0, x2 = 200, y2 = 0, curva = 0.25, cor = COR.tinta, largura = 7 } = o;
  const dx = x2 - x1, dy = y2 - y1, d = Math.hypot(dx, dy) || 1, nx = -dy / d, ny = dx / d;
  const cx = (x1 + x2) / 2 + nx * d * curva, cy = (y1 + y2) / 2 + ny * d * curva;
  const N = 40, pt = (t) => {
    const u = 1 - t, w = 1.5 * Math.sin(t * Math.PI * 4); // ondinha de 1,5 px
    return [u * u * x1 + 2 * u * t * cx + t * t * x2 + nx * w, u * u * y1 + 2 * u * t * cy + t * t * y2 + ny * w];
  };
  let path = ""; for (let i = 0; i <= N; i++) { const [x, y] = pt(i / N); path += `${i ? "L" : "M"}${f1(x)},${f1(y)}`; }
  const [ex, ey] = pt(1), [px, py] = pt(0.97), a = Math.atan2(ey - py, ex - px), V = (da) => `${f1(ex - Math.cos(a + da) * 24)},${f1(ey - Math.sin(a + da) * 24)}`;
  const at = `fill="none" stroke="${cor}" stroke-width="${largura}" stroke-linecap="round" stroke-linejoin="round"`;
  return `<g${o.id ? ` id="${o.id}"` : ""}><path${ID(o, "traco")} d="${path}" pathLength="1" stroke-dasharray="1" stroke-dashoffset="0" ${at}/><path${ID(o, "ponta")} d="M${V(0.5)}L${f1(ex)},${f1(ey)}L${V(-0.5)}" ${at}/></g>`;
}

// 9. chip (pílula)
export function chip(o = {}) {
  const t = o.texto ?? "", fs = 28, cor = o.cor ?? COR.destaque, w = f1(0.62 * fs * t.length + 48), h = 52;
  const tc = lum(cor) < 0.4 ? COR.claro : COR.fundo;
  return G(o, h, `<rect x="${-w / 2}" y="${-h / 2}" width="${w}" height="${h}" rx="26" fill="${cor}"/>` +
    `<text x="0" y="1" text-anchor="middle" dominant-baseline="central" font-family="Rotulo" font-weight="800" font-size="${fs}" fill="${tc}">${t}</text>`);
}

export const OBJETOS = { bola, cone, apito, prancheta, relogio, mochila, garrafinha, checklist, papel, caderno, notebook, fone, cracha, medalha, balaoFala, balaoPensa, lampada, olho, ouvido, seta, check, xis, estrela, coracao, alvo, setaMao, chip };
