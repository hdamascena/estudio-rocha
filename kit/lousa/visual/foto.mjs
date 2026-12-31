// Foto de conferência de uma página desta pasta (folha, ensaio, teste), sem render de vídeo.
// Uso: node kit/lousa/visual/foto.mjs <pagina.html> <saida.png> [t1,t2,...] [largura x altura]
//   <pagina.html> é relativo a kit/lousa/visual/ (ou a FOTO_RAIZ). Serve kit/lousa/ em http local (a página alcança ../assets/), abre no
//   Chrome, posiciona a timeline "main" em cada t (segundos) e grava um PNG por instante (saida-<t>.png quando há mais de um).
//   Erros da página saem no terminal. Usa o puppeteer-core e o Chrome que o HyperFrames/npx já baixou; CHROME_PATH aponta outro Chrome.
import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { fileURLToPath } from "node:url";
import { createRequire } from "node:module";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = process.env.FOTO_RAIZ ? path.resolve(process.env.FOTO_RAIZ) : path.join(AQUI, ".."); // FOTO_RAIZ: servir outra pasta (ex.: a animação de um projeto)
const BASE = process.env.FOTO_RAIZ ? "" : "visual/";
const [pagina, saida, tsArg = "0", tam = "1920x1080"] = process.argv.slice(2);
if (!pagina || !saida) { console.error("uso: node foto.mjs <pagina.html> <saida.png> [t1,t2] [1920x1080]"); process.exit(1); }
const [W, H] = tam.split("x").map(Number);

// puppeteer-core e Chrome já presentes na máquina (nada é instalado aqui)
const falta = (msg) => { console.error(`ERRO: ${msg}`); process.exit(1); };
const lista = (d) => (fs.existsSync(d) ? fs.readdirSync(d).sort((a, b) => a.localeCompare(b, undefined, { numeric: true })) : []);
function acharPuppeteer() {
  try { return createRequire(path.join(process.cwd(), "x.js"))("puppeteer-core"); } catch {} // instalado no projeto
  const caches = [process.env.npm_config_cache, path.join(os.homedir(), "AppData/Local/npm-cache"), path.join(os.homedir(), ".npm")].filter(Boolean);
  for (const npx of caches.map((c) => path.join(c, "_npx"))) for (const d of lista(npx)) {
    const p = path.join(npx, d, "node_modules/puppeteer-core");
    if (fs.existsSync(p)) return createRequire(path.join(p, "package.json"))("puppeteer-core");
  }
  falta("puppeteer-core não encontrado. Rode `npx hyperframes --help` uma vez (ou `npm i puppeteer-core`) e tente de novo.");
}
function acharChrome() {
  if (process.env.CHROME_PATH) return fs.existsSync(process.env.CHROME_PATH) ? process.env.CHROME_PATH : falta(`CHROME_PATH não existe: ${process.env.CHROME_PATH}`);
  const dir = path.join(os.homedir(), ".cache/hyperframes/chrome/chrome-headless-shell");
  for (const ver of lista(dir).reverse()) for (const so of lista(path.join(dir, ver))) for (const nome of ["chrome-headless-shell.exe", "chrome-headless-shell"]) {
    const exe = path.join(dir, ver, so, nome);
    if (fs.existsSync(exe)) return exe;
  }
  falta("Chrome do HyperFrames não encontrado. Rode `npx hyperframes browser ensure` (ou defina CHROME_PATH) e tente de novo.");
}
const puppeteer = acharPuppeteer(), exe = acharChrome();

const tipos = { ".html": "text/html", ".mjs": "text/javascript", ".js": "text/javascript", ".css": "text/css", ".woff2": "font/woff2", ".png": "image/png", ".svg": "image/svg+xml", ".json": "application/json" };
const srv = http.createServer((q, r) => {
  const f = path.join(RAIZ, decodeURIComponent(q.url.split("?")[0])); if (process.env.FOTO_DEBUG) console.error(q.url, fs.existsSync(f));
  if (!f.startsWith(RAIZ) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { "Content-Type": tipos[path.extname(f)] || "application/octet-stream" }); fs.createReadStream(f).pipe(r);
}).listen(0);
const porta = srv.address().port;
const br = await puppeteer.launch({ executablePath: exe, headless: true, args: ["--allow-file-access-from-files"] });
try {
  const pg = await br.newPage();
  await pg.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  pg.on("pageerror", (e) => console.error("pageerror:", process.env.FOTO_PILHA ? e.stack : e.message));
  pg.on("console", (m) => { if (m.type() === "error") console.error("console:", m.text()); });
  const conf = !!process.env.FOTO_CONFERIR; // conferência do corpo: ?conferir=1, espera o relatório e sai com erro se houver achado
  await pg.goto(`http://127.0.0.1:${porta}/${BASE}${pagina}${conf ? "?conferir=1" : ""}`, { waitUntil: "networkidle0" });
  await pg.waitForFunction(() => !!(window.__timelines && window.__timelines.main), { timeout: 20000, polling: 100 });
  await pg.evaluate(() => document.fonts.ready);
  if (conf) { await pg.waitForFunction(() => !!window.__conferencia, { timeout: 900000, polling: 500 }); const n = await pg.evaluate(() => window.__conferencia.length); console.log(`conferência: ${n} achado(s)`); process.exitCode = n ? 2 : 0; }
  const ts = tsArg.split(",").map(Number);
  for (const t of ts) {
    await pg.evaluate((t) => { const tl = window.__timelines.main; tl.seek(t, false); }, t);
    await new Promise((ok) => setTimeout(ok, 120));
    const out = ts.length > 1 ? saida.replace(/\.png$/, `-${t}.png`) : saida;
    await pg.screenshot({ path: out });
    console.log("ok", out);
  }
} finally { await br.close(); srv.close(); }
