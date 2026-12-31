// Rig 2D do elenco: um estado numérico por personagem (ângulos em graus, sentido horário positivo, como no SVG) que a timeline GSAP
// anima, e um render que escreve os transforms nas partes nomeadas. Tudo é função do tempo da timeline: piscar, respirar e o
// micro-movimento de quem está parado saem de t, sem relógio próprio e sem Math.random. 
//
// Pernas por IK (padrão, S.ik = 1): o estado diz onde estão os pés (peEx, peDx: x em relação à origem do personagem; peEy, peDy:
// altura acima do chão), quanto o quadril anda (qx) e agacha (agacha). O rig calcula coxa, joelho e pé, mantém a sola no chão e põe
// o quadril na altura que as pernas alcançam (joelho nunca trava: mínimo 8°). Pé cravado não patina: basta não mexer em peLx.
// Com S.ik = 0 ou S.assento, valem os ângulos coxa/joelho/pe (modo antigo).
import { GEOM, EXPR } from "./elenco.mjs";

export const POSE0 = {
  x: 0, y: 0, escala: 1, giro: 0, pulo: 0, inclina: 0, tronco: 0, cabeca: 0,
  ik: 1, peEx: 0, peEy: 0, peDx: 0, peDy: 0, qx: 0, agacha: 0, saltoE: 0, saltoD: 0,
  coxaD: 0, joelhoD: 0, peD: 0, coxaE: 0, joelhoE: 0, peE: 0,
  ombroD: 3, cotoveloD: -9, maoD: 4, ombroE: -3, cotoveloE: 9, maoE: -4,
  olharX: 0, olharY: 0, abre: 1, piscaAuto: 1, respira: 1, vivo: 1, fala: 0, assento: null, visivel: 1, costas: 0,
  expr: "neutra", formaD: "aberta", formaE: "aberta",
};
const FORMAS = ["aberta", "punho", "aponta", "joinha"];
const BOCAS = ["neutra", "atenta", "feliz", "pensa", "surpresa", "tenta", "serio", "fala"];
const R2D = Math.PI / 180, KMIN = 8;
const RIGS = [], DRIVERS = [];
// Função extra chamada a cada quadro com o tempo da timeline (bola presa à mão, mão do marcador). Roda ANTES do desenho dos rigs.
export const aCadaQuadro = (fn) => DRIVERS.push(fn);

const base = (el) => { const m = /translate\(([-\d.]+)[ ,]+([-\d.]+)\)/.exec(el?.getAttribute("transform") || ""); return m ? [+m[1], +m[2]] : [0, 0]; };
const hash = (s) => [...s].reduce((h, c) => (Math.imul(h ^ c.charCodeAt(0), 2654435761) >>> 0), 2166136261);
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));

// IK de 2 ossos: do quadril (0,0) ao alvo (dx, dy>0 para baixo). kdir = para que lado o joelho aponta (+1 = +x da tela).
// Devolve ângulos de mundo (graus a partir da vertical, + = para +x) da coxa e da canela, e a flexão do joelho.
export function ik2(L1, L2, dx, dy, kdir, kmin = KMIN) {
  const dmax = Math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(kmin * R2D)), dmin = Math.abs(L1 - L2) + 1;
  let d = Math.hypot(dx, dy);
  if (d > dmax) { dx *= dmax / d; dy *= dmax / d; d = dmax; }
  if (d < dmin) d = dmin;
  const k = Math.PI - Math.acos(clamp((L1 * L1 + L2 * L2 - d * d) / (2 * L1 * L2), -1, 1));
  const phi = Math.atan2(dx, dy), al = Math.acos(clamp((L1 * L1 + d * d - L2 * L2) / (2 * L1 * d), -1, 1));
  const coxa = phi + kdir * al;
  return { coxa: coxa / R2D, canela: (coxa - kdir * k) / R2D, k: k / R2D };
}

// Pernas e posição do corpo para o estado S (usado pelo render e pela cinemática direta, para darem o mesmo resultado)
function pernas(M, S) {
  const ext = (a, b) => M.coxa * Math.cos(a * R2D) + M.canela * Math.cos((a + b) * R2D);
  if (S.assento || !S.ik) {
    const queda = S.assento ? -M.hipY - (S.assento === true ? M.canela + M.tornozelo + 2 : S.assento) : (M.coxa + M.canela) - Math.max(ext(S.coxaE, S.joelhoE), ext(S.coxaD, S.joelhoD));
    return { ox: 0, oy: queda, E: { coxa: S.coxaE, joelho: S.joelhoE, pe: S.peE }, D: { coxa: S.coxaD, joelho: S.joelhoD, pe: S.peD } };
  }
  const L1 = M.coxa, L2 = M.canela, Lmax = Math.sqrt(L1 * L1 + L2 * L2 + 2 * L1 * L2 * Math.cos(KMIN * R2D));
  const g = S.giro ?? 0, frente = Math.abs(g) < 0.5, dirF = g >= 0 ? 1 : -1;
  const pe = { E: [S.peEx - S.qx, S.peEy, S.saltoE], D: [S.peDx - S.qx, S.peDy, S.saltoD] };
  // altura do quadril: a que a perna mais "esticada" alcança (joelho com 8°), menos o agachamento
  let yh = Infinity;
  for (const L of ["E", "D"]) { const [dx, ly] = pe[L]; yh = Math.min(yh, M.tornozelo + ly + Math.sqrt(Math.max(0, Lmax * Lmax - dx * dx))); }
  yh -= S.agacha;
  const out = { ox: S.qx, oy: -yh - M.hipY };
  for (const [L, s] of [["E", 1], ["D", -1]]) {
    const [dx, ly, salto] = pe[L], kdir = frente ? s : dirF; // de frente, os joelhos abrem para os lados; de perfil, vão para a frente
    const r = ik2(L1, L2, dx, yh - M.tornozelo - ly, kdir);
    out[L] = { coxa: -r.coxa, joelho: kdir * r.k, pe: r.canela + (frente ? 0 : dirF * salto) };
  }
  return out;
}

// Vistas claras: o personagem é FRENTE (|giro| < 0,5), PERFIL (|giro| ≥ 0,5, olhando para o lado do sinal) ou COSTAS (S.costas).
// Entre frente e perfil só se passa girando em 3 a 4 quadros. No perfil, ombros e quadril vão para o centro.
export function vistaDe(R, S) {
  const g = clamp(S.giro ?? 0, -1, 1);
  if (S.costas) return "costas";
  if (Math.abs(g) < 0.5) return "frente";
  return g > 0 ? "dir" : "esq";
}
function largura(R, g, costas) {
  const pt = R.cfg.porte || 1, k = !costas ? Math.min(1, Math.abs(g) * 1.25) : 0;
  return { braco: (pt - 1) * R.M.ombroX - 0.9 * k * pt * R.M.ombroX, perna: 0.9 * k * R.M.hipX };
}

// Rosto em números, para a trilha poder interpolar de uma expressão à outra (animacoes.mjs, TROCA_ROSTO): sobrancelha E (sobe,
// inclina), sobrancelha D (sobe, inclina), escala do olho, olhar (x, y), aperto e a caixa da boca (centro x, y, largura, altura) de
// frente e de perfil. A caixa é medida no desenho uma vez por rig; os 3 px a mais são o traço, que o getBBox não conta.
export function rostoDe(R, expr) {
  const X = EXPR[expr] || EXPR.neutra, [sy, sr] = X.sob, [ox, oy] = X.olhar || [0, 0], m = X.sobAssim ? 0 : 1;
  const caixa = (el) => { const b = el?.getBBox?.() || { x: 0, y: 0, width: 0, height: 0 }; return [b.x + b.width / 2, b.y + b.height / 2, b.width + 3, b.height + 3]; };
  const cx = ((R.caixas ||= {})[X.boca] ||= [...caixa(R.bocas[X.boca]), ...caixa(R.bocasP[X.boca])]);
  return [sy, sr, sy * m, sr * m, X.olho, ox, oy, X.apertado ? 0.82 : 1, ...cx];
}

// Liga um personagem já desenhado (personagem(cfg) dentro de um <svg>) ao rig. Devolve { S, render, id, M, cfg, ult }.
export function rig(id, cfg = {}, pose = {}) {
  const $ = (p) => document.getElementById(`${id}-${p}`), raiz = document.getElementById(id);
  if (!raiz) throw new Error(`rig: #${id} não está na página`);
  const M = GEOM;
  const el = {}; ["corpo", "tronco", "cabeca", "rosto", "peito", "topo", "atras", "frente", "sombra", "orelhaE", "orelhaD"].forEach((p) => (el[p] = $(p)));
  for (const L of ["E", "D"]) for (const p of ["coxa", "joelho", "pe", "braco", "ombro", "cotovelo", "mao", "olho", "sob"]) el[p + L] = $(p + L);
  const peF = { E: $("peE-f"), D: $("peD-f") }, peL = { E: $("peE-l"), D: $("peD-l") };
  const olhoP = { E: $("olhoE-p"), D: $("olhoD-p") }, sobB = { E: base(el.sobE), D: base(el.sobD) };
  const orelhaX = { E: +(el.orelhaE?.getAttribute("data-x") || 0), D: +(el.orelhaD?.getAttribute("data-x") || 0) };
  const bocas = Object.fromEntries(BOCAS.map((b) => [b, $(`boca-${b}`)]));
  const itens = { E: $("itemE"), D: $("itemD") };
  const maos = { E: Object.fromEntries(FORMAS.map((f) => [f, $(`maoE-${f}`)])), D: Object.fromEntries(FORMAS.map((f) => [f, $(`maoD-${f}`)])) };
  const S = { ...POSE0, escala: cfg.escala || 1, ...pose };
  const cabEsc = cfg.cabecaEsc || 1, h = hash(id), periodo = 3.1 + (h % 9) * 0.23, fase = (h % 97) / 97 * periodo;
  let lado0 = null;
  const busto = $("busto"), R = { id, S, M, cfg };
  const V = { F: [$("vF"), $("hF")], P: [$("vP"), $("hP")], C: [$("vC"), $("hC")] }, olhoPP = $("olhoP-p"), sobP = $("sobP"), sobPB = base(sobP);
  const bocasP = Object.fromEntries(BOCAS.map((b) => [b, $(`bocaP-${b}`)]));
  Object.assign(R, { bocas, bocasP });
  let perto0 = null;
  const kneeY = M.hipY + M.coxa, ankY = kneeY + M.canela;

  function render(t = 0) {
    const g = clamp(S.giro, -1, 1), v = S.vivo;
    // micro-movimento de quem está "parado": troca de peso, respiração no tronco, cabeça que acomoda (nunca pose congelada)
    const w1 = Math.sin((t + fase) * 2 * Math.PI / 4.3), w2 = Math.sin((t + fase * 1.7) * 2 * Math.PI / 5.9), w3 = Math.sin((t + fase * 0.6) * 2 * Math.PI / 3.7);
    const Sv = v ? { ...S, qx: S.qx + 1.6 * v * w1, tronco: S.tronco + 0.6 * v * w2, cabeca: S.cabeca + 1.2 * v * w3 } : S;
    const P = pernas(M, Sv);
    raiz.setAttribute("transform", `translate(${S.x} ${S.y}) scale(${S.escala})`);
    raiz.setAttribute("opacity", S.visivel);
    el.sombra?.setAttribute("transform", `translate(${(P.ox * 0.6).toFixed(2)} 0) scale(${Math.max(0.55, 1 - S.pulo / 260)} 1)`);
    const costas = !!S.costas, a = Math.abs(g), vista = vistaDe(R, S), perfil = vista === "dir" || vista === "esq";
    R.facing = vista;
    el.corpo.setAttribute("transform", `translate(${P.ox.toFixed(2)} ${(P.oy - S.pulo).toFixed(2)}) rotate(${S.inclina} 0 0)${costas ? " scale(-1 1)" : ""}`);
    const dirF = g >= 0 ? 1 : -1, larg = largura(R, g, costas), pt = cfg.porte || 1;
    for (const [k, on] of [["F", !perfil && !costas], ["P", perfil], ["C", costas]]) for (const e of V[k]) e?.setAttribute("opacity", on ? 1 : 0);
    // giro: a frente estreita até 0,6 e troca para o perfil estreito que abre até 1 (a "rotação" em 3 a 4 quadros)
    const sx = costas ? 1 : perfil ? dirF * (0.6 + 0.8 * (a - 0.5)) : 1 - 0.8 * a;
    busto?.setAttribute("transform", `scale(${(pt * sx).toFixed(3)} 1)`);
    V.F[1]?.setAttribute("transform", `scale(${(1 - 0.5 * a).toFixed(3)} 1)`);
    V.P[1]?.setAttribute("transform", `scale(${(dirF * (0.8 + 0.4 * (a - 0.5))).toFixed(3)} 1)`);
    for (const [L, s] of [["E", 1], ["D", -1]]) {
      const x = s * M.hipX, pl = P[L];
      el["braco" + L]?.setAttribute("transform", `translate(${(s * larg.braco).toFixed(2)} 0)`);
      el["coxa" + L].setAttribute("transform", `translate(${(-s * larg.perna).toFixed(2)} 0) rotate(${pl.coxa.toFixed(2)} ${x} ${M.hipY})`);
      el["joelho" + L].setAttribute("transform", `rotate(${pl.joelho.toFixed(2)} ${x} ${kneeY})`);
      el["pe" + L].setAttribute("transform", `rotate(${pl.pe.toFixed(2)} ${x} ${ankY})`);
      peF[L]?.setAttribute("opacity", perfil ? 0 : 1);
      if (peL[L]) { peL[L].setAttribute("opacity", perfil ? 1 : 0); peL[L].setAttribute("transform", `translate(${x} 0) scale(${dirF} 1) translate(${-x} 0)`); }
      const sx = s * M.ombroX, eY = M.ombroY + M.braco, wY = eY + M.antebraco;
      el["ombro" + L].setAttribute("transform", `rotate(${(S["ombro" + L] + s * -1.2 * v * w3).toFixed(2)} ${sx} ${M.ombroY})`);
      el["cotovelo" + L].setAttribute("transform", `rotate(${S["cotovelo" + L]} ${sx} ${eY})`);
      el["mao" + L].setAttribute("transform", `rotate(${S["mao" + L]} ${sx} ${wY})`);
      const forma = S["forma" + L];
      for (const f of FORMAS) maos[L][f]?.setAttribute("opacity", f === forma ? 1 : 0);
      itens[L]?.setAttribute("opacity", forma === "punho" ? 1 : 0); // o objeto só fica na mão fechada; apontar, acenar e joinha soltam
    }
    // virado para a direita da tela, o lado E fica longe da câmera (braço atrás do tronco, perna por baixo); para a esquerda, o D
    const lado = costas ? null : g > 0.15 ? "E" : g < -0.15 ? "D" : null;
    if (lado !== lado0) {
      for (const L of ["E", "D"]) (L === lado ? el.atras : el.frente).appendChild(el["braco" + L]);
      if (lado) el.corpo.insertBefore(el["coxa" + (lado === "E" ? "D" : "E")], el.tronco); // perna perto da câmera por cima
      lado0 = lado;
    }
    const resp = 1 + 0.012 * S.respira * Math.sin((t + fase) * 2 * Math.PI / 3.2);
    el.tronco.setAttribute("transform", `translate(0 ${M.hipY}) rotate(${Sv.tronco.toFixed(2)}) scale(1 ${resp.toFixed(4)}) translate(0 ${-M.hipY})`);
    el.cabeca.setAttribute("transform", `translate(0 ${M.pescocoY}) rotate(${Sv.cabeca.toFixed(2)}) scale(${cabEsc}) translate(0 ${-M.pescocoY})`);
    el.rosto.setAttribute("transform", `translate(${(g * M.giroRosto).toFixed(2)} 0)`);
    el.topo.setAttribute("transform", `translate(${(g * M.giroRosto * 0.45).toFixed(2)} 0)`);
    el.peito.setAttribute("transform", `translate(${(g * M.giroPeito).toFixed(2)} 0)`);
    const mexe = 1.5 * Math.sin((t + fase * 0.7) * 1.7);
    for (const [L, s] of [["E", 1], ["D", -1]]) {
      const oe = el["orelha" + L]; if (!oe) continue;
      const perto = (s > 0) === (g > 0), dx = g * (perto ? 10 : 16), sc = 1 - (perto ? 0 : Math.abs(g) * 0.12);
      oe.setAttribute("transform", `translate(${dx.toFixed(2)} 0) rotate(${(s * mexe).toFixed(2)} ${orelhaX[L]} -304) translate(${orelhaX[L]} -304) scale(${sc.toFixed(3)}) translate(${-orelhaX[L]} 304)`);
    }
    // expressão: boca, sobrancelhas, olhos (piscar automático + "abre" do estado)
    // S.rosto = rosto a caminho da expressão nova, escrito pela trilha; só vale se for desta expressão (camada ou página pode ter posto outra)
    const X = EXPR[S.expr] || EXPR.neutra, troca = S.rosto?.expr === S.expr ? S.rosto : null;
    const [sobE, rotE, sobD, rotD, sc, olhX, olhY, ap] = troca ? troca.v : [X.sob[0], X.sob[1], X.sobAssim ? 0 : X.sob[0], X.sobAssim ? 0 : X.sob[1], X.olho, ...(X.olhar || [0, 0]), X.apertado ? 0.82 : 1];
    let boca = troca ? troca.boca : X.boca;
    if (S.fala > 0) boca = Math.floor((t + fase) * 7.5) % 3 === 0 ? "atenta" : "fala";
    for (const b of BOCAS) { bocas[b]?.setAttribute("opacity", b === boca ? 1 : 0); bocasP[b]?.setAttribute("opacity", b === boca ? 1 : 0); }
    // boca: uma só na tela, esticada para a caixa que vai da boca antiga à nova; a forma troca no meio, quando as duas têm a mesma caixa
    if (R.caixas) for (const b of BOCAS) for (const [el, i] of [[bocas[b], 0], [bocasP[b], 4]]) {
      if (!el) continue;
      const c = troca && b === boca && !(S.fala > 0) && R.caixas[b].slice(i, i + 4), d = c && troca.v.slice(8 + i, 12 + i);
      if (!c || c.every((v, j) => v === d[j])) el.removeAttribute("transform");
      else el.setAttribute("transform", `translate(${d[0].toFixed(2)} ${d[1].toFixed(2)}) scale(${(d[2] / c[2]).toFixed(3)} ${(d[3] / c[3]).toFixed(3)}) translate(${-c[0]} ${-c[1]})`);
    }
    sobP?.setAttribute("transform", `translate(${sobPB[0]} ${sobPB[1] + sobE}) rotate(${-rotE * 0.5})`);
    for (const [L, s] of [["E", 1], ["D", -1]]) {
      const [bx, by] = sobB[L], dy = L === "D" ? sobD : sobE, rot = L === "D" ? rotD : rotE;
      el["sob" + L]?.setAttribute("transform", `translate(${bx} ${by + dy}) rotate(${-s * rot})`);
    }
    const pisca = S.piscaAuto && ((t + fase) % periodo) < 0.12 ? 0.08 : 1, k = Math.max(0.06, Math.min(pisca, S.abre)) * ap;
    for (const L of ["E", "D"]) olhoP[L]?.setAttribute("transform", `translate(${S.olharX + olhX} ${S.olharY + olhY}) scale(${sc} ${(sc * k).toFixed(3)})`);
    olhoPP?.setAttribute("transform", `translate(${Math.abs(S.olharX + olhX) * 0.5} ${S.olharY + olhY}) scale(${sc} ${(sc * k).toFixed(3)})`);
  }
  render(0);
  Object.assign(R, { render, ult: { ...S } }); // ult: a última pose pedida (as animações partem dela e a atualizam)
  RIGS.push(R);
  return R;
}

// Chame uma vez depois de montar a timeline: a cada quadro (seek do HyperFrames) os drivers rodam e depois os rigs redesenham.
export function ligar(tl) {
  const antes = tl.eventCallback("onUpdate");
  const tudo = (t) => { for (const f of DRIVERS) f(t); for (const r of RIGS) if (!r.janela || (t >= r.janela[0] && t <= r.janela[1])) r.render(t); }; // R.janela = [t0, t1]: fora dela o rig não é desenhado (vídeo longo, muitos personagens)
  tl.eventCallback("onUpdate", () => { antes && antes(); tudo(tl.time()); });
  tudo(tl.time());
}
export const rigs = () => RIGS;

// Cinemática direta: onde está o centro da mão L ("E"/"D") na página, para a pose S (o estado atual ou uma pose futura).
// Não inclui o micro-movimento (±2 px): para a bola na mão, isso não aparece.
const rot = ([x, y], [cx, cy], a) => { const c = Math.cos(a * R2D), n = Math.sin(a * R2D), dx = x - cx, dy = y - cy; return [cx + dx * c - dy * n, cy + dx * n + dy * c]; };
function troncoParaPagina(R, S, p) {
  const M = R.M, P = pernas(M, { ...POSE0, ...S });
  p = rot(p, [0, M.hipY], S.tronco ?? 0);
  if (S.costas) p = [-p[0], p[1]];
  p = rot(p, [0, 0], S.inclina ?? 0); p = [p[0] + P.ox, p[1] + P.oy - (S.pulo ?? 0)];
  const e = S.escala ?? 1; return { x: (S.x ?? 0) + p[0] * e, y: (S.y ?? 0) + p[1] * e };
}
export function pontoMao(R, L, S = R.S) {
  const M = R.M, s = L === "E" ? 1 : -1, sx = s * M.ombroX, eY = M.ombroY + M.braco, wY = eY + M.antebraco;
  let p = [sx, wY + M.mao * 0.8];
  p = rot(p, [sx, wY], S["mao" + L] ?? 0); p = rot(p, [sx, eY], S["cotovelo" + L] ?? 0); p = rot(p, [sx, M.ombroY], S["ombro" + L] ?? 0);
  p = [p[0] + s * largura(R, S.giro ?? 0, S.costas).braco, p[1]];
  return troncoParaPagina(R, S, p);
}
// Geometria do corpo na pose S, em px da página (para a conferência da estrutura corporal, conferirCorpo):
// quadril e pescoço, cada pé (x, y da sola, altura acima do chão, quanto falta para a perna alcançar o alvo) e a flexão de cada joelho.
export function corpoEm(R, S) {
  const M = R.M, S1 = { ...POSE0, ...S }, P = pernas(M, S1), e = S1.escala ?? 1, X = S1.x ?? 0, Y = S1.y ?? 0;
  const assento = !!(S1.assento || !S1.ik), yh = -(P.oy + M.hipY), Lmax = Math.sqrt(M.coxa ** 2 + M.canela ** 2 + 2 * M.coxa * M.canela * Math.cos(KMIN * R2D));
  const out = { assento, quadrilAlto: (yh - M.tornozelo) / (M.coxa + M.canela), altura: M.altura * e, quadril: { x: X + P.ox * e, y: Y - (yh + (S1.pulo ?? 0)) * e }, pescoco: troncoParaPagina(R, S1, [0, M.pescocoY]), pes: {}, joelho: {} };
  for (const L of ["E", "D"]) {
    const lx = S1["pe" + L + "x"], ly = S1["pe" + L + "y"], dx = lx - S1.qx, dy = yh - M.tornozelo - ly;
    out.pes[L] = { x: X + lx * e, y: Y - ly * e, alto: ly, falta: Math.hypot(dx, dy) - Lmax };
    out.joelho[L] = assento ? 0 : ik2(M.coxa, M.canela, dx, dy, 1).k;
  }
  return out;
}
// IK do braço: ângulos de ombro e cotovelo para a mão L chegar ao ponto (px, py) da página, com o resto do corpo na pose S.
// O cotovelo dobra para baixo (o lado natural para segurar ou receber à frente do corpo); com atras = dir (+1/-1, para onde o
// personagem olha), o cotovelo vai para trás do corpo (segurar a bola à frente da cintura com o antebraço por baixo).
export function bracoIK(R, L, px, py, S = R.S, atras = 0) {
  const M = R.M, s = L === "E" ? 1 : -1, e = S.escala ?? 1, P = pernas(M, { ...POSE0, ...S });
  let p = [(px - (S.x ?? 0)) / e, (py - (S.y ?? 0)) / e];
  p = [p[0] - P.ox, p[1] - P.oy + (S.pulo ?? 0)]; p = rot(p, [0, 0], -(S.inclina ?? 0)); if (S.costas) p = [-p[0], p[1]]; p = rot(p, [0, M.hipY], -(S.tronco ?? 0));
  const sx = s * M.ombroX + s * largura(R, S.giro ?? 0, S.costas).braco, dx = p[0] - sx, dy = p[1] - M.ombroY;
  const sols = [1, -1].map((k) => ik2(M.braco, M.antebraco + M.mao * 0.8, dx, dy, k, 2));
  const nota = (s) => (atras ? -atras * Math.sin(s.coxa * R2D) : Math.cos(s.coxa * R2D)); // cotovelo mais atrás, ou mais baixo
  const best = sols.reduce((a, b) => (nota(b) > nota(a) ? b : a));
  return { ["ombro" + L]: -best.coxa, ["cotovelo" + L]: -(best.canela - best.coxa) };
}

// Poses-base (ângulos de frente). Para perfil passe giro (+1 = olhando para a direita da tela); costas: 1 para a vista de costas. Pernas: pés e quadril (IK).
export const POSES = {
  parado: {},
  acenar: { ombroD: 112, cotoveloD: 62, maoD: -8, formaD: "aberta", cabeca: -4, expr: "feliz" },
  apontar: { ombroE: -84, cotoveloE: -6, formaE: "aponta", maoE: 0, cabeca: 5, olharX: 2, expr: "atenta" },
  andar: { giro: 1, peEx: 34, peDx: -30, saltoD: 22, peDy: 3, ombroD: -16, cotoveloD: -18, ombroE: 14, cotoveloE: -10, tronco: 2, expr: "feliz" },
  bracosAbertos: { ombroD: 108, cotoveloD: 10, ombroE: -108, cotoveloE: -10, formaD: "aberta", formaE: "aberta", peEx: 10, peDx: -10, expr: "feliz" },
  maoLevantada: { ombroD: 78, cotoveloD: 90, maoD: 4, formaD: "aberta", expr: "atenta" },
  sentadoLendo: { giro: 1, ik: 0, assento: true, coxaE: -86, joelhoE: 86, coxaD: -80, joelhoD: 80, ombroE: -34, cotoveloE: -84, ombroD: -26, cotoveloD: -92, formaE: "punho", formaD: "punho", cabeca: 8, olharY: 2, expr: "atenta" },
  bracosCruzados: { ombroD: 8, cotoveloD: -96, ombroE: -10, cotoveloE: 106, maoD: -6, maoE: 6, peEx: 9, peDx: -9, expr: "neutra" },
  joinha: { ombroE: -30, cotoveloE: 100, maoE: 0, formaE: "joinha", expr: "tentando" },
  pensar: { ombroE: -14, cotoveloE: 150, formaE: "punho", cabeca: 6, expr: "pensando" },
};
