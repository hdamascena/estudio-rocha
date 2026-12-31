"""Gera UMA trilha instrumental própria na ElevenLabs (música; gasta crédito: ~15 por segundo, cerca de 700 para 46 s).
Só o usuário roda (o gasto de crédito exige o sim dele). Uso:
  python ferramentas/gerar-trilha.py <saida.mp3> [--bpm 122] [--segundos 46] [--pedido "estilo em inglês"]
Sem --pedido, usa um instrumental leve e neutro. A chave vem do .env (nunca é mostrada)."""
import json, sys, urllib.request, urllib.error
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from elevenlabs_conta import ler_chave

a = sys.argv[1:]
if not a or a[0].startswith("--"):
    sys.exit(__doc__)
saida = Path(a[0])
bpm = int(a[a.index("--bpm") + 1]) if "--bpm" in a else 122
seg = int(a[a.index("--segundos") + 1]) if "--segundos" in a else 46
pedido = a[a.index("--pedido") + 1] if "--pedido" in a else "Light, warm instrumental bed for a narrated video: plucked guitar, soft bass, light percussion. Steady groove, no build-ups, no drops, sparse mids to leave room for a voice"
prompt = f"{pedido}. About {bpm} BPM. Instrumental only. Seamless loop: same energy at start and end."
corpo = json.dumps({"prompt": prompt, "music_length_ms": seg * 1000, "model_id": "music_v1", "force_instrumental": True}).encode()
req = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128", corpo,
                             {**ler_chave(), "Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req, timeout=300) as r:
        dados = r.read()
except urllib.error.HTTPError as e:
    sys.exit(f"ElevenLabs recusou ({e.code}): {e.read().decode('utf8', 'ignore')[:300]}")
saida.parent.mkdir(parents=True, exist_ok=True)
saida.write_bytes(dados)
saida.with_suffix(".prompt.txt").write_text(prompt, encoding="utf8")
print(f"salvo: {saida} ({len(dados)//1024} KB), {bpm} BPM, {seg} s")
