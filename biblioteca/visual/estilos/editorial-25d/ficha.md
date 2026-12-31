# Estilo: Editorial 2.5D
Estado: em estudo · Marca: a do projeto

## Técnica
2.5D (camadas SVG em profundidade com paralaxe) · motor: SVG + GSAP no HyperFrames · reaproveita `kit/lousa/visual/rig.mjs`, `animacoes.mjs` (com a skill `estrutura-corporal-2d` e o `build.mjs`) e `objetos.mjs`. Custo baixo; executável pelo `animador` e ajustável pelo `finalizador-animacao`.

## Paleta (padrão, até a ficha da marca dizer outra coisa)
| Papel | Hex | Uso |
|---|---|---|
| fundo (parede) | `#DCE4EA` / `#C4D2DC` | fundo claro iluminado por janelas altas |
| luz (feixes) | `#FFF6DF` (opacidade 14%) | diagonais suaves entrando pelas janelas |
| área de ação (chão) | cor quente da marca, com área externa em cor fria | chapada, com linhas claras se o lugar pedir |
| personagens | duas cores da marca (principal e detalhe) | sem número, nome ou marca de terceiro |
| destaque | cor viva da marca; `#FFC629` (medida ou dica) | foco da ação e leitura |

Tons neutros no cenário (por exemplo `#6E8399`) servem só para não brigar com os personagens nem com o texto.

## Contorno e sombra
Contorno `#0B1230`, `2.4 px` a 1920 nos personagens e objetos, `1.6 px` no cenário (por fora, sem recortar a silhueta interna). Sombra em 2 tons (luz do alto à esquerda, ~35°) mais sombra de contato no chão (`#0B1230` a 22% de opacidade, elipse achatada sob os pés). Sem textura pesada; leve gradiente de luz nas janelas.

## Materiais
Cel-shading limpo (2 tons: cor base e sombra dura em curva orgânica) em personagens e objetos. Cenário chapado com variação tonal por profundidade (fundo menos saturado que o primeiro plano). Sem brilho especular exagerado.

## Personagens e expressões
Proporção natural de `6,0 a 6,5` cabeças de altura conforme a idade aparente, com silhuetas variadas (ombros, cintura, rosto), mantendo os ids do `rig.mjs`. Expressões: neutra, atenta, feliz, tentando, surpresa, fala e `reacaoCalma` no erro (nunca riso de quem erra).

## Cenários
O lugar do assunto (cozinha, oficina, escritório, ginásio, rua) em 4 camadas SVG independentes para paralaxe:
1. `camada-fundo` (velocidade 0,45x): parede, janelas e feixes de luz.
2. `camada-meio` (velocidade 0,65x): móveis, estantes, degraus em tom suave.
3. `camada-chao` (velocidade 1,0x): a área de ação e as linhas.
4. `camada-elenco` (velocidade 1,0x): personagens, objetos, sombras de chão e setas no chão.

Terço superior reservado para títulos (em 16:9) ou faixa segura central (em 9:16, `y` útil dentro da zona segura).

## Câmera
Planos: aberto (lugar e personagens), médio (dupla ou gesto de corpo inteiro) e fechado (reação ou mãos). Movimentos suaves e contínuos conforme `video-curto-guia-o-olho.md`:
- Empurrão de foco: curva **Pico suave** (`.695, 0, .29, 1`), `0,8 a 1,3 s`, velocidade máxima `8%/s`.
- Pan lateral acompanhando o que se move: curva **Geo All Day** (`.37, 0, .33, .98`), chegando `0,2 a 0,4 s` antes da palavra-chave.
- Parada total durante a leitura de uma regra de bolso; em short, retorno suave ao enquadramento inicial para o loop.

## Ritmo de corte
Plano médio de `4 a 7 s` em vídeo longo, `2,5 a 4 s` de novidade visual em short (sem corte seco no mesmo plano: prefira movimento de câmera ou destaque). Transições: corte seco só em troca de cena; wipe limpo em transições rápidas. O corte cai na virada da frase ou no instante da ação.

## Movimento
Animação determinística em 30 qps com curva `mj` (mínimo solavanco) de `kit/lousa/visual/animacoes.mjs`. Sobreposição de articulações (`V.gesto` com atraso de 1 a 3 quadros entre quadril, ombro, cotovelo e mão). Gesto técnico segue a referência real do `estudo.md` e a `estrutura-corporal-2d` (pés cravados por IK, sem deslize).

## O que não copiar
Números nas camisas, nomes, marcas de fabricante, pessoas reais ou menores identificáveis.

## Prova
`prova.webp` (a criar na primeira vez): personagens, objeto do tema, lugar em perspectiva com luz natural e espaço livre no terço superior. Depois, um render curto no HyperFrames.
