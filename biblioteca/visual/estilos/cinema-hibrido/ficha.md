# Estilo: Cinema híbrido
Estado: em estudo · Marca: a do projeto

## Técnica
2D sobre 3D (personagem ou objeto 2D cel-shaded em SVG/HTML sobre fundo de ambiente renderizado em Three.js ou camada 2.5D iluminada) · motor: Three.js + SVG/GSAP no HyperFrames · o `animador` faz o plate de fundo, integra o 2D, o rim light em CSS/SVG (`drop-shadow`), o rastro e a tipografia. Indicado para aberturas de vídeo longo, histórias de impacto e público adulto.

## Paleta (padrão, até a ficha da marca dizer outra coisa)
| Papel | Hex | Uso |
|---|---|---|
| fundo escuro | cor `fundo` da marca → um tom acima (ex.: `#14171C` → `#262C36`) | atmosfera escura com alto contraste para título e luz |
| feixes de holofote | `#B8DFFF` (opacidade 8% a 18%, `mix-blend-mode: screen`) | iluminação volumétrica vindo do alto |
| chão ou palco iluminado | cor quente da marca | ponto de cor que ancora o chão |
| rim light e rastro | cor `destaque` da marca | separa o protagonista do fundo escuro |
| títulos | `#E2EAFF` no terço esquerdo | foco imediato e leitura limpa |

## Contorno e sombra
Contorno `#0B1230` (`2.2 px` a 1920) no 2D, combinado com luz de recorte (`filter: drop-shadow(0 0 10px rgba(0,175,255,0.45))` mais filete interno de `2 px` nas bordas voltadas para o holofote). Sombra em 2 tons mais contrastada no protagonista. Fundo levemente desfocado (`blur(2px)` em CSS ou DOF leve no plate 3D) para destacar o primeiro plano.

## Materiais
Fundo fosco com névoa suave (`FogExp2` no Three.js ou gradiente radial em SVG), chão com leve reflexo dos holofotes, protagonista em cel-shading limpo com rim light e rastro translúcido no objeto em movimento.

## Personagens e expressões
Protagonista em plano médio ou plano aberto dinâmico (um instante de ação ou de concentração), ocupando os dois terços da direita (em 16:9) ou o centro-inferior (em 9:16). Proporção natural (cerca de 6,5 cabeças). Expressões focadas: atenta, tentando, feliz, surpresa, sem caricatura infantil.

## Cenários
Ambiente escuro em perspectiva:
1. Fundo escuro com estrutura do teto, holofotes e feixes de luz em cone.
2. Segundo plano (público, prateleiras, prédios) com leve desfoque.
3. Chão em perspectiva oblíqua com o objeto central iluminado.
4. Vinheta lateral esquerda na cor do fundo (gradiente de 0% a 95% de opacidade) para os títulos e dados.

## Câmera
Movimento amplo e controlado:
- Travelling lento ou aproximação contínua: curva **Pico suave** (`.695, 0, .29, 1`), `1,2 a 2,5 s`, sem cortes nervosos.
- Momento de impacto: micro-punch de `4%` de escala com curva **Pico** (`.825, 0, .15, 1`) e desaceleração suave.
- Em 16:9, terço esquerdo limpo para tipografia; em 9:16, terço superior escuro para o gancho.

## Ritmo de corte
Planos com respiro (`3,5 a 6 s`) em aberturas e narrativas; aceleração só em sequências de montagem (`1,5 a 2,5 s`) acompanhando a batida da trilha. Transições: corte seco na batida, fade curto (`0,3 s`) ou passagem de feixe de luz (`screen`).

## Movimento
Ação com antecipação clara (contramovimento antes do salto ou do gesto), rastro curvo em SVG (`stroke-dashoffset` com gradiente) acompanhando a trajetória do objeto, e partículas leves de luz no ar em velocidade lenta.

## O que não copiar
Fundo tão escuro que o protagonista suma (mantenha rim light ou feixe de luz atrás do ombro), brilho neon exagerado fora da paleta, textos, números e marcas de terceiros, rostos de pessoas reais.

## Prova
`prova.webp` (a criar na primeira vez): protagonista 2D com rim light, objeto com arco de movimento, chão em perspectiva sob holofotes e área negativa limpa para o título.
