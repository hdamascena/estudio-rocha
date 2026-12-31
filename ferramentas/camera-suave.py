"""Câmera contínua para short vertical tirado de um plate 16:9 (sem zoompan do ffmpeg).

Uso:
  python camera-suave.py checar plano.json          # confere câmera, leitura e cenas; não renderiza
  python camera-suave.py render plano.json          # checa e renderiza (para se houver falha; --forcar ignora)
  python camera-suave.py folha video.mp4 saida.png colunas largura t1 t2 ...   # folha de quadros

Como funciona: a câmera é um caminho de pontos-chave [t, cx, cy, s] (centro no plate e escala de tela).
Entre dois pontos a câmera anda com curva de mínimo solavanco (ease-in-out, sem trecho linear); zoom
interpolado em log. Cada quadro é feito em Python (cv2.warpAffine em Lanczos, ponto flutuante: subpixel),
lendo o plate por pipe do ffmpeg e mandando o quadro pronto ao ffmpeg, que põe logo e textos (.ass).
Cena = trecho contínuo do plate (o plate só anda para a frente dentro dela). Troca de cena por dissolução
("dissolve" em s) ou corte (0). "plate_fim": a cena chega a esse instante do plate com velocidade 1 no
último quadro (emenda do loop com o primeiro quadro). Detalhes no LEIA-ME-camera-suave.md.
"""
import json, math, subprocess, sys
from pathlib import Path

import cv2
import numpy as np

W, H, FPS, SR = 1080, 1920, 30, 48000
LIM = dict(zoom=0.08, pan=0.12, leitura=0.02, janela_leitura=0.5, mov_min=0.7, mov_max=1.4)


def ease(u):
    """Mínimo solavanco (6u^5 - 15u^4 + 10u^3): velocidade e aceleração 0 nas pontas."""
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def camera(keys, t):
    if t <= keys[0][0]:
        return tuple(keys[0][1:4])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            e = ease((t - a[0]) / (b[0] - a[0])) if b[0] > a[0] else 1.0
            s = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * e)
            return a[1] + (b[1] - a[1]) * e, a[2] + (b[2] - a[2]) * e, s
    return tuple(keys[-1][1:4])


def cenas_com_fim(P):
    cs = P["cenas"]
    for i, c in enumerate(cs):
        c["ate"] = cs[i + 1]["de"] if i + 1 < len(cs) else P["dur"]
        c["ext"] = cs[i + 1].get("dissolve", 0) if i + 1 < len(cs) else 0  # a cena continua sob a dissolução da próxima
    return cs


def plate_t(c, t):
    return min(_plate_t(c, t), c.get("plate_max", 1e9))  # plate_max: a cena para (congela) nesse instante do plate


def cam_cena(P, c, t):
    """Câmera da cena (lista própria "camera" na cena) ou a do plano. Cena com câmera própria entra já enquadrada (troca na dissolução)."""
    return camera(c.get("camera", P["camera"]), t)


def _plate_t(c, t):
    tau = max(t - c["de"], 0.0)
    if "plate_fim" in c:  # chega a plate_fim com velocidade 1 no fim da cena
        D = c["ate"] - c["de"]; dp = c["plate_fim"] - c["plate"]; k = D / dp
        return c["plate"] + dp * (min(tau, D) / D) ** k
    if c.get("congelar"):
        return c["plate"]
    return c["plate"] + c.get("vel", 1.0) * tau


# ---------------------------------------------------------------- checagem
def checar(P):
    keys, cs = P["camera"], cenas_com_fim(P)
    lim = {**LIM, **P.get("limites", {})}
    falhas, avisos = [], []
    ay = P.get("ancora_y", 640)
    pw, ph = P.get("plate_tam", [1920, 1080])
    # movimentos: pares de chaves diferentes
    movs = [(a[0], b[0]) for kk in [keys] + [c["camera"] for c in cs if "camera" in c] for a, b in zip(kk, kk[1:]) if a[1:4] != b[1:4]]
    for t0, t1 in movs:
        if not (lim["mov_min"] - 1e-6 <= t1 - t0 <= lim["mov_max"] + 1e-6):
            falhas.append(f"movimento {t0:.2f}-{t1:.2f} dura {t1 - t0:.2f} s (faixa {lim['mov_min']}-{lim['mov_max']})")
    leit = sorted(P.get("leitura", []))
    dt = 1 / 120
    zmax = pmax = 0.0; zt = pt = 0.0
    n = int(P["dur"] / dt)
    cena = lambda t: max(i for i, c in enumerate(cs) if c["de"] <= t + 1e-9)
    kp = cena(0); prev = cam_cena(P, cs[kp], 0)
    for i in range(1, n + 1):
        t = i * dt; k = cena(t); cx, cy, s = cam_cena(P, cs[k], t)
        if k != kp:  # troca de cena (dissolução): a câmera pode trocar de enquadramento ali
            kp, prev = k, (cx, cy, s)
            continue
        z = abs(math.log(s / prev[2])) / dt
        p = math.hypot(cx - prev[0], cy - prev[1]) * s / dt / W  # fração da largura do quadro por s
        if z > zmax: zmax, zt = z, t
        if p > pmax: pmax, pt = p, t
        for r in leit:
            if r <= t <= r + lim["janela_leitura"] and (z > lim["leitura"] + 1e-4 or p > lim["leitura"] + 1e-4):
                (falhas if lim.get("leitura_falha", True) else avisos).append(f"câmera mexe durante a leitura do bloco de {r:.2f} s (t {t:.2f}: zoom {z * 100:.1f}%/s, pan {p * 100:.1f}%/s)")
                break
        hw = W / 2 / s; vx = P.get("vista_x", [0, pw])  # vista_x: faixa do plate que pode aparecer (tira objetos cortados na borda)
        if cx - hw < vx[0] - 0.5 or cx + hw > vx[1] + 0.5:
            falhas.append(f"t {t:.2f}: vista sai do plate na horizontal ({cx - hw:.0f} a {cx + hw:.0f})")
        prev = (cx, cy, s)
    if zmax > lim["zoom"] + 1e-4: falhas.append(f"zoom {zmax * 100:.1f}%/s em {zt:.2f} s (máx {lim['zoom'] * 100:.0f})")
    if pmax > lim["pan"] + 1e-4: falhas.append(f"pan {pmax * 100:.1f}%/s em {pt:.2f} s (máx {lim['pan'] * 100:.0f})")
    falhas = list(dict.fromkeys(falhas)); avisos = list(dict.fromkeys(avisos))
    # cenas: duração do plate e trocas por 4 s
    trocas = [c["de"] for c in cs[1:]]
    for i in range(len(trocas)):
        j = [x for x in trocas if trocas[i] <= x < trocas[i] + 4.0]
        if len(j) > 1: avisos.append(f"{len(j)} trocas de cena entre {trocas[i]:.2f} e {trocas[i] + 4:.2f} s")
    for c in cs:
        a, b = plate_t(c, c["de"]), plate_t(c, c["ate"] + c["ext"])
        if a < 0 or b > P.get("plate_dur", 1e9): falhas.append(f"cena em {c['de']} lê o plate fora do arquivo ({a:.2f}-{b:.2f})")
        if "plate_fim" in c and (c["ate"] - c["de"]) < (c["plate_fim"] - c["plate"]) - 1e-6:
            falhas.append(f"cena em {c['de']}: plate_fim exige começar mais rápido que 1x")
    for a in P.get("alvos", []):  # [t_palavra, nome]: a câmera deve chegar 0,2-0,4 s antes
        fins = [t1 for _, t1 in movs if t1 <= a[0] + 0.05]
        if fins:
            g = a[0] - fins[-1]
            (avisos if not (0.2 - 1e-6 <= g <= 0.4 + 1e-6) else []).append(f"câmera chega {g:+.2f} s antes de '{a[1]}' (meta 0,2-0,4)")
    rel = dict(zoom_max_pct_s=round(zmax * 100, 2), pan_max_pct_largura_s=round(pmax * 100, 2), movimentos=len(movs),
               cortes=sum(1 for c in cs[1:] if not c.get("dissolve")), dissolucoes=sum(1 for c in cs[1:] if c.get("dissolve")),
               falhas=falhas, avisos=avisos)
    return rel


# ---------------------------------------------------------------- render
class Leitor:
    """Lê o plate para a frente a partir de um instante (pipe do ffmpeg); devolve quadros por índice."""
    def __init__(self, arq, t0, tam):
        self.i0 = int(math.floor(t0 * FPS + 1e-6)); self.w, self.h = tam
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{self.i0 / FPS:.4f}", "-i", str(arq), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                                  stdout=subprocess.PIPE)
        self.cur, self.q = self.i0 - 1, None

    def quadro(self, idx):
        idx = max(idx, self.i0)
        assert idx >= self.cur, f"plate voltaria no tempo ({idx} < {self.cur})"
        while self.cur < idx:
            b = self.p.stdout.read(self.w * self.h * 3)
            if len(b) < self.w * self.h * 3: break  # fim do arquivo: repete o último
            self.q = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3); self.cur += 1
        return self.q

    def fechar(self):
        self.p.stdout.close(); self.p.kill()


def quadro_cam(img, cam, ay, fundo, degrade=0):
    cx, cy, s = cam
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, ay - s * cy]])
    q = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=fundo)
    if degrade:  # a textura some em degradê nos últimos `degrade` px antes da borda do plate (em vez de uma linha reta)
        y = np.arange(H, dtype=np.float32)
        yt, yb = ay - s * cy, ay + s * (img.shape[0] - cy)
        a = np.clip(np.minimum((y - yt) / degrade, (yb - y) / degrade), 0, 1)
        i0, i1 = max(int(yt) - 1, 0), min(int(yb) + 2, H)
        lin = [r for r in range(H) if a[r] < 1 and i0 <= r < i1]
        if lin:
            f = np.float32(fundo); al = a[lin][:, None, None]
            q[lin] = (q[lin].astype(np.float32) * al + f * (1 - al)).astype(np.uint8)
    return q


def render_video(P, base, saida):
    cs = cenas_com_fim(P); keys = P["camera"]; ay = P.get("ancora_y", 640); fundo = tuple(P.get("fundo_bgr", [50, 6, 0]))
    plate = base / P["plate"]; tam = P.get("plate_tam", [1920, 1080])
    n = round(P["dur"] * FPS)
    ass = base / P["ass"]; logo = P.get("logo")
    import os  # caminho relativo: o filtro ass não aceita "C:" nem acento sem escape
    filt = f"[0:v]ass='{ass.name}':fontsdir='{Path(os.path.relpath(base / P['fontes'], ass.parent)).as_posix()}'"
    ins = ["-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if logo:
        ins += ["-i", str(base / logo["arquivo"])]
        filt = f"[1:v]scale=-2:{logo['h']}[lg];[0:v][lg]overlay={logo['x']}:{logo['y']}[c0];" + filt.replace("[0:v]", "[c0]")
    filt += "[v]"
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", filt, "-map", "[v]", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                            "-pix_fmt", "yuv420p", "-r", str(FPS), str(saida)], stdin=subprocess.PIPE, cwd=str(ass.parent))
    leitores = {}; deg = P.get("degrade_px", 0)
    # limpar: [{"plate": [t0, t1], "ret": [x0, y0, x1, y1], "ref": t}] -> o retângulo vem do quadro de referência (fundo limpo)
    limp = P.get("limpar", [])
    refs = {}
    for L in limp:  # pelo mesmo caminho do Leitor (ffmpeg): o cv2 converte a cor de outro jeito e o remendo ficava 2-5 níveis diferente
        l = Leitor(plate, L["ref"], tam); refs[L["ref"]] = l.quadro(l.i0).astype(np.float32); l.fechar()
    mascaras = {}

    def remendo(q, L, pt):
        """Cola o fundo de referência com a cor casada (média do anel de 12 px em volta), borda esfumada (`suave` px) e fade (`fade` s)."""
        x0, y0, x1, y1 = L["ret"]; R = refs[L["ref"]]; e = 12
        X0, Y0, X1, Y1 = max(x0 - e, 0), max(y0 - e, 0), min(x1 + e, q.shape[1]), min(y1 + e, q.shape[0])
        anel = np.ones((Y1 - Y0, X1 - X0), bool); anel[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = False
        cur = q[Y0:Y1, X0:X1].astype(np.float32)
        off = 0
        if L.get("casar", True):  # só pixels de fundo no anel (diferença pequena), mediana e limite de 8 níveis: borda de rótulo no anel não puxa a cor
            d = cur[anel] - R[Y0:Y1, X0:X1][anel]; ok = np.abs(d).max(1) < 12
            off = np.clip(np.median(d[ok], 0), -8, 8) if ok.sum() > 50 else 0
        key = (tuple(L["ret"]), L.get("suave", 0))
        if key not in mascaras:
            m = np.zeros((y1 - y0, x1 - x0), np.float32); sv = max(int(L.get("suave", 0)), 1)
            yy = np.minimum(np.arange(y1 - y0), np.arange(y1 - y0)[::-1])[:, None] + 1
            xx = np.minimum(np.arange(x1 - x0), np.arange(x1 - x0)[::-1])[None, :] + 1
            mascaras[key] = np.clip(np.minimum(yy, xx) / sv, 0, 1)
        a = mascaras[key].copy(); f = L.get("fade", 0)
        if f: a *= min(1.0, (pt - L["plate"][0]) / f, (L["plate"][1] - pt) / f)
        a = a[..., None]
        q = q.copy(); dentro = q[y0:y1, x0:x1].astype(np.float32)
        q[y0:y1, x0:x1] = np.clip(dentro * (1 - a) + (R[y0:y1, x0:x1] + off) * a, 0, 255).astype(np.uint8)
        return q

    def img_cena(k, t):
        c = cs[k]
        if k not in leitores:
            leitores[k] = Leitor(plate, plate_t(c, c["de"]), tam)
        pt = plate_t(c, t); q = leitores[k].quadro(int(math.floor(pt * FPS + 1e-6)))
        for L in limp:
            if L["plate"][0] <= pt <= L["plate"][1]:
                q = remendo(q, L, pt)
        return q

    for f in range(n):
        t = f / FPS
        k = max(i for i, c in enumerate(cs) if c["de"] <= t + 1e-9)
        q = quadro_cam(img_cena(k, t), cam_cena(P, cs[k], t), ay, fundo, deg)
        d = cs[k].get("dissolve", 0)
        if d and t < cs[k]["de"] + d and k > 0:
            a = ease((t - cs[k]["de"]) / d)
            q = cv2.addWeighted(quadro_cam(img_cena(k - 1, t), cam_cena(P, cs[k - 1], t), ay, fundo, deg), 1 - a, q, a, 0)
        for j in [j for j in leitores if j < k - 1 or (j == k - 1 and not (d and t < cs[k]["de"] + d))]:
            leitores.pop(j).fechar()
        enc.stdin.write(q.tobytes())
    enc.stdin.close(); enc.wait()
    for l in leitores.values(): l.fechar()
    if enc.returncode: sys.exit("ffmpeg (vídeo) falhou")
    return n


def decodificar(arq, ss=None, t=None, af=None):
    cmd = ["ffmpeg", "-v", "error"] + (["-ss", f"{ss:.4f}"] if ss is not None else []) + (["-t", f"{t:.4f}"] if t is not None else []) + ["-i", str(arq)]
    cmd += (["-af", af] if af else []) + ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()


def lufs(arq):
    import re
    o = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arq), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])


def gravar_wav(arq, x):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-c:a", "pcm_f32le", str(arq)], input=x.astype(np.float32).tobytes(), check=True)


def trilha_em_laco(x, N, F):
    """y(t) = x(t+F); no último F, mistura (potência igual) com x(t - T + F): y(T) = x(F) = y(0), o som emenda no loop."""
    assert len(x) >= N + F, "trilha curta para o laço"
    y = x[F:F + N].copy()
    u = np.linspace(0, 1, F, endpoint=False)[:, None]
    y[N - F:] = x[N:N + F] * np.cos(u * np.pi / 2) + x[:F] * np.sin(u * np.pi / 2)
    return y


def render_audio(P, base, n, tmp):
    A = P["audio"]; N = round(n / FPS * SR); cs = cenas_com_fim(P)
    fx_dir = base / A["faixas"]
    # efeitos da aula (foley + sfx) recortados como a imagem
    fx = np.zeros((N, 2), np.float32)
    for k, c in enumerate(cs):
        if c.get("congelar") or c.get("mudo"): continue
        d_in = c.get("dissolve", 0); t0, t1 = c["de"], c["ate"] + c["ext"]
        if "plate_fim" in c:  # rampa: só o último trecho, na velocidade 1, terminando no fim
            dur = min(t1 - t0, c["plate_fim"] - c["plate"]); p0 = c["plate_fim"] - dur; t0 = t1 - dur; v = 1.0
        else:
            p0, v = plate_t(c, t0), c.get("vel", 1.0); dur = t1 - t0
        # o mix só grava as faixas que o vídeo usa: a que falta entra como silêncio
        partes = [decodificar(fx_dir / f, p0, dur * v, f"atempo={v}" if abs(v - 1) > 1e-3 else None) if (fx_dir / f).exists()
                  else np.zeros((round(dur * SR), 2), np.float32) for f in ("A3-foley.wav", "A4-sfx.wav")]
        m = min(len(x) for x in partes); seg = sum(x[:m] for x in partes)  # o atempo pode devolver tamanhos que diferem em algumas amostras
        i0 = round(t0 * SR); seg = seg[:N - i0]
        g = np.ones(len(seg), np.float32)
        r = int(0.01 * SR); g[:r] = np.linspace(0, 1, r); g[-r:] = np.minimum(g[-r:], np.linspace(1, 0, r))
        if d_in and k > 0: m = int(d_in * SR); g[:m] = np.minimum(g[:m], np.linspace(0, 1, m))
        nx = c.get("ext", 0)
        if nx: m = int(nx * SR); g[-m:] = np.minimum(g[-m:], np.linspace(1, 0, m))
        fx[i0:i0 + len(seg)] += seg * g[:, None]
    # 1 s de sobra no fim de cada faixa: o sidechain/amix do ffmpeg às vezes perde o último bloco (zeros no fim);
    # a sobra absorve isso e o atrim corta em N exato. A sobra da trilha é o começo dela (o laço continua).
    pad = np.zeros((SR, 2), np.float32)
    gravar_wav(tmp / "fx.wav", np.concatenate([fx, pad]))
    # trilha em laço
    tr = decodificar(base / A["trilha"]) * 10 ** (A.get("trilha_db", 6) / 20)
    y = trilha_em_laco(tr, N, int(A.get("laco_s", 1.0) * SR))
    gravar_wav(tmp / "trilha.wav", np.concatenate([y, y[:SR]]))
    # voz no nível da voz da aula
    vz = decodificar(base / A["voz"])
    g_voz = lufs(fx_dir / "A1-voz.wav") - lufs(base / A["voz"])
    v = np.zeros((N, 2), np.float32); v[:min(N, len(vz))] = vz[:N] * 10 ** (g_voz / 20)
    gravar_wav(tmp / "voz.wav", np.concatenate([v, pad]))
    cru = tmp / "cru.wav"
    fc = ("[0:a]asplit=2[vz][vz2];[2:a][vz2]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=700[bed];"
          f"[vz][1:a][bed]amix=inputs=3:normalize=0,atrim=end_sample={N}[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "voz.wav"), "-i", str(tmp / "fx.wav"), "-i", str(tmp / "trilha.wav"),
                    "-filter_complex", fc, "-map", "[a]", "-c:a", "pcm_s24le", str(cru)], check=True)
    ln = "loudnorm=I=-16:TP=-2:LRA=11"
    med = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(cru), "-af", ln + ":print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    m = json.loads(med[med.rindex("{"):med.rindex("}") + 1])
    af = f"{ln}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
    out = tmp / "audio.m4a"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(cru), "-af", af, "-ar", str(SR), "-c:a", "aac", "-b:a", "192k", str(out)], check=True)
    return out, round(g_voz, 2)


def render(plano_p, forcar=False):
    P = json.loads(Path(plano_p).read_text(encoding="utf-8")); base = Path(P.get("base", Path(plano_p).parent)).resolve()
    rel = checar(P)
    print(json.dumps({k: v for k, v in rel.items()}, ensure_ascii=False, indent=1))
    if rel["falhas"] and not forcar: sys.exit("checagem falhou: corrija o plano (ou --forcar)")
    saida = base / P["saida"]; saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = saida.parent / ("_tmp_" + saida.stem); tmp.mkdir(exist_ok=True)
    n = render_video(P, base, tmp / "video.mp4")
    aud, g = render_audio(P, base, n, tmp)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp / "video.mp4"), "-i", str(aud), "-map", "0:v", "-map", "1:a", "-c", "copy", str(saida)], check=True)
    x = decodificar(saida)[:, 0]; nz = np.nonzero(np.abs(x) > 1e-6)[0]
    assert len(nz) and len(x) - 1 - nz[-1] < SR // 100, f"som termina em silêncio ({(len(x) - 1 - nz[-1]) / SR:.3f} s): o loop não emenda"
    for f in tmp.iterdir(): f.unlink()
    tmp.rmdir()
    print(json.dumps({"saida": str(saida), "quadros": n, "duracao": round(n / FPS, 3), "ganho_voz_db": g}, ensure_ascii=False))


# ---------------------------------------------------------------- folha
def folha(video, out, cols, larg, ts, rotulos=None):
    cap = cv2.VideoCapture(str(video)); tiles = []
    for i, t in enumerate(ts):
        cap.set(cv2.CAP_PROP_POS_FRAMES, round(t * FPS)); ok, q = cap.read()
        if not ok: q = np.zeros((H, W, 3), np.uint8)
        k = larg / q.shape[1]; q = cv2.resize(q, (larg, int(q.shape[0] * k)), interpolation=cv2.INTER_AREA)
        txt = f"{t:.2f}s" + (f" {rotulos[i]}" if rotulos else "")
        cv2.putText(q, txt, (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4); cv2.putText(q, txt, (6, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        tiles.append(cv2.copyMakeBorder(q, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(255, 255, 255)))
    while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
    cv2.imwrite(str(out), np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1]
    if cmd == "checar":
        print(json.dumps(checar(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))), ensure_ascii=False, indent=1))
    elif cmd == "render":
        render(sys.argv[2], "--forcar" in sys.argv)
    elif cmd == "folha":
        folha(sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), [float(x) for x in sys.argv[6:]])
    else:
        sys.exit(__doc__)
