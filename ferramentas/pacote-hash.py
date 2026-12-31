#!/usr/bin/env python3
"""Prende a aprovação do pacote aos arquivos exatos (ideia do operator-approval-loop do ECC, MIT).
Uso: python ferramentas/pacote-hash.py gravar|conferir projetos/<nome>
     python ferramentas/pacote-hash.py liberar projetos/<nome> --sim "<o que o usuário escreveu, literal>"
gravar: grava entrega/pacote.sha256 com o sha256 de cada arquivo da entrega.
conferir: compara; se algo mudou, saiu 1 e lista: o 'sim' do usuário vale só para a versão antiga.
liberar: só depois do "aprovado" do usuário no chat. Exige APROVACAO.md com "Status: PRONTO PARA APROVAR" e o pacote igual ao gravado;
  grava entrega/liberacao.json (frase do usuário, data, sha do pacote) e passa o status para "APROVADO PELO USUÁRIO".
  Sem esse arquivo nada é enviado:
  o vídeo só sai no fim do fluxo, com o pacote exato que o usuário aprovou.
liberado: python ferramentas/pacote-hash.py liberado <arquivo-dentro-de-entrega>: sai 0 se pode ser enviado, 1 e lista os motivos se não.
  Vale para QUALQUER caminho de envio: rode antes de chamar a ferramenta de publicar."""
import hashlib
import os
import sys

IGNORAR = {"pacote.sha256", "publicado.json", "APROVACAO.md", "liberacao.json", "aprenda.json"}


def hash_arquivo(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def varrer(entrega):
    achados = {}
    for pasta, _, arquivos in os.walk(entrega):
        for nome in arquivos:
            if nome in IGNORAR and pasta == entrega:
                continue
            caminho = os.path.join(pasta, nome)
            achados[os.path.relpath(caminho, entrega).replace(os.sep, "/")] = hash_arquivo(caminho)
    return achados


def rodar(acao, projeto):
    entrega = os.path.join(projeto, "entrega")
    if not os.path.isdir(entrega):
        print("sem pasta entrega/ em " + projeto)
        return 2
    atual = varrer(entrega)
    arquivo = os.path.join(entrega, "pacote.sha256")
    if acao == "gravar":
        with open(arquivo, "w", encoding="utf-8", newline="\n") as f:
            f.writelines("%s  %s\n" % (h, n) for n, h in sorted(atual.items()))
        print("gravado: %d arquivos" % len(atual))
        return 0
    if not os.path.exists(arquivo):
        print("sem pacote.sha256: o pacote ainda não foi gravado")
        return 1
    with open(arquivo, encoding="utf-8") as f:
        antes = dict((n, h) for h, n in (x.rstrip("\r\n").split("  ", 1) for x in f if x.strip()))
    mudou = sorted(n for n in atual if n in antes and atual[n] != antes[n])
    novos = sorted(set(atual) - set(antes))
    faltam = sorted(set(antes) - set(atual))
    if not (mudou or novos or faltam):
        print("pacote igual ao aprovado")
        return 0
    print("o pacote mudou depois de gravado; o sim vale só para a versão antiga")
    for rotulo, lista in (("mudou", mudou), ("novo", novos), ("sumiu", faltam)):
        for n in lista:
            print("  %s: %s" % (rotulo, n))
    return 1


def sha_pacote(entrega):
    with open(os.path.join(entrega, "pacote.sha256"), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def status_aprovacao(entrega):
    try:
        with open(os.path.join(entrega, "APROVACAO.md"), encoding="utf-8") as f:
            for linha in f:
                if linha.startswith("Status:"):
                    return linha.strip()
    except OSError:
        pass
    return ""


def liberar(projeto, sim):
    import json, re, datetime
    entrega = os.path.join(projeto, "entrega")
    if len(sim.strip()) < 3:
        print("faltou a frase do usuário (--sim): liberar só vale depois do 'aprovado' dele no chat")
        return 2
    if not status_aprovacao(entrega).startswith("Status: PRONTO PARA APROVAR"):
        print("APROVACAO.md precisa estar com 'Status: PRONTO PARA APROVAR' (hoje: %r)" % (status_aprovacao(entrega) or "ausente"))
        return 1
    if rodar("conferir", projeto) != 0:
        print("o pacote mudou ou não foi gravado: regrave, mostre ao usuário e peça o sim de novo")
        return 1
    agora = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
    with open(os.path.join(entrega, "liberacao.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"em": agora, "sim_do_usuario": sim.strip(), "pacote_sha256": sha_pacote(entrega)}, f, ensure_ascii=False, indent=1)
    ap = os.path.join(entrega, "APROVACAO.md")
    with open(ap, encoding="utf-8") as f:
        txt = f.read()
    txt = re.sub(r"^Status:.*$", "Status: APROVADO PELO USUARIO (%s)" % agora[:10], txt, count=1, flags=re.M)
    with open(ap, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    print("liberado em %s: o pacote gravado pode ser enviado" % agora)
    return 0


def checar_liberacao(caminho):
    """Devolve a lista de motivos pelos quais `caminho` (arquivo dentro de projetos/<ep>/entrega/) NÃO pode ser enviado. Vazia = liberado."""
    import json
    caminho = os.path.abspath(caminho).replace(os.sep, "/")
    if "/entrega/" not in caminho:
        return ["o arquivo %s não está em projetos/<ep>/entrega/: só o que passou pelo fluxo e entrou no pacote pode ser enviado" % caminho]
    base, rel = caminho.split("/entrega/", 1)
    entrega = base + "/entrega"
    motivos = []
    if not os.path.exists(entrega + "/liberacao.json"):
        return ["sem entrega/liberacao.json: o usuário ainda não aprovou o pacote (fluxo: revisores -> APROVACAO.md -> sim do usuário -> pacote-hash liberar)"]
    if not os.path.exists(entrega + "/pacote.sha256"):
        return ["sem pacote.sha256"]
    try:
        with open(entrega + "/liberacao.json", encoding="utf-8") as f:
            lib = json.load(f)
    except (OSError, json.JSONDecodeError):
        return ["entrega/liberacao.json ilegível ou corrompido: libere o pacote novamente"]
    if lib.get("pacote_sha256") != sha_pacote(entrega):
        motivos.append("o pacote foi regravado depois da liberação: o sim vale só para a versão antiga")
    if not status_aprovacao(entrega).startswith("Status: APROVADO PELO USUARIO"):
        motivos.append("APROVACAO.md não está como APROVADO PELO USUARIO (hoje: %r)" % status_aprovacao(entrega))
    atual = varrer(entrega)
    with open(entrega + "/pacote.sha256", encoding="utf-8") as f:
        antes = dict((n, h) for h, n in (x.rstrip("\r\n").split("  ", 1) for x in f if x.strip()))
    if atual != antes:
        motivos.append("os arquivos da entrega mudaram depois da aprovação (rode pacote-hash conferir)")
    if rel not in antes:
        motivos.append("%s não está no pacote aprovado" % rel)
    return motivos


def autoteste():
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        ent = os.path.join(td, "entrega")
        os.makedirs(os.path.join(ent, "sub"))
        with open(os.path.join(ent, "a.txt"), "w", encoding="utf-8") as f:
            f.write("v1")
        with open(os.path.join(ent, "sub", "b.txt"), "w", encoding="utf-8") as f:
            f.write("b1")
        with open(os.path.join(ent, "APROVACAO.md"), "w", encoding="utf-8") as f:
            f.write("ignorado")
        assert rodar("gravar", td) == 0
        assert rodar("conferir", td) == 0
        with open(os.path.join(ent, "APROVACAO.md"), "w", encoding="utf-8") as f:
            f.write("alterado")
        assert rodar("conferir", td) == 0
        with open(os.path.join(ent, "a.txt"), "w", encoding="utf-8") as f:
            f.write("v2")
        assert rodar("conferir", td) == 1
        # liberação: exige status, pacote igual, e trava envio se algo mudar depois
        with open(os.path.join(ent, "APROVACAO.md"), "w", encoding="utf-8") as f:
            f.write("# x\n\nStatus: PRONTO PARA APROVAR\n")
        with open(os.path.join(ent, "a.txt"), "w", encoding="utf-8") as f:
            f.write("v1")
        assert checar_liberacao(os.path.join(ent, "a.txt"))  # antes de liberar: bloqueado
        assert rodar("gravar", td) == 0
        assert liberar(td, "") == 2
        assert liberar(td, "aprovado") == 0
        assert checar_liberacao(os.path.join(ent, "a.txt")) == []
        assert checar_liberacao(os.path.join(td, "fora.txt"))
        with open(os.path.join(ent, "a.txt"), "w", encoding="utf-8") as f:
            f.write("v3")
        assert checar_liberacao(os.path.join(ent, "a.txt"))  # mudou depois da aprovação: bloqueado
    print("autoteste ok: pacote-hash (gravar, conferir, ignorados, alteração detectada, liberação e bloqueio).")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:2] == ["--autoteste"]:
        autoteste()
        return 0
    if len(sys.argv) == 3 and sys.argv[1] == "liberado":
        motivos = checar_liberacao(sys.argv[2])
        print("liberado para envio" if not motivos else "NAO liberado:\n  - " + "\n  - ".join(motivos))
        return 1 if motivos else 0
    if len(sys.argv) >= 3 and sys.argv[1] == "liberar":
        args = sys.argv[2:]
        sim = ""
        if "--sim" in args:
            i = args.index("--sim")
            if i + 1 < len(args):
                sim = args[i + 1]
                del args[i:i + 2]
            else:
                del args[i]
        if len(args) != 1:
            print(__doc__)
            return 2
        return liberar(args[0], sim)
    if len(sys.argv) != 3 or sys.argv[1] not in ("gravar", "conferir"):
        print(__doc__)
        return 2
    return rodar(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    sys.exit(main())
