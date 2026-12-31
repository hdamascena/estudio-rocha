# uso: transcrever.py <wav|mp3|mp4> <saida.json> ["termos do assunto, nomes próprios"] ; faster-whisper large-v3, tempo por palavra
# sem o 3º argumento usa a linha "termos:" do studio.md (palavras do nicho que o whisper costuma errar)
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

m = WhisperModel("large-v3", device="cpu", compute_type="int8")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tema import do_studio  # noqa: E402
prompt = sys.argv[3] if len(sys.argv) > 3 else do_studio("termos")
raw = subprocess.run(
    ["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
    capture_output=True,
    check=True,
).stdout
audio = np.frombuffer(raw, np.float32)  # decodifica qualquer formato/taxa sem depender de av
segs, info = m.transcribe(audio, language="pt", word_timestamps=True, vad_filter=False, initial_prompt=prompt, condition_on_previous_text=False)
out = []
for s in segs:
    out.append({"start": s.start, "end": s.end, "text": s.text.strip(), "words": [{"w": w.word, "s": w.start, "e": w.end} for w in (s.words or [])]})
    print(f"{s.start:7.1f} {s.text.strip()}", flush=True)
Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
