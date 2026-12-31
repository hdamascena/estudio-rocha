# YouTube: configuração ideal por tipo de vídeo, organização e retenção

Complementa `youtube.md` (título, descrição, capítulos). Aqui: cada campo do Studio por tipo de vídeo, a organização do canal e o desenho do vídeo para segurar atenção e ser entendido. Feito em 2026-11-30.
Legenda: **[Ajuda]** = regra do YouTube (conferida em 2026-11-30); **[prática]** = hábito de mercado, sem regra oficial; **[hipótese]** = meta de partida a medir no próprio canal. A Ajuda muda: na dúvida, vale a tela do Studio.

## 1. Uma vez só, no canal
- **Configurações > Canal > Informações básicas:** país, idioma, descrição com a promessa do canal nas 2 primeiras linhas, links do canal e um e-mail público de contato (o da ficha da marca). Sem e-mail ou telefone pessoal.
- **Padrões de envio:** idioma; licença YouTube padrão; **incorporação permitida** se o vídeo aparece embutido em algum site (com a incorporação desligada o player quebra); categoria; avaliação de comentários "reter possivelmente inadequados".
- **Início do canal:** trailer para quem não é inscrito = o melhor vídeo de apresentação ou o melhor short; vídeo em destaque para inscritos = o mais recente. Seções por série, com "Comece aqui" primeiro. [prática]
- **Monetização:** ligue só depois de resolver as travas legais (`.claude/skills/formatos-redes/referencias/monetizacao-e-afiliados.md`). Não marque "inclui promoção paga" sem patrocínio; se houver afiliado ou patrocínio, marque. [Ajuda]

## 2. O que vale para todo vídeo
| Campo | Ajuste |
|---|---|
| Idioma e legenda | Áudio e título no idioma do canal; envie o `.srt` dos vídeos longos (o Short já leva legenda queimada) |
| Local e data de gravação | Não preencher local quando houver menor no vídeo |
| Restrição de idade | Conforme o conteúdo |
| Licença / incorporação | Padrão YouTube / permitir |
| Tags | Opcional e de peso mínimo [Ajuda]: só 3 a 5 de grafia alternativa |
| Hashtags | 3, na descrição, ligadas ao vídeo (mais de 60 e o YouTube ignora todas) [Ajuda] |
| Conteúdo alterado ou sintético | Voz clonada da própria pessoa para narração é tratada pela Ajuda como edição menor, sem obrigação de divulgar, e animação não realista não é cena realista. Responda ao que a pergunta do Studio pedir na data; na dúvida, marcar "sim" é seguro. Nunca clone voz de outra pessoa. [Ajuda, texto varia por versão] |
| Miniatura | Personalizada 1280×720 (16:9): rosto ou objeto principal grande, no máximo 4 palavras, legível em tamanho de celular, sem repetir a frase do título [Ajuda + prática] |
| Música e efeitos | Crédito na descrição (nome, autor, fonte); só o que tem licença guardada |
| Publicação | Agendada (não "Estreia": o teste A/B não vale para estreia) para um dia e hora fixos; público ou não listado conforme o tipo |
| Depois de publicar | Anotar o link em `publicacao.md`; checar a prévia no celular |

## 3. Configuração por tipo de vídeo

### A. Vídeo longo explicativo ou de série (16:9)
- **Público:** decida pelo público principal: "conteúdo para crianças" desliga comentários, sininho, tela final e cards. Se não for, comentários normais, tela final (10 s ou mais de imagem limpa no fim) e cards.
- **Visibilidade:** pública, agendada no dia e na hora fixos da série (estoque de alguns episódios ajuda a manter o ritmo).
- **Título** ≤ 60, palavra-chave nos primeiros 40, sem código interno; **descrição** pelo `youtube.md`. **Capítulos:** obrigatórios, nomes que se buscam. **Legenda** `.srt`. **Playlist:** a da série, na ordem.
- **Troca de título ou capa:** teste A/B permitido (até 3 opções); sem ele, troque à mão depois de 48 a 72 h só se o CTR estiver abaixo da média do canal, e anote a data. Trocar à mão encerra o teste.
- **Tela final** (últimos 5 a 20 s): "Inscrever-se" mais o próximo vídeo. **Cards:** um no momento em que o vídeo cita outro.
- **No vídeo:** nada de pedido de inscrição no gancho; um convite falado só no fim.

### B. Conteúdo interno (equipe, cliente, turma)
- **Visibilidade:** não listada, em playlist não listada; não vai às redes nem tem short. Comentários desligados. Sem dado pessoal na tela nem na descrição.

### C. Short (vertical 9:16, 1080×1920, duração que o conteúdo pede; ver `.claude/skills/roteirista/referencias/short-que-ensina.md`)
- **Formato:** o Short aceita até 3 min [Ajuda]; o alvo costuma ser curto. Vertical ou quadrado vira Short sozinho; `#Shorts` não é necessário.
- **Público:** o do canal. O final convida a tentar ou a comentar (a pergunta que fecha o gancho), sem "se inscreva" no meio.
- **Título** ≤ 45, pergunta ou erro ("4 erros que estragam sua massa"), o essencial nos primeiros 40. **Descrição:** 1 a 2 linhas do assunto, o vídeo completo (link da descrição não clica em Short; use o campo de vídeo relacionado), 3 hashtags, créditos de música.
- **Capa:** escolha o quadro de destaque (o do guia de postagem). **Playlist:** uma por tema.
- **Teste A/B:** não vale para Short [Ajuda]; troque o título só se o "assistiram" ficar baixo.

### D. Short de teste de conhecimento (quiz; 50 a 60 s)
- Mesma configuração do C. **Título:** "Teste: você sabe <assunto>?". **Playlist:** "Quiz | Teste o que você sabe".
- Cada pergunta de 5 a 9 s: pergunta e opções (voz e tela), contagem de 3 s, resposta com ✓. Final: "Quantas você acertou?". Só pergunta cuja resposta já foi conferida.

### E. Vídeo gravado com pessoas
- Mesma configuração de A ou C, mais: **só aparece quem está autorizado** (`marcas/<marca>/autorizacoes.md`); sem local; sem horário junto de menor identificável.

## 4. Desenho do vídeo para reter e fazer entender
**Vídeo de 2 a 4 min**
1. **0 a 5 s:** o erro ou a pergunta já em imagem (o que a pessoa vai ver dar errado ou conseguir fazer). Vinheta no máximo 3 s, depois do gancho. [prática]
2. **5 a 30 s:** a promessa do título dita ("em 3 passos você..."), e o mapa do que vem. A resposta ao título aparece até 30 s. [Ajuda + prática]
3. **Corpo em blocos de 20 a 40 s, uma ideia por bloco.** Algo novo na tela a cada 3 a 6 s (corte, zoom, troca de plano, rótulo, personagem reagindo); o termo-chave dito e escrito na tela ao mesmo tempo. [prática]
4. **Perto de 80%:** revisão rápida em 3 pontos. Entende quem repete.
5. **Fecho:** desafio ou próximo passo, convite falado uma vez e o próximo vídeo pelo nome. Sem despedida longa.
6. Tudo que o espectador precisa saber para o próximo passo está dito no vídeo, não só na descrição.

**Short:** o primeiro quadro já mostra rosto ou ação (cabeça ~40% da altura), ritmo do tipo de vídeo (animado: uma novidade de informação a cada 2 s; gravado: corte só com motivo, sem meta de número), som sem buraco entre as falas, sem "se inscreva", fim em pergunta e último quadro emendando no primeiro. Detalhe em `short-que-ensina.md`; medida em `.claude/skills/formatos-redes/referencias/short-viral.md`, que perde no que se chocar.

**Metas de partida [hipótese], para ajustar com os próprios números:** vídeo longo: curva de retenção sem degrau abaixo de 1/3 do vídeo; short: "assistiram" acima de 80% e porcentagem média assistida igual ou acima da dos seus shorts de duração parecida (não divida os segundos médios pela duração). Compare sempre com o próprio canal, mesmo formato; menos de 5 vídeos do mesmo tipo é indício, não conclusão.

## 5. Organização das postagens
- **Dias fixos (a medir):** o mesmo horário toda semana forma hábito. [prática]
- **Nomes:** título como em `youtube.md`; arquivo `<código>_<assunto>_<formato>_<aaaa-mm-dd>.mp4`; capa `<mesmo nome>_capa-16x9.png`. Pasta: `projetos/<nome>/entrega/`.
- **Playlists** (ordem manual, com descrição própria): "Comece aqui", uma por série e uma de Shorts por tema. Vídeo novo entra na playlist certa no mesmo dia.
- **Checklist por postagem**
  - [ ] Antes (véspera): arquivo, capa, `.srt`, título, descrição, capítulos, créditos de música, playlist, público decidido, guia de postagem, revisor aprovou
  - [ ] No agendamento: visibilidade, público, idioma, categoria, incorporação, IA, hashtags, data e hora
  - [ ] Na hora: abrir pelo celular, conferir capa, título cortado, capítulos e legenda
  - [ ] Depois: link no `publicacao.md`; Reels e TikTok do mesmo arquivo
  - [ ] 48 a 72 h: Studio (CTR, retenção, "assistiram", origem do tráfego); ajuste se preciso e anote
  - [ ] 7 dias: anote os números do vídeo para o próximo planejamento
- **Nada é publicado, agendado, enviado nem pago sem o sim do usuário.**

## 6. O que não está confirmado
- Se o campo de vídeo relacionado e de miniatura de Short aparecem para vídeo marcado "para crianças".
- A pergunta exata de "conteúdo alterado ou sintético" hoje no Studio (o texto varia).
- Limite de tamanho da miniatura e demais limites de upload: confira no Studio.
- Metas de retenção: são hipótese até haver vídeos suficientes por tipo.

## Fontes
- Ajuda do YouTube: divulgar conteúdo alterado ou sintético (support.google.com/youtube/answer/14328491); Shorts de até 3 minutos (15424877); testar e comparar miniaturas e títulos (13861714 e 16391400); conteúdo para crianças (9632097, 9684541); capítulos (9884579); hashtags (6390658). Os demais pontos vêm de `youtube.md` e `short-viral.md`.
