"""Triagem local de um vídeo de referência já capturado, sem gastar token.

Uso:  python ferramentas/triar-referencia.py referencias/estudos/<pasta>/midia/<id>   # ou o caminho do transcricao.txt
      python ferramentas/triar-referencia.py <pasta> --saida triagem.md
      python ferramentas/triar-referencia.py --teste

Lê transcricao.txt (e a legenda do captura.json), tira os tempos, lista os números e os termos mais repetidos e procura cada um
nas regras do studio (.claude/skills, .claude/agents, melhorias/). Entrega: texto enxuto + tabela "termo | arquivos que já citam".
É só pré-triagem: "já citado" é indício, não prova. Quem decide JÁ EXISTE, NOVA ou DIVERGE é a conversa, lendo o arquivo dono
(skill estudo-de-referencia, seção 3). Só biblioteca padrão.
"""
import json, re, sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parent.parent
PASTAS = [RAIZ / ".claude" / "skills", RAIZ / ".claude" / "agents", RAIZ / "melhorias"]
IGNORA = ("catalogo-videos-codigo.md", "phosphor-icons", "/data/", "\\data\\")
PARADAS = set("""que para com uma uns umas dos das não nao mais como mas por você voce então entao isso esse essa esses essas aqui ali
tem ter foi era ser são sao está esta estava tinha vamos vou vai fazer faz fez quando onde porque pra pro está tudo todo toda todos
também tambem ainda depois antes muito muita muitos pouco só sempre nunca cada outro outra mesmo mesma coisa coisas gente né
the and for that this with from have are was not you your""".split())
NUMERO = re.compile(r"\b\d+(?:[.,]\d+)?\s?(?:%|x|vezes|segundos|minutos|horas|fps|px|hz|khz|db|lufs|ms|mil|milhões)?", re.I)


def limpar(texto):
    linhas = []
    for l in texto.splitlines():
        l = re.sub(r"^\s*\d+(?:\.\d+)?\s+", "", l).strip()  # tempo no começo da linha
        if l and not l.startswith("idioma:"):
            linhas.append(l)
    return " ".join(linhas)


def termos(texto, n=25):
    palavras = [p for p in re.findall(r"[a-záàâãéêíóôõúç]{5,}", texto.lower()) if p not in PARADAS]
    return [p for p, c in Counter(palavras).most_common(n) if c >= 2]


def numeros(texto, n=15):
    achados = []
    for m in NUMERO.finditer(texto):
        v = m.group(0).strip()
        if re.search(r"[%a-z]", v, re.I) or "," in v or "." in v:  # número solto e pequeno não diz nada
            if v not in achados:
                achados.append(v)
    return achados[:n]


def corpus():
    arqs = []
    for pasta in PASTAS:
        for p in pasta.rglob("*.md"):
            s = str(p)
            if not any(i in s for i in IGNORA):
                arqs.append((p, p.read_text(encoding="utf-8", errors="ignore").lower()))
    return arqs


def onde(termo, arqs):
    variantes = {termo.lower(), termo.lower().replace(",", ".")}
    achou = [p for p, t in arqs if any(v in t for v in variantes)]
    return achou


GENERICO = 12  # termo que aparece em mais arquivos que isso não diferencia nada: fica fora da tabela


def tabela(itens, arqs):
    linhas = ["| termo | arquivos | leitura |", "|---|---|---|"]
    genericos = []
    for t in itens:
        a = onde(t, arqs)
        if len(a) > GENERICO:
            genericos.append(t)
            continue
        nomes = ", ".join(f"`{p.relative_to(RAIZ).as_posix()}`" for p in a[:3]) or "-"
        leitura = "citado, confira" if a else "SEM ACHADO (candidato a novo)"
        linhas.append(f"| {t} | {nomes}{' (+%d)' % (len(a) - 3) if len(a) > 3 else ''} | {leitura} |")
    rodape = f"\nGenéricos, fora da tabela (citados em mais de {GENERICO} arquivos): {', '.join(genericos)}" if genericos else ""
    return "\n".join(linhas) + rodape


def triar(alvo):
    alvo = Path(alvo)
    arq = alvo if alvo.is_file() else alvo / "transcricao.txt"
    if not arq.exists():
        sys.exit(f"Não achei {arq}. Rode antes ferramentas/estudar-video.py.")
    texto = limpar(arq.read_text(encoding="utf-8"))
    cap = arq.parent / "captura.json"
    legenda = ""
    if cap.exists():
        legenda = json.loads(cap.read_text(encoding="utf-8")).get("legenda", "")
    base = texto + " " + legenda
    arqs = corpus()
    return (f"# Triagem local de {arq.parent.name}\n\nTexto limpo ({len(texto.split())} palavras) está em `{arq.name}`; "
            f"legenda do post lida de `captura.json`.\n\n## Termos mais repetidos\n{tabela(termos(base), arqs)}\n\n"
            f"## Números e valores ditos\n{tabela(numeros(base), arqs)}\n\n"
            "Leitura é indício, não prova: confirme no arquivo dono (`donos-dos-assuntos.md`) antes de classificar.\n")


def teste():
    assert limpar("idioma: pt\n   12.5 Eu gravo a 1,15x\n") == "Eu gravo a 1,15x"
    assert "1,15x" in numeros("velocidade 1,15x no vídeo e 20% da janela") and "20%" in numeros("20% da janela")
    assert termos("edição edição edição vídeo vídeo pasta") == ["edição", "vídeo"]
    assert onde("1,15", [(Path("a.md"), "usa 1.15 aqui")]), "variante com ponto deve achar"
    print("ok")


if __name__ == "__main__":
    if "--teste" in sys.argv:
        teste()
    elif len(sys.argv) < 2:
        sys.exit(__doc__)
    else:
        saida = triar(sys.argv[1])
        if "--saida" in sys.argv:
            Path(sys.argv[sys.argv.index("--saida") + 1]).write_text(saida, encoding="utf-8")
            print("Triagem gravada.")
        else:
            print(saida)
