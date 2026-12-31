# Kit de vídeo

Ponto de partida de todo vídeo novo. Não copie de projeto antigo: melhorou algo que serve para os próximos, traga para cá.

| Pasta | O que é |
|---|---|
| `lousa/` | Vídeo narrado com lousas 2D (título, lista, tabela, passos, ciclo, comparação, destaque) e personagens desenhados. Guia: `lousa/LEIA-ME.md`; exemplo pronto para rodar: `lousa/exemplo/` |
| `som/` | `mix.cjs`: voz, trilha com ducking, efeitos e ambiência, no volume de publicação. O `build.mjs` da lousa copia para o projeto |
| `capa/` | `capa.html` e `shot.mjs`: capa em 16:9, 9:16 e 4:5 com as cores, as fontes e o logo da marca |
| `templates-hyperframes/` | Moldes para vídeo gravado com tela e câmera |

## Vídeo novo
```bash
EP=projetos/meu-video
python ferramentas/salvar.py novo $EP                              # cria trabalho/ e entrega/ e copia a capa
# escreva $EP/trabalho/roteiro.md, midia/narracao.json e cenas.json (skill roteirista)
python ferramentas/checar-roteiro.py $EP/trabalho
python ferramentas/narracao.py $EP/trabalho/midia/narracao.json    # voz grátis por padrão
node kit/lousa/build.mjs $EP/trabalho
cd $EP/trabalho/animacao && npx --yes hyperframes@0.9.20 render -o renders/video.mp4 && node mix.cjs
```
A saída é `$EP/trabalho/final.mp4`. Confira com `bash ferramentas/checar-video.sh`.

## Vídeo aprovado
`python ferramentas/salvar.py fechar $EP` leva a capa melhorada para o kit, guarda a versão anterior em `kit/.old/`, põe sons novos na biblioteca sem duplicar e aponta o vídeo em `kit/REFERENCIA.md`, que passa a ser a régua do próximo. Melhoria da lousa se faz direto em `kit/lousa/`, porque o build lê de lá.
