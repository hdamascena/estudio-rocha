# Lições: animador

Caderno de lições do animador. Uma linha por lição, com data. Leia antes de começar e acrescente a sua no fim. Decisão ou fala do usuário é regra, e entre duas dele vale a de data mais nova; o resto é para conferir.

- 2026-11-27: render do HyperFrames parado em "Waiting for another render to finish" é trava presa em `~/.cache/hyperframes/locks/render.lock`; confira o pid, e se for render antigo avise (matar processo é decisão do usuário) e renderize com `HYPERFRAMES_RENDER_LOCK=off`.
- 2026-11-27: várias cenas no mesmo `index.html` pedem `id` prefixado pela cena (`s2…`); id repetido faz o GSAP mover o elemento errado sem erro.
- 2026-11-27: se o render parar em "buildReady never resolved", o módulo da cena quebrou: abra o `index.html` num Chrome sem cabeça e leia o `pageerror` antes de mexer no código.
- 2026-12-01: com módulo quebrado o HyperFrames faz snapshot e render de quadros parados sem erro; rode `foto.mjs` com `FOTO_PILHA=1` antes do snapshot.
- 2026-12-01: comentário `//` no meio de linha com código depois engole o resto; comente na linha de cima e, depois de editar por script, rode `grep -n '[;)] // .*;'`.
- 2026-12-01: `<script type="module">` com top-level await funciona no render; espere `document.fonts.load` antes de medir texto.
- 2026-12-01: no `waitForFunction` use `!!window.__timelines.main` (a timeline do GSAP é "thenable" e a espera não termina).
- 2026-12-01: `tl.to` sobrepostos gravam o início no primeiro render e o seek erra; use uma trilha por articulação, função do tempo, partindo do valor atual.
- 2026-12-01: rig 2D tem ângulos horários (SVG): braço ou perna para a frente é `-dir*θ`, tronco é `+dir*θ`; fotografe toda pose nova antes de animar.
- 2026-12-01: movimento natural no 2D vem de curva de mínimo solavanco, 1 quadro de atraso por elo, pés cravados por IK e parado que nunca congela.
- 2026-12-01: arco de objeto que passa entre dois obstáculos se mede antes (fresta na ponta, no ápice e na descida); chip ou rótulo nunca no caminho do arco.
- 2026-12-01: deixa de som vai no quadro do contato calculado pelo palco, nunca ancorada numa palavra.
- 2026-12-07: rótulo sobre diagrama vai em âncora fixa por trecho, conferida por varredura quadro a quadro (texto x texto, objetos, zona segura); resolvedor que desliza faz o texto trocar de lugar.
- 2026-12-07: etiqueta que troca `textContent` troca o nó e some da varredura; recolha os nós a cada quadro e recorte as caixas pelos ancestrais com `overflow: hidden`.
- 2026-12-07: texto dentro de janela (line wipe) precisa de `white-space: nowrap` e medida de largura; elemento que entra com `immediateRender: false` precisa de `tl.set(..., 0)` com o estado inicial.
- 2026-12-07: reenquadrar para tirar texto da faixa de baixo empurra o resto para cima; calcule o ponto mais alto do que importa antes de escolher a escala.
- 2026-12-07: passos de personagem saem da cadência (andar ~2/s, trote 2,7 a 3,3/s) e a duração do deslocamento sai da velocidade máxima, não da média.
- 2026-12-08: short tirado de plate 16:9 usa câmera contínua por pontos-chave com mínimo solavanco e subpixel (`ferramentas/camera-suave.py`), nunca `zoompan` do ffmpeg.
- 2026-12-08: aproximar 10 a 15% dentro de 8%/s pede 2,4 a 3,3 s; 0,7 a 1,4 s só comporta cerca de 6%.
- 2026-12-08: loop com plate: a última cena termina no instante do 1º quadro em velocidade 1, o gancho volta nos últimos 0,3 s e a duração fecha em batidas inteiras da trilha.
- 2026-12-08: remendo de plate com quadro de referência lê a referência pelo mesmo decodificador (cv2 e ffmpeg convertem cor diferente), com borda esfumada de 8 a 10 px e fade.
- 2026-12-09: contato se mede no desenho, não no esqueleto: rasterize o personagem com cada parte numa cor chapada e ache o pixel mais à frente.
- 2026-12-09: loop com personagem 2D usa o mesmo rig no primeiro e no último plano (o micro-movimento depende do id); dois rigs iguais deram SSIM 0,9946, o mesmo rig 1,0.
- 2026-12-09: corte 2.5D para 3D casa quando as duas vistas usam a mesma conta de câmera e o último quadro termina nos números do primeiro quadro 3D.
- 2026-12-15: ache cada deixa pela palavra dentro da cena, nunca pelo número do bloco de legenda (regravar a voz renumera os blocos e as deixas quebram em silêncio).
- 2026-12-24: tracejado de trajetória é o caminho real, medido no mundo 3D (não em px de tela), ordenado por profundidade com os personagens e sem sombra no piso.
- 2026-12-24: edit na batida: desfoque por cópias se conta pelo que mais anda (alvo, objeto ou fundo), uma a cada 5 px; meça ritmo e clarões numa prévia de 216x384 a 60 qps antes do render.
- 2026-12-24: troca de expressão suave (`V.TROCA_ROSTO.dur = 0.2`) passa dos cortes com o mesmo personagem; confira o corte.
- 2026-12-25: animação feita de referência se confere lado a lado com ela (`python ferramentas/analisar-movimento.py --comparar`) e o gesto continua até o corpo assentar.
- 2026-12-25: rastro do olhar nos cortes: o assunto do plano novo começa onde o olho terminou (até 25% da largura, HIPÓTESE).
- 2026-12-29: legenda não para no meio da ideia e a pergunta final escrita fica mais de 1 s em opacidade cheia; confira na prévia, porque depois do render pede imagem nova.
