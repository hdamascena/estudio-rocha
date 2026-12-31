# Lições: sonoplasta

Caderno de lições do sonoplasta. Uma linha por lição, com data. Leia antes de começar e acrescente a sua no fim. Decisão ou fala do usuário é regra, e entre duas dele vale a de data mais nova; o resto é para conferir.

- 2026-11-27: `loudnorm` linear cai em dinâmico se o LRA medido passar do alvo; use LRA=20 nas duas passadas quando há trilha e respiros.
- 2026-11-27: o `alimiter` do master atrasa a saída (2 ms, 95 amostras); corte o início (`atrim`) ou use `apad` antes, para o mix bater com as faixas.
- 2026-11-27: `sidechaincompress` satura (razão 2 a 12 reduz quase o mesmo); ajuste pelo limiar e meça por banda em janela de fala.
- 2026-11-27: faixas A1 a A6 saem no ganho do master e a voz limitada na própria faixa, senão a soma não bate com o mix.
- 2026-11-27: prévia pública de biblioteca pode vir com marca falada por cima do som; transcreva antes (concatene com 1,5 s de silêncio e passe o array decodificado pelo ffmpeg ao whisper).
- 2026-11-27: a regra de repetição vale por arquivo, não por banco (bancos dividem arquivos); erro e apito pedem 5 ou mais distintos.
- 2026-11-30: ducking que fechou sem buraco nem bombeamento: `DUCK_T=0.012 DUCK_R=8 DUCK_REL=400 TRILHA_G=-1.5`; liberação de 700 ms abre buraco nas pausas, 250 ms oscila na fala.
- 2026-11-30: antes de medir, confira que o mix usa a trilha certa (`SOM_TRILHA`); medida com trilha antiga enganou uma rodada.
- 2026-11-30: whisper acusa palavra falsa em som tonal ("you", "bye-bye"); se o som é de voz ou boca, reprove.
- 2026-11-30: limitador sozinho não leva short a -16 LUFS; use compressor leve (limiar 0,35, razão 2,5) mais `loudnorm` de dois passos e `-ar 48000` (o loudnorm sobe para 96 kHz).
- 2026-12-08: `sidechaincompress` e `amix` podem zerar 80 a 250 ms no fim, variando entre execuções: 1 s de sobra por faixa, `atrim=end_sample=N` e conferir o fim do som depois do mux.
- 2026-12-09: `sidechaincompress` zera a trilha quando a chave (voz) fica em silêncio digital e corta ~0,1 s do fim; dê à chave ruído de -80 dBFS e pré-roll circular.
- 2026-12-09: trilha gerada não tem tempo fixo (a fase da grade oscila ±25 ms); meça o compasso real e emende só em múltiplo par, conferindo a volta do fim ao começo.
- 2026-12-09: `ebur128=framelog=verbose` só imprime momentâneo com `-v verbose`.
- 2026-12-09: ambiência no master cerca de 6 dB abaixo de -36,5 LUFS, passa-alta 150 Hz e passa-baixa 6 kHz.
- 2026-12-09: efeito real em CC0: Openverse sem login (`license=cc0&source=freesound`, sem `category`); recorte 0,42 s no onset mantém a cauda; correlação entre eventos abaixo de 0,6 (acima são clones).
- 2026-12-09: `-ac 2` num stem mono tira 3 dB na leitura.
- 2026-12-09: momentâneo de efeito curto (25 ms) engana (cai 24 dB do pico); avalie pelo pico e pelo M.
- 2026-12-10: golpe recortado de outro esporte soa fraco; monte por camadas (estalo, corpo, objeto pesado, sopro) e simule o celular.
- 2026-12-10: pop afinado grave vira baque; use pops com centroide de 1 kHz ou mais.
- 2026-12-24: confira o desvio do impacto no stem: um recorte pode atrasar o golpe centenas de ms.
- 2026-12-24: trilha em laço: trecho contínuo de 16 batidas rodado em 8, a volta é a própria gravação e o único corte onde a música esvazia; prévia toca o laço 3 vezes.
- 2026-12-24: ache a queda da trilha (o compasso sem bumbo) e ponha o golpe nela.
- 2026-12-27: short em loop: som com o número exato de amostras do vídeo (quadros ÷ 30 × 48000), últimas 960 amostras fundidas em cosseno, salto medido no `final.mp4` em AAC (aceite até ~0,007).
