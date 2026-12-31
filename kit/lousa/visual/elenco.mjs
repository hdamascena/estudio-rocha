// Elenco 2D das lousas: pessoas desenhadas (nunca retrato de alguém).
// Acabamento único: contorno escuro fino por fora e sombra em 2 tons (desenho.mjs). Paleta só de cores.mjs.
// personagem(cfg) devolve o SVG com as partes nomeadas que o rig move (rig.mjs):
//   raiz, corpo, coxaE/D > joelhoE/D > peE/D, tronco > (atras, peito, cabeca > (orelhaE/D, rosto > olhoE/D, sobE/D, boca-*), frente > ombroE/D > cotoveloE/D > maoE/D > itemE/D)
//   E/D = esquerda/direita DO PERSONAGEM (de frente, o lado D fica à esquerda da tela).
import { COR } from "./cores.mjs";
import { bloco, traco, dentro, escuro, E, C, P, R, membro, zerar, semente, TINTA } from "./desenho.mjs";
import * as OBJ from "./objetos.mjs";

// ---------- esqueleto (pose de descanso; pés em y = 0, centro em x = 0) ----------
// altura 352: cabeça ~1/6,3 da altura, ombro a 0,79 H, quadril a 0,52 H, joelho a 0,29 H, punho a 0,48 H e ponta dos dedos no meio da coxa.
// olhoX/olhoY/sobY estão nas coordenadas do desenho da cabeça (CAB_H).
export const GEOM = { hipX: 15, hipY: -184, coxa: 82, canela: 84, ombroX: 31, ombroY: -278, braco: 60, antebraco: 50, pescocoY: -290, coxaW: 30, canelaW: 21, bracoW: 17, antebracoW: 14, mao: 11, olhoX: 12, olhoY: -305, sobY: -318, giroRosto: 8, giroPeito: 6, altura: 352, tornozelo: 18 };
// a cabeça e o tronco são desenhados numa grade própria (queixo em -270, tronco de -266 a -144) e encaixados por estes transforms
const CAB_H = "translate(0 -296) scale(0.757) translate(0 270)", TRONCO_H = "translate(0 -22) scale(0.93 1)";

export const EXPRESSOES = ["neutra", "atenta", "feliz", "pensando", "surpresa", "tentando", "serio", "fala"];
// O que cada expressão faz no rig: boca, sobrancelha (sobe em px, inclina em graus: + = ponta de dentro desce), escala do olho, olhar
export const EXPR = {
  neutra: { boca: "neutra", sob: [0, 0], olho: 1 },
  atenta: { boca: "atenta", sob: [-4, -4], olho: 1.14 },
  feliz: { boca: "feliz", sob: [-2, -3], olho: 1, apertado: true },
  pensando: { boca: "pensa", sob: [-5, -8], sobAssim: true, olho: 1, olhar: [3.5, -3.5] },
  surpresa: { boca: "surpresa", sob: [-7, -6], olho: 1.22 },
  tentando: { boca: "tenta", sob: [1, 9], olho: 1 },
  serio: { boca: "serio", sob: [2, 16], olho: 0.95 }, // só decisão formal; nunca reação a erro
  fala: { boca: "fala", sob: [-3, -2], olho: 1.05 }, // explicando
};

const BRANCO_ROUPA = "#f4f7ff";
const g = (id, conteudo, extra = "") => `<g id="${id}"${extra ? " " + extra : ""}>${conteudo}</g>`;
const objeto = (nome, o) => (OBJ[nome] ? OBJ[nome](o) : "");

// ---------- roupa de cima: torso, mangas e detalhes do peito ----------
// tipos: camiseta (padrão), polo, camisa, moletom, casaco, terno, colete, jaleco
function roupa(cfg, pid, torsoForma) {
  const r = cfg.roupa || { tipo: "camiseta" }, peleMao = cfg._pele.base, top = -266;
  let cor = r.cor, manga = r.cor, mangaInf = r.cor, punho = null, peito = "", atras = "", sobre = "";
  switch (r.tipo) {
    case "terno": {
      cor = manga = mangaInf = r.cor || COR.roupa; punho = COR.branco;
      const vB = -214, vW = 15;
      peito += bloco(pid, P(`M${-vW},${top + 4} L0,${vB} L${vW},${top + 4} Z`), COR.branco, { linha: 2.4 });
      peito += bloco(pid, P(`M-5,${top + 7} L5,${top + 7} L7,${vB - 2} L0,${vB + 8} L-7,${vB - 2} Z`), COR.roupaSombra, { linha: 2.2 }) + bloco(pid, P(`M-6,${top + 3} L6,${top + 3} L4,${top + 10} L-4,${top + 10}Z`), COR.roupaSombra, { linha: 2.2 });
      peito += traco(`M${-vW - 4},${top + 2} L-6,${vB + 4} M${vW + 4},${top + 2} L6,${vB + 4}`, TINTA, 2.6);
      peito += [0, 1].map((k) => `<circle cx="0" cy="${-200 + k * 22}" r="2.6" fill="${TINTA}"/>`).join("");
      break;
    }
    case "polo": {
      cor = manga = r.cor || COR.destaque; mangaInf = null;
      peito += bloco(pid, P("M-16,-266 L-2,-254 L-7,-246 L-19,-259Z M16,-266 L2,-254 L7,-246 L19,-259Z"), COR.claro, { linha: 2.2 });
      peito += traco("M0,-254 L0,-232", TINTA, 2.2) + `<circle cx="0" cy="-242" r="2.2" fill="${TINTA}"/>`;
      break;
    }
    case "camisa": {
      cor = manga = mangaInf = r.cor || COR.claro;
      peito += bloco(pid, P("M-16,-266 L-1,-252 L-8,-245 L-20,-258Z M16,-266 L1,-252 L8,-245 L20,-258Z"), r.gola || COR.branco, { linha: 2.2 });
      peito += traco("M0,-252 L0,-150", TINTA, 2) + [0, 1, 2].map((k) => `<circle cx="0" cy="${-236 + k * 26}" r="2" fill="${TINTA}"/>`).join("");
      break;
    }
    case "colete": {
      cor = r.camisa || COR.claro; manga = cor; mangaInf = null;
      const lados = ["M-44,-246 C-42,-258 -32,-264 -20,-266 L-8,-232 L-8,-146 L-35,-146 L-40,-200Z", "M44,-246 C42,-258 32,-264 20,-266 L8,-232 L8,-146 L35,-146 L40,-200Z"];
      peito += dentro(pid, torsoForma, lados.map((d) => bloco(pid, P(d), r.cor || COR.laranjaClaro, { linha: 2.6 })).join("") + traco("M-40,-196 L-9,-196 M40,-196 L9,-196", COR.branco, 4));
      break;
    }
    case "moletom": {
      cor = manga = mangaInf = r.cor || COR.roupaLuz; punho = escuro(cor, 0.15);
      peito += bloco(pid, P("M-22,-264 C-12,-252 12,-252 22,-264 C18,-246 -18,-246 -22,-264Z"), escuro(cor, 0.12), { linha: 2.2 });
      peito += traco("M-6,-250 L-7,-230 M6,-250 L7,-230", COR.claro, 2.4);
      peito += bloco(pid, P("M-22,-190 L22,-190 L19,-168 L-19,-168Z"), escuro(cor, 0.1), { linha: 2.2, semSombra: true });
      break;
    }
    case "jaleco": {
      cor = manga = mangaInf = BRANCO_ROUPA;
      const vB = -214;
      peito += bloco(pid, P(`M-14,-264 L0,${vB} L14,-264Z`), r.camisa || COR.destaque, { linha: 2.4 });
      peito += traco(`M-17,-266 L-3,${vB + 6} L-3,-146 M17,-266 L3,${vB + 6}`, TINTA, 2.4);
      peito += bloco(pid, R(12, -212, 16, 12, 2), BRANCO_ROUPA, { linha: 2, semSombra: true }) + traco("M17,-218 L17,-208", COR.destaque, 3);
      atras += bloco(pid, P("M-33,-164 L33,-164 L37,-112 L-37,-112Z"), BRANCO_ROUPA); // barra do jaleco abaixo do quadril
      break;
    }
    case "casaco": {
      cor = manga = mangaInf = r.cor || COR.destaqueClaro; punho = escuro(cor, 0.12);
      peito += traco("M0,-262 L0,-146", TINTA, 2.4) + traco("M-3,-262 L-3,-146", COR.claro, 1.6);
      peito += bloco(pid, P("M-26,-264 C-12,-272 12,-272 26,-264 L22,-256 C10,-262 -10,-262 -22,-256Z"), escuro(cor, 0.1), { linha: 2.2 });
      break;
    }
    default: { // camiseta
      cor = manga = r.cor || COR.destaque; mangaInf = null;
      peito += traco("M-12,-265 C-6,-258 6,-258 12,-265", escuro(cor, 0.3), 3);
    }
  }
  // por cima da roupa: faixa da mochila, apito, crachá
  const a = cfg.acess || {};
  if (a.mochila) {
    atras += `<g transform="translate(34 -210) rotate(8)">${objeto("mochila", { tam: 90 })}</g>`;
    sobre += traco("M-28,-262 L-30,-190 M28,-262 L30,-190", COR.roupa, 7);
  }
  if (a.apito) sobre += traco("M-13,-265 L-1,-236 M13,-265 L1,-236", COR.branco, 2) + `<g transform="translate(5 -230) rotate(-20)">${objeto("apito", { tam: 18 })}</g>`;
  if (a.cracha) sobre += `<g transform="translate(3 -226)">${objeto("cracha", { tam: 44 })}</g>`;
  return { cor, manga, mangaInf: mangaInf || peleMao, mangaCurta: !mangaInf, punho, peito, atras, sobre, peleMao };
}

// ---------- cabeça de frente ----------
function cabecaHumano(cfg, pid, M) {
  const p = cfg._pele, a = cfg.acess || {}, h = cfg.cabelo || { estilo: "curto", cor: "#2a1c16" };
  const hc = h.cor, hs = escuro(hc, 0.3);
  const ROSTOS = {
    oval: "M0,-344 C21,-344 33,-329 32,-307 C31,-288 22,-272 0,-269 C-22,-272 -31,-288 -32,-307 C-33,-329 -21,-344 0,-344Z",
    redondo: "M0,-343 C24,-343 36,-326 35,-306 C34,-286 24,-271 0,-270 C-24,-271 -34,-286 -35,-306 C-36,-326 -24,-343 0,-343Z",
    alongado: "M0,-348 C19,-348 30,-332 29,-308 C28,-287 19,-269 0,-267 C-19,-269 -28,-287 -29,-308 C-30,-332 -19,-348 0,-348Z",
    angular: "M0,-344 C22,-344 33,-329 33,-309 L30,-288 C24,-277 12,-270 0,-269 C-12,-270 -24,-277 -30,-288 L-33,-309 C-33,-329 -22,-344 0,-344Z",
  };
  const cab = ROSTOS[cfg.rostoForma] || ROSTOS.oval;
  let fundo = "", rosto = "", frente = "";
  const arco = (cx, cy, rr, a0, a1, n, r) => Array.from({ length: n }, (_, k) => { const t = (a0 + (a1 - a0) * k / (n - 1)) * Math.PI / 180; return C(+(cx + rr * Math.cos(t)).toFixed(1), +(cy + rr * Math.sin(t)).toFixed(1), r); });
  switch (h.estilo) {
    case "ondulado":
      fundo += bloco(pid, P("M-38,-314 C-46,-352 46,-352 38,-314 C46,-292 48,-274 38,-258 C26,-250 -26,-250 -38,-258 C-48,-274 -46,-292 -38,-314Z"), hc, { sombra: hs });
      frente += bloco(pid, P("M-35,-304 C-38,-338 -16,-352 2,-350 C22,-350 38,-338 35,-304 C26,-322 14,-330 2,-330 C-10,-326 -24,-318 -35,-304Z"), hc, { sombra: hs });
      break;
    case "topeteCurto":
      frente += bloco(pid, P("M-33,-308 C-36,-338 -20,-356 4,-356 C24,-356 38,-340 34,-308 C26,-324 14,-332 -2,-332 C-16,-330 -26,-322 -33,-308Z"), hc, { sombra: hs });
      break;
    case "longo": fundo += bloco(pid, P("M-36,-312 C-42,-352 42,-352 36,-312 L42,-252 C30,-242 -30,-242 -42,-252Z"), hc, { sombra: hs }); frente += bloco(pid, P("M-34,-306 C-36,-338 -16,-352 2,-350 C22,-350 36,-338 34,-306 C28,-322 18,-330 6,-332 C-6,-326 -22,-320 -34,-306Z"), hc, { sombra: hs }); break;
    case "rabo": fundo += bloco(pid, P("M14,-338 C42,-346 58,-318 50,-284 C47,-264 40,-248 33,-242 C34,-268 32,-296 14,-338Z"), hc, { sombra: hs }) + bloco(pid, R(24, -334, 12, 9, 3, 0), COR.destaque, { linha: 2 }); frente += bloco(pid, P("M-33,-306 C-36,-338 -16,-350 2,-350 C22,-350 36,-336 33,-306 C26,-324 10,-334 -4,-334 C-16,-330 -28,-320 -33,-306Z"), hc, { sombra: hs }); break;
    case "coque": fundo += bloco(pid, C(0, -352, 15), hc, { sombra: hs }); frente += bloco(pid, P("M-33,-306 C-36,-338 -16,-350 2,-350 C22,-350 36,-336 33,-306 C26,-324 10,-334 -4,-334 C-16,-330 -28,-320 -33,-306Z"), hc, { sombra: hs }) + traco("M-10,-346 Q0,-352 10,-346", COR.destaque, 3.5); break;
    case "trancas": fundo += [-1, 1].map((s) => bloco(pid, Array.from({ length: 6 }, (_, k) => E(s * (32 + k * 1.2), -300 + k * 11, 7, 7.5)), hc, { sombra: hs })).join(""); frente += bloco(pid, P("M-34,-306 C-36,-338 -16,-350 0,-350 C16,-350 36,-338 34,-306 C30,-322 14,-334 0,-336 C-14,-334 -30,-322 -34,-306Z"), hc, { sombra: hs }) + traco("M0,-350 L0,-334", hs, 2); break;
    case "cacheado": fundo += bloco(pid, [...arco(0, -316, 35, 175, 365, 10, 13), C(0, -332, 24)], hc, { sombra: hs }); frente += bloco(pid, arco(0, -314, 30, 195, 345, 7, 9), hc, { sombra: hs }); break;
    case "blackpower": fundo += bloco(pid, [...arco(0, -318, 40, 160, 380, 12, 16), C(0, -322, 34)], hc, { sombra: hs }); frente += bloco(pid, arco(0, -312, 31, 200, 340, 7, 9), hc, { sombra: hs }); break;
    case "raspado": frente += bloco(pid, P("M-32,-310 C-33,-336 -16,-346 0,-346 C16,-346 33,-336 32,-310 C24,-326 12,-332 0,-332 C-12,-332 -24,-326 -32,-310Z"), hc, { sombra: hs }); break;
    case "franja": frente += bloco(pid, P("M-34,-300 C-38,-340 -16,-352 0,-352 C18,-352 38,-340 34,-300 L28,-318 L-28,-318 Z"), hc, { sombra: hs }); break;
    default: frente += bloco(pid, P("M-33,-306 C-36,-336 -18,-350 0,-350 C20,-350 36,-338 33,-306 C28,-318 18,-326 4,-324 C-8,-330 -22,-322 -33,-306Z"), hc, { sombra: hs });
  }
  const orelhas = [["D", -31], ["E", 31]].map(([lado, x]) => g(`${pid}-orelha${lado}`, bloco(pid, E(x, -304, 6.5, 9.5), p.base, { sombra: p.sombra, d: [-2, -2] }), `data-x="${x}"`)).join("");
  const rostoBase = bloco(pid, P(cab), p.base, { sombra: p.sombra, d: [-6, -5] });
  for (const [lado, s] of [["D", -1], ["E", 1]]) {
    rosto += `<g id="${pid}-olho${lado}" transform="translate(${s * M.olhoX} ${M.olhoY})"><g id="${pid}-olho${lado}-p"><ellipse rx="5.2" ry="5.4" fill="#fff" stroke="${TINTA}" stroke-width="1.4"/><ellipse rx="3.4" ry="4.1" fill="${TINTA}"/><circle cx="1.2" cy="-1.4" r="1.25" fill="#fff"/><path d="M-5.5,-2.4 Q0,-6.2 5.5,-2.4" fill="none" stroke="${TINTA}" stroke-width="2" stroke-linecap="round"/></g></g>`;
    rosto += `<g id="${pid}-sob${lado}" transform="translate(${s * 13} ${M.sobY})">${traco("M-6.5,1.2 Q0,-2 6.5,1", escuro(hc, 0.15), 3.1)}</g>`;
  }
  rosto += traco("M1,-300 Q4.5,-294 0,-291.5", escuro(p.base, 0.45), 2.2);
  const ap = a.aparelho ? traco("M-6,-284 L6,-284", "#9aa1ab", 1.6) : "";
  const bocas = {
    neutra: traco("M-6.5,-283 Q0,-281.5 6.5,-283", TINTA, 2.6),
    atenta: traco("M-4.5,-283 Q0,-281.5 4.5,-283", TINTA, 2.6),
    feliz: bloco(pid, P("M-9.5,-286 Q0,-285 9.5,-286 Q7,-277 0,-276 Q-7,-277 -9.5,-286Z"), "#6e2633", { linha: 2, semSombra: true }) + `<path d="M-8,-286 Q0,-284.5 8,-286 L7,-283 Q0,-282 -7,-283Z" fill="#fff"/>` + ap,
    pensa: traco("M-3,-283 Q3,-283 8,-286", TINTA, 2.6), surpresa: bloco(pid, E(0, -281, 4, 4.8), "#6e2633", { linha: 2, semSombra: true }),
    tenta: traco("M-7,-285 Q0,-280 7,-285", TINTA, 2.6) + ap, serio: traco("M-6,-282 L6,-282", TINTA, 2.6),
    fala: bloco(pid, P("M-7.5,-285 Q0,-284 7.5,-285 Q5,-276 0,-276 Q-5,-276 -7.5,-285Z"), "#6e2633", { linha: 2, semSombra: true }) + ap,
  };
  rosto += Object.entries(bocas).map(([k, v]) => `<g id="${pid}-boca-${k}" opacity="0">${v}</g>`).join("");
  if (a.oculos) rosto += [-1, 1].map((s) => `<circle cx="${s * 12}" cy="-305" r="8.5" fill="none" stroke="${TINTA}" stroke-width="2.2"/>`).join("") + traco("M-3.5,-306 Q0,-308 3.5,-306", TINTA, 2);
  // tudo da cabeça é encaixado no corpo por CAB_H
  const enc = (s) => `<g transform="${CAB_H}">${s}</g>`;
  return { fundo: enc(fundo + orelhas), cab: enc(rostoBase), rosto: enc(rosto), topo: enc(frente) };
}

// ---------- cabeça e tronco de PERFIL (olhando para +x; o rig espelha para -x) e de COSTAS ----------
// Só vistas claras. Perfil = nariz, um olho, orelha atrás, tronco com o peito à frente; costas = sem rosto. Mesma grade da frente (CAB_H, TRONCO_H).
function vistasHumano(cfg, pid, M, RP, calcaCor) {
  const p = cfg._pele, a = cfg.acess || {}, h = cfg.cabelo || { estilo: "curto", cor: "#2a1c16" }, hc = h.cor, hs = escuro(hc, 0.3);
  const enc = (s, tf) => `<g transform="${tf}">${s}</g>`;
  // cabeça de perfil: crânio atrás, testa, nariz, boca e queixo à frente
  const cabP = "M-6,-271 C-24,-274 -36,-292 -35,-312 C-34,-334 -18,-346 2,-345 C22,-344 33,-331 33,-314 C34,-309 35,-305 39,-300 C41,-297 39,-295 35,-294 C34,-291 34,-289 33,-287 C33,-281 30,-275 22,-272 C12,-269 2,-269 -6,-271Z";
  const capP = "M30,-322 C26,-342 4,-352 -16,-346 C-34,-340 -40,-318 -37,-298 C-35,-288 -31,-280 -25,-276 C-24,-290 -18,-298 -10,-300 C-8,-314 6,-322 30,-322Z";
  let atrasP = "", sobreP = "";
  switch (h.estilo) {
    case "ondulado": atrasP += bloco(pid, P("M-26,-336 C-46,-322 -50,-292 -42,-262 C-28,-254 -14,-256 -8,-264 C-14,-282 -14,-304 -8,-330Z"), hc, { sombra: hs }); break;
    case "topeteCurto": sobreP += bloco(pid, P("M28,-324 C32,-344 12,-356 -12,-350 C-28,-346 -36,-330 -34,-312 C-20,-322 4,-326 28,-324Z"), hc, { sombra: hs }); break;
    case "coque": sobreP += bloco(pid, C(-22, -346, 13), hc, { sombra: hs }) + traco("M-14,-340 Q-10,-348 -14,-356", COR.destaque, 3.5); break;
    case "rabo": atrasP += bloco(pid, P("M-26,-336 C-48,-334 -56,-306 -50,-280 C-48,-268 -42,-258 -36,-254 C-40,-276 -36,-306 -20,-330Z"), hc, { sombra: hs }); sobreP += bloco(pid, R(-32, -338, 11, 9, 3), COR.destaque, { linha: 2 }); break;
    case "longo": atrasP += bloco(pid, P("M-30,-334 C-46,-320 -48,-290 -44,-254 C-30,-246 -16,-248 -8,-256 C-14,-276 -16,-300 -10,-330Z"), hc, { sombra: hs }); break;
    case "trancas": atrasP += bloco(pid, Array.from({ length: 6 }, (_, k) => E(-30 - k * 1.5, -300 + k * 11, 7, 7.5)), hc, { sombra: hs }); break;
    case "cacheado": case "blackpower": sobreP += bloco(pid, [C(-8, -334, 18), C(-24, -326, 16), C(-30, -306, 14), C(10, -340, 14), C(-26, -290, 10)], hc, { sombra: hs }); break;
    case "franja": sobreP += bloco(pid, P("M30,-322 C34,-314 36,-310 32,-306 C26,-314 18,-318 8,-318Z"), hc, { sombra: hs }); break;
  }
  const ap = a.aparelho ? traco("M27,-284 L32,-284", "#9aa1ab", 1.4) : "";
  const bocasP = {
    neutra: traco("M25,-283 L32,-284", TINTA, 2.4), atenta: traco("M26,-283 L32,-283", TINTA, 2.4),
    feliz: bloco(pid, P("M23,-286 Q29,-285 34,-287 Q32,-278 26,-279Z"), "#6e2633", { linha: 1.8, semSombra: true }) + ap,
    pensa: traco("M25,-283 Q29,-284 32,-287", TINTA, 2.4), surpresa: bloco(pid, E(31, -282, 2.6, 3.6), "#6e2633", { linha: 1.8, semSombra: true }),
    tenta: traco("M24,-285 Q28,-281 33,-285", TINTA, 2.4) + ap, serio: traco("M25,-282 L32,-282", TINTA, 2.4),
    fala: bloco(pid, P("M24,-286 Q29,-285 34,-286 Q32,-277 27,-278Z"), "#6e2633", { linha: 1.8, semSombra: true }) + ap,
  };
  let rostoP = `<g id="${pid}-olhoP" transform="translate(20 -306)"><g id="${pid}-olhoP-p"><ellipse rx="4.2" ry="5" fill="#fff" stroke="${TINTA}" stroke-width="1.4"/><ellipse cx="0.8" rx="2.8" ry="3.8" fill="${TINTA}"/><circle cx="1.6" cy="-1.5" r="1.1" fill="#fff"/></g></g>`
      + `<g id="${pid}-sobP" transform="translate(20 -317)">${traco("M-5,1 Q0,-1.5 6,0.5", escuro(hc, 0.15), 3)}</g>`
    + Object.entries(bocasP).map(([k, v]) => `<g id="${pid}-bocaP-${k}" opacity="0">${v}</g>`).join("");
  if (a.oculos) rostoP += `<circle cx="22" cy="-305" r="8" fill="none" stroke="${TINTA}" stroke-width="2.2"/>` + traco("M14,-306 L-2,-308", TINTA, 2);
  const orelhaP = bloco(pid, E(-4, -304, 6.5, 9.5), p.base, { sombra: p.sombra, d: [-2, -2] });
  const cabecaP = enc(atrasP + bloco(pid, P(cabP), p.base, { sombra: p.sombra, d: [-5, -5] }) + bloco(pid, P(capP), hc, { sombra: hs }) + orelhaP + sobreP + rostoP, CAB_H);
  // cabeça de costas: cabelo cobre tudo, orelhas dos lados, nuca
  const cabC = "M0,-344 C20,-344 32,-330 32,-308 C32,-290 24,-272 0,-270 C-24,-272 -32,-290 -32,-308 C-32,-330 -20,-344 0,-344Z";
  let cabeloC = bloco(pid, P("M-33,-300 C-36,-336 -18,-350 0,-350 C18,-350 36,-336 33,-300 C30,-288 18,-283 0,-283 C-18,-283 -30,-288 -33,-300Z"), hc, { sombra: hs });
  if (h.estilo === "ondulado") cabeloC = bloco(pid, P("M-38,-314 C-46,-352 46,-352 38,-314 C46,-292 48,-274 38,-258 C26,-250 -26,-250 -38,-258 C-48,-274 -46,-292 -38,-314Z"), hc, { sombra: hs });
  if (h.estilo === "coque") cabeloC += bloco(pid, C(0, -350, 14), hc, { sombra: hs }) + traco("M-10,-346 Q0,-352 10,-346", COR.destaque, 3.5);
  if (h.estilo === "rabo") cabeloC += bloco(pid, P("M-8,-330 C-14,-306 -12,-276 -4,-252 L6,-252 C12,-276 14,-306 8,-330Z"), hc, { sombra: hs }) + bloco(pid, R(-6, -334, 12, 9, 3), COR.destaque, { linha: 2 });
  if (h.estilo === "longo") cabeloC = bloco(pid, P("M-36,-312 C-42,-352 42,-352 36,-312 L42,-252 C30,-242 -30,-242 -42,-252Z"), hc, { sombra: hs });
  if (h.estilo === "trancas") cabeloC += [-1, 1].map((s) => bloco(pid, Array.from({ length: 6 }, (_, k) => E(s * (20 + k * 1.5), -296 + k * 11, 7, 7.5)), hc, { sombra: hs })).join("");
  if (h.estilo === "cacheado" || h.estilo === "blackpower") cabeloC += bloco(pid, [C(0, -326, 30), C(-22, -310, 16), C(22, -310, 16), C(0, -296, 18)], hc, { sombra: hs });
  const orelhasC = [-31, 31].map((x) => bloco(pid, E(x, -304, 6.5, 9.5), p.base, { sombra: p.sombra, d: [-2, -2] })).join("");
  const cabecaC = enc(orelhasC + bloco(pid, P(cabC), p.base, { sombra: p.sombra }) + cabeloC, CAB_H);

  // tronco de perfil: peito à frente (+x), costas mais retas; pescoço um pouco à frente do centro
  const torsoP = P("M-12,-268 C-22,-266 -28,-258 -29,-246 C-30,-226 -27,-204 -25,-184 C-25,-168 -26,-156 -27,-142 C-8,-139 10,-139 27,-142 C26,-158 25,-172 25,-186 C26,-204 33,-220 34,-238 C35,-256 28,-266 16,-268Z");
  const detP = traco("M30,-232 C28,-210 26,-190 26,-150", escuro(RP.cor, 0.3), 2);
  const baciaP = bloco(pid, P("M-26,-202 L28,-202 L30,-168 Q2,-156 -28,-168Z"), calcaCor, { sombra: escuro(calcaCor, 0.25) });
  const troncoP = baciaP + enc(bloco(pid, R(-6, -278, 16, 24, 6), p.base, { sombra: p.sombra }) + bloco(pid, torsoP, RP.cor, { sombra: escuro(RP.cor, 0.22), d: [-8, -8] }) + detP, TRONCO_H);
  // tronco de costas: a mesma forma da frente, gola redonda
  const torsoC = P("M-13,-268 C-26,-267 -38,-265 -43,-258 C-46,-252 -45,-244 -42,-232 C-37,-214 -31,-198 -30,-184 C-30,-170 -32,-156 -33,-142 C-12,-138 12,-138 33,-142 C32,-156 30,-170 30,-184 C31,-198 37,-214 42,-232 C45,-244 46,-252 43,-258 C38,-265 26,-267 13,-268Z");
  const detC = traco("M-13,-267 Q0,-260 13,-267", escuro(RP.cor, 0.3), 3);
  const baciaC = bloco(pid, P("M-31,-202 L31,-202 L33,-168 Q0,-158 -33,-168Z"), calcaCor, { sombra: escuro(calcaCor, 0.25) });
  const troncoC = baciaC + enc(bloco(pid, R(-8, -278, 16, 24, 6), p.base, { sombra: p.sombra }) + bloco(pid, torsoC, RP.cor, { sombra: escuro(RP.cor, 0.22), d: [-10, -8] }) + detC, TRONCO_H);
  return { cabecaP, cabecaC, troncoP, troncoC };
}

// ---------- personagem completo ----------
export function personagem(cfg0) {
  const cfg = { escala: 1, porte: 1, cabecaEsc: 1, pele: "#d29a6c", ...cfg0 };
  const pid = cfg.id, M = GEOM;
  cfg._pele = { base: cfg.pele, sombra: escuro(cfg.pele, 0.2) };
  // ombro arredondado, cintura, quadril e barra da camisa solta (encaixado por TRONCO_H)
  const torsoForma = P("M-13,-268 C-26,-267 -38,-265 -43,-258 C-46,-252 -45,-244 -42,-232 C-37,-214 -31,-198 -30,-184 C-30,-170 -32,-156 -33,-142 C-12,-138 12,-138 33,-142 C32,-156 30,-170 30,-184 C31,-198 37,-214 42,-232 C45,-244 46,-252 43,-258 C38,-265 26,-267 13,-268Z");
  const RP = roupa(cfg, pid, torsoForma);
  const H = cabecaHumano(cfg, pid, M);
  const a = cfg.acess || {};

  // pernas: coxa > joelho > pé (calça, padrão, ou short)
  const curta = cfg.calca?.tipo === "short", calcaCor = cfg.calca?.cor || COR.roupa;
  const perna = (lado, s) => {
    const x = s * M.hipX, kY = M.hipY + M.coxa, aY = kY + M.canela;
    const pele = cfg._pele.base, corC = curta ? pele : calcaCor, somC = escuro(corC, curta ? 0.2 : 0.25);
    // coxa e canela afinadas (barriga da panturrilha no terço de cima)
    let coxa = bloco(pid, membro(x, M.hipY - 6, kY + 6, M.coxaW, M.canelaW + 1, 1.5), corC, { sombra: somC });
    if (curta) coxa += bloco(pid, P(`M${x - 17},${M.hipY - 16} L${x + 17},${M.hipY - 16} L${x + 20},${M.hipY + 52} Q${x},${M.hipY + 56} ${x - 20},${M.hipY + 52}Z`), calcaCor);
    const canela = bloco(pid, membro(x, kY - 4, aY + 2, M.canelaW + 1, 13, 3), corC, { sombra: somC });
    // pé de frente e de lado
    const sapato = curta ? "#20232d" : "#15171c", solado = curta ? COR.branco : "#3a3d46";
    const peF = bloco(pid, P(`M${x - 11 + s * 2},0 C${x - 14 + s * 2},-10 ${x - 9},-19 ${x},-19 C${x + 9},-19 ${x + 14 + s * 2},-10 ${x + 11 + s * 2},0Z`), sapato, { sombra: "#0d0f14", d: [-2, -3] }) + traco(`M${x - 11 + s * 2},-2 L${x + 11 + s * 2},-2`, solado, 3);
    const peL = bloco(pid, P(`M${x - 11},0 C${x - 13},-12 ${x - 8},-20 ${x + 2},-19 C${x + 10},-17 ${x + 17},-11 ${x + 25},-6 C${x + 28},-3 ${x + 27},0 ${x + 23},0Z`), sapato, { sombra: "#0d0f14", d: [-2, -3] }) + traco(`M${x - 11},-2 L${x + 25},-2`, solado, 3);
    const pe = g(`${pid}-pe${lado}-f`, peF) + g(`${pid}-pe${lado}-l`, peL, 'opacity="0"');
    return g(`${pid}-coxa${lado}`, coxa + g(`${pid}-joelho${lado}`, canela + g(`${pid}-pe${lado}`, pe)));
  };

  // braços: ombro > cotovelo > mão (formas trocáveis) > item
  const braco = (lado, s) => {
    const x = s * M.ombroX, eY = M.ombroY + M.braco, wY = eY + M.antebraco;
    const corSup = RP.mangaCurta ? RP.mangaInf : RP.manga;
    let sup = bloco(pid, membro(x, M.ombroY - 5, eY + 5, M.bracoW + 2, M.antebracoW + 1, 1), corSup, { sombra: escuro(corSup, 0.22) });
    if (RP.mangaCurta) sup += bloco(pid, membro(x, M.ombroY - 4, M.ombroY + M.braco * 0.42, M.bracoW + 5, M.bracoW + 3, 0.5), RP.manga);
    let inf = bloco(pid, membro(x, eY - 5, wY + 2, M.antebracoW + 2, M.antebracoW - 3, 1.5), RP.mangaInf, { sombra: escuro(RP.mangaInf, 0.22) });
    if (RP.punho) inf += bloco(pid, R(x - (M.antebracoW - 1) / 2, wY - 7, M.antebracoW - 1, 7, 2), RP.punho, { linha: 2, semSombra: true });
    const cy = wY + M.mao * 0.8, mc = RP.peleMao, ms = escuro(mc, 0.22);
    // mão: palma + dedos (comprimento ~1/10 da altura), polegar para o lado de dentro (-s)
    const formas = {
      aberta: bloco(pid, [E(x, wY + 10, 7.5, 9.5), R(x - 6.5, wY + 12, 13, 21, 6.2), E(x - s * 7.5, wY + 13, 3.4, 7.5, s * 28)], mc, { sombra: ms, d: [-2, -2] }),
      punho: bloco(pid, [E(x, wY + 11, 8.6, 10.4), E(x - s * 6.5, wY + 9, 3.4, 6, s * 20)], mc, { sombra: ms, d: [-2, -2] }),
      aponta: bloco(pid, [E(x, wY + 10, 8.2, 9.6), R(x - s * 2.2 - 3, wY + 14, 6, 21, 3)], mc, { sombra: ms, d: [-2, -2] }),
      joinha: bloco(pid, [E(x, wY + 11, 8.6, 10.4), R(x - s * 5 - 3, wY - 6, 6, 16, 3)], mc, { sombra: ms, d: [-2, -2] }),
    };
    const maos = Object.entries(formas).map(([k, v]) => `<g id="${pid}-mao${lado}-${k}"${k === "punho" ? "" : ' opacity="0"'}>${v}</g>`).join("");
    const it = cfg.itens?.[lado];
    const item = g(`${pid}-item${lado}`, it ? `<g transform="translate(${x} ${cy + (it.dy || 0)}) rotate(${it.rot || 0})">${objeto(it.nome, { tam: it.tam || 50, id: `${pid}-obj${lado}` })}</g>` : "");
    return g(`${pid}-ombro${lado}`, sup + g(`${pid}-cotovelo${lado}`, inf + g(`${pid}-mao${lado}`, item + maos)));
  };

  const pt = cfg.porte || 1;
  // bacia por baixo da barra da camisa; tronco encaixado por transform
  const bacia = bloco(pid, P("M-31,-202 L31,-202 L33,-168 Q16,-160 2,-154 L-2,-154 Q-16,-160 -33,-168Z"), calcaCor, { sombra: escuro(calcaCor, 0.25) });
  const corpoTronco = `${RP.atras}${bloco(pid, R(-8, -278, 16, 24, 6), cfg._pele.base, { sombra: cfg._pele.sombra })}${bloco(pid, torsoForma, RP.cor, { sombra: escuro(RP.cor, 0.22), d: [-10, -8] })}${g(`${pid}-peito`, RP.peito + RP.sobre)}`;
  const VH = vistasHumano(cfg, pid, M, RP, calcaCor);
  const tronco = `<g id="${pid}-busto" transform="scale(${pt} 1)"><g id="${pid}-vF">${bacia}<g transform="${TRONCO_H}">${corpoTronco}</g></g><g id="${pid}-vP" opacity="0">${VH.troncoP}</g><g id="${pid}-vC" opacity="0">${VH.troncoC}</g></g>`;
  const bracoW = (L, s) => g(`${pid}-braco${L}`, braco(L, s), `transform="translate(${(s * (pt - 1) * M.ombroX).toFixed(2)} 0)"`);
  const cabF = `${H.fundo}${H.cab}${g(`${pid}-rosto`, H.rosto)}${g(`${pid}-topo`, H.topo)}`;
  const cabeca = `${g(`${pid}-hF`, cabF)}${g(`${pid}-hP`, VH.cabecaP, 'opacity="0"')}${g(`${pid}-hC`, VH.cabecaC, 'opacity="0"')}`;
  const sombraChao = `<ellipse id="${pid}-sombra" cx="0" cy="0" rx="46" ry="7" fill="#000" opacity=".28"/>`;
  return `<g id="${pid}" class="pers">${sombraChao}${g(`${pid}-corpo`, perna("D", -1) + perna("E", 1) + g(`${pid}-tronco`, g(`${pid}-atras`, "") + tronco + g(`${pid}-cabeca`, cabeca) + g(`${pid}-frente`, bracoW("D", -1) + bracoW("E", 1))))}</g>`;
}

// ---------- elenco pronto: seis pessoas com nome de papel (personagens inventados) ----------
export const ELENCO = {
  apresentadora: { rotulo: "Apresentadora", pele: "#b47a4f", rostoForma: "oval", cabelo: { estilo: "cacheado", cor: "#1c1615" }, roupa: { tipo: "casaco", cor: COR.destaqueClaro }, escala: 1.08, porte: 0.96, cabecaEsc: 0.9 },
  apresentador: { rotulo: "Apresentador", pele: "#eab792", rostoForma: "angular", cabelo: { estilo: "topeteCurto", cor: "#3a2416" }, roupa: { tipo: "terno" }, escala: 1.12, porte: 1.1, cabecaEsc: 0.88 },
  especialista: { rotulo: "Especialista", pele: "#5e3a24", rostoForma: "alongado", cabelo: { estilo: "coque", cor: "#1c1615" }, roupa: { tipo: "jaleco" }, acess: { oculos: true }, itens: { E: { nome: "prancheta", tam: 54, dy: 4 } }, escala: 1.1, porte: 0.98, cabecaEsc: 0.89 },
  cliente: { rotulo: "Cliente", pele: "#f6d7bf", rostoForma: "redondo", cabelo: { estilo: "longo", cor: "#8c3f22" }, roupa: { tipo: "camiseta", cor: COR.lilas }, escala: 1.05, porte: 1.12, cabecaEsc: 0.92 },
  colega: { rotulo: "Colega", pele: "#d29a6c", rostoForma: "oval", cabelo: { estilo: "raspado", cor: "#4a3a33" }, roupa: { tipo: "camisa" }, acess: { cracha: true }, escala: 1.1, porte: 1.14, cabecaEsc: 0.88 },
  jovem: { rotulo: "Jovem", pele: "#8a5634", rostoForma: "redondo", cabelo: { estilo: "trancas", cor: "#3a2416" }, roupa: { tipo: "moletom" }, calca: { tipo: "short", cor: COR.roupa }, escala: 0.98, porte: 0.94, cabecaEsc: 0.95 },
};

// ---------- figurantes: pessoas geradas por semente (sem nome, nunca pessoa real) ----------
const PELES = ["#f6d7bf", "#eab792", "#d29a6c", "#b47a4f", "#8a5634", "#5e3a24"];
const CABELOS = ["#1c1615", "#3a2416", "#6b4127", "#8c3f22", "#c9a061", "#4a3a33"];
const ESTILOS = ["curto", "longo", "rabo", "coque", "trancas", "cacheado", "blackpower", "raspado", "franja", "ondulado", "topeteCurto"];
const ROSTO_FORMAS = ["oval", "redondo", "alongado", "angular"];
const ROUPAS = ["camiseta", "polo", "camisa", "moletom", "casaco", "terno", "colete"];

export function pessoa(seed, extra = {}) {
  const r = semente(`pessoa-${seed}`), pick = (arr) => arr[Math.floor(r() * arr.length)];
  const tipo = pick(ROUPAS), cor = tipo === "terno" ? pick([COR.roupa, "#3a3d46", "#4a3a33"]) : pick([COR.destaque, COR.destaqueClaro, COR.claro, COR.roupaLuz, COR.laranjaClaro, COR.lilas, COR.verde]);
  return {
    rotulo: `Pessoa ${seed}`, escala: +(1.02 + r() * 0.12).toFixed(3), porte: +(0.92 + r() * 0.22).toFixed(2), cabecaEsc: +(0.87 + r() * 0.06).toFixed(3),
    rostoForma: pick(ROSTO_FORMAS), pele: pick(PELES), cabelo: { estilo: pick(ESTILOS), cor: pick(CABELOS) },
    roupa: { tipo, cor }, calca: { tipo: "calca", cor: pick([COR.roupa, "#1d253d", "#3a3d46", "#4a3a33"]) },
    acess: { oculos: r() < 0.22 },
    ...extra,
  };
}
export { zerar };
