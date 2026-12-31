"""Prepara uma trilha para entrar sob a narração: ajusta o andamento (atempo, sem mudar o tom), abre espaço para a fala (corte de médios),
emenda cópias com crossfade até a duração pedida, aplica fade e nivela. Saída pronta para o mix (o ducking continua no mix.cjs).

Uso:
  PYTHONUTF8=1 ferramentas/.venv/Scripts/python.exe ferramentas/preparar-trilha.py faixa.mp3 --bpm-de 117 --bpm-para 120 --duracao 190 --saida trilha.mp3 [--emocao alegre] [--corte-db -3] [--lufs -26]
--bpm-de e --bpm-para vêm de ferramentas/harmonizar.py (coluna BPM e andamento alvo). O ajuste fica entre 0,92 e 1,08.
--emocao pega o corte de médios (mix.corte_medios_db) de ferramentas/emocoes.json.
"""
import json, math, subprocess, sys
from pathlib import Path


def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        sys.exit("falhou: " + " ".join(map(str, cmd))[:160] + "\n" + r.stderr[-800:])
    return r.stderr


def arg(a, nome, padrao=None):
    return a[a.index(nome) + 1] if nome in a else padrao


def main():
    a = sys.argv[1:]
    if not a or "--saida" not in a:
        sys.exit(__doc__)
    entrada, saida = a[0], arg(a, "--saida")
    de, para = float(arg(a, "--bpm-de", 0)), float(arg(a, "--bpm-para", 0))
    fator = para / de if de and para else 1.0
    if not 0.92 <= fator <= 1.08:
        print(f"AVISO: ajuste de andamento x{fator:.3f} fora de 0,92 a 1,08; limitando (considere outra faixa)")
        fator = min(1.08, max(0.92, fator))
    dur = float(arg(a, "--duracao", 190)); lufs = float(arg(a, "--lufs", -26))
    corte = arg(a, "--corte-db")
    if corte is None and "--emocao" in a:
        emo = json.loads((Path(__file__).with_name("emocoes.json")).read_text(encoding="utf-8"))["emocoes"].get(arg(a, "--emocao"), {})
        corte = emo.get("mix", {}).get("corte_medios_db")
    corte = float(corte if corte is not None else -3)
    d = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", entrada]) or 0) if False else float(
        subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", entrada], capture_output=True, text=True).stdout)
    util = d / fator  # duração depois do atempo
    xf = 4.0
    n = max(1, math.ceil((dur - xf) / (util - xf))) if util < dur else 1
    base = f"atempo={fator:.4f},equalizer=f=2500:t=o:w=1.5:g={corte}"
    if n == 1:
        fc = f"[0:a]{base}[m]"
    else:
        partes = [f"[{i}:a]{base}[b{i}]" for i in range(n)]
        cad, atual = [], "[b0]"
        for i in range(1, n):
            cad.append(f"{atual}[b{i}]acrossfade=d={xf}:c1=tri:c2=tri[x{i}]"); atual = f"[x{i}]"
        fc = ";".join(partes + cad) + f";{atual}anull[m]"
    fc += f";[m]atrim=duration={dur},afade=t=in:d=1.5,afade=t=out:st={dur - 3:.2f}:d=3,loudnorm=I={lufs}:TP=-3:LRA=7[a]"
    ins = [x for _ in range(n) for x in ("-i", entrada)]
    Path(saida).parent.mkdir(parents=True, exist_ok=True)
    sh(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[a]", "-ar", "48000", "-c:a", "libmp3lame", "-b:a", "192k", saida])
    print(json.dumps({"saida": saida, "atempo": round(fator, 4), "copias": n, "duracao_s": dur, "corte_medios_db": corte, "lufs": lufs}, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
