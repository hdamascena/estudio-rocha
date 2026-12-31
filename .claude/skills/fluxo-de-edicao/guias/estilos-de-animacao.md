# Estilos de animação (cardápio de looks)

Fonte: repositório `deenukhan/animation-styles` (MIT, 39 estilos feitos só em código com Remotion, sem modelo de imagem nem de vídeo). Aqui entra o que serve ao animador: o **cardápio de looks**, o **método** e as **regras de conteúdo**. O código deles é Remotion (React); o nosso é HyperFrames, então o look se refaz em SVG, CSS, canvas ou Three.js, não se copia. Ficha completa de cada estilo, quando precisar do código de referência: `https://github.com/deenukhan/animation-styles/blob/main/src/catalog.ts` (o `file` de cada linha aponta o desenho).

## Quando usar
- Peça nova que pede um **look** (vinheta, explicativo, dado, data comemorativa, quiz): escolha um estilo abaixo antes de desenhar, em vez de repetir o look padrão. Dois vídeos seguidos da mesma série não usam o mesmo estilo sem motivo.
- Short de quiz e explicativo para público adulto ou equipe: estilos de "tela e ciência" e "quadro" leem como explicação. Para criança: "papel", "desenho" e "cartoon".
- Personagem fixo de uma série não muda de look: estilo diferente só vale para peça sem ele ou para cena de apoio (quadro, lousa, abertura).

## Cardápio
| Família | Estilo (como é) | Bom para |
|---|---|---|
| Quadro | whiteboard (mão de marcador, linha preta, cor só no fim) · chalkboard (giz colorido em quadro verde-escuro com moldura) · notepad (caneta azul e vermelha em caderno pautado) · blueprint (traço branco em azul técnico, grade, cotas, legenda de projeto) | plano, estratégia, passo a passo, planta |
| Desenho e pintura | lápis grafite (linha tremida, sombra suave, "de dois em dois quadros") · urban sketch (nanquim + aquarela) · giz de cera · aquarela (manchas úmidas) · linha única (um traço branco contínuo em cor chapada) · cel com "boil" (contorno que vibra a cada poucos quadros) | abertura, história, depoimento |
| Cartoon | flat vector (formas lisas, sem contorno) · anime cel anos 80 (sombra dura, pôr do sol, cidade) · stick figure (boneco de palitos sob uma lâmpada) | gesto simples, regra, tutorial |
| Papel e fantoche | colagem recortada (borda rasgada, sombra) · papel cortado vermelho (rendado) · pop-up de livro (cartão em camadas que se levanta) · teatro de sombras (silhueta com furos, luz atrás) | datas comemorativas, apresentação da equipe |
| Gravura e ofício | xilogravura (relevo preto e branco) · gravura em linhas finas · pôster serigrafia (camadas de tinta, raios, registro levemente torto) · ukiyo-e (cor chapada, contorno de nanquim) · art déco (ouro sobre azul-petróleo) · vitral | cartaz de evento, conquista |
| Gráfico e explicativo | Memphis (padrões berrantes, piso xadrez) · sticker explainer (adesivos com borda branca que "pulam" com palavra) · diagrama de matemática (giz sobre azul-marinho: ângulos, pontos, trajetória pontilhada, gráfico) | ciência e finanças: trajetórias, ângulos, gráficos |
| Aparência 3D | low-poly (ilha facetada) · peças de brinquedo de encaixe (genérico, nunca citar marca) · produto de vidro (refração, brilho) · massinha (stop-motion, impressão digital) · lidar (nuvem de pontos azul e dourada) | massinha para criança; lidar para "ver o movimento" |
| Eras do cinema | filme mudo (P&B, grão, cintilação, riscos, cartela de texto) · cinejornal sépia dos anos 40 (faixa de manchete inclinada) | retrospectiva, história de uma marca |
| Tela e ciência | pixel art de RPG (sprites, passo "de dois em dois", caixa de diálogo) · microscópio (visão circular) · holograma HUD ciano (wireframe, leituras, medidor) · placa de circuito (fluxo por trilhas de cobre) | quiz, produto, painel de dados |
| Abstrato | movimento líquido (formas lustrosas que esticam e assentam) · abstrato generativo (milhares de traços num campo de fluxo) | fundo, transição, vinheta |

## Método que vale copiar
1. **Uma história fixa, vários looks.** O tempo da história (entra, prepara, ação, resultado, sai, depois) fica num arquivo só; o look fica noutro. Trocar de estilo é trocar só o desenho. Serve para refazer o mesmo vídeo em outro look sem refazer a coreografia (pedido típico: "agora em pixel art").
2. **Formas primeiro.** Faça num arquivo único os objetos da cena (ator, recipiente, o que flui, o que sobe) como caminhos SVG; todo look importa dele.
3. **Movimento conforme o material:** em feito à mão (lápis, papel, massinha, pixel) quantize o quadro (`Math.floor(f/2)*2`, dois ou três); em digital (vetor, hologram, líquido) mova liso; filme tem cintilação.
4. **Determinístico:** sem `Math.random` nem relógio; semente por quadro ou índice. Ids de filtro e de clipPath únicos.
5. **Conferência antes de entregar:** renderize 6 quadros (início, meio, fim de cada batida), olhe todos e corrija em duas ou três passadas. O look tem de ser reconhecível em um quadro parado; dois estilos não podem parecer a mesma coisa recolorida; nada cortado na borda; o líquido ou o objeto ficam por dentro do que deveriam; texto legível e dentro do quadro.

## Regras de conteúdo (somam-se às da marca)
- Sem marca, logo, produto, pessoa real, emissora ou canal na tela; nada de nome registrado ("brinquedo de encaixe", nunca o nome da marca).
- Sem mapa, fronteira ou bandeira reais; sem imitar um filme, jogo, abertura ou personagem conhecido (estilo ou gênero pode, obra específica não).
- Sem dado inventado (estatística, preço, data, citação). Estilo de dado só plota os valores da própria cena.
- Texto na tela só em estilo tipográfico (cartela, manchete, caixa de diálogo, HUD), curto e sobre a história.
