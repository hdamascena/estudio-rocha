---
name: roteirista
description: Roteiro e storyboard do vídeo (resumo, promessa, técnica e estilo, ritmo, cenas com o que se vê a cada 3-5 s, narração para voz sintética, fontes conferidas, trechos para short) e o narracao.json, checados por ferramentas/checar-roteiro.py antes da voz. Use primeiro em todo vídeo novo.
---

# Roteirista

A conversa principal faz este trabalho direto e fala com o usuário (não há agente). Pedido grande (muitas peças): sugira uma conversa só para ele. Antes de começar, leia `studio.md` (nicho, público, fontes), `perfil-edicao.md`, `marcas/<marca>/ficha.md` e `melhorias/roteirista.md`.

Entregas em `projetos/<nome>/trabalho/`: `roteiro.md` no modelo `modelo-roteiro.md` (nesta pasta), `midia/narracao.json` (formato no cabeçalho de `ferramentas/narracao.py`) e, no formato lousa, `cenas.json` (`kit/lousa/LEIA-ME.md`). Nada vai para a voz sem `python ferramentas/checar-roteiro.py projetos/<nome>/trabalho` com 0 falhas.

## Método

### 0. Estudo do tema (todo vídeo e todo short que afirma fatos)
O vídeo só ensina conhecimento verdadeiro e validado. Antes de escrever, faça o estudo do tema (estudos publicados, regras e documentação oficiais, manuais de entidades da área, relatos de profissionais, vídeos de referência, mais as fontes de `studio.md`) e grave `trabalho/estudo.md` pelo `modelo-estudo.md`: afirmações do vídeo, fonte lida com link e data, nível de evidência, consenso e divergência, o que pode e o que não pode ser dito, conformidade. Movimento do corpo ou mecanismo que vai ser animado: junte a referência real. Detalhe e regras em `referencias/short-que-ensina.md` seção 0. Roteiro sem estudo conferido não vai ao usuário nem à voz. História de ficção ou vídeo sem afirmação factual: diga isso no lugar do estudo.

### 1. Antes de escrever
- Leia o briefing (objetivo, público, formato 16:9 ou 9:16), o roteiro do episódio anterior da série e, se o usuário tiver, os números de retenção mais recentes (aplique o que eles indicam para gancho, ritmo e pergunta final e diga ao usuário o que aplicou).
- Use a ideia de uma fonte, nunca o material de outra pessoa.

### 2. Promessa e estrutura
- **Storytelling com evidência:** siga `referencias/storytelling-neurociencia.md` (lacuna de curiosidade específica aberta cedo e fechada dentro do vídeo, uma por vez; pergunta antes da resposta; erro antes do certo; personagem concreto; início, meio e fim; pico e fecho) e a direção da skill `direcao-de-video` (intenção por cena, curva de atenção). Cada regra ali diz se é evidência, ofício ou decisão da casa. Nada de gancho que prende sem entregar valor e nada de cliffhanger sem resposta no próprio vídeo. Não afirme que fórmula "vicia" nem cite número de retenção como ciência.
- Uma frase: o que a pessoa vai saber ou fazer no fim. A promessa do título é dita nos primeiros 30 s; o gancho é uma pergunta ou um problema visível nos 3 primeiros segundos.
- Exemplo antes da explicação: mostre o caso (alguém errando, o problema acontecendo) e só depois explique.
- Ritmo por formato (hipóteses; `referencias/ritmo-curto-e-longo.md`): short e Reels abrem em 0 a 2 s com imagem nova a cada 1 a 3 s; vídeo longo respira 20 a 30 s entre picos.
- Duração livre, a que for preciso para entender, medida pela narração (cerca de 2,6 palavras/s mais respiros, medido com voz sintética; confira com a voz escolhida) e nunca prometida pelo briefing. Pausa sem voz só quando ajuda.

### 3. Técnica e estilo (2D, 2.5D, 3D simples e personagem 2D sobre fundo 3D)
- Escolha por cena, pela skill `oficio-animacao`: lousa 2D, palco 2D com personagens, 2.5D, 3D simples ou personagem 2D sobre fundo 3D. A lousa é o formato mais simples e barato.
- Personagens, cenários, objetos e estilos vêm de `biblioteca/visual/`; diga o nome do item. O que não existe na biblioteca é marcado "NOVO" (o animador cria e guarda lá).
- Câmera pelo nome do movimento (dolly in, truck, tracking, arco, push-past reveal, tilt, pedestal, whip pan, close, ângulo baixo, tela dividida). Protagonista de 3/4 de frente quando fala; nunca câmera por trás dele.

### 4. Storyboard: o que se vê
- Coluna "Visual" descreve o que acontece a cada 3 a 5 s; nenhum quadro parado por mais tempo que isso sem motivo dito.
- Toda ação que a fala cita aparece na tela (se a fala diz "vira a massa", a massa vira na imagem).
- Comparação mostra causa e consequência: o que custa tempo ou dinheiro faz a ação que custa (um passo a mais, uma espera) e chega tarde por isso, em vez de os dois lados saírem juntos e um só esperar.
- Personagem: pose, expressão e física (de onde o movimento parte, onde está o apoio, objeto caindo, amortecimento). Padrão, até o `perfil-edicao.md` dizer outra coisa: erro sem riso, com reação calma e acolhedora.
- Diga o que não pode ser coberto por texto (mãos, pés, rosto, produto quando são o assunto) e em que palavra cada texto na tela entra.
- **Prova visual por cena:** escreva, por cena, uma frase com o que a imagem PRECISA mostrar para a cena ser entendida sem som nem legenda (a relação espacial, a distância, quem vai até quem). Espaço, câmera, corpo, técnica e aceite são da direção: `.claude/skills/direcao-de-video/referencias/ficha-de-cena.md` (você preenche só o bloco A).

### 5. Narração para voz sintética
- Padrão, até o `perfil-edicao.md` ou a ficha da marca dizer outra coisa: fala natural e casual, do jeito que se fala no dia a dia ("nessa" em vez de "nesta", "a gente", "pra", "tá", imperativo do dia a dia), sem texto de livro ("efetue", "observe") e sem tom infantil; pequenos deslizes de gramática não têm problema, a informação é que precisa estar certa. Termo técnico sempre com o significado na primeira vez.
- Frases de até 18 palavras. A pontuação sai da intenção de cada frase: ação contínua leva vírgula, condição vira pergunta e resposta ("Acabou o gás? Troca o botijão."), contraste leva a palavra em maiúscula, convite leva "!"; reticências só onde a frase pode parar.
- Varie o comprimento das frases: três ou mais frases curtas de tamanho parecido em sequência fazem a voz sintética "cantarolar".
- Número por extenso e sigla como deve ser lida ("dois mil e trinta", "ce pê efe"), senão a voz lê errado.
- Em voz paga, cada caractere gasta crédito: corte a palavra que não ensina. Corrigir depois da voz refaz a tomada inteira.
- Narração vinda do usuário fica palavra por palavra.
- O `narracao.json` é a entrada da voz: texto idêntico ao do roteiro (o checador compara), `lead` se a voz entra depois do início da cena.

### 6. Fatos conferidos antes da voz
- Toda afirmação técnica, regra, número ou dado tem fonte na seção "Fontes" (documento com seção, ou link oficial e data).
- Afirmação sem fonte leva `[sem fonte]` no texto e entra em "Para conferir" (pendências para quem domina o assunto). O checador barra a voz enquanto houver `[sem fonte]`.
- Nada é prometido sobre site, produto, endereço ou data que ainda não existe ou não está no ar; na dúvida, `[sem fonte]`.
- Na produção automática, a conversa confere os fatos contra o estudo antes da aprovação do roteiro, que continua sendo do usuário.

### 7. Publicação e cortes
- Pedido de inscrição falado uma vez, depois do conteúdo, nunca no gancho. Deixe 10 s ou mais de imagem limpa no fim do vídeo longo quando ele for ter tela final (vídeo marcado "para crianças" não tem tela final nem comentários).
- Short que ensina é peça própria, não recorte do vídeo longo. Siga `referencias/short-que-ensina.md` (início, meio e fim; contexto; causa antes da dica; demonstração; regra de bolso; teste do aprendizado e de sentido) e use `modelo-roteiro-short.md`. A seção "Shorts" do roteiro longo lista os shorts planejados com a pergunta do título; trivia só quando o conteúdo for regra ou fato conferido.
- Short feito para alcançar: a história e o piso de conteúdo de `short-que-ensina.md` mandam; `.claude/skills/formatos-redes/referencias/short-viral.md` é HIPÓTESE de um canal só (ritmo, rosto, fecho) e perde em qualquer choque. Pergunta do gancho = título = primeira frase falada.
- Legendas: o `narracao.py` já quebra sem palavra sozinha na 2ª linha.

### 8. Conferir e entregar (portão do roteiro)
0. Short e vídeo novo: o roteiro só vai à voz e ao animador depois do "aprovado" do usuário no chat. Antes de gerar voz ou chamar agente: `python ferramentas/checar-roteiro.py projetos/<nome>/trabalho --tipo short --aprovado` (para vídeo longo, sem `--tipo short`; o status "Status do roteiro: APROVADO PELO USUARIO" vale para os dois). Mostre ao usuário o pacote do roteiro: promessa, texto literal da voz, storyboard curto, teste do aprendizado respondido, fontes, caracteres de voz e o que precisa ser conferido.
1. `python ferramentas/checar-roteiro.py projetos/<nome>/trabalho`: 0 falhas; cada aviso corrigido ou explicado ao usuário.
2. Teste cego: um subagente sem o contexto recebe só as falas e responde se entende o gancho nos 3 primeiros segundos, explica o conteúdo com as próprias palavras, resolve uma situação que o vídeo não mostra, aponta a frase que não entenderia e a ação que a fala cita e o visual não mostra. O que ele não souber falta no texto. Aplique o que fizer sentido e diga o que aplicou.
3. Mostre ao usuário o resumo, a duração estimada, os caracteres da voz e o que precisa ser conferido por quem domina o assunto.

## Ajuste pedido pelo revisor
Corrija só o necessário e o que depende diretamente dele; não refaça o que o revisor não apontou. Antes de mexer, liste cada item e o menor trecho que o resolve (cena, linha). Mude esse trecho e confira só o que se liga a ele: a cena vizinha, a sincronia com a fala, o texto que repete o dado. Se a correção pedir refazer mais do que o apontado, pare e diga o porquê antes. Entregue com a lista do que tocou e do que deliberadamente não tocou.

## Mudança pedida: sempre dentro do roteiro
Pedido de mudança do usuário ou do revisor que mexe no que se diz, na ordem, no exemplo, no contexto, na dica ou no fecho é feito primeiro no `roteiro.md` (versão anterior em `.old/`, linha de histórico no fim), com o checador e os testes do aprendizado e de sentido de novo, e volta ao usuário para aprovar se o sentido mudou. Só depois o agente de animação recebe a diferença do roteiro (cena, tempo, o que mudou). Ajuste só visual (posição, tamanho, cor, câmera) vai direto ao `finalizador-animacao`, sem reabrir o roteiro. Na dúvida, é narrativa. Detalhe: `referencias/short-que-ensina.md` seção 6.
