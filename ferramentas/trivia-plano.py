"""Monta um short de trivia (várias perguntas) a partir de cenas do próprio vídeo.

Duas etapas, as duas sem custo (a voz só gasta crédito quando você roda o narracao.py):
  1) PYTHONUTF8=1 python ferramentas/trivia-plano.py trivia.json --voz-json
       escreve <voz_dir>/narracao.json (duas cenas por pergunta: a pergunta com as opções; a resposta, com 3 s de espera antes)
     depois:  python ferramentas/narracao.py <voz_dir>/narracao.json     (gasta créditos: peça o sim do usuário)
  2) PYTHONUTF8=1 python ferramentas/trivia-plano.py trivia.json
       lê <voz_dir>/tempos.json e escreve <saida>.plano.json para o ferramentas/derivar-short.py

trivia.json:
{
  "plate": "projetos/<ep>/trabalho/animacao/renders/semlegenda-cena4.mp4", "plate_inicio": 68.0,
  "faixas": "projetos/<ep>/trabalho/audio/faixas", "trilha_arquivo": "projetos/<ep>/trabalho/shorts/trivia/trilha.mp3",
  "logo": "marcas/<marca>/logo.png", "voz_dir": "projetos/<ep>/trabalho/shorts/trivia/midia",
  "saida": "projetos/<ep>/trabalho/shorts/trivia/derivado/short_trivia", "legenda_do_gancho": false,
  "abertura": {"fala": "Teste rápido: você sabe passar café?", "gancho": ["TESTE RÁPIDO", "VOCÊ SABE PASSAR CAFÉ?"]},
  "perguntas": [
    {"pergunta": "Qual é a melhor moagem para o coador de papel?", "opcoes": ["A: fina", "B: média", "C: grossa"], "correta": "B",
     "explicacao": "É a média: a água passa no tempo certo.", "plate_de": 70.0, "plate_ate": 80.0, "foco": 795, "largura": 1080}
  ],
  "final": {"pergunta": "Quantas você acertou?", "linhas": ["MINHA MARCA", "VÍDEO COMPLETO NO CANAL"]}
}
Regras: a última fala é uma pergunta; opções de 2 a 5 (múltipla escolha com A, B, C, D, E; quiz de 5 perguntas que sobem de dificuldade); pergunta só do que o vídeo disse; a imagem de cada pergunta é a cena do vídeo onde a resposta aparece
(plate sem legenda: node kit/lousa/build.mjs <pasta> --limpo).
"""
import json, sys
from pathlib import Path

ESPERA = 3.3  # segundos entre a pergunta e a resposta (contagem 3, 2, 1)


def cenas(t):
    pergs = t["perguntas"]
    out = [{"emocao": "curiosa", "duracao": 3, "trechos": [t["abertura"]["fala"]]}]
    for i, p in enumerate(pergs, 1):
        opcoes = " ".join(o.replace(":", ",", 1) + "?" for o in p["opcoes"])
        out.append({"emocao": "curiosa", "duracao": 6, "trechos": [f"Pergunta {i}. {p['pergunta']}", opcoes]})
        out.append({"emocao": "alegre", "duracao": 5, "lead": ESPERA, "trechos": [f"É a {p['correta']}! {p['explicacao']}"]})
    out.append({"emocao": "curiosa", "duracao": 3, "trechos": [t["final"]["pergunta"]]})
    return out


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    t = json.loads(Path(a[0]).read_text(encoding="utf-8"))
    n = len(t["perguntas"])
    if not 1 <= n <= 6 or any(not 2 <= len(p["opcoes"]) <= 5 for p in t["perguntas"]):
        sys.exit("a trivia leva de 1 a 6 perguntas, com de 2 a 5 opções cada (A a E)")
    if not t["final"]["pergunta"].strip().endswith("?"):
        sys.exit("a fala final do short tem de ser uma pergunta (termina em ?)")
    voz = Path(t["voz_dir"])
    if "--voz-json" in a:
        pad = json.loads((Path(__file__).resolve().parent / "voz-padrao.json").read_text(encoding="utf-8"))
        base = {**{k: v for k, v in pad.items() if k != "observacao"}, "abertura": 0, "lead_voz": 0.15,
                "fechamento": 0.6, "respiro_min": 0.3, "max_linha": 30, "cenas": cenas(t)}
        voz.mkdir(parents=True, exist_ok=True)
        (voz / "narracao.json").write_text(json.dumps(base, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"escrito {voz / 'narracao.json'} ({len(base['cenas'])} cenas). Rode o narracao.py (gasta créditos; peça o sim do usuário).")
        return
    tem = json.loads((voz / "tempos.json").read_text(encoding="utf-8"))
    C = tem["cenas"]
    if len(C) != 2 * n + 2:
        sys.exit(f"tempos.json tem {len(C)} cenas; esperava {2 * n + 2}. Gere de novo com --voz-json e narracao.py")
    seg, carim = [], []
    p0 = t["plate_inicio"]
    # abertura: primeiro quadro da primeira pergunta parado
    q0 = t["perguntas"][0]
    seg.append(dict(de=q0["plate_de"], congelar=True, dur=round(C[0]["fim_cena"] - C[0]["inicio_cena"], 3), vel=1,
                    foco=[q0.get("foco", 795)] * 2, zoom=[1, 1], **({"largura": q0["largura"]} if q0.get("largura", 1080) != 1080 else {})))
    for k, p in enumerate(t["perguntas"], 1):
        q, r = C[2 * k - 1], C[2 * k]
        ini, fim = q["inicio_cena"], r["fim_cena"]
        D = round(fim - ini, 3)
        if D <= 0:
            sys.exit(f"pergunta {k} tem duração inválida no tempos.json ({D} s)")
        L = p["plate_ate"] - p["plate_de"]
        vel = min(1.3, max(0.8, L / D))
        corre = round(L / vel, 3)
        fx = [p.get("foco", 795)] * 2
        extra = {"largura": p["largura"]} if p.get("largura", 1080) != 1080 else {}
        if corre >= D - 0.02:
            seg.append(dict(de=p["plate_de"], ate=p["plate_ate"], vel=round(L / D, 4) if abs(L / D - vel) < 1e-6 else vel, foco=fx, zoom=[1, 1], **extra))
        else:  # a cena acaba antes da fala: o resto fica no último quadro
            seg.append(dict(de=p["plate_de"], ate=p["plate_ate"], vel=vel, foco=fx, zoom=[1, 1], **extra))
            seg.append(dict(de=p["plate_ate"], congelar=True, dur=round(D - corre, 3), vel=1, foco=fx, zoom=[1, 1], **extra))
        carim.append(dict(t=round(ini, 2), fim=round(fim, 2), texto=f"PERGUNTA {k} DE {n}", tipo="info", pos=[540, 285], fs=44))
        for j, o in enumerate(p["opcoes"]):
            certa = o.strip().upper().startswith(p["correta"].upper())
            carim.append(dict(t=round(q["inicio_voz"] + 0.2, 2), fim=round(r["inicio_voz"], 2), texto=o.upper(), tipo="info", pos=[540, 360 + 70 * j], fs=50))
            if certa:
                carim.append(dict(t=round(r["inicio_voz"], 2), fim=round(r["fim_voz"] + 0.4, 2), texto="CERTO: " + o.upper(), tipo="ok", pos=[540, 380], fs=50))
        for s_, num in enumerate(("3", "2", "1")):
            carim.append(dict(t=round(r["inicio_cena"] + 0.15 + s_, 2), fim=round(r["inicio_cena"] + 1.1 + s_, 2), texto=num, tipo="info", pos=[540, max(640, 360 + 70 * len(p["opcoes"]) + 150)], fs=150))
    f = C[-1]
    total = round(tem["total_video"], 3)
    seg.append(dict(cartao=True, dur=round(total - f["inicio_cena"], 3)))
    plano = {"plate": [{"arquivo": t["plate"], "inicio": p0}], "faixas": t["faixas"], "voz": str(voz / "narracao.mp3"), "legenda": str(voz / "legendas.srt"),
             "gancho": t["abertura"]["gancho"], "gancho_fim": round(C[0]["fim_cena"], 2), "logo": t.get("logo", ""),
             "trilha_arquivo": t["trilha_arquivo"], "trilha_db": 3, "img_y": 440, "saida": t["saida"], "segmentos": seg,
             "cartao": {"t": round(f["inicio_cena"], 2), "linhas": t["final"]["linhas"]}, "carimbos": carim}
    destino = Path(t["saida"]).with_suffix(".plano.json")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(plano, ensure_ascii=False, indent=1), encoding="utf-8")
    soma = sum(s["dur"] if (s.get("cartao") or s.get("congelar")) else (s["ate"] - s["de"]) / s["vel"] for s in seg)
    print(f"escrito {destino}: {len(seg)} planos, {soma:.2f} s de imagem para {total:.2f} s de voz (a diferença deve ser menor que 0,1 s)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
