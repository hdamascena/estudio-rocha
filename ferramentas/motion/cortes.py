"""Propõe cortes para vídeo falado. Não altera a mídia. Tempos em segundos."""
import argparse
import json
import math
from pathlib import Path
import re
import subprocess


def palavras(dados, duracao):
    if isinstance(dados, dict):
        dados = dados.get("segments", dados.get("words"))
    if not isinstance(dados, list) or not dados:
        raise ValueError("Esperada transcrição por palavra.")
    anterior = 0
    for bloco in dados:
        itens = bloco.get("words", [bloco])
        if not itens:
            raise ValueError("Segmento sem tempos por palavra.")
        for item in itens:
            texto = item.get("w", item.get("word", item.get("text", ""))).strip()
            a = float(item.get("s", item.get("start")))
            b = float(item.get("e", item.get("end")))
            if not texto or not anterior <= a <= b <= duracao:
                raise ValueError("Tempos fora de ordem, sobrepostos ou inconsistentes.")
            anterior = b
            yield a, b, texto


def silencios(midia):
    """Uma passagem somente pelo áudio. Não confundir ausência de palavras com silêncio."""
    proc = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-nostats", "-i", str(midia.resolve(strict=True)),
         "-map", "0:a:0", "-af", "silencedetect=n=-40dB:d=0.38", "-f", "null", "-"],
        capture_output=True, check=True, encoding="utf-8", errors="replace")
    inicio = None
    for tipo, tempo in re.findall(r"silence_(start|end): ([0-9.eE+-]+)", proc.stderr):
        if tipo == "start":
            inicio = float(tempo)
        elif inicio is not None:
            yield inicio, float(tempo)
            inicio = None


def tokens(lista):
    return re.findall(r"\w+", " ".join(lista).casefold())


def propor(dados, duracao, fps=30, audio=(), retomadas=False):
    if not (math.isfinite(duracao) and duracao > 0 and 1 <= fps <= 240):
        raise ValueError("Duração ou FPS inválidos.")
    frases = []
    for a, b, texto in palavras(dados, duracao):
        if not frases or a - frases[-1][1] >= .38 or re.search(r"[.!?]$", frases[-1][2][-1]):
            frases.append([a, b, []])
        frases[-1][1] = b
        frases[-1][2].append(texto)
    marcas, remover = [], []
    intervalos = iter(audio)
    silencio = next(intervalos, None)
    for i, (a, b, termos) in enumerate(frases[:-1]):
        c, _, outros = frases[i + 1]
        while silencio and silencio[1] <= b:
            silencio = next(intervalos, None)
        # Repetições consecutivas e literais. Preservar por padrão mesmo quando idênticas.
        chave = tokens(termos)
        if len(chave) >= 4 and c - b <= 8 and chave == tokens(outros):
            inicio = max(frases[i - 1][1] + .1 if i else 0, a - .1)
            fim = c - .1
            livre = inicio <= a and fim >= b and (not i or a - frases[i - 1][1] >= .2)
            sugerir = retomadas and livre and c - b >= .2
            marcas.append(dict(tipo="retomada", inicio=a, fim=b, alternativa=c,
                               proposta=sugerir, trecho=" ".join(termos)[:100]))
            if sugerir:
                # Evita sobras de poucos quadros entre pausa e retomada descartada.
                if remover and inicio - remover[-1][1] < .1:
                    inicio = remover.pop()[0]
                remover.append((inicio, fim))
                continue
        if c - b >= .38:
            lo, hi = b + .15, c - .15
            if silencio:
                lo, hi = max(lo, silencio[0] + .1), min(hi, silencio[1] - .1)
            ok = silencio is not None and math.floor(hi * fps) > math.ceil(lo * fps)
            marcas.append(dict(tipo="pausa", inicio=b, fim=c, proposta=ok))
            if ok:
                remover.append((lo, hi))
    cortes, pos = [], 0
    for lo, hi in remover:
        inicio = math.ceil(round(lo * fps, 8)) / fps
        fim = math.floor(round(hi * fps, 8)) / fps
        if inicio >= fim:
            continue
        if inicio > pos:
            cortes.append(dict(id=len(cortes)+1, inicio=pos, fim=inicio))
        pos = max(pos, fim)
    if pos < duracao:
        cortes.append(dict(id=len(cortes)+1, inicio=pos, fim=duracao))
    return dict(status="REVISAR", duracao=duracao, fps=fps, cortes=cortes, marcadores=marcas)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("transcricao", type=Path)
    p.add_argument("-o", "--saida", required=True, type=Path, help="Novo JSON de proposta")
    p.add_argument("--duracao", required=True, type=float, help="Duração total do bruto em segundos")
    p.add_argument("--fps", type=float, default=30)
    p.add_argument("--midia", type=Path, help="Verificar pausas com FFmpeg e sugerir aparos")
    p.add_argument("--retomadas", action="store_true", help="Propor remoção do primeiro take repetido")
    args = p.parse_args()
    try:
        plano = propor(json.loads(args.transcricao.read_text(encoding="utf-8-sig")),
                       args.duracao, args.fps, silencios(args.midia) if args.midia else (), args.retomadas)
        with args.saida.open("x", encoding="utf-8") as f:
            json.dump(plano, f, ensure_ascii=False, indent=2)
        print(f"REVISAR {len(plano['marcadores'])} marcadores e {len(plano['cortes'])} segmentos mantidos")
    except (OSError, ValueError, TypeError, AttributeError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
