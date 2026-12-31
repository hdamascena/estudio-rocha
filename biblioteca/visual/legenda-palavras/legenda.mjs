// Legenda por palavras-chave para short vertical: 3 a 6 palavras por tela no máximo, uma linha, sem caixa escura, com a palavra falada em destaque.
// Regra de estilo: .claude/skills/direcao-de-video/referencias/legenda-de-short.md. Só calcula (sem DOM); quem desenha é a página do projeto.
// Uso: const L = criarLegenda(tempos.palavras, { cortes: [12.4], silencios: [{ t0: 0, t1: 2 }] }); L.grupos; L.em(t)
//   palavras: midia/tempos.json (w, t, fim, blk) · cortes: segundos em que a imagem corta · silencios: trechos com texto grande na tela
export const LEG = { y: 1170, tam: 106, tamMin: 100, xMin: 60, xMax: 900, minDur: 0.45, saida: 0.2 }; // x de 60 a 900: abaixo de y 840 nada passa de x 900 (botões das redes)
// palavra de ligação gruda na seguinte (nunca fica sozinha no fim da tela)
const LIGA = new Set(["e", "o", "a", "um", "de", "no", "na", "pro", "pra", "me", "os", "as", "do", "da", "outro"]); // "é" vira "e" na limpeza e também gruda
const limpa = (w) => w.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z]/g, "");
const fimDeFrase = (w) => /[.,?!:…]$/.test(w);
// larguras da Barlow Condensed 800 em maiúsculas (em), um pouco acima da medida
const LARG = (c) => (c === " " ? 0.24 : "IÍ!.,:".includes(c) ? 0.3 : "MW".includes(c) ? 0.67 : 0.5);
// largura da tela de legenda: letras + 20 px de margem da caixa de cada palavra + 4 px entre palavras
export const largura = (txt, tam) => [...txt.toUpperCase()].reduce((s, c) => s + (c === " " ? 0 : LARG(c)), 0) * tam + txt.split(" ").length * 24;

function montar(PALAVRAS, CORTES, SILENCIO) {
  const emSilencio = (t) => SILENCIO.some((s) => t >= s.t0 - 1e-6 && t < s.t1);
  const corteEntre = (a, b) => CORTES.find((c) => c > a + 1e-6 && c <= b + 1e-6);
  // palavra que começa até 0,05 s antes de um corte passa a começar no corte
  const ws = PALAVRAS.filter((p) => !emSilencio(p.t)).map((p) => { const c = CORTES.find((x) => x > p.t && x - p.t < 0.05); return c ? { ...p, t: c } : p; });
  // unidades: palavra de ligação + a seguinte (mesmo bloco, sem pontuação no meio, sem corte entre elas)
  const un = [];
  for (let i = 0; i < ws.length; i++) {
    const u = [ws[i]];
    while (LIGA.has(limpa(u[u.length - 1].w)) && !fimDeFrase(u[u.length - 1].w) && ws[i + 1] && ws[i + 1].blk === u[0].blk && !corteEntre(u[u.length - 1].t, ws[i + 1].t)) u.push(ws[++i]);
    un.push(u);
  }
  // trechos: quebra em pontuação, troca de bloco e corte
  const trechos = []; let cur = [];
  un.forEach((u, i) => {
    const prox = un[i + 1], ult = u[u.length - 1];
    cur.push(u);
    // quebra no ponto final; na vírgula só se o trecho já tem mais de 1 palavra 
    const quebra = /[.?!:…]$/.test(ult.w) || (/,$/.test(ult.w) && cur.flat().length > 1);
    if (!prox || quebra || prox[0].blk !== ult.blk || corteEntre(ult.t, prox[0].t)) { trechos.push(cur); cur = []; }
  });
  // grupos de até 3 palavras cheias (a de ligação vai junto da seguinte e não conta), numa linha que cabe em 840 px (x 60 a 900) a 100 px;
  // partição do trecho com menos telas, sem tela abaixo de 0,45 s de fala, sem tela de 1 palavra quando há escolha
  const grupos = [];
  for (const tr of trechos) {
    const memo = new Map();
    const melhor = (i) => {
      if (i === tr.length) return { c: 0, cortes: [] };
      if (memo.has(i)) return memo.get(i);
      let best = null;
      for (let j = i; j < tr.length && j - i < 3; j++) {
        const ps = tr.slice(i, j + 1).flat(), txt = ps.map((p) => p.w).join(" ");
        if (j > i && largura(txt, LEG.tamMin) > LEG.xMax - LEG.xMin) break;
        const dur = ps[ps.length - 1].fim - ps[0].t, r = melhor(j + 1);
        const c = r.c + 10 + (dur < LEG.minDur ? 25 : 0) + (j === i && tr.length > 1 ? (ps.length === 1 ? 4 : 2) : 0);
        if (!best || c < best.c) best = { c, cortes: [j + 1, ...r.cortes] };
      }
      memo.set(i, best); return best;
    };
    let a = 0; for (const b of melhor(0).cortes) { grupos.push(tr.slice(a, b).flat()); a = b; }
  }
  // tempos: entra no início da 1ª palavra, sai no fim da última; nenhum grupo abaixo de 0,45 s; nunca atravessa corte nem silêncio
  const G = grupos.map((ps) => ({ palavras: ps.map((p) => ({ w: p.w.replace(/[.,?!:…]+$/, (m) => (m === "..." ? "..." : m)), t: p.t, fim: p.fim })), t0: ps[0].t, t1: ps[ps.length - 1].fim }));
  // grupo curto demais (fala de menos de 0,45 s sem vizinho que caiba junto): o seguinte entra até 0,2 s depois da 1ª palavra dele
  G.forEach((g, i) => {
    const prox = G[i + 1];
    if (prox && g.t1 - g.t0 < LEG.minDur && prox.t0 - g.t0 < LEG.minDur + 0.02 && g.t0 + LEG.minDur + 0.02 - prox.t0 <= 0.2 && !corteEntre(g.t0, g.t0 + LEG.minDur + 0.02)) { prox.atraso = +(g.t0 + LEG.minDur + 0.02 - prox.t0).toFixed(3); prox.t0 = g.t0 + LEG.minDur + 0.02; }
  });
  G.forEach((g, i) => {
    const prox = G[i + 1], c = CORTES.find((x) => x > g.t0), s = SILENCIO.find((x) => x.t0 > g.t0);
    let lim = Math.min(prox ? prox.t0 - 0.02 : 99, c ? c - 0.02 : 99, s ? s.t0 - 0.02 : 99);
    g.t1 = Math.min(Math.max(g.t1, g.t0 + LEG.minDur), lim);
  });
  for (const g of G) { g.texto = g.palavras.map((p) => p.w).join(" ").toUpperCase(); g.tam = Math.max(LEG.tamMin, Math.min(LEG.tam, Math.floor((LEG.tam * (LEG.xMax - LEG.xMin)) / largura(g.texto, LEG.tam)))); g.saida = g.saida ?? LEG.saida; }
  return G;
}
export function criarLegenda(palavras, { cortes = [], silencios = [] } = {}) {
  const grupos = montar(palavras, [...cortes].sort((a, b) => a - b), silencios);
  // estado no instante t: grupo, índice da palavra em destaque, opacidade e escala do destaque (null = sem legenda)
  const em = (t) => {
    const g = grupos.find((x) => t >= x.t0 && t < x.t1); if (!g) return null;
    const ativa = Math.max(0, g.palavras.findLastIndex((p) => t >= p.t));
    const entra = Math.min(1, (t - g.palavras[ativa].t) / 0.08), sai = Math.min(1, (g.t1 - t) / g.saida);
    return { g, ativa, op: Math.max(0, Math.min(1, (t - g.t0) / 0.08, sai)), esc: 0.92 + 0.08 * (1 - Math.pow(1 - entra, 3)) };
  };
  return { grupos, em };
}
