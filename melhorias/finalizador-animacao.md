# Lições: finalizador-animacao

Caderno de lições do finalizador-animacao. Uma linha por lição, com data. Leia antes de começar e acrescente a sua no fim. Decisão ou fala do usuário é regra, e entre duas dele vale a de data mais nova; o resto é para conferir.

Leia também `melhorias/animador.md`: as regras de movimento valem para os seus ajustes.

- 2026-11-30: tempo fixo de camada 2D é relativo ao início da cena, senão quebra quando as pausas encurtam.
- 2026-12-01: na lousa, texto ou tempo errado se mexe no `cenas.json` (o `em` de cada item é uma palavra da fala), não no HTML gerado.
- 2026-12-09: o corte nominal cai 1 quadro antes do real; meça pares por número de quadro (`select=eq(n,N)`), não por `-ss`.
- 2026-12-09: `filter: drop-shadow` faz o motor cair para screenshot e o render fica bem mais lento; meça o tempo antes de prometer prazo.
- 2026-12-15: projeto sem ambiência pode derrubar o `mix.cjs` ("amix inputs out of range"); confira a faixa A5 vazia.
- 2026-12-15: `checar-parado.py` marca tela final com `data-hold`: é esperado.
- 2026-12-27: texto branco em selo vermelho pede `#D62828` (cerca de 5:1), não `#FF3B3B` (cerca de 3,5:1).
