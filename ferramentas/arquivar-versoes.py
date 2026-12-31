"""Arquiva versões antigas em .old/ e libera espaço.

Uso:  python ferramentas/arquivar-versoes.py [--executar]     (sem --executar: só mostra o que faria)

Para cada pasta `versoes` (ou `versoes-capa`) dentro de kit/ e projetos/:
  1) move o conteúdo para a pasta irmã `.old/` (junta, sem sobrescrever);
  2) dentro de `.old/` apaga o que é pesado e refazível: vídeo, áudio, renders e imagens grandes;
     guarda o leve: texto, json, legendas, código e imagens pequenas.
Também move para `.old/` os backups soltos de `trabalho/` (roteiro-v1..., *-antes-*, *-v[0-9]*).
Não toca em: entrega/ nem no que está em uso.
`.old/` fica fora do Git (.gitignore).
"""
import os, re, shutil, sys

sys.stdout.reconfigure(encoding="utf-8")
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXECUTAR = "--executar" in sys.argv
PESADO = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".wav", ".mp3", ".m4a", ".flac", ".ogg", ".zip", ".7z"}
IMG = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
IMG_MAX = 300 * 1024
RAIZES = ["kit", "projetos"]
PULAR = {"node_modules", ".git", ".venv", ".old", "entrega"}
BACKUP_CLARO = re.compile(r"(-antes-|antes-do|antes-da|\.bak$)", re.I)
VERSIONADO = re.compile(r"^(?P<base>.+)-v(?P<num>\d+(?:\.\d+)?)(?P<resto>(?:-.*)?)$", re.I)


def _versao_num(texto):
    try:
        return tuple(int(p) for p in texto.split("."))
    except ValueError:
        return (0,)


def arquivos_soltos_obsoletos(fs):
    """Retorna apenas backups inequívocos ou -vN que já têm versão sem sufixo ou -vM maior na mesma pasta."""
    nomes = set(fs)
    grupos = {}
    for nome in fs:
        if nome.startswith("."):
            continue
        stem, ext = os.path.splitext(nome)
        m = VERSIONADO.match(stem)
        if m and not m.group("resto"):
            grupos.setdefault((m.group("base").lower(), ext.lower()), []).append((_versao_num(m.group("num")), nome))
    base_ativa = {}
    for nome in nomes:
        if nome.startswith("."):
            continue
        stem, ext = os.path.splitext(nome)
        m = VERSIONADO.match(stem)
        if not m:
            base_ativa.setdefault((stem.lower(), ext.lower()), True)
    achados = []
    for nome in sorted(fs):
        if nome.startswith("."):
            continue
        if BACKUP_CLARO.search(nome):
            achados.append(nome)
            continue
        stem, ext = os.path.splitext(nome)
        m = VERSIONADO.match(stem)
        if m and not m.group("resto"):
            chave = (m.group("base").lower(), ext.lower())
            maior = max((v for v, _ in grupos.get(chave, [])), default=(0,))
            if chave in base_ativa or _versao_num(m.group("num")) < maior:
                achados.append(nome)
    return achados


def pesado(p):
    ext = os.path.splitext(p)[1].lower()
    if ext in PESADO:
        return True
    return ext in IMG and os.path.getsize(p) > IMG_MAX


def tamanho(p):
    t = 0
    for d, _, fs in os.walk(p):
        for f in fs:
            try:
                t += os.path.getsize(os.path.join(d, f))
            except OSError:
                pass
    return t


def mover_para_old(origem, destino_old):
    alvo = os.path.join(destino_old, os.path.basename(origem))
    n = 2
    while os.path.exists(alvo):
        alvo = os.path.join(destino_old, f"{os.path.basename(origem)}-{n}")
        n += 1
    if EXECUTAR:
        os.makedirs(destino_old, exist_ok=True)
        shutil.move(origem, alvo)
    return alvo


def limpar_pesado(pasta, relatorio):
    for d, _, fs in os.walk(pasta):
        for f in fs:
            p = os.path.join(d, f)
            if pesado(p):
                try:
                    relatorio["apagado"] += os.path.getsize(p)
                    relatorio["n_apagados"] += 1
                    if EXECUTAR:
                        os.remove(p)
                except OSError as e:
                    relatorio["erros"].append((p, str(e)))
            else:
                relatorio["guardado"] += os.path.getsize(p)


def main():
    r = {"apagado": 0, "guardado": 0, "n_apagados": 0, "movidas": 0, "soltos": 0, "erros": []}
    for raiz in RAIZES:
        topo = os.path.join(BASE, raiz)
        if not os.path.isdir(topo):
            continue
        for d, dirs, fs in os.walk(topo):
            dirs[:] = [x for x in dirs if x not in PULAR]
            # pastas de versão
            for nome in list(dirs):
                if nome in ("versoes", "versoes-capa", "versoes-anteriores"):
                    origem = os.path.join(d, nome)
                    old = os.path.join(d, ".old")
                    if not EXECUTAR:  # simulação: mede o que ficaria e o que sairia
                        limpar_pesado(origem, r)
                    # move cada filho para .old (junta)
                    for filho in os.listdir(origem):
                        mover_para_old(os.path.join(origem, filho), old)
                    r["movidas"] += 1
                    if EXECUTAR:
                        try:
                            os.rmdir(origem)
                        except OSError:
                            pass
                    dirs.remove(nome)
            # backups soltos de trabalho/ (só a raiz de trabalho/ de projetos; preserva -vN mais novo)
            if os.path.basename(d) == "trabalho" and os.sep + "projetos" + os.sep in d + os.sep:
                for f in arquivos_soltos_obsoletos(fs):
                    origem = os.path.join(d, f)
                    if not EXECUTAR:
                        print("  moveria:", origem)
                    mover_para_old(origem, os.path.join(d, ".old"))
                    r["soltos"] += 1
    # apaga o pesado dentro de todo .old/
    for raiz in RAIZES:
        for d, dirs, _ in os.walk(os.path.join(BASE, raiz)):
            dirs[:] = [x for x in dirs if x not in {"node_modules", ".git", ".venv"}]
            if os.path.basename(d) == ".old":
                limpar_pesado(d, r)
                dirs[:] = []
    print(("EXECUTADO" if EXECUTAR else "SIMULAÇÃO"), "| pastas de versão movidas:", r["movidas"], "| backups soltos movidos:", r["soltos"])
    print("apagado (pesado):", round(r["apagado"] / 1048576), "MB em", r["n_apagados"], "arquivos | guardado (leve) em .old:", round(r["guardado"] / 1048576), "MB")
    for e in r["erros"][:10]:
        print("erro:", e)


if __name__ == "__main__":
    main()
