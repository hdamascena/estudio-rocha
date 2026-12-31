"""Confere um roteiro antes de gerar a voz (skill roteirista).

Uso:  python ferramentas/checar-roteiro.py projetos/<ep>/trabalho [--tipo short] [--estudo] [--aprovado] [--producao [--conferido]]
      python ferramentas/checar-roteiro.py --teste
Lê roteiro.md e midia/narracao.json da pasta. FALHA barra a entrega; AVISO se confere e se decide.
- seções obrigatórias do roteiro.md;
- narração do narracao.json idêntica ao texto do roteiro.md;
- "[sem fonte]" no roteiro (afirmação ainda não conferida);
- por cena: palavras, caracteres (créditos da voz) e se a voz cabe na duração (2,6 palavras/s + lead + respiro);
- frase longa, palavra de livro, número em algarismo e sigla.
- --tipo short: seções do modelo-roteiro-short.md, teste do aprendizado respondido (3 respostas) e regra de bolso de 4 a 7 palavras;
- estudo.md (modelo-estudo.md): short exige sempre; aula com --estudo. Barra se faltar seção, fonte com link, afirmações listadas ou 'Status do estudo: CONFERIDO' (com --aprovado);
- --producao: confere roteiro-de-producao.md (11 seções com número: câmera, movimento, luz, áudio, pós); --conferido exige o parecer técnico do revisor-video;
- --aprovado: só passa com a linha "Status do roteiro: APROVADO PELO USUARIO" (portão antes de voz e animação).
(A legenda sem palavra sozinha já é garantida pelo narracao.py.)
"""
import json, re, sys, unicodedata
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")

SECOES = ["Resumo do vídeo", "Promessa e público", "Técnica e estilo", "Ritmo", "Storyboard", "Fontes", "Para conferir", "Shorts"]
SEPARA = r"(pra|para) quem (já|ainda|nunca|n[aã]o)|(iniciantes?|novatos?|experientes?|veteranos?)|quem (já )?(joga|conhece|sabe)"  # a fala não divide o público entre quem sabe e quem não sabe
LIVRO = r"\b(est[áa]|est[ãa]o|para (o|a|os|as)|prenda|segure|observe|realize|efetue|portanto|contudo)\b"
PAL_S = 2.6  # palavras por segundo de uma narração natural em pt-BR (medido; ajuste à sua voz com medir-voz.py)
FRASE_MAX = 18


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return re.sub(r"[^a-z0-9]", "", "".join(c for c in s if not unicodedata.combining(c)))



SECOES_SHORT = ["Promessa e público", "Contexto e personagem", "Direção", "História", "Causa", "Demonstração", "Regra de bolso", "Fecho",
                "Storyboard curto", "Teste do aprendizado", "Teste de sentido", "Fontes", "Para conferir"]


def corpo_secao(roteiro: str, titulo: str) -> str:
    m = re.search(rf"^##+ {re.escape(titulo)}[^\n]*\n(.*?)(?=^## |\Z)", roteiro, re.M | re.S | re.I)
    return m.group(1) if m else ""


def conferir_short(roteiro: str, aprovado: bool):
    """Checagens do roteiro de short que ensina (short-que-ensina.md). Devolve falhas e avisos."""
    falhas, avisos = [], []
    for s in SECOES_SHORT:
        if not re.search(rf"^##+ .*{re.escape(s)}", roteiro, re.M | re.I):
            falhas.append(f"seção '## {s}' falta no roteiro do short")
    direcao = corpo_secao(roteiro, "Direção")
    lac = re.search(r"Lacunas de curiosidade[^:\n]*:[ \t]*(.*)", direcao)
    if not lac or len(lac.group(1).strip()) < 8:
        falhas.append("direção: falta a linha 'Lacunas de curiosidade' preenchida (o que se abre, em que segundo, e onde se fecha)")
    teste = corpo_secao(roteiro, "Teste do aprendizado")
    for n in "123":
        r = re.search(rf"^{n}\.\s*(.*)$", teste, re.M)
        if not r or len(r.group(1).strip()) < 8:
            falhas.append(f"teste do aprendizado: a resposta {n} está vazia ou curta demais")
    bolso = re.sub(r"^A dica em 4 a 7 palavras.*$", "", corpo_secao(roteiro, "Regra de bolso"), flags=re.M).strip()
    if not 3 <= len(bolso.split()) <= 8:
        falhas.append(f"regra de bolso com {len(bolso.split())} palavras (use de 4 a 7)")
    if "sim/não" in corpo_secao(roteiro, "Teste de sentido"):
        avisos.append("teste de sentido com 'sim/não' sem resposta: responda cada item")
    st = re.search(r"^Status do roteiro:\s*(.*)$", roteiro, re.M)
    if aprovado and not (st and st.group(1).upper().startswith("APROVADO PELO USUARIO")):
        falhas.append("roteiro não aprovado: falta 'Status do roteiro: APROVADO PELO USUARIO (data)'; voz e animação só depois do 'aprovado' do usuário")
    return falhas, avisos


SECOES_ESTUDO = ["Pergunta de pesquisa", "O que o vídeo vai afirmar", "Fontes do estudo", "Consenso e divergência",
                 "O que pode ser dito", "O que NÃO pode ser dito", "Conformidade"]


def conferir_estudo(estudo: str, aprovado: bool):
    """Estudo do tema (modelo-estudo.md): todo vídeo ensina conhecimento verdadeiro e validado. Devolve falhas e avisos."""
    falhas, avisos = [], []
    for s in SECOES_ESTUDO:
        if not re.search(rf"^##+ {re.escape(s)}", estudo, re.M | re.I):
            falhas.append(f"estudo: seção '## {s}' falta")
    linhas = [l for l in corpo_secao(estudo, "Fontes do estudo").split("\n") if l.strip().startswith("|")]
    dados = [l for l in linhas if not re.match(r"^\|\s*-", l) and not re.match(r"^\|\s*#\s*\|", l)]
    if not dados:
        falhas.append("estudo: a tabela 'Fontes do estudo' está vazia (todo vídeo precisa de fonte lida, com link e data)")
    elif not any(re.search(r"https?://", l) for l in dados):
        falhas.append("estudo: nenhuma fonte com link: afirmação técnica, de saúde, de segurança, de regra ou de número pede pelo menos uma fonte fora da própria marca")
    afirm = [l for l in corpo_secao(estudo, "O que o vídeo vai afirmar").split("\n") if re.match(r"^\s*\d+[.)]", l)]
    if not afirm:
        falhas.append("estudo: liste as afirmações do vídeo em 'O que o vídeo vai afirmar' (uma por linha, numeradas)")
    elif dados and len(dados) < (len(afirm) + 1) // 2:
        avisos.append(f"estudo: {len(afirm)} afirmações para {len(dados)} fonte(s): confira se cada afirmação tem fonte")
    if "sem fonte" in estudo.lower():
        falhas.append("estudo: há afirmação marcada 'sem fonte'")
    st = re.search(r"^Status do estudo:\s*(.*)$", estudo, re.M)
    if aprovado and not (st and st.group(1).upper().startswith("CONFERIDO")):
        falhas.append("estudo não conferido: falta 'Status do estudo: CONFERIDO (data)'; roteiro e produção só depois do estudo conferido")
    return falhas, avisos


RISO = re.compile(r"\b(riso|risos|risada|risadas|risadinha\w*|gargalh\w+|rindo|riem|riu|haha\w*|hehe\w*|kkk+|rsrs+)\b", re.I)
NEGA = re.compile(r"\b(sem|nem|nenhum|nenhuma|nunca|não|nada de|proibid\w+|tirei|tirou|tirar|sai|saiu)\b", re.I)


def achar_riso(texto: str):
    """Trava: sem riso em erro: riso/risada/gargalhada no roteiro, na fala ou nos efeitos, a menos que a frase o negue (\"sem riso\")."""
    achados = []
    for n, linha in enumerate(texto.split("\n"), 1):
        for m in RISO.finditer(linha):
            if not NEGA.search(linha[max(0, m.start() - 70):m.start()]):
                achados.append((n, linha[max(0, m.start() - 25):m.end() + 15].strip()))
    return achados


def _texto_trecho(t) -> str:
    return t if isinstance(t, str) else str(t.get("texto", ""))


def conferir(roteiro: str, narr: dict):
    falhas, avisos, linhas = [], [], []
    for s in SECOES:
        if not re.search(rf"^##+ .*{re.escape(s)}", roteiro, re.M | re.I):
            falhas.append(f"seção '## {s}' falta no roteiro.md")
    pad = json.loads((Path(__file__).resolve().parent / "voz-padrao.json").read_text(encoding="utf-8"))
    if narr.get("motor", pad.get("motor")) == "elevenlabs" and not narr.get("ajustes_proprios"):
        if "ajustes" in narr and narr["ajustes"] != pad["ajustes"] or ("ajustes" in narr and not narr.get("continuidade")):
            falhas.append(f"narracao.json com voz abaixo do padrão ({narr.get('ajustes')}, continuidade={narr.get('continuidade')}); padrão em ferramentas/voz-padrao.json: tire o bloco 'ajustes' ou use o padrão (soa robótico); 'ajustes_proprios': true só com escolha do usuário")
        com_fala = {n for n, c in enumerate(narr.get("cenas", []), 1) if c.get("trechos")}
        soltas = com_fala - {n for tm in narr.get("tomadas", []) for n in range(tm["cenas"][0], tm["cenas"][1] + 1)}
        if len(com_fala) > 1 and soltas:
            falhas.append(f"cenas {sorted(soltas)} fora de 'tomadas' no narracao.json: voz gerada cena a cena quebra ritmo e entonação; formato no cabeçalho de narracao.py")
    for n, trecho in achar_riso(roteiro)[:5]:
        falhas.append(f"riso no roteiro.md linha {n} (\"...{trecho}...\"): regra do studio, sem riso no erro nem som de riso; troque por reação calma ou escreva \"sem riso\"")
    fala = " ".join(_texto_trecho(t) for c in narr.get("cenas", []) for t in c.get("trechos", []))
    if achar_riso(fala):
        falhas.append("riso na fala do narracao.json (haha, risada...): a voz não ri")
    if "[sem fonte]" in roteiro.lower():
        falhas.append(f"{roteiro.lower().count('[sem fonte]')} afirmação(ões) marcada(s) [sem fonte]: confira com quem valida o tema antes da voz")
    if not re.search(r"^##+ Direção", roteiro, re.M | re.I):
        avisos.append("sem a seção '## Direção' (promessa, emoção-alvo, curva de atenção, lacunas): skill direcao-de-video")
    rn = norm(roteiro)
    lead0, resp = narr.get("lead_voz", 0.3), narr.get("respiro_min", 1.5)
    tot_c = tot_s = 0
    for i, c in enumerate(narr.get("cenas", []), 1):
        trechos = [_texto_trecho(t) for t in c.get("trechos", [])]
        texto = " ".join(trechos)
        pal, car = len(texto.split()), len(texto)
        voz = pal / PAL_S
        precisa = c.get("lead", lead0) + voz + (resp if pal else 0)
        tot_c += car; tot_s += max(c.get("duracao", 0), precisa)
        linhas.append(f"cena {i}: {pal} palavras, {car} caracteres, voz ~{voz:.1f} s, duração {c.get('duracao', 0)} s")
        if pal and precisa > c.get("duracao", 0) + 0.05:
            avisos.append(f"cena {i}: a voz pede ~{precisa:.1f} s e a cena tem {c.get('duracao', 0)} s (vai crescer)")
        for t in trechos:
            if norm(t) not in rn:
                falhas.append(f"cena {i}: trecho não está igual no roteiro.md: \"{t[:60]}\"")
            for f in re.split(r"(?<=[.!?])\s+", t):
                if len(f.split()) > FRASE_MAX:
                    avisos.append(f"cena {i}: frase com {len(f.split())} palavras (máx. {FRASE_MAX}): \"{f[:50]}...\"")
            if m := re.search(SEPARA, t, re.I):
                falhas.append(f"cena {i}: a fala separa o público (\"{m.group(0)}\"): fale com todo mundo, sem \"pra quem já sabe\" nem \"iniciante\"")
            if m := re.search(LIVRO, t, re.I):
                avisos.append(f"cena {i}: palavra de livro \"{m.group(0)}\" (fala de conversa: tá, pra, pro)")
            if m := re.search(r"\d", t):
                avisos.append(f"cena {i}: número em algarismo em \"{t[:40]}\" (escreva por extenso)")
            if m := re.search(r"\b[A-ZÁÉÍÓÚÂÊÔÃÕÇ]{2,}\b", t):
                avisos.append(f"cena {i}: sigla \"{m.group(0)}\" (escreva como deve ser lida)")
    linhas.append(f"total: {tot_c} caracteres (créditos da voz), vídeo ~{tot_s + narr.get('abertura', 0) + narr.get('fechamento', 0):.0f} s")
    return falhas, avisos, linhas


SECOES_PRODUCAO = ["Neurociência e comportamento", "Mapa de tempo", "Câmera", "Movimento e física", "Luz e cor", "Áudio",
                   "Texto e tipografia", "Pós-processamento e exportação", "Entregas por especialista", "Testes e critérios de aceite",
                   "Riscos e decisões em aberto"]
NIVEIS = r"EVID[ÊE]NCIA|PADR[ÃA]O|OF[ÍI]CIO|CASA|HIP[ÓO]TESE"


def secao_producao(texto: str, n: int, titulo: str) -> str:
    m = re.search(rf"^## {n}\.\s*{re.escape(titulo)}[^\n]*\n(.*?)(?=^## |\Z)", texto, re.M | re.S | re.I)
    return m.group(1) if m else ""


def linhas_tabela(corpo: str) -> int:
    ls = [l for l in corpo.split("\n") if l.strip().startswith("|")]
    return max(0, len(ls) - 2)  # cabeçalho e separador


def conferir_producao(texto: str, conferido: bool):
    """Roteiro de produção (direcao-de-video/referencias/modelo-roteiro-de-producao.md): detalhe técnico antes da voz e da animação."""
    falhas, avisos = [], []
    for n, s in enumerate(SECOES_PRODUCAO, 1):
        corpo = secao_producao(texto, n, s)
        util = re.sub(r"[.\s|\-]+", "", re.sub(r"^\s*[-|].*\.\.\.\s*$", "", corpo, flags=re.M))
        if not corpo:
            falhas.append(f"produção: seção '## {n}. {s}' falta")
        elif len(corpo.strip()) < 60 or "<" in corpo and re.search(r"<[A-Za-zÀ-ú ]{3,}>", corpo) or re.search(r"(^|\n)\s*-[^\n]*:\s*\.\.\.\s*(\n|$)", corpo):
            falhas.append(f"produção: seção '## {n}. {s}' ainda tem texto do modelo ('...' ou <campo>)")
    neuro = secao_producao(texto, 1, SECOES_PRODUCAO[0])
    if len(set(re.findall(NIVEIS, neuro, re.I))) < 2:
        falhas.append("produção: a seção de neurociência e comportamento precisa marcar o nível de cada decisão (EVIDÊNCIA, PADRÃO, OFÍCIO, CASA ou HIPÓTESE)")
    if linhas_tabela(secao_producao(texto, 2, SECOES_PRODUCAO[1])) < 4:
        falhas.append("produção: o mapa de tempo precisa de pelo menos 4 linhas (uma por cena)")
    if linhas_tabela(secao_producao(texto, 3, SECOES_PRODUCAO[2])) < 3:
        falhas.append("produção: a tabela de câmera precisa de pelo menos 3 linhas (começo, meio e volta ao primeiro enquadramento)")
    for l in secao_producao(texto, 3, SECOES_PRODUCAO[2]).split("\n"):  # velocidade de câmera (smoothstep, limite no pico = 1,5 x a média, 8% de k por s)
        c = [x.strip() for x in l.split("|")]
        if len(c) < 6:
            continue
        if re.search(r"\blinear\b", c[4], re.I):
            falhas.append(f"produção: câmera '{c[1]}' usa curva linear (use smoothstep)")
        dur = re.search(r"(\d+(?:[.,]\d+)?)\s*s\b", c[4])
        for a, b in re.findall(r"k\s*(\d+[.,]\d+)\s*→\s*(\d+[.,]\d+)", c[3]):
            if dur:
                dur_val = float(dur.group(1).replace(",", "."))
                if dur_val <= 0:
                    falhas.append(f"produção: câmera '{c[1]}' tem duração de {dur.group(1)} s (precisa ser maior que 0)")
                    continue
                pico = 1.5 * abs(float(b.replace(",", ".")) - float(a.replace(",", "."))) / dur_val * 100
                if pico > 8.05:
                    falhas.append(f"produção: câmera '{c[1]}' k {a} → {b} em {dur.group(1)} s dá pico de {pico:.1f}% de k por s (limite 8%): alongue a duração")
    luz = secao_producao(texto, 5, SECOES_PRODUCAO[4])
    if len(re.findall(r"#[0-9a-fA-F]{6}\b", luz)) < 3:
        falhas.append("produção: luz e cor pedem a paleta com pelo menos 3 cores em hex (herói, fundo e semântica)")
    aud = secao_producao(texto, 6, SECOES_PRODUCAO[5])
    if not re.search(r"-?\d+([.,]\d+)?\s*LUFS", aud) or not re.search(r"dBTP|true peak", aud, re.I):
        falhas.append("produção: áudio precisa do alvo de loudness em LUFS e do true peak (dBTP) com número")
    if linhas_tabela(aud) < 1:
        falhas.append("produção: áudio precisa da tabela de efeitos (cues)")
    # efeito demais cansa. shortcut: intervalo ("0 a 4 s") conta 1, trocar se a tabela passar a listar som a som
    tempos = [l.split("|")[1] for l in aud.split("\n") if l.strip().startswith("|")][2:]
    ts = [float(x.replace(",", ".")) for t in tempos for x in re.findall(r"\d+[.,]\d+", t)]
    n = sum(len(t.split("/")) for t in tempos)
    if ts and n / max(max(ts), 10) * 10 > 4:
        avisos.append(f"produção: {n} efeitos em {max(ts):.0f} s, acima de 4 a cada 10 s: corte os que não dão informação")
    pos = secao_producao(texto, 8, SECOES_PRODUCAO[7])
    if not (re.search(r"\bfps\b", pos, re.I) and re.search(r"Mbps|kbps|taxa de bits|bitrate", pos, re.I) and re.search(r"1080", pos)):
        falhas.append("produção: pós-processamento precisa do arquivo mestre com resolução (1080), fps e taxa de bits")
    if conferido and not re.search(r"Status do roteiro de produção:\s*CONFERIDO PELO REVISOR", texto, re.I):
        falhas.append("roteiro de produção não conferido: falta 'Status do roteiro de produção: CONFERIDO PELO REVISOR (data)'; voz e animação só depois do parecer técnico do revisor-video")
    return falhas, avisos



def teste():
    rot = "\n".join(f"## {s}" for s in SECOES) + "\nTá pronto. Bora!\n"
    f, a, _ = conferir(rot, {"cenas": [{"duracao": 1, "trechos": ["Tá pronto.", "Bora!"]}]})
    assert not f, f
    assert any("vai crescer" in x for x in a), a
    f, a, _ = conferir(rot, {"motor": "elevenlabs", "ajustes": {"stability": 0.25, "similarity_boost": 0.8}, "cenas": [{"duracao": 9, "trechos": ["Tá pronto."]}]})
    assert any("abaixo do padrão" in x for x in f), f
    f, a, _ = conferir(rot, {"motor": "elevenlabs", "cenas": [{"duracao": 9, "trechos": ["Tá pronto."]}]})
    assert not any("abaixo do padrão" in x for x in f), f
    duas = {"motor": "elevenlabs", "cenas": [{"duracao": 9, "trechos": ["Tá pronto."]}, {"duracao": 9, "trechos": ["Bora!"]}]}
    assert any("fora de 'tomadas'" in x for x in conferir(rot, duas)[0]) and not any("fora de 'tomadas'" in x for x in conferir(rot, {**duas, "tomadas": [{"cenas": [1, 2], "texto": "Tá pronto.| Bora!"}]})[0])
    f, a, _ = conferir(rot + "O grupo dá risada do erro.\n", {"cenas": [{"duracao": 9, "trechos": ["Tá pronto.", "Bora!"]}]})
    assert any("riso no roteiro" in x for x in f), f
    f, a, _ = conferir(rot + "Sem riso em lugar nenhum: tirei o balão HAHA.\n", {"cenas": [{"duracao": 9, "trechos": ["Tá pronto.", "Bora!"]}]})
    assert not any("riso" in x for x in f), f
    f, a, _ = conferir(rot, {"cenas": [{"duracao": 9, "trechos": ["Haha, errou!"]}]})
    assert any("narracao.json" in x and "riso" in x for x in f), f
    f, a, _ = conferir("## Resumo do vídeo\n[sem fonte] x", {"cenas": [{"duracao": 9, "trechos": ["Você está com 3 caixas na ONU."]}]})
    assert any("Storyboard" in x for x in f) and any("[sem fonte]" in x for x in f) and any("não está igual" in x for x in f)
    assert any("livro" in x for x in a) and any("algarismo" in x for x in a) and any("sigla" in x for x in a)
    rs = "\n".join(f"## {s}" for s in SECOES_SHORT)
    f, a = conferir_short(rs, True)
    assert any("aprendizado" in x for x in f) and any("não aprovado" in x for x in f), f
    ok = rs.replace("## Teste do aprendizado", "## Teste do aprendizado\n1. A pessoa pulou uma etapa.\n2. A mistura não descansou.\n3. Descanso antes do forno.\n")
    ok = ok.replace("## Regra de bolso", "## Regra de bolso\nPrimeiro descansa, depois assa.\n")
    ok = ok.replace("## Direção", "## Direção\n- Lacunas de curiosidade: abre em 0 s, fecha no fecho\n")
    f, a = conferir_short("Status do roteiro: APROVADO PELO USUARIO (2026-12-08)\n" + ok, True)
    assert not f, f
    f, a = conferir_short(ok, True)
    assert any("não aprovado" in x for x in f), f
    es = "\n".join(f"## {s}" for s in SECOES_ESTUDO)
    f, a = conferir_estudo(es, True)
    assert any("vazia" in x for x in f) and any("não conferido" in x for x in f), f
    ok_e = "Status do estudo: CONFERIDO (2026-12-08)\n" + es.replace("## O que o vídeo vai afirmar", "## O que o vídeo vai afirmar\n1. A massa racha se não descansa.\n").replace("## Fontes do estudo", "## Fontes do estudo\n| # | Afirmação | Fonte |\n|---|---|---|\n| 1 | 1 | Manual X, https://exemplo.org, 2026 |\n")
    f, a = conferir_estudo(ok_e, True)
    assert not f, f
    vazio = open(Path(__file__).resolve().parent.parent / ".claude/skills/direcao-de-video/referencias/modelo-roteiro-de-producao.md", encoding="utf-8").read()
    f, a = conferir_producao(vazio, True)
    assert len(f) >= 8, f
    cues = lambda t: any("efeitos em" in y for y in conferir_producao(f"## 6. Áudio\n| Tempo | Evento |\n|---|---|\n| {t} s | golpe |\n", False)[1])
    assert cues("1,0 / 2,0 / 3,0 / 4,0 / 9,0") and not cues("1,0 / 5,0 / 9,0")
    print("teste OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        teste(); sys.exit(0)
    pasta = Path(sys.argv[1])
    if "--tipo" in sys.argv and sys.argv[sys.argv.index("--tipo") + 1] == "short":
        rot = (pasta / "roteiro.md").read_text(encoding="utf-8")
        f, a = conferir_short(rot, "--aprovado" in sys.argv)
        ep = pasta / "estudo.md"
        if ep.exists():
            f3, a3 = conferir_estudo(ep.read_text(encoding="utf-8"), "--aprovado" in sys.argv)
            f += f3; a += a3
        else:
            f.append("estudo.md falta ao lado do roteiro: todo vídeo e todo short passa por estudo do tema (modelo-estudo.md) antes do roteiro")
        nj = pasta / "midia/narracao.json"
        if nj.exists():
            f2, a2, l = conferir(rot, json.loads(nj.read_text(encoding="utf-8")))
            f += [x for x in f2 if "seção '##" not in x]; a += a2
            print("\n".join(l))
        if "--producao" in sys.argv:
            pp = pasta / "roteiro-de-producao.md"
            if pp.exists():
                f4, a4 = conferir_producao(pp.read_text(encoding="utf-8"), "--conferido" in sys.argv)
                f += f4; a += a4
            else:
                f.append("roteiro-de-producao.md falta ao lado do roteiro: detalhe técnico (câmera, movimento, luz, áudio e pós) antes da voz; modelo em direcao-de-video/referencias/modelo-roteiro-de-producao.md")
        for x in f: print("FALHA ", x)
        for x in a: print("AVISO ", x)
        print(f"\n{len(f)} falha(s), {len(a)} aviso(s)")
        sys.exit(1 if f else 0)
    if "--estudo" in sys.argv:
        ep = pasta / "estudo.md"
        fe, ae = conferir_estudo(ep.read_text(encoding="utf-8"), "--aprovado" in sys.argv) if ep.exists() else (["estudo.md falta na pasta do trabalho"], [])
        for x in fe: print("FALHA ", x)
        for x in ae: print("AVISO ", x)
        if fe: sys.exit(1)
    rot_txt = (pasta / "roteiro.md").read_text(encoding="utf-8")
    f, a, l = conferir(rot_txt, json.loads((pasta / "midia/narracao.json").read_text(encoding="utf-8")))
    if "--aprovado" in sys.argv:
        st = re.search(r"^Status do roteiro:\s*(.*)$", rot_txt, re.M)
        if not (st and st.group(1).upper().startswith("APROVADO PELO USUARIO")):
            f.append("roteiro não aprovado: falta 'Status do roteiro: APROVADO PELO USUARIO (data)'; voz e animação só depois do 'aprovado' do usuário")
    if "--producao" in sys.argv:
        pp = pasta / "roteiro-de-producao.md"
        if pp.exists():
            f4, a4 = conferir_producao(pp.read_text(encoding="utf-8"), "--conferido" in sys.argv)
            f += f4; a += a4
        else:
            f.append("roteiro-de-producao.md falta ao lado do roteiro: detalhe técnico (câmera, movimento, luz, áudio e pós) antes da voz; modelo em direcao-de-video/referencias/modelo-roteiro-de-producao.md")
    print("\n".join(l))
    for x in f: print("FALHA ", x)
    for x in a: print("AVISO ", x)
    print(f"\n{len(f)} falha(s), {len(a)} aviso(s)")
    sys.exit(1 if f else 0)
