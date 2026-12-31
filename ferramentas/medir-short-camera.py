"""O medir-short.py com medidas de câmera, cortes, novidade, cenas, LUFS e pico.
Uso: python medir-short-camera.py video.mp4 [--json saida.json] [--roi x0,y0,x1,y1]
Mede um short pelas 4 coisas que separam vídeo que trava de vídeo que estoura (guia: formatos-redes/referencias/short-viral.md).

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
import importlib.util
import json
import math
import os
import re
import subprocess
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2  # noqa: E402
import numpy as np

_SPEC = importlib.util.spec_from_file_location("medir_short", Path(__file__).with_name("medir-short.py"))
_BASE = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BASE)

MODELO_ROSTO = _BASE.MODELO_ROSTO
ler_quadros = _BASE.ler_quadros
ritmo = _BASE.ritmo
rostos = _BASE.rostos
som = _BASE.som
loop = _BASE.loop


# ---------------------------------------------------------------- câmera, cortes e novidade (cópia local)
ROI = (0, 330, 1080, 1000)   # x0, y0, x1, y1 da imagem sem textos (layout do derivar-short.py); --roi muda


def _cinza(q):
    return cv2.cvtColor(cv2.resize(q, (q.shape[1] // 2, q.shape[0] // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)


def camera_cortes(caminho, roi=ROI):
    """Por par de quadros: transformação de semelhança (escala + translação) do fundo, por fluxo óptico e RANSAC.
    zoom = |ln escala| por s; pan = deslocamento do centro da imagem, em % da largura do quadro por s.
    corte = salto de diferença; corte "no mesmo plano" = antes e depois são a mesma imagem reenquadrada.
    shortcut: dissolução não conta como corte (diferença gradual); conte-as pelo plano (camera-suave.py checar)."""
    cap = cv2.VideoCapture(caminho); fps = cap.get(cv2.CAP_PROP_FPS) or 30
    x0, y0, x1, y1 = (v // 2 for v in roi); c = np.array([(x1 - x0) / 2, (y1 - y0) / 2, 1.0])
    clahe = cv2.createCLAHE(2.0, (8, 8)); prev = prevq = None
    z, p, res, dif, txt, quad = [], [], [], [], [], []
    while True:
        ok, q = cap.read()
        if not ok: break
        g = _cinza(q); r = clahe.apply(g[y0:y1, x0:x1])
        quad.append(cv2.resize(g, (135, 240)).astype(np.float32))
        if prev is not None:
            dif.append(float(np.mean(np.abs(quad[-1] - quad[-2]))))
            y_a = int(g.shape[0] * 500 / 960)
            y_b = max(y_a + 1, int(g.shape[0] * 630 / 960))
            txt.append(float(np.mean(np.abs(g[y_a:y_b].astype(np.float32) - prevq[y_a:y_b].astype(np.float32)))))  # faixa proporcional do texto
            pts = cv2.goodFeaturesToTrack(prev, 500, 0.005, 6)
            M = None
            if pts is not None and len(pts) >= 12:
                nx, st, _ = cv2.calcOpticalFlowPyrLK(prev, r, pts, None, winSize=(21, 21), maxLevel=3)
                st = st.reshape(-1).astype(bool); a, b = pts.reshape(-1, 2)[st], nx.reshape(-1, 2)[st]
                if len(a) >= 12: M, _ = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=0.7)
            if M is None:
                z.append(0.0); p.append(0.0); res.append(dif[-1])
            else:
                sc = math.hypot(M[0, 0], M[1, 0]); d = M @ c - c[:2]
                z.append(abs(math.log(sc)) * fps); p.append(float(np.hypot(*d)) * 2 * fps / 1080 * 100)
                w = cv2.warpAffine(prev, M, (r.shape[1], r.shape[0]), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                res.append(float(np.mean(np.abs(w.astype(np.float32) - r.astype(np.float32)))))
        prev, prevq = r, g
    cap.release()
    if not dif:
        return dict(zoom_max_pct_s=None, pan_max_pct_largura_s=None, cortes=0, cortes_s=[],
                    cortes_mesmo_plano=0, cortes_por_4s_max=0, novidades_por_2s=0.0,
                    maior_intervalo_sem_novidade_s=0.0, novidades_s=[])
    d = np.array(dif); lim = max(float(np.median(d)) * 4, 12.0)
    cortes = [i + 1 for i, v in enumerate(d) if v > lim]
    zf = np.array(z); pf = np.array(p)
    for i in cortes:  # o quadro do corte não é movimento de câmera
        zf[i - 1] = pf[i - 1] = 0.0
    k = 5  # mediana de 5 quadros: tira ruído do rastreio sem esconder movimento real (>= 0,7 s)
    med = lambda a: np.array([np.median(a[max(0, i - k // 2):i + k // 2 + 1]) for i in range(len(a))]) if len(a) else a
    zs, ps = med(zf), med(pf)
    mesmo = 0
    orb = cv2.ORB_create(1500)
    for i in cortes:
        A = cv2.resize(quad[i - 1].astype(np.uint8), (270, 480)); B = cv2.resize(quad[i].astype(np.uint8), (270, 480))
        ka, da = orb.detectAndCompute(A, None); kb, db = orb.detectAndCompute(B, None)
        if da is None or db is None: continue
        m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
        if len(m) < 20: continue
        pa = np.float32([ka[x.queryIdx].pt for x in m]); pb = np.float32([kb[x.trainIdx].pt for x in m])
        M, inl = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if M is None or inl.sum() < 25: continue
        w = cv2.warpAffine(A, M, (270, 480)); rr = float(np.mean(np.abs(w.astype(np.float32) - B.astype(np.float32))))
        if rr < 8 and (abs(math.hypot(M[0, 0], M[1, 0]) - 1) > 0.03 or np.hypot(M[0, 2], M[1, 2]) > 4): mesmo += 1
    # novidade: o que muda além da câmera (resíduo depois de compensar) e troca de texto
    rr, tt = np.array(res), np.array(txt)
    ev, ult = [], -9.0
    lr, lt = max(float(np.median(rr)) * 3, 2.0), max(float(np.median(tt)) * 3, 2.0)
    for i in range(len(rr)):
        t = (i + 1) / fps
        if (rr[i] > lr or tt[i] > lt) and t - ult >= 0.3:
            ev.append(round(t, 2)); ult = t
    dur = len(quad) / fps
    gaps = np.diff([0.0] + ev + [dur]) if ev else np.array([dur])
    janela = max((sum(1 for x in cortes if a <= x / fps < a + 4) for a in np.arange(0, max(dur - 4, 0) + 0.01, 0.1)), default=0)
    return dict(zoom_max_pct_s=round(float(zs.max()) * 100, 2) if len(zs) else None, pan_max_pct_largura_s=round(float(ps.max()), 2) if len(ps) else None,
                cortes=len(cortes), cortes_s=[round(x / fps, 2) for x in cortes], cortes_mesmo_plano=mesmo, cortes_por_4s_max=janela,
                novidades_por_2s=round(len(ev) / dur * 2, 2) if dur > 0 else 0.0, maior_intervalo_sem_novidade_s=round(float(gaps.max()), 2), novidades_s=ev)


def loudness(caminho):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", caminho, "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); pk = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None), (float(pk[-1]) if pk else None)


def fim_de_som(caminho, ult=0.3):
    """nível RMS (dBFS) dos últimos `ult` s: o loop não pode cair em silêncio."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-sseof", f"-{ult}", "-i", caminho, "-ac", "1", "-f", "f32le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    return round(20 * math.log10(float(np.sqrt(np.mean(x ** 2))) + 1e-9), 1) if x.size else None


def medir(caminho):
    dur, por10, eventos = ritmo(caminho)
    rosto_pct, primeiro = rostos(caminho)
    queda, buraco = som(caminho)
    lufs, pico = loudness(caminho)
    r1 = (lambda x: None if x is None else round(x, 1))
    return {"arquivo": caminho, "duracao_s": round(dur, 1), "mudancas_por_10s": round(por10, 1),
            "rosto_grande_pct": r1(rosto_pct), "rosto_1o_quadro_pct": r1(primeiro),
            "queda_som_max_db": queda, "buraco_som_pct": buraco, "loop_semelhanca": loop(caminho),
            "eventos_s": eventos, **camera_cortes(caminho, ROI), "lufs": lufs, "pico_dbtp": pico,
            "fim_som_dbfs": fim_de_som(caminho)}


LINHAS = [("duração (s)", "duracao_s", None), ("mudanças / 10 s (meta antiga, revogada)", "mudancas_por_10s", None),
          ("rosto grande (% tempo)", "rosto_grande_pct", "até 1/3 do tempo ou mais"),
          ("rosto no 1º quadro (% altura)", "rosto_1o_quadro_pct", "~40"),
          ("maior queda de som (dB)", "queda_som_max_db", "< 10"), ("tempo em buraco de som (%)", "buraco_som_pct", "~0"),
          ("último ≈ primeiro quadro (0-100)", "loop_semelhanca", "≥ 90"),
          ("zoom máx (%/s)", "zoom_max_pct_s", "≤ 8"), ("pan máx (% largura/s)", "pan_max_pct_largura_s", "≤ 12"),
          ("cortes", "cortes", None), ("cortes no mesmo plano", "cortes_mesmo_plano", "0"), ("cortes em 4 s (máx)", "cortes_por_4s_max", "≤ 1"),
          ("novidades / 2 s", "novidades_por_2s", "≥ 1"), ("maior intervalo sem novidade (s)", "maior_intervalo_sem_novidade_s", "≤ 2"),
          ("LUFS integrado", "lufs", "~ -16"), ("pico verdadeiro (dBTP)", "pico_dbtp", "≤ -1"), ("som nos últimos 0,3 s (dBFS)", "fim_som_dbfs", "sem silêncio")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--ref", action="append", default=[], help="vídeo que estourou, para comparar (pode repetir)")
    ap.add_argument("--json")
    ap.add_argument("--roi", help="x0,y0,x1,y1 da imagem sem texto (padrão: layout do derivar-short.py)")
    a = ap.parse_args()
    global ROI
    if a.roi: ROI = tuple(int(v) for v in a.roi.split(","))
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
