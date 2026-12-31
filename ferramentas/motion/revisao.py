"""Triagem local, sem aprovar o vídeo. Tempos absolutos em segundos.

python revisao.py plano.json --anterior anterior.json --video final.mp4
python revisao.py --video final.mp4 --cortes 67.2 71.73
O plano contém duration e scenes. Cada cena tem start, end, transition,
style, hook, subject e motion (lista de segundos). hold=true indica pausa
deliberada. Use brand para evitar comparações entre marcas diferentes.
"""
import argparse
import json
import math
from pathlib import Path


def seconds(value):
    if type(value) not in (int, float) or not math.isfinite(value) or value < 0:
        raise ValueError(f"Tempo inválido: {value!r}")
    return value


def norm(scene, key):
    value = scene.get(key, "")
    if not isinstance(value, str):
        raise ValueError(f"{key} precisa ser texto")
    return " ".join(value.casefold().split())


def audit(plan, previous=(), gap=2):
    duration = seconds(plan["duration"])
    scenes = plan["scenes"]
    if not isinstance(scenes, list) or not scenes or not seconds(gap):
        raise ValueError("Forneça cenas e limite de pausa positivo")
    alerts, comparisons = [], []
    end = 0
    last = ""
    run = 0
    keys = ("hook", "style", "subject", "transition")
    for i, scene in enumerate(scenes):
        start, stop = seconds(scene["start"]), seconds(scene["end"])
        if start < end - 1e-6 or stop <= start or stop > duration + 1e-6:
            raise ValueError(f"Cena {i+1} fora de ordem, sobreposta ou fora da duração")
        if start - end > 1e-6:
            alerts.append(dict(tipo="sem_cena", t=end, fim=start))
        end = stop
        missing = [k for k in keys if not norm(scene, k) and (k != "hook" or not i)]
        if missing:
            alerts.append(dict(tipo="campos_ausentes", t=start, campos=missing))
        transition = norm(scene, "transition")
        run = run + 1 if transition == last else 1
        last = transition
        if run >= 3 and transition:
            alerts.append(dict(tipo="transicao_repetida", t=start, vezes=run, nome=transition))
        if type(scene.get("hold", False)) is not bool or not isinstance(scene.get("motion", []), list):
            raise ValueError("hold deve ser booleano e motion uma lista")
        cursor = start
        for point in sorted(seconds(m) for m in scene.get("motion", [])) + [stop]:
            if not start <= point <= stop:
                raise ValueError(f"Movimento fora da cena {i+1}")
            if not scene.get("hold") and point - cursor > gap + 1e-6:
                alerts.append(dict(tipo="sem_acao_marcada", t=cursor, fim=point))
            cursor = point
    if duration - end > 1e-6:
        alerts.append(dict(tipo="sem_cena", t=end, fim=duration))
    for name, old in previous:
        if len(comparisons) >= 3:
            raise ValueError("Informe até três anteriores, do mais recente ao mais antigo")
        if not old["scenes"] or norm(plan, "brand") != norm(old, "brand"):
            raise ValueError(f"Verifique cenas e marca em {name}")
        same = []
        for key in keys:
            current = [norm(s, key) for s in scenes]
            other = [norm(s, key) for s in old["scenes"]]
            if key == "hook":
                current, other = current[:1], other[:1]
            if all(current) and current == other:
                same.append(key)
        comparisons.append(dict(arquivo=name, iguais=same, duracao=seconds(old["duration"])))
        if "hook" in same or len(same) >= 2:
            alerts.append(dict(tipo="semelhanca", t=scenes[0]["start"], arquivo=name, campos=same))
    return dict(alertas=alerts, anteriores=comparisons, faltam_anteriores=3-len(comparisons),
                marca=norm(plan, "brand") or "não verificada")


def compare(a, b, t):
    """Usa bordas como aproximação do fundo. Escala global, sem identificar pessoas."""
    import cv2
    import numpy as np
    diff = cv2.absdiff(a, b).mean(axis=2)
    w = max(1, diff.shape[1] // 8)
    edges = float((diff[:, :w].mean() + diff[:, -w:].mean()) / 2)
    changed = float((diff > 25).mean())
    scale = None
    if diff.mean() > 1:
        detector = cv2.SIFT_create(nfeatures=450) if hasattr(cv2, "SIFT_create") else cv2.ORB_create(nfeatures=450)
        (ka, da), (kb, db) = [detector.detectAndCompute(x, None) for x in (a, b)]
        if da is not None and db is not None and len(db) >= 2:
            pairs = cv2.BFMatcher(detector.defaultNorm()).knnMatch(da, db, k=2)
            good = [p[0] for p in pairs if len(p) == 2 and p[0].distance < .75*p[1].distance]
            if len(good) >= 10:
                src = np.float32([ka[m.queryIdx].pt for m in good])
                dst = np.float32([kb[m.trainIdx].pt for m in good])
                mat, mask = cv2.estimateAffinePartial2D(src, dst, ransacReprojThreshold=2)
                if mat is not None and mask.sum() >= max(8, .6*len(good)):
                    scale = round(float(np.linalg.norm(mat[:, 0])), 3)
    flags = []
    if changed > .25:
        flags.append("mudanca_visual")
    if edges > 20:
        flags.append("mudanca_nas_bordas")
    if scale is not None and not .85 <= scale <= 1.15:
        flags.append("salto_de_escala")
    return dict(t=round(t, 5), fracao_alterada=round(changed, 4), delta_bordas=round(edges, 2),
                escala_estimada=scale, alertas=flags)


def cuts(video, times):
    import cv2
    cap = cv2.VideoCapture(str(video))
    try:
        fps = cap.get(cv2.CAP_PROP_FPS)
        if not cap.isOpened() or not fps or not times:
            raise ValueError("Forneça vídeo legível de FPS constante e ao menos um corte")
        frames = sorted({math.floor(seconds(t)*fps+.5) for t in times})
        out = []
        for frame in frames:
            if frame < 1 or not cap.set(cv2.CAP_PROP_POS_FRAMES, frame-1):
                raise ValueError(f"Corte inválido no quadro {frame}")
            pair = []
            for _ in range(2):
                ok, img = cap.read()
                if not ok:
                    raise ValueError(f"Corte fora do vídeo no quadro {frame}")
                factor = min(1, 512 / max(img.shape[:2]))
                pair.append(cv2.resize(img, None, fx=factor, fy=factor, interpolation=cv2.INTER_AREA))
            out.append(compare(*pair, frame/fps))
        return out
    finally:
        cap.release()


def load(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("scenes"), list) or not all(
            isinstance(s, dict) for s in data["scenes"]):
        raise ValueError(f"Esperava um objeto com lista scenes em {path}")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("plano", type=Path, nargs="?")
    parser.add_argument("--anterior", type=Path, action="append", default=[])
    parser.add_argument("--pausa", type=float, default=2)
    parser.add_argument("--video", type=Path)
    parser.add_argument("--cortes", nargs="+", type=float)
    args = parser.parse_args()
    if not args.plano and (args.anterior or not args.cortes) or args.cortes and not args.video:
        parser.error("Informe o plano ou --video com --cortes")
    try:
        report = {"aviso": "Triagem, sem aprovação. Conferir intenção, áudio e continuidade local manualmente."}
        times = args.cortes
        if args.plano:
            plan = load(args.plano)
            report.update(audit(plan, [(p.name, load(p)) for p in args.anterior], args.pausa))
            if not times:
                times = [s["start"] for s in plan["scenes"][1:]]
        if args.video:
            report["cortes"] = cuts(args.video, times) if times else []
            if not times:
                report["aviso_video"] = "Sem transições declaradas. Vídeo não medido."
        print(json.dumps(report, allow_nan=False))
    except (ValueError, OSError, ImportError, KeyError, TypeError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
