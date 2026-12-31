#!/usr/bin/env python3
"""Detecta trechos estaticos (quadro congelado) acima de N segundos via FFmpeg freezedetect."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

RE_START = re.compile(r"freeze_start:\s*([0-9.]+)")
RE_END = re.compile(r"freeze_end:\s*([0-9.]+)")
RE_DUR = re.compile(r"freeze_duration:\s*([0-9.]+)")


def parse_freezedetect(stderr_text: str) -> list[tuple[float, float, float]]:
    trechos: list[tuple[float, float, float]] = []
    ini: float | None = None
    fim: float | None = None
    for linha in stderr_text.splitlines():
        m_s = RE_START.search(linha)
        if m_s:
            ini = float(m_s.group(1))
            fim = None
        m_e = RE_END.search(linha)
        if m_e:
            fim = float(m_e.group(1))
        m_d = RE_DUR.search(linha)
        if m_d and ini is not None:
            dur = float(m_d.group(1))
            trechos.append((ini, fim if fim is not None else ini + dur, dur))
            ini = None
            fim = None
    return trechos


def fmt_tempo(segundos: float) -> str:
    m = int(segundos // 60)
    s = segundos - m * 60
    return f"{m:02d}:{s:05.2f}"


def autoteste() -> int:
    amostra = (
        "[freezedetect @ 0x1] lavfi.freezedetect.freeze_start: 4.200\n"
        "[freezedetect @ 0x1] lavfi.freezedetect.freeze_duration: 2.650\n"
        "[freezedetect @ 0x1] lavfi.freezedetect.freeze_end: 6.850\n"
    )
    res = parse_freezedetect(amostra)
    assert len(res) == 1 and abs(res[0][2] - 2.65) < 1e-6, f"Saida inesperada: {res}"
    print("OK    checar-parado.py autoteste")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Detecta trechos parados em motions/animacoes.")
    parser.add_argument("video", nargs="?", type=Path, help="Arquivo de video MP4")
    parser.add_argument("--max-parado", type=float, default=2.0, help="Duracao minima em segundos (padrao 2.0)")
    parser.add_argument("--ruido", default="0.002", help="Tolerancia de ruido do freezedetect (padrao 0.002)")
    parser.add_argument("--autoteste", action="store_true", help="Executa autochecagem sem FFmpeg")
    args = parser.parse_args()

    if args.autoteste:
        return autoteste()

    if not args.video:
        parser.error("Informe o caminho do video (ou --autoteste).")

    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-nostats",
        "-i",
        str(args.video),
        "-vf",
        f"freezedetect=n={args.ruido}:d={args.max_parado:.2f}",
        "-map",
        "0:v:0",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        print(f"FALHA ffmpeg freezedetect falhou: {proc.stderr.strip()[-300:]}")
        return 2

    trechos = parse_freezedetect(proc.stderr)
    if not trechos:
        print(f"OK    nenhum trecho parado >= {args.max_parado:.2f}s")
        return 0

    for ini, fim, dur in trechos:
        print(f"PARADO {fmt_tempo(ini)} -> {fmt_tempo(fim)} ({dur:.2f}s)")
    print(f"FALHA {len(trechos)} trecho(s) parado(s) >= {args.max_parado:.2f}s")
    return 1


if __name__ == "__main__":
    sys.exit(main())
