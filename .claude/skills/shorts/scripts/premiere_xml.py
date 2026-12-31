"""Saída para o Premiere (equipe): no lugar do render com legenda queimada, gera por short
uma sequência 1080x1920 em XML (FCP7, abre em Arquivo > Importar) e a legenda .srt.

O vídeo original entra sem recodificar; escala e posição ficam no efeito Movimento,
e a legenda é importada à parte (Arquivo > Importar o .srt e arrastar para a sequência).
Tudo continua editável no Premiere.

Uso:
    python premiere_xml.py --segments snapped_segments.json --captions transcript_cleaned.json \
        --reframe reframe.json --input-video VIDEO --output-dir PASTA
"""
import argparse
import json
import os
import pathlib
import subprocess
from urllib.parse import quote
from xml.sax.saxutils import escape

SEQ_W, SEQ_H = 1080, 1920


def probe(path: str) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_streams", "-show_format", path],
        capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    v = next(s for s in data["streams"] if s["codec_type"] == "video")
    num, den = (int(x) for x in v["r_frame_rate"].split("/"))
    return {"w": int(v["width"]), "h": int(v["height"]), "fps": num / den,
            "dur": float(data["format"]["duration"]),
            "audio": any(s["codec_type"] == "audio" for s in data["streams"])}


def rate_xml(fps: float) -> str:
    timebase = round(fps)
    ntsc = "TRUE" if abs(fps - timebase) > 0.01 else "FALSE"
    return f"<rate><timebase>{timebase}</timebase><ntsc>{ntsc}</ntsc></rate>"


def srt_time(t: float) -> str:
    ms = max(0, round(t * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def two_lines(txt: str) -> str:
    words = txt.split()
    if len(txt) <= 32 or len(words) < 2:
        return txt
    i = min(range(1, len(words)),
            key=lambda k: abs(len(" ".join(words[:k])) - len(" ".join(words[k:]))))
    return " ".join(words[:i]) + "\n" + " ".join(words[i:])


def cues_for(words: list, start: float, end: float) -> list:
    """Agrupa palavras (startMs/endMs) em legendas de até ~3 s e 60 caracteres, no tempo da sequência."""
    inside = [w for w in words if start - 0.05 <= w["startMs"] / 1000 and w["endMs"] / 1000 <= end + 0.3]
    cues, chunk = [], []

    def flush():
        if chunk:
            text = " ".join(w["text"].strip() for w in chunk).strip()
            if text:
                cues.append([chunk[0]["startMs"] / 1000 - start,
                             min(chunk[-1]["endMs"] / 1000, end) - start, text])
            chunk.clear()

    for w in inside:
        gap = (w["startMs"] - chunk[-1]["endMs"]) / 1000 if chunk else 0
        size = len(" ".join(x["text"].strip() for x in chunk))
        # pausa longa fecha a legenda; pausa média só se ela já tem texto (evita legenda de 1 palavra)
        if chunk and (gap > 1.5 or (gap > 0.8 and size >= 12) or w["startMs"] - chunk[0]["startMs"] > 3500):
            flush()
        chunk.append(w)
        text = " ".join(x["text"].strip() for x in chunk)
        if len(text) >= 60 or (len(text) >= 20 and text[-1] in ".?!,"):
            flush()
    flush()
    for i, c in enumerate(cues):  # sem sobreposição, mínimo 0,6 s
        if i + 1 < len(cues):
            c[1] = min(max(c[1], c[0] + 0.6), cues[i + 1][0] - 0.02)
    return cues


def motion(src_w: int, src_h: int, crop: dict | None) -> str:
    # escala para a altura do original encher 1920; centro horizontal no meio do recorte
    scale = SEQ_H / src_h * 100
    cx = crop["x"] + crop["w"] / 2 if crop else src_w / 2
    horiz = -(cx - src_w / 2) * (scale / 100) / SEQ_W
    return ('<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory>'
            '<effecttype>motion</effecttype><mediatype>video</mediatype>'
            f'<parameter authoringApp="PremierePro"><parameterid>scale</parameterid><name>Scale</name><valuemin>0</valuemin>'
            f'<valuemax>1000</valuemax><value>{scale:.1f}</value></parameter>'
            f'<parameter authoringApp="PremierePro"><parameterid>center</parameterid><name>Center</name>'
            f'<value><horiz>{horiz:.5f}</horiz><vert>0</vert></value></parameter></effect></filter>')


def sequence_xml(name: str, video: str, info: dict, start: float, end: float, crop: dict | None) -> str:
    fps, rate = info["fps"], rate_xml(info["fps"])
    total = round(info["dur"] * fps)
    cin, cout = round(start * fps), round(end * fps)
    dur = cout - cin
    url = "file://localhost/" + quote(pathlib.PurePath(os.path.abspath(video)).as_posix(), safe="/:")
    file_full = (f'<file id="file-1"><name>{escape(os.path.basename(video))}</name><pathurl>{url}</pathurl>{rate}'
                 f'<duration>{total}</duration><media><video><samplecharacteristics>{rate}<width>{info["w"]}</width>'
                 f'<height>{info["h"]}</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></video>'
                 '<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics>'
                 '<channelcount>2</channelcount></audio></media></file>')
    tracks = [("v1", "video", 1)] + ([("a1", "audio", 1), ("a2", "audio", 2)] if info["audio"] else [])
    links = "".join(f'<link><linkclipref>{r}</linkclipref><mediatype>{m}</mediatype><trackindex>{t}</trackindex>'
                    '<clipindex>1</clipindex></link>' for r, m, t in tracks)

    def clip(cid: str, inner: str) -> str:
        return (f'<clipitem id="{cid}"><name>{escape(name)}</name><enabled>TRUE</enabled><duration>{total}</duration>'
                f'{rate}<start>0</start><end>{dur}</end><in>{cin}</in><out>{cout}</out>{inner}{links}</clipitem>')

    video_track = clip("v1", file_full + motion(info["w"], info["h"], crop))
    audio_tracks = "".join(
        f'<track>{clip(f"a{ch}", f"<file id=\"file-1\"/><sourcetrack><mediatype>audio</mediatype><trackindex>{ch}</trackindex></sourcetrack>")}</track>'
        for ch in (1, 2)) if info["audio"] else ""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4">'
            f'<sequence id="seq-1"><name>{escape(name)}</name><duration>{dur}</duration>{rate}'
            f'<timecode>{rate}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>'
            f'<media><video><format><samplecharacteristics>{rate}<width>{SEQ_W}</width><height>{SEQ_H}</height>'
            '<pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>'
            f'<track>{video_track}</track></video><audio><numOutputChannels>2</numOutputChannels><format>'
            '<samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format>'
            f'{audio_tracks}</audio></media></sequence></xmeml>')


def main() -> None:
    ap = argparse.ArgumentParser(description="Gera XML do Premiere + SRT por short")
    ap.add_argument("--segments", required=True)
    ap.add_argument("--captions", required=True, help="transcript_cleaned.json (ou transcript.json)")
    ap.add_argument("--reframe", help="reframe.json (opcional; sem ele, centro do quadro)")
    ap.add_argument("--input-video", required=True)
    ap.add_argument("--output-dir", required=True)
    a = ap.parse_args()

    segs = json.load(open(a.segments, encoding="utf-8"))["segments"]
    words = json.load(open(a.captions, encoding="utf-8"))["captions"]
    clips = json.load(open(a.reframe, encoding="utf-8"))["clips"] if a.reframe else {}
    info = probe(a.input_video)
    os.makedirs(a.output_dir, exist_ok=True)
    feitos = []
    for n, s in enumerate(segs, 1):
        sid = int(s.get("id", n))
        base = f"short_{sid:02}"
        crop = (clips.get(f"clip_{sid:02}.mp4") or {}).get("crop")
        name = f"{base} - {s.get('hook_line1', '').strip()}".strip(" -")
        with open(os.path.join(a.output_dir, base + ".xml"), "w", encoding="utf-8") as f:
            f.write(sequence_xml(name, a.input_video, info, s["start"], s["end"], crop))
        cues = cues_for(words, s["start"], s["end"])
        with open(os.path.join(a.output_dir, base + ".srt"), "w", encoding="utf-8") as f:
            f.write("\n".join(f"{i}\n{srt_time(b)} --> {srt_time(e)}\n{two_lines(t)}\n"
                              for i, (b, e, t) in enumerate(cues, 1)))
        feitos.append({"id": sid, "xml": base + ".xml", "srt": base + ".srt", "cues": len(cues),
                       "dur": round(s["end"] - s["start"], 2)})
    print(json.dumps({"action": "premiere_xml", "output_dir": a.output_dir, "shorts": feitos}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
