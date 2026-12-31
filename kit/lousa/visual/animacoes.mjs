// Animações do elenco por nome. Cada uma acrescenta chaves à TRILHA do personagem a partir de t (s) e devolve o instante em que termina.
// R = rig(...) de rig.mjs. dir: +1 olhando para a direita da tela, -1 para a esquerda (perfil).
// Sentido dos ângulos (SVG): braço/perna para a frente = -dir*θ; tronco inclinado para a frente = +dir*θ.
//
// Como o movimento fica natural:
// - Trilha determinística: cada articulação é uma lista de segmentos (início, fim, valor, curva) avaliada a cada quadro como função
//   do tempo. Seek para qualquer t dá o mesmo quadro; um segmento novo parte do valor que a articulação TEM naquele instante (sem salto).
// - Curva padrão de mínimo solavanco 10u³−15u⁴+6u⁵ (velocidade em sino), nunca linear entre chaves.
// - Sobreposição: o movimento nasce no centro. Quadril, pernas e tronco no quadro 0; ombro +1; cotovelo e cabeça +2; mão e olhar +3
//  . Em gestos soltos, cotovelo e mão passam 8% do alvo e voltam (seguimento, checklist 14).
// - Andar e correr: pés por IK cravados no chão; o pé só anda no balanço; o quadril sobe no apoio simples e desce no
//   duplo pela própria perna; braços em oposição com 2 quadros de atraso; tronco inclina com a aceleração, arctan(a/g).
// - Voo (pulo, bola): g = 9,8 m/s² na escala do personagem (altura do desenho = 1,55 m).
import { POSE0, aCadaQuadro, pontoMao, vistaDe, corpoEm, rostoDe, rigs } from "./rig.mjs";
import { COR } from "./cores.mjs";
import { EXPR } from "./elenco.mjs";

const Q = 1 / 30, G = 9.8, ALTURA_M = 1.55;
const c01 = (u) => Math.max(0, Math.min(1, u));
const EASE = {
  mj: (u) => u * u * u * (10 - 15 * u + 6 * u * u),
  out: (u) => 1 - (1 - u) ** 3,
  in: (u) => u * u,
  none: (u) => u,
};
const lisa = (u) => EASE.mj(c01(u));
const NIVEL = (k) => (/^ombro/.test(k) ? 1 : /^(cotovelo|cabeca)/.test(k) ? 2 : /^(mao|olhar|forma)/.test(k) ? 3 : 0);
const DISTAL = /^(cotovelo|mao)[DE]$/;
const frente = (dir, a) => -dir * a; // ângulo de braço ou perna para a frente
const lado = (L) => (L === "E" ? -1 : 1); // espelho dos ângulos de frente para o lado E
// de perfil (+1 direita, -1 esquerda) ou 0 de frente/costas: no perfil os dois braços usam frente(dir, a), nunca o espelho da vista de frente
const perfil = (R, t) => { const v = vistaDe(R, estadoEm(R, t)); return v === "dir" ? 1 : v === "esq" ? -1 : 0; };
const pxPorM = (R, S) => (R.M.altura * (S.escala ?? 1)) / ALTURA_M; // px da página por metro
const easeDe = (e) => (EASE[e] ? e : !e ? "mj" : /none|linear/.test(e) ? "none" : /back|out/.test(e) ? "out" : /\.in$|in\(/.test(e) ? "in" : "mj");

// ---------- trilha ----------
function trilha(R) {
  if (R.trilha) return R.trilha;
  const T = (R.trilha = { base: { ...R.S }, segs: {}, camadas: [], sujo: false });
  aCadaQuadro((t) => aplicar(R, t)); // roda antes do desenho dos rigs (ligar)
  return T;
}
const ordenar = (T) => { for (const k in T.segs) T.segs[k].sort((a, b) => a.t0 - b.t0); T.sujo = false; };
const noSeg = (s, ini, t) => (typeof s.v !== "number" || typeof ini !== "number" || s.t1 <= s.t0 ? s.v : ini + (s.v - ini) * EASE[s.e](c01((t - s.t0) / (s.t1 - s.t0))));
function valor(T, k, t) {
  const L = T.segs[k];
  if (!L) return T.base[k];
  if (T.sujo) ordenar(T);
  let cur = null;
  for (const s of L) {
    if (s.t0 > t) break;
    cur = { s, ini: cur ? noSeg(cur.s, cur.ini, s.t0) : T.base[k] };
  }
  return cur ? noSeg(cur.s, cur.ini, t) : T.base[k];
}
// Troca de expressão: tempo (s) que o rosto leva de uma expressão à outra. Vale para a página toda;
// V.TROCA_ROSTO.dur = 0 no começo do palco volta à troca seca. Mínimo solavanco, sem passar do alvo.
export const TROCA_ROSTO = { dur: 0.2 };
// rosto no instante t, só a partir das chaves de expr (nada fica guardado entre quadros). Troca no meio de outra parte do rosto que se
// vê naquele instante. Entra seca a expressão posta em t = 0, no começo da janela do rig ou com o personagem ainda invisível.
function rosto(R, t) {
  const T = R.trilha, dur = TROCA_ROSTO.dur, L = T.segs.expr;
  if (!(dur > 0) || !L) return null;
  if (T.sujo) ordenar(T);
  const parado = (expr) => ({ expr, de: null, t0: -Infinity, ini: null });
  const em = (c, t) => {
    const alvo = rostoDe(R, c.expr), u = c01((t - c.t0) / dur), k = EASE.mj(u), nova = (EXPR[c.expr] || EXPR.neutra).boca;
    return u >= 1 ? { expr: c.expr, boca: nova, v: alvo } : { expr: c.expr, boca: u < 0.5 ? c.de : nova, v: alvo.map((b, i) => c.ini[i] + (b - c.ini[i]) * k) };
  };
  let c = parado(T.base.expr);
  for (const s of L) {
    if (s.t0 > t) break;
    if (s.v === c.expr) continue;
    if (s.t0 <= Math.max(0, R.janela?.[0] ?? 0) || !valor(T, "visivel", s.t0 - 1e-4)) { c = parado(s.v); continue; }
    const a = em(c, s.t0);
    c = { expr: s.v, de: a.boca, t0: s.t0, ini: a.v };
  }
  return em(c, t);
}
function aplicar(R, t) {
  const T = R.trilha;
  for (const k in T.base) if (!T.segs[k]) R.S[k] = T.base[k]; // sem isso a camada (andar, correr) soma em cima do quadro anterior e o corpo tomba
  for (const k in T.segs) R.S[k] = valor(T, k, t);
  R.S.rosto = rosto(R, t);
  for (const c of T.camadas) if (t >= c.t0 && t <= c.t1) Object.assign(R.S, c.fn(t, R.S));
}
// estado completo do personagem no instante t (para a cinemática: onde estará a mão, de onde parte a bola)
export function estadoEm(R, t) {
  const T = trilha(R), S = { ...T.base };
  for (const k in T.segs) S[k] = valor(T, k, t);
  for (const c of T.camadas) if (t >= c.t0 && t <= c.t1) Object.assign(S, c.fn(t, S));
  return S;
}
// chave direta: vai ao valor em dur (0 = troca seca), sem atraso
export function chave(R, t, vals, dur = 0, e = "mj") {
  const T = trilha(R);
  for (const [k, v] of Object.entries(vals)) (T.segs[k] ||= []).push({ t0: t, t1: t + dur, v, e: typeof v === "number" ? e : "none" });
  T.sujo = true;
  return t + dur;
}
// gesto com sobreposição: cada elo começa `atraso` quadros depois do anterior; solto = cotovelo e mão passam do alvo e voltam
export function gesto(R, t, dur, vals, { e = "mj", atraso = 1, solto = false } = {}) {
  let fim = t + dur;
  for (const [k, v] of Object.entries(vals)) {
    const d = NIVEL(k) * Q * atraso, t0 = t + d;
    if (solto && typeof v === "number" && DISTAL.test(k)) {
      // cotovelo que estica não passa do alvo: a articulação trava na extensão (sem hiperextensão, estrutura corporal regra 2)
      const v0 = valor(trilha(R), k, t0), mais = /^cotovelo/.test(k) && Math.abs(v) < Math.abs(v0) ? 0 : (v - v0) * 0.08;
      chave(R, t0, { [k]: v + mais }, dur, e);
      chave(R, t0 + dur, { [k]: v }, 0.16, "mj");
      fim = Math.max(fim, t0 + dur + 0.16);
    } else { chave(R, t0, { [k]: v }, dur, e); fim = Math.max(fim, t0 + dur); }
  }
  return fim;
}
// camada procedural (andar, acenar, voo): fn(t, S) devolve os valores que valem entre t0 e t1, por cima das chaves
const camada = (R, t0, t1, fn) => { trilha(R).camadas.push({ t0, t1, fn }); return t1; };
// compatível com a fase 1: pose(tl, R, t, dur, vals, ease)
export const pose = (tl, R, t, dur, vals, ease) => { gesto(R, t, dur, vals, { e: easeDe(ease), atraso: 0 }); return t + dur; };

// ---------- repouso e pequenos gestos ----------
const REPOUSO = Object.fromEntries(["ombroD", "ombroE", "cotoveloD", "cotoveloE", "maoD", "maoE", "formaD", "formaE"].map((k) => [k, POSE0[k]]));
export function descansar(tl, R, t, { dur = 0.45, expr } = {}) {
  return gesto(R, t, dur, { ...REPOUSO, tronco: 0, inclina: 0, cabeca: 0, pulo: 0, qx: 0, agacha: 0, olharX: 0, olharY: 0, vivo: 1, ...(expr ? { expr } : {}) }, { solto: true });
}
export function piscar(tl, R, t) { chave(R, t, { abre: 0.06 }, 0.06, "in"); return chave(R, t + 0.1, { abre: 1 }, 0.08, "out"); }
export function expressao(tl, R, t, expr) { chave(R, t, { expr }); return t; }
// virar: olhar e cabeça primeiro, depois o corpo, que gira em 4 quadros (frente ↔ perfil, nunca espelho seco; checklist 22)
export function virar(tl, R, t, giro, dur = 4 * Q) {
  const S = estadoEm(R, t), s = Math.sign(giro - S.giro);
  chave(R, t, { olharX: s * 3 }, 0.12, "out");
  chave(R, t + dur, { olharX: 0 }, 0.2);
  return gesto(R, t + 2 * Q, dur, { giro });
}

// acenar: o braço sobe com o ombro à frente; o antebraço balança e a mão vem 3 quadros atrás (sobreposição)
export function acenar(tl, R, t, { L = "D", ciclos = 3, dur = 1.6 } = {}) {
  const s = lado(L), sobe = 0.34, f = 2.3, ta = t + sobe, tb = t + dur - 0.4;
  gesto(R, t, sobe, { ["ombro" + L]: s * 118, ["cotovelo" + L]: s * 52, ["mao" + L]: 0, ["forma" + L]: "aberta", tronco: -s * 2, qx: s * -3, cabeca: -s * 5, expr: "feliz", vivo: 0.4 }, { solto: true });
  const amp = (t) => lisa((t - ta) / 0.15) * (1 - lisa((t - tb + 0.15) / 0.15));
  camada(R, ta, tb, (t, S) => {
    const a = amp(t), w = 2 * Math.PI * f * (t - ta);
    return { ["cotovelo" + L]: S["cotovelo" + L] + s * 20 * a * Math.sin(w), ["mao" + L]: S["mao" + L] + s * 16 * a * Math.sin(w - 1.1) };
  });
  return descansar(tl, R, tb, { dur: 0.42 });
}

// apontar: olha primeiro, o braço recua um pouco (antecipação) e vai com o seguimento no cotovelo e na mão
export function apontar(tl, R, t, { L = "E", ang = -82, dur = 1.4, volta = true } = {}) {
  const a = L === "E" ? ang : -ang, k = Math.sign(a);
  chave(R, t, { cabeca: k * -4, olharX: -k * 3, expr: "atenta" }, 0.2, "out");
  gesto(R, t + 0.06, 0.12, { ["ombro" + L]: -k * 6, ["cotovelo" + L]: k * 14 }, { atraso: 0.5 });
  gesto(R, t + 0.18, 0.3, { ["ombro" + L]: a, ["cotovelo" + L]: 0, ["mao" + L]: 0, ["forma" + L]: "aponta", tronco: -k * 2, qx: -k * 3, vivo: 0.5 }, { solto: true });
  return volta ? descansar(tl, R, t + dur - 0.4, { dur: 0.4 }) : t + 0.6;
}

export function bracosAbertos(tl, R, t, { dur = 1.2, volta = true } = {}) {
  gesto(R, t, 0.4, { ombroD: 108, cotoveloD: -14, ombroE: -112, cotoveloE: 12, maoD: 0, maoE: 0, formaD: "aberta", formaE: "aberta", cabeca: -3, expr: "feliz" }, { solto: true });
  return volta ? descansar(tl, R, t + dur - 0.4) : t + 0.4;
}
export function maoLevantada(tl, R, t, { L = "D", dur = 1.2, volta = true, expr = "atenta" } = {}) {
  const s = lado(L);
  gesto(R, t, 0.34, { ["ombro" + L]: s * 80, ["cotovelo" + L]: s * 92, ["forma" + L]: "aberta", tronco: -s * 2, expr }, { solto: true });
  return volta ? descansar(tl, R, t + dur - 0.4) : t + 0.34;
}

// ---------- andar e correr ----------
// curva monótona (Fritsch-Carlson) pelos pontos [t, x]: quadril que acelera no começo e freia no fim, sem passar do ponto
function monotona(P) {
  const n = P.length, d = [], m = new Array(n).fill(0);
  for (let i = 0; i < n - 1; i++) d.push((P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]));
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
  return (t) => {
    if (t <= P[0][0]) return P[0][1];
    if (t >= P[n - 1][0]) return P[n - 1][1];
    let i = 0; while (t > P[i + 1][0]) i++;
    const h = P[i + 1][0] - P[i][0], u = (t - P[i][0]) / h, u2 = u * u, u3 = u2 * u;
    return (2 * u3 - 3 * u2 + 1) * P[i][1] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * P[i + 1][1] + (u3 - u2) * h * m[i + 1];
  };
}
// de, ate: x da página. fim: pés no fim (rig, em relação ao corpo), ex. { E: 26, D: -24 }. segura: "E"/"D" = esse braço não balança.
function locomover(R, t, { de, ate, correndo = false, fim, segura }) {
  const M = R.M, S0 = estadoEm(R, t), esc = S0.escala ?? 1, perna = M.coxa + M.canela;
  if (de == null) de = S0.x;
  const dir = Math.sign(ate - de) || 1;
  const per = correndo ? 0.27 : 0.5; // s por passo (~15 quadros andando)
  const D = Math.abs(ate - de), n = Math.max(1, Math.ceil(D / ((correndo ? 0.6 : 0.72) * perna * esc))), s = D / n; // passada que a perna alcança sem derrubar o quadril (regra quadril, 80% da perna)
  // corrida: lift 0.17 deixa o joelho do balanço até ~140° (limite 150°)
  const lift = (correndo ? 0.17 : 0.13) * perna, giroAlvo = dir; // anda de perfil
  const fimE = fim?.E ?? dir * 4, fimD = fim?.D ?? -dir * 4;
  // pés no mundo (px da página). Começa pelo pé de trás.
  const pe = { E: de + S0.peEx * esc, D: de + S0.peDx * esc };
  const prim = dir * pe.E <= dir * pe.D ? "E" : "D", outro = (L) => (L === "E" ? "D" : "E");
  const vira = Math.abs((S0.giro ?? 0) - giroAlvo) > 0.3 ? 4 * Q : 0; // de frente: primeiro gira para o perfil, depois anda
  const prep = 0.12 + vira, sw = (correndo ? 0.6 : 0.8) * per, passos = [];
  let L = prim;
  for (let k = 1; k <= n + 1; k++) {
    const ult = k === n + 1, alvo = ult || k === n ? ate + (L === "E" ? fimE : fimD) * esc : de + dir * k * s;
    const tk = t + prep + sw + (k - 1) * per;
    passos.push({ L, de: pe[L], ate: alvo, t0: tk - sw, t1: tk });
    pe[L] = alvo; L = outro(L);
  }
  const tFim = passos[passos.length - 1].t1;
  // quadril: no meio dos pés a cada pouso; termina parado em `ate`
  const pts = vira ? [[t, de], [t + vira, de]] : [[t, de]];
  const pp = { E: de + S0.peEx * esc, D: de + S0.peDx * esc };
  passos.forEach((p, i) => { pp[p.L] = p.ate; if (i < passos.length - 1) pts.push([p.t1, (pp.E + pp.D) / 2]); });
  pts.push([tFim + 0.18, ate]);
  const qx = monotona(pts);
  const pePos = (Lp, tt) => {
    let x = Lp === "E" ? de + S0.peEx * esc : de + S0.peDx * esc, y = 0, salto = 0;
    for (const p of passos) {
      if (p.L !== Lp) continue;
      if (tt >= p.t1) { x = p.ate; salto = -6 * (1 - c01((tt - p.t1) / 0.1)); continue; } // pousa de calcanhar e assenta
      const pre = c01((tt - (p.t0 - 0.25 * per)) / (0.25 * per)); // calcanhar sobe antes de sair
      if (tt < p.t0) { salto = Math.max(salto, (correndo ? 32 : 22) * lisa(pre)); break; }
      const u = (tt - p.t0) / (p.t1 - p.t0);
      x = p.de + (p.ate - p.de) * lisa(u); y = lift * Math.sin(Math.PI * Math.pow(u, 0.8)); salto = (correndo ? 32 : 22) + ((correndo ? -2 : -6) - (correndo ? 32 : 22)) * lisa(u);
      break;
    }
    return { x, y, salto };
  };
  const ppm = pxPorM(R, S0), braco = correndo ? 34 : 18, cot0 = correndo ? 70 : 14;
  chave(R, t, { vivo: 0 }, 0.2);
  // vira de um perfil para o outro: a dobra do cotovelo vira junto (senão o braço de repouso fica em hiperextensão na vista nova)
  if (Math.sign(S0.giro ?? 0) * Math.sign(giroAlvo) < 0) for (const Lb of ["E", "D"]) if (segura !== Lb) chave(R, t, { ["cotovelo" + Lb]: -(S0["cotovelo" + Lb] ?? 0) }, 4 * Q);
  camada(R, t, tFim + 0.18, (tt, S) => {
    const x = qx(tt), a = (qx(tt + 0.12) - 2 * x + qx(tt - 0.12)) / 0.0144, v = (qx(tt + 0.05) - qx(tt - 0.05)) / 0.1;
    const fE = pePos("E", tt), fD = pePos("D", tt);
    const wIn = lisa((tt - t) / 0.3), wOut = 1 - lisa((tt - tFim + 0.1) / 0.28), w = Math.min(wIn, wOut);
    const g = S0.giro + (giroAlvo - S0.giro) * lisa((tt - t) / (4 * Q)); // gira em 4 quadros
    const incMax = correndo ? 20 : 8; // tronco na corrida 0,15 a 0,35 rad (F-DESL:189-190); andando quase reto
    const inc = dir * Math.max(-incMax, Math.min(incMax, (correndo ? 6 : 2) * c01(Math.abs(v) / (s / per)) + (Math.atan((dir * a) / ppm / G) * 180) / Math.PI));
    // braços em oposição às pernas, 2 quadros atrás
    const lag = (Lp) => { const f = pePos(Lp, tt - 2 * Q); return c01(0.5 + (dir * (f.x - qx(tt - 2 * Q))) / s) * 2 - 1; };
    const out = {
      x, qx: 0, peEx: (fE.x - x) / esc, peDx: (fD.x - x) / esc, peEy: fE.y, peDy: fD.y, saltoE: fE.salto, saltoD: fD.salto, giro: g,
      tronco: S.tronco + w * inc, cabeca: S.cabeca - 0.7 * w * inc, agacha: S.agacha + (correndo ? 3 : 0) * w,
    };
    for (const [Lb, Lp] of [["E", "D"], ["D", "E"]]) {
      if (segura === Lb) continue;
      const k = lag(Lp);
      out["ombro" + Lb] = S["ombro" + Lb] * (1 - w) + w * frente(dir, braco * k + (correndo ? 6 : 2));
      out["cotovelo" + Lb] = S["cotovelo" + Lb] * (1 - w) + w * frente(dir, cot0 + (correndo ? 20 : 14) * Math.max(0, k));
    }
    return out;
  });
  // depois da camada, as chaves seguram o fim (pés onde pousaram, corpo parado)
  chave(R, tFim + 0.18, { x: ate, qx: 0, peEx: fimE, peDx: fimD, peEy: 0, peDy: 0, saltoE: 0, saltoD: 0, giro: giroAlvo });
  chave(R, tFim + 0.18, { vivo: 1 }, 0.5);
  return tFim + 0.18;
}
export const andar = (tl, R, t, o = {}) => locomover(R, t, o);
export const correr = (tl, R, t, o = {}) => locomover(R, t, { ...o, correndo: true });
export const entrar = andar;

// ---------- pulo e comemorar ----------
// contramovimento ~7 quadros, voo pela altura (g real), pouso macio com o joelho dobrando
// ate = { x, y }: muda de lugar SÓ no voo (x em velocidade constante); fora do voo o pé de apoio não desliza
export function pular(tl, R, t, { altura = 0.16, bracos = true, punho = false, ate } = {}) {
  const S = estadoEm(R, t), k = R.M.altura / ALTURA_M, h = altura * k, v = Math.sqrt(2 * G * k * h), tv = (2 * v) / (G * k), d = perfil(R, t);
  const desce = 7 * Q, sai = t + desce + 3 * Q, pousa = sai + tv;
  const prep = d ? { ombroD: frente(d, -24), ombroE: frente(d, -20), cotoveloD: frente(d, 8), cotoveloE: frente(d, 8) } : { ombroD: 22, ombroE: -22, cotoveloD: -6, cotoveloE: 6 };
  const cima = d ? { ombroD: frente(d, 155), ombroE: frente(d, 148), cotoveloD: frente(d, 14), cotoveloE: frente(d, 10) } : { ombroD: 150, ombroE: -150, cotoveloD: -18, cotoveloE: 18 };
  gesto(R, t, desce, { agacha: 0.2 * (R.M.coxa + R.M.canela), tronco: 0, cabeca: 2, ...(bracos ? prep : {}) }, { e: "mj" });
  chave(R, t + desce, { agacha: 0 }, 3 * Q, "in"); // empurra o chão
  if (ate) chave(R, sai, { ...(ate.x != null ? { x: ate.x } : {}), ...(ate.y != null ? { y: ate.y } : {}) }, tv, "none");
  if (bracos) gesto(R, t + desce, 0.22, { ...cima, cabeca: -3, ...(punho ? { formaD: "punho", formaE: "punho" } : {}) }, { e: "out", solto: true });
  camada(R, sai, pousa, (tt) => { const u = tt - sai; return { pulo: Math.max(0, v * u - 0.5 * G * k * u * u) }; });
  chave(R, pousa, { pulo: 0 });
  chave(R, pousa, { agacha: 0.17 * (R.M.coxa + R.M.canela) }, 6 * Q, "out");
  chave(R, pousa + 6 * Q, { agacha: 0 }, 0.3, "mj");
  return pousa + 6 * Q;
}
export function comemorar(tl, R, t, { altura = 0.16 } = {}) {
  chave(R, t, { expr: "feliz", vivo: 0 });
  const fim = pular(tl, R, t, { altura, punho: true });
  return descansar(tl, R, fim + 0.25, { dur: 0.5, expr: "feliz" });
}

export function pensar(tl, R, t, { dur = 1.8, volta = true } = {}) {
  gesto(R, t, 0.4, { ombroE: -20, cotoveloE: 146, formaE: "punho", cabeca: 6, olharX: -2, olharY: -2, expr: "pensando" }, { solto: true });
  return volta ? descansar(tl, R, t + dur - 0.45, { expr: "neutra" }) : t + 0.4;
}

// reação calma ao erro (sem riso): respira com os ombros, fecha os olhos, joinha, "tentando de novo"
export function reacaoCalma(tl, R, t, { L = "E" } = {}) {
  const s = lado(L), d = perfil(R, t + 1.2);
  gesto(R, t, 0.3, { expr: "neutra", respira: 3, tronco: 0, cabeca: 3 });
  chave(R, t + 0.3, { abre: 0.06 }, 0.25, "mj");
  chave(R, t + 1.0, { abre: 1, respira: 1 }, 0.22, "out");
  gesto(R, t + 1.2, 0.34, { ["ombro" + L]: d ? frente(d, 38) : s * -38, ["cotovelo" + L]: d ? frente(d, 96) : s * 96, ["mao" + L]: 0, ["forma" + L]: "joinha", cabeca: 0, expr: "tentando" }, { solto: true });
  return descansar(tl, R, t + 2.4, { expr: "tentando" });
}
export function joinha(tl, R, t, o = {}) {
  const L = o.L || "E", s = lado(L), d = perfil(R, t);
  gesto(R, t, 0.32, { ["ombro" + L]: d ? frente(d, 38) : s * -38, ["cotovelo" + L]: d ? frente(d, 96) : s * 96, ["mao" + L]: 0, ["forma" + L]: "joinha", cabeca: -s * 3, expr: "tentando" }, { solto: true });
  return o.volta === false ? t + 0.32 : descansar(tl, R, t + (o.dur || 1.2));
}

export function sentarLendo(tl, R, t, { dir = 1, dur = 0.6 } = {}) {
  chave(R, t, { ik: 0, assento: true });
  return gesto(R, t, dur, { giro: dir, coxaE: frente(dir, 86), joelhoE: dir * 86, coxaD: frente(dir, 80), joelhoD: dir * 80, ombroE: frente(dir, 34), cotoveloE: frente(dir, 84), ombroD: frente(dir, 26), cotoveloD: frente(dir, 92), cabeca: dir * 8, olharY: 2, expr: "atenta" });
}

// ---------- conferência de vistas ----------
// Percorre a trilha de 30 em 30 quadros por segundo e devolve os problemas: 3/4 ambíguo por mais de 4 quadros, andar de costas ou de
// frente, e rosto, pés e tronco discordando (cada parte decide a vista sozinha no rig; aqui as três precisam dar o mesmo lado).
export function conferirVistas(R, t0, t1) {
  const erros = [];
  let amb = 0, xAnt = null;
  for (let t = t0; t <= t1 + 1e-6; t += Q) {
    const S = estadoEm(R, t), g = Math.max(-1, Math.min(1, S.giro ?? 0)), a = Math.abs(g), v = vistaDe(R, S);
    const rosto = S.costas ? "costas" : a >= 0.5 ? (g > 0 ? "dir" : "esq") : "frente";
    const pe = S.costas ? "costas" : a >= 0.5 ? (g >= 0 ? "dir" : "esq") : "frente";
    const tronco = S.costas ? "costas" : a >= 0.5 ? (g >= 0 ? "dir" : "esq") : "frente";
    if (rosto !== v || pe !== v || tronco !== v) erros.push(`${t.toFixed(2)} s: rosto ${rosto}, pé ${pe}, tronco ${tronco}`);
    amb = a > 0.15 && a < 0.85 && !S.costas ? amb + 1 : 0;
    if (amb === 5) erros.push(`${t.toFixed(2)} s: vista ambígua (giro ${g.toFixed(2)}) por mais de 4 quadros`);
    if (xAnt != null && S.visivel) {
      const vel = (S.x - xAnt) / Q;
      if (Math.abs(vel) > 40 && (v === "frente" || v === "costas")) erros.push(`${t.toFixed(2)} s: anda com o corpo de ${v}`);
      if (Math.abs(vel) > 40 && (v === "dir" ? vel < 0 : v === "esq" ? vel > 0 : false)) erros.push(`${t.toFixed(2)} s: anda de costas (olha ${v}, vai para ${vel > 0 ? "dir" : "esq"})`);
    }
    xAnt = S.x;
  }
  return [...new Set(erros)];
}

// ---------- estrutura corporal (skill estrutura-corporal-2d) ----------
// Exceção marcada à mão, com motivo (queda, sentar, deitar no chão, crescer de propósito): regras = ["deitado", "escala", ...] ou "tudo".
export function excecao(R, t0, t1, regras, motivo) {
  if (!motivo) throw new Error(`excecao ${R.id}: diga o motivo (queda, sentar...)`);
  (R.excecoes ||= []).push({ t0, t1, regras: [].concat(regras), motivo });
}
const isento = (R, t, regra) => (R.excecoes || []).some((x) => t >= x.t0 - 1e-6 && t <= x.t1 + 1e-6 && (x.regras.includes(regra) || x.regras.includes("tudo")));
const R2G = 180 / Math.PI;
// Limites (graus, px na escala do desenho). Resumo em LEIA-ME.md, seção "Estrutura corporal"; regras na skill estrutura-corporal-2d.
export const LIMITES = {
  troncoParado: 45, troncoAndando: 25, deitado: 60, joelho: 150, cotovelo: 160, hiperCotovelo: 15, ombro: 190, punho: 90, pescoco: 45,
  deslize: 1.5, voo: 0.2, falta: 2, cmMargem: 0.12, quadrilAndando: 0.8,
};
// Confere a pose quadro a quadro entre t0 e t1. Devolve [{ t0, t1, regra, msg }] (trechos seguidos da mesma regra juntos).
// piso = [x0, x1]: os pés têm de ficar no piso enquanto o personagem está na tela.
export function conferirCorpo(R, t0, t1, { piso } = {}) {
  const L_ = LIMITES, achados = [];
  trilha(R);
  const add = (t, regra, msg) => { if (!isento(R, t, regra)) achados.push({ t, regra, msg }); };
  let ant = null, noAr = 0;
  for (let k = 0; ; k++) {
    const t = t0 + k * Q; if (t > t1 + 1e-6) break;
    // determinismo: o mesmo quadro sai igual venha o seek de onde vier (sem isso, camada soma em cima do quadro anterior)
    aplicar(R, t + 0.7); aplicar(R, t); const S = { ...R.S };
    if (k % 3 === 0) {
      aplicar(R, t - Q); aplicar(R, t);
      for (const c of ["x", "tronco", "inclina", "cabeca", "agacha", "giro", "ombroD", "ombroE", "cotoveloD", "cotoveloE", "peEx", "peDx"]) if (typeof S[c] === "number" && Math.abs(S[c] - R.S[c]) > 0.01) { add(t, "determinismo", `${c} depende do quadro anterior`); break; }
    }
    if (!S.visivel) { ant = null; continue; }
    const C = corpoEm(R, S), e = S.escala ?? 1, lean = (S.tronco ?? 0) + (S.inclina ?? 0), vel = ant ? (S.x - ant.x) / Q : 0, anda = Math.abs(vel) > 40;
    // 1 proporção: nada estica nem encolhe
    if (ant && Math.abs(e - ant.e) > 1e-4) add(t, "escala", "a escala muda: o corpo cresce ou encolhe");
    // 3 tronco, de pé, nunca deitado nem de cabeça para baixo
    const ang = Math.atan2(C.pescoco.x - C.quadril.x, C.quadril.y - C.pescoco.y) * R2G;
    if (!C.assento && (Math.abs(ang) > L_.deitado || C.pescoco.y >= C.quadril.y)) add(t, "deitado", `corpo deitado ou de cabeça para baixo (${ang.toFixed(0)}° da vertical)`);
    else if (Math.abs(lean) > (anda ? L_.troncoAndando : L_.troncoParado)) add(t, "tronco", `tronco a ${lean.toFixed(0)}° (máx. ${anda ? L_.troncoAndando : L_.troncoParado}° ${anda ? "andando ou correndo" : "parado"})`);
    // 2 articulações
    const dir = vistaDe(R, S) === "dir" ? 1 : vistaDe(R, S) === "esq" ? -1 : 0;
    for (const L of ["E", "D"]) {
      const co = S["cotovelo" + L] ?? 0;
      if (Math.abs(co) > L_.cotovelo) add(t, "articulacao", `cotovelo ${L} a ${co.toFixed(0)}°`);
      if (dir && -dir * co < -L_.hiperCotovelo) add(t, "articulacao", `cotovelo ${L} em hiperextensão (${(-dir * co).toFixed(0)}°, giro ${(S.giro ?? 0).toFixed(2)})`);
      if (Math.abs(S["ombro" + L] ?? 0) > L_.ombro) add(t, "articulacao", `ombro ${L} a ${(S["ombro" + L]).toFixed(0)}°`);
      if (Math.abs(S["mao" + L] ?? 0) > L_.punho) add(t, "articulacao", `punho ${L} a ${(S["mao" + L]).toFixed(0)}°`);
      if (C.joelho[L] > L_.joelho) add(t, "articulacao", `joelho ${L} dobrado a ${C.joelho[L].toFixed(0)}°`);
    }
    if (Math.abs(S.cabeca ?? 0) > L_.pescoco) add(t, "articulacao", `pescoço a ${S.cabeca.toFixed(0)}°`);
    // 4 pés e chão
    const noChao = {};
    if (!C.assento) {
      for (const L of ["E", "D"]) {
        noChao[L] = C.pes[L].alto <= 1.5;
        if (C.pes[L].falta > L_.falta) add(t, "alcance", `perna ${L} não alcança o pé (faltam ${C.pes[L].falta.toFixed(0)} px): o pé flutua`);
        if (C.pes[L].alto < -0.5) add(t, "afunda", `pé ${L} abaixo do chão`);
        if (ant?.noChao?.[L] && noChao[L] && (S.pulo ?? 0) <= 0.5 && (ant.pulo ?? 0) <= 0.5) {
          const d = Math.abs(C.pes[L].x - ant.pes[L].x); if (d > L_.deslize * e + 0.3) add(t, "desliza", `pé ${L} de apoio desliza ${d.toFixed(1)} px no quadro`);
        }
        if (piso && S.x > -60 && S.x < 1980 && (C.pes[L].x < piso[0] || C.pes[L].x > piso[1])) add(t, "piso", `pé ${L} fora do piso (x ${C.pes[L].x.toFixed(0)})`);
      }
      // andando ou correndo, o quadril fica alto (joelho de apoio até ~70°): passada larga demais derruba o quadril e o corpo parece cair ou engatinhar
      if (anda && (S.pulo ?? 0) <= 0.5 && C.quadrilAlto < L_.quadrilAndando) add(t, "quadril", `quadril a ${(100 * C.quadrilAlto).toFixed(0)}% da perna em movimento (mín. ${100 * L_.quadrilAndando}%): passada larga demais`);
      if (!noChao.E && !noChao.D && (S.pulo ?? 0) <= 0.5) { if (++noAr === Math.round(L_.voo / Q) + 1) add(t, "voo", "os dois pés no ar por mais de 0,2 s sem salto"); } else noAr = 0;
      // 5 centro de massa sobre a base, parado com os dois pés no chão
      if (!anda && noChao.E && noChao.D && (S.pulo ?? 0) <= 0.5) {
        const cm = C.quadril.x + 0.3 * C.altura * Math.sin(lean / R2G), m = L_.cmMargem * C.altura;
        if (cm < Math.min(C.pes.E.x, C.pes.D.x) - m || cm > Math.max(C.pes.E.x, C.pes.D.x) + m) add(t, "equilibrio", "centro de massa fora da base dos pés");
      }
    }
    ant = { e, x: S.x, pulo: S.pulo, pes: C.pes, noChao };
  }
  const out = [];
  for (const a of achados) { const u = out[out.length - 1]; if (u && u.regra === a.regra && a.t - u.t1 < 0.2) { u.t1 = a.t; } else out.push({ t0: a.t, t1: a.t, regra: a.regra, msg: a.msg }); }
  return out;
}
// Objeto sobre rosto (bola, adesivo, chip, mão do marcador): percorre a timeline e mede na página. Só para a conferência (lento).
export function conferirRostos(tl, { t0 = 0, t1 = tl.duration(), passo = 0.2, objetos = "#palco [data-obj], #palco [data-rot], #palco [id$='-pos'], #palco [id^='mao']" } = {}) {
  // o estilo calculado já junta o atributo opacity e o que o GSAP escreve no style
  const vis = (el) => { for (let n = el; n && n.nodeType === 1 && n.id !== "palco"; n = n.parentNode) { const cs = getComputedStyle(n); if (+cs.opacity < 0.05 || cs.display === "none" || cs.visibility === "hidden") return false; } return true; };
  const xAnt = {}, objs = [...document.querySelectorAll(objetos)], achados = [], conta = { objetos: objs.length, quadros: 0, pares: 0 };
  for (let t = t0; t <= t1; t += passo) {
    tl.seek(t, false);
    const caras = rigs().filter((R) => (!R.janela || (t >= R.janela[0] && t <= R.janela[1])) && R.S.visivel).map((R) => ({ R, el: document.getElementById(R.id + "-cabeca") })).filter((c) => c.el && vis(c.el));
    if (!caras.length) continue;
    conta.quadros++;
    const rc = caras.map((c) => { const r = c.el.getBoundingClientRect(), mx = r.width * 0.18, my = r.height * 0.18; return { id: c.R.id, x0: r.left + mx, x1: r.right - mx, y0: r.top + my, y1: r.bottom - my }; }).filter((f) => f.x1 > 0 && f.x0 < innerWidth && f.y1 > 0 && f.y0 < innerHeight); // rosto fora da tela não conta
    for (const o of objs) {
      if (!vis(o)) continue;
      const b = o.getBoundingClientRect(), ab = b.width * b.height; if (ab < 4) continue;
      conta.pares += rc.length;
      for (const f of rc) {
        const w = Math.min(b.right, f.x1) - Math.max(b.left, f.x0), h = Math.min(b.bottom, f.y1) - Math.max(b.top, f.y0);
        if (w > 0 && h > 0 && (w * h) / ((f.x1 - f.x0) * (f.y1 - f.y0)) > 0.25) /* cobre mais de 1/4 do rosto */ achados.push({ t, regra: "rosto", msg: `${o.id} cobre o rosto de ${f.id}` });
      }
    }
    // piso: pé de apoio de quem está de pé fica sobre um piso desenhado e visível (rect com a cor do piso ou [data-piso] num degrau ou plataforma; topo na altura da sola)
    // shortcut: usa a caixa do rect sem o clip-path (piso de painel recortado conta inteiro), trocar por elementsFromPoint se aparecer falso negativo
    const pisos = [...document.querySelectorAll(`#palco rect[fill="${COR.piso}"], #palco [data-piso]`)].filter(vis).map((r) => r.getBoundingClientRect());
    const ctm = document.getElementById("palco").getScreenCTM();
    for (const { R } of caras) {
      const C = corpoEm(R, R.S); if (C.assento || (R.S.pulo ?? 0) > 0.5) continue;
      for (const L of ["E", "D"]) {
        if (C.pes[L].alto > 1.5) continue;
        const p = new DOMPoint(C.pes[L].x, C.pes[L].y).matrixTransform(ctm); if (p.x < 0 || p.x > innerWidth) continue;
        if (!pisos.some((r) => p.x >= r.left - 4 && p.x <= r.right + 4 && Math.abs(r.top - p.y) <= 14)) achados.push({ t, regra: "piso", msg: `pé ${L} de ${R.id} sem piso desenhado embaixo` });
      }
    }
    // borda: personagem não fica encostado na borda da tela nem na de uma caixa [data-caixa] (passar pela borda ao entrar ou sair pode)
    const caixas = [...document.querySelectorAll("#palco [data-caixa]")].filter(vis).map((c) => ({ id: c.id, r: c.getBoundingClientRect() }));
    for (const { R } of caras) {
      const el = document.getElementById(R.id); if (!el) continue;
      const b = el.getBoundingClientRect(), m = BORDA_FOLGA, x = R.S.x ?? 0, parado = Math.abs(x - (xAnt[R.id] ?? -1e9)) < 2;
      xAnt[R.id] = x; if (!parado) continue; // quem está entrando ou saindo passa pela borda
      if (b.right > 0 && b.left < innerWidth && (b.left < m || b.right > innerWidth - m)) achados.push({ t, regra: "borda", msg: `${R.id} encostado na borda da tela` });
      for (const { id, r } of caixas) {
        const toca = b.left < r.right && b.right > r.left && b.top < r.bottom && b.bottom > r.top;
        const dentro = b.left >= r.left + m && b.right <= r.right - m && b.top >= r.top + m;
        if (toca && !dentro) achados.push({ t, regra: "borda", msg: `${R.id} encostado na borda da caixa ${id}`, info: `(personagem x ${b.left.toFixed(0)}–${b.right.toFixed(0)}, topo ${b.top.toFixed(0)}; caixa x ${r.left.toFixed(0)}–${r.right.toFixed(0)}, topo ${r.top.toFixed(0)})` }); // info fora da msg: a msg junta os quadros seguidos
      }
    }
  }
  conferirRostos.conta = conta; // quantos quadros e pares objeto-rosto foram medidos (zero = a conferência não viu nada)
  const out = [];
  for (const a of achados) { const u = out.find((x) => x.msg === a.msg && a.t - x.t1 <= passo + 1e-6); if (u) u.t1 = a.t; else out.push({ t0: a.t, t1: a.t, regra: a.regra, msg: a.msg, info: a.info }); }
  return out.filter((x) => x.regra !== "borda" || x.t1 - x.t0 >= BORDA_TEMPO - 1e-6).map(({ info, ...x }) => (info ? { ...x, msg: `${x.msg} ${info}` } : x)); // borda: só o que fica parado ali
}
const BORDA_FOLGA = 12, BORDA_TEMPO = 0.6; // px de folga até a borda; s parado na borda que já conta

// ---------- arremesso ----------
// Bola presa na mão L até `solta`; cai livre até `contato` (se houver); daí voa em parábola com g real até (x2, y2), passando
// o obstáculo com folga, quica (restituição 0,5) e rola até parar. bolaId = <g> que posiciona; giraId = parte que gira.
// obstaculo = { x, topo } em px da página. Devolve o instante do primeiro pouso.
// para: x onde a bola fica parada depois de quicar e rolar.
export function bolaComMao(R, L, { bolaId, giraId, solta, contato = solta, x2, y2, obstaculo, folga = 60, raio = 20, quiques = 2, para } = {}) {
  const el = document.getElementById(bolaId), gira = giraId && document.getElementById(giraId);
  const S = estadoEm(R, solta), ppm = pxPorM(R, S), g = G * ppm, mao = pontoMao(R, L, S);
  const xs = mao.x, ys = mao.y - raio, dq = contato - solta, xc = xs, yc = ys + 0.5 * g * dq * dq;
  // menor tempo de voo que passa o obstáculo com folga (o voo mais baixo e rápido que funciona)
  let T = 0.5, vx, vy;
  for (; T < 3; T += 0.01) {
    vx = (x2 - xc) / T; vy = (y2 - yc - 0.5 * g * T * T) / T;
    if (!obstaculo) break;
    const tn = (obstaculo.x - xc) / vx;
    if (tn <= 0 || tn >= T || yc + vy * tn + 0.5 * g * tn * tn <= obstaculo.topo - raio - folga) break;
  }
  // quiques: lista de arcos [t0, x0, vx, vy]; depois rola com atrito
  const arcos = [[contato, xc, yc, vx, vy, T]];
  let tq = contato + T, xq = x2, vxq = vx, vyq = vy + g * T;
  for (let k = 0; k < quiques; k++) { vyq = -0.5 * vyq; vxq *= 0.75; const d = (-2 * vyq) / g; arcos.push([tq, xq, y2, vxq, vyq, d]); xq += vxq * d; tq += d; vyq = -vyq; }
  let rola = { t0: tq, x0: xq, v: vxq * 0.8, a: 1.6 * ppm };
  if (para != null) { // 60% do caminho nos quiques, 40% rolando, e para exatamente em `para`
    const D = para - x2, dq = arcos.slice(1).reduce((s, c) => s + c[5], 0);
    let xa = x2; const vq = dq > 0 ? (0.6 * D) / dq : 0;
    arcos.slice(1).forEach((c) => { c[1] = xa; c[3] = vq; xa += vq * c[5]; });
    const resto = para - xa, v = dq > 0 ? vq * 0.8 : Math.sign(resto) * 2 * ppm;
    rola = { t0: tq, x0: xa, v: Math.abs(resto) < 1 ? 0 : v, a: Math.abs(resto) < 1 ? 1 : (v * v) / (2 * Math.abs(resto)) };
  }
  const giroVoo = -Math.sign(vx) * 420; // graus/s, efeito para trás leve
  aCadaQuadro((t) => {
    let x, y, a = 0;
    if (t < solta) { const p = pontoMao(R, L); x = p.x; y = p.y - raio; }
    else if (t < contato) { const u = t - solta; x = xs; y = ys + 0.5 * g * u * u; }
    else {
      const arco = [...arcos].reverse().find((c) => t >= c[0]);
      if (t < rola.t0 || !arco) { const u = Math.min(t - arco[0], arco[5]); x = arco[1] + arco[3] * u; y = arco[2] + arco[4] * u + 0.5 * g * u * u; a = giroVoo * (t - contato); }
      else { const u = Math.min(t - rola.t0, Math.abs(rola.v) / rola.a), d = Math.abs(rola.v) * u - 0.5 * rola.a * u * u; x = rola.x0 + Math.sign(rola.v) * d; y = y2; a = giroVoo * (rola.t0 - contato) + (Math.sign(rola.v) * d / raio) * 57.3; }
    }
    el.setAttribute("transform", `translate(${x.toFixed(1)} ${y.toFixed(1)})`);
    if (gira) gira.setAttribute("transform", `rotate(${a.toFixed(1)})`);
  });
  return contato + T;
}

export const ANIMACOES = { conferirVistas, descansar, piscar, expressao, virar, acenar, apontar, bracosAbertos, maoLevantada, andar, correr, pular, comemorar, pensar, reacaoCalma, joinha, sentarLendo, entrar, bolaComMao };
