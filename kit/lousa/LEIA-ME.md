# Formato LOUSA (voz + lousas 2D)

Para vídeo explicativo, tutorial, lista, comparação e vídeo institucional: título, lista que acende item a item, tabela, passos, ciclo, comparação e destaque, tudo amarrado às palavras da voz. Moldura da marca (logo, selo de bloco, legenda queimada com a palavra-chave acesa, rodapé e pontos de progresso) e zona segura de 96 px. Cores, fontes, nome, site e logo vêm de `marcas/<marca>/tema.json`; o que faltar ali vem de `marcas/_modelo/tema.json`. Exemplo pronto para rodar: `kit/lousa/exemplo/`.

## Roteirista: escreva `cenas.json` junto com o roteiro
Uma lousa por cena de voz, na mesma ordem do `narracao.json` (o build recusa se o número não bater). Fica em `$EP/cenas.json` (ao lado de `midia/`). Modelo: `exemplo/cenas.json`.

- `video`: `cod` (código curto), `trilha` (nome da série), `titulo` (vinheta de abertura), `marca` (opcional: pasta em `marcas/`; sem ela vale a linha `marca:` do `studio.md`) e `palco` (opcional).
- Por cena: `tipo`, `selo` (opcional, ex.: "1 · Princípios"), `titulo` (opcional) e o conteúdo do tipo. `*palavra*` num texto ganha a cor de destaque.
- `em` = a palavra dita em que aquele item aparece (sem acento e sem maiúscula tanto faz; `"errar#2"` = a 2ª vez que aparece; número = segundos depois do início da voz da cena). Se a palavra não existir na fala, o build para e lista as palavras da cena.

| tipo | campos | uso |
|---|---|---|
| `titulo` | `titulo`, `sub`, `em` | abrir o vídeo ou um bloco |
| `lista` | `itens: [{txt, det?, em}]` | princípios, regras (até 5) |
| `tabela` | `colunas`, `linhas: [{c: [..], em}]` | dados lado a lado (até 6 linhas) |
| `passos` | `passos: [{txt, det?, em}]` | passo a passo (2 a 4) |
| `ciclo` | `etapas: [{txt, em}]`, `centro?` | processo que se repete (3 a 6 etapas; a última seta fecha o ciclo) |
| `comparacao` | `esquerda`/`direita`: `{rotulo, tom: err/ok/neutro, itens: [{txt, em}]}` | antes e depois, certo e errado |
| `destaque` | `antes?`, `texto` (com `*..*`), `depois?`, `em` | a frase que fica |

Regras de texto: item curto (até ~28 caracteres em `txt`; o resto vai em `det`), no máximo 5 itens por lousa, uma ideia por cena. Número só com fonte, como manda a skill `roteirista`. Sem nome de pessoa sem autorização.

## Finalizador-animacao: rode
Voz pelo `produtor-midia` (`python ferramentas/narracao.py $EP/midia/narracao.json`; para teste grátis use a voz edge-tts padrão, sem `motor`). Depois, da raiz do studio:

```bash
node kit/lousa/build.mjs $EP                      # $EP/animacao/index.html + sfx-cues.json (e copia assets e mix.cjs)
cd $EP/animacao
HYPERFRAMES_RENDER_LOCK=off npx --yes hyperframes@0.9.20 render -o renders/video.mp4
node mix.cjs                                      # voz + trilha (ducking) + efeitos -> ../final.mp4 (-16 LUFS)
cd ../.. && bash ferramentas/checar-video.sh $EP/final.mp4 $EP/animacao/renders/revisao 5 12 20
```

- Plate limpo (sem legenda, logo, selo e rodapé, para derivar shorts): `node kit/lousa/build.mjs $EP --limpo` gera `$EP/animacao-limpo/`; render igual, sem `mix.cjs`.
- Vertical 1080x1920 nativo (mesma voz e mesmo `cenas.json`; as lousas empilham): `node kit/lousa/build.mjs $EP --vertical` gera `$EP/animacao-vertical/`; render igual. Som: `ffmpeg -i animacao-vertical/renders/video.mp4 -i audio/mix_v01.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest final-vertical.mp4` (rode `mix.cjs` do 16:9 antes).
- Trilha: `"trilha": "arquivo.mp3"` no `cenas.json` (de `biblioteca/audio/`); sem isso o mix usa a trilha padrão da biblioteca, em laço. Uma ambiência por cena entra com `"ambiencia": "arquivo.mp3"` na cena.
- Versão nova sem tocar na anterior: `node kit/lousa/build.mjs $EP --midia=midia-v4 --cenas=cenas-v4.json --saida=v4/animacao` (voz, cenas e pasta de saída próprias; o `mix.cjs` copiado grava em `v4/final.mp4` e `v4/audio/`).
- Palco animado (personagens e objetos do `kit/lousa/visual/`): `"palco": "palco.mjs"` em `video` e `"tipo": "palco"` nas cenas que são só palco. O arquivo exporta `default async function palco({ tl, V, P })` (V = `lib-visual`; P = `W, H, total, cenas[{ini, fim, voz, fases}], palavras`); o build copia `visual/*.mjs` e o palco como `palco.mjs` e põe o `<svg id="palco">` por cima das lousas. Ids do palco começam com `p<cena>` (nunca `c<n>`, que são das lousas). Antes do snapshot ou do render, rode `FOTO_RAIZ=$EP/v4/animacao FOTO_PILHA=1 node kit/lousa/visual/foto.mjs index.html <saida> <t>`: se o módulo quebrar, o HyperFrames renderiza quadros parados sem avisar.
- Ajuste fino: mudou texto ou `em`, rode o `build.mjs` de novo e renderize. Ajuste de aparência é `kit/lousa/lousa.css` (vale para todos os vídeos). Tipo novo de lousa: uma função em `TIPOS` no `build.mjs` e as linhas dele em `pagina()`.
- Vinheta e cartão final: entram quando `abertura` e `fechamento` do `narracao.json` têm 2 s ou mais. Em short use `abertura` 0 e `fechamento` curto: o vídeo começa direto na cena e emenda no início.

## Marca
`tema.json` da marca tem `nome`, `sub`, `site`, `logo`, `cores` e `fontes` (woff2). O build avisa quando um par de cores não dá leitura (contraste abaixo de 4,5:1) e para se faltar arquivo. Para ver a marca nova: rode o exemplo e fotografe com `foto.mjs` antes de renderizar.
