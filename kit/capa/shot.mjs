// Fotografa a capa nos formatos pedidos. Uso (dentro de <projeto>/trabalho/capa/): node shot.mjs [16x9] [9x16] [4x5] [--marca=<pasta>]
//   sem formato, gera os três: capa-16x9.png (1920x1080), capa-9x16.png (1080x1920) e capa-4x5.png (1080x1350), em ../ (trabalho/, de onde salvar.py leva para a entrega).
//   A marca é a do studio.md (linha "marca: <pasta>"). Usa o Chrome do HyperFrames, o Chrome ou o Edge da máquina; CHROME_PATH aponta outro.
import http from "node:http"; import fs from "node:fs"; import path from "node:path"; import os from "node:os";
import { execFile } from "node:child_process"; import { promisify } from "node:util"; import { fileURLToPath } from "node:url";
const AQUI = path.dirname(fileURLToPath(import.meta.url)), args = process.argv.slice(2);
const die = (m) => { console.error("ERRO: " + m); process.exit(1); };
const FORMATOS = { "16x9": [1920, 1080], "9x16": [1080, 1920], "4x5": [1080, 1350] };
const pedidos = args.filter((a) => !a.startsWith("--")); for (const p of pedidos) if (!FORMATOS[p]) die(`formato "${p}": use ${Object.keys(FORMATOS).join(", ")}`);
let raiz = AQUI; while (!fs.existsSync(path.join(raiz, "marcas", "_modelo"))) { if (path.dirname(raiz) === raiz) die("rode de dentro da pasta do studio"); raiz = path.dirname(raiz); }
const ler = (f) => (fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, "utf8")) : {});
const studio = path.join(raiz, "studio.md");
const marca = args.find((a) => a.startsWith("--marca="))?.slice(8) || (fs.existsSync(studio) && fs.readFileSync(studio, "utf8").match(/^marca:[ \t]*(\S+)/m)?.[1]) || "_modelo";
const MOD = path.join(raiz, "marcas", "_modelo"), MD = path.join(raiz, "marcas", marca); if (!fs.existsSync(MD)) die(`falta a pasta ${MD}`);
const base = ler(path.join(MOD, "tema.json")), tema = ler(path.join(MD, "tema.json")), cores = { ...base.cores, ...tema.cores };
const daMarca = (campo) => (campo(tema) ? path.join(MD, campo(tema)) : path.join(MOD, campo(base)));
const traco = (k) => k.replace(/[A-Z]/g, (c) => "-" + c.toLowerCase());
const extras = { "/logo": daMarca((t) => t.logo) }; let css = `:root{${Object.entries(cores).map(([k, v]) => `--${traco(k)}:${v}`).join(";")}}`;
for (const k of Object.keys(base.fontes)) { extras[`/fonte-${k}`] = daMarca((t) => t.fontes?.[k]); css += `@font-face{font-family:${k};font-weight:100 900;src:url(fonte-${k})}`; }
const lista = (d) => (fs.existsSync(d) ? fs.readdirSync(d).map((x) => path.join(d, x)) : []), cache = path.join(os.homedir(), ".cache/hyperframes/chrome/chrome-headless-shell");
const pf = [process.env["ProgramFiles"], process.env["ProgramFiles(x86)"], process.env.LOCALAPPDATA].filter(Boolean);
const chrome = [process.env.CHROME_PATH, ...lista(cache).flatMap(lista).flatMap((d) => [path.join(d, "chrome-headless-shell.exe"), path.join(d, "chrome-headless-shell")]),
  ...pf.flatMap((p) => [path.join(p, "Google/Chrome/Application/chrome.exe"), path.join(p, "Microsoft/Edge/Application/msedge.exe")]),
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "/usr/bin/google-chrome", "/usr/bin/chromium"].find((f) => f && fs.existsSync(f));
if (!chrome) die("não achei Chrome nem Edge; aponte um em CHROME_PATH");
const tipos = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".mjs": "text/javascript", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp", ".woff2": "font/woff2" };
const srv = http.createServer((q, s) => {
  const u = decodeURIComponent(q.url.split("?")[0]);
  if (u === "/tema.css") { s.writeHead(200, { "content-type": "text/css" }); return s.end(css); }
  const f = extras[u] || path.join(AQUI, u);
  fs.readFile(f, (e, d) => { if (e) { if (u !== "/favicon.ico") console.error(`AVISO: falta ${u}`); s.writeHead(404); return s.end(); } s.writeHead(200, { "content-type": tipos[path.extname(f).toLowerCase()] || "application/octet-stream" }); s.end(d); });
});
await new Promise((ok) => srv.listen(0, "127.0.0.1", ok));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "capa-")); // perfil e captura só desta rodada; o Chrome falha com caminho acentuado
try {
  for (const p of pedidos.length ? pedidos : Object.keys(FORMATOS)) {
    const [w, h] = FORMATOS[p], foto = path.join(tmp, `${p}.png`), saida = path.join(AQUI, "..", `capa-${p}.png`);
    await promisify(execFile)(chrome, ["--headless=new", `--user-data-dir=${path.join(tmp, "perfil-" + p)}`, "--no-first-run", "--hide-scrollbars", "--force-device-scale-factor=1", `--window-size=${w},${h}`, "--virtual-time-budget=5000", `--screenshot=${foto}`, `http://127.0.0.1:${srv.address().port}/capa.html`], { timeout: 60000 });
    fs.copyFileSync(foto, saida); console.log("ok", saida);
  }
} finally { srv.close(); fs.rmSync(tmp, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); }
