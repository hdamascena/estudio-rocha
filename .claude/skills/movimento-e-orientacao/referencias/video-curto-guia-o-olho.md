# Vídeo curto que guia o olho (câmera, loop e leitura sem esforço)

Vem de dois shorts reprovados porque o loop não foi seguido e a câmera tinha movimentos bruscos, que cansam o olho. Esta página junta (1) as regras de movimento do `SKILL.md` desta skill (1, 4, 5, 6 e 13), (2) as ideias de Steve Krug em "Não me faça pensar" (Don't Make Me Think), lidas aqui como princípios gerais de memória, sem trecho copiado, e (3) o que já se aprendeu em shorts. Vale para quem desenha o short (`animador`, `finalizador-animacao`, `editor`), para quem revisa (`revisor-video`) e para a conversa. Em vídeo gravado, corte e ritmo seguem o agente `editor`; as seções 3.2, 5 e os itens de corte da 6 são do animado.

Certeza: os princípios de Krug e as regras de movimento do `SKILL.md` são REGRA de casa; os números de câmera (velocidade, duração) e o limiar de loop são HIPÓTESE de conforto, para validar nos próximos shorts e na análise semanal (revisor mede, usuário confirma). Onde a página de um short diverge desta, vale esta.

**Hierarquia: esta página trata de FORMA e fica abaixo de `.claude/skills/roteirista/referencias/short-que-ensina.md`.** A forma serve à história: o corte de palavras de Krug só vale depois do piso de conteúdo (causa, demonstração e regra de bolso); "1 a 3 palavras por bloco" e "uma mensagem por vez" valem para gancho, carimbo e regra de bolso, não para a fala, cuja legenda segue `.claude/skills/direcao-de-video/referencias/legenda-de-short.md`.

## 1. A ideia que manda
O espectador não pensa para onde olhar. Em cada instante há UM foco, e o movimento (câmera, destaque, texto) leva o olho até ele antes de a voz falar dele. Tudo que compete com esse foco é ruído e sai.

## 2. Krug lido para o short

| Princípio de Krug | Regra de vídeo |
|---|---|
| Não me faça pensar | Cada quadro pausado se entende em 1 s. Gancho é afirmação clara, não charada. Um foco por vez. |
| As pessoas passam o olho, não leem (design de outdoor) | Gancho, carimbo e regra de bolso em letra grande (84 px ou mais, 1 a 7 palavras), destaque só na palavra-chave; a legenda da fala segue `.claude/skills/direcao-de-video/referencias/legenda-de-short.md`. |
| Hierarquia visual: o mais importante é o mais proeminente; o que se relaciona fica junto; tudo bem aninhado | O herói (quem faz a ação) é o maior e o de mais contraste; selo, gancho e legenda ficam sempre em faixas fixas, agrupados; chips ficam presos ao objeto que explicam (regra 13 da skill). |
| Corte o ruído | Gancho, carimbo e faixa final: reescreva até o essencial. Elemento decorativo que não conduz o olho sai. A narração não é cortada pela metade: o piso de conteúdo (causa, demonstração, regra de bolso) vem antes. |
| Siga as convenções; só invente onde ganha | Legenda na zona segura embaixo, selo da série e marca no mesmo canto do 1º ao último quadro, cartão final no mesmo molde em todos os shorts. |
| Teste do tronco: onde estou, o que é isto, quais as partes, o que faço | Em qualquer quadro pausado dá para dizer: de quem é (marca), qual é o assunto (selo e gancho), em que ponto estou (a palavra em destaque) e o que fazer agora (a pergunta final). |
| Escolhas sem esforço | A pergunta final tem resposta que se pensa em 2 s ("você já faz isso?"), sem decisão complexa. |
| Teste com poucas pessoas, cedo | Teste de 5 s: mostre só o 1º quadro (e a capa) por 3 s e pergunte "do que é este vídeo?". A conversa faz isso olhando os quadros antes de entregar; o usuário confirma na escuta. |

## 3. Câmera que guia o olho
1. **Um movimento por vez, sempre com início e fim suaves.** Curva ease-in-out (smoothstep ou `cubic-bezier(.4,0,.2,1)`). Zoom ou pan linear é proibido: parece solavanco.
2. **Dentro de uma cena a câmera é contínua.** Mudar o enquadramento de um mesmo plano é interpolar (zoom e pan), nunca cortar. Corte só quando muda a cena ou o assunto, e com o ponto de interesse no mesmo lugar da tela (corte casado). Dois cortes seguidos entre enquadramentos do mesmo plano contam como defeito.
3. **Conforto de velocidade** (HIPÓTESE): zoom até 8% por segundo; pan até 12% da largura do quadro por segundo; cada movimento dura de 0,7 a 1,4 s. Mais rápido que isso é brusco; mais lento que 2 s com legenda parada vira arrasto.
4. **A câmera antecipa.** Chega ao objeto de 0,2 a 0,4 s antes da palavra que o nomeia: o olho vai antes da voz. Nunca se mexe depois da palavra.
5. **Direção conta a hierarquia** (regra 4 da skill): aproximar leva ao detalhe, afastar volta à visão geral, pan da esquerda para a direita avança a ideia. O fim volta ao enquadramento do começo.
6. **Parada para ler.** Enquanto um bloco de legenda ou um carimbo novo é lido (cerca de 0,5 s a partir da entrada), a câmera fica parada ou quase (até 2% por segundo). O movimento acontece nos respiros entre blocos.
7. **Só transformação, sem tremer.** Zoom e pan por escala e translação com subpixel (expressões em ponto flutuante ou câmera animada no próprio HyperFrames); `zoompan` do ffmpeg com arredondamento por pixel treme e é proibido.
8. **Nada some e reaparece.** O que o espectador acompanha (X, lista, chip, selo) entra uma vez e fica até acabar a ideia. O plate nunca volta no tempo dentro de um plano.
9. **Margens e zona segura.** Texto e chips em múltiplos de 8; herói nos terços; nada importante abaixo de y 1260 nem em x > 900 abaixo de y 840 (botões das redes).

## 4. Loop (regra medida)
Short que acaba para o espectador recomeçar sem perceber segura mais.
- **L1. Último quadro igual ao primeiro.** Mesma imagem, mesma escala, mesmo enquadramento. `medir-short.py` dá `loop_semelhanca`: meta 90 ou mais (medido: 76 a 82 foi visto como falha).
- **L2. A última frase fecha o gancho.** A pergunta final retoma a ideia do começo ("QUEIMOU O ARROZ?" ... "qual foi a última panela que você queimou?") e a primeira fala funciona logo depois dela, sem apresentação nova.
- **L2b. Frase de emenda.** Para o loop ler como uma conversa sem fim, depois da regra de bolso vem uma frase curta de entonação aberta que se completa com a primeira fala ("Agora me diz:" + a pergunta do gancho); a regra não se repete e o quadro 1 já está na tela quando a frase de emenda começa. Trilha sem cauda e emenda de áudio no mesmo ponto do corte de imagem.
- **L3. O cartão final não troca de cena.** Vira faixa ou rótulo sobre o último plano ("MAIS NO CANAL"), e o último plano é o enquadramento do primeiro quadro. Nada de cena nova nos últimos 1,5 s.
- **L4. A câmera volta.** Os últimos 0,8 a 1,2 s devolvem a câmera, com a mesma curva (item 3.1), ao enquadramento do começo.
- **L5. O som emenda.** A trilha termina em fade que cai na mesma energia do começo, sem silêncio nos últimos 0,3 s e sem estalo; a voz da pergunta termina antes do último quarto de segundo.
- **L6. Escuta do corte do loop** vai ao usuário como ponto de escuta (o revisor não ouve).

## 5. Ritmo sem solavanco (ajuste da meta antiga de "10 mudanças por 10 s")
A meta antiga empurrava corte e pulo de enquadramento. Passa a valer:
- **Novidade de informação** (entra elemento, muda o destaque, nova palavra-chave): pelo menos uma a cada 2 s.
- **Cortes de cena:** no máximo um a cada 4 s, sempre casados.
- **Cortes de enquadramento dentro do mesmo plano:** zero (use câmera contínua).
- A "barra de carregamento" (rápido no começo, mais lento no detalhe, rápido no fim) vale para a velocidade das novidades, não para a câmera.

## 6. Checklist do revisor de short (somar ao de `revisor-video`)
- [ ] 1º quadro: legível em 1 s, herói e selo no lugar fixo, sem texto cortado, e passa no teste de 5 s?
- [ ] Câmera: existe algum corte entre enquadramentos do mesmo plano? Algum movimento linear, mais rápido que o conforto (3.3), ou durante a leitura de um bloco novo (3.6)?
- [ ] A câmera antecipa a palavra (3.4) e a direção conta a hierarquia (3.5)?
- [ ] Objetos acompanhados entram uma vez e ficam; o plate não volta no tempo?
- [ ] Loop: `loop_semelhanca` de 90 ou mais, última frase fecha o gancho, cartão sobre o último plano, câmera de volta, som emenda?
- [ ] Texto: no máximo uma mensagem por vez, 84 px ou mais, 1 a 3 palavras por bloco, destaque só na palavra-chave?
- [ ] Novidade a cada 2 s, e no máximo um corte de cena a cada 4 s?
- [ ] Ponto de escuta para o usuário: o corte do loop e as trocas de câmera.

## 7. Ferramenta
`ferramentas/derivar-short.py` corta por bloco de legenda; se o corte usar `zoompan` linear, os movimentos saem bruscos. Prefira câmera contínua (caminho com pontos-chave, curva ease-in-out e subpixel), cartão final como faixa, e meça com `python ferramentas/camera-suave.py checar` e `python ferramentas/medir-short.py` (`loop_semelhanca`).
