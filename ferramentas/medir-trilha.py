"""Mede uma trilha só com numpy + ffmpeg (uso: ferramentas/.venv/Scripts/python.exe ferramentas/medir-trilha.py faixa.mp3 ...): tempo (autocorrelação do onset), tom maior/menor (perfil de Krumhansl) e brilho."""
import subprocess, sys, numpy as np
sr = 22050
PM = np.array([6.35,2.23,3.48,2.33,4.38,4.09,2.52,5.19,2.39,3.66,2.29,2.88]); Pm = np.array([6.33,2.68,3.52,5.38,2.60,3.53,2.54,4.75,3.98,2.69,3.34,3.17])
NOTAS = "C C# D D# E F F# G G# A A# B".split()
def carregar(p, ss=0, t=60):
    raw = subprocess.run(["ffmpeg","-v","error","-ss",str(ss),"-t",str(t),"-i",p,"-ac","1","-ar",str(sr),"-f","f32le","-"],capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32)
def medir(p, ss=0, t=60):
    x = carregar(p, ss, t)
    if len(x) < sr*5: return None
    n, hop = 2048, 512
    w = np.hanning(n); fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop]
    S = np.abs(np.fft.rfft(fr*w, axis=1)); f = np.fft.rfftfreq(n, 1/sr)
    # tempo: fluxo espectral + autocorrelação
    fluxo = np.maximum(0, np.diff(np.log1p(S*10), axis=0)).sum(1); fluxo -= fluxo.mean()
    ac = np.correlate(fluxo, fluxo, "full")[len(fluxo)-1:]; fps = sr/hop
    lags = np.arange(len(ac)); bpm = 60*fps/np.maximum(lags,1)
    ok = (bpm>=70)&(bpm<=180); i = np.argmax(np.where(ok, ac, -1)); tempo = bpm[i]
    # tom: chroma
    chroma = np.zeros(12)
    for k in range(1, len(f)):
        if 65 < f[k] < 2000:
            chroma[int(round(12*np.log2(f[k]/440)+9))%12] += S[:,k].sum()
    best=(-2,None,None)
    for r in range(12):
        for nome,P in (("maior",PM),("menor",Pm)):
            c = np.corrcoef(np.roll(P,r), chroma)[0,1]
            if c>best[0]: best=(c,NOTAS[r],nome)
    cent = (S*f).sum()/S.sum()
    rms = np.sqrt((x**2).mean()); 
    return dict(chroma=[round(float(c),4) for c in chroma/chroma.max()], tempo=round(float(tempo)), tom=f"{best[1]} {best[2]}", corr=round(float(best[0]),2), brilho_hz=int(cent), rms_db=round(float(20*np.log10(rms+1e-9)),1))
if __name__=="__main__":
    for p in sys.argv[1:]:
        print(p.split('/')[-1][:40], medir(p))
