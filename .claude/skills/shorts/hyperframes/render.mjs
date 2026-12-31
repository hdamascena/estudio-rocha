#!/usr/bin/env node
/**
 * Short vertical com legenda animada, gancho e barra de progresso, renderizado com HyperFrames.
 * Substitui o antigo render.mjs do Remotion; mesma entrada, mesma saída (short_NN.mp4, 1080x1920, 30 fps).
 *
 * Uso:
 *   node render.mjs --segments snapped_segments.json --reframe reframe.json \
 *     --captions transcript_cleaned.json --clips-dir clips/ --output-dir render/ \
 *     [--style bold|bounce|clean] [--only 1,3]
 *
 * Por short, monta <output-dir>/projetos/short_NN/ (index.html + assets/) e roda
 * `npx hyperframes render`. O projeto fica no disco: dá para abrir no preview e ajustar.
 * Versão do HyperFrames fixa (lição da casa); troque com HF_VERSION=x.y.z.
 */
import fs from "fs";
import path from "path";
import { spawnSync } from "child_process";
import { fileURLToPath } from "url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const HF_VERSION = process.env.HF_VERSION || "0.10.10";
const FPS = 30, W = 1080, H = 1920;

const args = {};
for (let i = 2; i < process.argv.length; i += 2) args[process.argv[i].replace(/^--/, "")] = process.argv[i + 1];
const log = (o) => console.log(JSON.stringify(o));

// Estilos: espelham references/caption-styles.md.
const STYLES = {
  bold: { family: "SH Montserrat", weight: 800, size: 72, upper: true, combine: 800,
    shadow: "3px 3px 0 #000, -3px -3px 0 #000, 3px -3px 0 #000, -3px 3px 0 #000", base: "#FFFFFF", active: "#FFD700",
    spring: { damping: 12, stiffness: 200 }, left: 40, gap: 12, lh: 1.1 },
  bounce: { family: "SH Bangers", weight: 400, size: 84, upper: true, combine: 600,
    shadow: "4px 4px 0 #000, -4px -4px 0 #000, 4px -4px 0 #000, -4px 4px 0 #000",
    colors: ["#00FFFF", "#FF00FF", "#00FF00", "#FFFF00", "#FF6600", "#FF0066"],
    spring: { damping: 8, stiffness: 180 }, left: 40, gap: 21, lh: 1.0 },
  clean: { family: "SH Inter", weight: 700, size: 56, upper: false, combine: 1500,
    shadow: "2px 2px 8px rgba(0,0,0,0.6)", base: "#FFFFFF", active: "#E0E0E0", left: 60, gap: 8, lh: 1.3 },
};

// Equivalente do createTikTokStyleCaptions: palavras dentro da janela, a contar do início da página, ficam juntas.
function makePages(captions, combineMs) {
  const pages = [];
  for (const c of captions) {
    const text = String(c.text).trim();
    if (!text) continue;
    const tok = { text, fromMs: c.startMs, toMs: c.endMs };
    const cur = pages[pages.length - 1];
    // Sem espaço na frente (o faster-whisper marca o início de cada palavra): continua a palavra anterior ("don" + "'t").
    if (cur && !/^\s/.test(c.text)) { const last = cur.tokens[cur.tokens.length - 1]; last.text += text; last.toMs = tok.toMs; }
    else if (cur && tok.fromMs - cur.startMs < combineMs) cur.tokens.push(tok);
    else pages.push({ startMs: tok.fromMs, tokens: [tok] });
  }
  for (const p of pages) p.endMs = Math.max(...p.tokens.map((t) => t.toMs));
  return pages;
}

const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const sec = (ms) => +(ms / 1000).toFixed(3);

function buildHtml({ style, st, captions, crop, cropKeyframes, srcW, srcH, hook1, hook2, durationSec }) {
  const N = Math.round(durationSec * FPS);
  const rootDur = +((N - 0.5) / FPS).toFixed(4); // lição da casa: (N - 0,5) / fps
  const fit = (s, d) => +Math.min(d, rootDur - s).toFixed(3);

  const scale = W / crop.w;
  const scaledW = srcW * scale, scaledH = srcH * scale;
  const framed = scaledH < H; // tela gravada: vídeo na zona de conteúdo, abaixo do gancho
  const winTop = framed ? 200 : 0, winH = framed ? scaledH : H;

  const groups = [], tw = [];
  const ease = (s) => `sp(${s.damping},${s.stiffness})`;
  makePages(captions, st.combine).forEach((p, i) => {
    const s = sec(p.startMs);
    if (s >= rootDur) return;
    const d = fit(s, Math.max(0.1, sec(p.endMs - p.startMs)));
    const id = `cap${i}`;
    const words = p.tokens.map((t, j) => {
      const wid = `${id}w${j}`;
      const label = esc(st.upper ? t.text.toUpperCase() : t.text);
      const color = style === "bounce" ? st.colors[i % st.colors.length] : st.base;
      if (style !== "bounce") {
        tw.push(`tl.set("#${wid}",{color:"${st.active}"},${sec(t.fromMs)});tl.set("#${wid}",{color:"${st.base}"},${sec(t.toMs)});`);
      }
      return `<span id="${wid}" class="w" style="color:${color}">${label}</span>`;
    }).join("");
    groups.push(`<div id="${id}" class="clip cap" data-start="${s}" data-duration="${d}" data-track-index="3"><div id="${id}i" class="capi">${words}</div></div>`);
    const base = "immediateRender:false,lazy:false";
    if (style === "bold") tw.push(`tl.fromTo("#${id}i",{scale:0},{scale:1,duration:1,ease:${ease(st.spring)},${base}},${s});`);
    if (style === "bounce") tw.push(`tl.fromTo("#${id}i",{scale:0.7},{scale:1,duration:1,ease:${ease(st.spring)},${base}},${s});`);
    if (style === "clean") tw.push(`tl.fromTo("#${id}i",{opacity:0},{opacity:1,duration:${6 / FPS},ease:"none",${base}},${s});`);
  });

  // Gancho: de 0,3 s a 3,5 s, pop-in em mola e saída suave de 3,0 a 3,5 s.
  let hook = "";
  if ((hook1 || hook2) && rootDur > 0.4) {
    const hd = fit(0.3, 3.2);
    hook = `<div id="hook" class="clip" data-start="0.3" data-duration="${hd}" data-track-index="4"><div id="hooki">` +
      (hook1 ? `<div class="h1">${esc(hook1)}</div>` : "") + (hook2 ? `<div class="h2">${esc(hook2)}</div>` : "") + `</div></div>`;
    tw.push(`tl.fromTo("#hooki",{scale:0,opacity:1},{scale:1,duration:1,ease:sp(14,200),immediateRender:false,lazy:false},0.3);`);
    if (hd > 2.7) tw.push(`tl.fromTo("#hooki",{opacity:1},{opacity:0,duration:0.5,ease:"none",immediateRender:false,lazy:false},3.0);`);
  }

  // Recorte: posição X fixa ou animada (cursor tracking), interpolação linear entre keyframes.
  const y = (-crop.y * scale).toFixed(2);
  const px = (x) => (-x * scale).toFixed(2);
  const kf = cropKeyframes || []; // o último keyframe pode cair logo após o fim: não descartar
  let pan;
  if (kf.length >= 2) {
    pan = `tl.set("#pan",{x:${px(kf[0].x)},y:${y}},0);` + kf.slice(1).filter((k, i) => kf[i].t < rootDur).map((k, i) =>
      `tl.fromTo("#pan",{x:${px(kf[i].x)}},{x:${px(k.x)},duration:${Math.max(0.01, k.t - kf[i].t).toFixed(3)},ease:"none",immediateRender:false,lazy:false},${kf[i].t});`).join("");
  } else {
    pan = `tl.set("#pan",{x:${px(crop.x)},y:${y}},0);`;
  }

  // Barra de progresso, de 0 a 100% ao longo do short.
  tw.push(`tl.fromTo("#barf",{scaleX:0},{scaleX:1,duration:${rootDur},ease:"none",immediateRender:false,lazy:false},0);`);

  return `<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=${W}, height=${H}" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
@font-face{font-family:'SH Montserrat';src:url('assets/fonts/Montserrat-Bold.ttf') format('truetype');font-weight:800}
@font-face{font-family:'SH Bangers';src:url('assets/fonts/Bangers-Regular.ttf') format('truetype');font-weight:400}
@font-face{font-family:'SH Inter';src:url('assets/fonts/Inter-Bold.ttf') format('truetype');font-weight:700}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;overflow:hidden;background:#000}
#root{position:absolute;inset:0;background:#000}
#win{position:absolute;left:0;top:${winTop}px;width:${W}px;height:${winH}px;overflow:hidden}
#pan{position:absolute;left:0;top:0;width:${scaledW.toFixed(2)}px;height:${scaledH.toFixed(2)}px}
#vid{position:absolute;left:0;top:0;width:${scaledW.toFixed(2)}px;height:${scaledH.toFixed(2)}px}
.cap{position:absolute;bottom:350px;left:${st.left}px;right:${st.left}px;overflow:visible}
.capi{display:flex;justify-content:center;align-items:center;flex-wrap:wrap;gap:${st.gap}px}
.w{font-family:'${st.family}',sans-serif;font-weight:${st.weight};font-size:${st.size}px;line-height:${st.lh};text-align:center;text-shadow:${st.shadow}}
#hook{position:absolute;top:40px;left:40px;right:40px}
#hooki{display:flex;flex-direction:column;align-items:center;gap:8px}
.h1{font-family:'SH Montserrat',sans-serif;font-weight:800;font-size:48px;line-height:1.2;color:#fff;text-align:center;text-shadow:3px 3px 0 #000,-3px -3px 0 #000,3px -3px 0 #000,-3px 3px 0 #000}
.h2{font-family:'SH Inter',sans-serif;font-weight:700;font-size:28px;line-height:1.3;color:#00BFFF;text-align:center;text-shadow:2px 2px 0 #000}
#bar{position:absolute;left:0;bottom:0;width:${W}px;height:4px;background:rgba(255,255,255,0.2)}
#barf{width:${W}px;height:4px;background:#fff;transform-origin:left center}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="${rootDur}" data-width="${W}" data-height="${H}">
<div id="win"><div id="pan"><video id="vid" class="clip" src="assets/clip.mp4" data-start="0" data-duration="${rootDur}" data-track-index="0" data-has-audio="true" playsinline></video></div></div>
${groups.join("\n")}
${hook}
<div id="bar" class="clip" data-start="0" data-duration="${rootDur}" data-track-index="5"><div id="barf"></div></div>
</div>
<script>
// Mola amortecida (mesma fórmula da spring do Remotion) usada como ease: depende só do tempo, logo é determinística.
function sp(damping, stiffness) {
  var w0 = Math.sqrt(stiffness), z = damping / (2 * Math.sqrt(stiffness));
  return function (t) {
    if (t <= 0) return 0;
    if (t > 1) t = 1;
    var wd = w0 * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + (z * w0 / wd) * Math.sin(wd * t));
  };
}
var tl = gsap.timeline({ paused: true });
${pan}
${tw.join("\n")}
window.__timelines["main"] = tl;
</script>
</body>
</html>
`;
}

const run = (cmd) => spawnSync(cmd, { shell: true, stdio: "inherit" }).status === 0;

function main() {
  const { segments: segP, reframe: refP, captions: capP, "clips-dir": clipsDir } = args;
  const style = args.style || "bold";
  const outDir = path.resolve(args["output-dir"] || "render");
  if (!segP || !refP || !capP || !clipsDir || !STYLES[style]) {
    console.error(JSON.stringify({ error: "Argumentos faltando ou estilo inválido", usage: "node render.mjs --segments F --reframe F --captions F --clips-dir D [--style bold|bounce|clean] [--output-dir D] [--only 1,3]" }));
    process.exit(1);
  }
  const segments = JSON.parse(fs.readFileSync(segP, "utf-8")).segments;
  const reframeData = JSON.parse(fs.readFileSync(refP, "utf-8"));
  const allCaptions = JSON.parse(fs.readFileSync(capP, "utf-8")).captions;
  const only = args.only ? args.only.split(",").map(Number) : null;
  fs.mkdirSync(outDir, { recursive: true });
  const results = [];

  segments.forEach((seg, i) => {
    const segId = seg.id ?? i + 1;
    if (only && !only.includes(Number(segId))) return;
    const nn = String(segId).padStart(2, "0");
    const clipName = `clip_${nn}.mp4`;
    const clipPath = path.resolve(clipsDir, clipName);
    const output = path.join(outDir, `short_${nn}.mp4`);
    if (!fs.existsSync(clipPath)) { console.error(JSON.stringify({ error: `Clip not found: ${clipPath}` })); return; }

    const rf = reframeData.clips?.[clipName] || {};
    if (!rf.crop) console.error(JSON.stringify({ warning: `Sem reframe para ${clipName}, usando recorte central 9:16 de 1920x1080` }));
    const crop = rf.crop || { x: 0, y: 0, w: 607, h: 1080 };
    const [srcW, srcH] = (rf.source_resolution || "1920x1080").split("x").map(Number);
    const a = seg.start * 1000, b = seg.end * 1000;
    const captions = allCaptions.filter((c) => c.startMs >= a && c.endMs <= b).map((c) => ({ text: c.text, startMs: c.startMs - a, endMs: c.endMs - a }));
    const durationSec = seg.end - seg.start;

    const proj = path.join(outDir, "projetos", `short_${nn}`);
    fs.mkdirSync(path.join(proj, "assets", "fonts"), { recursive: true });
    for (const f of fs.readdirSync(path.join(HERE, "fonts"))) {
      if (f.endsWith(".ttf")) fs.copyFileSync(path.join(HERE, "fonts", f), path.join(proj, "assets", "fonts", f));
    }
    const dest = path.join(proj, "assets", "clip.mp4");
    try { fs.rmSync(dest, { force: true }); fs.linkSync(clipPath, dest); } catch { fs.copyFileSync(clipPath, dest); }
    fs.writeFileSync(path.join(proj, "hyperframes.json"), JSON.stringify({ paths: { blocks: "compositions", components: "compositions/components", assets: "assets" } }, null, 2));
    fs.writeFileSync(path.join(proj, "index.html"), buildHtml({
      style, st: STYLES[style], captions, crop, cropKeyframes: rf.crop_keyframes || [], srcW, srcH,
      hook1: seg.hook_line1 || "", hook2: seg.hook_line2 || "", durationSec,
    }));

    const hf = `npx --yes hyperframes@${HF_VERSION}`;
    log({ action: "render", segment: i + 1, total: segments.length, duration: `${durationSec.toFixed(1)}s`, status: "starting" });
    const t0 = Date.now();
    run(`${hf} check "${proj}"`); // só informa; erro de contrato aparece no log
    let ok = false;
    for (let attempt = 1; attempt <= 2 && !ok; attempt++) {
      ok = run(`${hf} render "${proj}" -o "${output}" --fps ${FPS} --crf 18 --quiet`) && fs.existsSync(output);
      if (!ok && attempt < 2) log({ action: "render", segment: i + 1, status: "retrying" });
    }
    const r = ok
      ? { action: "render", segment: i + 1, output, duration: `${durationSec.toFixed(1)}s`, render_time_sec: ((Date.now() - t0) / 1000).toFixed(1), file_size_mb: (fs.statSync(output).size / 1048576).toFixed(1), status: "complete" }
      : { action: "render", segment: i + 1, output, status: "failed" };
    results.push(r);
    log(r);
  });
  log({ action: "render_complete", segments_rendered: results.filter((r) => r.status === "complete").length, total_segments: segments.length, output_dir: outDir, results });
}
main();
