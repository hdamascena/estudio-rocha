# uso: gerar_xml_srt.py <pasta-projeto> <caminho-do-bruto-no-projeto-premiere> [--duracao <segundos>]
# lê edicao/cortes_v01.json + transcricao-palavras.json -> <nome>.xml (FCP7, 59.94 fps) e legendas_v01.srt (tempo da sequência)
import argparse, json, sys, os, re, pathlib, subprocess, urllib.parse
from xml.sax.saxutils import escape

ap = argparse.ArgumentParser()
ap.add_argument("projeto")
ap.add_argument("media")
ap.add_argument("--duracao", type=float, default=None, help="duração em segundos se ffprobe não alcançar o bruto")
args = ap.parse_args()
P, MEDIA = args.projeto, args.media
E = P + "/edicao"
NAME = os.path.basename(os.path.abspath(P))
FPS = 60000 / 1001
fr = lambda t: round(t * FPS)
with open(E + "/cortes_v01.json", encoding="utf-8") as f:
    C = json.load(f)
with open(E + "/transcricao-palavras.json", encoding="utf-8") as f:
    W = json.load(f)
FIX = [(r"\bsaco\b", "saque")]


def duracao_media(caminho, fallback=None):
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", caminho],
            capture_output=True, text=True, check=True, timeout=15
        )
        val = float(r.stdout.strip())
        if val > 0:
            return val
    except Exception:
        pass
    if fallback is not None:
        return float(fallback)
    sys.exit(f"não consegui medir a duração de {caminho} com ffprobe; informe --duracao <segundos>")


# --- legendas pela palavra, no tempo da sequência
def ts(t):
    t = max(t,0); h, r = divmod(t,3600); m, s = divmod(r,60); ms = round((s-int(s))*1000)
    if ms == 1000: s, ms = s+1, 0
    return f"{int(h):02}:{int(m):02}:{int(s):02},{ms:03}"
def two(txt):
    if len(txt) <= 38: return txt
    w = txt.split(); i = min(range(1,len(w)), key=lambda i: abs(len(" ".join(w[:i]))-len(" ".join(w[i:]))))
    return " ".join(w[:i])+"\n"+" ".join(w[i:])
WEAK = {"de","que","para","pra","o","a","e","do","da","em","com","um","uma","os","as"}
cues = []
for c in C:
    seqt = c["seq_inicio"]; a, b = c["inicio"], c["fim"]
    chunk = []
    def flush():
        global chunk
        if chunk:
            t = " ".join(x["w"].strip() for x in chunk)
            for p, r in FIX: t = re.sub(p, r, t)
            cues.append([chunk[0]["s"]-a+seqt, min(chunk[-1]["e"],chunk[-1]["s"]+1.2,b)-a+seqt+0.15, t]); chunk = []
    for seg in W:
      ws = [x for x in seg["words"] if a-0.05 <= x["s"] and x["e"] <= b+0.3]
      for k, x in enumerate(ws):
        if chunk and x["s"]-chunk[-1]["e"] > 1.5: flush()  # buraco de palavras: não estica a legenda
        if chunk and x["s"]-chunk[0]["s"] > 4: flush()  # cue máxima ~4 s
        chunk.append(x); txt = " ".join(y["w"].strip() for y in chunk)
        gap = (ws[k+1]["s"]-x["e"]) if k+1 < len(ws) else 9
        end_ok = txt[-1] in ".?!," or gap > 0.5
        if k+1 == len(ws) or len(txt) >= 70 or (len(txt) >= 25 and end_ok and x["w"].strip().lower().strip(",.?!") not in WEAK) or (len(txt) >= 12 and gap > 0.8): flush()
# sem sobreposição e mínimo ~0,6 s
for i, q in enumerate(cues):
    if i+1 < len(cues): q[1] = min(q[1], cues[i+1][0]-0.02)
    if q[1]-q[0] < 0.6 and (i+1 >= len(cues) or q[0]+0.6 < cues[i+1][0]): q[1] = q[0]+0.6
pathlib.Path(E + "/legendas_v01.srt").write_text("\n".join(f"{i}\n{ts(s)} --> {ts(e)}\n{two(t)}\n" for i,(s,e,t) in enumerate(cues,1)), encoding="utf-8")
# --- XML
url = "file://localhost/" + urllib.parse.quote(pathlib.PurePath(MEDIA).as_posix(), safe="/:")
TOTAL = round(duracao_media(MEDIA, args.duracao) * FPS)
RATE = "<rate><timebase>60</timebase><ntsc>TRUE</ntsc></rate>"
def media_file(first):
    if not first: return '<file id="file-1"/>'
    return (f'<file id="file-1"><name>{escape(os.path.basename(MEDIA))}</name><pathurl>{escape(url)}</pathurl>{RATE}<duration>{TOTAL}</duration>'
      f'<media><video><samplecharacteristics>{RATE}<width>1920</width><height>1080</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></video>'
      '<audio><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics><channelcount>2</channelcount></audio></media></file>')
def motion(z):
    x, y, w, h = z; sc = 1920/w*100
    ho, vo = -((x+w/2)-960)*(sc/100)/1920, -((y+h/2)-540)*(sc/100)/1080
    return (f'<filter><effect><name>Basic Motion</name><effectid>basic</effectid><effectcategory>motion</effectcategory><effecttype>motion</effecttype><mediatype>video</mediatype>'
      f'<parameter authoringApp="PremierePro"><parameterid>scale</parameterid><name>Scale</name><valuemin>0</valuemin><valuemax>1000</valuemax><value>{sc:.1f}</value></parameter>'
      f'<parameter authoringApp="PremierePro"><parameterid>center</parameterid><name>Center</name><value><horiz>{ho:.5f}</horiz><vert>{vo:.5f}</vert></value></parameter></effect></filter>')
vid, au = [], [[], []]; marks = []; pos = 0
for i, c in enumerate(C):
    cin, cout = fr(c["inicio"]), fr(c["fim"]); d = cout-cin; s, e = pos, pos+d; nm = escape(f"Trecho {c['id']}")
    links = "".join(f'<link><linkclipref>{r}</linkclipref><mediatype>{m}</mediatype><trackindex>{t}</trackindex><clipindex>{i+1}</clipindex></link>' for r,m,t in [(f"v{i+1}","video",1),(f"a{i+1}-1","audio",1),(f"a{i+1}-2","audio",2)])
    base = lambda cid, extra: f'<clipitem id="{cid}"><name>{nm}</name><enabled>TRUE</enabled><duration>{TOTAL}</duration>{RATE}<start>{s}</start><end>{e}</end><in>{cin}</in><out>{cout}</out>{media_file(i==0 and cid=="v1")}{extra}{links}</clipitem>'
    vid.append(base(f"v{i+1}", motion(c["zoom"])))
    for ch in (1,2): au[ch-1].append(base(f"a{i+1}-{ch}", f'<sourcetrack><mediatype>audio</mediatype><trackindex>{ch}</trackindex></sourcetrack>'))
    marks.append(f'<marker><name>{nm}</name><comment>{escape(c["o_que_acontece"])}</comment><in>{s}</in><out>-1</out></marker>')
    pos = e
xml = (f'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n<xmeml version="4"><sequence id="seq-1"><name>Melhores momentos v01</name><duration>{pos}</duration>{RATE}'
  f'<timecode>{RATE}<string>00:00:00:00</string><frame>0</frame><displayformat>NDF</displayformat></timecode>{"".join(marks)}'
  f'<media><video><format><samplecharacteristics>{RATE}<width>1920</width><height>1080</height><pixelaspectratio>square</pixelaspectratio></samplecharacteristics></format>'
  f'<track>{"".join(vid)}</track></video><audio><numOutputChannels>2</numOutputChannels><format><samplecharacteristics><depth>16</depth><samplerate>48000</samplerate></samplecharacteristics></format>'
  + "".join(f'<track>{"".join(t)}</track>' for t in au) + '</audio></media></sequence></xmeml>')
pathlib.Path(f"{E}/{NAME}.xml").write_text(xml, encoding="utf-8"); print("seq frames", pos, "cues", len(cues))
