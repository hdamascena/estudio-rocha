"""Mede um short pelas 4 coisas que separam vídeo que trava de vídeo que estoura (guia: formatos-redes/referencias/short-viral.md).

  ferramentas/.venv/Scripts/python.exe ferramentas/medir-short.py meu.mp4 [--ref estourou.mp4 ...] [--json saida.json]

Mede, com a mesma régua em todos os vídeos (o que vale é a comparação com a referência):
  1. ritmo     - mudanças visuais por 10 s (corte, zoom brusco, troca de expressão grande)
  2. rosto     - % do tempo com rosto grande (altura >= 25% do quadro)
  3. 1º quadro - altura do maior rosto no início, em % da altura do quadro
  4. som       - quedas entre falas: maior queda (dB) abaixo do nível típico e % do tempo em "buraco" (>= 10 dB abaixo)
  extra: loop  - quanto o último quadro se parece com o primeiro (100 = igual, emenda sem a pessoa perceber)
shortcut: o rosto usa o YuNet do OpenCV, que acha rosto de gente; personagem desenhado pode dar 0 sem ser verdade.
Nesses casos olhe o 1º quadro a olho (a régua do guia: cabeça ocupando ~40% da altura).
Modelo do rosto: o da skill shorts (.claude/skills/shorts/modelos/). Sem ele, o rosto sai "None".
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2  # noqa: E402
import numpy as np

MODELO_ROSTO = Path(__file__).resolve().parents[1] / ".claude" / "skills" / "shorts" / "modelos" / "face_detection_yunet_2023mar.onnx"

AMOSTRA_FPS = 30          # quadros por segundo analisados no ritmo
ROSTO_FPS = 4             # quadros por segundo analisados no rosto
ROSTO_GRANDE = 0.25       # altura do rosto / altura do quadro
BURACO_DB = 10            # queda que conta como buraco de som
INTERVALO_MIN = 0.15      # duas mudanças a menos disso contam como uma


def ler_quadros(caminho, fps, largura=160):
    cap = cv2.VideoCapture(caminho)
    if not cap.isOpened():
        sys.exit(f"não abriu: {caminho}")
    fps_src = cap.get(cv2.CAP_PROP_FPS) or 30
    passo = max(1, round(fps_src / fps))
    i = 0
    while True:
        ok, q = cap.read()
        if not ok:
            break
        if i % passo == 0:
            yield i / fps_src, q, largura
        i += 1
    cap.release()


def ritmo(caminho):
    tempos, difs, prev, dur = [], [], None, 0.0
    for t, q, larg in ler_quadros(caminho, AMOSTRA_FPS):
        h = int(q.shape[0] * larg / q.shape[1])
        g = cv2.cvtColor(cv2.resize(q, (larg, h)), cv2.COLOR_BGR2GRAY).astype(np.float32)
        if prev is not None:
            tempos.append(t)
            difs.append(float(np.mean(np.abs(g - prev))))
        prev, dur = g, t
    if not difs:
        return dur, 0.0, []
    d = np.array(difs)
    limiar = max(np.median(d) * 4, 6.0)  # pico bem acima do movimento normal
    eventos, ultimo = [], -1.0
    for t, v in zip(tempos, d):
        if v > limiar and t - ultimo >= INTERVALO_MIN:
            eventos.append(round(t, 2))
            ultimo = t
    return dur, len(eventos) / dur * 10 if dur else 0.0, eventos


def rostos(caminho):
    if not MODELO_ROSTO.exists():
        return None, None
    det, alturas, primeiro = None, [], None
    for t, q, _ in ler_quadros(caminho, ROSTO_FPS):
        p = cv2.resize(q, (int(q.shape[1] * 480 / q.shape[0]), 480))
        if det is None:
            # modelo em memória: o OpenCV não abre caminho com acento ("Programação")
            det = cv2.FaceDetectorYN.create("onnx", np.fromfile(MODELO_ROSTO, np.uint8), np.array([], np.uint8),
                                            (p.shape[1], p.shape[0]), 0.7)
        _, fs = det.detect(p)
        alt = max((float(f[3]) for f in fs), default=0) / 480 if fs is not None else 0.0
        alturas.append(alt)
        if t <= 0.5:
            primeiro = max(primeiro or 0, alt)
    a = np.array(alturas) if alturas else np.zeros(1)
    return float(np.mean(a >= ROSTO_GRANDE) * 100), float((primeiro or 0) * 100)


def som(caminho):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", caminho, "-af", "ebur128", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    m = [float(x) for x in re.findall(r"\bM:\s*(-?\d+\.\d)", r.stderr)]  # loudness momentânea, a cada 0,1 s
    if not m:
        return None, None
    m = np.clip(np.array(m), -70, None)  # silêncio digital vira -70, não -120
    if m.size > 20:
        m = m[5:-5]  # 0,5 s de cada ponta: a janela de 400 ms ainda está entrando/saindo
    ativo = m[m > -45]
    if ativo.size == 0:
        return None, None
    tipico = float(np.median(ativo))
    queda_max = float(tipico - np.percentile(m, 5))
    buraco = float(np.mean(m < tipico - BURACO_DB) * 100)
    return round(queda_max, 1), round(buraco, 1)


def loop(caminho):
    cap = cv2.VideoCapture(caminho)
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    ok1, a = cap.read()
    cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, n - 2))
    ok2, b = cap.read()
    cap.release()
    if not (ok1 and ok2):
        return None
    a, b = (cv2.resize(x, (90, 160)).astype(np.float32) for x in (a, b))
    return round(max(0.0, 100 - float(np.mean(np.abs(a - b))) / 1.28), 1)  # diferença média de 128 já é 0


def medir(caminho):
    dur, por10, eventos = ritmo(caminho)
    rosto_pct, primeiro = rostos(caminho)
    queda, buraco = som(caminho)
    r1 = (lambda x: None if x is None else round(x, 1))
    return {"arquivo": caminho, "duracao_s": round(dur, 1), "mudancas_por_10s": round(por10, 1),
            "rosto_grande_pct": r1(rosto_pct), "rosto_1o_quadro_pct": r1(primeiro),
            "queda_som_max_db": queda, "buraco_som_pct": buraco, "loop_semelhanca": loop(caminho),
            "eventos_s": eventos}


LINHAS = [("duração (s)", "duracao_s", None), ("mudanças / 10 s", "mudancas_por_10s", "animado: 1 novidade a cada 2 s; gravado: não use, conte os cortes"),
          ("rosto grande (% tempo)", "rosto_grande_pct", "até 1/3 do tempo ou mais"),
          ("rosto no 1º quadro (% altura)", "rosto_1o_quadro_pct", "~40"),
          ("maior queda de som (dB)", "queda_som_max_db", "< 10"), ("tempo em buraco de som (%)", "buraco_som_pct", "~0"),
          ("último ≈ primeiro quadro (0-100)", "loop_semelhanca", "alto = emenda")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--ref", action="append", default=[], help="vídeo que estourou, para comparar (pode repetir)")
    ap.add_argument("--json")
    a = ap.parse_args()
    res = [medir(v) for v in [a.video, *a.ref]]
    nomes = ["este"] + [f"ref{i + 1}" for i in range(len(a.ref))]
    print(f"{'medida':34}" + "".join(f"{n:>10}" for n in nomes) + "   alvo")
    for rot, k, alvo in LINHAS:
        print(f"{rot:34}" + "".join(f"{str(r[k]):>10}" for r in res) + (f"   {alvo}" if alvo else ""))
    print("rosto = detector de gente; com personagem desenhado, confira o 1º quadro a olho.")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
