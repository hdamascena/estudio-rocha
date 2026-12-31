#!/usr/bin/env python3
"""Audita cortes_vNN.json contra a transcricao por palavra antes de aplicar cortes.

Detecta:
- repeticoes/gaguejos consecutivos (1 a 4 palavras) dentro dos trechos mantidos;
- silencios residuais >= --max-silencio (padrao 0.38s) dentro dos trechos mantidos.

Com --aparar-silencios, divide trechos ao redor de silencios longos preservando
--folga (padrao 0.10s, perfil-edicao.md) nas bordas e grava o JSON limpo.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path


def normalizar_palavra(texto: str) -> str:
    sem_acento = "".join(
        c for c in unicodedata.normalize("NFD", texto.lower()) if unicodedata.category(c) != "Mn"
    )
    return re.sub(r"[^a-z0-9]+", "", sem_acento)


def extrair_palavras(dados: object) -> list[dict[str, float | str]]:
    palavras: list[dict[str, float | str]] = []
    if isinstance(dados, dict):
        if isinstance(dados.get("words"), list):
            origem = dados["words"]
        elif isinstance(dados.get("segments"), list):
            origem = [w for seg in dados["segments"] for w in (seg.get("words") or [])]
        else:
            origem = []
    elif isinstance(dados, list):
        origem = []
        for item in dados:
            if isinstance(item, dict) and isinstance(item.get("words"), list):
                origem.extend(item["words"])
            elif isinstance(item, dict) and ("w" in item or "word" in item):
                origem.append(item)
    else:
        origem = []

    for w in origem:
        if not isinstance(w, dict):
            continue
        texto = str(w.get("w") if "w" in w else w.get("word", "")).strip()
        s = w.get("s") if "s" in w else w.get("start")
        e = w.get("e") if "e" in w else w.get("end")
        if texto and s is not None and e is not None:
            palavras.append({"w": texto, "s": float(s), "e": float(e)})
    palavras.sort(key=lambda item: float(item["s"]))
    return palavras


def extrair_cortes(dados: object) -> tuple[list[dict], str | None]:
    if isinstance(dados, list):
        return dados, None
    if isinstance(dados, dict):
        for chave in ("cortes", "segments", "cuts"):
            if isinstance(dados.get(chave), list):
                return dados[chave], chave
    raise ValueError("Formato de cortes.json nao reconhecido (esperado lista ou dict com cortes/segments/cuts).")


def limites_corte(seg: dict) -> tuple[float, float]:
    ini = seg.get("inicio") if "inicio" in seg else seg.get("start")
    fim = seg.get("fim") if "fim" in seg else seg.get("end")
    if ini is None or fim is None:
        raise ValueError(f"Segmento sem inicio/fim ou start/end: {seg}")
    return float(ini), float(fim)


def set_limites(seg: dict, ini: float, fim: float) -> dict:
    novo = dict(seg)
    if "inicio" in novo or "start" not in novo:
        novo["inicio"] = round(ini, 3)
        novo["fim"] = round(fim, 3)
        novo.pop("start", None)
        novo.pop("end", None)
    else:
        novo["start"] = round(ini, 3)
        novo["end"] = round(fim, 3)
    return novo


def fmt_tempo(segundos: float) -> str:
    m = int(segundos // 60)
    s = segundos - m * 60
    return f"{m:02d}:{s:05.2f}"


def auditar(
    cortes: list[dict],
    palavras: list[dict[str, float | str]],
    max_silencio: float = 0.38,
    folga: float = 0.10,
    aparar_silencios: bool = False,
) -> tuple[list[dict], list[str], list[str]]:
    alertas_rep: list[str] = []
    alertas_sil: list[str] = []
    novos_cortes: list[dict] = []

    for idx, seg in enumerate(cortes, start=1):
        ini, fim = limites_corte(seg)
        if fim <= ini:
            continue
        p_seg = [p for p in palavras if float(p["e"]) > ini and float(p["s"]) < fim]

        # 1. Repeticoes consecutivas de 1 a 4 palavras
        tokens = [(normalizar_palavra(str(p["w"])), p) for p in p_seg]
        tokens = [(t, p) for t, p in tokens if t]
        i = 0
        while i < len(tokens):
            achou = False
            for n in (4, 3, 2, 1):
                if i + 2 * n <= len(tokens):
                    bloco_a = [tokens[k][0] for k in range(i, i + n)]
                    bloco_b = [tokens[k][0] for k in range(i + n, i + 2 * n)]
                    if bloco_a == bloco_b:
                        t_rep = float(tokens[i][1]["s"])
                        trecho = " ".join(str(tokens[k][1]["w"]) for k in range(i, i + n))
                        alertas_rep.append(
                            f"REPETICAO seg#{idx} {fmt_tempo(t_rep)}: '{trecho}' repetido"
                        )
                        i += 2 * n
                        achou = True
                        break
            if not achou:
                i += 1

        # 2. Silencios residuais internos
        silencios_seg: list[tuple[float, float]] = []
        for a, b in zip(p_seg, p_seg[1:]):
            gap = float(b["s"]) - float(a["e"])
            if gap >= max_silencio:
                silencios_seg.append((float(a["e"]), float(b["s"])))
                alertas_sil.append(
                    f"SILENCIO  seg#{idx} {fmt_tempo(float(a['e']))}->{fmt_tempo(float(b['s']))} ({gap:.2f}s)"
                )

        if aparar_silencios and silencios_seg:
            cursor = ini
            for s_ini, s_fim in silencios_seg:
                corte_a = min(fim, s_ini + folga)
                corte_b = max(ini, s_fim - folga)
                if corte_a - cursor >= 0.15:
                    novos_cortes.append(set_limites(seg, cursor, corte_a))
                cursor = corte_b
            if fim - cursor >= 0.15:
                novos_cortes.append(set_limites(seg, cursor, fim))
        else:
            novos_cortes.append(seg)

    return novos_cortes, alertas_rep, alertas_sil


def autoteste() -> int:
    palavras = [
        {"w": "hoje", "s": 0.0, "e": 0.3},
        {"w": "vamos", "s": 0.35, "e": 0.6},
        {"w": "vamos", "s": 0.65, "e": 0.9},
        {"w": "treinar", "s": 1.6, "e": 2.0},
    ]
    cortes = [{"id": 1, "inicio": 0.0, "fim": 2.1}]
    novos, reps, sils = auditar(cortes, palavras, max_silencio=0.38, folga=0.10, aparar_silencios=True)
    assert len(reps) == 1, f"Esperava 1 repeticao, veio {reps}"
    assert len(sils) == 1, f"Esperava 1 silencio, veio {sils}"
    assert len(novos) == 2, f"Esperava 2 segmentos apos aparar, veio {novos}"
    assert novos[0]["fim"] == 1.0 and novos[1]["inicio"] == 1.5, f"Bordas inesperadas: {novos}"
    print("OK    auditar-cortes.py autoteste")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Audita cortes contra transcricao por palavra.")
    parser.add_argument("-c", "--cortes", type=Path, help="Arquivo cortes_vNN.json")
    parser.add_argument("-t", "--transcricao", type=Path, help="Arquivo transcricao-palavras.json")
    parser.add_argument("--max-silencio", type=float, default=0.38, help="Limiar de silencio em segundos (padrao 0.38)")
    parser.add_argument("--folga", type=float, default=0.10, help="Folga nas bordas ao aparar (padrao 0.10)")
    parser.add_argument("--aparar-silencios", action="store_true", help="Divide trechos removendo silencios >= limiar")
    parser.add_argument("-o", "--saida", type=Path, help="Arquivo de saida (se omitido, sobrescreve --cortes)")
    parser.add_argument("--autoteste", action="store_true", help="Executa autochecagem sem arquivos externos")
    args = parser.parse_args()

    if args.autoteste:
        return autoteste()

    if not args.cortes or not args.transcricao:
        parser.error("Informe --cortes e --transcricao (ou --autoteste).")

    dados_cortes = json.loads(args.cortes.read_text(encoding="utf-8"))
    dados_transc = json.loads(args.transcricao.read_text(encoding="utf-8"))
    cortes, chave = extrair_cortes(dados_cortes)
    palavras = extrair_palavras(dados_transc)

    novos, reps, sils = auditar(
        cortes,
        palavras,
        max_silencio=args.max_silencio,
        folga=args.folga,
        aparar_silencios=args.aparar_silencios,
    )

    for linha in reps:
        print(linha)
    for linha in sils:
        print(linha)

    if args.aparar_silencios:
        destino = args.saida or args.cortes
        if chave is None:
            payload: object = novos
        else:
            payload = dict(dados_cortes)
            payload[chave] = novos
        destino.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK    cortes aparados salvos em {destino} ({len(cortes)} -> {len(novos)} segmentos)")

    if reps:
        print(f"FALHA {len(reps)} repeticao(oes) para revisar em {args.cortes}")
        return 1
    if sils and not args.aparar_silencios:
        print(f"ALERTA {len(sils)} silencio(s) >= {args.max_silencio:.2f}s (use --aparar-silencios para limpar)")
        return 1

    print(f"OK    auditoria limpa ({len(novos)} segmentos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
