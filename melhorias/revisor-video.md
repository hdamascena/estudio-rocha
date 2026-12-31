# Lições: revisor-video

Caderno de lições do revisor-video. Uma linha por lição, com data. Leia antes de começar e acrescente a sua no fim. Decisão ou fala do usuário é regra, e entre duas dele vale a de data mais nova; o resto é para conferir.

- 2026-11-27: para achar fala escondida em efeito, transcreva o mix inteiro e compare com a narração; whisper só nos efeitos alucina frases.
- 2026-11-29: em short derivado, confira o que a imagem mostra sob cada frase e os 0,5 s iniciais de cada segmento (rótulo do plate ainda apagando).
- 2026-11-30: em troca de tela dividida para inteira, extraia quadros em +0,1, +0,2 e +0,3 s: divisória e bordas sobram 6 a 10 quadros.
- 2026-11-30: meça o pico depois do AAC (`ebur128=peak=true`); o arquivo pode passar de 0 dBFS mesmo com o master certo.
- 2026-11-30: legenda não atravessa corte (bloco termina em corte menos 0,02 s) nem termina em dois-pontos; contagem regressiva a 0,8 s por número.
- 2026-11-30: procure a palavra pelo texto exato, não por prefixo ("tocar" casa com "toca" e adianta o chip).
- 2026-12-07: leia todo texto miúdo da tela contra a fala, não só o rótulo principal.
- 2026-12-07: chip que entra durante um plano com zoom fixo pode nascer cortado; plate que volta no mesmo plano repete a ação.
- 2026-12-07: `medir-short.py` pode mostrar queda menor que a real; refaça a trilha ducada em separado e compare o momentâneo nas pausas curtas. No Windows rode com `PYTHONIOENCODING=utf-8`.
- 2026-12-08: remendo de plate deixa degrau de 3 a 5 níveis em fundo degradê; meça a média dos dois lados da borda e tire tira quadro a quadro na entrada.
- 2026-12-08: o parecer de cada rodada é gravado no projeto; na 3ª rodada a decisão sobe à coordenação, que pede só a conferência das linhas tocadas.
- 2026-12-09: refaça as contas de velocidade do roteiro de produção (variação ÷ duração; pico cerca de 1,5 vez a média) e confira se cada vista pedida existe no modelo.
- 2026-12-09: legenda esmaecida num quadro avulso pode ser o fade de saída; meça a opacidade quadro a quadro.
- 2026-12-09: meça o SSIM do loop no `final.mp4` montado, não no render mudo; meça a emenda de áudio em RMS de 20 ms (vala por fades curtos).
- 2026-12-09: `ebur128` imprime `M: nan` em silêncio digital; o leitor tem de aceitar `nan` ou as faixas desalinham.
- 2026-12-09: confira no script o ducking e o corte reais dos efeitos contra o relatório; peso por palavra-chave multiplica o corte.
- 2026-12-10: pico igual não é força igual: compare efeitos pelo M do evento e simule o celular (passa-alta 200 Hz), onde o grave some.
- 2026-12-10: stem de voz mono lê 3 dB abaixo do master estéreo.
- 2026-12-16: chiado se mede: centroide e razão 2-4/4-8 kHz do "s" (s limpo 7 a 9 kHz; chiado 3,5 a 5 kHz).
- 2026-12-21: cruze cada caixa de texto com a posição real do contato e dos objetos altos da cena, na geometria do motor.
- 2026-12-21: meça o salto do loop no `final.mp4` montado (10 ms cortados na montagem levaram o salto de 0,003 para 0,091) e os intervalos sem objeto na tela, que o `checar-parado.py` não acusa.
- 2026-12-24: som aprovado só por medida foi reprovado: conte os efeitos por 10 s e liste os que não dão informação.
- 2026-12-24: ao pedir zoom, meça o valor final, não um quadro do meio; procure todas as voltas de cena antes de listar.
