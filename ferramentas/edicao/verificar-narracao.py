"""Compara a fala reconhecida no vídeo com uma legenda de referência em português."""

import argparse
import json
import re
import subprocess
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Palavra:
    texto: str
    inicio: float
    fim: float


TEMPO_SRT = re.compile(r"(\d+:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d+:\d{2}:\d{2}[,.]\d{3})")
TOKEN = re.compile(r"[^\W_]+", re.UNICODE)
NUMEROS = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove vinte".split()
VARIANTES = {"ce": "voce", "ces": "voces", "pra": "para", "ta": "esta", "tao": "estao"}


def normalizar(texto):
    if texto.isdecimal() and len(texto) <= 2 and int(texto) < len(NUMEROS):
        texto = NUMEROS[int(texto)]
    texto = "".join(c for c in unicodedata.normalize("NFD", texto.casefold()) if not unicodedata.combining(c))
    return VARIANTES.get(texto, texto)


def em_segundos(horario):
    horas, minutos, segundos = horario.replace(",", ".").split(":")
    return int(horas) * 3600 + int(minutos) * 60 + float(segundos)


def relogio(segundos):
    minutos, milissegundos = divmod(round(segundos * 1000), 60000)
    return f"{minutos:02d}:{milissegundos / 1000:06.3f}"


def ler_legenda(arquivo):
    blocos = []
    for bloco in re.split(r"\n\s*\n", arquivo.read_text(encoding="utf-8-sig").strip()):
        faixa = TEMPO_SRT.search(bloco)
        if not faixa:
            continue
        inicio, fim = map(em_segundos, faixa.groups())
        texto = re.sub(r"<[^>]*>|\{\\[^}]*\}|\[[^\]]*\]", "", bloco[faixa.end():].partition("\n")[2])
        palavras = TOKEN.findall(texto)
        if palavras and fim > inicio:
            blocos.append((inicio, fim, palavras))
    if not blocos:
        raise ValueError("A legenda SRT não contém trechos de fala com horários válidos.")
    return sorted(blocos)


def transcrever(video, modelo, threads):
    import numpy as np
    from faster_whisper import WhisperModel

    pcm = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(video), "-map", "0:a:0", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout
    if not pcm:
        raise ValueError("A faixa de áudio está vazia.")
    reconhecedor = WhisperModel(modelo, device="cpu", compute_type="int8", cpu_threads=threads, local_files_only=True)
    segmentos, _ = reconhecedor.transcribe(
        np.frombuffer(pcm, dtype=np.float32), language="pt", word_timestamps=True,
        condition_on_previous_text=False, vad_filter=True,
    )
    palavras = [Palavra(p.word.strip(), p.start, p.end) for trecho in segmentos for p in trecho.words or []]
    return palavras, len(pcm) / 64000


def alinhar(blocos, reconhecidas, margem):
    # Encontra a sequência de coincidências com maior pontuação. Cada palavra é
    # usada uma vez, inclusive quando duas legendas compartilham uma fronteira.
    # O índice cumulativo guarda a melhor sequência que termina antes de j.
    from bisect import bisect_left, bisect_right

    ouvido = [((p.inicio + p.fim) / 2, normalizar(t)) for p in reconhecidas for t in TOKEN.findall(p.texto)]
    ouvido.sort(key=lambda item: item[0])
    tempos = [tempo for tempo, _ in ouvido]
    melhores = [(0.0, None)] * (len(ouvido) + 1)

    def buscar(j):
        melhor = (0.0, None)
        while j:
            melhor = max(melhor, melhores[j], key=lambda item: item[0])
            j -= j & -j
        return melhor

    for indice, (inicio, fim, esperadas) in enumerate(blocos):
        esquerda = bisect_left(tempos, inicio - margem)
        direita = bisect_right(tempos, fim + margem)
        for posicao, texto in enumerate(esperadas):
            chave = normalizar(texto)
            alvo = inicio + (fim - inicio) * (posicao + 0.5) / len(esperadas)
            for j in range(direita - 1, esquerda - 1, -1):
                tempo, reconhecida = ouvido[j]
                if reconhecida != chave:
                    continue
                pontos, anterior = buscar(j)
                registro = (pontos + 1 - 0.1 * min(abs(tempo - alvo), 3), (indice, posicao, anterior))
                k = j + 1
                while k < len(melhores):
                    if registro[0] > melhores[k][0]:
                        melhores[k] = registro
                    k += k & -k

    coincidencias = set()
    _, passo = buscar(len(ouvido))
    while passo:
        indice, posicao, passo = passo
        coincidencias.add((indice, posicao))
    return coincidencias


def comparar(blocos, reconhecidas, duracao, margem):
    coincidencias = alinhar(blocos, reconhecidas, margem)
    resultados = []
    for indice, (inicio, fim, esperado) in enumerate(blocos):
        if inicio >= duracao:
            continue
        distintos = [i for i in range(len(esperado)) if (indice, i) not in coincidencias]
        if not distintos:
            continue
        ouvido = [p.texto for p in reconhecidas if inicio <= (p.inicio + p.fim) / 2 <= fim]
        resultados.append({
            "inicio": inicio, "fim": min(fim, duracao), "legenda": " ".join(esperado),
            "reconhecido": " ".join(ouvido), "palavras_divergentes": [esperado[i] for i in distintos],
            "cobertura": (len(esperado) - len(distintos)) / len(esperado),
            "prioridade": "alta" if len(distintos) >= 3 and len(distintos) / len(esperado) >= 0.5 else "revisar",
        })
    return resultados


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("video", type=Path)
    cli.add_argument("legenda", type=Path, help="SRT sincronizado com esta versão do vídeo")
    cli.add_argument("--modelo", default="medium", help="modelo multilíngue já em cache ou caminho local")
    cli.add_argument("--threads", type=int, default=4)
    cli.add_argument("--margem", type=float, default=1.2, help="tolerância de fronteira, em segundos")
    cli.add_argument("--json", type=Path, help="salva também os detalhes e tempos reconhecidos")
    args = cli.parse_args()
    if args.threads < 1 or not 0 <= args.margem <= 2:
        cli.error("Use pelo menos uma thread e margem entre 0 e 2 segundos.")
    try:
        blocos = ler_legenda(args.legenda)
        palavras, duracao = transcrever(args.video, args.modelo, args.threads)
        if max(fim for _, fim, _ in blocos) > duracao + 2:
            raise ValueError("A legenda ultrapassa a duração do áudio em mais de dois segundos. Confira a versão dos arquivos.")
        resultados = comparar(blocos, palavras, duracao, args.margem)
        if args.json:
            dados = {"video": args.video.name, "legenda": args.legenda.name, "modelo": args.modelo,
                     "duracao": duracao, "trechos_legenda": len(blocos), "alertas": resultados,
                     "palavras_reconhecidas": [vars(p) for p in palavras]}
            args.json.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    except subprocess.CalledProcessError as erro:
        detalhe = (erro.stderr or b"").decode(errors="replace").strip()
        cli.exit(2, f"Falha ao ler a faixa de áudio com FFmpeg. {detalhe}\n")
    except (OSError, ValueError, RuntimeError, ImportError) as erro:
        cli.exit(2, f"Falha na verificação. {erro}\n")

    altas = [r for r in resultados if r["prioridade"] == "alta"]
    print(f"{len(blocos)} trechos de legenda, {len(resultados)} com divergência, {len(altas)} de prioridade alta.")
    for r in altas:
        print(f"{relogio(r['inicio'])} a {relogio(r['fim'])} | legenda: {r['legenda']} | reconhecido no intervalo: {r['reconhecido'] or 'sem fala reconhecida'}")
    print("Divergências sinalizam trechos para escuta. A legenda, a sincronização e a transcrição podem conter erros.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
