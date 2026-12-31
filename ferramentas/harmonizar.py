"""Ranqueia trilhas pela harmonia com uma voz narrada (teoria musical + ritmo de fala + espectro) e, opcionalmente, por uma emoção.

Uso:
  PYTHONUTF8=1 ferramentas/.venv/Scripts/python.exe ferramentas/harmonizar.py --voz medidas-voz.json[:C-expressiva] [--emocao alegre] [--md saida.md] faixa1.mp3 faixa2.mp3 ...
A voz vem de ferramentas/medir-voz.py (--json). A emoção, de ferramentas/emocoes.json.

Critérios (aproximações medidas, a escolha final é de ouvido):
- Harmonia (peso 0,40): o tom da voz (nota da f0 mediana) é grau estável da escala da trilha? Tônica ou quinta = 1,0; terça = 0,9; outro grau da escala = 0,55; fora da escala = 0,1.
  O tom da trilha é estimado por perfil de Krumhansl e pode vir trocado com o relativo (maior/menor): testa os dois. Soma o apoio da nota da voz no croma da faixa.
- Ritmo (0,25): andamento alvo = 60 x (sílabas por s / 2,7 sílabas por acento); com --emocao, limitado à faixa de andamento da emoção (a narração dessa emoção segue 'silabas_voz_alvo'). Aceita oitava (metade ou dobro). Mede o ajuste de andamento necessário (atempo): até 4% é imperceptível, até 8% serve.
- Espectro (0,15): brilho (centroide) até 2,6 kHz deixa a faixa da fala livre; acima de 3,6 kHz disputa com as consoantes; abaixo de 0,5 kHz fica escura demais.
- Emoção (0,20, se pedida): modo (maior/menor), andamento e brilho dentro da faixa da emoção.
"""
import importlib.util, json, math, sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).parent
NOTAS = "C C# D D# E F F# G G# A A# B".split()


def medidor():
    spec = importlib.util.spec_from_file_location("medir_trilha", AQUI / "medir-trilha.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def grau_da_voz(v, tonica, modo):
    d = (v - tonica) % 12
    if d in (0, 7): return 1.0
    if d == (4 if modo == "maior" else 3): return 0.9
    escala = {0, 2, 4, 5, 7, 9, 11} if modo == "maior" else {0, 2, 3, 5, 7, 8, 10}
    return 0.55 if d in escala else 0.1


def pontuar(medida, voz, emo):
    v = NOTAS.index(voz["nota"])
    nota, modo = medida["tom"].split()
    t = NOTAS.index(nota)
    # a estimativa pode estar no relativo (maior <-> menor, 3 semitons)
    candidatos = [(t, modo), ((t + 3) % 12 if modo == "menor" else (t - 3) % 12, "maior" if modo == "menor" else "menor")]
    graus = [(grau_da_voz(v, x, mo), x, mo) for x, mo in candidatos]
    g, tonica, mo = max(graus)
    apoio = min(1.0, medida["chroma"][v] * 1.2)
    harm = 0.6 * g + 0.4 * apoio
    alvo = 60 * (voz["silabas_por_s"] / 2.7)
    if emo:  # a emoção pede outro ritmo de fala: o alvo é o da voz, limitado à faixa de andamento da emoção
        alvo = min(max(alvo, emo["trilha"]["bpm"][0]), emo["trilha"]["bpm"][1])
    bpm = medida["tempo"]
    melhor = min((bpm * f for f in (0.5, 1, 2)), key=lambda b: abs(math.log2(b / alvo)))
    ajuste = alvo / melhor  # fator de atempo para a trilha cair no andamento alvo
    d = abs(ajuste - 1)
    ritmo = 1.0 if d <= 0.04 else max(0.0, 1 - (d - 0.04) / 0.08)
    b = medida["brilho_hz"] / 1000
    espectro = 0.4 if b < 0.5 else (1.0 if b <= 2.6 else max(0.0, 1 - (b - 2.6) / 1.0))
    total, nota_emo = 0.4 * harm + 0.25 * ritmo + 0.15 * espectro, None
    if emo:
        tr = emo["trilha"]
        modo_ok = 1.0 if (mo in tr["modo"] or "ou" in tr["modo"]) else 0.3
        lo, hi = tr["bpm"]
        bpm_ok = 1.0 if lo <= melhor <= hi else max(0.0, 1 - min(abs(melhor - lo), abs(melhor - hi)) / 30)
        blo, bhi = tr["brilho_khz"]
        br_ok = 1.0 if blo <= b <= bhi else max(0.0, 1 - min(abs(b - blo), abs(b - bhi)) / 1.5)
        nota_emo = (modo_ok + bpm_ok + br_ok) / 3
        total += 0.2 * nota_emo
    else:
        total /= 0.8
    return {"total": round(total, 3), "harmonia": round(harm, 2), "ritmo": round(ritmo, 2), "espectro": round(espectro, 2),
            "emocao": None if nota_emo is None else round(nota_emo, 2), "tom_escala": f"{NOTAS[tonica]} {mo}",
            "grau_da_voz": {1.0: "tônica ou quinta", 0.9: "terça", 0.55: "outro grau", 0.1: "fora da escala"}[g],
            "bpm_faixa": bpm, "bpm_alvo": round(alvo), "silabas_voz_alvo": round(alvo * 2.7 / 60, 1), "ajuste_atempo": round(ajuste, 3), "brilho_khz": round(b, 2)}


def main():
    a = sys.argv[1:]; voz_arg = emocao = md = None
    for flag in ("--voz", "--emocao", "--md"):
        if flag in a:
            i = a.index(flag); val = a[i + 1]; a = a[:i] + a[i + 2:]
            if flag == "--voz": voz_arg = val
            elif flag == "--emocao": emocao = val
            else: md = val
    if not voz_arg or not a:
        sys.exit(__doc__)
    arq, _, nome = voz_arg.partition(":")
    vozes = json.loads(Path(arq).read_text(encoding="utf-8"))
    voz = next((v for v in vozes if nome in v["arquivo"]), vozes[0])
    emo = json.loads((AQUI / "emocoes.json").read_text(encoding="utf-8"))["emocoes"].get(emocao) if emocao else None
    m = medidor(); linhas = []
    for f in a:
        r = m.medir(f)
        if not r: continue
        linhas.append((Path(f).name, pontuar(r, voz, emo)))
    linhas.sort(key=lambda x: -x[1]["total"])
    out = [f"Voz: {Path(voz['arquivo']).name} · nota {voz['nota']} ({voz['f0_mediana_hz']} Hz) · {voz['silabas_por_s']} sílabas/s · andamento alvo {round(60 * voz['silabas_por_s'] / 2.7)} BPM" + (f" · emoção: {emocao}" if emocao else ""), "",
           "| # | Faixa | Nota | Harmonia | Ritmo | Espectro | Emoção | Escala da trilha | Voz na escala | BPM (alvo) | Ajuste de andamento | Brilho |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, (n, r) in enumerate(linhas, 1):
        out.append(f"| {i} | {n} | **{r['total']}** | {r['harmonia']} | {r['ritmo']} | {r['espectro']} | {r['emocao'] if r['emocao'] is not None else '-'} | {r['tom_escala']} | {r['grau_da_voz']} | {r['bpm_faixa']} ({r['bpm_alvo']}) | x{r['ajuste_atempo']} | {r['brilho_khz']} kHz |")
    texto = "\n".join(out)
    print(texto)
    if md: Path(md).write_text(texto + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
