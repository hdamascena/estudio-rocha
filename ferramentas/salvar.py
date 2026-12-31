"""Leva as melhorias de cada vídeo para frente (kit e biblioteca), sem duplicar, sem substituir e sem perder nada.

Uso:
  python ferramentas/salvar.py novo projetos/<ep>                  # cria o episódio a partir do kit atual
  python ferramentas/salvar.py fechar projetos/<ep>                # episódio aprovado: leva o que melhorou ao kit e à biblioteca e monta entrega/
  python ferramentas/salvar.py entregar projetos/<ep>              # só (re)monta projetos/<ep>/entrega/ com o que vai para as postagens
  python ferramentas/salvar.py aplicar kit/pendente/<ep>/<arquivo> # depois de mesclar um pendente à mão, ele vai para o kit
  python ferramentas/salvar.py <arquivo> biblioteca/audio/<nome>   # um arquivo novo para a biblioteca, na hora

Pastas do episódio: projetos/<ep>/entrega/ (só o que vai para as postagens: vídeo final, capas,
legenda, publicacao.md, cortes) e projetos/<ep>/trabalho/ (todo o resto). Episódio antigo sem trabalho/ continua funcionando.

Como o kit evolui:
- `novo` guarda em <ep>/.kit-base/ a versão do kit de onde o episódio partiu.
- `fechar` compara três versões de cada arquivo (a de partida, a do episódio e a do kit de hoje):
  só o episódio mudou -> vai para o kit; só o kit mudou (outro vídeo melhorou) -> fica o do kit;
  os dois mudaram -> mescla automática (git merge-file); se as mudanças se chocam, o arquivo do episódio vai para
  kit/pendente/<ep>/ com as marcas de conflito, para mesclar à mão e rodar `aplicar`.
- Episódios criados antes disso (sem .kit-base) também alimentam o kit: o que difere vai para kit/pendente/.
- A versão anterior de todo arquivo do kit vai para kit/.old/<data>-<ep>/; nada é apagado.
- Biblioteca: conteúdo repetido (mesmo hash) não é copiado; nome ocupado vira nome-v2, -v3.
- Tudo fica em kit/HISTORICO.md e biblioteca/HISTORICO.md; kit/REFERENCIA.md aponta o último vídeo deitado e o último short aprovados.
"""
import hashlib, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
BIB, KIT = ROOT / "biblioteca", ROOT / "kit"
PARTES = ("capa",)  # a lousa e o mix ficam no kit: o build.mjs gera <projeto>/trabalho/animacao a cada rodada
# gerados ou específicos de cada projeto: não vão para o kit
PULAR = {"index.html"}
PASTAS_PULAR = {"renders", "node_modules", "revisao", "quadros", ".kit-base", ".hyperframes", "versoes", ".old"}  # .old: histórico do projeto, fica nele
CRLF, LF = bytes([13, 10]), bytes([10])
TEXTO = {".mjs", ".js", ".cjs", ".html", ".json", ".md", ".css", ".svg", ".txt"}
agora = datetime.now()


def ler(p):
    """Conteúdo para comparar: texto com quebra de linha normalizada (CRLF e LF contam como iguais)."""
    b = Path(p).read_bytes()
    return b.replace(CRLF, LF) if Path(p).suffix in TEXTO else b


def h(p):
    return hashlib.sha1(ler(p)).hexdigest()


def registrar(base, linha):
    log = base / "HISTORICO.md"
    novo = not log.exists()
    with log.open("a", encoding="utf8") as f:
        if novo:
            f.write(f"# Histórico de {base.name}\n\n")
        f.write(f"- {agora:%Y-%m-%d %H:%M} · {linha}\n")


def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def livre(p):
    """Primeiro nome livre: p, p-2, p-3... (nunca sobrescreve)."""
    d, n = p, 2
    while d.exists():
        d = p.with_name(f"{p.stem}-{n}{p.suffix}"); n += 1
    return d


def arquivos(base):
    for f in sorted(base.rglob("*")):
        r = f.relative_to(base).as_posix()
        if f.is_file() and r not in PULAR and not PASTAS_PULAR & set(f.relative_to(base).parts) \
                and not (r.startswith("assets/cena") and r.endswith(".mp3")) \
                and f.suffix != ".mp4":  # render e prévia são do episódio, não do kit
            yield f, r


def salvar_biblioteca(src, dest):
    src, dest = Path(src), Path(dest)
    hs = h(src)
    for f in BIB.rglob("*"):
        if f.is_file() and f.suffix not in (".md", ".txt") and h(f) == hs:
            print(f"já na biblioteca: {rel(f)}  (igual a {src.name})")
            return f
    d = dest
    n = 2
    while d.exists():
        d = dest.with_name(f"{dest.stem}-v{n}{dest.suffix}"); n += 1
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, d)
    registrar(BIB, f"novo `{rel(d)}` (de `{rel(src)}`)")
    readme = BIB / "README.md"
    tem_secao = "## Novos a descrever" in readme.read_text(encoding="utf8")
    with readme.open("a", encoding="utf8") as f:
        if not tem_secao:
            f.write("\n## Novos a descrever\n\nDescreva e mova cada linha para a tabela de áudio.\n\n| Arquivo | Som | Chave no `mix.cjs` |\n|---|---|---|\n")
        f.write(f"| {d.name} | DESCREVER (veio de {rel(src)}) | - |\n")
    print(f"SALVO na biblioteca: {rel(d)}  -> descreva a linha DESCREVER no README e o crédito em creditos.txt")
    return d


def gravar_kit(conteudo, dest, ep, origem):
    """Grava no kit guardando a versão anterior em kit/.old/<data>-<ep>/."""
    dest = Path(dest)
    if dest.exists():
        arq = livre(KIT / ".old" / f"{agora:%Y-%m-%d}-{ep}" / dest.relative_to(KIT))
        arq.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(dest, arq)
        registrar(KIT, f"atualizado `{rel(dest)}` ({origem}; anterior em `{rel(arq)}`)")
        print(f"kit atualizado: {rel(dest)}  ({origem}; anterior em {rel(arq)})")
    else:
        registrar(KIT, f"novo `{rel(dest)}` ({origem})")
        print(f"kit novo: {rel(dest)}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(conteudo)


def pendente(f, r, parte, ep, motivo):
    alvo = KIT / "pendente" / ep / parte / r
    if alvo.exists() and h(alvo) == h(f):
        return
    alvo = livre(alvo)
    alvo.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(f, alvo)
    registrar(KIT, f"PENDENTE `{rel(alvo)}` ({motivo})")
    print(f"PENDENTE: {rel(alvo)}  ({motivo})")


def trab(ep_dir):
    """Pasta de trabalho do episódio: trabalho/ se existir, senão a própria pasta."""
    return ep_dir / "trabalho" if (ep_dir / "trabalho").is_dir() else ep_dir


ENTREGA_LEIA = """Entrega deste vídeo: só o que vai para as postagens (YouTube, site, redes).
Montada por `python ferramentas/salvar.py entregar projetos/<ep>` (roda sozinho no `fechar`).
- final.mp4: o vídeo aprovado
- capa*.png: capas (16:9 YouTube; 9:16 e 4:5 quando houver)
- legendas.srt: legenda em português para o YouTube
- publicacao.md: guia de postagem do vídeo principal (título, descrição, capítulos, tags, playlist e o cadastro no site, se houver), um bloco por rede, para colar
- cortes/: cortes verticais (short, reels) com o guia de postagem de cada um (.md, um bloco por rede, para colar), quando houver
Todo o resto (roteiro, animação, som, revisões, versões) fica em ../trabalho/.
"""


def novo(ep_dir):
    ep_dir = Path(ep_dir).resolve()
    if ep_dir.exists():
        sys.exit(f"{rel(ep_dir)} já existe: nada criado.")
    pend = list((KIT / "pendente").rglob("*")) if (KIT / "pendente").exists() else []
    if any(p.is_file() for p in pend):
        print("ATENÇÃO: há melhorias pendentes em kit/pendente/ que ainda não entraram no kit. Mescle antes ou depois deste episódio.")
    t = ep_dir / "trabalho"
    (t / "midia").mkdir(parents=True)
    for parte in PARTES:
        shutil.copytree(KIT / parte, t / parte)
        shutil.copytree(KIT / parte, t / ".kit-base" / parte)
    (ep_dir / "entrega").mkdir()
    (ep_dir / "entrega" / "LEIA-ME.txt").write_text(ENTREGA_LEIA, encoding="utf-8")
    print(f"episódio criado: {rel(ep_dir)} (a partir do kit de {agora:%Y-%m-%d %H:%M})")


def fechar(ep_dir):
    ep_dir = Path(ep_dir).resolve()
    ep = ep_dir.name
    t = trab(ep_dir)
    # 1) áudio novo (SFX e trilha) -> biblioteca
    for f in sorted((t / "midia").glob("*")):
        if f.is_file() and (f.name.startswith("sfx-") or f.name.startswith("trilha")):
            salvar_biblioteca(f, BIB / "audio" / f.name)
    # 2) código e assets -> kit, comparando partida (.kit-base), episódio e kit atual
    tem_base = (t / ".kit-base").exists()
    if not tem_base:
        print(f"{ep} é anterior ao kit versionado: o que difere do kit vai para kit/pendente/{ep}/ para mesclar à mão.")
    n_kit = n_pend = 0
    for parte in PARTES:
        if not (t / parte).exists():
            continue
        for f, r in arquivos(t / parte):
            k, b = KIT / parte / r, t / ".kit-base" / parte / r
            if not k.exists() and not tem_base:
                pendente(f, r, parte, ep, "arquivo novo de episódio sem ponto de partida registrado"); n_pend += 1
            elif not k.exists():
                gravar_kit(f.read_bytes(), k, ep, f"de `{rel(f)}`"); n_kit += 1
            elif h(f) == h(k):
                continue
            elif not tem_base:
                pendente(f, r, parte, ep, "episódio sem ponto de partida registrado"); n_pend += 1
            elif not b.exists():  # criado no episódio e, em paralelo, no kit
                pendente(f, r, parte, ep, "arquivo criado no episódio e no kit"); n_pend += 1
            elif h(k) == h(b):  # só o episódio mudou
                gravar_kit(f.read_bytes(), k, ep, f"de `{rel(f)}`"); n_kit += 1
            elif h(f) == h(b):  # só o kit mudou: outro vídeo já melhorou, fica o do kit
                continue
            elif f.suffix in TEXTO:
                tmp = KIT / "pendente" / ".mescla"
                tmp.mkdir(parents=True, exist_ok=True)
                for nome, src in (("kit", k), ("base", b), ("ep", f)):
                    (tmp / nome).write_bytes(ler(src))
                m = subprocess.run(["git", "merge-file", "-p", "-L", "kit", "-L", "partida", "-L", ep,
                                    str(tmp / "kit"), str(tmp / "base"), str(tmp / "ep")], capture_output=True)
                shutil.rmtree(tmp)
                if CRLF in k.read_bytes():  # mantém o estilo de quebra de linha do kit
                    m.stdout = m.stdout.replace(LF, CRLF)
                if m.returncode == 0:
                    gravar_kit(m.stdout, k, ep, f"mescla automática de `{rel(f)}` com o kit"); n_kit += 1
                else:
                    alvo = livre(KIT / "pendente" / ep / parte / r)
                    alvo.parent.mkdir(parents=True, exist_ok=True)
                    alvo.write_bytes(m.stdout)
                    registrar(KIT, f"PENDENTE `{rel(alvo)}` (conflito com o kit; marcas <<<<<<< no arquivo)")
                    print(f"PENDENTE: {rel(alvo)}  (conflito com o kit; resolva as marcas <<<<<<< e rode aplicar)"); n_pend += 1
            else:
                pendente(f, r, parte, ep, "binário mudou no episódio e no kit"); n_pend += 1
    print(f"fechamento de {ep}: {n_kit} arquivo(s) no kit, {n_pend} pendente(s).")
    entregar(ep_dir)
    final = ep_dir / "entrega" / "final.mp4"  # entrega/ fica depois do encerramento; trabalho/ é apagado
    if (t / "final.mp4").exists() and final.exists():
        gravar_referencia(final)


def formato(video):
    """deitado (16:9) ou short (em pé), pelo tamanho do quadro."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "csv=p=0", str(video)], capture_output=True, text=True, check=True)
    larg, alt = map(int, r.stdout.strip().split(",")[:2])
    return "short" if alt > larg else "deitado"


def gravar_referencia(final, tipo=None):
    """Troca só a linha do formato do vídeo; a do outro formato continua valendo."""
    try:
        tipo = tipo or formato(final)
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        print(f"AVISO: kit/REFERENCIA.md não mudou, não consegui medir {rel(final)}: {e}")
        return
    arq = KIT / "REFERENCIA.md"
    antes = arq.read_text(encoding="utf8").splitlines() if arq.exists() else []
    linhas = {k: next((l for l in antes if l.startswith(f"- {k}: ")), None) for k in ("deitado", "short")}
    linhas[tipo] = f"- {tipo}: `{rel(final)}` ({agora:%Y-%m-%d %H:%M})"
    arq.write_text("# Referência atual\n\nÚltimo vídeo aprovado de cada formato:\n" + "\n".join(l for l in linhas.values() if l)
                   + "\n\nO próximo vídeo do mesmo formato deve ficar pelo menos neste nível. A régua sobe a cada vídeo aprovado.\n",
                   encoding="utf8")
    registrar(KIT, f"referência de {tipo} = `{rel(final)}`")


def entregar(ep_dir):
    """Monta projetos/<ep>/entrega/ com o que vai para as postagens. Arquivo que mudou: a versão anterior vai para <ep>/.old/entrega/."""
    ep_dir = Path(ep_dir).resolve()
    t, e = trab(ep_dir), ep_dir / "entrega"
    if t == ep_dir:
        sys.exit(f"{rel(ep_dir)} não tem trabalho/: separe as pastas antes (entrega/ e trabalho/).")
    e.mkdir(exist_ok=True)
    if not (e / "LEIA-ME.txt").exists():
        (e / "LEIA-ME.txt").write_text(ENTREGA_LEIA, encoding="utf-8")
    itens = [t / "final.mp4", *sorted(t.glob("capa*.png")), t / "midia" / "legendas.srt", t / "publicacao.md"]
    # cortes verticais (short, reels): vídeo + guia de postagem por rede (.md) + legenda (.srt); short não vai para o site
    itens += [(c, Path("cortes") / c.name) for ext in ("*.mp4", "*.md", "*.srt") for c in sorted((t / "cortes").glob(ext))] if (t / "cortes").is_dir() else []
    n = 0
    for it in itens:
        src, nome = it if isinstance(it, tuple) else (it, Path(it.name))
        if not src.exists():
            continue
        dest = e / nome
        if dest.exists():
            if h(dest) == h(src):
                continue
            velho = livre(e.parent / ".old" / "entrega" / nome)
            velho.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(dest, velho)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)  # cópia, não link: render novo no trabalho não muda a entrega aprovada
        n += 1
    falta = [x for x in ("final.mp4", "legendas.srt", "publicacao.md") if not (e / x).exists()]
    print(f"entrega de {ep_dir.name}: {n} arquivo(s) novo(s) em {rel(e)}" + (f"; falta: {', '.join(falta)}" if falta else ""))


def aplicar(pend):
    pend = Path(pend).resolve()
    partes = pend.relative_to(KIT / "pendente").parts  # <ep>/<parte>/<caminho>
    ep, destino = partes[0], KIT.joinpath(*partes[1:])
    texto = pend.read_bytes()
    if b"<<<<<<<" in texto or b">>>>>>>" in texto:
        sys.exit(f"{rel(pend)} ainda tem marcas de conflito: resolva antes de aplicar.")
    if destino.exists() and h(destino) == h(pend):
        print("kit já está igual: nada a aplicar.")
    else:
        gravar_kit(texto, destino, ep, f"pendente mesclado `{rel(pend)}`")
    feito = livre(KIT / ".old" / f"{agora:%Y-%m-%d}-{ep}-pendentes-aplicados" / Path(*partes[1:]))
    feito.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(pend, feito)  # o pendente não é apagado: fica junto das versões


def autoteste():
    import tempfile
    global ROOT, BIB, KIT
    old = (ROOT, BIB, KIT)
    with tempfile.TemporaryDirectory() as td:
        r = Path(td).resolve()
        ROOT, BIB, KIT = r, r / "biblioteca", r / "kit"
        try:
            (KIT / "capa").mkdir(parents=True)
            (KIT / "capa" / "a.txt").write_text("base\n", encoding="utf-8")
            (KIT / "capa" / "c.txt").write_text("capa\n", encoding="utf-8")
            BIB.mkdir(parents=True)
            (BIB / "README.md").write_text("# Biblioteca\n", encoding="utf-8")

            ep = r / "projetos" / "ep01"
            novo(ep)
            assert (ep / "trabalho" / ".kit-base" / "capa" / "a.txt").exists()
            assert (ep / "entrega" / "LEIA-ME.txt").exists()

            # biblioteca: salva, deduplica igual e versiona diferente
            s1 = ep / "trabalho" / "midia" / "sfx-a.mp3"
            s1.write_bytes(b"som-1")
            d1 = salvar_biblioteca(s1, BIB / "audio" / "sfx-a.mp3")
            assert d1.name == "sfx-a.mp3"
            d2 = salvar_biblioteca(s1, BIB / "audio" / "sfx-outro.mp3")
            assert d2 == d1
            s2 = ep / "trabalho" / "midia" / "sfx-b.mp3"
            s2.write_bytes(b"som-2")
            d3 = salvar_biblioteca(s2, BIB / "audio" / "sfx-a.mp3")
            assert d3.name == "sfx-a-v2.mp3"

            # entregar: copia e arquiva versão anterior em .old/entrega/
            (ep / "trabalho" / "final.mp4").write_bytes(b"v1")
            (ep / "trabalho" / "midia" / "legendas.srt").write_text("1\n", encoding="utf-8")
            (ep / "trabalho" / "publicacao.md").write_text("# pub\n", encoding="utf-8")
            entregar(ep)
            assert (ep / "entrega" / "final.mp4").read_bytes() == b"v1"
            (ep / "trabalho" / "final.mp4").write_bytes(b"v2")
            entregar(ep)
            assert (ep / "entrega" / "final.mp4").read_bytes() == b"v2"
            assert (ep / ".old" / "entrega" / "final.mp4").read_bytes() == b"v1"

            # referência: cada formato troca só a própria linha; vídeo que não dá para medir não mexe em nada
            final = ep / "entrega" / "final.mp4"
            gravar_referencia(final, "deitado"); gravar_referencia(final, "short"); gravar_referencia(final, "short")
            ref = (KIT / "REFERENCIA.md").read_text(encoding="utf8")
            assert ref.count("- deitado: `projetos/ep01/entrega/final.mp4`") == ref.count("- short: ") == 1
            gravar_referencia(final)
            assert (KIT / "REFERENCIA.md").read_text(encoding="utf8") == ref
        finally:
            ROOT, BIB, KIT = old
    print("autoteste ok: salvar (novo, biblioteca dedup/versão e entregar).")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--autoteste"]:
        autoteste()
    elif len(a) == 2 and a[0] in ("novo", "fechar", "aplicar", "entregar"):
        {"novo": novo, "fechar": fechar, "aplicar": aplicar, "entregar": entregar}[a[0]](a[1])
    elif len(a) == 2:
        destino = (Path.cwd() / a[1]).resolve()
        if BIB not in destino.parents:
            sys.exit("destino precisa estar dentro de biblioteca/")
        salvar_biblioteca(a[0], destino)
    else:
        sys.exit(__doc__)
