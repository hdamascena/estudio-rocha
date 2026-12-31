# Receitas de animação em código

Ideias tiradas de prompts públicos de vídeos animados em código (coleção `yihui-dev/awesome-opus5-5-videos`), reescritas para o studio: HyperFrames (HTML + GSAP), identidade de `marcas/<marca>/ficha.md`. Servem para o **jeito de montar e de mover**; o desenho, o texto e a música de cada vídeo original são dos autores e não se copiam. O link de cada receita leva ao original, para ver o resultado.

## Catálogo de referências (785 vídeos)

`catalogo-videos-codigo.md`, nesta pasta, lista os vídeos das coleções Opus 5.5 (`O-`) e Fable 5.5 (`F-`), por categoria, com o que é, a técnica e os links (post original, prompt, versão refeita ou vídeo direto). Use como banco de referências:
1. **Achar:** Grep no catálogo pelo tema ou técnica (`logo`, `mascot`, `chart`, `counter`, `caption`, `explain`, `gsap`, `threejs`). Escolha de 3 a 5, não mais.
2. **Ver:** abra o post ou o "refeito". Para estudar quadro a quadro (método de `referencias.md`: folhas de contato, cortes, tempos), baixe só os escolhidos para `projetos/<nome>/trabalho/referencias/`:
   `yt-dlp -o "projetos/<nome>/trabalho/referencias/<id>.%(ext)s" <link do post>`.
   Se o yt-dlp disser que não há vídeo no post, a página "refeito" (skillry.dev) tem o `original.mp4`; nos `F-`, o link "vídeo" já é o arquivo.
3. **Ler o prompt** (link "prompt"; nos `F-`, quando houver, no JSON da coleção) para entender a estrutura e o que foi pedido.
4. **Adaptar, não copiar:** a referência dá o jeito de mover, o ritmo e a estrutura; desenho, texto, música e marca vêm da ficha da marca. Nada de trecho de outro vídeo na peça publicada.
5. **Registrar** no projeto quais ids serviram de referência e o que foi aproveitado de cada um.

O catálogo é uma foto de uma data. As coleções crescem; para atualizar, gere de novo a partir dos `data/videos.json` dos dois repositórios.

## Regras que se repetem nos melhores prompts

1. **Tudo é função do tempo.** Cada quadro sai só de `t`: sem `setInterval`, sem `Math.random` solto (use semente), sem estado guardado entre quadros. No HyperFrames, isso é a timeline do GSAP com `lazy: false` (ver `.claude/skills/hyperframes/references/licoes-da-casa.md`).
2. **Molas em forma fechada.** Valor que muda de alvo várias vezes é a soma de uma mola por mudança; assim continua determinístico. Overshoot pequeno; "bouncy de desenho animado" só quando o tom pedir.
3. **Grade de batida.** Escolha o BPM da trilha (120 é o comum), comece num tempo forte e faça algo acontecer a cada batida nos primeiros compassos. Os efeitos de som entram no pico medido de cada batida.
4. **Uma ideia formal por cena** e transições que nascem de um elemento que já está na tela (a forma vira outra coisa; o ponto pula para o gráfico). Nada de corte ou fade aleatório.
5. **Prova antes do render:** um quadro parado por batida (ou por cena). Conserte texto apertado, palavra órfã, contraste baixo e elemento fora da grade, e só então renderize tudo.
6. **Loop limpo** quando for vinheta ou post que repete: o último quadro é igual ao primeiro, inclusive a posição e a velocidade do cursor.
7. **Texto dentro de forma que muda** tem máscara e tempo de entrada e saída próprios, senão os textos se sobrepõem. Troca de palavra: desfoque curto (~12 px, 0,15 s) ou rolagem vertical.
8. **Peça os dados em números, não adjetivos:** cores em hex, tempos em segundos, amortecimento da mola, tamanhos em pixels.
9. **Lista do que é proibido** no próprio briefing: brilho e partícula genéricos, gradiente em interface, easing elástico fora de lugar, tempo morto, cara de template.
10. **Desfoque de movimento:** quando o HyperFrames não der, renderize subquadros e misture (FFmpeg `tmix`); veja a margem de ruído em `.claude/skills/hyperframes/references/licoes-da-casa.md`.

## 1. Vinheta da marca (abertura ou fecho, 6–20 s)

Base: [techhalla](https://x.com/techhalla/status/2103411244468498547).
- Mensagem travada em 4–6 batidas curtas (1–4 palavras cada), na ordem; nada de slogan extra.
- Paleta da ficha, estrita (fundo, 2 cores de destaque, 1 cor de leitura); três papéis de fonte: título grande, apoio, rótulo pequeno.
- Arco: entrada forte de baixo com mola → frase trava numa grade → troca por máscara feita da própria palavra que sai → sequência rápida de apoio → logo/assinatura no centro → "respiração" (escala 1,000→1,012→1,000) e volta ao quadro inicial.
- Letras com mola por letra (posição, opacidade, desfoque), intervalo de 1/16 de nota. Câmera só com "punch-in" (1,0→1,08) e varridas no tempo da batida.
- Uso: abertura de série, fecho com patrocinadores, post de chamada.

## 2. Uma forma que vira tudo (loop de 10–15 s, quadrado)

Base: [twoclipping](https://x.com/twoclipping/status/2103273003555402193), [0xnicc0](https://x.com/0xnicc0/status/2107217691505516612), [flxrnc](https://x.com/flxrnc/status/2108242454105251921).
- Um único retângulo arredondado nunca sai da tela: largura, altura, raio, posição e cor são cadeias de molas. Ele vira, por exemplo: ícone do assunto → botão "inscreva-se" → barra de progresso → número → check → cartão com data e local → ícone de novo.
- Um personagem da marca pode ser o primeiro e o último estado ("o personagem se achata e vira o botão").
- Câmera assenta mais devagar que a forma (forma: amortecimento ~0,72, 0,35 s; câmera: ~1,0, 0,6 s). Cada estado ocupa ~50% do quadro.
- Contador que rola (ex.: "000 → 120 clientes") e texto digitado derivados do tempo.
- Uso: anúncio de vaga, inscrição aberta, lembrete de evento, post de "números do projeto".

## 3. O ponto que liga as cenas (dado ou resultado, ~15 s, 16:9 ou 9:16)

Base: [rossaxbt](https://x.com/rossaxbt/status/2107121188027707651).
- Um ponto na cor de destaque costura tudo: começa num elemento, vira o pingo de um "i", pula e desenha um gráfico de mola até um rótulo ("+22%"), cresce até encher a tela, volta a ser ponto e reaparece no cartão final.
- O gráfico é desenhado pela mesma função que move o ponto (o desenho e o movimento nunca discordam).
- Fecho: campo de pontinhos (meio-tom) que cresce e revela o cartão final.
- Uso: resultado para patrocinador e prestação de contas ("+40% de vendas", "3 prêmios"), relatório anual em vídeo. Números só da fonte oficial da marca.

## 4. Explicativo de 5 cenas (30 s)

Base: [alex-prompter](https://x.com/alex_prompter/status/2103499977632997524).
- Cenas fixas: o problema → o que fazemos → como funciona em 3 passos → uma prova (número ou depoimento) → nome e chamada.
- Texto grande, transições suaves, cores da ficha. Bom ponto de partida quando o pedido é curto e sem roteiro.
- Uso: apresentação de produto ou projeto, patrocinador, página do site.

## 5. Explicativo animado com personagem (até 60 s)

Base: [AstroTheWizard](https://x.com/AstroTheWizard/status/2103629247751618782).
- O assunto ganha personalidade: um personagem ou o próprio objeto do tema conduz o vídeo.
- Simule o real em vez de ilustrar: juros calculados de verdade, a receita na ordem e nas medidas reais, o produto em escala.
- Números reais com a incerteza dita; piadas visuais (onomatopeia, retorno de um gag) para segurar a atenção.
- Entrega completa: narração (`ferramentas/narracao.py`), legenda queimada (assiste-se sem som), trilha que muda por cena, efeito sincronizado a cada ação, mixagem com a música abaixo da voz.
- Ciclo de verificação: quadros parados de cada cena, transições quadro a quadro, áudio medido; só entrega o que assinaria.
- Uso: série de explicativos, tutoriais, material de ensino.

## 6. Linha do tempo (30–60 s)

Base: [RetropunkAI](https://x.com/RetropunkAI/status/2103237989065277590).
- Do começo mínimo ao hoje: a primeira cena é o esboço (a primeira mesa de trabalho, o primeiro cliente) e cada marco acrescenta uma camada ao mesmo desenho.
- Fotos reais da pasta da marca entram como "recortes" na linha (só com autorização de imagem); fecho com o próximo marco ("e em março...").
- Uso: aniversário do projeto, história da equipe, retrospectiva do ano.

## 7. Momento de conquista (celebração em 5 fases)

Base: [op7418](https://x.com/op7418/status/2103724883301814408).
- Fases obrigatórias: espera (objeto flutua e "pede" o toque) → subida de nível (pula, gira, aterrissa com achatamento, troca a cor do nível) → carga de ~1 s (treme cada vez mais, a luz vaza das frestas, partículas são sugadas, som sobe) → explosão (clarão radial ≤ 0,8 de intensidade, tremor de tela, ondas de choque em 3 traços, confete só no auge) → revelação (cartão sai em arco, assenta com overshoot, número rola).
- Cores por nível (ex.: bronze → prata → ouro) e luz sempre suave, sem bordas duras; o brilho fica atrás do protagonista, nunca na frente.
- Prova de quadros em cada fase: protagonista encoberto? estourado de branco? texto legível? algo ainda tremendo depois do fim?
- Uso: medalha, destaque do mês, meta de campanha batida, resultado em destaque.

## 8. Data comemorativa com um personagem (até 30 s)

Base: [eric_khun](https://x.com/eric_khun/status/2103112385380667455).
- O personagem é o protagonista e fica reconhecível em todos os planos (descreva as marcas dele: forma, cores, detalhes fixos, conforme a ficha da marca).
- Pesquise como a data é vivida de verdade na comunidade e mostre esses costumes, não o clichê.
- Cortes rápidos, zooms, estilo desenhado à mão; texto em português.
- Uso: Dia das Crianças, Natal, aniversário da cidade, datas do seu nicho.

## 9. Edit no ritmo da música (HIPÓTESE, 6 a 20 s, 9:16)

Base: um reel de referência estudado. Siga o mapa de batidas da ficha `biblioteca/visual/estilos/edit-na-batida/ficha.md`.
- **Batida primeiro:** meça o BPM da trilha e monte a lista de batidas antes de animar. As viradas fortes (golpe, troca de cenário, palavra forte) caem na batida, com erro de até 1 quadro.
- **Flutua e explode:** o salto quase para no ar por 1 a 1,5 s, com a câmera girando devagar; o golpe cai na batida, com movimento umas 5 a 10 vezes maior que o do voo.
- **Quadro de impacto:** silhueta em preto e branco com raios por 0,10 a 0,13 s; a cor volta lavada e assenta em cerca de 0,15 s. Só nos golpes principais, e nunca mais de três clarões em um segundo (WCAG 2.3.1).
- **Palavra no cenário:** 1 a 3 palavras em 3D, com reflexo no chão, atrás do protagonista; entra enorme e assenta em 0,10 a 0,15 s. Nunca sobre o rosto.
- **Troca de cenário por dentro da cena:** a poça onde o objeto bate, uma letra que vira janela ou o objeto que enche a tela.
- **Cor:** fundo em uma família de cores; protagonista e palavra forte na cor oposta.
- **Laço:** o último quadro repete a composição do primeiro.
- Uso: chamada de evento, abertura de temporada, divulgação de série ou produto. Não use em vídeo de ensino: atrapalha quem está aprendendo. Trilha só com licença.
