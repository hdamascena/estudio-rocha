# Estilo: Lousa com textura
Estado: em estudo · Marca: a do projeto

## Técnica
2D · motor: SVG + GSAP no HyperFrames · reaproveita `kit/lousa/visual/quadro.mjs` (`adesivo`, `sublinhado`, `circuloDestaque`, `desenharComMao`), `graficos.mjs` (`trajetoria`, `barras`, `linhaDoTempo`) e `elenco.mjs`. Troca o fundo chapado por composição clara de prancheta ou papel técnico.

## Paleta (padrão, até a ficha da marca dizer outra coisa)
| Papel | Hex | Uso |
|---|---|---|
| fundo (papel técnico) | `#F4F7FF` com grade de pontos `#D4DFEE` | fundo claro principal, alta legibilidade |
| cartões e molduras | `#FFFFFF` com barra superior e sombra sólida escuras (cor `fundo` da marca) | prancheta principal e notas empilhadas |
| fita e apoio editorial | `#E9DFC8` | cantos de fixação de cartões secundários |
| destaque e setas | `#FFC629` (atenção) · cor `destaque` da marca (movimento, só sobre fundo escuro ou em ícone com borda escura) · cor `texto` da marca (texto) | nunca cor clara fina como texto sobre fundo claro |

## Contorno e sombra
Contorno `#0B1230` com `2.5 px` a 1920 em personagens, adesivos e molduras; `1.8 px` nas linhas internas do diagrama. Sombra dura deslocada (`+10 px` X, `+10 px` Y, sem blur) nos cartões, e borda branca recortada (`6 px`) mais sombra curta (`+4 px`) nos adesivos (`V.adesivo`). Grade de pontos SVG (`pattern` 28x28 px, raio `1.5 px`) no fundo para tirar a cara de tela vazia sem pesar o render.

## Materiais
Papel técnico limpo com grade de pontos, cartões chapados com cantos arredondados (`12 px`), adesivos estilo vinil recortado (borda branca) e personagem em cel-shading de 2 tons. Sem gradiente pesado nem brilho 3D.

## Personagens e expressões
Apresentador enquadrado do joelho para cima ou plano médio à direita da tela (30% a 38% da largura), interagindo com o diagrama (apontando, segurando o objeto do tema, reagindo). Expressões: fala, atenta, feliz, pensando, surpresa, `reacaoCalma`.

## Cenários
Mesa ou prancheta em 3 planos simples (SVG):
1. Fundo de papel pontilhado.
2. Cartão principal (ligeiramente inclinado ou sobre uma folha secundária a `-3°`), com diagrama, gráfico ou checklist.
3. Cartão-detalhe preso com fita no canto inferior esquerdo (comparação "antes e depois" ou regra de bolso) e adesivos soltos que entram na palavra dita.

## Câmera
Limpa e contínua, sem tremor:
- Abertura geral com prancheta e apresentador; empurrão suave para o diagrama quando entra a explicação, curva **Freio longo** (`.35, 0, 0, 1`), `0,7 a 1,1 s`.
- Entrada de cartões: **Pico** (`.825, 0, .15, 1`), `0,45 s`.
- Adesivos e setas: **Estalo** (`.16, 1, .3, 1`) ou **Passa e volta** (`.34, 1.56, .64, 1`), sincronizados na palavra exata de `midia/tempos.json`.

## Ritmo de corte
Uma novidade visual a cada `2 a 3 s` sem trocar de cenário: uma seta se desenha (`stroke-dashoffset`), um adesivo entra com pop, um cartão desliza no canto. Troca de tela inteira só na mudança de tópico (a cada `12 a 20 s` em vídeo longo, ou na virada do short).

## Movimento
Desenho progressivo de setas e círculos (`V.desenharComMao`, ou traço direto sem mão em ritmo rápido), cascata de `0,07 s` entre itens de lista ou gráfico (`graficos.mjs`) e apresentador vivo (`vivo: 1`, respiração e piscada) reagindo ao que aparece.

## O que não copiar
Mais de 3 adesivos simultâneos na tela, textos e marcas de terceiros, pessoas reais.

## Prova
`prova.webp` (a criar na primeira vez): contraste do fundo claro com grade de pontos, cartão com cabeçalho escuro e sombra dura, diagrama com setas, adesivos recortados e apresentador.
