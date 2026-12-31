"""pecas3d: uma linha descreve uma peça 3D; o Blender (sem interface) constrói, exporta GLB e faz uma prévia.

  python ferramentas/pecas3d/pecas3d.py exemplos/flange.peca
  python ferramentas/pecas3d/pecas3d.py --expr "caixa(4,2,0.4) | corta(cilindro(0.5,1))" --nome flange
  python ferramentas/pecas3d/pecas3d.py --avaliar            # roda avaliacao/tarefas.json
Opções: --saida PASTA (padrão: pecas3d/saida) · --sem-previa · --formato conciso|detalhado · --blender CAMINHO
        --aberta-ok (exporta mesmo se a malha não for fechada)
Códigos de saída: 0 ok · 1 erro no script · 2 uso errado da linha de comando · 3 peça inválida (malha aberta)
Cada chamada é anotada em saida/diario.jsonl (data, nome, resultado, tempo, impressão do script).
Linguagem e exemplos: LEIA-ME.md. Só biblioteca padrão do Python; precisa do Blender 4.2+ instalado."""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8")


def achar_blender(dado=None):
    for c in (dado, os.environ.get("BLENDER_EXE"), shutil.which("blender")):
        if c and Path(c).exists():
            return str(c)
    achados = sorted(glob.glob("C:/Program Files/Blender Foundation/Blender */blender.exe"), reverse=True)
    if achados:
        return achados[0]
    sys.exit("ERRO: Blender não encontrado. Informe com --blender CAMINHO ou a variável BLENDER_EXE.")


def construir(codigo, nome, saida, blender, previa=True, timeout=180, aberta_ok=False):
    """Devolve o dicionário do relatório (ok True/False). Nunca levanta por erro de script do usuário."""
    saida = Path(saida).resolve()
    saida.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        cfg = Path(tmp) / "cfg.json"
        cfg.write_text(json.dumps({"codigo": codigo, "nome": nome, "saida": saida.as_posix(), "previa": previa,
                                    "aberta_ok": aberta_ok}),
                       encoding="utf-8")
        cmd = [blender, "-b", "--factory-startup", "-noaudio", "--python-exit-code", "1",
               "--python", str(AQUI / "blender_peca.py"), "--", str(cfg)]
        try:
            r = subprocess.run(cmd, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"ok": False, "linha": None, "erro": f"passou de {timeout} s. Simplifique a peça (menos seg, menos booleanas)"}
    texto = r.stdout.decode("utf-8", "replace")
    for linha in texto.splitlines():
        if linha.startswith("PECA3D_JSON:"):
            return json.loads(linha[len("PECA3D_JSON:"):])
    cauda = " | ".join((texto + r.stderr.decode("utf-8", "replace")).strip().splitlines()[-3:])
    return {"ok": False, "tipo": "script", "linha": None, "erro": f"o Blender não devolveu relatório (código {r.returncode}): {cauda}"}


def construir_e_anotar(codigo, nome, saida, blender, **kw):
    t0 = time.time()
    res = construir(codigo, nome, saida, blender, **kw)
    try:  # o diário mostra o erro que os agentes mais repetem; falhar ao anotar não pode derrubar a peça
        reg = {"quando": time.strftime("%Y-%m-%dT%H:%M:%S"), "nome": nome, "ok": res["ok"], "tipo": res.get("tipo"),
               "erro": res.get("erro"), "segundos": round(time.time() - t0, 2),
               "script": hashlib.sha1(codigo.encode()).hexdigest()[:10]}
        Path(saida).mkdir(parents=True, exist_ok=True)
        with open(Path(saida) / "diario.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(reg, ensure_ascii=False) + "\n")
    except OSError:
        pass
    return res


def resumo(res, formato="conciso"):
    if not res["ok"]:
        onde = f" (linha {res['linha']})" if res.get("linha") else ""
        return f"ERRO{' de geometria' if res.get('tipo') == 'geometria' else ''}{onde}: {res['erro']}"
    if formato == "detalhado":
        return json.dumps(res, ensure_ascii=False, indent=1)
    linhas = []
    for p in res["pecas"]:
        x, y, z = p["tamanho_m"]
        vol = f", {p['volume_m3']} m3" if p["volume_m3"] is not None else ""
        sel = "estanque" if p["estanque"] else f"{p['arestas_abertas']} arestas abertas"
        linhas.append(f"{p['nome']}: {x} x {y} x {z} m, {p['triangulos']} tri, {sel}{vol}")
    t = res.get("tempo_s", {})
    linhas.append(f"GLB {res['glb']} ({res['glb_bytes'] // 1024} KB)" + (f" | prévia {res['png']}" if res["png"] else "")
                  + f" | {sum(t.values()):.1f} s")
    return "\n".join(linhas)


def confere(res, esperado):
    """Compara um relatório com o esperado de uma tarefa da avaliação. Devolve lista de falhas."""
    if "erro_contem" in esperado:
        ok = not res["ok"] and esperado["erro_contem"] in res["erro"]
        return [] if ok else [f"esperava erro com '{esperado['erro_contem']}', veio: {resumo(res)}"]
    if not res["ok"]:
        return [resumo(res)]
    f, ps, tol = [], res["pecas"], esperado.get("tol", 0.005)
    if "n_pecas" in esperado and len(ps) != esperado["n_pecas"]:
        f.append(f"pecas={len(ps)} (esperado {esperado['n_pecas']})")
    for i, alvo in enumerate(esperado.get("tamanho_m", [])):
        if alvo and any(abs(a - b) > tol for a, b in zip(ps[i]["tamanho_m"], alvo)):
            f.append(f"peça {i + 1}: tamanho {ps[i]['tamanho_m']} (esperado {alvo} ±{tol})")
    if esperado.get("estanque") and not all(p["estanque"] for p in ps):
        f.append("não estanque")
    if "volume_m3" in esperado and abs((ps[0]["volume_m3"] or 0) - esperado["volume_m3"]) > esperado["volume_m3"] * 0.02:
        f.append(f"volume {ps[0]['volume_m3']} (esperado {esperado['volume_m3']} ±2%)")
    return f


def avaliar(blender, so_reserva=False):
    tarefas = json.loads((AQUI / "avaliacao" / "tarefas.json").read_text(encoding="utf-8"))["tarefas"]
    if so_reserva:
        tarefas = [t for t in tarefas if t.get("reserva")]
    ok = 0
    for t in tarefas:
        t0 = time.time()
        res = construir_e_anotar(t["codigo"], t["id"], AQUI / "saida" / "avaliacao", blender, previa=False,
                                 aberta_ok=t.get("aberta_ok", False))
        falhas = confere(res, t["esperado"])
        ok += not falhas
        print(f"{'PASSOU' if not falhas else 'FALHOU'}  {t['id']:<18} {time.time() - t0:4.1f} s  {t['descricao']}")
        for x in falhas:
            print(f"        - {x}")
    print(f"\n{ok}/{len(tarefas)} tarefas passaram")
    if so_reserva:
        return ok == len(tarefas)
    h = []  # o mesmo script tem de dar o mesmo arquivo, byte a byte
    for pasta in ("det1", "det2"):
        r = construir(tarefas[0]["codigo"], "det", AQUI / "saida" / "avaliacao" / pasta, blender, previa=False)
        h.append(hashlib.sha256(Path(r["glb"]).read_bytes()).hexdigest() if r["ok"] else None)
    det = h[0] is not None and h[0] == h[1]
    print(f"{'PASSOU' if det else 'FALHOU'}  determinismo        o mesmo script gera o mesmo GLB, byte a byte")
    print(f"{ok + det}/{len(tarefas) + 1} verificações no total")
    return ok + det == len(tarefas) + 1


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("arquivo", nargs="?", help="arquivo .peca com o script")
    a.add_argument("--expr", help="script na própria linha de comando")
    a.add_argument("--nome", help="nome do GLB (padrão: nome do arquivo)")
    a.add_argument("--saida", default=str(AQUI / "saida"))
    a.add_argument("--sem-previa", action="store_true")
    a.add_argument("--formato", choices=("conciso", "detalhado"), default="conciso")
    a.add_argument("--blender")
    a.add_argument("--aberta-ok", action="store_true", help="exporta mesmo se a malha não for fechada")
    a.add_argument("--avaliar", action="store_true", help="roda as tarefas de avaliacao/tarefas.json")
    a.add_argument("--so-reserva", action="store_true", help="com --avaliar: só as tarefas de reserva (held-out)")
    o = a.parse_args()
    blender = achar_blender(o.blender)
    if o.avaliar:
        sys.exit(0 if avaliar(blender, o.so_reserva) else 1)
    if bool(o.arquivo) == bool(o.expr):
        a.error("informe um arquivo .peca OU --expr")
    codigo = o.expr or Path(o.arquivo).read_text(encoding="utf-8")
    nome = re.sub(r"[^A-Za-z0-9_-]", "-", o.nome or (Path(o.arquivo).stem if o.arquivo else "peca"))
    res = construir_e_anotar(codigo, nome, o.saida, blender, previa=not o.sem_previa, aberta_ok=o.aberta_ok)
    print(resumo(res, o.formato))
    sys.exit(0 if res["ok"] else 3 if res.get("tipo") == "geometria" else 1)


if __name__ == "__main__":
    main()
