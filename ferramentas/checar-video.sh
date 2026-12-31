#!/usr/bin/env bash
# Checagem técnica + quadros para revisão, num comando só.
# Uso: bash ferramentas/checar-video.sh <video.mp4> <pasta_saida> [--legenda <arquivo.srt>] [--parado <seg>] [tempos...]
# Para revisar a fala, informe a legenda da exportação ou deixe um SRT com o mesmo nome do vídeo.
#   tempo "12.5"  -> quadro inteiro em 12.5 s (q-12.5.png)
#   tempo "s12.5" -> tira de 5 quadros consecutivos centrada em 12.5 s (seq-12.5.png), para checar movimento/pé deslizando
# Sempre gera visao-geral.png (1 quadro a cada 4 s, em grade) e imprime OK/FALHA para formato, fps, áudio e loudness.
set -euo pipefail
V="$1"; OUT="$2"; shift 2
LEGENDA=""
PARADO=""
TEMPOS=()
while [[ $# -gt 0 ]]; do
  case "$1" in
    --legenda)
      if [[ $# -lt 2 || -z "$2" ]]; then
        echo "Informe o caminho do SRT depois de --legenda." >&2
        exit 2
      fi
      LEGENDA="$2"
      shift 2
      ;;
    --parado)
      if [[ $# -lt 2 || -z "$2" ]]; then
        echo "Informe a duracao em segundos depois de --parado." >&2
        exit 2
      fi
      PARADO="$2"
      shift 2
      ;;
    *) TEMPOS+=("$1"); shift ;;
  esac
done
if [[ -z "$LEGENDA" && -f "${V%.*}.srt" ]]; then
  LEGENDA="${V%.*}.srt"
fi
mkdir -p "$OUT"
ok() { if [ "$1" = 1 ]; then echo "OK    $2"; else echo "FALHA $2"; FAIL=1; fi; }
FAIL=0

IFS=x read -r W H FPS < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0:s=x "$V" | tr -d '\r')
IFS=x read -r ACODEC AR < <(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name,sample_rate -of csv=p=0:s=x "$V" | tr -d '\r' | grep . || echo "nenhumx0")
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$V" | tr -d '\r')
FPSN=$(awk -F/ '{printf "%.3f", $1/($2?$2:1)}' <<<"$FPS")
echo "duração ${DUR}s | ${W}x${H} | ${FPSN} fps | áudio ${ACODEC} ${AR} Hz"
ok "$( { [ "$W$H" = 10801920 ] || [ "$W$H" = 19201080 ]; } && echo 1 || echo 0)" "resolução ${W}x${H} (1080x1920 ou 1920x1080)"
ok "$(awk -v f="$FPSN" 'BEGIN{print (f>29.9 && f<30.1)?1:0}')" "30 fps"
ok "$( [ "$ACODEC" = aac ] && [ "$AR" = 48000 ] && echo 1 || echo 0)" "AAC 48 kHz"

if [ "$ACODEC" != nenhum ]; then
  R=$(ffmpeg -hide_banner -nostats -i "$V" -af ebur128=peak=true -f null - 2>&1 | sed -n '/Summary:/,$p')
  I=$(awk '/I:/{print $2; exit}' <<<"$R"); TP=$(awk '/Peak:/{print $2; exit}' <<<"$R")
  ok "$(awk -v i="$I" 'BEGIN{print (i>=-17 && i<=-15)?1:0}')" "loudness ${I} LUFS (alvo -16 ±1)"
  ok "$(awk -v p="$TP" 'BEGIN{print (p<=-1)?1:0}')" "true peak ${TP} dBTP (≤ -1 após AAC; master pede -2)"
fi

ffmpeg -v error -y -i "$V" -vf "fps=1/4,scale=270:-1,tile=6x4" -frames:v 1 "$OUT/visao-geral.png"
for T in "${TEMPOS[@]}"; do
  if [[ "$T" == s* ]]; then
    T=${T#s}; S=$(awk -v t="$T" 'BEGIN{print (t-2/30>0)?t-2/30:0}')
    ffmpeg -v error -y -ss "$S" -i "$V" -vf "scale=432:-1,tile=5x1" -frames:v 1 "$OUT/seq-$T.png"
  else
    ffmpeg -v error -y -ss "$T" -i "$V" -frames:v 1 "$OUT/q-$T.png"
  fi
done
echo "quadros em $OUT"

if [[ -n "$LEGENDA" ]]; then
  FERRAMENTAS=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
  PYTHON_EDICAO=python3
  if [[ -x "$FERRAMENTAS/.venv/Scripts/python.exe" ]]; then
    PYTHON_EDICAO="$FERRAMENTAS/.venv/Scripts/python.exe"
  elif [[ -x "$FERRAMENTAS/.venv/bin/python" ]]; then
    PYTHON_EDICAO="$FERRAMENTAS/.venv/bin/python"
  fi
  NOME=${V##*/}
  RELATORIO="$OUT/narracao-${NOME%.*}.txt"
  if "$PYTHON_EDICAO" -X utf8 "$FERRAMENTAS/edicao/verificar-narracao.py" "$V" "$LEGENDA" > "$RELATORIO" 2>&1; then
    echo "NARRAÇÃO | Trechos para escuta"
  else
    echo "NARRAÇÃO | Checagem indisponível. Registre no parecer e confira o áudio manualmente."
  fi
  cat "$RELATORIO"
  echo "relatório de escuta em $RELATORIO"
fi
if [[ -n "$PARADO" ]]; then
  FERRAMENTAS_P=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
  PY_P=python3
  if [[ -x "$FERRAMENTAS_P/.venv/Scripts/python.exe" ]]; then
    PY_P="$FERRAMENTAS_P/.venv/Scripts/python.exe"
  elif [[ -x "$FERRAMENTAS_P/.venv/bin/python" ]]; then
    PY_P="$FERRAMENTAS_P/.venv/bin/python"
  fi
  if ! "$PY_P" -X utf8 "$FERRAMENTAS_P/edicao/checar-parado.py" "$V" --max-parado "$PARADO"; then
    FAIL=1
  fi
fi
exit $FAIL
