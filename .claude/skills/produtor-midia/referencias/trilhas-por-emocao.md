# Trilhas grátis por emoção: onde buscar e como usar

Pesquisa na web feita depois de uma trilha própria soar como suspense (tom menor, 339 Hz de brilho). **Licença muda, e a regra vale a da página da faixa no dia do download**: confira antes de usar e guarde o crédito. Itens marcados *(conferir)* não ficaram confirmados na pesquisa. Fontes no fim.

## Onde buscar (grátis)
| Fonte | Filtro por emoção | Licença e crédito | Risco e observações |
|---|---|---|---|
| **Biblioteca de Áudio do YouTube** (YouTube Studio > Biblioteca de áudio) | Sim: gênero, **humor**, artista, duração e atribuição | Padrão: sem crédito (filtro "Atribuição não obrigatória"). Faixas CC BY pedem crédito na descrição (a página copia o texto). | O YouTube diz que só o que sai dali é conhecido como seguro de direitos autorais. Uso fora do YouTube (Reels, TikTok): *(conferir)*. É a primeira escolha para vídeo do canal. |
| **Pixabay Music** | Filtros de gênero e clima no site *(conferir os nomes)* | Licença Pixabay: uso comercial, sem crédito; não pode revender a faixa. | O próprio FAQ avisa que algumas faixas podem gerar reivindicação do Content ID; mostrar a licença resolve. Sem garantia prévia. |
| **Incompetech** (Kevin MacLeod) | Busca por clima/sensação *(conferir o filtro)* | CC BY: crédito obrigatório com a linha pedida pelo site ("título, Kevin MacLeod (incompetech.com), CC BY 4.0"). Sem crédito, só pagando licença. | Muito usado: risco maior de reivindicação por repetição. |
| **Mixkit** | Categorias de clima (existe página "calm" com 130 faixas; lista completa *(conferir)*) | Licença Mixkit: web, podcast e anúncio, sem crédito; sem TV, rádio, jogos, CD. Alguns itens têm licença restrita: ler a página de cada um. | Confira a licença na página da faixa. |
| **Uppbeat** (plano grátis) | Sim, por clima e gênero | Crédito obrigatório na descrição; poucas baixas por mês (cerca de 3, *conferir*); só canal próprio. | Sem lista de segurança (safelist) no grátis. |
| **Jamendo e Freesound via Openverse** (`.claude/skills/openverse-sfx/scripts/sfx_search.py`) | Só por busca de texto; o clima se mede | CC0, CC BY ou domínio público; CC BY exige crédito. | A busca acha pouca coisa (poucas faixas por consulta). |
| **Free Music Archive** | Não confirmado | A licença varia por faixa. | Ler cada faixa antes de monetizar. |

## Do clima à música (termos para o filtro, em inglês)
| Momento do vídeo | Emoção desejada | Termos de busca | Alvo medido (`ferramentas/medir-trilha.py`) |
|---|---|---|---|
| Abertura e gancho | alegre, curiosa, energia leve | Happy, Bright, Uplifting, Playful | maior, 105 a 125 BPM, brilho 1,5 a 3 kHz |
| Explicação (miolo do vídeo) | leve e constante, não disputa com a voz | Calm, Relaxed, Light, Positive, Acoustic | maior, 90 a 115 BPM, brilho 1 a 2 kHz, sem solo na faixa da voz |
| Desafio, exercício, mão na massa | motivação, brincadeira | Energetic, Upbeat, Fun | maior, 110 a 130 BPM |
| Acerto, resultado, conquista | celebração curta | Triumphant, Inspirational (trecho curto) | cortes de 3 a 6 s |
| Melhores momentos (TikTok, Reels) | hype urbano | Hype, Hip hop, Funk, Energetic | 100 a 140 BPM, grave marcado |
| Aftermovie e depoimento | emoção, orgulho | Inspirational, Emotional, Cinematic | maior ou menor suave; nunca tensão |
| Institucional, produto, patrocínio | confiança, sobriedade | Corporate, Confident, Motivational | 90 a 110 BPM, sem solo |
| **Evitar em explicativo** | suspense, tensão, mistério | Dark, Suspense, Tense, Mysterious | tom menor + brilho abaixo de 600 Hz |

## Harmonia com a voz (teoria musical)
Ache o tom e o ritmo da voz do narrador (`python ferramentas/medir-voz.py voz.mp3 --json medidas.json`: nota, faixa, sílabas por segundo, pausas, frases) e escolha trilha que harmonize.

**Exemplo medido (uma voz):** nota ré (D3, mediana 150 Hz; faixa de 100 a 225 Hz), 5,4 sílabas por segundo, 2,5 palavras por segundo, frase média de 1,3 s, pausa média de 0,47 s. Meça a sua; os números abaixo são desse exemplo.

**Como a trilha harmoniza**
1. **Tom:** a nota da voz deve ser grau estável da escala da trilha: tônica ou quinta (melhor), terça (bom). Para voz em ré: **ré maior, sol maior** (ré é a quinta), **si menor** (ré é a terça), ré menor e sol menor. Para essa voz, evite lá menor: ré vira quarto grau, instável. Tom menor e brilho baixo também leem como suspense.
2. **Ritmo:** um acento por pulso. Com 5,4 sílabas por segundo e cerca de 2,7 sílabas por acento, o pulso é de **120 BPM**; a frase de 1,3 a 2 s cabe em um compasso 4/4 de 110 a 125 BPM. Narração mais lenta (calma, acolhedora) pede trilha mais lenta (65 a 105 BPM). Ajuste fino com `atempo` de até 4% (imperceptível; até 8% aceitável). Aceleração geral da fala acima disso: hipótese em teste, ver `fluxo-de-edicao/guias/decisoes.md` §6.
3. **Espectro:** deixar a faixa da fala livre. Brilho (centroide) até 2,6 kHz; corte de 3 a 4 dB em torno de 2,5 kHz sob a voz e ducking de 8 a 13 dB.

**Ferramentas (locais, sem custo)**
- `python ferramentas/medir-voz.py voz.mp3 --json medidas.json`: nota, faixa, sílabas por segundo, pausas, frases.
- `python ferramentas/harmonizar.py --voz medidas.json:<nome-da-voz> --emocao alegre faixas...`: ranking por harmonia, ritmo, espectro e emoção, com o ajuste de andamento necessário.
- `python ferramentas/preparar-trilha.py faixa.mp3 --bpm-de 117 --bpm-para 120 --duracao 190 --emocao alegre --saida trilha.mp3`: ajusta o andamento, corta médios, emenda cópias com crossfade, aplica fade e nivela a -26 LUFS.
- `ferramentas/emocoes.json` + `"emocao": "<nome>"` no `narracao.json` (global ou por cena): ajustes da voz (stability e similarity_boost) por emoção. Emoções: alegre, calma_didatica, energica, inspiradora, acolhedora, seria, curiosa, triunfo e, negativas ou de ambientação, frustrada, triste, tensa, desanimada, empatica, reflexiva e superacao. A emoção move a nota da voz (de 106 Hz na tristeza a 180 Hz no triunfo): escolha a trilha pela medida da voz de cada emoção. Negativas só em trecho curto, fechadas por superação ou empatia. Cada uma traz dicas de texto, ritmo de frase, modo e andamento da trilha, termos de busca e mix.

Estimativas de tom e andamento são aproximadas (confundem maior com o relativo menor e dobram o andamento); **valide de ouvido**. Tags de áudio do ElevenLabs ([excited], [calm]) existem no v3; não foram testadas no v4 e mexem no alinhamento das palavras, então ficam para um teste curto.

## Como usar
1. Escolha por **filtro de emoção** e meça antes de ouvir (andamento, tom maior/menor, brilho). A estimativa é aproximada; **a decisão final é de ouvido**.
2. Monte um **clipe de audição** de 13 s com a voz do vídeo e a trilha a cerca de -31 LUFS, para comparar com a trilha atual.
3. **Licença e crédito:** CC BY e planos grátis pedem crédito na descrição; guarde o texto da atribuição em `creditos.txt` e no guia de postagem. Faixa sem licença clara não entra.
4. Trilha contínua sob a voz, com ducking, sem buracos de som: abaixo de 10% do tempo em silêncio.
5. Aprovada, vai para `biblioteca/audio/` com `python ferramentas/salvar.py <arquivo> biblioteca/audio/<nome>` e é registrada no `creditos.txt`.
6. Canal marcado "para crianças": mesma regra de licença; evite faixas com letra ou com voz falada.

## Fontes
- Ajuda do YouTube, Biblioteca de áudio: https://support.google.com/youtube/answer/3376882 e https://support.google.com/youtube/answer/4523596
- Pixabay, FAQ e licença: https://pixabay.com/service/faq/
- Incompetech, FAQ de licenças: https://incompetech.com/music/royalty-free/faq.html
- Mixkit, termos e página de clima calm: https://mixkit.co/terms/ e https://mixkit.co/free-stock-music/mood/calm/
- Uppbeat, central de ajuda e preços: https://uppbeat.io/pricing
- Guias de terceiros (vidIQ, Buffer, Soundstripe, Thematic): tratar como prática de mercado, não como regra; alguns são de empresas concorrentes.
