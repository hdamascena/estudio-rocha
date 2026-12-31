"""Mede a voz de uma narração só com numpy + ffmpeg: altura (f0 mediana e faixa), nota mais próxima,
ritmo (sílabas por segundo, palavras por segundo), pausas e duração das frases.

Uso:
  (acrescente --trava para sair com erro se alguma pausa interna passar de 0,8 s)
  PYTHONUTF8=1 ferramentas/.venv/Scripts/python.exe ferramentas/medir-voz.py voz.mp3 [voz2.mp3 ...] [--json saida.json]
Saída: uma linha por arquivo e, com --json, o dicionário completo (lido por ferramentas/harmonizar.py).
A altura usa autocorrelação normalizada por quadro (faixa 70 a 400 Hz); só conta quadros com voz e boa periodicidade.
Sílabas: picos da energia suavizada (aproximação para fala; erro de uns 10%). Palavras vêm do tempos.json, se existir ao lado.
"""
import json, subprocess, sys
from pathlib import Path

import numpy as np

SR = 16000
LIMITE_PAUSA_S = 0.8
NOTAS = "C C# D D# E F F# G G# A A# B".split()


def carregar(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def f0_quadros(x, n=1024, hop=320, fmin=70, fmax=400):
    lo, hi = int(SR / fmax), int(SR / fmin)
    w = np.hanning(n)
    out = []
    for i in range(0, len(x) - n, hop):
        fr = x[i:i + n] * w
        if np.sqrt((fr ** 2).mean()) < 0.01:
            out.append(0.0); continue
        ac = np.correlate(fr, fr, "full")[n - 1:]
        ac = ac / (ac[0] + 1e-9)
        k = lo + int(np.argmax(ac[lo:hi]))
        out.append(SR / k if ac[k] > 0.55 else 0.0)
    return np.array(out)


def medir(p):
    x = carregar(p)
    dur = len(x) / SR
    f0 = f0_quadros(x)
    v = f0[f0 > 0]
    if len(v) < 20:
        return {"arquivo": str(p), "erro": "pouca voz medida"}
    med = float(np.median(v)); q10, q90 = np.percentile(v, [10, 90])
    midi = 69 + 12 * np.log2(med / 440)
    nota = NOTAS[int(round(midi)) % 12]; cents = int(round((midi - round(midi)) * 100))
    # ritmo: energia suavizada (30 ms) e picos a pelo menos 120 ms um do outro
    hop = int(SR * 0.01); env = np.sqrt(np.convolve(x ** 2, np.ones(hop * 3) / (hop * 3), "same"))[::hop]
    lim = 0.25 * np.percentile(env, 95)
    falando = env > 0.1 * np.percentile(env, 95)
    picos = [i for i in range(2, len(env) - 2) if env[i] > lim and env[i] >= env[i - 1] and env[i] > env[i + 1] and env[i] > env[i - 2] and env[i] > env[i + 2]]
    sil = []; ult = -100
    for i in picos:
        if i - ult >= 12: sil.append(i); ult = i
    tempo_fala = float(falando.sum() * 0.01)
    # pausas (>= 250 ms em silêncio) e frases entre elas
    pausas, i = [], 0
    while i < len(falando):
        if not falando[i]:
            j = i
            while j < len(falando) and not falando[j]: j += 1
            if (j - i) * 0.01 >= 0.25 and i > 0 and j < len(falando): pausas.append((i * 0.01, (j - i) * 0.01))
            i = j
        else: i += 1
    frases, ini = [], 0.0
    for t, d in pausas:
        frases.append(t - ini); ini = t + d
    frases.append(dur - ini)
    res = {"arquivo": str(p), "duracao_s": round(dur, 2), "f0_mediana_hz": round(med, 1), "f0_p10_hz": round(float(q10), 1), "f0_p90_hz": round(float(q90), 1),
           "nota": nota, "desvio_cents": cents, "silabas_por_s": round(len(sil) / max(tempo_fala, 1e-6), 2), "tempo_falando_s": round(tempo_fala, 2),
           "pausas_n": len(pausas), "pausas_s": [[round(t, 2), round(d, 2)] for t, d in pausas], "pausa_max_s": round(max([d for _, d in pausas], default=0.0), 2), "pausa_media_s": round(float(np.mean([d for _, d in pausas])), 2) if pausas else 0.0,
           "frase_media_s": round(float(np.mean(frases)), 2), "frase_mediana_s": round(float(np.median(frases)), 2)}
    t = Path(p).with_name("tempos.json")
    if t.exists():
        try:
            pal = json.loads(t.read_text(encoding="utf-8")).get("palavras", [])
            if pal: res["palavras_por_s"] = round(len(pal) / max(pal[-1]["fim"] - pal[0]["t"], 1e-6), 2)
        except Exception:
            pass
    return res


def main():
    args = sys.argv[1:]
    saida = None
    if "--json" in args:
        i = args.index("--json"); saida = args[i + 1]; args = args[:i] + args[i + 2:]
    trava = "--trava" in args
    args = [a for a in args if a != "--trava"]
    todos = [medir(a) for a in args]
    for r in todos:
        print(json.dumps(r, ensure_ascii=False))
    if trava:
        # trava: pausa interna da fala não passa de 0,8 s; use nos cenaN.mp3
        ruins = [(r["arquivo"], r["pausa_max_s"]) for r in todos if r["pausa_max_s"] > LIMITE_PAUSA_S]
        for a, d in ruins:
            print(f"FALHA pausa interna de {d} s em {a} (máximo {LIMITE_PAUSA_S} s): refaça a cena com texto contínuo, sem pontos de pausa longos")
        if ruins:
            sys.exit(1)
    if saida:
        Path(saida).write_text(json.dumps(todos, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
