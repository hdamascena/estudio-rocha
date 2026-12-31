# Lições: produtor-midia

Caderno de lições do produtor-midia. Uma linha por lição, com data. Leia antes de começar e acrescente a sua no fim. Decisão ou fala do usuário é regra, e entre duas dele vale a de data mais nova; o resto é para conferir.

- 2026-11-08: narração em tomada contínua, nunca frases geradas separadas e coladas com silêncio (entonação quebrada e buracos no meio da fala); a animação se ajusta ao tempo das palavras.
- 2026-11-29: não desacelere voz com `atempo` abaixo de 0,95 (soa arrastada); o ritmo vem do texto (frases curtas ou longas, reticências) e quem acompanha é a trilha.
- 2026-12-09: ao reaproveitar `narracao.json` antigo, confira o bloco `ajustes`: a linha antiga copiada vence o padrão novo da voz e sai robótica.
- 2026-12-14: antes de gravar áudio-fonte de voz clonada: 1 take de 1 a 2 min, microfone a 15 a 20 cm e 30 a 45° fora do eixo, ambiente sem eco, fala de conversa.
- 2026-12-14: trilha CC-BY externa acionou Content ID mesmo com crédito; para publicação em várias redes prefira trilha própria ou CC0 testada em upload privado.
- 2026-12-15: para o "s" sair limpo ou a palavra certa, use IPA entre barras em `"pronuncia"` no `narracao.json` (a legenda segue o roteiro).
- 2026-12-15: pausa pode passar do limite quando cai em fim de frase e tem sentido (0,8 a 1,2 s); no meio da frase, não.
- 2026-12-21: com continuidade entre tomadas a voz pode falar o começo da cena seguinte no fim; o `narracao.py` corta isso, confira o fim de cada cena.
- 2026-12-23: tomada curta demais (menos de 50 caracteres) quebra o ritmo; grave em texto corrido e corte as cenas na pausa.
- 2026-12-23: a pontuação enviada à voz sai da intenção: vírgula na ação contínua, pergunta e resposta na condição, "!" no convite.
- 2026-12-24: em vídeo longo, no máximo 2 ou 3 "!" e nenhuma maiúscula (medido: "!" sai 4 semitons mais agudo e 4 dB mais forte; maiúscula, 2 semitons e 3 dB).
- 2026-12-24: nunca mude o tom da voz clonada depois de gerada; acerte o tom no texto e escolhendo gravações.
