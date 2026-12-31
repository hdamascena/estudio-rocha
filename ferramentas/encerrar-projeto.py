"""Encerra um projeto depois de postado: "projeto postado é projeto encerrado".

Uso:
  python ferramentas/encerrar-projeto.py projetos/<ep> --postado <link>                         # simulação (padrão): mostra o que guarda e o que apaga
  python ferramentas/encerrar-projeto.py projetos/<ep> --postado <link> --licoes-salvas --executar
  python ferramentas/encerrar-projeto.py --teste

O que faz com --executar (nesta ordem; qualquer trava aborta antes de apagar):
  1. exige a entrega (entrega/final.mp4) e o link da postagem (--postado);
  2. exige que as lições do projeto já estejam salvas em melhorias/ e no kit (--licoes-salvas: quem encerra confirma;
     o kit não pode ter pendência em kit/pendente/<ep>/);
  3. (opcional --fechar) roda salvar.py fechar, que leva o que melhorou ao kit e ao áudio novo à biblioteca; projetos antigos já
     fechados usam --sem-fechar, que é o padrão;
  4. monta registro/ com o que vale guardar e é pequeno: roteiro, estudo, fontes, briefing, histórico de produção, cenas e tempos
     (texto e JSON até 1 MB; nenhum vídeo, áudio ou imagem);
  5. grava ENCERRADO.md (data, link, o que foi guardado e onde, espaço liberado);
  6. apaga trabalho/ e .old/ do projeto. entrega/ fica (arquivos finais, cortes e guias de postagem).
Projeto com corte ou short ainda sem postar não se encerra: encerre depois da última postagem.
"""
import argparse, datetime, filecmp, os, shutil, subprocess, sys, tempfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parent.parent
GUARDAR = ["roteiro.md", "estudo.md", "fontes.md", "briefing.md", "estado.md", "pesquisa-last30days.md", "cenas.json",
           "midia/narracao.json", "midia/tempos.json"]
LIMITE = 1_000_000


def tamanho(p: Path) -> int:
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file()) if p.exists() else 0


def mb(n: int) -> str:
    return f"{n / 1e6:.0f} MB"


def reunir(trab: Path):
    """Arquivos pequenos de texto para o registro: lista de (origem, destino relativo a registro/)."""
    out = []
    for r in GUARDAR:
        f = trab / r
        if f.is_file() and f.stat().st_size <= LIMITE:
            nome = "historico-de-producao.md" if r == "estado.md" else Path(r).name
            out.append((f, nome))
    for f in sorted(trab.rglob("*.md")):  # estudos e pareceres de dentro das etapas (visual, provas), que sumiriam com o trabalho/
        rel = f.relative_to(trab)
        if rel.parts[0] != "shorts-roteiro" and str(rel) != "estudo.md" and not {".old", "node_modules"} & set(rel.parts) \
                and (f.name.startswith(("estudo", "parecer")) or rel.parts[0] == "pareceres") and f.stat().st_size <= LIMITE:
            out.append((f, str(Path("estudos") / rel)))
    for pasta, destino in (("shorts-roteiro", "shorts"),):
        base = trab / pasta
        if base.is_dir():
            for f in sorted(base.rglob("*.md")):
                if f.stat().st_size <= LIMITE:
                    out.append((f, str(Path(destino) / f.relative_to(base))))
    return out


def encerrar(ep: Path, postado: str, executar: bool, licoes: bool, fechar: bool, saida=print) -> int:
    trab, entrega = ep / "trabalho", ep / "entrega"
    if not entrega.is_dir() or not (entrega / "final.mp4").exists():
        saida(f"trava: {ep.name} sem entrega/final.mp4; nada a encerrar"); return 1
    if not trab.is_dir():
        saida(f"{ep.name} não tem trabalho/: já está encerrado ou usa a estrutura antiga"); return 1
    if not postado.startswith("http"):
        saida("trava: informe o link da postagem em --postado (projeto só se encerra depois de postado)"); return 1
    pend = RAIZ / "kit" / "pendente" / ep.name
    if pend.exists() and any(f.is_file() for f in pend.rglob("*")):
        saida(f"trava: kit/pendente/{ep.name}/ tem arquivo para mesclar; resolva antes de encerrar"); return 1
    mudou = [v for v in (entrega / "final.mp4", *(entrega / "cortes").glob("*.mp4"))
             if (trab / v.relative_to(entrega)).exists() and not filecmp.cmp(v, trab / v.relative_to(entrega), shallow=False)]
    if fechar and mudou:  # fechar trocaria o que foi postado pela versão do trabalho, e a postada seria apagada com .old/
        saida("trava: a versão em trabalho/ é diferente da postada em entrega/: " + ", ".join(v.name for v in mudou)
              + "; tire a do trabalho/ ou confirme com o usuário qual vale"); return 1
    itens = reunir(trab)
    apagar = tamanho(trab) + tamanho(ep / ".old")
    saida(f"projeto: {ep.name}\n  postado: {postado}\n  entrega/ fica ({mb(tamanho(entrega))}), com cortes e guias")
    saida(f"  registro/ vai guardar {len(itens)} arquivo(s) de texto: " + ", ".join(d for _, d in itens))
    saida(f"  trabalho/ + .old/ serão apagados: {mb(apagar)}")
    if not executar:
        saida("simulação: nada foi feito. Para executar: --licoes-salvas --executar"); return 0
    if not licoes:
        saida("trava: confirme com --licoes-salvas que as lições estão em melhorias/ e que o kit está em dia"); return 1
    if fechar:
        r = subprocess.run([sys.executable, str(RAIZ / "ferramentas" / "salvar.py"), "fechar", str(ep)])
        if r.returncode:
            saida("trava: salvar.py fechar falhou; nada foi apagado"); return 1
        if pend.exists() and any(f.is_file() for f in pend.rglob("*")):
            saida(f"trava: o fechamento deixou pendência em kit/pendente/{ep.name}/; mescle e rode de novo"); return 1
    reg = ep / "registro"
    reg.mkdir(exist_ok=True)
    for src, nome in itens:
        dest = reg / nome
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    agora = datetime.datetime.now().astimezone()
    (ep / "ENCERRADO.md").write_text(
        f"# Projeto encerrado: {ep.name}\n\nEncerrado em {agora:%Y-%m-%d %H:%M}, depois de postado: {postado}\n\n"
        "- `entrega/`: arquivos finais, cortes e guias de postagem (o que foi para as redes).\n"
        "- `registro/`: roteiro, estudo do tema, fontes, histórico de produção, cenas e tempos (texto pequeno, sem vídeo, áudio nem imagem).\n"
        "- Lições: `melhorias/` (por função) e `kit/` e `biblioteca/` (o que melhorou e o áudio novo), salvos antes de apagar.\n"
        f"- Apagado: `trabalho/` e `.old/` ({mb(apagar)}): renders, quadros, versões, logs e código de montagem. Para refazer, parta do `registro/` e do kit.\n",
        encoding="utf-8")
    for p in (trab, ep / ".old"):
        if p.exists():
            shutil.rmtree(p)
    saida(f"encerrado: {ep.name}; {mb(apagar)} liberados; registro em {ep.name}/registro")
    return 0


def teste():
    with tempfile.TemporaryDirectory() as td:
        ep = Path(td) / "projetos" / "x-01"
        (ep / "entrega").mkdir(parents=True)
        (ep / "trabalho" / "midia").mkdir(parents=True)
        (ep / "entrega" / "final.mp4").write_bytes(b"v")
        (ep / "trabalho" / "roteiro.md").write_text("r", encoding="utf-8")
        (ep / "trabalho" / "estado.md").write_text("e", encoding="utf-8")
        (ep / "trabalho" / "render.mp4").write_bytes(b"x" * 5000)
        m = []
        assert encerrar(ep, "", False, False, False, m.append) == 1  # sem link
        assert encerrar(ep, "https://youtu.be/abc", False, False, False, m.append) == 0 and (ep / "trabalho").exists()  # simulação
        assert encerrar(ep, "https://youtu.be/abc", True, False, False, m.append) == 1 and (ep / "trabalho").exists()  # sem lições
        (ep / "trabalho" / "final.mp4").write_bytes(b"outra versao")
        assert encerrar(ep, "https://youtu.be/abc", True, True, True, m.append) == 1 and "postada" in m[-1]  # trocaria o vídeo postado
        assert encerrar(ep, "https://youtu.be/abc", True, True, False, m.append) == 0
        assert not (ep / "trabalho").exists() and (ep / "registro" / "historico-de-producao.md").exists() and (ep / "ENCERRADO.md").exists()
        assert (ep / "entrega" / "final.mp4").read_bytes() == b"v" and not list(ep.rglob("render.mp4"))
    print("teste OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        teste(); sys.exit(0)
    a = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    a.add_argument("projeto"); a.add_argument("--postado", default="")
    a.add_argument("--executar", action="store_true"); a.add_argument("--licoes-salvas", action="store_true")
    a.add_argument("--fechar", action="store_true", help="roda salvar.py fechar antes (projeto novo, ainda não fechado)")
    x = a.parse_args()
    sys.exit(encerrar(Path(x.projeto).resolve(), x.postado, x.executar, x.licoes_salvas, x.fechar))
