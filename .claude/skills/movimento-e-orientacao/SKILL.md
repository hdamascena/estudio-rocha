---
name: movimento-e-orientacao
description: Regras de interface que guiam o olho - espaçamento, padding, raio, borda, estados e movimento (abrir a partir da origem, voltar ao mesmo lugar, onde estou). Use antes de desenhar, ajustar ou revisar qualquer tela ou interação.
---

# Movimento e orientação

Esta skill cumpre uma ideia: o design guia os olhos. Quem usa sabe onde está; o que abre se expande a partir de onde foi tocado; ao voltar, a tela volta ao mesmo ponto, com movimento suave. Menos esforço para usar.

Vale para quem desenha, quem programa tela e quem revisa. A marca (`marcas/<marca>/DESIGN.md`) e o `DESIGN.md` do projeto mandam em cor, fonte e raio; aqui ficam as regras de forma e de movimento que valem em qualquer marca. Lições já dadas pelo usuário: `melhorias/direcao-de-design.md` (leia antes; valem sobre esta skill se discordarem).

**Vídeo curto (short, Reels, lousa animada): leia antes `referencias/video-curto-guia-o-olho.md`** (câmera contínua com ease-in-out, loop medido, Steve Krug aplicado a vídeo).

Detalhe em `referencias/`: `regras-de-ui.md` (tokens e receitas; §13 gesto, preferências do sistema, tipografia e rótulos), `regras-numericas-e-passadas.md` (8/16/24, toque, peso visual, tabela, 9 passadas, direção editorial, loaders) e `fontes.md` (origem e certeza).

## As regras que mais pegam

1. **Tudo nasce de onde foi tocado e volta para lá.** Menu e popover crescem a partir do botão (`transform-origin` no botão). Cartão que abre em detalhe se expande do retângulo do cartão (View Transitions, ou FLIP como reserva) e, ao fechar, encolhe de volta para o mesmo cartão.
2. **Voltar devolve o lugar exato.** Rolagem no mesmo ponto, foco no elemento que abriu, e o cartão de origem visível. Nunca voltar para o topo da lista.
3. **Onde estou, sempre à vista.** Item ativo do menu com duas pistas (cor e mais uma: peso, barra ou fundo) e `aria-current="page"`; indicador que desliza de uma aba para a outra; trilha (breadcrumb) a partir do segundo nível; "Passo 2 de 3" em fluxo de etapas.
4. **Direção conta a hierarquia.** Ir mais fundo entra pela direita (ou de baixo); voltar faz o caminho inverso. Abas irmãs deslizam para o lado da aba escolhida. Coisas sem relação de lugar trocam com esmaecimento, sem deslize.
5. **Curto e com a curva certa.** Interface abaixo de 300 ms: retorno de toque 120 ms, menu 180 ms, painel ou modal 240 ms, troca de tela 280 ms. Sair leva uns 70% do tempo de entrar. Entrar e sair com desaceleração (ease-out); mover na tela com ease-in-out. Nada anima no que se repete o dia todo nem no que o teclado move.
6. **Só `transform` e `opacity`.** Nada de animar `width`, `height`, `top`, `left` ou `margin` (exceção: acordeão pequeno, ver referência). Animação interrompível: um clique no meio inverte o movimento, nunca trava a tela.
7. **Redução de movimento é obrigatória.** Com `prefers-reduced-motion: reduce`, deslize e escala viram esmaecimento curto (até 150 ms) ou mudança direta; o estado final aparece igual.
8. **Espaço em 8/16/24.** 8 dentro do grupo, 16 de respiro, 24 entre grupos; 4 e 12 só em ajuste fino, 32 a 64 entre seções. Nada de valor solto.
9. **Raio interno concêntrico, com piso.** Raio interno = raio externo − borda − padding, mas nunca abaixo da metade do raio externo; com padding grande, o elemento de dentro volta ao próprio raio. Em CSS: `max(R/2, R - borda - padding)`.
10. **Bordas leves, foco forte.** Para separar, nesta ordem: espaço, fundo, linha. A linha tem alfa (`rgb(0 0 0 / .08 a .12)`) e um divisor por nível; borda forte só em estado (foco, seleção, erro); borda de campo com contraste de 3:1; foco visível de 2 px com afastamento de 2 px, só em `:focus-visible`. Detalhe em `regras-de-ui.md` §4.
11. **Alvo de toque de 48 px** e 8 px entre alvos vizinhos.
12. **Estado claro sem depender de cor.** Selecionado leva marca (check) e borda; desabilitado diz por quê; erro diz como corrigir; vazio ensina o próximo passo; carregando reserva o espaço (nada abaixo de 1 s, esqueleto de 1 a 10 s, barra com percentual real acima).
13. **O que liga ou marca outro elemento nasce da posição medida dele** (erro recorrente). Linha de trilha, conector, marcador, seta, selo e ícone dentro de círculo são postos a partir da posição real do elemento que acompanham, nunca por porcentagem ou número mágico que só bate num tamanho. Teste com conteúdo de alturas diferentes, no celular, no desktop e com letra ampliada; na revisão, meça no navegador que o centro do ícone está sobre a linha (menos de 1 px), não só olhe. Receita H em `referencias/regras-de-ui.md`.

## Checklist de conferência (antes de dar a tela por pronta)

Confira no navegador, com mouse, teclado e celular (375 px):

- [ ] Abrir: o que abre cresce a partir do elemento tocado? Menus com `transform-origin` no gatilho?
- [ ] Fechar ou voltar: encolhe para o mesmo lugar, a rolagem fica onde estava e o foco volta ao gatilho (teste com Tab e Esc)?
- [ ] Onde estou: item ativo marcado com duas pistas e `aria-current`; trilha ou "Passo X de Y" quando há níveis ou etapas?
- [ ] Direção: avançar e voltar usam sentidos opostos e coerentes em todas as telas?
- [ ] Durações e curvas vêm dos tokens (`--dur-*`, `--ease-*`), não de valores soltos; nada passa de 300 ms sem motivo escrito?
- [ ] Só `transform`/`opacity` animados; nenhum salto de layout ao carregar (espaço reservado)?
- [ ] Redução de movimento ligada (DevTools > Rendering > prefers-reduced-motion: reduce): tudo funciona e nada desliza?
- [ ] Espaço 8/16/24; nenhuma metade com mais de ~60% da massa escura; tabela vira cartão no celular?
- [ ] Cores, espaços e raios vêm de tokens por função (nenhum hex solto na tela mexida) e o botão é o componente comum, não uma cópia?
- [ ] Raios internos concêntricos com piso de metade; bordas com alfa; foco visível?
- [ ] Linhas: o espaço ou o fundo não bastava? Um divisor por nível (nenhuma borda dupla), divisor recuado até o texto, tabela só com horizontais, borda forte só em estado?
- [ ] Alvos de 48 px no celular; estados (hover só com mouse, foco, ativo, desabilitado com motivo, carregando, vazio, erro) presentes?
- [ ] Selos de notificação como a receita E de `regras-de-ui.md`?
- [ ] Linha, conector, seta, selo ou ícone em círculo: centro medido como na regra 13 (menos de 1 px)?

Achado fora da checklist vai na entrega com a classe (BLOQUEANTE, ALTO, MÉDIO, DETALHE), como pede a skill `parecer-de-revisao`.
