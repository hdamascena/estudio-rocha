"""Deriva um short vertical (1080x1920) de um vídeo principal, sem refazer a animação.

Entradas (todas descritas em um plano.json):
  - plate limpo do vídeo principal (sem legenda, logo, selo nem rótulos): `node build.mjs --limpo` + `hyperframes render --start --end`
  - faixas de áudio separadas do vídeo principal (trabalho/audio/faixas: foley, sfx, ambiência, trilha)
  - voz do short (narracao.py) com legenda e tempos
Saída: short.mp4 (H.264 + AAC, -16 LUFS), short.srt e short.ass (texto editável: gancho, legenda, carimbos).
Cores e fontes: marcas/<marca>/tema.json (campo "marca" do plano, ou a marca do studio.md), por ferramentas/tema.py.

Uso:
  PYTHONUTF8=1 ferramentas/.venv/Scripts/python.exe ferramentas/derivar-short.py projetos/<ep>/trabalho/shorts/plano.json

Formato do plano.json (tempos de "de"/"ate" em segundos do VÍDEO PRINCIPAL; "t"/"fim" dos carimbos em segundos do SHORT):
{
  "plate": "projetos/<ep>/trabalho/animacao/renders/limpo-cena4.mp4", "plate_inicio": 74.5,
  "faixas": "projetos/<ep>/trabalho/audio/faixas",
  "voz": "projetos/<ep>/trabalho/shorts/midia/narracao.mp3", "legenda": ".../midia/legendas.srt",
  "gancho": ["2 ERROS", "QUE TODO MUNDO COMETE"], "logo": "marcas/<marca>/logo.png",
  "musica_de": 74.5, "saida": "projetos/<ep>/trabalho/shorts/derivado/short_01",
  "segmentos": [{"de": 81.1, "ate": 84.0, "vel": 0.88, "foco": 1000, "zoom": [1.0, 1.12]}, ...],
  "carimbos": [{"t": 4.57, "fim": 6.8, "texto": "NÃO: PULAR A ETAPA 2", "tipo": "err"}, ...]
}
- foco = x (px do plate 1920) do centro do recorte quadrado; foco pode ser [x0, x1] para travelling.
- zoom = [z0, z1] push-in lento (1.0 = sem zoom). tipo: err (vermelho), ok (verde), info (cor de destaque).
- Layout: gancho no alto, imagem quadrada 1080x1080 em y=500, legenda dentro da zona segura (y até 1490).
"""
import json, os, re, subprocess, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
BASE = Path(__file__).resolve().parents[1]
FF = "ffmpeg"
sys.path.insert(0, str(Path(__file__).parent))
import tema  # noqa: E402


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)
    if r.returncode:
        sys.exit("falhou: " + " ".join(map(str, cmd))[:200] + "\n" + r.stderr[-1500:])
    return r


def lufs(path, ss=None, t=None):
    cmd = [FF, "-hide_banner", "-nostats"] + (["-ss", str(ss), "-t", str(t)] if ss is not None else []) + ["-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"]
    out = run(cmd).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
    return float(m[-1])


def atempos(v):
    """atempo aceita 0,5 a 100 por filtro: abaixo de 0,5 encadeia dois."""
    return f"atempo={v}" if v >= 0.5 else f"atempo=0.5,atempo={v / 0.5:.4f}"


def ts(sec):
    h, r = divmod(max(sec, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02}:{s:05.2f}"


def ler_srt(p):
    out = []
    for b in Path(p).read_text(encoding="utf-8").strip().split("\n\n"):
        l = b.split("\n"); a, z = l[1].split(" --> ")
        f = lambda x: sum(float(v) * k for v, k in zip(re.split("[:,]", x), (3600, 60, 1, 0.001)))
        out.append((f(a), f(z), "\\N".join(l[2:])))
    return out


def gerar_ass(plano, dur, destino, cores):
    ass = lambda k: tema.cor_ass(cores[k])
    COR = {"err": ass("erro"), "ok": ass("certo"), "info": ass("destaque")}
    FUNDO, CLARO, DESTAQUE, TEXTO = ass("fundo"), ass("claro"), ass("destaque"), ass("texto")
    box = plano.get("legenda_box", tema.cor_ass(cores["fundo"], 0x33))  # cor da caixa da legenda (ASS BGR com alfa); padrão: fundo da marca
    cab = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Gancho,Titulo,96,{DESTAQUE},{DESTAQUE},{FUNDO},{FUNDO},0,0,0,0,100,100,2,0,3,20,0,8,40,40,265,1
Style: Legenda,Texto,54,{CLARO},{CLARO},{box},{box},0,0,0,0,100,100,0,0,3,16,0,2,80,80,450,1
Style: Cartao1,Titulo,110,{DESTAQUE},{DESTAQUE},{FUNDO},{FUNDO},0,0,0,0,100,100,2,0,1,0,0,5,40,40,0,1
Style: Cartao2,Titulo,68,{TEXTO},{TEXTO},{FUNDO},{FUNDO},0,0,0,0,100,100,3,0,1,0,0,5,40,40,0,1
Style: Carimbo,Titulo,66,{TEXTO},{TEXTO},{COR['err']},{COR['err']},0,0,0,0,100,100,1,0,3,18,0,5,40,40,0,1

[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    g = plano["gancho"]
    ev = [f"Dialogue: 0,{ts(0)},{ts(plano.get('gancho_fim', dur))},Gancho,,0,0,0,,{{\\fs96}}{g[0]}\\N{{\\fs74\\c{TEXTO}}}{g[1]}"]
    cart = plano.get("cartao")
    for a, z, txt in ler_srt(plano["legenda"]):
        if cart and cart.get("pergunta") and a >= cart["t"] - 0.01:
            continue  # a pergunta final vira o texto principal do cartão (abaixo)
        ev.append(f"Dialogue: 0,{ts(a)},{ts(z)},Legenda,,0,0,0,,{txt}")
    if cart:
        if cart.get("pergunta"):  # "pergunta": lista de linhas, maior que a legenda e longe das linhas do cartão
            ev.append(f"Dialogue: 2,{ts(cart['t'])},{ts(dur)},Cartao2,,0,0,0,,{{\\an5\\pos(540,{cart.get('pergunta_y', 830)})\\fs{cart.get('pergunta_fs', 78)}\\fad(250,0)}}" + "\\N".join(cart["pergunta"]))
        ev.append(f"Dialogue: 2,{ts(cart['t'])},{ts(dur)},Cartao1,,0,0,0,,{{\\an5\\pos(540,1130)\\fad(200,0)}}{cart['linhas'][0]}")
        ev.append(f"Dialogue: 2,{ts(cart['t'])},{ts(dur)},Cartao2,,0,0,0,,{{\\an5\\pos(540,1250)\\fad(300,0)}}{cart['linhas'][1]}")
        if len(cart["linhas"]) > 2:  # terceira linha opcional (ex.: onde está a versão completa)
            ev.append(f"Dialogue: 2,{ts(cart['t'])},{ts(dur)},Cartao2,,0,0,0,,{{\\an5\\pos(540,1345)\\fs52\\c{DESTAQUE}\\fad(400,0)}}{cart['linhas'][2]}")
    for c in plano.get("carimbos", []):
        cor = COR[c.get("tipo", "info")]
        pos = c.get("pos", [540, 640])
        fs = f"\\fs{c['fs']}" if c.get("fs") else ""
        ini = 125 if len(c["texto"]) > 18 else 170  # texto longo entra menor para não passar da borda
        efeito = f"{{\\an5\\pos({pos[0]},{pos[1]})\\3c{cor}\\4c{cor}\\fad(60,150)\\fscx{ini}\\fscy{ini}\\t(0,150,\\fscx100\\fscy100)\\frz4{fs}{c.get('tags', '')}}}"
        ev.append(f"Dialogue: 1,{ts(c['t'])},{ts(c['fim'])},Carimbo,,0,0,0,,{efeito}{c['texto']}")
    Path(destino).write_text(cab + "\n".join(ev) + "\n", encoding="utf-8-sig")


def main():
    plano_p = Path(sys.argv[1]).resolve()
    P = json.loads(plano_p.read_text(encoding="utf-8"))
    T = tema.carregar(P.get("marca")); hexa = "0x" + T["cores"]["fundo"][1:]
    rel = lambda x: (BASE / x).resolve()
    saida = rel(P["saida"]); saida.parent.mkdir(parents=True, exist_ok=True)
    nome = saida.name
    seg = P["segmentos"]
    plates = P["plate"] if isinstance(P["plate"], list) else [{"arquivo": P["plate"], "inicio": P["plate_inicio"]}]
    p0 = plates[0]["inicio"]
    # "cartao": true = quadro de fechamento na cor de fundo ("dur" em s, sem som do vídeo); "mudo": true = sem foley/sfx do vídeo
    # "congelar": true = quadro parado em "de" por "dur" s (push-in continua), sem som do vídeo
    durs = [s["dur"] if (s.get("cartao") or s.get("congelar")) else (s["ate"] - s["de"]) / s["vel"] for s in seg]
    total = sum(durs)

    # ---- imagem ----
    vf, rot = [], []
    for i, s in enumerate(seg):
        d = durs[i]; frames = max(1, round(d * 30))
        if s.get("cartao"):
            vf.append(f"color=c={hexa}:s=1080x1080:r=30:d={d:.3f},setsar=1[v{i}]"); rot.append(f"[v{i}]"); continue
        foco = s["foco"] if isinstance(s["foco"], list) else [s["foco"], s["foco"]]
        z0, z1 = s.get("zoom", [1.0, 1.0])
        pi = s.get("plate", 0); pin = plates[pi]["inicio"]
        larg = s.get("largura", 1080)  # > 1080: plano aberto, a imagem inteira cabe e sobram faixas da cor de fundo em cima e embaixo
        x = f"clip({foco[0]}+({foco[1]}-({foco[0]}))*t/{d:.3f}-{larg // 2},0,iw-{larg})"
        if s.get("congelar"):
            corte = f"trim=start={s['de'] - pin:.3f}:end={s['de'] - pin + 0.04:.3f},setpts=PTS-STARTPTS,fps=30,tpad=stop_mode=clone:stop_duration={d:.3f},"
        else:
            corte = f"trim=start={s['de'] - pin:.3f}:end={s['ate'] - pin:.3f},setpts=(PTS-STARTPTS)/{s['vel']},fps=30,"
        base = f"[{pi}:v]{corte}crop={larg}:1080:x='{x}':y=0,"
        if larg == 1080:  # push-in por zoompan no quadrado
            fy = s.get("foco_y")  # y (px do plate 1080) do centro do push-in; padrão: meio da imagem
            yz = f"min(max({fy * 2}-ih/zoom/2,0),ih-ih/zoom)" if fy else "ih/2-ih/zoom/2"
            zp = f"zoompan=z='{z0}+({z1}-{z0})*on/{frames}':x='iw/2-iw/zoom/2':y='{yz}':d=1:s=1080x1080:fps=30"
            vf.append(base + f"scale=2160:2160,{zp},setsar=1[v{i}]")
        else:
            vf.append(base + "scale=1080:-2,pad=1080:1080:0:(oh-ih)/2:color=" + hexa + ",setsar=1[v" + str(i) + "]")
        rot.append(f"[v{i}]")
    fg = ";".join(vf) + ";" + "".join(rot) + f"concat=n={len(seg)}:v=1:a=0[fg]"
    fundo = f"color=c={hexa}:s=1080x1920:r=30:d={total:.3f}[bg]"  # faixas de cima e de baixo
    comp = f"{fundo};{fg};[bg][fg]overlay=0:{P.get('img_y', 500)}:shortest=1[c1]"  # img_y: topo da imagem quadrada (padrão 500)
    logo = P.get("logo") or tema.logo_png(T)
    ass = saida.with_suffix(".ass")
    gerar_ass(P, total, ass, T["cores"])
    ins = [x for pl in plates for x in ("-i", str(rel(pl["arquivo"])))]
    ult = "c1"
    if logo:
        li = len(plates)
        ins += ["-i", str(rel(logo))]
        cart = P.get("cartao")
        if cart:  # emblema grande no centro do cartão final
            comp += f";[{li}:v]split=2[l1][l2];[l1]scale=-2:110[lg];[l2]scale=-2:{cart.get('logo_h', 420)}[lb];[c1][lg]overlay=60:262:enable='lt(t,{cart['t']})'[c2];[c2][lb]overlay=(W-w)/2:{cart.get('logo_y', 520)}:enable='gte(t,{cart['t']})'[c3]"; ult = "c3"
        else:
            comp += f";[{li}:v]scale=-2:110[lg];[c1][lg]overlay=60:262[c2]"; ult = "c2"
    comp += f";[{ult}]ass='{ass.name}':fontsdir='{Path(os.path.relpath(tema.fontes_ttf(T), saida.parent)).as_posix()}'[v]"

    video = saida.with_name(nome + "_video.mp4")
    run([FF, "-y", "-v", "error", *ins, "-filter_complex", comp, "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-t", f"{total:.3f}", str(video)], cwd=saida.parent)

    # ---- áudio: voz nova + foley/sfx recortados como a imagem + trilha e ambiência contínuas ----
    fx = rel(P["faixas"])
    # o mix só grava as faixas que o vídeo usa: a que falta entra como silêncio
    faixa = lambda n: ["-i", str(fx / n)] if (fx / n).exists() else ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    voz = rel(P["voz"])
    g_voz = lufs(fx / "A1-voz.wav", seg[0]["de"], 4) - lufs(voz)  # mesma sonoridade que a voz do vídeo tinha no mix
    vivos = [i for i, x in enumerate(seg) if not (x.get("cartao") or x.get("mudo") or x.get("congelar"))]
    aud = [f"[1:a][2:a]amix=inputs=2:normalize=0,asplit={len(vivos)}" + "".join(f"[s{i}]" for i in vivos)]
    for i, x in enumerate(seg):
        if i in vivos:
            aud.append(f"[s{i}]atrim=start={x['de']:.3f}:end={x['ate']:.3f},asetpts=PTS-STARTPTS,{atempos(x['vel'])}[a{i}]")
        else:
            aud.append(f"anullsrc=r=48000:cl=stereo,atrim=duration={durs[i]:.3f},asetpts=PTS-STARTPTS[a{i}]")
    aud.append("".join(f"[a{i}]" for i in range(len(seg))) + f"concat=n={len(seg)}:v=0:a=1[fxc]")
    # "trilha_arquivo": trilha já preparada (preparar-trilha.py) no lugar da faixa A6 do mix; começa em 0 e a ambiência do vídeo fica muda
    trilha_in = rel(P["trilha_arquivo"]) if P.get("trilha_arquivo") else fx / "A6-trilha.wav"
    mus = 0 if P.get("trilha_arquivo") else P.get("musica_de", p0)
    # trilha sobe nos respiros e abaixa sob a voz (ducking); ambiência abaixa a partir de "ambiencia_baixa" (cena em outro lugar)
    amb_v = f",volume=0.25:enable='gte(t,{P['ambiencia_baixa']})'" if P.get("ambiencia_baixa") else ""
    if P.get("trilha_arquivo"):
        amb_v = ",volume=0"
    aud.append(f"[3:a]atrim=start={mus:.3f}:duration={total:.3f},asetpts=PTS-STARTPTS,volume={P.get('trilha_db', 5)}dB[trl]")
    aud.append(f"[4:a]atrim=start={mus:.3f}:duration={total:.3f},asetpts=PTS-STARTPTS{amb_v}[amb]")
    aud.append(f"[trl][amb]amix=inputs=2:normalize=0,afade=t=in:d=0.3,afade=t=out:st={total - 0.8:.3f}:d=0.8[bed]")
    aud.append(f"[0:a]volume={g_voz:.2f}dB,apad=whole_dur={total:.3f},asplit=2[vz][vz2]")
    aud.append("[bed][vz2]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=700[bedd]")
    aud.append(f"[vz][fxc][bedd]amix=inputs=3:normalize=0[a]")
    audio = saida.with_name(nome + "_audio.m4a"); audio_cru = saida.with_name(nome + "_audio_cru.wav")
    run([FF, "-y", "-v", "error", "-i", str(voz), *faixa("A3-foley.wav"), *faixa("A4-sfx.wav"), "-i", str(trilha_in), *faixa("A5-ambiencia.wav"),
         "-filter_complex", ";".join(aud), "-map", "[a]", "-c:a", "pcm_s16le", "-t", f"{total:.3f}", str(audio_cru)])
    # loudnorm em dois passos: -16 LUFS integrado e pico máximo de -2 dBTP, medido depois do limitador
    ln = "loudnorm=I=-16:TP=-2:LRA=11"
    med = run([FF, "-hide_banner", "-nostats", "-i", str(audio_cru), "-af", ln + ":print_format=json", "-f", "null", "-"]).stderr
    m = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
    af = f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    run([FF, "-y", "-v", "error", "-i", str(audio_cru), "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "160k", str(audio)])
    audio_cru.unlink()

    final = saida.with_suffix(".mp4")
    run([FF, "-y", "-v", "error", "-i", str(video), "-i", str(audio), "-c", "copy", "-shortest", str(final)])
    Path(saida.with_suffix(".srt")).write_text(Path(rel(P["legenda"])).read_text(encoding="utf-8"), encoding="utf-8")
    video.unlink(); audio.unlink()
    print(json.dumps({"saida": str(final), "duracao": round(total, 2), "ganho_voz_db": round(g_voz, 2), "ass": str(ass)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
