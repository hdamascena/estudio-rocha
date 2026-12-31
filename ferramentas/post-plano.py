#!/usr/bin/env python3
"""Plano de postagem de uma peça (qualquer rede) com a mesma trava do vídeo: só publica ou agenda o que o usuário aprovou, no estado exato em que viu.

Pasta da peça: marketing/<marca>/<aaaa-mm-dd-nome>/  com  publicar/plano.json  e  APROVACAO.md ("Status: PRONTO PARA APROVAR").
Uso:  python ferramentas/post-plano.py checar   <pasta-da-peça>
      python ferramentas/post-plano.py previa   <pasta-da-peça>      # grava publicar/previa.md (tabela do que vai sair)
      python ferramentas/post-plano.py liberar  <pasta-da-peça> --sim "<o que o usuário escreveu, literal>"
      python ferramentas/post-plano.py liberado <pasta-da-peça> [--rede instagram]   # sai 0 só se pode publicar/agendar agora
      python ferramentas/post-plano.py --teste
plano.json = {"marca": "<marca>", "posts": [{"rede": "instagram|tiktok|youtube|youtube-shorts|site", "conta": "<perfil>",
  "formato": "reel|short|carrossel|feed|aula|story", "arquivos": ["publicar/x/slide-1.png"], "texto": "publicar/x/publicacao.md",
  "publishAt": "2026-12-10T18:30:00-03:00", "menor_aparece": false, "voz_clonada": false, "trilha": "mixkit|propria|outra"}]}
checar: confere arquivos, conta, horário (futuro, até 1 ano), menor sem autorização, voz clonada sem rótulo, trilha de origem desconhecida.
liberar: só depois do "aprovado" do usuário no chat; exige checar sem erro, grava publicar/liberacao-post.json com o sha256 de cada arquivo, do texto e do plano.
liberado: mudou qualquer arquivo, texto, horário ou destino depois da aprovação => recusa (o sim vale só para a versão que ele viu).
Conta marcada como manual em marcas/<marca>/contas.json: vale o mesmo preview e o mesmo liberar; depois a conversa entrega os arquivos, o texto e o horário prontos e o usuário publica. "modo": "agendar"|"manual" no post muda o padrão.
A publicação em si é feita por você ou pela conversa logo depois do liberar, como agendamento na própria plataforma: nada fica rodando sozinho depois."""
import datetime, hashlib, json, os, sys

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REDES = {"instagram", "tiktok", "youtube", "youtube-shorts", "site"}
LIB = "liberacao-post.json"


def contas(marca):
    """marcas/<marca>/contas.json: {"instagram": {"@perfil": "agendar"}, "youtube": {"Canal": "manual"}}. "manual": você publica à mão."""
    p = os.path.join(RAIZ, "marcas", marca or "", "contas.json")
    return json.load(open(p, encoding="utf-8-sig")) if marca and os.path.isfile(p) else {}


def modo(p, marca):
    return p.get("modo") or contas(marca).get(p.get("rede"), {}).get(p.get("conta"), "agendar")


def sha(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def carregar(pasta):
    return json.load(open(os.path.join(pasta, "publicar", "plano.json"), encoding="utf-8-sig"))


def agora():
    return datetime.datetime.now().astimezone()


def checar(pasta, plano):
    erros = []
    posts = plano.get("posts") or []
    if not posts:
        erros.append("plano sem posts")
    da_marca = contas(plano.get("marca"))
    if not da_marca:
        erros.append(f"falta marcas/{plano.get('marca')}/contas.json (modelo em marcas/_modelo/contas.json)")
    autoriz = os.path.join(RAIZ, "marcas", plano.get("marca", ""), "autorizacoes.md")
    for i, p in enumerate(posts, 1):
        t = f"post {i} ({p.get('rede')}/{p.get('conta')})"
        if p.get("rede") not in REDES:
            erros.append(f"{t}: rede desconhecida (use {sorted(REDES)})")
            continue
        if da_marca and p.get("conta") not in da_marca.get(p["rede"], {}):
            erros.append(f"{t}: conta fora da lista {sorted(da_marca.get(p['rede'], {}))}")
        for a in (p.get("arquivos") or []) + ([p["texto"]] if p.get("texto") else []):
            if not os.path.isfile(os.path.join(pasta, a)):
                erros.append(f"{t}: arquivo ausente {a}")
        if not p.get("texto"):
            erros.append(f"{t}: sem arquivo de texto (legenda, título, hashtags)")
        try:
            quando = datetime.datetime.fromisoformat(p["publishAt"])
            if quando.tzinfo is None:
                erros.append(f"{t}: publishAt sem fuso (use -03:00)")
            elif quando <= agora():
                erros.append(f"{t}: horário já passou")
            elif quando > agora() + datetime.timedelta(days=365):
                erros.append(f"{t}: mais de um ano à frente (as redes não aceitam)")
        except Exception:
            erros.append(f"{t}: publishAt inválido (ISO com fuso)")
        if p.get("menor_aparece") and not os.path.exists(autoriz):
            erros.append(f"{t}: menor aparece e não há {autoriz}")
        if p.get("voz_clonada") and p["rede"] in ("instagram", "tiktok") and not p.get("rotulo_ia"):
            erros.append(f"{t}: voz clonada exige \"rotulo_ia\": true (marcar conteúdo de IA)")
        # trilha de outra origem: so com o sim do usuario para aquele post, literal, em "musica_sim"
        if p["rede"] == "tiktok" and p.get("trilha") not in ("mixkit", "propria") and not (p.get("trilha") == "outra" and str(p.get("musica_sim") or "").strip()):
            erros.append(f"{t}: TikTok só com trilha 'mixkit' ou 'propria' (a confirmação de música é fixa da ficha)")
        if p.get("formato") in ("reel", "short", "aula"):
            for a in p.get("arquivos") or []:
                if a.lower().endswith((".mp4", ".mov")):
                    import subprocess
                    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "pacote-hash.py"), "liberado",
                                        os.path.normpath(os.path.join(pasta, a))], capture_output=True, text=True,
                                       encoding="utf-8", errors="replace", timeout=30)
                    if r.returncode != 0:
                        erros.append(f"{t}: vídeo {a} sem liberação do pacote de vídeo (pacote-hash.py liberado): {r.stdout.strip()[:120]}")
    return erros


def hashes(pasta, plano):
    arqs = {"publicar/plano.json": sha(os.path.join(pasta, "publicar", "plano.json"))}
    for p in plano["posts"]:
        for a in (p.get("arquivos") or []) + [p["texto"]]:
            arqs[a] = sha(os.path.join(pasta, a))
    return arqs


def previa(pasta, plano):
    L = [f"# Prévia de postagem: {os.path.basename(os.path.abspath(pasta))}", "",
         "| # | Rede | Conta | Formato | Quando | Como sai | Arquivos | Texto |", "|---|---|---|---|---|---|---|---|"]
    for i, p in enumerate(plano["posts"], 1):
        L.append(f"| {i} | {p['rede']} | {p['conta']} | {p.get('formato','')} | {p['publishAt']} | {p.get('como') or ('você publica à mão' if modo(p, plano.get('marca')) == 'manual' else 'a conversa agenda')} | {', '.join(p.get('arquivos') or [])} | {p['texto']} |")
    L += ["", "## Texto de cada post", ""]
    for i, p in enumerate(plano["posts"], 1):
        txt = open(os.path.join(pasta, p["texto"]), encoding="utf-8-sig").read().strip()
        L += [f"### {i}. {p['rede']} ({p['conta']})", "", txt, ""]
    out = os.path.join(pasta, "publicar", "previa.md")
    open(out, "w", encoding="utf-8", newline="\n").write("\n".join(L))
    return out


def status_aprovacao(pasta):
    f = os.path.join(pasta, "APROVACAO.md")
    if not os.path.isfile(f):
        return None
    for l in open(f, encoding="utf-8-sig"):
        if l.lower().startswith("status:"):
            return l.split(":", 1)[1].strip()
    return None


def liberar(pasta, plano, sim):
    erros = checar(pasta, plano)
    if erros:
        return erros
    st = status_aprovacao(pasta)
    if not st or not st.upper().startswith("PRONTO PARA APROVAR"):
        return [f"APROVACAO.md precisa de 'Status: PRONTO PARA APROVAR' (hoje: {st})"]
    if not sim.strip():
        return ["--sim exige a frase do usuário, literal"]
    json.dump({"sim": sim, "data": agora().isoformat(), "hashes": hashes(pasta, plano)},
              open(os.path.join(pasta, "publicar", LIB), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    return []


def liberado(pasta, rede=None):
    lib = os.path.join(pasta, "publicar", LIB)
    if not os.path.isfile(lib):
        return ["sem liberacao-post.json: o usuário ainda não aprovou esta peça (rode previa, mostre, espere o sim, rode liberar)"]
    st = status_aprovacao(pasta)
    if not st or "|" in st or not st.upper().startswith(("PRONTO PARA APROVAR", "APROVADO")):  # começo exato: "REPROVADO" contém "APROVADO"
        return [f"APROVACAO.md precisa estar como PRONTO PARA APROVAR ou APROVADO (hoje: {st})"]
    try:
        plano = carregar(pasta)
        with open(lib, encoding="utf-8") as f:
            guardado = json.load(f)["hashes"]
        atual = hashes(pasta, plano)
    except (OSError, ValueError, KeyError) as erro:
        return [f"não foi possível conferir a liberação: {erro}"]
    motivos = [f"mudou depois do 'sim': {a}" for a in atual if guardado.get(a) != atual[a]]
    motivos += [f"saiu do plano depois do 'sim': {a}" for a in guardado if a not in atual]
    motivos += checar(pasta, plano)
    for i, p in enumerate(plano.get("posts") or [], 1):
        if rede and p.get("rede") != rede:
            continue
        try:
            quando = datetime.datetime.fromisoformat(p["publishAt"])
            if quando.tzinfo is not None and quando <= agora():
                msg = f"post {i}: o horário {p['publishAt']} já passou; peça novo horário ao usuário"
                if msg not in motivos:
                    motivos.append(msg)
        except Exception:
            pass
    return motivos


def teste():
    import tempfile
    global contas
    contas = lambda marca: {"instagram": {"@teste": "manual"}}
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "publicar", "ig"))
        open(os.path.join(d, "publicar", "ig", "a.png"), "wb").write(b"x")
        open(os.path.join(d, "publicar", "ig", "t.md"), "w", encoding="utf-8").write("legenda")
        futuro = (agora() + datetime.timedelta(days=3)).isoformat()
        plano = {"marca": "teste", "posts": [{"rede": "instagram", "conta": "@teste", "formato": "feed",
                 "arquivos": ["publicar/ig/a.png"], "texto": "publicar/ig/t.md", "publishAt": futuro}]}
        json.dump(plano, open(os.path.join(d, "publicar", "plano.json"), "w"))
        assert checar(d, plano) == []
        plano["posts"][0]["conta"] = "outra"
        assert any("conta" in e for e in checar(d, plano))
        plano["posts"][0]["conta"] = "@teste"
        open(os.path.join(d, "APROVACAO.md"), "w").write("Status: PRONTO PARA APROVAR\n")
        assert liberado(d)  # ainda sem liberar
        assert liberar(d, plano, "aprovado") == []
        assert liberado(d) == []
        open(os.path.join(d, "publicar", "ig", "t.md"), "w", encoding="utf-8").write("legenda mudou")
        assert any("mudou" in m for m in liberado(d))
        plano["posts"][0]["publishAt"] = "2020-01-01T10:00:00-03:00"
        assert any("passou" in e for e in checar(d, plano))
    print("teste OK")


def _valor_flag(args, flag):
    if flag in args:
        i = args.index(flag)
        return args[i + 1] if i + 1 < len(args) else ""
    return None


def main(a):
    if a == ["--teste"]:
        teste(); return 0
    if len(a) < 2 or a[0] not in ("checar", "previa", "liberar", "liberado"):
        print(__doc__); return 1
    cmd, pasta = a[0], a[1]
    if cmd == "liberado":
        m = liberado(pasta, _valor_flag(a, "--rede"))
        print("NAO liberado:\n  " + "\n  ".join(m) if m else "liberado")
        return 1 if m else 0
    plano = carregar(pasta)
    if cmd == "checar":
        e = checar(pasta, plano)
        print("\n".join(e) if e else "plano OK")
        return 1 if e else 0
    if cmd == "previa":
        print(previa(pasta, plano)); return 0
    sim = _valor_flag(a, "--sim") or ""
    e = liberar(pasta, plano, sim)
    print("\n".join(e) if e else "liberado: publicar/liberacao-post.json gravado")
    return 1 if e else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
