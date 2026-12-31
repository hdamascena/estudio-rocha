# Short que estoura: o método (vertical até 60 s, YouTube Shorts e Reels)

> **Atenção:** o que vale para short educativo está em `.claude/skills/roteirista/referencias/short-que-ensina.md` (fonte única); esta página perde em qualquer choque. Os números abaixo vêm de UM canal (desenho de Roblox) e são HIPÓTESE: ritmo de 10 mudanças por 10 s, "zoom brusco" como mudança, rosto grande em 1/3 do tempo e "movimento de câmera não fazia diferença" ficam revogados para o short de lousa e de palco (câmera suave, uma novidade de informação a cada 2 s, herói a partir de 30% da altura). O ritmo de 10 também está revogado para o vídeo gravado. Fica a ideia de história: pergunta no título, escalada e virada, fecho que emenda.

Fonte: vídeo "Criei um Canal Dark com o Claude: 390 Mil Views em 48 Horas", de Matheus Celtic (YouTube, 15/11/2026), estudado em 28/11/2026. Os números abaixo são de um canal só: são régua de partida, não lei. O que vale é medir o seu contra o vídeo que estourou no seu nicho.

Resumo do caso: os três primeiros vídeos travaram em ~1.850 views. O YouTube mostra o short a um grupo pequeno e só amplia se o grupo assiste em vez de deslizar. Depois de quatro mudanças medidas (ritmo, rosto, primeiro quadro, som) e de trocar o pedido de inscrição por um pedido de comentário no fim, os vídeos seguintes fizeram de 72 mil a 211 mil views. Ele mudou várias coisas ao mesmo tempo (inclusive a voz e a duração), então não dá para saber o peso de cada uma.

## Os 8 passos

1. **Ache o vídeo que fez muitas vezes o tamanho do canal.** Views ÷ inscritos alto (no caso, 3,6 mi num canal de 232 mil = 15×) quer dizer que quem puxa é o formato, não a base. Ferramenta: `python ferramentas/achar-outliers.py @canal ...`.
2. **Copie a estrutura, nunca o vídeo.** A pergunta do gancho, a escalada e a virada se aproveitam. A história, as piadas, os personagens e o desenho são seus, com a cara da marca. Não baixe nem reuse imagem ou áudio de outro canal.
3. **Uma linha de montagem que se repete:** ideia → roteiro aprovado → lista de planos (o que aparece, quanto dura, em qual palavra entra) → animação ou corte → voz e som → medição → título, descrição e texto do Instagram. Aqui isso é a `coordenacao-video` com o kit.
4. **Abra a curva de retenção e ache o degrau.** Queda brusca (no caso, de 72% para 30% em 2 s) tem um culpado no segundo exato. No caso era o pedido de inscrição no meio do vídeo.
5. **Meça o seu contra o que estourou, com a mesma régua:** `python ferramentas/medir-short.py meu.mp4 --ref estourou.mp4`.
6. **Nada de "se inscreva" no meio.** No fim, peça um comentário de uma palavra, dentro da história (o personagem digita a palavra, o narrador pede para comentar). E emende o último quadro no primeiro, para o vídeo recomeçar sem a pessoa perceber.
7. **48 horas depois, leia três números** (YouTube Studio → Shorts → análise):
   - *Assistiram (vs. deslizaram)*: a regra de quem vive de short é passar de 80%. Baixo = o começo é o problema.
   - *Porcentagem média assistida e curva*: compare com os seus shorts de duração parecida. Caiu = volte à curva e ache o degrau. Não divida os segundos médios pela duração: eles contam só as visualizações engajadas.
   - *Ação*: curtidas, comentários, inscrições vindas do vídeo. Os dois primeiros bons e views paradas = falta dar à pessoa algo para fazer.
8. **Poste o mesmo arquivo no Reels.** Não custa vídeo novo. No caso, 10 Reels somaram mais de 140 mil views, e um deles foi melhor no Instagram que no YouTube.

## As quatro medidas (o que separava os vídeos que travaram dos que estouraram)

| Medida | O que travou | O que estourou | Alvo de partida |
|---|---|---|---|
| Ritmo: algo novo na tela (corte, zoom brusco, troca de expressão) | 4 a cada 10 s | 13 a cada 10 s | sem meta (gravado: `.claude/agents/editor.md`; animado: `short-que-ensina.md`, seção 7) |
| Rosto grande na tela | 0% do tempo | até 1/3 do tempo (no refeito, quase metade) | 1/3 do tempo ou mais |
| Primeiro quadro | personagem inteiro em 1/5 da altura | rosto em quase metade da altura | cabeça em ~40% da altura |
| Som entre as falas | caía de 10 a 16 dB (buraco) | quase não caía (música e efeito sempre) | queda de 10 dB ou mais é ponto de escuta, não alvo |

O que **não** fazia diferença: fluidez (os dois a 60 fps), animação da mão, movimento de câmera. A qualidade da animação não era o problema.

## Roteiro que funcionou

- A **pergunta é o título e a primeira frase** ("E se a sua mãe começasse a jogar Roblox?").
- **Escalada em 5 degraus** (dia 1 a dia 5), cada um mais absurdo que o anterior. Três era pouco.
- **Virada no fim** (quem pede Robux agora é a mãe) e piada que faz rir quem tem 10 e quem tem 40 anos.
- **Fala curta de personagem** entre os degraus.
- **Fim:** pedido de comentário de uma palavra, ligado à história ("Comenta mãe para mandar Robux pra ela"), e emenda com o primeiro quadro.

## No studio

- **Papel do Short no YouTube:** a partir de 01/02/2027 a receita de Shorts exige 10 milhões de views qualificadas de Shorts a cada 90 dias; abaixo disso o canal segue no programa e ganha só do vídeo longo (support.google.com/youtube/answer/12843009). Para canal pequeno, o Short é vitrine: leva ao vídeo longo. Quando couber, o fim aponta para o longo (o link em Short não é clicável).
- **Variação:** a linha de montagem repete o processo, não o vídeo. A regra de conteúdo repetitivo do YouTube (support.google.com/youtube/answer/1311392) pega canal com molde quase idêntico; mesma abertura e encerramento são permitidos se o miolo muda. Em cada short mude o gancho, o tema, o cenário e a escalada; confira contra os três últimos antes de entregar. Varie o tipo de pergunta final (palpite, escolha, desafio) e use formatos diferentes de título e de miniatura.
- **Ação do fim no Instagram:** o Instagram diz pesar tempo assistido, curtidas e envios por alcance (Mosseri, jan/2025). Onde comentário não vale, o pedido de ação pode ser "manda para alguém".
- **Público infantil:** no YouTube, vídeo marcado como "conteúdo para crianças" fica **sem comentários**. Nesses vídeos, o fim pede outra ação: tentar em casa, mostrar a alguém, assistir de novo. Confira na ficha da marca como o canal está marcado.
- **Menores na tela:** a regra de `imagem-de-menores` e as autorizações da marca valem antes de qualquer rosto em close.
- **Vídeo gravado (editor):** o ritmo segue `.claude/agents/editor.md`; rosto em close é o normal em vídeo de fala.
- **Ritmo do gravado, medir nas 3 próximas peças (HIPÓTESE):** com 48 h ou mais no ar, anote quantos ficaram para assistir, a porcentagem média assistida e a maior queda da curva depois dos 3 primeiros segundos (o segundo e o que estava na tela), ao lado dos cortes a cada 10 s que o editor informou. Se em 2 de 3 a queda cair em trecho parado e sem informação nova, encurte esse trecho; se cair logo depois de um corte, corte menos; se nenhum dos dois, deixe o ritmo e trabalhe o gancho. Três peças não provam um número ideal.
- **Animado (animador):** close no rosto do personagem em pelo menos 1/3 do tempo, cabeça grande já no primeiro quadro e troca de expressão como mudança de ritmo. Corpo inteiro só quando o movimento é o assunto.
- **Vídeo longo que ensina:** o objetivo é ensinar, não viralizar. Use o método nos **cortes** que o divulgam e nos conteúdos de rede.
- **Custo:** medição, achar referência e Reels não custam nada (ferramentas locais). Voz paga só no texto fechado.
