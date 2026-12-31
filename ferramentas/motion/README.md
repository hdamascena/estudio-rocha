# Movimento para vídeo

Rode a partir da raiz do studio. Não há chamada a modelo externo, instalação automática, CDN ou envio de conteúdo. O projeto gerado traz cópias locais dos dois módulos e do GSAP já presente no kit. Projetos antigos continuam na versão que receberam.

## Escolha rápida

Abra catalogo.html no navegador para percorrer os exemplos. Para reaproveitar num projeto existente, use o módulo motion.js com a timeline da cena. Para compor um bloco novo, copie exemplo.json para trabalho, adapte marca, textos, tempos e dados. Use somente material aprovado. Na produção, consulte a ficha da marca e o roteiro aprovado antes de animar. Os dados de laboratório são fictícios.

```powershell
node ferramentas/motion/preparar.cjs ferramentas/motion/exemplo.json trabalho-demo-01 9x16
python -B ferramentas/motion/revisao.py trabalho-demo-01/plano.json
npx --no-install hyperframes check trabalho-demo-01 --json
```

Troque trabalho-demo-01 por uma pasta nova em projetos/<nome>/trabalho/. Para vídeo longo use 16x9. O gerador não altera a fonte nem uma saída existente. Aceita plano.json gerado como entrada para outra proporção, recalculando eventos de origem motion-v1. Use o executável HyperFrames já instalado se o npx local não o encontrar. Inspecione a prévia e os avisos antes de renderizar. O bloco é visual, sem trilha ou locução embutidas.

## Contrato do plano

- duration em segundos, fps do vídeo, brand da ficha e colors com fundo, texto e destaque em hexadecimal. Cenas contíguas de pelo menos um segundo. Na primeira cena informe hook. Em todas informe subject, title, style, transition, start, end e kind. motion lista instantes absolutos de ações importantes para o revisor. hold verdadeiro marca pausa deliberada.
- Modelos fluxo, cartao e produto usam items com até quatro textos curtos. barras recebe também values não negativos. contador usa value. mapa recebe route com coordenadas relativas à tela. Para diagramas e gráficos, use kit/lousa/visual/graficos.mjs. Use kit/lousa para vídeos sincronizadas com a narração.
- Estilos subir, aproximar, lateral, impacto, girar e suave. Transições cortina, iris, deslizar e fundir. Evite uma troca de efeito sem motivo didático. A validação de tamanho acusa blocos que precisam ser divididos. Confira também a zona segura no formato de destino.
- camera recebe quadros com at, x, y, z. Centro normalizado entre 0 e 1, zoom a partir de 1. A duração se ajusta à distância e à razão do zoom, com opção duration. Evite sobreposição. Um id em uma marca de câmera produz uma deixa de zoom. Para acompanhar um objeto, use seus centros nas marcas de câmera. O título permanece fora da camada transformada.
- route usa t, x e y em ordem crescente. arc curva o segmento e ease suaviza deslocamentos de interface. Marque o ponto de contato com id único e type hit, land, net, zoom, pop ou click. O som usa a mesma coordenada e o mesmo instante do movimento. speed é estimada pela distância entre marcas. size controla altura sonora. Ambos usam 0 a 1. sound falso silencia. Para outras ações use events no plano com id, type, t, x, size e speed.

## Biblioteca para a timeline existente

Carregue motion.js local após o GSAP. Use wrappers exclusivos para transforms e uma única timeline pausada registrada no HyperFrames. Não anime o mesmo atributo por dois motores. O catálogo contém exemplos executáveis.

```js
const M = MotionEmpresa
const camera = M.camera(palco, [{at:1,x:.62,y:.48,z:1.35}], [rotulo])
const escrita = M.ink(textoSVG, guiasSVG, 32)
M.mount(tl, duracao, camera, M.segment(.3, 1.7, escrita),
  M.segment(2, .6, M.draw(setas)), M.segment(3, .4, M.enter(cartao,'subir')))
```

ink revela uma fonte real usando traços SVG guiados à mão. Ajuste guias e largura para a palavra e fonte locais. Não infere automaticamente a ordem de escrita de alfabetos arbitrários. draw mede os caminhos na montagem. Para contadores e barras use M.counter e M.bars. M.route devolve sample para mount e events para o plano. Não injete chamadas de rede ou fontes remotas. Textura de filme é opcional em demonstrações comerciais, seguindo o tratamento de mídia do HyperFrames, nunca sobre textos pequenos.

## Som e edição

Primeiro gere o arquivo de voz e deixas pelo build habitual. O mix.cjs é copiado pelo build para a pasta animacao/, e os bancos de som ficam em biblioteca/audio/bancos.json. Exemplo a partir da raiz, ajustando os caminhos ao trabalho aprovado.

```powershell
python -B ferramentas/motion/som.py bloco/plano.json animacao/sfx-cues.json animacao/motion.json
node animacao/mix.cjs animacao/renders/video.mp4 animacao/motion.json
python -B ferramentas/motion/som.py bloco/plano.json animacao/motion.json --relatorio audio/relatorio-som.json --master final.mp4
python -B ferramentas/motion/cortes.py palavras.json --duracao 90 --fps 30 --midia bruto.mp4 --retomadas -o proposta-v1.json
```

A mixagem escreve final.mp4, prévias e faixas no trabalho, como antes. Execute em versão nova. O plano de som precisa usar a duração e os tempos absolutos do vídeo completo. Deixas manuais de mesma família dentro de um quadro têm prioridade. Omitir o segundo argumento de mix.cjs mantém o fluxo legado. som.py retorna 1 com avisos e 2 para entrada inválida. Confira com escuta e veja se o som compete com a fala.

Cortes usa palavras com w/s/e ou text/start/end. Sem mídia só marca pausas. Com FFmpeg, exige silêncio no áudio para propor aparos. A opção --retomadas procura frases consecutivas literalmente repetidas. A proposta é revisável, preserve repetições intencionais e valide com ferramentas/edicao/auditar-cortes.py antes de aplicar.

## Revisão e custo

```powershell
python -B ferramentas/motion/revisao.py plano.json --anterior ultimo.json --anterior penultimo.json --anterior terceiro.json --video final.mp4
python -B ferramentas/motion/revisao.py --video final.mp4 --cortes 67.2 71.733
```

Comece pelo plano sem vídeo. Compare até três planos anteriores da mesma marca, do mais recente ao mais antigo. Guarde o plano normalizado junto dos materiais de revisão antes de encerrar o trabalho. O relatório sinaliza campos idênticos, repetições consecutivas, lacunas e ações não marcadas. Sem histórico, emita a limitação. A leitura opcional de MP4 de FPS constante compara pares de quadros dos cortes indicados, reduzidos a 512 px no maior eixo. Não mede anatomia nem intenção. Confirme os alertas e confira rosto, contato, legendas, loop, voz e trilha. Mantenha checar-video.sh e medir-short-camera.py. A triagem não concede aprovação ou liberação de publicação.

## Testes reproduzíveis

```powershell
python -B -m unittest discover -s ferramentas/motion -v
node ferramentas/motion/test_plano.cjs
node ferramentas/motion/test_visual.cjs
```

Use Node moderno, Python 3.10+, FFmpeg e FFprobe existentes. OpenCV e NumPy só para vídeo. Chrome e playwright-core só para regressão visual. Se necessário, forneça MOTION_PLAYWRIGHT com o caminho do módulo local já instalado para os dois testes Node. MOTION_LEGACY aponta opcionalmente para a versão anterior confiável do mix.cjs para comparar PCM. Verifique testes pulados. Referências técnicas e limites em FONTES.md.
