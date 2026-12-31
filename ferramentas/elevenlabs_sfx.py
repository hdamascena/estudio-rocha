"""Efeitos sonoros grátis da biblioteca pública da ElevenLabs (elevenlabs.io/sound-effects).

Pesquisar e baixar não gasta crédito nem usa a chave: é a biblioteca de efeitos que a ElevenLabs e os usuários
compartilham. Uso comercial sem atribuição vale para o plano pago (confira os termos do seu plano); a origem de cada
som fica anotada em biblioteca/audio/creditos.txt mesmo assim.

Uso:
  python ferramentas/elevenlabs_sfx.py buscar "door knock" [--n 10]
      lista id, categoria, quantas vezes foi baixado e a descrição (em inglês: pesquise em inglês)
  python ferramentas/elevenlabs_sfx.py ouvir <id> <pasta>
      baixa só para ouvir (não entra na biblioteca); sempre o original limpo, nunca a prévia (tem voz "Eleven Labs" por cima)
  python ferramentas/elevenlabs_sfx.py salvar <id> <nome>
      baixa, apara o silêncio, normaliza o pico a -3 dBTP, salva em biblioteca/audio/sfx-el-<nome>.mp3
      (por ferramentas/salvar.py, que não duplica nem substitui) e anota a origem em creditos.txt
Antes de buscar fora, confira a biblioteca do studio (biblioteca/README.md).
"""
import datetime, json, re, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
API = "https://api.elevenlabs.io/v1/shared-sound-generations"
BASE = Path(__file__).resolve().parents[1]


ULTIMA = Path(tempfile.gettempdir()) / "elevenlabs-sfx-busca.json"  # resultados da última busca (texto e prévia)


def buscar(termos: str, n: int) -> list[dict]:
    url = f"{API}?{urllib.parse.urlencode({'search': termos, 'page_size': n})}"
    with urllib.request.urlopen(url, timeout=30) as r:
        achados = json.loads(r.read().decode("utf-8")).get("shared_sound_generations", [])
    guardados = json.loads(ULTIMA.read_text(encoding="utf8")) if ULTIMA.exists() else {}
    guardados.update({s["generation_id"]: {"text": s["text"], "preview_url": s.get("preview_url")} for s in achados})
    ULTIMA.write_text(json.dumps(guardados, ensure_ascii=False), encoding="utf8")
    return achados


def da_busca(sid: str) -> dict:
    guardados = json.loads(ULTIMA.read_text(encoding="utf8")) if ULTIMA.exists() else {}
    return guardados.get(sid, {})


def baixar(sid: str, destino: Path) -> Path:
    """Baixa o som original pela rota /audio (opus, limpo). NUNCA pela prévia pública: ela traz uma voz dizendo
    "Eleven Labs" por cima. A rota limita pedidos (429): repete com espera."""
    if not re.fullmatch(r"[A-Za-z0-9]{10,40}", sid):
        sys.exit(f"id inválido: {sid!r}")
    status, ctype, conteudo = None, "", b""
    for espera in (0, 4, 8, 15, 30, 60):
        time.sleep(espera)
        try:
            with urllib.request.urlopen(f"{API}/{sid}/audio", timeout=60) as r:
                status = r.status
                ctype = r.headers.get("content-type", "")
                conteudo = r.read()
                break
        except urllib.error.HTTPError as e:
            status = e.code
            if e.code != 429:
                break
    if status != 200 or len(conteudo) < 500 or ctype.startswith(("text/html", "application/json")):
        sys.exit(f"não consegui baixar {sid} ({status or '?'}); a ElevenLabs pode estar limitando pedidos, tente de novo mais tarde")
    bruto = destino / f"{sid}.bruto"
    bruto.write_bytes(conteudo)
    return bruto


def padronizar(bruto: Path, saida: Path) -> None:
    """Apara silêncio do começo e do fim e leva o pico a -3 dBTP (padrão da biblioteca)."""
    # detection=peak: a detecção padrão (rms) cortava o fim de sons curtos com pausa interna
    corte = "silenceremove=start_periods=1:start_threshold=-50dB:detection=peak"
    apara = f"{corte},areverse,{corte},areverse"
    med = subprocess.run(["ffmpeg", "-v", "info", "-i", str(bruto), "-af", apara + ",volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf8", errors="replace").stderr
    pico = re.search(r"max_volume: (-?[\d.]+) dB", med)
    if not pico:
        sys.exit(f"não consegui medir o volume de {bruto.name}")
    ganho = -3.7 - float(pico.group(1))  # o MP3 sobe uns 0,7 dB no pico: mira -3,7 para ficar perto de -3
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", f"{apara},volume={ganho:.2f}dB",
                    "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "192k", str(saida)], check=True)


def main() -> None:
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "buscar":
        n = int(a[a.index("--n") + 1]) if "--n" in a else 10
        for s in buscar(a[1], n):
            print(f"{s['generation_id']}  {s.get('category') or '-':<10} {s.get('purchased_count', 0):>6}x  {s['text'][:110]}")
    elif len(a) == 3 and a[0] == "ouvir":
        pasta = Path(a[2]); pasta.mkdir(parents=True, exist_ok=True)
        bruto = baixar(a[1], pasta)
        padronizar(bruto, pasta / f"{a[1]}.mp3"); bruto.unlink()
        print(f"para ouvir: {pasta / (a[1] + '.mp3')}")
    elif len(a) == 3 and a[0] == "salvar":
        sid, nome = a[1], re.sub(r"[^a-z0-9-]", "-", a[2].lower()).strip("-")
        with tempfile.TemporaryDirectory(dir=BASE / "ferramentas") as tmp:  # dentro da base: salvar.py só aceita caminhos sob ela
            bruto = baixar(sid, Path(tmp))
            mp3 = Path(tmp) / f"sfx-el-{nome}.mp3"
            padronizar(bruto, mp3)
            r = subprocess.run([sys.executable, str(BASE / "ferramentas" / "salvar.py"), str(mp3),
                                f"biblioteca/audio/sfx-el-{nome}.mp3"], cwd=BASE, capture_output=True, text=True, encoding="utf8")
            saida = (r.stdout or "").strip()
            print(saida or (r.stderr or "").strip())
            if r.returncode:
                sys.exit(r.returncode)
        if saida.startswith("já na biblioteca:"):
            print("som já existia na biblioteca: creditos.txt não foi duplicado")
            return
        m = re.search(r"SALVO na biblioteca:\s*(\S+)", saida)
        nome_final = Path(m.group(1)).name if m else f"sfx-el-{nome}.mp3"
        texto = da_busca(sid).get("text", "")
        with (BASE / "biblioteca" / "audio" / "creditos.txt").open("a", encoding="utf8") as f:
            f.write(f"- {nome_final}: \"{texto[:160]}\" - biblioteca pública de efeitos da ElevenLabs "
                    f"(shared sound generation {sid}), royalty free, uso comercial sem atribuição no plano pago "
                    f"- {API}/{sid}/audio. Aparado, pico -3 dBTP. Baixado em {datetime.date.today()}.\n")
        print("origem anotada em biblioteca/audio/creditos.txt; descreva a linha DESCREVER em biblioteca/README.md")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
