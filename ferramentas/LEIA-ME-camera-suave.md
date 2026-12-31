# Câmera contínua para shorts (camera-suave.py)

Câmera de short em um caminho só, sem corte por bloco de legenda nem `zoompan` linear (causa de movimento brusco). Regras: `.claude/skills/movimento-e-orientacao/referencias/video-curto-guia-o-olho.md`.

## Como usar
```
python camera-suave.py checar plano.json      # confere sem renderizar
python camera-suave.py render plano.json      # checa e renderiza; para se houver falha (--forcar ignora)
python camera-suave.py folha video.mp4 saida.png colunas largura t1 t2 ...
python medir-short-camera.py video.mp4 --json medidas.json  # medidas do vídeo pronto
```
Python do sistema com OpenCV 4.x, numpy e Pillow; ffmpeg no PATH; fontes TTF da marca por `python ferramentas/tema.py` (mostra a pasta).

## O plano (JSON)
| Campo | O que é |
|---|---|
| `plate`, `plate_dur`, `plate_tam` | plate limpo 16:9 e seu tamanho |
| `dur` | duração do short (s). Para o loop da trilha cair no tempo, use batidas inteiras (110 BPM: 0,5455 s) |
| `ancora_y` | y da tela onde fica o centro da câmera (padrão 640) |
| `camera` | `[[t, cx, cy, s], ...]`: centro no plate (px) e escala de tela. Entre chaves iguais a câmera fica parada; entre chaves diferentes anda com curva de mínimo solavanco (nunca linear), zoom em log |
| `vista_x` | faixa do plate que pode aparecer (tira da tela objeto que ficaria cortado na borda) |
| `cenas` | `{de, plate, vel}` trecho contínuo; `dissolve` (s) = entra por dissolução, 0 = corte; `plate_fim` = a cena chega a esse instante do plate com velocidade 1 no último quadro (emenda do loop); `congelar`, `mudo` |
| `leitura` | instantes em que um texto ou carimbo novo entra: a câmera fica parada (até 2%/s) nos 0,5 s seguintes |
| `alvos` | `[t_palavra, nome]`: avisa se a câmera não chega 0,2-0,4 s antes da palavra |
| `limpar` | `[{plate: [t0, t1], ret: [x0, y0, x1, y1], ref: t}]`: nesse intervalo o retângulo vem do quadro `ref` (fundo limpo). Tira balão ou carimbo de texto pequeno que a legenda já diz; confira que nada se mexe dentro do retângulo |
| `degrade_px` | a textura do plate some em degradê nesses px antes da borda de cima e de baixo (sem linha reta atrás do texto) |
| `limites` | troca os números de `LIM` (`zoom`, `pan`, `mov_min`, `mov_max`); `leitura_falha: false` transforma a parada de leitura em aviso |
| `ass`, `fontes`, `logo` | legenda `.ass` (o `derivar-short.py` gera uma), pasta das fontes TTF e logo fixo em PNG |
| `audio` | `voz`, `faixas` (A1, A3, A4 do vídeo), `trilha`, `trilha_db`, `laco_s` |

## O que a checagem barra
Zoom acima de 8%/s, pan acima de 12% da largura por s, movimento fora de 0,7-1,4 s (aproximação de 10 a 15% dentro de 8%/s pede ~2,6 s), câmera mexendo durante a leitura, vista saindo do plate ou de `vista_x`, plate lido fora do arquivo. Avisa: mais de uma troca de cena em 4 s e chegada fora da janela da palavra.

**Hipótese a validar:** a faixa de 0,7 a 1,4 s por movimento não fecha com o limite de 8%/s quando o zoom passa de ~10%. Com a curva de mínimo solavanco (pico de velocidade 1,875 vez a média), 1,4 s comporta no máximo ~6% de zoom; 10-15% pedem 2,4-3,3 s. Ou o movimento longo é aceito, ou a aproximação grande vira duas etapas, ou o limite de zoom sobe.

Cenas também aceitam `camera` própria (entra já enquadrada na dissolução) e `plate_max` (a cena para nesse instante do plate, para não ler um trecho que o vídeo repete). `limpar` aceita `suave` (borda esfumada, px), `fade` (s) e casa a cor média do anel de 12 px em volta (`casar`, ligado por padrão).

## O que o render faz
Cada quadro: `cv2.warpAffine` em Lanczos com matriz em ponto flutuante (subpixel) sobre o quadro do plate lido por pipe; dissolução com a mesma curva; ffmpeg põe logo e `.ass` e codifica (H.264, CRF 17). Som: voz no nível da voz do vídeo, efeitos do vídeo recortados como a imagem, trilha em laço (o último 1 s se mistura com o começo, então o fim emenda no início sem silêncio), ducking pela voz e loudnorm em dois passos (-16 LUFS, -2 dBTP).

## Limites conhecidos
- Plate com vel diferente de 1 pula ou repete quadros (sem mistura); use perto de 1.
- Na cena `plate_fim` com rampa, o som do vídeo entra só no trecho final, na velocidade 1.
- `medir-short-camera.py` mede câmera por fluxo óptico do fundo; dissolução não conta como corte (veja o plano).
