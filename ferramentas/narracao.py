"""Gera a narração de um episódio a partir de midia/narracao.json.

Uso:  python ferramentas/narracao.py projetos/<ep>/trabalho/midia/narracao.json
Saída (na mesma pasta): cenaN.mp3, narracao.mp3, legendas.srt (tempo do vídeo), tempos.json
(cenas + instante exato de cada palavra, lido por kit/lousa/build.mjs).

narracao.json:
{
  "voz": "pt-BR-FranciscaNeural", "rate": "+8%", "pitch": "+2Hz",
  "abertura": 2.5, "lead_voz": 0.3, "fechamento": 4.0, "respiro_min": 1.5, "max_linha": 34,
  "cenas": [
    {"duracao": 16, "trechos": ["Texto literal do roteiro.", "Segunda frase da mesma cena."]},
    {"duracao": 18, "lead": 3.3, "trechos": ["..."]}
  ]
}
- duracao: duração da cena no roteiro (s). Se a voz não couber (lead + voz + respiro_min), a cena cresce e o script avisa.
- lead: atraso da voz após o início da cena (padrão lead_voz). Cada cena vira UMA tomada contínua (trechos são juntados); pausa_antes é ignorada. Deixas da animação seguem o tempo das palavras em tempos.json.
- tomadas: [{"cenas": [1, 3], "texto": "cena 1.| cena 2.| cena 3."}, ...] gera o trecho todo numa tomada só, com pontuação de fala ("|" separa as cenas e não
  vai à voz), e corta na pausa natural; "usar": [3, 3] aproveita só essas cenas (refazer uma sem perder o contexto). A tomada de baixo vence a de cima.
  Na cena: "silencios": {"cobrir?": 1.1} completa a pausa depois daquela palavra (com a pontuação do roteiro) até 1,1 s; "respiro": s de imagem depois da voz (palpite).
  "prev": fala anterior, para a entonação seguir o fluxo. Motivo: cena a cena, com frases curtas, o ritmo quebra. A imagem se ajusta à fala; "lead" e "duracao" só onde a imagem pede espera.
- Voz clonada na ElevenLabs: acrescente "motor": "elevenlabs", "voice_id": "<id da voz>", e opcionais "modelo"
  (padrão eleven_v4, que só aceita stability e similarity_boost em "ajustes"), "idioma" (padrão "pt").
  "pronuncia": {"palavra": "grafia que a voz diz certo"} (global; só o que vai à voz, a legenda segue o roteiro),
  "emocao": "<nome de ferramentas/emocoes.json>" (global ou por cena) aplica os ajustes de voz e o ritmo (fator_voz) da emoção; "fator_voz" na cena sobrepõe.
  A chave vem de ELEVENLABS_API_KEY ou do .env da base (posto pelo onboard do CLI). Cada trecho gasta créditos.
Trechos já gerados ficam em midia/.voz-cache e não são pedidos de novo (rodadas de revisão saem rápidas).
"""
import asyncio, hashlib, json, math, re, shutil, subprocess, sys, tempfile, wave
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")

import edge_tts

SR = 48000
norm = lambda s: re.sub(r"[^\w]", "", s.lower())


def palavras_da_elevenlabs(al):
    """Junta o alinhamento por caractere da ElevenLabs em [(palavra, inicio_s, dur_s)]."""
    marks, cur, ini, fim = [], "", None, None
    for ch, a, b in zip(al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                marks.append((cur, ini, fim - ini))
            cur, ini = "", None
            continue
        cur += ch
        ini = a if ini is None else ini
        fim = b
    if cur:
        marks.append((cur, ini, fim - ini))
    return marks


# Voz padrão do studio (voz-padrao.json): vale para todo narracao.json que não traga os próprios campos.
VOZ_PADRAO = {k: v for k, v in json.loads((Path(__file__).parent / "voz-padrao.json").read_text(encoding="utf-8")).items() if k != "observacao"}  # fonte única, também lida pelo checar-roteiro.py


def elevenlabs(texto, cfg):
    """Gera o trecho na ElevenLabs (voz clonada). Chave em ELEVENLABS_API_KEY; nunca no repositório."""
    import base64, urllib.error, urllib.request
    sys.path.insert(0, str(Path(__file__).parent))
    from elevenlabs_conta import ler_chave
    chave = ler_chave()["xi-api-key"]
    if not cfg.get("voice_id"):
        sys.exit('narracao.json com "motor": "elevenlabs" precisa de "voice_id" (o id da voz clonada)')
    modelo = cfg.get("modelo", "eleven_v4")
    corpo = {"text": texto, "model_id": modelo, "voice_settings": cfg.get("ajustes", {})}
    ctx = cfg.get("contexto") or {}  # continuidade: o fim da cena anterior e o começo da próxima, para a entonação seguir o fluxo
    if ctx.get("prev"):
        corpo["previous_text"] = ctx["prev"]
    if ctx.get("next"):
        corpo["next_text"] = ctx["next"]
    if modelo != "eleven_multilingual_v2":  # o v2 não aceita language_code
        corpo["language_code"] = cfg.get("idioma", "pt")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{cfg['voice_id']}/with-timestamps?output_format=mp3_44100_128"
    req = urllib.request.Request(url, data=json.dumps(corpo).encode(), method="POST",
                                 headers={"xi-api-key": chave, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=900) as r:
            resp = json.loads(r.read())
    except urllib.error.HTTPError as e:
        sys.exit(f"ElevenLabs recusou ({e.code}): {e.read().decode(errors='replace')[:300]}")
    al = resp.get("alignment") or resp.get("normalized_alignment")
    if not resp.get("audio_base64") or not al:
        sys.exit(f"ElevenLabs não devolveu áudio com tempos para: {texto!r}")
    return base64.b64decode(resp["audio_base64"]), palavras_da_elevenlabs(al)


def aparar_vazamento(pcm, limiar_db=-38.0, pausa_min=0.12, resto_max=0.20, folga=0.08):
    """Corta o começo da cena seguinte que vaza no fim da tomada (efeito do next_text da continuidade; medido:
    "as pausas estão no momento errado, tá pegando o início da outra palavra"). Se a tomada termina com pausa >= pausa_min
    seguida de som de no máximo resto_max s, corta folga s depois do início da pausa, com fade de 20 ms."""
    jan = SR // 100  # 10 ms
    n = len(pcm) // 2
    amostras = memoryview(pcm).cast("h")
    lim = 32768 * 10 ** (limiar_db / 20)
    alto = [math.sqrt(sum(x * x for x in amostras[i:i + jan]) / max(1, len(amostras[i:i + jan]))) > lim for i in range(0, n, jan)]
    fim_som = len(alto)
    while fim_som and not alto[fim_som - 1]:
        fim_som -= 1  # silêncio final já existente não conta
    ini_resto = fim_som
    while ini_resto and alto[ini_resto - 1]:
        ini_resto -= 1  # começo do último trecho com som
    ini_pausa = ini_resto
    while ini_pausa and not alto[ini_pausa - 1]:
        ini_pausa -= 1
    if not ini_pausa or (ini_resto - ini_pausa) / 100 < pausa_min or (fim_som - ini_resto) / 100 > resto_max:
        return pcm
    corte = min(n, (ini_pausa + round(folga * 100)) * jan)
    fade = min(corte, SR // 50)
    out = bytearray(pcm[:corte * 2])
    v = memoryview(out).cast("h")
    for k in range(fade):
        i = corte - fade + k
        v[i] = int(v[i] * (1 - k / fade))
    return bytes(out)


def esticar(pcm, marks, fator):
    """Muda o ritmo da voz sem mudar o tom (atempo): fator < 1 desacelera. Os tempos das palavras acompanham."""
    for f in ([fator] if fator >= 0.5 else [0.5, fator / 0.5]):
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={f}", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-"],
                             input=pcm, capture_output=True, check=True).stdout
    return pcm, [(w, t / fator, d / fator) for w, t, d in marks]


def falar(texto, pron):
    """Texto enviado à voz: troca palavras pela grafia que ela pronuncia certo ("pronuncia": {"registrou": "rejistrou"} no narracao.json).
    Legenda e tempos seguem o texto do roteiro; o alinhamento tolera a diferença (palavras sem marca são interpoladas)."""
    for a, b in (pron or {}).items():
        texto = re.sub(rf"\b{re.escape(a)}\b", b, texto)
    return texto


def tts(texto, cfg, cache):
    """Devolve (pcm mono 16 bit 48 kHz, [(palavra_falada, inicio_s, dur_s)]) do trecho, com cache em disco."""
    if cfg.get("motor") == "elevenlabs":
        ident = ["elevenlabs", texto, cfg.get("voice_id"), cfg.get("modelo", "eleven_v4"), cfg.get("ajustes", {}), cfg.get("idioma", "pt")] + ([cfg["contexto"]] if cfg.get("contexto") else [])
    else:
        ident = [texto, cfg["voz"], cfg["rate"], cfg["pitch"]]
    key = hashlib.sha1(json.dumps(ident, sort_keys=True).encode()).hexdigest()[:16]
    mp3, js = cache / f"{key}.mp3", cache / f"{key}.json"
    if not (mp3.exists() and js.exists()) and cfg.get("motor") == "elevenlabs":
        print(f"voz NOVA, gasta crédito: {len(texto)} caracteres: {texto[:50]!r}")
        audio, marks = elevenlabs(texto, cfg)
        mp3.write_bytes(audio)
        js.write_text(json.dumps(marks, ensure_ascii=False), encoding="utf8")
    if not (mp3.exists() and js.exists()):
        async def run():
            audio, marks = bytearray(), []
            com = edge_tts.Communicate(texto, cfg["voz"], rate=cfg["rate"], pitch=cfg["pitch"], boundary="WordBoundary")
            async for ch in com.stream():
                if ch["type"] == "audio":
                    audio += ch["data"]
                elif ch["type"] == "WordBoundary":
                    marks.append((ch["text"], ch["offset"] / 1e7, ch["duration"] / 1e7))
            return bytes(audio), marks
        audio, marks = asyncio.run(run())
        if not audio:
            sys.exit(f"edge-tts não devolveu áudio para: {texto!r}")
        mp3.write_bytes(audio)
        js.write_text(json.dumps(marks, ensure_ascii=False), encoding="utf8")
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp3), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return pcm, json.loads(js.read_text(encoding="utf8"))


def alinhar(texto, marks):
    """Casa as marcas do edge-tts com as palavras do texto (mantém pontuação); palavras sem marca são interpoladas."""
    toks = texto.split()
    t = [None] * len(toks); d = [None] * len(toks)
    j = 0
    for i, tok in enumerate(toks):
        nt = norm(tok)
        for k in range(j, min(j + 4, len(marks))):
            nm = norm(marks[k][0])
            if nt and nm and (nt.startswith(nm) or nm.startswith(nt)):
                t[i], d[i] = marks[k][1], marks[k][2]
                j = k + 1
                break
    conhecidos = [i for i in range(len(toks)) if t[i] is not None]
    if not conhecidos:
        sys.exit(f"nenhuma palavra alinhada em: {texto!r}")
    for i in range(len(toks)):
        if t[i] is None:
            a = max([k for k in conhecidos if k < i], default=None)
            b = min([k for k in conhecidos if k > i], default=None)
            if a is None: t[i] = t[b]
            elif b is None: t[i] = t[a] + d[a]
            else: t[i] = t[a] + (t[b] - t[a]) * (i - a) / (b - a)
            d[i] = 0.2
    return [(toks[i], t[i], d[i]) for i in range(len(toks))]


def pausa_real(pcm, pals, i):
    """(início, fim) em s do maior silêncio entre a palavra i e a seguinte: a marca da voz erra até ~0,2 s, o som não."""
    jan, v = SR // 100, memoryview(pcm).cast("h")
    mudo = lambda k: math.sqrt(sum(x * x for x in v[k * jan:(k + 1) * jan]) / jan) < 412  # -38 dB, o limiar de aparar_vazamento
    k, ate, melhor = int(pals[i][1] * 100), min(int((pals[i + 1][1] + 0.25) * 100), len(v) // jan), (0, 0)
    while k < ate:
        a = k
        while k < ate and mudo(k):
            k += 1
        melhor = max(melhor, (k - a, a))
        k += 1
    if melhor[0] < 3:
        sys.exit(f"tomada: a voz não faz pausa entre {pals[i][0]!r} e {pals[i + 1][0]!r}; mude a divisão das cenas ou a pontuação")
    fim = melhor[1] + melhor[0]
    while fim < len(v) // jan and mudo(fim):
        fim += 1
    return melhor[1] / 100, fim / 100


def fatiar(pcm, pals, tamanhos, antes=0.12, sobra=0.1):
    """Corta a tomada em cenas (tamanhos = palavras por cena). A pausa natural fica no fim da cena; a próxima começa `antes` s antes do som."""
    cenas, ini, a = [], 0.0, 0
    for n, tam in enumerate(tamanhos):
        b = a + tam
        if n < len(tamanhos) - 1:
            p0, p1 = pausa_real(pcm, pals, b - 1)
            fim = max(p0, p1 - antes)
        else:
            v, k = memoryview(pcm).cast("h"), len(pcm) // 2
            while k > SR // 100 and max(map(abs, v[k - SR // 100:k])) < 412:
                k -= SR // 100
            fim = p1 = min(len(pcm) / 2 / SR, k / SR + sobra)
        ws = [(w, max(0.0, t - ini), d) for w, t, d in pals[a:b]]
        w, t, d = ws[-1]
        ws[-1] = (w, t, max(0.05, min(d, fim - ini - t)))
        cenas.append((pcm[round(ini * SR) * 2:round(fim * SR) * 2], ws))
        if b < len(pals):
            pals = pals[:b] + [(pals[b][0], p1, max(0.05, pals[b][1] + pals[b][2] - p1))] + pals[b + 1:]  # a cena começa onde o som começa
        ini, a = fim, b
    return cenas


def abrir_silencio(pcm, pals, i, alvo):
    """Completa com silêncio a pausa depois da palavra i até `alvo` s."""
    a, b = pausa_real(pcm, pals, i)
    extra, k, (w, t, d) = max(0.0, alvo - (b - a)), round((a + b) / 2 * SR) * 2, pals[i]
    depois = [(w2, (max(t2, b) if n == 0 else t2) + extra, d2) for n, (w2, t2, d2) in enumerate(pals[i + 1:])]
    return pcm[:k] + b"\x00\x00" * round(extra * SR) + pcm[k:], pals[:i] + [(w, t, max(0.05, min(d, a - t)))] + depois


def blocos(palavras, maxc):
    """Blocos de legenda de até 2 linhas: cada frase (mesma cena) é dividida em partes de tamanho parecido,
    cortando de preferência na pontuação; nenhum bloco fica com 1 palavra."""
    L = lambda ws: len(" ".join(x["w"] for x in ws))
    frases, cur = [], []
    for p in palavras:
        if cur and (cur[-1]["cena"] != p["cena"] or p["pausa"]):  # nova cena ou trecho após pausa: novo bloco
            frases.append(cur); cur = []
        cur.append(p)
        if re.search(r"[.!?]$", p["w"]):
            frases.append(cur); cur = []
    if cur:
        frases.append(cur)
    out = []
    for f in frases:
        n = math.ceil(L(f) / (2 * maxc - 6))
        alvo, cur = L(f) / n, []
        for i, p in enumerate(f):
            cur.append(p)
            resto = len(f) - i - 1
            if resto >= 2 and L(cur) >= alvo - 8 and (re.search(r"[,;:]$", p["w"]) or L(cur) >= alvo):
                out.append(cur); cur = []
        if cur:
            out.append(cur)
    for i in range(len(out) - 1, 0, -1):  # bloco de 1 palavra vai para o anterior da mesma cena
        if len(out[i]) == 1 and out[i - 1][-1]["cena"] == out[i][0]["cena"]:
            out[i - 1] += out.pop(i)
    return out


def linhas(ws, maxc):
    """Quebra um bloco em 1 ou 2 linhas (cada uma <= maxc quando possível); a 2ª linha nunca tem palavra sozinha."""
    txt = " ".join(ws)
    if len(txt) <= maxc or len(ws) < 4:
        return [txt]
    larg = lambda k: max(len(" ".join(ws[:k])), len(" ".join(ws[k:])))
    best = min(range(2, len(ws) - 1), key=lambda k: (larg(k) > maxc, larg(k)))
    return [" ".join(ws[:best]), " ".join(ws[best:])]


def srt_t(s):
    ms = round(s * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def salvar_mp3(pcm, path):
    tmp = path.with_suffix(".tmp.wav")
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-c:a", "libmp3lame", "-b:a", "128k", str(path)], check=True)
    tmp.unlink()
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return round(float(dur), 3)


SAIDAS = re.compile(r"cena\d+\.mp3|narracao\.mp3|legendas\.srt|tempos\.json")
saidas = lambda d: sorted(f for f in d.glob("*") if f.is_file() and SAIDAS.fullmatch(f.name))


def guardar_anterior(out):
    """Refação nunca substitui: move a versão anterior para midia/versoes/vN."""
    antigos = saidas(out)
    if not antigos:
        return None
    n = 1
    while (out / "versoes" / f"v{n}").exists():
        n += 1
    arq = out / "versoes" / f"v{n}"
    arq.mkdir(parents=True)
    for f in antigos:
        f.rename(arq / f.name)
    return arq


def descartar_se_igual(out, arq):
    """Se a refação saiu idêntica, apaga a cópia guardada (evita versão duplicada)."""
    if not arq:
        return
    dig = lambda f: hashlib.sha1(f.read_bytes()).digest()
    velhos, novos = saidas(arq), saidas(out)
    if [f.name for f in velhos] == [f.name for f in novos] and all(dig(a) == dig(b) for a, b in zip(velhos, novos)):
        for f in velhos:
            f.unlink()
        arq.rmdir()
        print("refação idêntica à anterior: nenhuma versão nova guardada")
    else:
        print(f"versão anterior guardada em {arq}")


def avisar_f0(path):
    """Mede a mediana de F0 (Hz) do áudio final e avisa se fugir da faixa "f0_hz": [mín, máx] do voz-padrao.json, se houver."""
    try:
        import numpy as np
        pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768
        fr, hop, lo, hi, f0s = 640, 160, int(16000 / 400), int(16000 / 70), []
        for i in range(0, len(x) - fr, hop):
            w = x[i:i + fr]
            if float(np.sqrt(np.mean(w * w))) < 0.02:
                continue
            w = w - w.mean()
            ac = np.correlate(w, w, "full")[fr - 1:]
            if ac[0] <= 0:
                continue
            k = int(np.argmax(ac[lo:hi])) + lo
            if ac[k] / ac[0] >= 0.45:
                f0s.append(16000.0 / k)
        if f0s:
            med = float(np.median(f0s))
            print(f"F0 mediano: {med:.1f} Hz")
            faixa = VOZ_PADRAO.get("f0_hz")
            if faixa and not (faixa[0] <= med <= faixa[1]):
                print(f"AVISO F0: mediana {med:.1f} Hz fora da faixa esperada {faixa}")
    except Exception:
        pass


_EMO = Path(__file__).with_name("emocoes.json")
EMOCOES = json.loads(_EMO.read_text(encoding="utf-8")).get("emocoes", {}) if _EMO.exists() else {}


def main(cfg_path):
    cfg_path = Path(cfg_path)
    cfg = {"voz": "pt-BR-FranciscaNeural", "rate": "+8%", "pitch": "+2Hz", "abertura": 2.5, "lead_voz": 0.3,
           "fechamento": 4.0, "respiro_min": 1.5, "max_linha": 34,
           **{k: VOZ_PADRAO[k] for k in ("motor", "voz", "rate", "pitch") if VOZ_PADRAO.get(k)}, **json.loads(cfg_path.read_text(encoding="utf8"))}
    if cfg.get("motor") == "elevenlabs":
        bruto = json.loads(cfg_path.read_text(encoding="utf8"))
        if "ajustes" not in bruto:
            cfg = {**VOZ_PADRAO, **cfg}  # sem ajustes próprios: voz padrão, com continuidade entre as cenas
        elif not bruto.get("ajustes_proprios"):
            # JSON copiado de projeto antigo, com ajustes velhos e sem continuidade, soa robótico:
            # vale o padrão salvo, exceto com "ajustes_proprios": true (escolha de ouvido para este projeto).
            if bruto["ajustes"] != VOZ_PADRAO["ajustes"] or not bruto.get("continuidade"):
                print(f"AVISO: 'ajustes' {bruto['ajustes']} e continuidade={bruto.get('continuidade')} trocados pelo padrão {VOZ_PADRAO['ajustes']} com continuidade; para manter os seus, ponha \"ajustes_proprios\": true")
            cfg = {**cfg, "ajustes": VOZ_PADRAO["ajustes"], "continuidade": True}
    out = cfg_path.parent
    cache = out / ".voz-cache"; cache.mkdir(exist_ok=True)
    sil = lambda s: b"\x00\x00" * round(s * SR)

    with tempfile.TemporaryDirectory(dir=out, prefix=".narracao-tmp-") as tmp:
        stage = Path(tmp)
        cenas, palavras, pcms, inicio = [], [], [], cfg["abertura"]
        _txt = lambda c: " ".join((x if isinstance(x, str) else x["texto"]) for x in c.get("trechos", [])).strip()
        de_tomada = {}
        for tm in cfg.get("tomadas", []):
            (a, b), partes = tm["cenas"], tm["texto"].split("|")
            assert len(partes) == b - a + 1, f"tomada {a} a {b}: {len(partes)} partes separadas por |, esperadas {b - a + 1}"
            texto, (u0, u1) = "".join(partes), tm.get("usar", tm["cenas"])
            ctx = {"prev": tm["prev"]} if tm.get("prev") else {}  # fixo no JSON: tirado das cenas, mudar uma vírgula lá atrás regeraria tomada já aprovada
            pcm, marks = tts(falar(texto, cfg.get("pronuncia")), {**cfg, "contexto": ctx}, cache)
            com_fala = [n for n, x in enumerate(partes, a) if x.strip()]  # parte vazia = cena sem voz no meio da tomada
            de_tomada.update({n: cp for n, cp in zip(com_fala, fatiar(pcm, alinhar(texto, marks), [len(x.split()) for x in partes if x.strip()])) if u0 <= n <= u1})
        for n, (pc, pl) in de_tomada.items():
            ws = _txt(cfg["cenas"][n - 1]).split()
            assert [norm(w) for w in ws] == [norm(w) for w, _, _ in pl], f"cena {n}: as palavras da tomada não são as do roteiro"
            de_tomada[n] = (pc, [(w, t, d) for w, (_, t, d) in zip(ws, pl)])
        for n, c in enumerate(cfg["cenas"], 1):
            # Uma tomada só por cena, como nos vídeos aprovados (Ep01/Ep02): trechos gerados separados quebram a entonação e criam buracos na fala.
            trs = [{"texto": tr} if isinstance(tr, str) else tr for tr in c.get("trechos", [])]
            if any(tr.get("pausa_antes", 0) for tr in trs):
                print(f"AVISO cena {n}: pausa_antes ignorada; a voz sai contínua e a animação segue o tempo das palavras")
            texto = " ".join(tr["texto"] for tr in trs).strip()
            if not texto:
                dur_alvo = max(0.1, float(c.get("duracao") or 0))
                pcm = sil(dur_alvo)
                dur = salvar_mp3(pcm, stage / f"cena{n}.mp3")
                ini_voz = inicio
                dur_cena = max(c.get("duracao", 0), dur)
            elif n in de_tomada:
                pcm, pals = de_tomada[n]
                for p, s in c.get("silencios", {}).items():
                    pcm, pals = abrir_silencio(pcm, pals, [w for w, _, _ in pals].index(p), s)
                palavras += [{"w": w, "t_cena": t, "d": d, "cena": n, "pausa": False} for w, t, d in pals]
                salvar_mp3(pcm, stage / f"cena{n}.mp3")
                dur = round(len(pcm) / 2 / SR, 3)  # tamanho exato: o mp3 arredonda e abriria fresta entre as cenas
                ini_voz = inicio + c.get("lead", 0)
                dur_cena = max(c.get("duracao", 0), c.get("lead", 0) + dur + c.get("respiro", 0))
            else:
                # "ajustes" na cena sobrepõem os globais (ex.: abertura menos exaltada); o cache das outras cenas não muda
                # "emocao" (na cena ou global): ajustes da voz vindos de ferramentas/emocoes.json; a cena ainda pode sobrepor com "ajustes"
                emo = EMOCOES.get(c.get("emocao") or cfg.get("emocao") or "", {}).get("voz", {}).get("ajustes", {})
                ctx = {}
                if cfg.get("continuidade") and cfg.get("motor") == "elevenlabs":
                    _t = lambda cc: " ".join((x if isinstance(x, str) else x["texto"]) for x in cc.get("trechos", [])).strip()
                    if n > 1:
                        ctx["prev"] = _t(cfg["cenas"][n - 2])[-300:]
                    if n < len(cfg["cenas"]):
                        ctx["next"] = _t(cfg["cenas"][n])[:300]
                pcm, marks = tts(falar(texto, cfg.get("pronuncia")), {**cfg, "ajustes": {**cfg.get("ajustes", {}), **emo, **c.get("ajustes", {})}, "contexto": ctx}, cache)
                if ctx.get("next"):
                    antes = len(pcm)
                    pcm = aparar_vazamento(pcm)
                    if len(pcm) < antes:
                        fim = len(pcm) / 2 / SR
                        print(f"cena {n}: cortado {(antes - len(pcm)) / 2 / SR:.2f} s do fim (começo da cena seguinte vazado pela continuidade)")
                        marks = [(w, t, max(0.01, min(d, fim - t))) for w, t, d in marks if t < fim]
                inv = {v: k for k, v in (cfg.get("pronuncia") or {}).items()}  # a marca da voz traz a grafia IPA: volta à palavra do roteiro para o alinhamento
                if inv:
                    marks = [(inv.get(w.strip(".,;:!?…\"'"), w), t, d) for w, t, d in marks]
                # ritmo da voz: "fator_voz" na cena, ou o da emoção em emocoes.json (ritmo.fator_voz), ou global; 0,85 a 1,15 soa natural
                fv = c.get("fator_voz") or EMOCOES.get(c.get("emocao") or cfg.get("emocao") or "", {}).get("ritmo", {}).get("fator_voz") or cfg.get("fator_voz") or 1.0
                if abs(fv - 1) > 0.005:
                    pcm, marks = esticar(pcm, marks, max(0.7, min(1.3, fv)))
                for w, t, d in alinhar(texto, marks):
                    palavras.append({"w": w, "t_cena": t, "d": d, "cena": n, "pausa": False})
                dur = salvar_mp3(pcm, stage / f"cena{n}.mp3")
                lead = c.get("lead", cfg["lead_voz"])
                ini_voz = inicio + lead
                dur_cena = max(c.get("duracao", 0), lead + dur + cfg["respiro_min"])
                if c.get("duracao") and dur_cena > c["duracao"] + 1e-6:
                    print(f"AVISO cena {n}: voz {dur:.2f} s não cabe em {c['duracao']} s; cena estendida para {dur_cena:.2f} s")
            cenas.append({"cena": n, "arquivo": f"cena{n}.mp3", "duracao": dur, "inicio_cena": round(inicio, 3),
                          "inicio_voz": round(ini_voz, 3), "fim_voz": round(ini_voz + dur, 3), "fim_cena": round(inicio + dur_cena, 3),
                          "offset_narracao": round(ini_voz - cfg["abertura"], 3)})
            for p in palavras:
                if p["cena"] == n:
                    p["t"] = round(ini_voz + p.pop("t_cena"), 3)
            pcms.append(pcm)
            inicio += dur_cena

        # narracao.mp3: começa no fim da abertura (tempo do vídeo = abertura + tempo do arquivo)
        narr = bytearray(sil(inicio - cfg["abertura"]))
        for c, pcm in zip(cenas, pcms):
            a = round(c["offset_narracao"] * SR) * 2
            narr[a:a + len(pcm)] = pcm
        narr_dur = salvar_mp3(bytes(narr), stage / "narracao.mp3")

        # legendas no tempo do vídeo
        bl = blocos(palavras, cfg["max_linha"])
        srt = []
        for i, b in enumerate(bl, 1):
            for p in b:
                p["blk"] = i
            ini = b[0]["t"]
            fim = b[-1]["t"] + b[-1]["d"] + 0.15
            if i < len(bl):
                fim = min(fim, bl[i][0]["t"] - 0.02)
            srt.append(f"{i}\n{srt_t(ini)} --> {srt_t(fim)}\n" + "\n".join(linhas([p["w"] for p in b], cfg["max_linha"])) + "\n")
        (stage / "legendas.srt").write_text("\n".join(srt), encoding="utf8")

        total = round(inicio + cfg["fechamento"], 3)
        tempos = {
            "observacao": "Gerado por ferramentas/narracao.py. Tempos em s no vídeo final; narracao.mp3 e legendas começam na abertura.",
            "abertura": cfg["abertura"], "lead_voz": cfg["lead_voz"],
            "respiros": [round(c["fim_cena"] - c["fim_voz"], 3) for c in cenas],
            "fechamento": cfg["fechamento"], "srt_off": cfg["abertura"], "cenas": cenas,
            "narracao_duracao": narr_dur, "voz_total": round(sum(c["duracao"] for c in cenas), 3), "total_video": total,
            "palavras": [{"w": p["w"], "t": p["t"], "fim": round(p["t"] + p["d"], 3), "cena": p["cena"], "blk": p["blk"]} for p in palavras],
        }
        (stage / "tempos.json").write_text(json.dumps(tempos, ensure_ascii=False, indent=1), encoding="utf8")

        # autoconferência: o texto das legendas é o texto do roteiro, palavra por palavra, e os tempos crescem
        falado = " ".join((t if isinstance(t, str) else t["texto"]) for c in cfg["cenas"] for t in c.get("trechos", [])).split()
        assert [p["w"] for p in palavras] == falado, "legenda difere do texto do roteiro"
        assert all(a["t"] <= b["t"] for a, b in zip(palavras, palavras[1:])), "tempos de palavra fora de ordem"

        # só guarda a versão anterior e move os novos arquivos depois que tudo deu certo
        arq = guardar_anterior(out)
        for f in saidas(stage):
            shutil.move(str(f), str(out / f.name))
        descartar_se_igual(out, arq)
    for c in cenas:
        print(f"cena {c['cena']}: {c['inicio_cena']:7.2f}-{c['fim_cena']:7.2f} s | voz {c['inicio_voz']:.2f} +{c['duracao']:.2f} s")
    print(f"total {total} s | {len(bl)} blocos de legenda | {len(palavras)} palavras -> {out}")
    avisar_f0(out / "narracao.mp3")
    # trava de pausa interna: pausa > 0,8 s só passa se tiver sentido,
    # isto é, cair no fim de frase (. ? ! : …), até 1,2 s; no meio da frase, falha com erro 2
    r = subprocess.run([sys.executable, str(Path(__file__).parent / "medir-voz.py")] + [str(out / c["arquivo"]) for c in cenas],
                       capture_output=True, text=True, encoding="utf-8", env={**__import__("os").environ, "PYTHONUTF8": "1"})
    falhas = []
    try:
        for c, linha in zip(cenas, r.stdout.splitlines()):
            m = json.loads(linha)
            fins = [p["t"] + p["d"] - c["inicio_voz"] for p in palavras if p["cena"] == c["cena"] and re.search(r"[.?!:…]$", p["w"])]
            for t, d in m.get("pausas_s", []):
                if d > 0.8 and not (d <= 1.2 and any(t - 0.3 <= f <= t + d + 0.3 for f in fins)):  # o alinhamento da voz inclui a pausa no fim da palavra
                    falhas.append(f"FALHA cena {c['cena']}: pausa de {d} s em {t} s fora de fim de frase ou acima de 1,2 s (máximo 0,8 s no meio da frase): refaça com texto contínuo")
                elif d > 0.8:
                    print(f"pausa de {d} s na cena {c['cena']} em {t} s: fim de frase, mantida")
    except Exception as e:
        print(f"AVISO: trava de pausa não rodou ({e}; {r.stderr.strip()[-100:]})")
    if falhas:
        print("\n".join(falhas)); sys.exit(2)
    print("pausas internas: ok")


def _teste_aparar():
    som = lambda s: (b"\x00\x40" * round(s * SR))  # amostra 16384: bem acima do limiar
    sil = lambda s: b"\x00\x00" * round(s * SR)
    vazou = som(1.0) + sil(0.5) + som(0.1)
    assert abs(len(aparar_vazamento(vazou)) / 2 / SR - 1.08) < 0.011, "vazamento no fim não foi cortado"
    for limpo in (som(1.0) + sil(0.5), som(1.0) + sil(0.05) + som(0.1), som(1.0) + sil(0.5) + som(0.5)):
        assert aparar_vazamento(limpo) == limpo, "cortou fala real ou fim já limpo"
    print("teste aparar_vazamento: ok")
    voz = som(1.0) + sil(0.5) + som(0.6) + sil(0.3)
    for marca in (1.35, 1.5, 1.65):  # marca da palavra seguinte adiantada, certa e atrasada: o corte nunca cai no som
        (p1, w1), (p2, w2) = fatiar(voz, [("um", 0.0, 0.4), ("dois.", 0.5, 0.9), ("três", marca, 0.2), ("quatro", 1.8, 0.3)], [2, 2])
        assert p1 == som(1.0) + sil(0.38) and p2 == sil(0.12) + som(0.6) + sil(0.1), "tomada cortada dentro do som"
        assert [w for w, _, _ in w1 + w2] == ["um", "dois.", "três", "quatro"] and abs(w2[0][1] - 0.12) < 1e-6 and abs(w2[1][1] - 0.42) < 1e-6
    print("teste fatiar: ok")
    p, w = abrir_silencio(voz, [("um?", 0.0, 1.4), ("dois", 1.35, 0.6)], 0, 1.1)
    assert p == som(1.0) + sil(1.1) + som(0.6) + sil(0.3) and abs(w[1][1] - 2.1) < 1e-6 and abs(w[0][2] - 1.0) < 1e-6, "silêncio aberto no lugar errado"
    print("teste abrir_silencio: ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--teste"]:
        _teste_aparar(); sys.exit()
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
