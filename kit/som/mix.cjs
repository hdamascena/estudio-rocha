// Mixagem do kit: faixas A1 voz, A3 foley, A4 efeitos, A5 ambiência, A6 trilha -> mix em -16 LUFS e pico até -2 dBTP.
// Uso: node animacao/mix.cjs [video.mp4] [motion.json]     (padrão: animacao/renders/video.mp4; precisa de ffmpeg no PATH)
// Lê as deixas de animacao/sfx-cues.json, que o build.mjs gera: { voz: [{arquivo, inicio}], cues: [{t, som, obs?}], ambiencia?: [arquivo por cena], trilha?, fim?, vinheta? }.
// "som" começa pelo nome da receita, que é o nome de um banco de biblioteca/audio/bancos.json ("pop leve" usa o banco pop). "obs": "volume menor" (-5 dB) ou "sob a voz" (-3 dB).
// Saídas: audio/faixas/A*.wav (já no nível do master), audio/mix_<versão>.wav, audio/relatorio-som.json, ../final.mp4, animacao/previa-som-<versão>.mp4.
// Variáveis: SOM_VERSAO (v01), SOM_TRILHA (arquivo de biblioteca/audio), TRILHA_G, DUCK_R, DUCK_T, DUCK_REL, TRILHA_RESP_DB.
const { execFileSync, spawnSync } = require("child_process");
const path = require("path");
const fs = require("fs");
const os = require("os");

const P = path.resolve(__dirname, "..");
const RAIZ = (() => { let d = P; while (!fs.existsSync(path.join(d, "biblioteca")) && path.dirname(d) !== d) d = path.dirname(d); return d; })(); // raiz do studio
const BIB = path.join(RAIZ, "biblioteca", "audio");
// Opcional: node mix.cjs video.mp4 motion.json (saída de ferramentas/motion/som.py).
const cues = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], "utf8").replace(/^\uFEFF/, "")) : require("./sfx-cues.json");
const VIDEO = process.argv[2] || path.join(__dirname, "renders", "video.mp4");
const ff = (args) => execFileSync("ffmpeg", ["-hide_banner", "-y", ...args], { stdio: ["ignore", "pipe", "pipe"], maxBuffer: 1 << 26 }).toString();
const ffErr = (args) => spawnSync("ffmpeg", ["-hide_banner", ...args], { encoding: "utf8", maxBuffer: 1 << 26 }).stderr;
const probeDur = (f) => +execFileSync("ffprobe", ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).toString();
const TOTAL = Math.round(probeDur(VIDEO) * 1000) / 1000;
const jsonDe = (txt) => JSON.parse(txt.slice(txt.lastIndexOf("{"), txt.lastIndexOf("}") + 1));

// ---------- cenas (derivadas dos inícios da voz: a fala entra 0,3 s depois do início da cena) ----------
const INI = cues.voz.map((v) => v.inicio - 0.3);
const FIM = [...INI.slice(1), cues.fim ?? TOTAL];
const VER = process.env.SOM_VERSAO || "v01";

// ---------- bancos de variação: biblioteca/audio/bancos.json ----------
const B = {};
for (const [nome, itens] of Object.entries(JSON.parse(fs.readFileSync(path.join(BIB, "bancos.json"), "utf8")))) {
  if (nome.startsWith("_")) continue;
  B[nome] = itens.map((x) => (typeof x === "string" ? { f: x } : x));
  for (const x of B[nome]) if (!fs.existsSync(path.join(BIB, x.f))) throw Error(`bancos.json, "${nome}": falta o arquivo ${x.f} em biblioteca/audio`);
}

// PRNG fixo (mix reproduzível) e rodízio embaralhado: nunca o mesmo arquivo duas vezes seguidas
let seed = 11;
const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647) - 0.5; // -0,5..0,5
const fila = {}, ultimo = {};
// Rodízio embaralhado + regra: o mesmo arquivo não volta em menos de 10 s no mesmo banco (sem opção, usa o que está parado há mais tempo).
const usoT = {};
const chave = (it) => it.f;
const proximo = (nome, t) => {
  const arr = B[nome];
  if (!fila[nome] || !fila[nome].length) {
    const f = [...arr].map((a) => [rnd(), a]).sort((x, y) => x[0] - y[0]).map((x) => x[1]);
    if (f[0] === ultimo[nome] && f.length > 1) f.push(f.shift());
    fila[nome] = f;
  }
  const livres = (lista) => lista.filter((it) => t - (usoT[chave(it)] ?? -99) >= 10);
  let pool = livres(fila[nome]);
  if (!pool.length) pool = livres(arr);
  const it = pool.length ? pool[0] : [...arr].sort((x, y) => (usoT[chave(x)] ?? -99) - (usoT[chave(y)] ?? -99))[0];
  const k = fila[nome].indexOf(it); if (k >= 0) fila[nome].splice(k, 1);
  usoT[chave(it)] = t;
  return (ultimo[nome] = it);
};

// ---------- deixas -> eventos ----------
// evento: { t, trk: A3|A4|A5, b: banco, g: dB, d: duração máx, p: pitch, lp, fo, rec: receita }
const vinheta = cues.vinheta || {};
const ZONA_ABERTURA = vinheta.abre ? INI[0] - 0.15 : -1, ZONA_FECHO = vinheta.fecha ? FIM[cues.voz.length - 1] - 0.15 : Infinity;
const noVinheta = (t) => t < ZONA_ABERTURA || t > ZONA_FECHO; // na abertura e no cartão final só soa a vinheta
if (process.argv[3] && cues.cues.some(c=>!Number.isFinite(c.t)||c.t<0||c.t>=TOTAL))
  throw Error("Deixa fora da duração do vídeo. Confira a versão do plano.");
const todas = [...cues.cues].filter((c) => !noVinheta(c.t)).sort((a, b) => a.t - b.t);
const perto = (c, f, dt) => todas.some((o) => o !== c && f(o) && Math.abs(o.t - c.t) <= dt);
const vm = (c) => (c.obs && /volume menor|bem baixo/.test(c.obs) ? -5 : c.obs && /sob a voz/.test(c.obs) ? -3 : 0);
const ev = [];
const motion = new Map();
const stereo = new Set(["A5", "A6"]);
for (const c of todas) if (c.motion?.version === 1) {
  const { pan, pitch, gainDb } = c.motion;
  if (![pan, pitch, gainDb].every(Number.isFinite) || Math.abs(pan) > 1 || pitch < 0.8 || pitch > 1.2 || gainDb < -12 || gainDb > 2)
    throw Error("Parâmetros de som inválidos: " + c.som);
  motion.set(JSON.stringify([c.t, c.som]), c.motion);
}
const add = (e) => {
  const m = motion.size && motion.get(JSON.stringify([e.t, e.rec]));
  if (m && ["A3", "A4"].includes(e.trk)) {
    e.motion = m;
    e.p = (e.p || 1) * m.pitch;
    e.g = Math.min(-10, e.g + m.gainDb);
    if (m.pan) stereo.add(e.trk);
  }
  ev.push(e);
};
const clusters = (lista, gap) => { const out = []; for (const c of lista) { const u = out[out.length - 1]; if (u && c.t - u[u.length - 1].t < gap) u.push(c); else out.push([c]); } return out; };
const familia = (c) => String(c.som).trim().split(/[\s/]+/)[0].toLowerCase();
const de = (nome) => todas.filter((c) => familia(c) === nome);

// Receitas simples: um som por deixa. Banco sem linha aqui usa PADRAO. trk A3 = foley (o que se vê acontecer), A4 = efeito, A5 = ambiência.
const PADRAO = { trk: "A4", g: -17, d: 0.8, fo: 0.3 };
const RECEITAS = {
  mola: { trk: "A4", g: -15, d: 0.9, fo: 0.35 }, quique: { trk: "A4", g: -13, d: 0.6, fo: 0.2 }, toque: { trk: "A3", g: -13, d: 0.55, fo: 0.2 },
  palma: { trk: "A4", g: -13, d: 0.3, fo: 0.1 }, passo: { trk: "A3", g: -17, d: 0.45, fo: 0.15 }, freada: { trk: "A3", g: -20, d: 0.45, fo: 0.15 },
  pano: { trk: "A3", g: -21, d: 0.6, fo: 0.2 }, apito: { trk: "A4", g: -20, d: 0.9, fo: 0.3 }, carimbo: { trk: "A4", g: -17, d: 0.5, fo: 0.2 },
  acerto: { trk: "A4", g: -23, d: 1.2, fo: 0.5 }, transicao: { trk: "A4", g: -19, d: 1.8, fo: 0.8 }, riser: { trk: "A4", g: -21, d: 2.6, fo: 0.2 },
  brilho: { trk: "A4", g: -23, d: 1.8, fo: 0.8 }, torcida: { trk: "A5", g: -22, d: 4.5, fo: 1.5 }, aplauso: { trk: "A5", g: -22, d: 4.5, fo: 1.5 },
};

// pops: no mínimo 1,4 s entre dois
let ult = -99;
for (const c of de("pop")) { if (c.t - ult < 1.4) continue; ult = c.t; add({ t: c.t, trk: "A3", b: "pop", g: -17 + vm(c), d: 0.4, rec: c.som }); }
// bips: "bip contagem" (3, 2, 1) toca todos; nos demais, só o primeiro de cada sequência e nunca junto de outro som
for (const c of de("bip").filter((c) => /contagem/.test(c.som))) add({ t: c.t, trk: "A4", b: "bip", g: -24, d: 0.2, rec: c.som });
for (const cl of clusters(de("bip").filter((c) => !/contagem/.test(c.som)), 2)) { const c = cl.find((x) => !perto(x, (o) => familia(o) !== "bip", 0.3)); if (c) add({ t: c.t, trk: "A4", b: "bip", g: -24, d: 0.2, rec: c.som }); }
// dings: no mínimo 6 s entre dois
ult = -99;
for (const c of de("ding")) { if (c.t - ult < 6) continue; ult = c.t; add({ t: c.t, trk: "A4", b: "ding", g: -24 + vm(c), d: 1.6, fo: 0.9, rec: c.som }); }
for (const c of de("ping")) { const n = +(c.som.match(/cadeia (\d)/)?.[1] || 0); add({ t: c.t, trk: "A4", b: "ping", g: -23, d: 0.7, p: [1.25, 1, 1.12, 1.26][n] || 1.25, rec: c.som }); } // "ping cadeia 1, 2, 3": sobe de tom
// erros: decrescentes dentro da sequência
for (const cl of clusters(de("erro"), 2)) cl.forEach((c, i) => add({ t: c.t, trk: "A4", b: "erro", g: -19 - Math.min(i * 2, 6), d: 0.45, fo: 0.2, rec: c.som }));
// whooshes: sequência de 3 ou mais = um sim, um não, decrescentes
for (const cl of clusters(de("whoosh"), 2)) {
  const lista = cl.length >= 3 ? cl.filter((_, i) => i % 2 === 0) : cl, grave = (c) => /grave/.test(c.som);
  lista.forEach((c, i) => add({ t: c.t, trk: "A4", b: "whoosh", g: (grave(c) ? -19 : -17) + vm(c) - i * 3, d: grave(c) ? 0.55 : 0.8, fo: 0.3, p: grave(c) ? 0.85 : 1, rec: c.som }));
}
// rebobinar: whoosh ao contrário em duas camadas
for (const c of de("rebobinar")) [[0, 1.0, -19], [0.18, 1.25, -21]].forEach(([dt, p, g]) => add({ t: c.t + dt, trk: "A4", b: "rebobinar", g, d: 0.6, fo: 0.2, p, rec: c.som }));
// demais bancos: receita simples, no máximo 2 sons iguais em qualquer janela de 2 s
const COM_REGRA = new Set(["pop", "bip", "ding", "ping", "erro", "whoosh", "rebobinar"]);
for (const nome of Object.keys(B).filter((n) => !COM_REGRA.has(n))) {
  const { trk, g, d, fo } = RECEITAS[nome] || PADRAO, feitos = [];
  for (const c of de(nome)) { if (feitos.filter((t) => c.t - t < 2).length >= 2) continue; feitos.push(c.t); add({ t: c.t, trk, b: nome, g: g + vm(c), d, fo, rec: c.som }); }
}
// vinheta: a entrada do logo e a do nome (tempos de vinheta() no build.mjs)
for (const [liga, t0, tLogo, tNome] of [[vinheta.abre, 0, 0.5, 0.95], [vinheta.fecha, FIM[cues.voz.length - 1], 0.7, 1.1]]) {
  if (!liga) continue;
  add({ t: t0 + tLogo, trk: "A4", b: "pop", g: -18, d: 0.45, fo: 0.2, rec: "vinheta: logo" });
  add({ t: t0 + tNome, trk: "A4", b: "whoosh", g: -23, d: 0.6, fo: 0.3, rec: "vinheta: nome" });
}
ev.sort((a, b) => a.t - b.t);

for (let i = ev.length - 1; i >= 0; i--) if (!B[ev[i].b]?.length) ev.splice(i, 1); // banco vazio: o evento sai
// escolhe o arquivo de cada evento (rodízio) e a variação leve: pitch ±4 %, ganho ±2 dB, início deslocado até 4 ms
for (const e of ev) {
  const it = proximo(e.b, e.t);
  e.f = it.f; e.lp = e.lp || it.lp; e.rev = it.rev; e.p = (e.p || 1) * (it.p || 1);
  if (e.motion) { e.ss = 0; continue; }
  e.p = (e.p || 1) * (1 + rnd() * 0.08);
  e.g += rnd() * 4;
  e.ss = Math.max(0, (rnd() + 0.5) * 0.004);
}

// ---------- montagem ----------
const T = fs.mkdtempSync(path.join(os.tmpdir(), "mix-"));
const FX = path.join(P, "audio"), FAIXAS = path.join(FX, "faixas");
fs.mkdirSync(FAIXAS, { recursive: true });
const run = (inputs, graph, map, out, extra = []) => {
  const gf = path.join(T, path.basename(out) + ".txt");
  fs.writeFileSync(gf, graph.join(";\n"));
  ff([...inputs, "-/filter_complex", gf, "-map", map, "-t", String(TOTAL), "-ar", "48000", ...extra, "-c:a", "pcm_s24le", out]);
};
const pad = `apad=whole_dur=${TOTAL}`;
const lay = (L) => (L === "mono" ? "channel_layouts=mono" : "channel_layouts=stereo");

// pista de SFX (uma entrada por evento)
const pista = (trk, canais) => {
  const es = ev.filter((e) => e.trk === trk);
  if (!es.length) return null;
  const inp = [], g = [];
  es.forEach((e, i) => {
    inp.push("-i", path.join(BIB, e.f));
    const ch = ["aresample=48000", `aformat=sample_fmts=fltp:${lay(canais)}`];
    if (e.ss) ch.push(`atrim=start=${e.ss.toFixed(4)}`, "asetpts=PTS-STARTPTS");
    if (e.d) ch.push(`atrim=0:${e.d}`, `afade=t=out:st=${(e.d - (e.fo || e.d * 0.4)).toFixed(3)}:d=${(e.fo || e.d * 0.4).toFixed(3)}`);
    if (e.rev) ch.splice(2, 0, "areverse");
    if (e.p !== 1) ch.push(`asetrate=${Math.round(48000 * e.p)}`, "aresample=48000");
    if (e.lp) ch.push(`lowpass=f=${e.lp}`);
    // Só expande a pista com movimento lateral. Centro preserva a soma real do kit.
    if (stereo.has(trk)) {
      const p = e.motion?.pan || 0;
      ch.push(`pan=stereo|c0=${Math.sqrt(1-Math.max(0,p)).toFixed(6)}*c0|c1=${Math.sqrt(1+Math.min(0,p)).toFixed(6)}*c0`);
    }
    ch.push(`volume=${e.g.toFixed(2)}dB`, `adelay=${Math.round(e.t * 1000)}:all=1`);
    g.push(`[${i}:a]${ch.join(",")}[s${i}]`);
  });
  g.push(`${es.map((_, i) => `[s${i}]`).join("")}amix=inputs=${es.length}:normalize=0:duration=longest,${pad}[o]`);
  const out = path.join(T, `${trk}.wav`);
  run(inp, g, "[o]", out);
  return out;
};
const a3 = pista("A3", "mono");
const a4 = pista("A4", "mono");

// A5 ambiência: leito contínuo nas cenas com lugar, fade nas trocas; torcida entra aqui (estéreo)
const AMB_G = -31; // dB sobre o arquivo (pico -3 dBTP): pós-master chega a ~ -35 dBFS
const leitos = (cues.ambiencia || []).map((f, cena) => ({ cena, f, off: 0 })).filter((l) => l.f); // "ambiencia" por cena: arquivo de biblioteca/audio
const a5 = (!leitos.length && !ev.some((e) => e.trk === "A5")) ? null : (() => {
  const inp = [], g = [], rot = [];
  let n = 0;
  leitos.forEach((l, k) => {
    const ini = INI[l.cena] - 0.4, fim = FIM[l.cena] + 0.1, len = fim - ini;
    const f = path.join(BIB, l.f), dur = probeDur(f);
    // arquivo curto demais: emenda com ele mesmo (acrossfade de 2 s) até cobrir a cena
    const reps = Math.max(1, Math.ceil((len + l.off) / (dur - 2)));
    let src;
    if (reps === 1) { inp.push("-i", f); src = `[${n}:a]`; n++; }
    else {
      for (let r = 0; r < reps; r++) { inp.push("-i", f); }
      const ent = Array.from({ length: reps }, (_, r) => `[${n + r}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo[r${k}_${r}]`);
      g.push(...ent);
      let acc = `[r${k}_0]`;
      for (let r = 1; r < reps; r++) { g.push(`${acc}[r${k}_${r}]acrossfade=d=2:c1=tri:c2=tri[x${k}_${r}]`); acc = `[x${k}_${r}]`; }
      src = acc; n += reps;
    }
    g.push(`${src}aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=${l.off}:${(l.off + len).toFixed(3)},asetpts=PTS-STARTPTS,volume=${AMB_G}dB,afade=t=in:d=1:curve=tri,afade=t=out:st=${(len - 1.4).toFixed(3)}:d=1.4:curve=tri,adelay=${Math.round(Math.max(0, ini) * 1000)}:all=1[b${k}]`);
    rot.push(`[b${k}]`);
  });
  const es = ev.filter((e) => e.trk === "A5");
  es.forEach((e, i) => {
    inp.push("-i", path.join(BIB, e.f));
    const ch = ["aresample=48000", "aformat=sample_fmts=fltp:channel_layouts=stereo", `atrim=0:${e.d}`, `afade=t=in:d=0.4`, `afade=t=out:st=${(e.d - e.fo).toFixed(3)}:d=${e.fo}`];
    if (e.p !== 1) ch.push(`asetrate=${Math.round(48000 * e.p)}`, "aresample=48000");
    ch.push(`volume=${e.g.toFixed(2)}dB`, `adelay=${Math.round(e.t * 1000)}:all=1`);
    g.push(`[${n}:a]${ch.join(",")}[t${i}]`); rot.push(`[t${i}]`); n++;
  });
  g.push(`${rot.join("")}amix=inputs=${rot.length}:normalize=0:duration=longest,${pad}[o]`);
  const out = path.join(T, "A5.wav");
  run(inp, g, "[o]", out);
  return out;
})();

// A1 voz: cenas nos tempos de sfx-cues.json, compressão leve, nível de partida -19 LUFS
const vIn = [], vG = [];
cues.voz.forEach((v, i) => { vIn.push("-i", path.join(P, v.arquivo)); vG.push(`[${i}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono,adelay=${Math.round(v.inicio * 1000)}:all=1[v${i}]`); });
vG.push(`${cues.voz.map((_, i) => `[v${i}]`).join("")}amix=inputs=${cues.voz.length}:normalize=0:duration=longest,acompressor=threshold=-24dB:ratio=3:attack=8:release=150,${pad}[o]`);
const vozRaw = path.join(T, "voz-raw.wav");
run(vIn, vG, "[o]", vozRaw);
const mv = jsonDe(ffErr(["-i", vozRaw, "-af", "loudnorm=I=-19:TP=-3:LRA=11:print_format=json", "-f", "null", "-"]));
const gVoz = Math.max(-6, Math.min(12, -19 - +mv.input_i));
const a1 = path.join(T, "A1.wav");
ff(["-i", vozRaw, "-af", `volume=${gVoz.toFixed(2)}dB,alimiter=limit=0.5:attack=5:release=120:level=0`, "-c:a", "pcm_s24le", a1]); // picos da voz em -6 dBFS já na faixa: o master não precisa limitá-la

// A6 trilha: corte extra de 3 a 4 dB em 1 a 3 kHz enquanto há voz (banda do meio com sidechain mais forte) + ducking geral de ~7 dB
const TRILHA_ARQ = process.env.SOM_TRILHA || cues.trilha || "trilha-v5-upbeat-loop-125bpm.mp3";
const TRILHA_G = +(process.env.TRILHA_G ?? -7);
const DUCK_R = +(process.env.DUCK_R ?? 3); // dB; em pausa de voz fica ~ -23 LUFS, sob a voz ~ -31
const DUCK_T = +(process.env.DUCK_T ?? 0.06);
const DUCK_REL = +(process.env.DUCK_REL ?? 700);
const a6 = path.join(T, "A6.wav");
// Opção (desligada; TRILHA_RESP_DB=5 liga): trilha +TRILHA_RESP_DB dB (padrão 5) nos respiros sem voz >= 4 s (fim_voz até fim_cena de midia/tempos.json), rampa de 0,7 s subindo e descendo.
const RESP_DB = +(process.env.TRILHA_RESP_DB ?? 0);
const respExpr = (() => {
  const tp = path.join(P, "midia", "tempos.json");
  if (!RESP_DB || !fs.existsSync(tp)) return "";
  const R = 0.7, g = (Math.pow(10, RESP_DB / 20) - 1).toFixed(5);
  const terms = require(tp).cenas.filter((c) => c.fim_cena - c.fim_voz >= 4).map((c) => { const a = c.fim_voz, b = c.fim_cena; return `min(clip((t-${a})/${R},0,1),clip((${b}-t)/${R},0,1))`; });
  return terms.length ? `volume='1+${g}*(${terms.join("+")})':eval=frame,` : "";
})();
if (probeDur(path.join(BIB, TRILHA_ARQ)) < TOTAL) console.log(`AVISO: a trilha ${TRILHA_ARQ} é mais curta que o vídeo e vai repetir com emenda seca; monte o laço com ferramentas/preparar-trilha.py`);
run(["-i", a1, "-stream_loop", "-1", "-i", path.join(BIB, TRILHA_ARQ)], [
  "[0:a]aformat=sample_fmts=fltp:channel_layouts=stereo,asplit=3[k1][k2][k3]",
  `[1:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=0:${TOTAL},volume=${TRILHA_G}dB,${respExpr}afade=t=in:d=1.5,afade=t=out:st=${TOTAL - 3}:d=3,acrossover=split=1000 3000:order=4th[lo][mid][hi]`,
  `[lo][k1]sidechaincompress=threshold=${DUCK_T}:ratio=${DUCK_R}:attack=40:release=${DUCK_REL}[lod]`,
  `[hi][k2]sidechaincompress=threshold=${DUCK_T}:ratio=${DUCK_R}:attack=40:release=${DUCK_REL}[hid]`,
  `[mid][k3]sidechaincompress=threshold=${DUCK_T}:ratio=${DUCK_R}:attack=40:release=${DUCK_REL},volume=-3.5dB[midd]`, // corte de 3,5 dB em 1 a 3 kHz: estático (o 2º estágio de sidechain na banda não aprofundou o corte nas medidas)
  `[lod][midd][hid]amix=inputs=3:normalize=0:duration=longest,${pad}[o]`,
], "[o]", a6);

// ---------- soma e master ----------
const mono2st = (i) => `[${i}:a]pan=stereo|c0=c0|c1=c0[m${i}]`;
const partes = [["A1", a1], ["A3", a3], ["A4", a4], ["A5", a5], ["A6", a6]].filter((x) => x[1]);
const sumIn = partes.flatMap((x) => ["-i", x[1]]);
const sumG = partes.map((x, i) => (stereo.has(x[0]) ? `[${i}:a]aformat=channel_layouts=stereo[m${i}]` : mono2st(i)));
sumG.push(`${partes.map((_, i) => `[m${i}]`).join("")}amix=inputs=${partes.length}:normalize=0:duration=longest,alimiter=limit=0.5:attack=2:release=50:level=0,atrim=start=0.002,asetpts=PTS-STARTPTS,${pad}[o]`); // atrim: o limitador atrasa 2 ms
const pre = path.join(T, "pre.wav");
run(sumIn, sumG, "[o]", pre);

const j = jsonDe(ffErr(["-i", pre, "-af", "loudnorm=I=-16:TP=-2:LRA=20:print_format=json", "-f", "null", "-"]));
const sobra = +j.input_tp + (-16 - +j.input_i) + 2;
if (sobra > 2) throw new Error(`pré-master I=${j.input_i} TP=${j.input_tp}: faltam ${sobra.toFixed(1)} dB de folga; reveja trilha/SFX`);
const tpLn = sobra > 0 ? Math.min(-0.1, -2 + sobra + 0.1).toFixed(2) : "-2";
const ln = `loudnorm=I=-16:TP=${tpLn}:LRA=20:measured_I=${j.input_i}:measured_TP=${j.input_tp}:measured_LRA=${j.input_lra}:measured_thresh=${j.input_thresh}:offset=${j.target_offset}:linear=true:print_format=json`;
const teto = sobra > 0 ? ",alimiter=limit=0.75:attack=1:release=60:level=0" : "";
const mixWav = path.join(FX, `mix_${VER}.wav`);
const j2 = jsonDe(ffErr(["-y", "-i", pre, "-af", `${ln}${teto},aresample=48000,${pad}`, "-t", String(TOTAL), "-c:a", "pcm_s24le", mixWav]));
if (j2.normalization_type !== "linear") throw new Error(`loudnorm caiu no modo dinâmico (pré-master I=${j.input_i} TP=${j.input_tp})`);
const G = -16 - +j.input_i; // ganho linear do master, aplicado igual às faixas para a soma delas bater com o mix

// faixas A1..A6 (nome fixo, WAV 48 kHz 24 bits, no nível do master); faixa vazia não é entregue
const nomes = { A1: "A1-voz", A3: "A3-foley", A4: "A4-sfx", A5: "A5-ambiencia", A6: "A6-trilha" };
for (const [k, f] of partes) ff(["-i", f, "-af", `volume=${G.toFixed(3)}dB`, "-ar", "48000", "-c:a", "pcm_s24le", path.join(FAIXAS, `${nomes[k]}.wav`)]);
fs.rmSync(T, { recursive: true, force: true });

// final: vídeo copiado sem re-encode + AAC; prévia leve (< 30 MB)
ff(["-i", VIDEO, "-i", mixWav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", String(TOTAL), "-movflags", "+faststart", path.join(P, "final.mp4")]);
let crf = 23, prev = path.join(__dirname, `previa-som-${VER}.mp4`);
for (;;) {
  ff(["-i", VIDEO, "-i", mixWav, "-map", "0:v:0", "-map", "1:a:0", "-vf", "scale=1280:-2", "-c:v", "libx264", "-preset", "veryfast", "-crf", String(crf), "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-t", String(TOTAL), "-movflags", "+faststart", prev]);
  if (fs.statSync(prev).size < 29e6 || crf >= 40) break;
  crf += 3;
}

// relatório: usos por arquivo, intervalos, contagem por faixa
const uso = {};
for (const e of ev) (uso[e.f] = uso[e.f] || []).push(+e.t.toFixed(2));
const rel = { video: VIDEO, total: TOTAL, deixas: cues.cues.length, eventos: ev.length, porFaixa: Object.fromEntries(["A3", "A4", "A5"].map((k) => [k, ev.filter((e) => e.trk === k).length])), arquivosDistintos: Object.keys(uso).length, gMaster: G, gVoz, preMaster: { I: j.input_i, TP: j.input_tp, LRA: j.input_lra }, usos: Object.fromEntries(Object.entries(uso).sort((a, b) => b[1].length - a[1].length)), eventosDetalhe: ev.map((e) => ({ t: +e.t.toFixed(3), faixa: e.trk, arquivo: e.f, g: +e.g.toFixed(1), p: +e.p.toFixed(3), de: e.rec, ...(e.motion ? { motion: e.motion } : {}) })) };
fs.writeFileSync(path.join(FX, "relatorio-som.json"), JSON.stringify(rel, null, 1));
console.log(`deixas ${cues.cues.length} -> eventos ${ev.length} | arquivos distintos ${rel.arquivosDistintos} | pré-master`, rel.preMaster, `| ganho master ${G.toFixed(2)} dB | ganho voz ${gVoz.toFixed(1)} dB | prévia crf ${crf}`);
const ignoradas = [...new Set(cues.cues.filter((c) => !B[familia(c)]).map((c) => c.som))];
if (ignoradas.length) console.log("SEM SOM (não há banco com esse nome em biblioteca/audio/bancos.json):", ignoradas.join(" | "));
