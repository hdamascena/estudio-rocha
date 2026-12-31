# Sinais de slop, modos e direção (tela com "cara de IA")

Adaptado do **unslop** de Damir Sokolovsky (github.com/heydamir/unslop, CC BY 4.0; este é o crédito). Repositório lido inteiro, sem instalar. **HIPÓTESE** (fonte única): vale até ser medido em uso real; anote o resultado em `melhorias/direcao-de-design.md`. A marca (`DESIGN.md`) e as lições do usuário mandam sobre tudo aqui. Espaço, raio, borda, movimento e estados já têm dono em `regras-de-ui.md` e `regras-numericas-e-passadas.md`; não se repetem.

Quando usar: tela pronta que parece genérica, ou pedido de "tirar a cara de IA". As 9 passadas (§5 de `regras-numericas-e-passadas.md`) têm a mesma ordem do unslop.

## 1. Auditar antes de mexer
Liste cada sinal com onde está (arquivo:linha ou captura). Sinal → correção:
- **Cor:** gradiente de matiz para matiz em fundo, cartão, botão ou item ativo; gradiente no texto; brilho colorido (`shadow` colorida, `drop-shadow` em emoji); manchas e blobs atrás do conteúdo; borda neon; vários tons quase iguais do mesmo matiz no texto; tudo destacado, então nada se destaca → uma rampa de neutros, três papéis de texto (principal, secundário, apoio), um acento usado poucas vezes.
- **Ícones:** emoji como ícone, rótulo ou status; `✨` para tudo que é IA; ícones de vários tamanhos e cores → uma família, um traço, cor do papel do texto; sem ícone onde não explica nada.
- **Texto (só apontar; quem reescreve é a skill `redator`):** saudação como título ("Bem-vindo de volta! 👋"), exclamação, palavra de efeito (turbine, mágico, revolucione), "IA" em tudo, "Mais de 10 mil equipes confiam" sem fonte, dado falso (`R$ 123.456`, `[X]`), variação sem base ("+12%!!" em vez de "+12% vs mês passado").
- **Números:** formatos misturados na mesma tela e sem `tabular-nums` → um formato, algarismos tabulares.
- **Componentes:** etiqueta `PRO`, `Novo ✨`, `Beta 🚀`; tudo em pílula; logotipo como ladrilho com brilho, bolinha lustrosa ou texto em degradê → texto simples, ou marca plana de uma cor.
- **Gráficos e cartões de número:** barras arco-íris, barras brilhantes, vários gráficos do mesmo tamanho; minigráfico, tracinhos ou ícone enfeitando todo cartão de número → um gráfico principal claramente maior, um acento por gráfico (o dado que importa) e o resto em neutros; cartão de número é rótulo, número grande e variação com base.
- **Landing:** selo em pílula acima da manchete ("✨ Novo 2.0"); manchete que serviria a outro produto; três ou mais botões no topo; avatares e estrelas sem fonte; tudo empilhado e centralizado → manchete que diz o que faz e para quem, um botão principal e no máximo um secundário.
- **Visual:** blob 3D lustroso, orbe, cérebro ou robô brilhante, rede de circuitos; texto ou botão falso dentro da imagem; imagem em toda seção → o produto real, ou uma imagem só onde ajuda (em geral só no topo da landing).
- **Movimento (regras 5 a 7 do `SKILL.md`):** `animate-pulse` ou `ping` no que não é ao vivo, `transition-all`, `hover:scale` em cartão, mola que quica, tudo entrando de lados diferentes, parallax.

## 2. Quanto mudar (evita redesenho sem necessidade)
- **Muito sinal** (vários grupos): fluxo completo, com direção (§3) e amostra aprovada antes do código (regra da casa).
- **Pouco sinal:** modo polimento. Corrija só o que a auditoria achou, mantenha paleta, fonte, layout e visual; ideia maior vai ao relatório como sugestão.
- **Nenhum sinal:** diga isso e proponha no máximo duas ou três refinações com valores exatos. Tela boa não muda só para ser diferente.
- Remover decoração não autoriza pôr outra no lugar (vidro, grão, neon, bento).

## 3. Direção em cinco linhas (tela sem manual; com manual, a marca já é a direção)
Escreva e mostre ao usuário antes de editar, porque mudar a direção depois refaz tudo:
- **Produto:** o que faz e para quem, em uma frase.
- **Caráter:** duas ou três palavras concretas ("calmo, exato, um pouco caloroso"). Proibido: limpo, moderno, elegante, minimalista, premium (descrevem qualquer template).
- **Mundo:** o lugar ou material a que o produto pertence; ele tinge os neutros e dá o acento.
- **Momentos:** um ou dois lugares da tela com cor e detalhe ricos (um gráfico bem feito, um objeto do mundo do produto); o resto fica quieto.
- **Assinatura:** um detalhe só dele, usado sempre igual (um ponto de status, uma linha de rota).
Marca real (logo, cor, fonte que não seja slop) é mantida e vira a base da direção.

## 4. Teste do template (antes de entregar)
Troque o nome do produto pelo de outro: a tela ainda serve? Se serve, reforce a direção no texto, no visual e na assinatura. Tela limpa que poderia ser de qualquer produto é só o próximo template.

## 5. O que não entra
- **DIVERGE, não troca nada** (a marca ou a regra atual vale até o usuário arbitrar): só pesos 400 e 500 e nada de caixa alta espaçada (a marca pode usar); acento em "poucos por cento" da tela contra a proporção 60-30-10; botão primário off-white no tema escuro; trocar Inter por fonte "com caráter".
- **NÃO SE APLICA:** guias de RTL e CJK (o produto é em português); geração de imagem com serviço pago (já exige o sim do usuário e o preço); vídeo "antes e depois" do unslop (`story.mjs`: 10 s, quadrado, exige Playwright e ffmpeg e carrega o crédito "unslop by @heydamir"). Só como piloto, se o usuário quiser um vídeo de antes e depois para as redes.
- **JÁ EXISTE:** grade de 4 px, 8/16/24, raio concêntrico, borda com alfa, só `transform`/`opacity`, redução de movimento, estados, contraste 4,5:1, tela de app com proporção de app.
