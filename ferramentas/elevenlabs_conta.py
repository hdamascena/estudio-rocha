"""Conta da ElevenLabs: conferir o plano, listar vozes e clonar uma voz (só a própria ou com autorização por escrito do dono). A narração em si é feita
por ferramentas/narracao.py com "motor": "elevenlabs".

A chave vem da variável ELEVENLABS_API_KEY ou do .env na base (posto por `npx @elevenlabs/cli onboard init`,
fora do git). Nunca imprima nem copie a chave.

Uso:
  python ferramentas/elevenlabs_conta.py conferir                     # plano, créditos e se a conta clona voz
  python ferramentas/elevenlabs_conta.py vozes                        # vozes da conta, com o voice_id
  python ferramentas/elevenlabs_conta.py vozes-publicas [busca]       # vozes pt-BR da biblioteca pública (ouvir é grátis; gerar gasta crédito)
  python ferramentas/elevenlabs_conta.py clonar "<nome>" <áudio...> [--narracao projetos/<ep>/trabalho/midia/narracao.json]
      cria a voz clonada (Instant Voice Clone) com as gravações e, com --narracao, liga o episódio a ela
  python ferramentas/elevenlabs_conta.py usar <voice_id> projetos/<ep>/trabalho/midia/narracao.json
      liga um episódio a uma voz que já existe
"""
import json, mimetypes, os, sys, urllib.error, urllib.parse, urllib.request, uuid
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
API = "https://api.elevenlabs.io/v1"
VOZ_PADRAO_ARQ = Path(__file__).resolve().parent / "voz-padrao.json"
ENV = Path(__file__).resolve().parents[1] / ".env"


def _voz_padrao() -> dict:
    return json.loads(VOZ_PADRAO_ARQ.read_text(encoding="utf-8"))


def ler_chave() -> dict:
    k = os.environ.get("ELEVENLABS_API_KEY")
    if not k and ENV.exists():
        for linha in ENV.read_text(encoding="utf8").splitlines():
            nome, _, valor = linha.partition("=")
            if nome.strip() == "ELEVENLABS_API_KEY":
                k = valor.strip().strip('"').strip("'")
    if not k:
        sys.exit("falta a chave da ElevenLabs: rode `npx -y @elevenlabs/cli@latest onboard init` na base.")
    return {"xi-api-key": k}


def _multipart(campos: dict, arquivos: list[tuple[str, Path]]) -> tuple[bytes, str]:
    b = f"----el{uuid.uuid4().hex}"
    partes = []
    for k, v in campos.items():
        partes.append(f"--{b}\r\nContent-Disposition: form-data; name=\"{k}\"\r\n\r\n{v}\r\n".encode("utf-8"))
    for campo, arq in arquivos:
        ctype = mimetypes.guess_type(arq.name)[0] or "application/octet-stream"
        partes.append(
            f"--{b}\r\nContent-Disposition: form-data; name=\"{campo}\"; filename=\"{arq.name}\"\r\n"
            f"Content-Type: {ctype}\r\n\r\n".encode("utf-8") + arq.read_bytes() + b"\r\n"
        )
    partes.append(f"--{b}--\r\n".encode("utf-8"))
    return b"".join(partes), f"multipart/form-data; boundary={b}"


def pedir(metodo: str, caminho: str, params: dict | None = None, data: dict | None = None,
          files: list[tuple[str, Path]] | None = None) -> dict:
    url = API + caminho
    if params:
        q = {k: v for k, v in params.items() if v is not None}
        if q:
            url += "?" + urllib.parse.urlencode(q)
    headers = ler_chave()
    corpo = None
    if files:
        corpo, headers["Content-Type"] = _multipart(data or {}, files)
    elif data is not None:
        corpo = urllib.parse.urlencode(data).encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=corpo, headers=headers, method=metodo)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs recusou ({e.code}): {e.read().decode('utf-8', 'replace')[:300]}")


def usar(voice_id: str, narracao: str) -> None:
    p = Path(narracao)
    pad = _voz_padrao()
    cfg = json.loads(p.read_text(encoding="utf8"))
    cfg.update({
        "motor": "elevenlabs",
        "voice_id": voice_id,
        "modelo": cfg.get("modelo", pad["modelo"]),
        "ajustes": cfg.get("ajustes", pad["ajustes"]),
        "continuidade": cfg.get("continuidade", pad.get("continuidade", True)),
    })
    p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
    print(f"{p} agora usa a voz {voice_id}")


def main() -> None:
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "conferir":
        s = pedir("GET", "/user/subscription")
        print(f"plano: {s.get('tier')} | créditos usados: {s.get('character_count')} de {s.get('character_limit')}"
              f" | clona voz: {'sim' if s.get('can_use_instant_voice_cloning') else 'NÃO'}"
              f" | renova em: {s.get('next_character_count_reset_unix')}")
    elif a[0] == "vozes":
        for v in pedir("GET", "/voices").get("voices", []):
            print(f"{v['voice_id']}  {v['category']:<10} {v['name']}")
    elif a[0] == "vozes-publicas":
        # Biblioteca de vozes da ElevenLabs: listar e ouvir a prévia é grátis; gerar fala com elas gasta crédito como qualquer voz.
        busca = " ".join(a[1:])
        for v in pedir("GET", "/shared-voices", params={"language": "pt", "page_size": 100, "search": busca or None}).get("voices", []):
            if v.get("locale") == "pt-BR":
                print(f"{v['voice_id']}  {v.get('gender', '-'):<7} {v.get('age', '-'):<12} {v.get('use_case', '-'):<22} {v['name']}  {v.get('preview_url', '')}")
    elif a[0] == "clonar" and len(a) >= 3:
        narr = None
        if "--narracao" in a:
            i = a.index("--narracao"); narr = a[i + 1]; a = a[:i] + a[i + 2:]
        nome, arquivos = a[1], [Path(f) for f in a[2:]]
        faltam = [str(f) for f in arquivos if not f.exists()]
        if faltam:
            sys.exit(f"gravação não encontrada: {faltam}")
        v = pedir("POST", "/voices/add", data={"name": nome, "remove_background_noise": "true",
                                               "description": "Voz clonada com autorização do dono da voz"},
                  files=[("files", f) for f in arquivos])
        print(f"voz criada: {nome} | voice_id {v['voice_id']}")
        if narr:
            usar(v["voice_id"], narr)
    elif a[0] == "usar" and len(a) == 3:
        usar(a[1], a[2])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
