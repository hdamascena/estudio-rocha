"""Prepara o studio nesta pasta e abre o Claude Code na entrevista de configuração.

  python instalar.py              # confere a máquina, instala os pacotes do Python nesta pasta e abre a entrevista
  python instalar.py --conferir   # só mostra o que há e o que falta; não instala nada

Tudo que é instalado aqui fica em ferramentas/.venv. Node.js, FFmpeg e Claude Code são programas do sistema: este script só diz como instalar.
"""
import hashlib
import shutil
import subprocess
import sys
import venv
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
VENV = RAIZ / "ferramentas" / ".venv"
PY = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
ACEITE = RAIZ / "licenca-aceita.txt"
PEDIDO = "Use a skill configurar-studio e comece a entrevista."
PROGRAMAS = [  # comando, para que serve, winget, brew, obrigatório
    ("ffmpeg", "corta, junta e exporta o vídeo", "Gyan.FFmpeg", "ffmpeg", True),
    ("node", "anima e renderiza as cenas", "OpenJS.NodeJS.LTS", "node", True),
    ("claude", "conversa e comanda o studio", "Anthropic.ClaudeCode", "--cask claude-code", True),
    ("jq", "só para a skill shorts (cortes de vídeo longo)", "jqlang.jq", "jq", False),
]
MODULOS = ["edge_tts", "yt_dlp", "faster_whisper", "numpy", "cv2", "PIL", "fontTools"]


def conferir():
    """Devolve a lista do que falta e é obrigatório."""
    faltam = []
    for cmd, uso, winget, brew, obrigatorio in PROGRAMAS:
        if shutil.which(cmd):
            print(f"  ok     {cmd}")
            continue
        como = f"winget install {winget}" if sys.platform == "win32" else f"brew install {brew}"
        print(f"  {'FALTA' if obrigatorio else 'opcional'}  {cmd}: {uso}. Instale com: {como}")
        if obrigatorio:
            faltam.append(cmd)
    return faltam


def aceitar_licenca():
    """Só segue com o aceite; mudou o texto da LICENCA.md, pergunta de novo."""
    codigo = hashlib.sha256((RAIZ / "LICENCA.md").read_text(encoding="utf-8").encode()).hexdigest()
    if ACEITE.exists() and codigo in ACEITE.read_text(encoding="utf-8"):
        return
    print("Licença do Estúdio Rocha (texto completo em LICENCA.md):")
    print("  - pode usar à vontade para fazer os seus vídeos, inclusive para vender os vídeos;")
    print("  - não pode vender nem distribuir o Estúdio, inteiro ou em parte; para indicar, mande o link do repositório.")
    try:
        nome = input("Seu nome completo: ").strip()
        resposta = input("Para aceitar a licença, digite ACEITO: ").strip()
    except EOFError:
        nome = resposta = ""
    if not nome or resposta.upper() != "ACEITO":
        sys.exit("Sem o aceite da licença o Estúdio não é instalado.")
    ACEITE.write_text(f"{nome} aceitou a LICENCA.md em {datetime.now():%d/%m/%Y %H:%M}\ncódigo do texto aceito: {codigo}\n", encoding="utf-8")


def pacotes_ok():
    return PY.exists() and subprocess.run([PY, "-c", "import " + ", ".join(MODULOS)], capture_output=True).returncode == 0


def main():
    if sys.version_info < (3, 10):
        sys.exit("Precisa de Python 3.10 ou mais novo.")
    print("Programas:")
    faltam = conferir()
    if "--conferir" in sys.argv:
        print(f"Pacotes do Python: {'ok' if pacotes_ok() else 'FALTAM (rode python instalar.py)'}")
        sys.exit(1 if faltam or not pacotes_ok() else 0)
    aceitar_licenca()
    if not pacotes_ok():
        print("\nInstalando os pacotes do Python em ferramentas/.venv (alguns minutos na primeira vez)...")
        if not PY.exists():
            venv.create(VENV, with_pip=True)
        subprocess.run([PY, "-m", "pip", "install", "--disable-pip-version-check", "-r", RAIZ / "requisitos.txt"], check=True)
        if not pacotes_ok():
            sys.exit("Os pacotes foram instalados, mas algum não abre. Rode: " + str(PY) + " -c \"import " + ", ".join(MODULOS) + "\"")
    print("Pacotes do Python: ok")
    if "claude" in faltam:
        sys.exit(f"\nInstale o Claude Code, abra-o nesta pasta ({RAIZ}) e escreva:\n  {PEDIDO}")
    if faltam:
        print("\nFalta " + " e ".join(faltam) + ": dá para fazer a entrevista agora e instalar depois, antes do primeiro vídeo.")
    print("\nAbrindo o Claude Code na entrevista...")
    subprocess.run([shutil.which("claude"), PEDIDO], cwd=RAIZ)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
