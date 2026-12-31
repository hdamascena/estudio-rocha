#!/usr/bin/env python3
"""Captura vídeos de referência para estudo, sem gastar token.

Uso (com o Python da pasta ferramentas, que tem faster-whisper):
  ferramentas/.venv/Scripts/python.exe ferramentas/estudar-video.py <link> [<link> ...] --tema <slug>
  ... estudar-video.py --lista links.txt --tema <slug>      # um link por linha
  ... estudar-video.py --ficha <id> <caminho-da-ficha>     # liga o vídeo à ficha de estudo
  ... estudar-video.py --indice                            # mostra o que já foi estudado

Por vídeo, em referencias/estudos/<data>-<tema>/midia/<id>/: video.mp4, captura.json (autor, data, legenda),
transcricao.txt e .json (faster-whisper medium, idioma detectado), quadros/ e folha-quadros.jpg.
Vídeo já indexado em referencias/estudos/videos-estudados.json é pulado (use --refazer). Quem lê a mídia e escreve
a ficha é a skill `estudo-de-referencia`. Só para estudo: não republique o vídeo de outra pessoa.
`--cookies-navegador chrome|edge|firefox` usa o login do navegador e só vale com o sim do usuário."""
import argparse, datetime, json, re, shutil, subprocess, sys, wave
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
ESTUDOS = BASE / "referencias" / "estudos"
INDICE = ESTUDOS / "videos-estudados.json"
YTDLP = [sys.executable, "-m", "yt_dlp"]
sys.stdout.reconfigure(encoding="utf-8")


def id_do_link(url):
    m = re.search(r"/(?:reels?|p|tv)/([\w-]+)|[?&]v=([\w-]{11})|youtu\.be/([\w-]{11})|shorts/([\w-]{11})|video/(\d+)", url)
    return next((g for g in m.groups() if g), None) if m else re.sub(r"\W+", "-", url)[-40:]


def indice():
    return json.loads(INDICE.read_text(encoding="utf-8")) if INDICE.exists() else {}


def salvar_indice(d):
    INDICE.parent.mkdir(parents=True, exist_ok=True)
    INDICE.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def rodar(cmd):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")


def transcrever(wav, destino, modelo):
    import numpy as np
    from faster_whisper import WhisperModel
    w = wave.open(str(wav))  # evita decode_audio do av (incompatível aqui)
    audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, info = WhisperModel(modelo, device="cpu", compute_type="int8").transcribe(audio, vad_filter=False, condition_on_previous_text=False)
    saida = [{"inicio": round(s.start, 1), "fim": round(s.end, 1), "texto": s.text.strip()} for s in segs]
    (destino / "transcricao.json").write_text(json.dumps({"idioma": info.language, "segmentos": saida}, ensure_ascii=False, indent=1), encoding="utf-8")
    (destino / "transcricao.txt").write_text(f"idioma: {info.language}\n" + "\n".join(f"{s['inicio']:6.1f} {s['texto']}" for s in saida), encoding="utf-8")
    return info.language


def capturar(url, pasta, modelo, cookies):
    vid = id_do_link(url)
    d = pasta / "midia" / vid
    d.mkdir(parents=True, exist_ok=True)
    cmd = [*YTDLP, "--js-runtimes", "node", "--write-info-json", "-o", d / "video.%(ext)s", "--merge-output-format", "mp4"]
    if cookies:
        cmd += ["--cookies-from-browser", cookies]
    r = rodar(cmd + [url])
    video = d / "video.mp4"
    if r.returncode or not video.exists():
        raise RuntimeError((r.stderr or r.stdout).strip().splitlines()[-1] if (r.stderr or r.stdout).strip() else "yt-dlp falhou")
    info = json.loads((d / "video.info.json").read_text(encoding="utf-8"))
    (d / "video.info.json").unlink()
    dur = float(rodar(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video]).stdout.strip() or 0)
    tem_audio = "audio" in rodar(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type", "-of", "csv=p=0", video]).stdout
    passo = max(2, round(dur / 28))  # no máximo ~28 quadros por folha
    (d / "quadros").mkdir(exist_ok=True)
    rodar(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-vf", f"fps=1/{passo},scale=360:-2", d / "quadros" / "q%02d.jpg"])
    rodar(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "1", "-i", d / "quadros" / "q%02d.jpg", "-vf", "tile=7x4", "-frames:v", "1", d / "folha-quadros.jpg"])
    idioma = None
    if tem_audio:
        wav = d / "audio.wav"
        rodar(["ffmpeg", "-loglevel", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", wav])
        idioma = transcrever(wav, d, modelo)
        wav.unlink()
    meta = {"id": vid, "url": url, "autor": info.get("uploader") or info.get("channel"), "postado": info.get("upload_date"),
            "duracao_s": round(dur, 1), "curtidas": info.get("like_count"), "legenda": info.get("description"),
            "idioma": idioma, "segundos_por_quadro": passo, "sem_audio": not tem_audio}
    (d / "captura.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    return vid, d, meta


def main():
    p = argparse.ArgumentParser()
    p.add_argument("links", nargs="*")
    p.add_argument("--lista")
    p.add_argument("--tema", default="referencias")
    p.add_argument("--pasta")
    p.add_argument("--modelo", default="medium")
    p.add_argument("--refazer", action="store_true")
    p.add_argument("--cookies-navegador", choices=["chrome", "edge", "firefox"])
    p.add_argument("--ficha", nargs=2, metavar=("ID", "CAMINHO"))
    p.add_argument("--indice", action="store_true")
    a = p.parse_args()
    idx = indice()
    if a.indice:
        for k, v in idx.items():
            print(f"{k}\t{v.get('estado')}\t{v.get('autor')}\t{v.get('postado')}\t{v.get('ficha') or '-'}")
        return
    if a.ficha:
        idx[a.ficha[0]]["ficha"] = a.ficha[1]
        salvar_indice(idx)
        return
    links = a.links + ([l.strip() for l in Path(a.lista).read_text(encoding="utf-8").splitlines() if l.strip()] if a.lista else [])
    pasta = Path(a.pasta).resolve() if a.pasta else ESTUDOS / f"{datetime.date.today():%Y-%m-%d}-{a.tema}"
    for url in dict.fromkeys(links):  # tira link repetido na própria lista
        vid = id_do_link(url)
        if vid in idx and idx[vid].get("estado") == "ok" and not a.refazer:
            print(f"JÁ ESTUDADO {vid}: ficha {idx[vid].get('ficha') or 'sem ficha'} (use --refazer)")
            continue
        try:
            vid, d, meta = capturar(url, pasta, a.modelo, a.cookies_navegador)
            idx[vid] = {**meta, "estado": "ok", "pasta": str(d.relative_to(BASE)), "ficha": idx.get(vid, {}).get("ficha"), "legenda": None}
            print(f"OK {vid}: {meta['duracao_s']} s, idioma {meta['idioma']}, {d}")
        except Exception as e:
            idx[vid] = {"url": url, "estado": f"falhou: {e}"}
            print(f"FALHOU {vid}: {e}")
        salvar_indice(idx)


if __name__ == "__main__":
    main()
