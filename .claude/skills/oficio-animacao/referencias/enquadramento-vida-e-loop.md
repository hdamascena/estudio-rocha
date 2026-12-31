# Enquadramento, vida, congelamento e loop

Lições medidas num short animado aprovado. Valem para todo short animado vertical; em outro formato, adapte os números.

## 1. Aproveite o espaço (enquadramento)
- "A cena está pequena e distante" foi o primeiro defeito reprovado: cenário a 61% da largura e personagem com 5% da altura da tela. Meça antes de mostrar: cenário principal com 85% ou mais da largura útil e, em plano aberto, personagem com 230 px ou mais de altura (plano médio, 280 px ou mais).
- Ação importante dentro da zona segura: y de 250 a 1260. Abaixo de y 1260, e à direita (x acima de 900) abaixo de y 840, ficam os botões e a descrição das redes. Piso ou fundo sem ação nessa faixa é aceito; preencher só se parecer vazio ao usuário.
- Câmera acompanha a ação, não fica num plano só: aberto (gancho, causa), médio (a ação), aproximação no momento de tensão, e volta ao aberto no fim. Smoothstep, zoom de pico até 8%/s, pan até 12% da largura/s, cortes só nas palavras. Tabela de câmera no `estado.md` do trabalho.
- Cabeçalho e título compactos (selo 128 px de largura, título em y 250) para o cenário subir. Pílulas e legenda andam com a cena e nunca cobrem rosto (limite 15%) nem quem age.

## 2. Vida com contexto ("nada parado" não é 100%)
- Em toda a animação algum elemento se move. Pausa dramática pode ter todo mundo parado; nela ficam vivos câmera, fundo e comunicação.
- Durante explicação, personagem só faz "umas coisinhas" (respiração do tronco, troca de peso sem tirar o pé de apoio, cabeça acompanhando o objeto da cena com atraso); amplitude de cerca de 60% da de um corpo ativo, senão parece tremido. Personagem secundário só troca o peso.
- Comunicação e fundo com microanimação suave: título e rótulos com escala até 1,5%, selo com brilho até 5%, público e luz até 6% de brilho, faixa decorativa com 1 grau. Nada de flash (WCAG 2.3.1: até 3 por segundo).
- Objeto que "espera no ar" não fica parado: entra de fora da cena em movimento contínuo.

## 3. Congelamento só no momento certo da história
- Congela-se imediatamente ANTES de uma consequência que a história vai revelar (suspense, como a pausa antes do resultado), por no máximo cerca de 1,9 s.
- Nunca durante a fala que monta a cena ou carrega a informação, e nunca durante a explicação. Antes de congelar, pergunte: o que o espectador espera que aconteça em seguida? Se não há consequência a revelar, não congele.
- Quem congela: só quem agiu e o objeto da ação (ou todos, se o roteiro pedir pausa total). Câmera, público, luz, números do chão e pílulas continuam mudando; nunca mais de 1,0 s sem nenhum elemento mudando.

## 4. Loop perfeito de verdade
- Todo ciclo periódico (respiração, público, luz, flutuação de título) tem período que divide a duração do vídeo (último quadro = N−1 quadros do tempo; ex.: 1291/30 s) e fase 0 no primeiro e no último quadro.
- Elemento que entra na cena continua através da emenda: o último quadro é o quadro anterior ao primeiro, com a mesma trajetória e velocidade. SSIM do último contra o primeiro de 0,999 ou mais.
- Frase de emenda: a última fala completa a primeira (`video-curto-guia-o-olho.md`, L2b) e aparece escrita na legenda, porque quem assiste sem som perderia a ligação.

## 5. Checagens baratas antes de mostrar (nenhuma é render completo)
Um script do projeto que confira os eventos nas palavras, zona segura, pílulas, legenda, vida e loop; `python ferramentas/edicao/checar-parado.py --max-parado 2.0` em rascunhos curtos de 540x960 a 15 fps (0 trechos fora das pausas planejadas); SSIM do primeiro contra o último quadro; `python ferramentas/medir-short.py` e `npx hyperframes check` só no mp4 final (os avisos de texto sob cartão opaco são falsos positivos conhecidos).

## 6. Armadilhas
- Um comentário `//` no meio da linha escondeu os títulos depois do primeiro quadro: confira cada título e legenda nas folhas, não só o primeiro quadro.
- Ações repetidas faladas uma por cena saíram truncadas na voz; frase única ("Mistura, e mistura, e mistura...") soa natural e os eventos caem nas palavras.
- Decisão do agente fora do roteiro vai para a lista de decisões abertas do storyboard, com recomendação, para o usuário aprovar.
