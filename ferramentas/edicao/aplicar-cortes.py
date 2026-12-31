#!/usr/bin/env python3
"""Aplica cortes_vNN.json via FFmpeg com sincronia exata entre tela e camera.

Padrao do studio (perfil-edicao.md):
- 1080p 30 fps (ou resolucao original com --manter-resolucao)
- Audio normalizado para -16 LUFS, true peak <= -2 dBTP, AAC 48 kHz
- Opcionalmente aplica exatamente o mesmo cortes.json a --camera (--saida-camera)
- Opcionalmente remapeia transcricao-palavras.json para SRT no tempo do corte
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def carregar_cortes(caminho: Path) -> list[tuple[float, float]]:
    dados = json.loads(caminho.read_text(encoding="utf-8"))
    if isinstance(dados, dict):
        for chave in ("cortes", "segments", "cuts"):
            if isinstance(dados.get(chave), list):
                dados = dados[chave]
                break
    if not isinstance(dados, list):
        raise ValueError("cortes.json deve conter uma lista de segmentos.")
    lista: list[tuple[float, float]] = []
    for seg in dados:
        ini = seg.get("inicio") if "inicio" in seg else seg.get("start")
        fim = seg.get("fim") if "fim" in seg else seg.get("end")
        if ini is None or fim is None:
            continue
        a, b = float(ini), float(fim)
        if b > a:
            lista.append((a, b))
    if not lista:
        raise ValueError("Nenhum segmento valido encontrado em cortes.json.")
    return lista


def montar_filtro(
    cortes: list[tuple[float, float]],
    com_audio: bool,
    normalizar: bool,
    manter_resolucao: bool,
) -> tuple[str, list[str]]:
    partes: list[str] = []
    entradas_concat: list[str] = []
    for idx, (ini, fim) in enumerate(cortes):
        v_chain = f"[0:v]trim=start={ini:.3f}:end={fim:.3f},setpts=PTS-STARTPTS"
        if not manter_resolucao:
            v_chain += ",fps=30,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2"
        partes.append(f"{v_chain}[v{idx}]")
        if com_audio:
            partes.append(f"[0:a]atrim=start={ini:.3f}:end={fim:.3f},asetpts=PTS-STARTPTS[a{idx}]")
            entradas_concat.append(f"[v{idx}][a{idx}]")
        else:
            entradas_concat.append(f"[v{idx}]")

    n = len(cortes)
    if com_audio:
        partes.append(f"{''.join(entradas_concat)}concat=n={n}:v=1:a=1[vout][araw]")
        if normalizar:
            partes.append("[araw]highpass=f=80,loudnorm=I=-16:TP=-2:LRA=11[aout]")
            map_args = ["-map", "[vout]", "-map", "[aout]"]
        else:
            map_args = ["-map", "[vout]", "-map", "[araw]"]
    else:
        partes.append(f"{''.join(entradas_concat)}concat=n={n}:v=1:a=0[vout]")
        map_args = ["-map", "[vout]"]

    return ";".join(partes), map_args


def fmt_srt(seg: float) -> str:
    ms = max(0, int(round(seg * 1000)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def gerar_srt_remapeado(
    cortes: list[tuple[float, float]],
    transcricao_path: Path,
    srt_saida: Path,
    max_palavras: int = 8,
) -> int:
    dados = json.loads(transcricao_path.read_text(encoding="utf-8"))
    palavras: list[dict[str, float | str]] = []
    lista_segs = dados if isinstance(dados, list) else (
        dados.get("segments") if isinstance(dados, dict) and isinstance(dados.get("segments"), list) else None
    )
    if lista_segs is not None:
        for seg in lista_segs:
            if isinstance(seg, dict) and isinstance(seg.get("words"), list):
                for w in seg["words"]:
                    palavras.append({
                        "w": str(w.get("w") or w.get("word", "")).strip(),
                        "s": float(w.get("s") if "s" in w else w["start"]),
                        "e": float(w.get("e") if "e" in w else w["end"]),
                    })
    elif isinstance(dados, dict) and isinstance(dados.get("words"), list):
        for w in dados["words"]:
            palavras.append(
                {
                    "w": str(w.get("w") or w.get("word", "")).strip(),
                    "s": float(w.get("s") if "s" in w else w["start"]),
                    "e": float(w.get("e") if "e" in w else w["end"]),
                }
            )

    blocos: list[tuple[float, float, str]] = []
    offset = 0.0
    for ini, fim in cortes:
        p_seg = [p for p in palavras if float(p["e"]) > ini and float(p["s"]) < fim and p["w"]]
        buf: list[dict[str, float | str]] = []
        for p in p_seg:
            buf.append(p)
            termina_frase = str(p["w"]).endswith((".", "?", "!"))
            if len(buf) >= max_palavras or termina_frase:
                b_ini = max(0.0, float(buf[0]["s"]) - ini) + offset
                b_fim = min(fim - ini, float(buf[-1]["e"]) - ini) + offset
                if b_fim - b_ini >= 0.30:
                    blocos.append((b_ini, b_fim, " ".join(str(x["w"]) for x in buf)))
                buf = []
        if buf:
            b_ini = max(0.0, float(buf[0]["s"]) - ini) + offset
            b_fim = min(fim - ini, float(buf[-1]["e"]) - ini) + offset
            if b_fim - b_ini >= 0.15:
                blocos.append((b_ini, b_fim, " ".join(str(x["w"]) for x in buf)))
        offset += fim - ini

    linhas: list[str] = []
    for idx, (a, b, texto) in enumerate(blocos, start=1):
        linhas.append(f"{idx}\n{fmt_srt(a)} --> {fmt_srt(b)}\n{texto}\n")
    srt_saida.write_text("\n".join(linhas), encoding="utf-8")
    return len(blocos)


def executar_ffmpeg(
    video: Path,
    saida: Path,
    cortes: list[tuple[float, float]],
    com_audio: bool,
    normalizar: bool,
    manter_resolucao: bool,
    crf: int,
) -> None:
    if saida.resolve() == video.resolve():
        raise ValueError(f"Saída não pode sobrescrever o vídeo original: {video}")
    filtro, map_args = montar_filtro(cortes, com_audio, normalizar, manter_resolucao)
    saida.parent.mkdir(parents=True, exist_ok=True)
    fd, filtro_path = tempfile.mkstemp(prefix="aplicar-cortes-", suffix=".txt")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(filtro)
        cmd = [
            "ffmpeg",
            "-y",
            "-v",
            "error",
            "-i",
            str(video),
            "-/filter_complex",
            filtro_path,
            *map_args,
            "-c:v",
            "libx264",
            "-preset",
            "veryfast",
            "-crf",
            str(crf),
            "-pix_fmt",
            "yuv420p",
        ]
        if com_audio:
            cmd.extend(["-c:a", "aac", "-ar", "48000", "-b:a", "192k"])
        else:
            cmd.append("-an")
        cmd.extend(["-movflags", "+faststart", str(saida)])
        subprocess.run(cmd, check=True)
    finally:
        try:
            os.unlink(filtro_path)
        except OSError:
            pass


def autoteste() -> int:
    cortes = [(1.0, 3.5), (5.0, 8.0)]
    filtro, maps = montar_filtro(cortes, com_audio=True, normalizar=True, manter_resolucao=False)
    assert "loudnorm=I=-16:TP=-2:LRA=11" in filtro
    assert "concat=n=2:v=1:a=1" in filtro
    assert maps == ["-map", "[vout]", "-map", "[aout]"]
    assert fmt_srt(65.432) == "00:01:05,432"
    print("OK    aplicar-cortes.py autoteste")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Aplica cortes.json via FFmpeg (-16 LUFS) com sincronia de camera.")
    parser.add_argument("-v", "--video", type=Path, help="Video principal (ou gravacao de tela)")
    parser.add_argument("-c", "--cortes", type=Path, help="Arquivo cortes_vNN.json")
    parser.add_argument("-o", "--saida", type=Path, help="MP4 de saida do video principal")
    parser.add_argument("--camera", type=Path, help="Video de camera separada (recebe exatamente os mesmos cortes)")
    parser.add_argument("--saida-camera", type=Path, help="MP4 de saida da camera separada (mudo por padrao)")
    parser.add_argument("--sem-normalizar", action="store_true", help="Nao aplicar loudnorm -16 LUFS no video principal")
    parser.add_argument("--mudo", action="store_true", help="Gerar video principal sem faixa de audio")
    parser.add_argument("--manter-resolucao", action="store_true", help="Manter resolucao e fps originais")
    parser.add_argument("--crf", type=int, default=18, help="CRF H.264 (padrao 18)")
    parser.add_argument("--transcricao", type=Path, help="transcricao-palavras.json para gerar SRT remapeado")
    parser.add_argument("--srt", type=Path, help="Caminho de saida do SRT remapeado")
    parser.add_argument("--autoteste", action="store_true", help="Executa autochecagem sem FFmpeg")
    args = parser.parse_args()

    if args.autoteste:
        return autoteste()

    if not args.video or not args.cortes or not args.saida:
        parser.error("Informe --video, --cortes e --saida (ou --autoteste).")

    cortes = carregar_cortes(args.cortes)
    dur_final = sum(b - a for a, b in cortes)

    executar_ffmpeg(
        args.video,
        args.saida,
        cortes,
        com_audio=not args.mudo,
        normalizar=not args.sem_normalizar,
        manter_resolucao=args.manter_resolucao,
        crf=args.crf,
    )
    print(f"OK    corte principal salvo em {args.saida} ({len(cortes)} trechos, {dur_final:.1f}s)")

    if args.camera:
        dest_cam = args.saida_camera or args.saida.with_name(f"{args.saida.stem}_cam.mp4")
        executar_ffmpeg(
            args.camera,
            dest_cam,
            cortes,
            com_audio=False,
            normalizar=False,
            manter_resolucao=args.manter_resolucao,
            crf=args.crf,
        )
        print(f"OK    camera sincronizada salva em {dest_cam}")

    if args.transcricao and args.srt:
        qtd = gerar_srt_remapeado(cortes, args.transcricao, args.srt)
        print(f"OK    SRT remapeado salvo em {args.srt} ({qtd} legendas)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
