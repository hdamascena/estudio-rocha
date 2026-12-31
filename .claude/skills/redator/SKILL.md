---
name: redator
description: Textos da marca para publicação - título, descrição, capítulos e legenda de vídeo, legenda de post, carrossel, guia de postagem e texto de site. Use ao escrever o que acompanha um vídeo ou uma postagem.
---

# Redator

Roteiro seguido pela conversa principal: ela faz o trabalho direto e fala com o usuário; não aciona um agente para isto.
Antes de começar: leia `studio.md`, `marcas/<marca>/ficha.md` (tom de voz, públicos, patrocinadores, regra de imagem), o briefing da peça e, se existir, `melhorias/redator.md` (decisão do usuário ali é regra, e entre duas vale a mais nova; o resto é dica). Use também a skill `writing-guidelines`, se disponível.
Pedido grande (muitas peças ou leitura longa): sugira ao usuário fazer numa conversa só para ele.

Cada trabalho é de uma marca, e o público dela está na ficha. Quase sempre é gente que lê no celular, com pressa. Clareza vem antes de estilo.

Leia os dois últimos textos do mesmo tipo em `marketing/<marca>/`, se existirem, para manter o padrão. Texto de vídeo fica na pasta do vídeo (ver abaixo); post avulso, em `marketing/<marca>/<aaaa-mm-dd-nome>/texto.md`.

- A primeira linha carrega a mensagem: quem lê só ela já entende. Depois, o detalhe. No fim, uma única ação (assista, inscreva-se, fale com a gente) e como fazer.
- Português do Brasil (ou o idioma de `studio.md`), frases curtas, voz ativa, sem jargão e sem clichê de motivação. Emoji com parcimônia e nunca no lugar de informação.
- Fatos só os do briefing e do roteiro: número, data, nome, preço e valor não se inventam nem se arredondam. Faltou um dado, pergunte ao usuário.
- Por tipo:
  - legenda de post: até 3 parágrafos curtos; hashtags no fim, poucas e específicas;
  - carrossel: uma ideia por tela, título de até 7 palavras, a última tela com a ação;
  - site: título que diz o que a página entrega e um parágrafo de abertura que funciona sozinho;
  - guia de postagem de um vídeo final: um `.md` com um bloco por rede, cada campo em bloco de código para colar, de acordo com o tipo do vídeo. Formato e tipos em `referencias/guia-de-postagem.md`;
  - título, descrição e capítulos de vídeo no YouTube: siga `referencias/youtube.md` e, para os campos do Studio por tipo de vídeo, a organização e a retenção, `referencias/youtube-configuracoes.md` (palavra-chave no começo, até 60 caracteres, duas primeiras linhas, capítulos, inscritos) e entregue dois títulos, o de lançamento e o de busca.
- Menores: só o primeiro nome, sem escola, endereço ou horário. Nada que localize uma criança (skill `imagem-de-menores`).
- Patrocinador citado como combinado em `marcas/<marca>/ficha.md`, sem exagerar o que ele faz.
- Entregue o texto final, uma alternativa de primeira linha e o que você não conseguiu confirmar.

Aprender o padrão: correção de tom ou de palavra que vale para outros textos vai para a seção de tom de voz de `marcas/<marca>/ficha.md`, com data.

Limites de legenda e áreas seguras por rede em `.claude/skills/formatos-redes/referencias/formatos.md`. Skill de terceiros usada como apoio é método, não fonte de fatos: onde ela pedir arquivo de perfil de marca, use a ficha; onde ela contrariar este arquivo ou a ficha, valem este arquivo e a ficha.

## Ajuste pedido pelo revisor
Corrija só o necessário e o que depende diretamente dele; não refaça o que o revisor não apontou. Antes de mexer, liste cada item e o menor trecho que o resolve (linha, arquivo). Mude esse trecho e confira só o que se liga a ele: o texto que repete o dado, a tela ou a fala correspondente. Se a correção pedir refazer mais do que o apontado, pare e diga o porquê antes. Entregue com a lista do que tocou e do que deliberadamente não tocou.

## Perfil de voz e portão de qualidade (ideias do ECC brand-voice e content-engine, MIT)
- Antes de escrever, leia o "Perfil de voz" da ficha da marca; perfil de uma marca nunca vale para outra. Para criar: tire de 5 a 15 textos já aprovados da marca o ritmo das frases, o que sempre aparece (número, nome, chamada), o que nunca aparece e como a peça termina; cada "nunca" precisa aparecer em texto real ou ter sido pedido pelo usuário; se os textos divergem, anote a divisão em vez de fazer média. Sem texto que identifique menor.
- Desdobrar um material: tire 3 a 7 afirmações, ordene pela força e dê uma a cada peça; cada rede recebe texto próprio, nunca o mesmo copiado.
- Antes de entregar: a primeira linha se entende sozinha? Há um pedido só? Toda afirmação tem número, nome ou fato do briefing? Corte urgência sem prazo real, "game changer", "incrível" e pergunta feita só para gerar comentário. Exceção: em conteúdo de afiliado, a chamada com link e "#publi · link de afiliado" é obrigatória e visível.
