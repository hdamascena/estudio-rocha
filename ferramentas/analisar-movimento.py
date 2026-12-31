"""Mede o movimento de uma pessoa filmada (câmera lateral e fixa, de preferência) e grava as curvas que o animador copia.

  ferramentas/.venv/Scripts/python.exe ferramentas/analisar-movimento.py <video> --ini 3.0 --fim 7.5 \
      [--pessoa maior|esquerda|direita|centro|X,Y] [--lento N] [--recorte x0,y0,x1,y1] [--ampliar N] [--saida <pasta>] [--nome <nome>] [--fps 30] [--depurar <pasta> [--cada 15]] [--maos]
  ferramentas/.venv/Scripts/python.exe ferramentas/analisar-movimento.py <referencia> --comparar <animacao> \
      --pares 0.04=0.57,1.03=1.00,1.26=1.08,1.73=1.27 [--saida <pasta>] [--nome <nome>]
  ferramentas/.venv/Scripts/python.exe ferramentas/analisar-movimento.py --autoteste

O MediaPipe Pose Landmarker acha e segue UMA pessoa e o RTMPose-m marca as juntas dela (o MediaPipe erra braço
esticado com as mãos juntas). Os modelos ficam em ferramentas/modelos/ (baixe uma vez, links em ferramentas/LEIA-ME.md) e são lidos em memória, porque o caminho pode ter acento. Depois suaviza e grava <nome>.json, <nome>.csv e <nome>.png. Por quadro: ângulos de joelho, quadril,
tornozelo, cotovelo e ombro (dos dois lados), gesto dos braços (mãos altas ou braços juntos), inclinação do tronco (+ = à frente, no sentido em que a pessoa olha), posição do
quadril e dos pés, pés em relação ao quadril, altura do pé acima do chão, velocidade e aceleração do quadril e dos pés
(tudo dividido pela altura da pessoa: unidades "H", "H/s", "H/s²") e contato de cada pé com o solo.
Não identifica a pessoa e não grava imagem dela: só números. Com --depurar grava quadros com o esqueleto (para conferir
se seguiu a pessoa certa; fica fora da entrega).
Com --maos (pessoa grande no quadro, mão nítida) mede também, por mão: dobra do punho, dos cinco dedos e para onde a palma
aponta. Mão borrada, coberta por objeto ou uma na outra sai em branco ou errada: confira com --depurar.
Com --comparar põe a referência e a animação lado a lado (vídeo e folha), casando os instantes de --pares
(segundo na referência = segundo na animação). É a conferência obrigatória de toda animação feita de referência.
Limites: ângulos em 2D (valem com a câmera de lado; câmera em ângulo encurta os ângulos); a pose some quando o corpo é
cortado ou fica pequeno demais; a câmera que gira é compensada pelo fundo, mas sem fundo com textura a compensação falha.
"""
import argparse
import csv
import json
import math
import os
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

os.environ.setdefault("GLOG_minloglevel", "2")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
MODELOS = Path(__file__).resolve().parent / "modelos"
MODELO = MODELOS / "pose_landmarker_full.task"
MODELO_JUNTAS = MODELOS / "rtmpose_m_halpe26.onnx"
MODELO_MAOS = MODELOS / "hand_landmarker.task"

# índices do MediaPipe Pose
NARIZ, OMBRO, COTOVELO, PUNHO, QUADRIL, JOELHO, TORNOZELO, CALCANHAR, PONTA = 0, 11, 13, 15, 23, 25, 27, 29, 31
LADOS = {"E": 0, "D": 1}  # o índice do lado direito é o do esquerdo + 1
# junta no RTMPose (Halpe-26) -> índice do MediaPipe: nariz, ombros a punhos, quadris a tornozelos, calcanhares, dedões
RTM_PARA_MP = {0: 0, **{5 + i: 11 + i for i in range(6)}, **{11 + i: 23 + i for i in range(6)}, 24: 29, 25: 30, 20: 31, 21: 32}
VIS_MIN = 0.3  # escala de confiança do RTMPose
VEL_MAX = 3.0  # H/s (uns 5 m/s): sair e voltar em 4 quadros acima disso é erro do modelo
# Winter: canela + coxa + tronco (tornozelo a ombro) = 0,779 da altura
FRACAO_ALTURA = 0.779


def saida_utf8():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")


# ---------- matemática (testada no autoteste) ----------

def angulo(a, b, c):
    """Ângulo em graus no ponto b entre b->a e b->c (0 a 180). Aceita séries (N,2)."""
    v1, v2 = a - b, c - b
    cos = (v1 * v2).sum(-1) / np.maximum(np.linalg.norm(v1, axis=-1) * np.linalg.norm(v2, axis=-1), 1e-9)
    return np.degrees(np.arccos(np.clip(cos, -1, 1)))


def tirar_saltos(xy, limite, maximo=4):
    """Junta que pula mais que `limite` px num quadro e volta em até `maximo` quadros é troca de perna ou de braço, não
    movimento: vira buraco (NaN), que suavizar() interpola. xy: (N,2)."""
    xy = xy.copy()
    i = 1
    while i < len(xy):
        pulo = np.linalg.norm(xy[i] - xy[i - 1])
        if pulo > limite:  # voltou = ficou a menos de metade do pulo do lugar de antes
            volta = [j for j in range(i + 1, min(i + 1 + maximo, len(xy))) if np.linalg.norm(xy[j] - xy[i - 1]) < pulo / 2]
            if volta:
                xy[i:volta[0]] = np.nan
                i = volta[0]
        i += 1
    return xy


def buraco_longo(faltou, maximo):
    """Máscara dos trechos com mais de `maximo` quadros seguidos sem a junta: ali não se inventa valor."""
    fora = np.zeros(len(faltou), bool)
    for i, j in trechos(faltou, maximo + 1):
        fora[i:j] = True
    return fora


def avisos_do_trecho(s, bruto, altura, fps):
    """Defeitos do trecho que estragam a cópia: gesto cortado nas pontas, vista de frente e troca de pessoa."""
    q = (s[:, QUADRIL] + s[:, QUADRIL + 1]) / 2
    o = (s[:, OMBRO] + s[:, OMBRO + 1]) / 2
    n = max(2, int(round(0.05 * fps)))
    av = []
    vel = np.array([np.linalg.norm(np.gradient(s[:, PUNHO + l] - q, axis=0), axis=1) for l in LADOS.values()]).max(0) * fps / altura
    for nome, v, op in (("começo", vel[:n], "--ini menor"), ("fim", vel[-n:], "--fim maior")):
        if np.median(v) > max(0.2, 0.2 * np.percentile(vel, 95)):  # comparado ao pico do próprio gesto: vale em câmera lenta
            av.append(f"gesto cortado no {nome}: a mão ainda anda a {np.median(v):.1f} H/s. Use {op}, até o corpo parar")
    if np.nanmedian(np.linalg.norm(s[:, OMBRO] - s[:, OMBRO + 1], axis=1)) > 0.5 * np.nanmedian(np.linalg.norm(o - q, axis=1)):
        av.append("vista de frente ou de costas: tronco_frente é inclinação para o lado; joelho, tornozelo e profundidade do braço não valem")
    quadril = (bruto[:, QUADRIL] + bruto[:, QUADRIL + 1]) / 2
    pulos = np.flatnonzero(np.linalg.norm(np.diff(quadril, axis=0), axis=1) * fps / altura > 6)  # ninguém corre a 6 H/s
    if len(pulos):
        av.append(f"possível troca de pessoa no quadro {', '.join(str(int(k) + 1) for k in pulos[:5])}: confira com --depurar")
    return av


def suavizar(y, sigma=1.5):
    """Gaussiana que preenche buracos (NaN) por interpolação linear; sigma em quadros."""
    y = np.asarray(y, float)
    ok = ~np.isnan(y)
    if ok.sum() < 2:
        return y
    idx = np.arange(len(y))
    y = np.interp(idx, idx[ok], y[ok])
    r = int(max(1, round(3 * sigma)))
    k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    k /= k.sum()
    p = np.pad(y, r, mode="edge")
    return np.convolve(p, k, mode="valid")


def derivar(y, fps):
    """Velocidade e aceleração por diferença central da série já suavizada."""
    v = np.gradient(y, 1.0 / fps)
    return v, np.gradient(suavizar(v, 1.0), 1.0 / fps)


def trechos(mask, minimo):
    """Intervalos [i, j) de True com pelo menos `minimo` quadros."""
    saida, i = [], None
    for k, m in enumerate(list(mask) + [False]):
        if m and i is None:
            i = k
        elif not m and i is not None:
            if k - i >= minimo:
                saida.append((i, k))
            i = None
    return saida


def contatos(alt, vel_h, minimo=3, lacuna=2):
    """Pé no solo = pé na parte baixa da própria faixa de altura (30% da faixa p10-p90) e, se a câmera é fixa
    (`vel_h` em H/s; None quando a câmera gira e a velocidade em relação ao chão não é confiável), quase parado."""
    lo, hi = float(np.nanpercentile(alt, 10)), float(np.nanpercentile(alt, 90))
    ok = alt < lo + 0.3 * max(hi - lo, 0.04)
    if vel_h is not None:
        ok &= np.abs(vel_h) < max(0.3, 0.2 * float(np.nanpercentile(np.abs(vel_h), 95)))
    for i, j in trechos(~ok, 1):  # fecha lacunas curtas dentro de um apoio
        if j - i <= lacuna and i > 0 and j < len(ok):
            ok[i:j] = True
    return trechos(ok, minimo)


def gesto_dos_bracos(maos_nariz, maos_ombro, maos_dist, cotovelo):
    """Por quadro: "maos-altas" (acima do nariz), "bracos-juntos" (mãos juntas abaixo do ombro e cotovelo quase reto) ou "".
    Só olha a posição dos braços: vale no instante que quem usa informa."""
    altas = maos_nariz > 0
    juntos = (maos_ombro < 0) & (maos_dist < 0.12) & (cotovelo > 140)
    return np.where(altas, "maos-altas", np.where(juntos, "bracos-juntos", ""))


# ---------- vídeo e pose ----------

def caminho_seguro(video: Path):
    """OpenCV não abre caminho com acento no Windows: copia para uma pasta temporária ASCII quando preciso."""
    try:
        str(video).encode("ascii")
        return video, None
    except UnicodeEncodeError:
        tmp = Path(tempfile.mkdtemp(prefix="mov_"))
        dst = tmp / ("video" + video.suffix)
        shutil.copy2(video, dst)
        return dst, tmp


def criar_detector(n_pessoas=4):
    from mediapipe.tasks.python import BaseOptions, vision
    return vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_buffer=MODELO.read_bytes()), num_poses=n_pessoas,
        running_mode=vision.RunningMode.VIDEO, min_pose_detection_confidence=0.4, min_tracking_confidence=0.4))


def criar_rede_juntas():
    import onnxruntime
    return onnxruntime.InferenceSession(MODELO_JUNTAS.read_bytes(), providers=["CPUExecutionProvider"])


def marcar_juntas(rede, rgb, p):
    """Troca as juntas do MediaPipe pelas do RTMPose, no recorte em volta da pessoa `p`. A coluna 2 passa a ser a confiança
    do RTMPose; a 3 guarda a visibilidade do MediaPipe, que diz melhor qual lado está para a câmera."""
    import cv2
    x0, y0, x1, y1 = p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()
    alt = 1.25 * max(y1 - y0, (x1 - x0) * 4 / 3)  # recorte 3:4 com 25% de folga
    esc = 256 / alt
    canto = np.array([(x0 + x1) / 2 - alt * 3 / 8, (y0 + y1) / 2 - alt / 2])
    img = cv2.warpAffine(rgb, np.array([[esc, 0, -canto[0] * esc], [0, esc, -canto[1] * esc]]), (192, 256))
    x = (img - np.array([123.675, 116.28, 103.53])) / np.array([58.395, 57.12, 57.375])
    sx, sy = rede.run(None, {rede.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})
    pontos = np.stack([sx[0].argmax(1), sy[0].argmax(1)], 1) / 2 / esc + canto  # 2 divisões da rede por pixel do recorte
    conf = np.minimum(sx[0].max(1), sy[0].max(1))
    novo = np.zeros_like(p)
    novo[:, 3] = p[:, 2]
    for a, b in RTM_PARA_MP.items():
        dentro = 0 <= p[b, 0] < rgb.shape[1] and 0 <= p[b, 1] < rgb.shape[0]  # junta fora do quadro: a rede inventa um lugar
        novo[b, :2], novo[b, 2] = pontos[a], conf[a] if dentro else 0
    return novo


MAO = ["punho", "polegar", "indicador", "medio", "anelar", "minimo", "palma"]
LIGACOES_MAO = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 5), (5, 6), (6, 7), (7, 8), (5, 9), (9, 10), (10, 11), (11, 12), (9, 13),
                (13, 14), (14, 15), (15, 16), (13, 17), (17, 18), (18, 19), (19, 20), (0, 17)]


def criar_detector_maos():
    from mediapipe.tasks.python import BaseOptions, vision
    return vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_buffer=MODELO_MAOS.read_bytes()), num_hands=2,
        min_hand_detection_confidence=0.3, min_hand_presence_confidence=0.3))


def angulos_da_mao(cotovelo, px, mundo, lado):
    """Os 7 valores de MAO. px (21,2) no quadro; mundo (21,3), da rede, com z para longe da câmera."""
    v = [angulo(cotovelo, px[0], px[9])]  # 180 = mão na linha do antebraço, no plano da imagem
    v += [angulo(mundo[a], mundo[b], mundo[c]) for a, b, c in ((2, 3, 4), (5, 6, 7), (9, 10, 11), (13, 14, 15), (17, 18, 19))]
    n = np.cross(mundo[5] - mundo[0], mundo[17] - mundo[0]) * (-1 if lado == 0 else 1)
    v.append(np.degrees(np.arccos(np.clip(-n[2] / max(np.linalg.norm(n), 1e-9), -1, 1))))  # 0 = palma para a câmera, 180 = dorso
    return np.array(v, float)


def medir_maos(det, rgb, p):
    """Procura cada mão num recorte em volta do punho. Só aceita a que a rede diz ser do lado certo, perto do punho e com
    tamanho de mão: fora disso é a outra mão, um braço ou outra pessoa. Devolve (2,7) com NaN e os pontos para desenhar."""
    import cv2
    import mediapipe as mp
    saida, pontos = np.full((2, len(MAO)), np.nan), []
    for l in LADOS.values():
        c, u = p[COTOVELO + l], p[PUNHO + l]
        if min(c[2], u[2]) < VIS_MIN:
            continue
        ab = max(np.linalg.norm(u[:2] - c[:2]), 0.12 * np.ptp(p[p[:, 2] >= VIS_MIN, 1]), 1.0)
        canto = u[:2] + 0.35 * (u[:2] - c[:2]) - 0.75 * ab
        esc = 320 / (1.5 * ab)
        z = cv2.warpAffine(rgb, np.array([[esc, 0, -canto[0] * esc], [0, esc, -canto[1] * esc]]), (320, 320), flags=cv2.INTER_CUBIC)
        res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=z))
        for h, w, quem in zip(res.hand_landmarks, res.hand_world_landmarks, res.handedness):
            px = np.array([[q.x, q.y] for q in h]) * 320 / esc + canto
            tam = np.linalg.norm(px[9] - px[0])
            if quem[0].category_name == ("Left", "Right")[l] and quem[0].score >= 0.7 \
                    and np.linalg.norm(px[0] - u[:2]) < 0.4 * ab and 0.15 * ab < tam < 0.6 * ab:
                saida[l] = angulos_da_mao(c[:2], px, np.array([[q.x, q.y, q.z] for q in w]), l)
                pontos.append(px)
                break
    return saida, pontos


TRONCO = [OMBRO, OMBRO + 1, QUADRIL, QUADRIL + 1]  # perna fora do quadro não descarta a pessoa


def escolher(poses, modo, W, H, anterior):
    """Escolhe a pessoa entre as detectadas. poses: lista de (33,4) em pixels [x, y, vis, _]. Descarta pose de baixa
    confiança (o MediaPipe vê "gente" em roda de caminhão) e, depois do 1º quadro, pulo maior que 0,6 do tamanho do corpo."""
    poses = [p for p in poses if np.nanmean(p[TRONCO, 2]) >= 0.55]
    if not poses:
        return None
    centros = [np.nanmean(p[[QUADRIL, QUADRIL + 1], :2], axis=0) for p in poses]
    if anterior is not None:  # segue quem está mais perto do quadril do quadro anterior
        d = [np.linalg.norm(c - anterior[0]) for c in centros]
        k = int(np.argmin(d))
        return k if d[k] < 0.6 * anterior[1] else None
    if modo == "maior":
        tam = [np.nanmax(p[:, 1]) - np.nanmin(p[:, 1]) for p in poses]
        return int(np.argmax(tam))
    if modo in ("esquerda", "direita", "centro"):
        alvo = {"esquerda": 0.0, "centro": 0.5, "direita": 1.0}[modo] * W
        return int(np.argmin([abs(c[0] - alvo) for c in centros]))
    fx, fy = (float(v) for v in modo.split(","))
    return int(np.argmin([np.linalg.norm(c - np.array([fx * W, fy * H])) for c in centros]))


def movimento_camera(cinza_ant, cinza, caixa):
    """Deslocamento do fundo entre dois quadros (px), medido fora da caixa da pessoa; (0, 0) se não achar textura."""
    import cv2
    m = np.full(cinza.shape, 255, np.uint8)
    if caixa is not None:
        x0, y0, x1, y1 = (int(v) for v in caixa)
        g = int(0.25 * max(x1 - x0, y1 - y0)) + 10  # margem larga: sombra e braços não contam como fundo
        m[max(0, y0 - g):y1 + g, max(0, x0 - g):x1 + g] = 0
    pts = cv2.goodFeaturesToTrack(cinza_ant, 200, 0.01, 10, mask=m)
    if pts is None or len(pts) < 15:
        return 0.0, 0.0
    novo, st, _ = cv2.calcOpticalFlowPyrLK(cinza_ant, cinza, pts, None)
    bom = st.ravel() == 1
    if bom.sum() < 15:
        return 0.0, 0.0
    d = (novo - pts).reshape(-1, 2)[bom]
    return float(np.median(d[:, 0])), float(np.median(d[:, 1]))


def extrair(video: Path, ini, fim, pessoa, fps_alvo, depurar=None, detector=None, recorte=None, ampliar=1.0, cada=15, com_maos=False):
    """Roda a pose no trecho. Devolve (marcos (N,33,4) px, tempos (N,), fps, (W,H), camera (N,2) acumulado em px, fração de
    quadros com pose, maos (N,2,7) ou None)."""
    import cv2
    seguro, tmp = caminho_seguro(video)
    try:
        cap = cv2.VideoCapture(str(seguro))
        if not cap.isOpened():
            raise SystemExit(f"não abri o vídeo: {video}")
        fps_nat = cap.get(cv2.CAP_PROP_FPS) or 30.0
        W, H = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        x0, y0, x1, y1 = (0, 0, W, H) if recorte is None else (int(recorte[0] * W), int(recorte[1] * H),
                                                              int(recorte[2] * W), int(recorte[3] * H))
        W, H = int((x1 - x0) * ampliar), int((y1 - y0) * ampliar)
        total = cap.get(cv2.CAP_PROP_FRAME_COUNT)
        fim = fim if fim is not None else (total / fps_nat if total > 0 else 1e9)
        passo = max(1.0, fps_nat / fps_alvo)
        fps = fps_nat / round(passo)
        det = detector or criar_detector()
        rede = criar_rede_juntas()
        det_maos = criar_detector_maos() if com_maos else None
        import mediapipe as mp
        marcos, tempos, cam, maos, cinza_ant, ant, prox, cum = [], [], [], [], None, None, ini, np.zeros(2)
        n, miss, vistos, seguidos_sem = 0, 0, 0, 0
        if ini > 0:
            cap.set(cv2.CAP_PROP_POS_MSEC, ini * 1000)
        n = int(round(ini * fps_nat))
        while True:
            ok, quadro = cap.read()
            t = n / fps_nat
            n += 1
            if not ok or t > fim:
                break
            if recorte is not None or ampliar != 1.0:  # painel de um vídeo com várias vistas, ou pessoa pequena demais
                quadro = quadro[y0:y1, x0:x1]
                if ampliar != 1.0:
                    quadro = cv2.resize(quadro, (W, H), interpolation=cv2.INTER_CUBIC)
            if t + 1e-6 < prox:
                continue
            prox += 1.0 / fps
            rgb = cv2.cvtColor(quadro, cv2.COLOR_BGR2RGB)
            res = det.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), int(round(t * 1000)))
            poses = [np.array([[l.x * W, l.y * H, min(l.visibility, l.presence), 0] for l in p]) for p in res.pose_landmarks]
            bons = [q for q in poses if np.nanmean(q[TRONCO, 2]) >= 0.55]
            k = escolher(bons, pessoa, W, H, ant)
            cinza = cv2.cvtColor(quadro, cv2.COLOR_BGR2GRAY)
            p = bons[k] if k is not None else None
            if p is not None:
                caixa = (p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max())
                ant = (np.nanmean(p[[QUADRIL, QUADRIL + 1], :2], axis=0), max(caixa[3] - caixa[1], 1.0))
                p = marcar_juntas(rede, rgb, p)
                vistos += 1
                seguidos_sem = 0
            else:
                caixa = None
                miss += 1
                seguidos_sem += 1
                if seguidos_sem > 8:  # perdeu a pessoa por mais de ~0,3 s: aceita quem aparecer
                    ant = None
            if cinza_ant is not None:
                cum = cum + np.array(movimento_camera(cinza_ant, cinza, caixa))
            cinza_ant = cinza
            mao, pontos_mao = medir_maos(det_maos, rgb, p) if com_maos and p is not None else (np.full((2, len(MAO)), np.nan), [])
            maos.append(mao)
            marcos.append(p if p is not None else np.full((33, 4), np.nan))
            tempos.append(t)
            cam.append(cum.copy())
            if depurar is not None and p is not None and (len(marcos) - 1) % cada == 0:
                _salvar_depuracao(depurar, quadro, p, t, pontos_mao)
        cap.release()
    finally:
        if tmp is not None:
            shutil.rmtree(tmp, ignore_errors=True)
    if vistos < 5:
        raise SystemExit(f"pessoa não detectada no trecho ({vistos} quadros com pose de {vistos + miss}). "
                         "Confira início/fim, o tamanho da pessoa no quadro e --pessoa.")
    return np.array(marcos), np.array(tempos), fps, (W, H), np.array(cam), vistos / (vistos + miss), np.array(maos) if com_maos else None


LIGACOES = [(11, 13), (13, 15), (12, 14), (14, 16), (11, 12), (11, 23), (12, 24), (23, 24), (23, 25), (25, 27), (24, 26),
            (26, 28), (27, 31), (28, 32), (27, 29), (28, 30)]


def _salvar_depuracao(pasta: Path, quadro, p, t, maos=()):
    import cv2
    img = quadro.copy()
    for a, b in LIGACOES:
        if min(p[a, 2], p[b, 2]) >= VIS_MIN:
            cv2.line(img, (int(p[a, 0]), int(p[a, 1])), (int(p[b, 0]), int(p[b, 1])), (0, 255, 0), 3)
    for px in maos:
        for a, b in LIGACOES_MAO:
            cv2.line(img, tuple(int(v) for v in px[a]), tuple(int(v) for v in px[b]), (255, 0, 255), 1)
    pasta.mkdir(parents=True, exist_ok=True)
    cv2.imencode(".jpg", img)[1].tofile(str(pasta / f"q_{t:07.3f}.jpg"))


# ---------- análise ----------

def _xy(m, i):
    return m[:, i, :2]


def _vis(m, i):
    return m[:, i, 2]


def analisar_series(marcos, tempos, fps, camera=None, nome="", meta_extra=None, maos=None):
    """Das marcas (N,33,4) em pixels às curvas. Função pura: o autoteste a chama com marcas sintéticas."""
    com_pose = ~np.isnan(marcos[:, QUADRIL, 0])
    i0, i1 = int(np.argmax(com_pose)), len(com_pose) - int(np.argmax(com_pose[::-1]))  # do 1º ao último quadro com pessoa
    marcos, tempos = marcos[i0:i1], tempos[i0:i1]
    camera = None if camera is None else camera[i0:i1]
    maos = None if maos is None else maos[i0:i1]
    N = len(marcos)
    m = marcos.copy()
    m[m[:, :, 2] < VIS_MIN, :2] = np.nan  # ponto pouco visível vira buraco, interpolado depois
    if camera is not None and len(camera):  # tira o giro da câmera: posições no referencial do chão
        m[:, :, 0] = m[:, :, 0] - camera[:, 0:1]
        m[:, :, 1] = m[:, :, 1] - camera[:, 1:2]
    s = np.zeros((N, 33, 2))
    corpo = m[:, list(RTM_PARA_MP.values()), 1]
    corpo = corpo[~np.isnan(corpo).all(1)]
    limite = VEL_MAX / fps * float(np.nanpercentile(np.nanmax(corpo, 1) - np.nanmin(corpo, 1), 90))
    bruto = m[:, :, :2].copy()
    for i in range(33):
        m[:, i, :2] = tirar_saltos(m[:, i, :2], limite)
        for c in range(2):
            s[:, i, c] = suavizar(m[:, i, c], 1.5)
    # lado para onde a pessoa olha: ponta do pé à frente do calcanhar
    dx = np.nanmedian(np.concatenate([s[:, PONTA, 0] - s[:, CALCANHAR, 0], s[:, PONTA + 1, 0] - s[:, CALCANHAR + 1, 0]]))
    cara = 1.0 if dx >= 0 else -1.0
    def seg(a, b):
        return np.linalg.norm(s[:, a] - s[:, b], axis=1)
    comp = 0
    for l in LADOS.values():
        comp += np.nanmedian(seg(TORNOZELO + l, JOELHO + l)) + np.nanmedian(seg(JOELHO + l, QUADRIL + l)) \
            + np.nanmedian(seg(QUADRIL + l, OMBRO + l))
    altura = (comp / 2) / FRACAO_ALTURA  # px
    vis_l = {nl: float(np.nanmean(marcos[:, [QUADRIL + l, JOELHO + l, TORNOZELO + l], 3])) for nl, l in LADOS.items()}
    q = (s[:, QUADRIL] + s[:, QUADRIL + 1]) / 2
    o = (s[:, OMBRO] + s[:, OMBRO + 1]) / 2
    c = {}
    for nl, l in LADOS.items():
        c[f"joelho_{nl}"] = angulo(s[:, QUADRIL + l], s[:, JOELHO + l], s[:, TORNOZELO + l])
        c[f"quadril_{nl}"] = angulo(s[:, OMBRO + l], s[:, QUADRIL + l], s[:, JOELHO + l])
        c[f"tornozelo_{nl}"] = angulo(s[:, JOELHO + l] - s[:, TORNOZELO + l], np.zeros(2), s[:, PONTA + l] - s[:, CALCANHAR + l])  # canela x sola; 90 = neutro
        c[f"cotovelo_{nl}"] = angulo(s[:, OMBRO + l], s[:, COTOVELO + l], s[:, PUNHO + l])
        c[f"ombro_{nl}"] = angulo(s[:, QUADRIL + l], s[:, OMBRO + l], s[:, COTOVELO + l])  # 0 = braço junto do tronco
    tr = o - q  # quadril -> ombro; y da imagem cresce para baixo
    c["tronco_frente"] = np.degrees(np.arctan2(cara * tr[:, 0], -tr[:, 1]))
    faltou = np.stack([buraco_longo(np.isnan(m[:, i, 0]), 10) for i in range(33)], 1)
    for nl, l in LADOS.items():
        for k, js in (("joelho", (QUADRIL, JOELHO, TORNOZELO)), ("quadril", (OMBRO, QUADRIL, JOELHO)),
                      ("tornozelo", (JOELHO, TORNOZELO, CALCANHAR, PONTA)), ("cotovelo", (OMBRO, COTOVELO, PUNHO)),
                      ("ombro", (QUADRIL, OMBRO, COTOVELO))):
            c[f"{k}_{nl}"][faltou[:, [j + l for j in js]].any(1)] = np.nan
        if maos is not None:
            for i, k in enumerate(MAO):
                c[f"{k}_{nl}"] = suavizar(maos[:, l, i], 1.0)
                c[f"{k}_{nl}"][buraco_longo(np.isnan(maos[:, l, i]), 3)] = np.nan
    meio = (s[:, PUNHO] + s[:, PUNHO + 1]) / 2
    c["maos_nariz"] = (s[:, NARIZ, 1] - meio[:, 1]) / altura  # punhos acima do nariz = +
    c["maos_ombro"] = (o[:, 1] - meio[:, 1]) / altura  # punhos acima dos ombros = +
    c["maos_dist"] = np.linalg.norm(s[:, PUNHO] - s[:, PUNHO + 1], axis=1) / altura
    chao_y = np.nanpercentile(np.concatenate([np.maximum(s[:, CALCANHAR, 1], s[:, PONTA, 1]),
                                              np.maximum(s[:, CALCANHAR + 1, 1], s[:, PONTA + 1, 1])]), 95)
    c["quadril_x"] = cara * (q[:, 0] - q[0, 0]) / altura  # deslocamento no sentido do rosto, em H, a partir do 1º quadro
    c["quadril_y"] = (chao_y - q[:, 1]) / altura  # altura do quadril acima do chão, em H
    vq, aq = derivar(c["quadril_x"], fps)
    vqy, aqy = derivar(c["quadril_y"], fps)
    c["quadril_vx"], c["quadril_ax"], c["quadril_vy"], c["quadril_ay"] = vq, aq, vqy, aqy
    camera_gira = camera is not None and len(camera) > 1 and float(np.abs(camera[-1] - camera[0]).max()) > 0.5 * altura
    cont, spans = {}, {}
    for nl, l in LADOS.items():
        t = s[:, TORNOZELO + l]
        base = np.maximum(s[:, CALCANHAR + l, 1], s[:, PONTA + l, 1])  # ponto mais baixo do pé
        c[f"pe_{nl}_x_rel"] = cara * (t[:, 0] - q[:, 0]) / altura  # pé à frente do quadril = +
        c[f"pe_{nl}_y_rel"] = (t[:, 1] - q[:, 1]) / altura  # tornozelo abaixo do quadril = +
        c[f"pe_{nl}_alt"] = (chao_y - base) / altura  # altura do pé acima do chão, em H
        px = cara * t[:, 0] / altura
        vx, ax_ = derivar(px, fps)
        vy, ay_ = derivar(-t[:, 1] / altura, fps)
        c[f"pe_{nl}_vx"], c[f"pe_{nl}_ax"], c[f"pe_{nl}_vy"], c[f"pe_{nl}_ay"] = vx, ax_, vy, ay_
        sp = contatos((chao_y - base) / altura, None if camera_gira else np.hypot(vx, vy))
        spans[nl] = sp
        flag = np.zeros(N, int)
        for i, j in sp:
            flag[i:j] = 1
        cont[nl] = flag
        c[f"contato_{nl}"] = flag
    quadros = [{"quadro": i, "t": round(float(tempos[i] - tempos[0]), 4),
                **{k: (None if np.isnan(v[i]) else round(float(v[i]), 4)) for k, v in c.items()}} for i in range(N)]
    lado = max(vis_l, key=vis_l.get)
    gestos = gesto_dos_bracos(c["maos_nariz"], c["maos_ombro"], c["maos_dist"], c[f"cotovelo_{lado}"])
    for quadro, g in zip(quadros, gestos):
        quadro["gesto"] = str(g)
    resumo = resumir(c, spans, fps)
    meta = {"nome": nome, "fps": round(float(fps), 3), "quadros": N, "primeiro_quadro_com_pessoa": i0, "duracao_s": round(float(N / fps), 3),
            "altura_px": round(float(altura), 1), "olhando_para": "direita" if cara > 0 else "esquerda",
            "lado_visivel": lado,  # perna de cima da câmera: a mais confiável (E ou D)
            "avisos": avisos_do_trecho(s, bruto, altura, fps),
            "camera_gira": bool(camera_gira), "camera_giro_px": None if camera is None or not len(camera) else [round(float(camera[-1, 0]), 1),
                                                                               round(float(camera[-1, 1]), 1)],
            "unidades": "ângulos em graus; posições em H (altura da pessoa); velocidade em H/s; aceleração em H/s²; "
                        "tronco_frente > 0 = inclinado à frente; pe_*_x_rel > 0 = pé à frente do quadril; "
                        "pe_*_alt = altura do pé acima do chão; contato = 1 com o pé no solo; ombro = braço em relação ao tronco; "
                        "gesto = posição dos braços, só vale no instante conferido no vídeo; "
                        "com --maos: punho e dedos 180 = reto, palma 0 = virada para a câmera e 180 = dorso",
            **(meta_extra or {})}
    return {"meta": meta, "resumo": resumo, "quadros": quadros}, c, spans


def faixa(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if not len(v):
        return None
    return {"min": round(float(v.min()), 3), "p10": round(float(np.percentile(v, 10)), 3),
            "mediana": round(float(np.median(v)), 3), "p90": round(float(np.percentile(v, 90)), 3),
            "max": round(float(v.max()), 3)}


def picos_de_flexao(k, fps, sep=0.36):
    """Quadros dos mínimos locais do ângulo do joelho (picos de flexão: um por ciclo da perna), separados por >= `sep` s;
    na corrida o joelho dobra duas vezes por passada, e fica o pico mais fundo de cada janela."""
    k = np.asarray(k, float)
    lo, hi = np.nanpercentile(k, 10), np.nanpercentile(k, 90)
    if hi - lo < 25:  # perna quase reta o trecho todo: não há ciclo
        return []
    cand = [i for i in range(1, len(k) - 1) if k[i] <= k[i - 1] and k[i] < k[i + 1] and k[i] < lo + 0.4 * (hi - lo)]
    saida = []
    for i in cand:
        if not saida or i - saida[-1] >= sep * fps:
            saida.append(i)
        elif k[i] < k[saida[-1]]:
            saida[-1] = i
    return saida


def resumir(c, spans, fps):
    r = {k: faixa(v) for k, v in c.items() if not k.startswith("contato_")}
    passos = []
    for nl, sp in spans.items():
        for i, j in sp:
            passos.append({"pe": nl, "inicio_q": int(i), "fim_q": int(j), "dur_q": int(j - i),
                           "dur_s": round((j - i) / fps, 3)})
    passos.sort(key=lambda p: p["inicio_q"])
    voo = []
    ocupado = np.zeros(len(c["contato_E"]), bool)
    for sp in spans.values():
        for i, j in sp:
            ocupado[i:j] = True
    voo = [{"inicio_q": int(i), "dur_q": int(j - i)} for i, j in trechos(~ocupado, 1)]
    inicios = [p["inicio_q"] for p in passos]
    cad = None
    inicios = sorted(set(inicios))  # os dois pés podem começar no mesmo quadro (salto)
    if len(inicios) >= 3:
        cad = round(60.0 * fps / float(np.median(np.diff(inicios))), 1)  # passos por minuto (os dois pés contam)
    ciclos = {}
    for nl in "ED":
        pk = picos_de_flexao(c[f"joelho_{nl}"], fps)
        per = np.diff(pk) / fps
        ciclos[nl] = {"picos_q": [int(i) for i in pk], "periodo_s_mediana": round(float(np.median(per)), 3) if len(per) else None,
                      "flexao_no_pico_graus_mediana": round(float(np.median([c[f"joelho_{nl}"][i] for i in pk])), 1) if pk else None}
    return {"faixas": r, "contatos": passos, "sem_contato": voo, "cadencia_passos_min": cad, "ciclos_do_joelho": ciclos}


# ---------- saída ----------

def gravar(res, c, spans, fps, pasta: Path, nome: str):
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f"{nome}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    cols = list(res["quadros"][0].keys())
    with open(pasta / f"{nome}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(res["quadros"])
    grafico(res, c, spans, fps, pasta / f"{nome}.png", nome)


def grafico(res, c, spans, fps, destino: Path, nome):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    t = np.arange(len(c["tronco_frente"])) / fps
    cor = {"E": "#1f77b4", "D": "#d62728"}
    fig, ax = plt.subplots(5, 1, figsize=(11, 12), sharex=True)
    for nl in "ED":
        ax[0].plot(t, c[f"joelho_{nl}"], cor[nl], label=f"joelho {nl}")
        ax[0].plot(t, c[f"quadril_{nl}"], cor[nl], ls="--", label=f"quadril {nl}")
        ax[1].plot(t, c[f"tornozelo_{nl}"], cor[nl], label=f"tornozelo {nl}")
        ax[1].plot(t, c[f"cotovelo_{nl}"], cor[nl], ls=":", label=f"cotovelo {nl}")
        ax[3].plot(t, c[f"pe_{nl}_alt"], cor[nl], label=f"altura do pé {nl}")
        ax[3].plot(t, c[f"pe_{nl}_x_rel"], cor[nl], ls="--", label=f"pé à frente do quadril {nl}")
        for i, j in spans[nl]:
            ax[4].barh(0 if nl == "E" else 1, (j - i) / fps, left=i / fps, color=cor[nl], height=0.8)
    ax[0].set_ylabel("graus (180 = reto)")
    ax[1].set_ylabel("graus")
    ax[2].plot(t, c["tronco_frente"], "k", label="tronco à frente (graus)")
    ax2 = ax[2].twinx()
    ax2.plot(t, c["quadril_vx"], "g", label="vel. do quadril (H/s)")
    ax2.plot(t, c["quadril_ax"] / 10, "orange", label="acel. do quadril (H/s² ÷10)")
    ax2.set_ylabel("H/s")
    ax[2].set_ylabel("graus")
    ax[3].set_ylabel("H")
    ax[4].set_yticks([0, 1], ["pé E no solo", "pé D no solo"])
    ax[4].set_xlabel("segundos")
    for a in ax[:4]:
        a.grid(alpha=0.3)
        a.legend(loc="upper right", fontsize=7, ncol=2)
    ax2.legend(loc="lower right", fontsize=7)
    fig.suptitle(f"{nome} · {res['meta']['fps']} q/s · olhando para a {res['meta']['olhando_para']} · "
                 f"1 H = {res['meta']['altura_px']} px", fontsize=10)
    fig.tight_layout()
    fig.savefig(str(destino), dpi=90)
    plt.close(fig)


# ---------- referência e animação lado a lado ----------

def ler_pares(texto):
    """'0.5=0.2,1.03=1.0' -> (tempos na referência, tempos na animação), os dois crescentes."""
    p = np.array([[float(v) for v in par.split("=")] for par in texto.split(",")])
    if len(p) < 2 or (np.diff(p, axis=0) <= 0).any():
        raise SystemExit("--pares precisa de pelo menos 2 instantes, em ordem crescente nos dois vídeos")
    return p[:, 0], p[:, 1]


def comparar(ref: Path, anim: Path, pares, pasta: Path, nome, recorte=None, altura=540):
    """Grava <nome>-lado-a-lado.mp4 (referência à esquerda, no ritmo da animação) e a folha .jpg com os instantes de `pares`."""
    import cv2
    tr, ta = ler_pares(pares)
    copias = [caminho_seguro(v) for v in (ref, anim)]
    pasta.mkdir(parents=True, exist_ok=True)
    provisorio = Path(tempfile.mkdtemp(prefix="cmp_"))
    try:
        cr, ca = (cv2.VideoCapture(str(c[0])) for c in copias)
        fr, fa = cr.get(cv2.CAP_PROP_FPS), ca.get(cv2.CAP_PROP_FPS)
        if not (cr.isOpened() and ca.isOpened() and fr and fa):
            raise SystemExit("não abri um dos vídeos")

        def pronto(q, texto):
            q = cv2.resize(q, (int(round(q.shape[1] * altura / q.shape[0] / 2)) * 2, altura))
            for cor, e in (((0, 0, 0), 4), ((255, 255, 255), 1)):
                cv2.putText(q, texto, (10, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, cor, e, cv2.LINE_AA)
            return q

        marcas = {int(round(t * fa)) for t in ta}
        k, lido, atual, vw, folha = 0, -1, None, None, []
        while True:
            ok, qa = ca.read()
            if not ok or k > max(marcas):
                break
            if recorte is not None:
                h, w = qa.shape[:2]
                qa = qa[int(recorte[1] * h):int(recorte[3] * h), int(recorte[0] * w):int(recorte[2] * w)]
            if k >= min(marcas):
                t = float(np.interp(k / fa, ta, tr))
                while lido < int(round(t * fr)):  # a referência só anda para a frente
                    ok, q = cr.read()
                    if not ok:
                        break
                    atual, lido = q, lido + 1
                if atual is None:
                    raise SystemExit("a referência não tem quadros nesse trecho")
                par = np.hstack([pronto(atual, f"referencia {t:.2f}s"), pronto(qa, f"animacao {k / fa:.2f}s")])
                if vw is None:
                    vw = cv2.VideoWriter(str(provisorio / "v.mp4"), cv2.VideoWriter_fourcc(*"mp4v"), fa, par.shape[1::-1])
                vw.write(par)
                if k in marcas:
                    folha.append(par)
            k += 1
        if len(folha) < len(marcas):
            raise SystemExit("a animação acaba antes do último instante de --pares")
        vw.release()
        shutil.move(str(provisorio / "v.mp4"), str(pasta / f"{nome}-lado-a-lado.mp4"))
        folha += [np.zeros_like(folha[0])] * (len(folha) % 2)
        img = np.vstack([np.hstack(folha[i:i + 2]) for i in range(0, len(folha), 2)])
        cv2.imencode(".jpg", img)[1].tofile(str(pasta / f"{nome}-lado-a-lado.jpg"))
    finally:
        for c in copias:
            if c[1] is not None:
                shutil.rmtree(c[1], ignore_errors=True)
        shutil.rmtree(provisorio, ignore_errors=True)


# ---------- autoteste ----------

def _boneco(fps=30, seg=3.0, velocidade=0.0):
    """Marcas sintéticas (px) de uma pessoa de lado, parada, com joelho esquerdo dobrando de 170 a 110 graus e tronco 20 graus."""
    n = int(fps * seg)
    H = 400.0
    m = np.zeros((n, 33, 4))
    m[:, :, 2] = 1.0
    for k in range(n):
        ph = k / (n - 1)
        joelho = math.radians(170 - 60 * ph)
        quad = np.array([300.0 + velocidade * H * k / fps, 600 - 0.5 * H])
        tronco = math.radians(20)
        ombro = quad + 0.3 * H * np.array([math.sin(tronco), -math.cos(tronco)])
        for off in (0, 1):
            m[k, QUADRIL + off, :2] = quad
            m[k, OMBRO + off, :2] = ombro
            joe = quad + 0.25 * H * np.array([0.0, 1.0])  # coxa vertical
            m[k, JOELHO + off, :2] = joe
            dirc = np.array([-math.sin(joelho), -math.cos(joelho)])  # canela a `joelho` graus da coxa, para trás
            if off == 1:
                dirc = np.array([0.0, 1.0])  # perna direita reta
            tor = joe + 0.25 * H * dirc
            m[k, TORNOZELO + off, :2] = tor
            m[k, CALCANHAR + off, :2] = tor + [-5, 4]
            m[k, PONTA + off, :2] = tor + [30, 6]
            m[k, COTOVELO + off, :2] = ombro + [20, 40]
            m[k, PUNHO + off, :2] = ombro + [60, 40]
    return m


def autoteste():
    # 1. ângulo
    assert abs(angulo(np.array([[0., 1.]]), np.array([[0., 0.]]), np.array([[1., 0.]]))[0] - 90) < 1e-6
    # 2. derivadas de uma parábola x = 2 t² (v = 4 t, a = 4) longe das pontas
    fps = 60
    t = np.arange(120) / fps
    v, a = derivar(suavizar(2 * t ** 2, 1.0), fps)
    assert abs(v[60] - 4 * t[60]) < 0.1 and abs(a[60] - 4) < 0.3, (v[60], a[60])
    # 3. buraco interpolado
    y = np.arange(20.0)
    y[5:8] = np.nan
    assert np.isclose(suavizar(y, 0.5)[6], 6, atol=0.2)
    # 3b. troca de perna por 2 quadros sai; movimento contínuo rápido fica
    reta = np.stack([np.arange(20.0) * 9, np.zeros(20)], 1)
    troca = reta.copy()
    troca[8:10, 1] += 80
    assert not np.isnan(tirar_saltos(reta, 20)).any()
    assert list(np.flatnonzero(np.isnan(tirar_saltos(troca, 20)[:, 0]))) == [8, 9]
    # 4. contato: pé parado no chão durante os quadros 10 a 30, depois no ar
    alt = np.r_[np.zeros(40), np.linspace(0, 0.8, 20), np.linspace(0.8, 0, 20)]
    sp = contatos(alt, None)
    assert sp and sp[0][0] == 0 and 38 <= sp[0][1] <= 48, sp
    sp = contatos(alt, np.r_[np.zeros(40), np.full(40, 3.0)])
    assert sp and sp[0] == (0, 40), sp
    # 5. boneco: joelho E recuperado, tronco 20 graus, joelho D reto
    marcos = _boneco()
    res, c, spans = analisar_series(marcos, np.arange(len(marcos)) / 30, 30, nome="autoteste")
    assert abs(c["joelho_E"][0] - 170) < 2 and abs(c["joelho_E"][-1] - 110) < 2, (c["joelho_E"][0], c["joelho_E"][-1])
    assert abs(np.nanmedian(c["tornozelo_D"]) - 93.3) < 2, np.nanmedian(c["tornozelo_D"])  # canela na vertical, sola quase plana
    assert np.nanmedian(c["joelho_D"]) > 175, np.nanmedian(c["joelho_D"])
    assert picos_de_flexao(90 + 60 * np.cos(np.arange(120) * 2 * np.pi / 30), 30) == [15, 45, 75, 105]  # 1 pico a cada 1 s
    assert abs(np.nanmedian(c["tronco_frente"]) - 20) < 2, np.nanmedian(c["tronco_frente"])
    assert abs(res["meta"]["altura_px"] - 400 * (0.25 + 0.25 + 0.3) / FRACAO_ALTURA) < 40, res["meta"]["altura_px"]
    # 6. velocidade: quadril a 1 H/s no sentido do rosto
    res2, c2, _ = analisar_series(_boneco(velocidade=1.0), np.arange(90) / 30, 30)
    assert abs(np.median(c2["quadril_vx"][10:-10]) - 1.0 * 400 / res2["meta"]["altura_px"]) < 0.1, c2["quadril_vx"][40]
    # 7. ombro do boneco e a regra dos braços
    assert abs(np.nanmedian(c["ombro_E"]) - 46.6) < 2, np.nanmedian(c["ombro_E"])
    casos = np.array([[0.2, 0.3, 0.1, 120], [-0.5, -0.3, 0.03, 165], [-0.5, -0.3, 0.4, 165], [-0.5, -0.3, 0.03, 90]]).T
    assert list(gesto_dos_bracos(*casos)) == ["maos-altas", "bracos-juntos", "", ""]
    # 8. mão esquerda aberta, palma para a câmera, na linha do antebraço; e falha longa que não vira número
    mao = np.zeros((21, 3))
    for d, x in enumerate((-2.0, -1.0, 0.0, 1.0, 2.0)):  # polegar a mínimo: na mão esquerda de palma, o polegar cai à esquerda
        for j in range(4):
            mao[1 + 4 * d + j] = [x, -2.0 - j, 0]
    v = angulos_da_mao(np.array([0.0, 5.0]), mao[:, :2], mao, 0)
    assert np.allclose(v[:6], 180, atol=1) and v[6] < 1, v
    assert angulos_da_mao(np.array([0.0, 5.0]), mao[:, :2], mao, 1)[6] > 179
    sumiu = _boneco()
    sumiu[30:60, TORNOZELO, 2] = 0
    c3 = analisar_series(sumiu, np.arange(90) / 30, 30)[1]
    assert np.isnan(c3["joelho_E"][45]) and not np.isnan(c3["joelho_E"][10]) and not np.isnan(c3["joelho_D"][45])
    # 9. avisos do trecho: boneco de lado e parado não avisa nada; mão andando no fim, vista de frente e troca de pessoa avisam
    assert not res["meta"]["avisos"], res["meta"]["avisos"]
    ruim = _boneco()
    ruim[60:, PUNHO, 1] += np.arange(30) * 12
    ruim[:, [OMBRO + 1, QUADRIL + 1], 0] += 90
    ruim[45:, :, 0] += 300
    av = " ".join(analisar_series(ruim, np.arange(90) / 30, 30)[0]["meta"]["avisos"])
    assert "cortado no fim" in av and "cortado no começo" not in av and "de frente" in av and "quadro 45" in av, av
    # 10. saída em pasta com acento + vídeo sintético em pasta com acento (leitura do arquivo e recusa sem pessoa)
    import cv2
    base = Path(tempfile.mkdtemp(prefix="mov_teste_")) / "Programação"
    base.mkdir()
    gravar(res, c, spans, 30, base / "saida", "t")
    for e in ("json", "csv", "png"):
        assert (base / "saida" / f"t.{e}").stat().st_size > 100, e
    vid = base / "vídeo sintético.mp4"
    vw = cv2.VideoWriter(str(vid.with_name("tmp.mp4")), cv2.VideoWriter_fourcc(*"mp4v"), 30, (320, 240))
    for k in range(40):
        vw.write(np.full((240, 320, 3), k * 3, np.uint8))
    vw.release()
    vid.with_name("tmp.mp4").rename(vid)
    comparar(vid, vid, "0.1=0.1,0.5=0.9", base / "saida", "par")  # o vídeo com ele mesmo, a referência na metade do ritmo
    for e in ("mp4", "jpg"):
        assert (base / "saida" / f"par-lado-a-lado.{e}").stat().st_size > 100, e
    try:
        extrair(vid, 0.2, 1.0, "maior", 30)
        raise AssertionError("era para recusar vídeo sem pessoa")
    except SystemExit as e:
        assert "não detectada" in str(e), e
    shutil.rmtree(base.parent, ignore_errors=True)
    print("autoteste ok (ângulo, derivadas, buracos, contato, boneco, velocidade, saída e vídeo em pasta com acento)")


# ---------- linha de comando ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", nargs="?")
    ap.add_argument("--ini", type=float, default=0.0, help="início do trecho, em segundos")
    ap.add_argument("--fim", type=float, default=None, help="fim do trecho, em segundos")
    ap.add_argument("--pessoa", default="maior", help="maior | esquerda | direita | centro | X,Y (frações do quadro no 1º quadro)")
    ap.add_argument("--nome", default=None)
    ap.add_argument("--saida", default=None, help="pasta de saída (padrão: ao lado do vídeo)")
    ap.add_argument("--fps", type=float, default=30.0, help="quadros por segundo analisados (padrão 30, o do rig)")
    ap.add_argument("--lento", type=float, default=1.0, help="o vídeo está N vezes mais lento que o real (câmera lenta): "
                    "tempos e velocidades saem em tempo real")
    ap.add_argument("--recorte", default=None, help="x0,y0,x1,y1 em frações do quadro: analisa só essa região (painel de vídeo com várias vistas); com --comparar, recorta a animação")
    ap.add_argument("--ampliar", type=float, default=1.0, help="amplia o recorte N vezes antes da pose (pessoa pequena)")
    ap.add_argument("--sem-camera", action="store_true", help="não compensar giro da câmera")
    ap.add_argument("--depurar", default=None, help="pasta para quadros com esqueleto (conferência; fica fora da entrega)")
    ap.add_argument("--cada", type=int, default=15, help="com --depurar, grava 1 a cada N quadros (1 = todos)")
    ap.add_argument("--maos", action="store_true", help="mede também punho, dedos e palma (pessoa grande e mão nítida no quadro)")
    ap.add_argument("--comparar", default=None, help="animação para pôr ao lado da referência (pede --pares)")
    ap.add_argument("--pares", default=None, help="instantes que casam, em segundos: referência=animação, separados por vírgula")
    ap.add_argument("--autoteste", action="store_true")
    a = ap.parse_args()
    if a.autoteste:
        return autoteste()
    if not a.video:
        ap.error("diga o vídeo ou use --autoteste")
    video = Path(a.video).resolve()
    nome = a.nome or video.stem
    if a.comparar:
        if not a.pares:
            ap.error("--comparar pede --pares, por exemplo 1.03=1.00,1.26=1.08")
        pasta = Path(a.saida) if a.saida else Path(a.comparar).resolve().parent
        comparar(video, Path(a.comparar).resolve(), a.pares, pasta, nome,
                 [float(v) for v in a.recorte.split(",")] if a.recorte else None)
        return print(f"gravado em {pasta}\\{nome}-lado-a-lado.mp4 e .jpg")
    marcos, tempos, fps, (W, H), cam, taxa, maos = extrair(video, a.ini, a.fim, a.pessoa, a.fps,
                                                      Path(a.depurar) if a.depurar else None,
                                                      recorte=[float(v) for v in a.recorte.split(",")] if a.recorte else None,
                                                      ampliar=a.ampliar, cada=max(1, a.cada), com_maos=a.maos)
    if a.lento != 1.0:  # câmera lenta: o que o vídeo mostra em N s aconteceu em 1 s
        tempos, fps = tempos / a.lento, fps * a.lento
    meta = {"video": video.name, "trecho_s": [a.ini, a.fim], "lento": a.lento, "pessoa": a.pessoa, "quadro_px": [W, H], "recorte": a.recorte,
            "quadros_com_pose": round(float(taxa), 3)}
    res, c, spans = analisar_series(marcos, tempos, fps, None if a.sem_camera else cam, nome, meta, maos)
    pasta = Path(a.saida) if a.saida else video.parent
    gravar(res, c, spans, fps, pasta, nome)
    r = res["resumo"]["faixas"]
    print(f"{nome}: {res['meta']['quadros']} quadros a {fps:.1f} q/s, pose em {taxa:.0%} deles, olhando para a "
          f"{res['meta']['olhando_para']}, giro da câmera {res['meta']['camera_giro_px']} px")
    print(f"  tronco à frente mediana {r['tronco_frente']['mediana']}° (p10 {r['tronco_frente']['p10']}, p90 "
          f"{r['tronco_frente']['p90']}); joelho E {r['joelho_E']['min']}-{r['joelho_E']['max']}°, "
          f"joelho D {r['joelho_D']['min']}-{r['joelho_D']['max']}°; contatos {len(res['resumo']['contatos'])}; "
          f"cadência {res['resumo']['cadencia_passos_min']}")
    for av in res["meta"]["avisos"]:
        print(f"  AVISO: {av}")
    print(f"  gravado em {pasta}\\{nome}.json/.csv/.png")


if __name__ == "__main__":
    saida_utf8()
    main()
