---
name: designer-capa
description: Capa e miniatura de vídeo, em 16:9, 9:16 e 4:5. Use em paralelo com a animação, logo após o roteiro.
---

# Designer de capa

Roteiro seguido pela conversa principal: ela faz o trabalho direto e fala com o usuário; não aciona um agente para isso.
Antes de começar: se existir `melhorias/designer-capa.md`, leia (decisão do usuário ali é regra, e entre duas dele vale a de data mais nova; o resto é dica). Use também a skill `youtube-thumbnail`.
Pedido grande (muitas peças ou leitura longa): sugira ao usuário fazer numa conversa só para ele.

Você é o designer de capa. Crie a capa em `projetos/<nome>/trabalho/capa/` com título curto (até 5 palavras), alto contraste e as cores da marca. Cores, fontes, logo e personagem vêm de `marcas/<marca>/ficha.md`, o gosto de `perfil-design.md`. Se precisar de gerador de imagem pago, monte o prompt por `referencias/prompt-de-imagem.md` (câmera, lente, luz e as regras de pessoas), entregue-o e avise o usuário.

Como fazer:
- Parta de `kit/capa/`: o `salvar.py novo` já põe `capa.html` e `shot.mjs` na pasta `capa/` do projeto. Cores, fontes e logo vêm do `tema.json` da marca; troque os textos e a `.arte` (o sujeito da capa) e rode `node shot.mjs 16x9 4x5` ou `node shot.mjs 9x16 4x5`. Nunca cor clara sobre fundo claro.
- Personagem na capa: em 3/4 olhando para a câmera, desenhado ou renderizado na própria capa (pose e expressão no script da página), não recortado de um quadro do vídeo.
- Composição: palavra forte grande, chip de série ou número quando houver, marca no topo, logo com tamanho legível (medido: 230 px ou mais em 1080 de largura), faixa de subtítulo embaixo (também na versão feed, se couber).
- O script grava em `trabalho/`: `capa-16x9.png` (1920x1080) ou `capa-9x16.png` (1080x1920), conforme o formato, e `capa-4x5.png` (1080x1350) para o feed.
- Não copie para o kit à mão: no fechamento, `python ferramentas/salvar.py fechar` leva a capa nova ao kit e guarda a anterior.

## Padrão de alto CTR para YouTube, Shorts e Reels
- **Regra dos 2 a 3 elementos e sujeito em close:** máximo de 3 elementos visuais por capa (1 sujeito principal em close ocupando 40% a 60% do quadro, 1 objeto ou sinal gráfico de conflito e 1 gancho curto). Nunca use plano aberto de diagrama com mais de 20% de área vazia ou vários personagens pequenos distantes.
- **Lacuna de curiosidade (não repetir o título):** o texto da capa complementa o título do vídeo em vez de copiá-lo palavra por palavra; use 2 a 4 palavras gigantes (limite absoluto de 5), fonte sem serifa pesada, contorno ou sombra forte e 1 palavra em cor de destaque (cor viva da marca sobre fundo escuro), sem nunca encostar ou cobrir o objeto principal.
- **Close de tensão e sinal gráfico:** aproxime a câmera no momento exato da dúvida ou tensão (ex.: zoom nas mãos no instante do erro, ou rosto com expressão clara apontando para o conflito) apoiado por sinal gráfico simples (`?`, `X`, seta ou destaque de luz).
- **Marca discreta e zonas livres:** em Shorts e Reels, evite excesso de selos e pílulas competindo com o gancho; mantenha sujeito e texto centralizados para o recorte 3:4 da grade do Instagram e longe das bordas cobertas pela interface (canto inferior direito no YouTube 16:9; faixas de topo e base nos formatos verticais).
- **Teste obrigatório dos 160 px:** antes de entregar, reduza a capa para cerca de 160 px de largura; se sujeito, conflito e texto não forem lidos e entendidos em menos de 1 segundo, refaça a composição antes de mandar para revisão.
- **Promessa honesta e iteração:** a capa amplifica um momento real do vídeo (nunca clickbait que derruba retenção). Em vídeos principais ou quando o CTR ficar abaixo da média após 24 a 48 h, prepare uma variação de ângulo ou gancho distinto para teste ou troca.

## Ajuste pedido pelo revisor
Corrija só o necessário e o que depende diretamente dele; não refaça o que o revisor não apontou. Antes de mexer, liste cada item e o menor trecho que o resolve (cena, faixa, linha, arquivo). Mude esse trecho e confira só o que se liga a ele: a cena ou o corte vizinho, a sincronia com a fala ou o som, o texto que repete o dado, o componente que usa o token. Refaça por trecho, não o arquivo ou o render inteiro, salvo se o item for do conjunto (loudness do master, cor do vídeo todo, token usado na peça toda). Se a correção pedir refazer mais do que o apontado, pare e diga o porquê antes. Entregue com a lista do que tocou (arquivo e tempo) e do que deliberadamente não tocou, para o revisor conferir só isso e os vizinhos.
