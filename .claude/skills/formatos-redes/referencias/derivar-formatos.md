# Um vídeo principal, vários formatos (camadas)

Todo vídeo principal animado sai com uma versão **sem escrita na tela**, para derivar short, reels, quadrado e outros formatos sem refazer a animação e sem recortar legenda e rótulo queimados.

## O que o vídeo principal entrega ao fechar
1. **Vídeo composto** (o que sobe no YouTube): `entrega/final.mp4`.
2. **Plate limpo**: a mesma animação e os mesmos tempos, sem legenda, logo, selo, rótulos, carimbos nem placar. No formato lousa, `node kit/lousa/build.mjs <pasta-do-episodio> --limpo` gera o projeto `animacao-limpo`. Em outra montagem, esconda por CSS as camadas de texto e marca, renderize só o trecho que o formato vai usar (`npx hyperframes render --start <s> --end <s>`; render curto, local, sem gasto de crédito) e volte o `index.html` ao normal.
3. **Faixas de áudio separadas** (`trabalho/audio/faixas`: voz, foley, sfx, ambiência, trilha), `midia/tempos.json` (tempo de cada palavra) e `legendas.srt`.
4. Lista dos rótulos e carimbos com tempo (ao derivar, vira `carimbos` do plano).

## Como derivar
`python ferramentas/derivar-short.py <plano.json>` (formato no cabeçalho do script): recorta o plate em quadrado 1080 com travelling e push-in, ou em plano aberto com faixas quando a cena é larga; refaz gancho, legenda e carimbos em ASS dentro da zona segura (x 60 a 1020, y 250 a 1490); mixa voz nova + foley e sfx recortados como a imagem + trilha e ambiência contínuas; normaliza a -16 LUFS com pico máximo de -2 dBFS. Saída: `.mp4`, `.srt` e `.ass` (texto editável). Fontes e cores vêm de `marcas/<marca>/tema.json`; o logo, do plano.

## Narração própria do short
Quando o gancho pede outra ordem de fala, gere a voz só do short (`python ferramentas/narracao.py` com um `narracao.json` de uma cena; voz paga gasta crédito, peça o sim do usuário no texto fechado). As deixas (carimbos, trocas de plano) vêm de `tempos.json` do short; troque a fala e só os tempos mudam. A imagem pode ser reordenada e ter a velocidade ajustada de 0,8x a 1,2x para casar com a fala nova.

## Limites conhecidos
- Plate sem rótulo: o que é conteúdo da lousa (cotas, diagramas) fica na imagem; só a cena sem lousa vira plate realmente neutro.
- Personagem fora do quadro no 16:9 continua cortado; só se resolve compondo a cena em vertical na própria animação (`--vertical` na lousa).
- Mudança de velocidade fora de 0,8x a 1,2x ou plano parado por mais de 3 s denuncia a emenda.
