"""Detector de rosto da skill (equipe, 2026-11-28): YuNet do OpenCV, no lugar do Haar, que saiu do OpenCV 5.
O modelo (opencv_zoo, MIT) fica em ../modelos/ e é lido em memória, porque o OpenCV não abre caminho com acento.
"""
import os
from pathlib import Path

os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
import cv2  # noqa: E402
import numpy as np  # noqa: E402

MODELO = Path(__file__).resolve().parent.parent / "modelos" / "face_detection_yunet_2023mar.onnx"
_det = None


def achar_rostos(img_bgr, tamanho_min_frac=0.05, limiar=0.7):
    """Caixas (x, y, w, h) em pixels dos rostos com largura >= tamanho_min_frac da largura do quadro."""
    global _det
    if _det is None:
        _det = cv2.FaceDetectorYN.create("onnx", np.fromfile(MODELO, np.uint8), np.array([], np.uint8),
                                         (320, 320), limiar, 0.3, 50)
    h, w = img_bgr.shape[:2]
    escala = min(1.0, 960 / max(h, w))  # quadro 4K detecta igual em 960 px e muito mais rápido
    p = cv2.resize(img_bgr, (round(w * escala), round(h * escala))) if escala < 1 else img_bgr
    _det.setInputSize((p.shape[1], p.shape[0]))
    _, achados = _det.detect(p)
    caixas = []
    for a in achados if achados is not None else []:
        x, y, fw, fh = (float(v) / escala for v in a[:4])
        if fw >= w * tamanho_min_frac:
            caixas.append((max(0, int(x)), max(0, int(y)), int(fw), int(fh)))
    return caixas
