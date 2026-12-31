// Formato LOUSA: voz + lousas 2D animadas. Lê <pasta>/midia/tempos.json (ferramentas/narracao.py) e <pasta>/cenas.json
// e gera <pasta>/animacao/index.html + sfx-cues.json (HyperFrames; render e mix: ver LEIA-ME.md). Nada de tempo fixo aqui: tudo amarrado às palavras.
// Uso: node kit/lousa/build.mjs <pasta-do-trabalho> [--limpo] [--vertical] [--midia=midia] [--cenas=cenas.json] [--saida=animacao]
//   --limpo     projeto <pasta>/animacao-limpo: sem legenda, logo, selo e rodapé (plate para derivar shorts)
//   --vertical  projeto <pasta>/animacao-vertical: 1080x1920 (shorts diretos, mesma cenas.json e mesma voz)
//   --midia, --cenas, --saida  outra versão sem tocar na anterior (ex.: --midia=midia-v4 --cenas=cenas-v4.json --saida=v4/animacao;
//               o mix.cjs grava final.mp4 e audio/ na pasta de cima da saída, aqui <pasta>/v4/)
//   video.palco  módulo do projeto (ao lado do cenas) que anima personagens e objetos da lib-visual por cima das lousas (ver LEIA-ME)
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";

const KIT = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2), EP = path.resolve(args.find((a) => !a.startsWith("--")) || "");
const LIMPO = args.includes("--limpo"), VERT = args.includes("--vertical");
const opt = (k, d) => (args.find((a) => a.startsWith(`--${k}=`)) || "").slice(k.length + 3) || d;
const MIDIA = opt("midia", "midia"), CENAS = opt("cenas", "cenas.json");
const die = (m) => { console.error("ERRO: " + m); process.exit(1); };
if (!args.find((a) => !a.startsWith("--"))) die("uso: node kit/lousa/build.mjs <pasta-do-trabalho> [--limpo] [--vertical]");
const lerJson = (f) => { if (!fs.existsSync(f)) die(`falta ${f}`); try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { die(`${f}: ${e.message}`); } };
const J = lerJson(path.join(EP, MIDIA, "tempos.json")), CJ = lerJson(path.join(EP, CENAS));
// ---------- tema da marca: marcas/<marca>/tema.json por cima do marcas/_modelo/tema.json. A marca vem de cenas.json (video.marca) ou da linha "marca: <pasta>" do studio.md
const RAIZ = path.resolve(KIT, "../.."), opcional = (f) => (fs.existsSync(f) ? lerJson(f) : {});
const PASTA = CJ.video?.marca || (fs.existsSync(path.join(RAIZ, "studio.md")) && fs.readFileSync(path.join(RAIZ, "studio.md"), "utf8").match(/^marca:[ \t]*(\S+)/m)?.[1]) || "_modelo", MD = path.join(RAIZ, "marcas", PASTA), MOD = path.join(RAIZ, "marcas", "_modelo");
if (!fs.existsSync(MD)) die(`marca "${PASTA}": falta a pasta ${MD}`);
const TM = lerJson(path.join(MOD, "tema.json")), TP = PASTA === "_modelo" ? {} : opcional(path.join(MD, "tema.json"));
const TEMA = { ...TM, ...TP, cores: { ...TM.cores, ...TP.cores } }, COR = TEMA.cores;
const daMarca = (campo) => { const f = campo(TP) ? path.join(MD, campo(TP)) : path.join(MOD, campo(TM)); if (!fs.existsSync(f)) die(`tema.json: falta o arquivo ${f}`); return f; }; // logo e fontes: caminho relativo à pasta da marca
for (const [k, v] of Object.entries(COR)) if (!/^#[0-9a-f]{6}$/i.test(v)) die(`tema.json: a cor "${k}" precisa ser #rrggbb (veio "${v}")`);
const lum = (h) => [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((v) => (v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4)).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
const contraste = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((m, n) => n - m); return (x + 0.05) / (y + 0.05); };
for (const [a, b] of [["texto", "fundo"], ["claro", "fundo"], ["fundo", "destaque"], ["medida", "fundo"]]) if (contraste(COR[a], COR[b]) < 4.5) console.warn(`AVISO tema: contraste ${contraste(COR[a], COR[b]).toFixed(1)}:1 entre ${a} e ${b} (mínimo 4,5:1 para texto)`);
const rgba = (h, a) => `rgba(${[1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16)).join(",")},${a})`;
const VIDEO = { cod: "", trilha: "", titulo: "", palco: "", ...CJ.video, marca: TEMA.nome, sub: TEMA.sub || "", site: TEMA.site || "" };
const C = J.cenas, SC = C.map((c) => c.inicio_cena), SE = C.map((c) => c.fim_cena), VA = C.map((c) => c.inicio_voz), VD = C.map((c) => c.duracao);
const FIM = SE[SE.length - 1], TOTAL = J.total_video;
const ABRE = SC[0] >= 2, FECHA = TOTAL - FIM >= 2; // vinheta e cartão final só com 2 s ou mais em "abertura" e "fechamento" do narracao.json (short: 0 e menos de 2)
if (!Array.isArray(CJ.cenas) || CJ.cenas.length !== C.length) die(`cenas.json tem ${CJ.cenas?.length} cenas e narracao.json/tempos.json tem ${C.length}: uma lousa por cena de voz, na mesma ordem`);

// ---------- palavras: "em" liga um item a uma palavra da cena (acentos e maiúsculas não contam; "palavra#2" = a 2ª vez que aparece) ----------
const norm = (w) => w.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
const palavras = J.palavras.map((p) => ({ ...p }));
const daCena = (i) => palavras.filter((p) => p.cena === i + 1);
const kSet = new Set(); // palavras que as lousas usam: acendem na legenda
function achar(i, em, quem) {
  if (typeof em === "number") return Math.max(SC[i], VA[i] + em); // segundos depois do início da voz da cena
  if (!em) die(`cena ${i + 1}, ${quem}: falta "em" (a palavra dita em que isto aparece). Palavras da cena: ${daCena(i).map((p) => p.w).join(" ")}`);
  const [w, n = "1"] = String(em).split("#"), alvo = norm(w.trim().split(/\s+/)[0]);
  const hit = daCena(i).filter((p) => norm(p.w) === alvo)[+n - 1];
  if (!hit) die(`cena ${i + 1}, ${quem}: "${em}" não está na fala. Palavras da cena: ${daCena(i).map((p) => p.w).join(" ")}`);
  kSet.add(hit);
  return Math.max(SC[i] + 0.05, +(hit.t - 0.05).toFixed(2)); // o visual chega 50 ms antes da palavra
}
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const fmt = (s) => esc(s).replace(/\*([^*]+)\*/g, '<span class="k">$1</span>'); // *palavra* = trecho que ganha o destaque

// ---------- lousas: cada tipo devolve o HTML e os instantes (D) que a timeline usa ----------
const TIPOS = {
  palco() { return { html: "", d: {}, pops: [] }; }, // lousa vazia: a cena é só o palco (personagens e objetos do video.palco)
  titulo(c, n, i) {
    return { html: `<h1 id="c${n}t" class="o0">${fmt(c.titulo)}</h1>${c.sub ? `<p id="c${n}s" class="sub o0">${fmt(c.sub)}</p>` : ""}`, d: { dest: c.em ? achar(i, c.em, "titulo") : null }, pops: c.em ? [achar(i, c.em, "titulo")] : [] };
  },
  destaque(c, n, i) {
    const t = achar(i, c.em, "destaque");
    return { html: `${c.antes ? `<p id="c${n}a" class="sub o0">${fmt(c.antes)}</p>` : ""}<div id="c${n}t" class="dst o0">${fmt(c.texto)}</div>${c.depois ? `<p id="c${n}d" class="sub o0">${fmt(c.depois)}</p>` : ""}`, d: { dest: t }, pops: [t], dings: [t] };
  },
  lista(c, n, i) {
    const ts = c.itens.map((x, k) => achar(i, x.em, `item ${k + 1}`));
    const html = c.itens.map((x, k) => `<div id="c${n}i${k}" class="it"><u>✓</u><span><b>${fmt(x.txt)}</b>${x.det ? `<small>${fmt(x.det)}</small>` : ""}</span></div>`).join("");
    return { html: `<div class="lista">${html}</div>`, d: { ts }, pops: ts };
  },
  tabela(c, n, i) {
    const ts = c.linhas.map((x, k) => achar(i, x.em, `linha ${k + 1}`)), kts = c.linhas.map((x, k) => (x.kem || []).map((e) => achar(i, e, `linha ${k + 1}, destaque`))); // linhas[].kem: palavras em *destaque* que acendem na palavra dita
    const cab = `<tr id="c${n}h" class="cab o0">${c.colunas.map((h) => `<th>${fmt(h)}</th>`).join("")}</tr>`;
    const lin = c.linhas.map((x, k) => `<tr id="c${n}i${k}" class="lin">${x.c.map((v) => `<td>${fmt(v)}</td>`).join("")}</tr>`).join("");
    return { html: `<table class="tab">${cab}${lin}</table>`, d: { ts, kts }, pops: ts };
  },
  passos(c, n, i) {
    const ts = c.passos.map((x, k) => achar(i, x.em, `passo ${k + 1}`)), N = c.passos.length;
    const html = c.passos.map((x, k) => `${k ? `<div id="c${n}l${k}" class="lig"><svg width="120" height="40" viewBox="0 0 120 40"><path d="M6 20H100M80 5L108 20L80 35" fill="none" stroke="${COR.medida}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg></div>` : ""}<div id="c${n}i${k}" class="ps o0"><div class="n">${k + 1}</div><div class="l">${fmt(x.txt)}</div>${x.det ? `<div class="d">${fmt(x.det)}</div>` : ""}</div>`).join("");
    return { html: `<div class="passos" style="--sw:${Math.min(380, Math.floor((VERT ? 900 : 1728 - (N - 1) * 120) / N))}px">${html}</div>`, d: { ts }, pops: ts };
  },
  comparacao(c, n, i) {
    const lados = [c.esquerda, c.direita], cor = { err: COR.erro, ok: COR.certo, neutro: COR.destaqueClaro };
    const ts = lados.map((l, s) => l.itens.map((x, k) => achar(i, x.em, `${s ? "direita" : "esquerda"}, item ${k + 1}`)));
    const html = lados.map((l, s) => `<div id="c${n}c${s}" class="col o0" style="--c:${cor[l.tom || (s ? "ok" : "err")]}"><div class="ch">${fmt(l.rotulo)}</div>${l.itens.map((x, k) => `<div id="c${n}c${s}i${k}" class="ci ${l.tom === "neutro" ? "" : (l.tom || (s ? "ok" : "err"))}">${fmt(x.txt)}</div>`).join("")}</div>`).join("");
    return { html: `<div class="cmp">${html}</div>`, d: { ts }, pops: ts.flat() };
  },
  ciclo(c, n, i, a0) {
    const N = c.etapas.length, ts = c.todos ? c.etapas.map((_, k) => +(a0 + 0.3 + k * 0.15).toFixed(2)) : c.etapas.map((x, k) => achar(i, x.em, `etapa ${k + 1}`)); // todos: true = as etapas entram em sequência no início da fase (sem palavra)
    const Rx = 310, Ry = 190, W = 310, H = 82, ang = (k) => (-90 + (360 * k) / N) * Math.PI / 180, pt = (a) => [Rx * Math.cos(a), Ry * Math.sin(a)];
    const dentro = (a, k) => { const [x, y] = pt(a), [cx, cy] = pt(ang(k)); return Math.abs(x - cx) < W / 2 + 14 && Math.abs(y - cy) < H / 2 + 14; };
    const borda = (k, dir) => { let a = ang(k); for (let s = 0; s < 400 && dentro(a, k); s++) a += dir * 0.005; return a; };
    const arco = (k, id, cor) => { // do contorno da etapa k ao contorno da seguinte, sobre a elipse
      const k2 = (k + 1) % N, a1 = borda(k, 1), a2 = borda(k2, -1) + (k2 === 0 ? 2 * Math.PI : 0), [x1, y1] = pt(a1), [x2, y2] = pt(a2);
      const tg = Math.atan2(Ry * Math.cos(a2), -Rx * Math.sin(a2)) * 180 / Math.PI;
      return `<path id="${id}" pathLength="1" class="arc" stroke="${cor}" d="M${x1.toFixed(1)} ${y1.toFixed(1)}A${Rx} ${Ry} 0 ${a2 - a1 > Math.PI ? 1 : 0} 1 ${x2.toFixed(1)} ${y2.toFixed(1)}"/><path id="${id}h" class="ah o0" fill="${cor}" transform="translate(${x2.toFixed(1)} ${y2.toFixed(1)}) rotate(${tg.toFixed(1)})" d="M-28 -19L10 0L-28 19Z"/>`;
    };
    const arcos = c.etapas.map((_, k) => arco(k, `c${n}a${k}`, k === N - 1 ? COR.medida : COR.destaque)).join("");
    const nos = c.etapas.map((x, k) => { const [px, py] = pt(ang(k)); return `<g id="c${n}i${k}" class="no o0"><rect x="${(px - W / 2).toFixed(1)}" y="${(py - H / 2).toFixed(1)}" width="${W}" height="${H}" rx="${H / 2}"/><text x="${px.toFixed(1)}" y="${(py + 17).toFixed(1)}" text-anchor="middle">${esc(x.txt)}</text></g>`; }).join("");
    const centro = c.centro ? `<text id="c${n}ce" class="ce o0" x="0" y="20" text-anchor="middle">${esc(c.centro)}</text>` : "";
    return { html: `<svg class="cic" viewBox="-480 -270 960 540">${arcos}${centro}${nos}</svg>`, d: { ts, N, todos: !!c.todos, volta: +(ts[N - 1] + 0.45).toFixed(2) }, pops: ts, dings: [+(ts[N - 1] + 0.45).toFixed(2)] };
  },
};

// cada cena pode ter fases: cena.depois = [{ de: "palavra", tipo, ...conteúdo }]; a lousa da cena sai e a seguinte entra na palavra "de"
const lousas = CJ.cenas.map((c, i) => {
  const fs_ = [c, ...(c.depois || [])], starts = fs_.map((x, k) => (k ? achar(i, x.de, `fase ${k + 1} (de)`) : SC[i])), ends = starts.map((s, k) => (k < fs_.length - 1 ? starts[k + 1] : SE[i]));
  const fases = fs_.map((x, k) => {
    const f = TIPOS[x.tipo]; if (!f) die(`cena ${i + 1}: tipo "${x.tipo}" não existe (use ${Object.keys(TIPOS).join(", ")})`);
    const n = k ? `${i + 1}f${k}` : String(i + 1), r = f(x, n, i, starts[k]);
    const tit = x.titulo && x.tipo !== "titulo" ? `<h2 id="c${n}tt" class="tt o0">${fmt(x.titulo)}</h2>` : "";
    return { html: `<div id="corpo${n}" class="corpo c-${x.tipo}" style="${k ? "opacity:0;" : ""}${x.css || ""}">${tit}${r.html}</div>`, d: { ...r.d, tipo: x.tipo, n, cena: i, k, ultima: k === fs_.length - 1, ini: starts[k], fim: ends[k], titulo: !!tit }, pops: r.pops, dings: r.dings || [], troca: k ? starts[k] : null };
  });
  const sons = (c.sons || []).map((s, k) => [achar(i, s.em, `som ${k + 1}`), s.som]); // sons: [{em, som}] = deixas do palco (receitas do mix.cjs)
  return { n: i + 1, tipo: c.tipo, selo: c.selo || null, fases, sons, html: fases.map((x) => x.html).join(""), pops: fases.flatMap((x) => x.pops), dings: fases.flatMap((x) => x.dings), trocas: fases.map((x) => x.troca).filter((t) => t != null) };
});

// ---------- legendas (blocos de tempos.json: o mesmo texto de legendas.srt) ----------
const f2 = (x) => (+x).toFixed(2), FRACA = new Set("a o as os um uma de do da dos das e em no na nos nas que com por pra para ao à se ou como quando é mais cada".split(" "));
const blocos = []; for (const p of palavras) { (blocos[p.blk - 1] ||= []).push(p); }
{ const bl = blocos.filter(Boolean); bl.forEach((ws, j) => { const nx = bl[j + 1]; if (!nx || nx[0].cena !== ws[0].cena) return; while (ws.length > 2 && FRACA.has(norm(ws[ws.length - 1].w)) && !/[,.;:!?]$/.test(ws[ws.length - 1].w)) nx.unshift(ws.pop()); }); } // palavra fraca no fim do bloco vai para o começo do seguinte (mesmo texto)
const quebra = (ws) => { const t = (a) => a.map((p) => p.w).join(" "); if (t(ws).length <= 34 || ws.length < 4) return ws.length; let m = 1e9, b = 1;
  for (let k = 1; k < ws.length; k++) { const w = ws[k - 1].w, d = Math.abs(t(ws.slice(0, k)).length - t(ws.slice(k)).length) + (FRACA.has(norm(w)) && !/[,.;:!?]$/.test(w) ? 200 : 0); if (d < m) { m = d; b = k; } } return b; };
if (args.includes("--srt")) { // regrava midia/legendas.srt com os mesmos blocos e quebras das legendas queimadas
  const tc = (x) => { const ms = Math.round(x * 1000), p = (n, k = 2) => String(n).padStart(k, "0"); return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`; };
  const all = blocos.filter(Boolean), tx = (a) => a.map((p) => p.w).join(" ");
  fs.writeFileSync(path.join(EP, MIDIA, "legendas.srt"), all.map((ws, j) => { const nx = all[j + 1], k1 = quebra(ws); return `${j + 1}\n${tc(ws[0].t)} --> ${tc(Math.max(ws[0].t + 0.3, Math.min(ws[ws.length - 1].fim, nx ? nx[0].t - 0.02 : 1e9)))}\n${tx(ws.slice(0, k1))}${ws.length > k1 ? "\n" + tx(ws.slice(k1)) : ""}\n`; }).join("\n"));
  console.log(`${MIDIA}/legendas.srt regravado`);
}
let wid = 0; const WORDS = [];
const capHTML = blocos.filter(Boolean).map((ws, j, all) => {
  const sc = ws[0].cena - 1, nx = all[j + 1], st = Math.max(ws[0].t - 0.15, SC[sc]), en = Math.min(ws[ws.length - 1].fim + 0.3, nx ? nx[0].t - 0.15 : 1e9, SE[sc] - 0.05), k1 = quebra(ws);
  const sp = ws.map((p) => { const id = "w" + wid++; WORDS.push([id, +p.t.toFixed(2), kSet.has(p) ? 1 : 0]); return `<span id="${id}" class="w${kSet.has(p) ? " k" : ""}">${esc(p.w)}</span>`; });
  return `  <div id="cap${j + 1}" class="clip cap" data-start="${f2(st)}" data-duration="${f2(en - st)}" data-track-index="9">${sp.slice(0, k1).join(" ")}${sp.length > k1 ? "<br>" + sp.slice(k1).join(" ") : ""}</div>`;
}).join("\n");

// ---------- som: deixas para o mix.cjs do kit (pop de giz em cada item, whoosh na troca, ding no destaque e no fecho do ciclo) ----------
const cues = [], som = (t, s, obs) => cues.push({ t: +(+t).toFixed(2), som: s, obs });
lousas.forEach((l, i) => { if (i) som(SC[i] - 0.05, "whoosh suave"); l.trocas.forEach((t) => som(t - 0.05, "whoosh suave", `troca de fase ${l.n}`)); l.pops.forEach((t) => som(t, "pop leve", `${l.tipo} ${l.n}`)); l.dings.forEach((t) => som(t, "ding / chime positivo", `${l.tipo} ${l.n}`)); l.sons.forEach(([t, s]) => som(t, s, `palco ${l.n}`)); });
cues.sort((a, b) => a.t - b.t);

// ---------- página ----------
const [W, H] = VERT ? [1080, 1920] : [1920, 1080];
const sel = (i) => lousas[i].selo ? `<div id="seloW${i}" class="clip" data-start="${SC[i]}" data-duration="${f2(SE[i] - SC[i])}" data-track-index="5" data-track-kind="graphics"><div id="selo${i}" class="selo">${esc(lousas[i].selo)}</div></div>` : "";
const PALCO = CJ.video?.palco ? path.join(path.dirname(path.join(EP, CENAS)), CJ.video.palco) : null;
if (PALCO && !fs.existsSync(PALCO)) die(`video.palco: falta ${PALCO}`);
const D = { cenas: lousas.flatMap((l) => l.fases.map((x) => x.d)), nCenas: lousas.length, words: LIMPO ? [] : WORDS, total: TOTAL, fim: FIM, intro: SC[0], abre: ABRE, fecha: FECHA, selos: lousas.map((l) => !!l.selo && !LIMPO), palco: !!PALCO, cor: { fundo: COR.fundo, destaque: COR.destaque, claro: COR.claro, texto: COR.texto, painel: rgba(COR.fundo, 0.6), acesa: rgba(COR.destaque, 0.22) } };
// o que o palco enxerga: tempos das cenas e das fases e as palavras de cada cena (o módulo acha o "em" do mesmo jeito que achar())
const PAL = { W: VERT ? 1080 : 1920, H: VERT ? 1920 : 1080, total: TOTAL, limpo: LIMPO, cenas: lousas.map((l, i) => ({ ini: SC[i], fim: SE[i], voz: VA[i], dur: VD[i], fases: l.fases.map((x) => x.d.ini) })), palavras: C.map((_, i) => daCena(i).map((p) => [norm(p.w), +p.t.toFixed(2)])) };
const FONTES = Object.keys(TM.fontes).map((k) => [k, daMarca((x) => x.fontes?.[k])]), LOGO = daMarca((x) => x.logo), ext = path.extname(LOGO);
const kebab = (k) => k.replace(/[A-Z]/g, (m) => "-" + m.toLowerCase());
const css = FONTES.map(([k, f]) => `@font-face{font-family:"${k}";font-weight:100 900;src:url(assets/fonts/${k.toLowerCase()}${path.extname(f)})}`).join("\n") + `\n:root{${Object.entries(COR).map(([k, v]) => `--${kebab(k)}:${v}`).join(";")}}\n` + fs.readFileSync(path.join(KIT, "lousa.css"), "utf8").replaceAll("assets/logo", "assets/logo" + ext);
const html = `<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=${W}, height=${H}" />
<script src="assets/gsap.min.js"></script>
<style>
${css}
</style>
</head>
<body class="${VERT ? "v" : ""}">
<div id="root" data-composition-id="main" data-start="0" data-duration="${TOTAL}" data-width="${W}" data-height="${H}">
 <div id="fundo" class="clip" data-start="0" data-duration="${TOTAL}" data-track-index="0" data-track-kind="graphics"></div>
 ${lousas.map((l, i) => `<div id="g${l.n}" class="clip cena" data-start="${SC[i]}" data-duration="${f2(SE[i] - SC[i])}" data-track-index="2" data-track-kind="graphics">${l.html}</div>`).join("\n ")}
 ${LIMPO ? "" : `<div id="marca" class="clip" data-start="${SC[0]}" data-duration="${f2(FIM - SC[0])}" data-track-index="4" data-track-kind="graphics"><div id="logo">${esc(VIDEO.marca)}${VIDEO.sub ? `<b>${esc(VIDEO.sub)}</b>` : ""}</div>
  <div id="rodape">${esc(VIDEO.site.split("/")[0])}</div><div id="pontos">${lousas.map((_, i) => `<i id="pt${i}"></i>`).join("")}</div></div>`}
 ${LIMPO ? "" : lousas.map((_, i) => sel(i)).join("\n ")}
 ${!ABRE ? "" : `<div id="intro" class="clip capa" data-start="0" data-duration="${SC[0]}" data-track-index="6" data-track-kind="graphics"><img id="iEmb" src="assets/logo${ext}" alt=""><div id="iNome" class="nome">${esc(VIDEO.marca)}${VIDEO.sub ? ` <b>${esc(VIDEO.sub)}</b>` : ""}</div><div id="iL2" class="l2">${esc([VIDEO.trilha, VIDEO.cod].filter(Boolean).join(" · "))}</div><div id="iL3" class="l3"><span>${esc(VIDEO.titulo.toUpperCase())}</span></div></div>`}
 ${!FECHA ? "" : `<div id="fim" class="clip capa" data-start="${FIM}" data-duration="${f2(TOTAL - FIM)}" data-track-index="6" data-track-kind="graphics"><img id="fEmb" src="assets/logo${ext}" alt=""><div id="fNome" class="nome">${esc(VIDEO.marca)}${VIDEO.sub ? ` <b>${esc(VIDEO.sub)}</b>` : ""}</div><div id="fL2" class="l2" style="font-size:30px;letter-spacing:.12em">${esc(VIDEO.site)}</div></div>`}
 <div id="caps" data-track-kind="captions">
${LIMPO ? "" : capHTML}
 </div>
 ${PALCO ? `<div id="palcoW" class="clip" data-start="0" data-duration="${TOTAL}" data-track-index="3" data-track-kind="graphics" style="position:absolute;inset:0;z-index:3"><svg id="palco" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" style="position:absolute;inset:0;overflow:hidden"></svg></div>` : ""}
 ${VA.map((v, i) => `<audio id="voz${i + 1}" class="clip" src="assets/cena${i + 1}.mp3" data-start="${v}" data-duration="${VD[i]}" data-volume="1" data-track-index="20"></audio>`).join("\n ")}
</div>
<script>
(${pagina.toString()})(${JSON.stringify(D)});
</script>
${PALCO ? `<script type="module">
import * as V from "./visual/lib-visual.mjs";
import palco from "./palco.mjs";
await Promise.all(["Titulo", "Texto", "Rotulo"].map((f) => document.fonts.load("800 40px " + f)));
await palco({ tl: window.__lousaTl, V, P: ${JSON.stringify(PAL)} });
V.ligar(window.__lousaTl);
window.__timelines = window.__timelines || {}; window.__timelines["main"] = window.__lousaTl; // com palco, a timeline só é registrada depois dele
if (location.search.includes("conferir")) { // conferência da estrutura corporal (skill estrutura-corporal-2d): o build roda e barra
  const P = ${JSON.stringify({ cenas: PAL.cenas.map((c) => [c.ini, c.fim]) })}, cena = (t) => P.cenas.findIndex(([a, b]) => t >= a && t < b) + 1, rel = [], tl = window.__lousaTl;
  const fmt = (x) => \`cena \${cena(x.t0)} · \${x.t0.toFixed(2)}\${x.t1 > x.t0 ? "–" + x.t1.toFixed(2) : ""} s · \${x.regra}: \${x.msg}\`;
  for (const R of V.rigs()) {
    const [a, b] = R.janela || [0, tl.duration()];
    if (R.M.altura > 320) for (const e of V.conferirVistas(R, a, b)) rel.push(\`VISTA \${R.id}: \${e}\`);
    for (const e of V.conferirCorpo(R, a, b, { piso: R.piso })) rel.push(\`CORPO \${R.id} · \${fmt(e)}\`);
  }
  for (const e of V.conferirRostos(tl)) rel.push(\`\${e.regra === "rosto" ? "ROSTO" : "CENA"} \${fmt(e)}\`); // rosto coberto; piso desenhado e borda
  console.error(\`rostos conferidos: \${JSON.stringify(V.conferirRostos.conta)}\`);
  rel.forEach((l) => console.error(l)); window.__conferencia = rel;
}
</script>` : ""}
</body>
</html>
`;

// ---------- timeline da página (roda no navegador; só enxerga D) ----------
function pagina(D) {
  const tl = gsap.timeline({ paused: true, defaults: { immediateRender: false } });
  const pop = (q, t, d = 0.35) => tl.fromTo(q, { opacity: 0, scale: 0.95, y: 14 }, { opacity: 1, scale: 1, y: 0, duration: d, ease: "back.out(1.6)" }, t);
  const up = (q, t, d = 0.45) => tl.fromTo(q, { opacity: 0, y: 28 }, { opacity: 1, y: 0, duration: d, ease: "power3.out" }, t);
  const aceso = (q, t) => { // item da lista/tabela: de apagado para aceso, com um pulinho
    tl.to(q, { opacity: 1, duration: 0.25 }, t);
    tl.fromTo(q, { scale: 1 }, { scale: 1.035, duration: 0.14, yoyo: true, repeat: 1, ease: "power2.out" }, t);
  };
  const dest = (q, t) => tl.to(q, { backgroundSize: "100% 100%", color: D.cor.fundo, duration: 0.28, ease: "power2.out" }, t);
  for (const [id, t, k] of D.words) { tl.to("#" + id, { opacity: 1, duration: 0.08 }, t); if (k) tl.to("#" + id, { backgroundSize: "100% 100%", color: D.cor.fundo, duration: 0.2, ease: "power2.out" }, t); }
  D.cenas.forEach((c) => {
    const n = c.n, i = c.cena, q = (s) => `#c${n}${s}`, a = c.ini;
    if (c.k) tl.fromTo("#corpo" + n, { opacity: 0 }, { opacity: 1, duration: 0.2 }, a);
    if (c.titulo) up(q("tt"), a + 0.08);
    if (c.tipo === "titulo") { up(q("t"), a + 0.1, 0.5); if (document.getElementById(`c${n}s`)) up(q("s"), a + 0.45); if (c.dest) dest(`#c${n}t .k`, c.dest); }
    if (c.tipo === "destaque") { if (document.getElementById(`c${n}a`)) up(q("a"), a + 0.08); up(q("t"), a + 0.15, 0.5); if (document.getElementById(`c${n}d`)) up(q("d"), c.dest + 0.2); dest(`#c${n}t .k`, c.dest); tl.fromTo(q("t"), { scale: 1 }, { scale: 1.05, duration: 0.18, yoyo: true, repeat: 1, ease: "power2.out" }, c.dest); }
    if (c.tipo === "lista") c.ts.forEach((t, k) => { aceso(q("i" + k), t); tl.fromTo(q("i" + k) + " u", { scale: 0 }, { scale: 1, duration: 0.3, ease: "back.out(2.5)" }, t); tl.to(q("i" + k), { borderLeftColor: D.cor.destaque, backgroundColor: D.cor.painel, duration: 0.25 }, t); });
    if (c.tipo === "tabela") { (c.kts || []).forEach((arr, k) => arr.forEach((t, j) => dest(document.querySelectorAll(q("i" + k) + " .k")[j], t))); tl.to(q("h"), { opacity: 1, duration: 0.3 }, a + 0.12); c.ts.forEach((t, k) => { aceso(q("i" + k), t); tl.to(q("i" + k), { backgroundColor: D.cor.acesa, duration: 0.25 }, t); if (k) tl.to(q("i" + (k - 1)), { backgroundColor: D.cor.painel, duration: 0.3 }, t); }); }
    if (c.tipo === "passos") c.ts.forEach((t, k) => { if (k) tl.fromTo(q("l" + k), { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.3, ease: "power2.out" }, t - 0.3 > a ? t - 0.3 : t); pop(q("i" + k), t); });
    if (c.tipo === "ciclo") {
      if (document.getElementById(`c${n}ce`)) tl.to(q("ce"), { opacity: 1, duration: 0.4 }, a + 0.15);
      c.ts.forEach((t, k) => {
        pop(q("i" + k), t, 0.35);
        if (!c.todos) { tl.to(q("i" + k) + " rect", { fill: D.cor.destaque, duration: 0.2 }, t + 0.1); tl.to(q("i" + k) + " text", { fill: D.cor.fundo, duration: 0.2 }, t + 0.1); if (k < c.N - 1) { tl.to(q("i" + k) + " rect", { fill: D.cor.fundo, duration: 0.25 }, c.ts[k + 1] + 0.1); tl.to(q("i" + k) + " text", { fill: D.cor.texto, duration: 0.25 }, c.ts[k + 1] + 0.1); } } // a etapa que a voz cita fica acesa
        const ant = (k + c.N - 1) % c.N; // seta da etapa anterior até esta (a de fechamento, da última à primeira, vem depois)
        if (k) { tl.fromTo(q("a" + ant), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.4, ease: "power2.out" }, t - 0.4); tl.to(q("a" + ant + "h"), { opacity: 1, duration: 0.1 }, t - 0.05); }
      });
      tl.fromTo(q("a" + (c.N - 1)), { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: 0.5, ease: "power2.inOut" }, c.volta - 0.1);
      tl.to(q("a" + (c.N - 1) + "h"), { opacity: 1, duration: 0.1 }, c.volta + 0.4);
      tl.fromTo(q("i0"), { scale: 1 }, { scale: 1.08, duration: 0.2, yoyo: true, repeat: 1, ease: "power2.out", transformOrigin: "50% 50%" }, c.volta + 0.45);
    }
    if (c.tipo === "comparacao") {
      [0, 1].forEach((s) => { pop(q("c" + s), a + 0.1 + s * 0.12); c.ts[s].forEach((t, k) => tl.to(q("c" + s + "i" + k), { opacity: 1, x: 0, duration: 0.3 }, t)); });
    }
    tl.to("#corpo" + n, { opacity: 0, duration: 0.25 }, c.fim - 0.28); // saída em 0,25 s
    if (!c.k) tl.to("#pt" + i, { opacity: 1, scale: 1.35, backgroundColor: D.cor.destaque, duration: 0.2 }, a);
    if (c.ultima && i < D.nCenas - 1) tl.to("#pt" + i, { scale: 1, backgroundColor: D.cor.claro, duration: 0.2 }, c.fim - 0.2);
    if (!c.k && D.selos[i]) tl.fromTo("#selo" + i, { opacity: 0, x: 60, rotation: 0 }, { opacity: 1, x: 0, rotation: -3, duration: 0.35, ease: "power3.out" }, a + 0.1);
  });
  const vinheta = (p, t0, quique, nome, extra) => { // emblema cresce a 100 % com leve quique; depois o nome e a linha seguinte
    tl.fromTo(`#${p}Emb`, { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2.4)" }, t0 + quique);
    tl.fromTo(`#${p}Nome`, { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, t0 + nome);
    tl.fromTo(`#${p}L2`, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, t0 + extra);
  };
  if (D.abre) { vinheta("i", 0, 0.5, 0.95, 1.1); tl.fromTo("#iL3", { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, 1.25); }
  if (D.fecha) vinheta("f", D.fim, 0.7, 1.1, 1.5);
  tl.set({}, {}, D.total);
  window.__lousaTl = tl;
  if (!D.palco) { window.__timelines = window.__timelines || {}; window.__timelines["main"] = tl; }
}

// ---------- gravar ----------
const nome = opt("saida", LIMPO ? "animacao-limpo" : VERT ? "animacao-vertical" : "animacao"), OUT = path.join(EP, nome);
fs.mkdirSync(path.join(OUT, "assets/fonts"), { recursive: true });
const cp = (a, b) => fs.copyFileSync(a, b);
for (const [k, f] of FONTES) cp(f, path.join(OUT, "assets/fonts", k.toLowerCase() + path.extname(f)));
cp(LOGO, path.join(OUT, "assets/logo" + ext)); cp(path.join(KIT, "assets/gsap.min.js"), path.join(OUT, "assets/gsap.min.js"));
cp(path.join(KIT, "hyperframes.json"), path.join(OUT, "hyperframes.json"));
for (let i = 1; i <= C.length; i++) cp(path.join(EP, MIDIA, `cena${i}.mp3`), path.join(OUT, "assets", `cena${i}.mp3`));
if (PALCO) { // a lib-visual inteira (só os módulos) e o módulo do projeto
  fs.mkdirSync(path.join(OUT, "visual"), { recursive: true });
  for (const f of fs.readdirSync(path.join(KIT, "visual"))) if (f.endsWith(".mjs") && f !== "foto.mjs") fs.writeFileSync(path.join(OUT, "visual", f), Object.entries(TM.cores).filter(([k]) => k !== "texto").reduce((s, [k, v]) => s.replaceAll(new RegExp(v, "gi"), `@@${k}@@`), fs.readFileSync(path.join(KIT, "visual", f), "utf8")).replace(/@@(\w+)@@/g, (_, k) => COR[k])); // as cores do tema modelo viram as da marca
  cp(PALCO, path.join(OUT, "palco.mjs"));
}
fs.writeFileSync(path.join(OUT, "index.html"), html);
if (!LIMPO && !VERT) {
  cp(path.join(KIT, "../som/mix.cjs"), path.join(OUT, "mix.cjs"));
  fs.writeFileSync(path.join(OUT, "sfx-cues.json"), JSON.stringify({ total: TOTAL, ambiencia: CJ.cenas.map((c) => c.ambiencia || ""), fim: FIM, vinheta: { abre: ABRE, fecha: FECHA }, ...(CJ.trilha ? { trilha: CJ.trilha } : {}), observacao: "Gerado por kit/lousa/build.mjs. Tempos em s no vídeo final; 'som' = receita do mix.cjs.", voz: C.map((c, i) => ({ arquivo: path.relative(path.dirname(OUT), path.join(EP, MIDIA, `cena${i + 1}.mp3`)).split(path.sep).join("/"), inicio: VA[i], duracao: VD[i] })), cues }, null, 1));
}
console.log(`${nome}/index.html ok · ${lousas.length} lousas (${lousas.map((l) => l.tipo).join(", ")}) · ${blocos.filter(Boolean).length} legendas · ${cues.length} deixas de som · ${TOTAL} s · ${W}x${H}`);
// estrutura corporal (skill estrutura-corporal-2d): com palco, o build abre a página, roda conferirVistas, conferirCorpo e conferirRostos
// e PARA com erro se houver achado (cena, tempo, regra). --sem-conferir pula (rascunho rápido; nunca para render de entrega).
if (PALCO && !args.includes("--sem-conferir")) {
  const { spawnSync } = await import("node:child_process");
  const r = spawnSync(process.execPath, [path.join(path.dirname(fileURLToPath(import.meta.url)), "visual", "foto.mjs"), "index.html", path.join(os.tmpdir(), "conferir-lousa.png"), "0"], { env: { ...process.env, FOTO_RAIZ: OUT, FOTO_CONFERIR: "1" }, stdio: "inherit" });
  if (r.status !== 0) die(`a conferência da estrutura corporal achou problemas (acima). Corrija no palco ou marque exceção com motivo (V.excecao). Arquivo: ${path.relative(process.cwd(), path.join(OUT, "index.html"))}`);
  console.log("conferência da estrutura corporal: 0 achados");
}
