"""Identidade da marca (marcas/<marca>/tema.json) para as ferramentas em Python: cores, fontes em TTF e logo.

Uso:  python ferramentas/tema.py [marca]     # mostra as cores e a pasta com as fontes TTF (Titulo, Texto, Rotulo) para o libass
      python ferramentas/tema.py --teste
Mesma regra do kit/lousa/build.mjs: o que faltar no tema da marca vem de marcas/_modelo/tema.json; sem marca, usa a da linha "marca: <pasta>" do studio.md.
"""
import json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MODELO = RAIZ / "marcas" / "_modelo"


def _ler(p):
    return json.loads(p.read_text(encoding="utf-8-sig")) if p.exists() else {}


def do_studio(campo):
    """Valor da linha "campo: valor" do studio.md (marca, termos)."""
    p = RAIZ / "studio.md"
    m = re.search(rf"^{campo}:[ \t]*(\S.*)$", p.read_text(encoding="utf-8-sig"), re.M) if p.exists() else None
    return m.group(1).strip() if m else None


def carregar(marca=None):
    pasta = RAIZ / "marcas" / (marca or do_studio("marca") or "_modelo")
    if not pasta.is_dir():
        sys.exit(f"marca sem pasta: {pasta}")
    m, t = _ler(MODELO / "tema.json"), _ler(pasta / "tema.json")
    arq = lambda campo: (pasta if campo(t) else MODELO) / (campo(t) or campo(m))
    return {**m, **t, "pasta": pasta, "cores": {**m["cores"], **t.get("cores", {})}, "logo": arq(lambda x: x.get("logo")),
            "fontes": {k: arq(lambda x, k=k: x.get("fontes", {}).get(k)) for k in m["fontes"]}}


def cor_ass(hexa, alfa=0):
    """#rrggbb -> &HAABBGGRR& (formato do .ass)."""
    return f"&H{alfa:02X}{hexa[5:7]}{hexa[3:5]}{hexa[1:3]}&".upper()


def logo_png(t):
    if t["logo"].suffix.lower() == ".svg":  # o ffmpeg não abre SVG
        print("AVISO: logo em SVG não entra no short; ponha um PNG com fundo transparente em \"logo\" do tema.json", file=sys.stderr)
        return None
    return t["logo"]


def fontes_ttf(t):
    """Converte as fontes do tema em TTF com o nome do papel (Titulo, Texto, Rotulo), que é como o libass as acha."""
    from fontTools.ttLib import TTFont
    destino = RAIZ / "ferramentas" / "fontes" / t["pasta"].name
    destino.mkdir(parents=True, exist_ok=True)
    for papel, origem in t["fontes"].items():
        saida = destino / f"{papel}.ttf"
        if saida.exists() and saida.stat().st_mtime > max(origem.stat().st_mtime, (t["pasta"] / "tema.json").stat().st_mtime if (t["pasta"] / "tema.json").exists() else 0):
            continue
        f = TTFont(origem)
        f.flavor = None
        for n in list(f["name"].names):
            if n.nameID in (1, 4, 6, 16, 17, 21, 22):
                f["name"].removeNames(nameID=n.nameID)
        for i in (1, 4, 6):
            f["name"].setName(papel, i, 3, 1, 0x409)
        f["OS/2"].usWeightClass = 400  # o .ass pede peso normal: sem isto o libass procura outra fonte
        f.save(saida)
    return destino


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--teste"]:
        assert cor_ass("#102030") == "&H00302010&" and cor_ass("#102030", 0x33) == "&H33302010&"
        t = carregar("_modelo")
        assert set(t["fontes"]) == {"Titulo", "Texto", "Rotulo"} and all(p.exists() for p in [t["logo"], *t["fontes"].values()])
        print("teste OK")
    else:
        t = carregar(sys.argv[1] if len(sys.argv) > 1 else None)
        print(json.dumps({"marca": t["pasta"].name, "cores": t["cores"], "logo": str(t["logo"]), "fontes": str(fontes_ttf(t))}, ensure_ascii=False, indent=1))
