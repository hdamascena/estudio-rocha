# Fontes e grau de certeza

O que cada fonte confirmou para a skill `movimento-e-orientacao`. Certeza: **alta** = lido ou ouvido na fonte na pesquisa; **média** = fonte secundária, resumo de busca ou fonte oficial com ressalva; **baixa** = conhecimento geral, página não abriu. "Proposta" = escolha da casa, sem fonte direta.

## Reels estudados

Lidos como mídia: quadros extraídos com ffmpeg (folhas de 10 quadros e recortes em resolução cheia) e fala transcrita com faster-whisper (modelo small).

| Reel | O que confirmou | Certeza |
|---|---|---|
| `DgWIRkYtR2T` (10 dicas de UX/UI) | As 10 dicas da seção 12, com código na tela: `.cta { position: sticky; bottom: 16px; width: 100% }`; `aria-describedby` no erro e no botão desabilitado; `pagehide`/`pageshow` com `sessionStorage` para a rolagem; `<progress value="2" max="3">`; selecionado com `border: 3px solid` e check; `.actions { justify-content: space-between }` e Excluir `#c62828` sem fundo; `p { max-width: 65ch; line-height: 1.6 }` (45 a 75 caracteres). Fala transcrita sem o filtro de voz (com filtro saiu vazia). O código da dica 2 só foi lido na folha pequena (`<label for="email">`). | alta |
| `DgVq7kDSK1N` (cantos aninhados) | Raio interno = externo − padding (12 − 4 = 8); a borda entra na conta (12 − 1 − 4 = 7); piso de metade do raio externo (6); volta ao raio próprio quando a distância entre as bordas chega ao dobro do raio externo (24). O ponto onde a curva volta a subir foi lido no gráfico, perto de 15 px (aprox. 1,25 × raio): número aproximado, a fala não diz. | alta (a regra); média (o ponto de 15 px) |
| `Df5UFrADYCN` (selo de notificação) | As 7 regras da receita E (99+, preso ao canto e cresce para a esquerda, vermelho = agir e verde = online, ponto ou número nunca os dois, some ao abrir, sobe contando sem piscar em 0, selo só no que pede decisão). As larguras na tela (184 px, 224 px) são da demonstração ampliada, não tamanho real; o tamanho de 18 px na receita é proposta. | alta (regras); proposta (tamanhos) |
| `Dgsz_x1Bd42` (`designmotionhq`, "Stop adding borders") | As 7 regras de borda e a exceção do campo, com os valores da tela (24 px de espaço, `zinc-900` sobre `zinc-950`, recuo de 56 px, 3:1). Áudio transcrito com faster-whisper (medium) e 28 quadros lidos. Só o autor afirma; sem teste de causa. **Não adotado:** linha a 6 a 8% (vale 0.08 a 0.12 até medir no claro e no escuro do seu projeto; o reel só mostra tema escuro). O 3:1 vem do WCAG 1.4.11, não aberto nesta sessão. | média (regras, nível OFÍCIO); alta (o 3:1, já adotado) |
| `Deh1rz5AQFl` (nomes de animação) | Os 9 nomes e a frase curta de cada um (Gooey, Slide in, Spring pop, Stagger, Shared element, Ripple, Path draw, Marquee, Tilt). Sem fala (só música) e sem números de duração ou curva. O uso na interface de cada nome é meu. | alta (nomes); proposta (onde usar) |

## Lições de uso
- Reels de dicas de animação e de design, adotadas depois de usadas: abaixo de 300 ms; ease-out para entrar e sair; ease-in-out com `cubic-bezier(0.645, 0.045, 0.355, 1)` para mover; `scale(0.97)` no ativo; entrada de 0.95; hover só com mouse; 44 px; popover pela origem; cascata de uns 70 ms; `prefers-reduced-motion`; raio interno, borda com alfa 0.12, modo escuro por superfície. Certeza: alta (aprovadas em uso).

## Web

| Fonte | O que confirmou | Certeza |
|---|---|---|
| Material Components Android, Motion (GitHub, `docs/theming/Motion.md`): https://raw.githubusercontent.com/material-components/material-components-android/master/docs/theming/Motion.md | Curvas: standard `cubic-bezier(0.2, 0, 0, 1)`, standard decelerate `(0, 0, 0, 1)`, standard accelerate `(0.3, 0, 1, 1)`, emphasized decelerate `(0.05, 0.7, 0.1, 1)`, emphasized accelerate `(0.3, 0, 0.8, 0.15)`. Durações de 50 a 1000 ms em passos (short1 50 … medium2 300 … long4 600). Duração cresce com a área percorrida. Padrões: container transform, shared axis, fade through, fade. | alta (curvas e durações); média (as durações-padrão dos padrões, que no texto conflitam com a tabela) |
| m3.material.io (motion e shape) | Página não abriu (montada por JavaScript). A escala de raio 4/8/12/16/24 da referência é proposta; as bibliotecas Android consultadas dão valores diferentes conforme a plataforma (Wear OS: 4/8/18/26/36). | baixa; raio = proposta |
| NN/g, duração de animação: https://www.nngroup.com/articles/animation-duration/ | 100 a 500 ms; retorno simples ~100 ms; modal 200 a 300 ms; 400 ms só para movimento grande em tela grande; acima de 500 ms arrasta; sair um pouco mais curto que entrar (300 → 200-250); ease-out para entrar; ease-in para sair. | alta |
| NN/g, esqueleto: https://www.nngroup.com/articles/skeleton-screens/ | Menos de 1 s nada; 1 a 10 s esqueleto (página) ou spinner (um bloco); mais de 10 s barra de progresso; esqueleto estático é o comum; animado pode distrair; esqueleto só de moldura é ruim. | alta |
| NN/g, "você está aqui": https://www.nngroup.com/articles/navigation-you-are-here/ | Destacar o item atual com cor e deslocamento (os dois ajudam acessibilidade); trilha; títulos descritivos e únicos; etapas numeradas; teste "onde você está?". | alta |
| MDN, View Transition API: https://developer.mozilla.org/en-US/docs/Web/API/View_Transition_API/Using | `document.startViewTransition`, nome único (dois iguais pulam a transição), `@view-transition { navigation: auto; }` entre páginas da mesma origem, pseudo-elementos, teste de suporte com reserva. | alta |
| Chrome for Developers, mesma página: https://developer.chrome.com/docs/web-platform/view-transitions/same-document | Pôr o nome só no elemento clicado e limpar no callback; types para direção; `animation: none !important` em redução de movimento ("reduzir não é zerar"); `view-transition-class`. | alta |
| web.dev, Baseline out/2025: https://web.dev/blog/same-document-view-transitions-are-now-baseline-newly-available | Transição na mesma página virou Baseline com o Firefox 144 (14/10/2025); Firefox 144 sem types. Lido pelo resumo da busca. | média |
| MDN, `<dialog>`: https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/dialog | `closedby` (any, closerequest, none); animar abrir e fechar com `allow-discrete`, `overlay`, `display` e `@starting-style`. | alta |
| Foco ao fechar `<dialog>` (Mozilla bug 1660271, testes WPT, WebKit bug 236322) | Os navegadores devolvem o foco ao elemento anterior ao fechar; Safari tinha falha (só com teclado). Por resumo de busca. | média |
| MDN, `history.scrollRestoration`: https://developer.mozilla.org/en-US/docs/Web/API/History/scrollRestoration | `auto` restaura; `manual` não. | alta |
| WCAG 2.2, alvo mínimo: https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html | 2.5.8 (AA): 24 × 24 px, com a regra do círculo de 24 px; 2.5.5: 44 × 44 px. | alta |
| WCAG 1.4.11 (contraste 3:1 de componente) e 2.4.13 (aparência do foco, 2 px) | Não abertas nesta pesquisa. | média (conhecimento geral) |
| Emil Kowalski, "great animations": https://emilkowal.ski/ui/great-animations | Abaixo de 300 ms; ease-out; sem animação em ação de teclado; só `transform` e `opacity`; interrompível; redução de movimento vira esmaecimento de 0,2 s. | alta |
| Josh Comeau, prefers-reduced-motion: https://www.joshwcomeau.com/react/prefers-reduced-motion/ | Movimento escrito dentro de `no-preference` (sem movimento por padrão); reduzir deslize, giro, escala e paralaxe; esmaecer é seguro; ouvir `change` do `matchMedia`. | alta |
| Apple HIG, Motion | Página não abriu. Regras gerais (movimento com propósito, curto, sem animação em ação frequente, interrompível, Reduce Motion) de conhecimento geral; 44 pt de alvo. | baixa |
| Refactoring UI (livro) | Fonte primária não encontrada. Escala 4…64 e "passos vizinhos diferentes o bastante" vêm de um pacote que diz resumir o livro; "entre grupos maior que dentro" de um ensaio (Blake Crosley). Atlassian usa base de 8 px. | média |
| `ui-ux-pro-max` (instalada, `references/quick-reference.md` e busca no domínio ux) | Sair com 60-70% do tempo de entrar; cascata de 30 a 50 ms por item; modal a partir do gatilho; direção de navegação; 1 ou 2 animações por tela; esmaecer não parar abaixo de 0.2; 8 px entre alvos; selo com `role="status"` e frase, não número solto; espaço reservado para o selo não empurrar a barra. | média (compilado de terceiros) |

## Não confirmado

- Valores oficiais da escala de raio do Material 3 para celular e web.
- Suporte de `interpolate-size: allow-keywords` (animar até `height: auto`); por isso a receita F usa o truque de `grid-template-rows`.
- Suporte de transição entre páginas (`@view-transition`) no Firefox.
- Se o `popover` devolve o foco ao botão ao fechar em todos os navegadores: teste na tela.
- O ponto exato (≈15 px) onde o raio interno volta a subir no reel de cantos.

## Skill de terceiro estudada

| Fonte | O que confirmou | Certeza |
|---|---|---|
| `apple-design` (autor e licença desconhecidos; diz resumir as palestras da WWDC) | Base da §13 de `regras-de-ui.md`: arrasto 1:1, retorno no `pointerdown`, projeção de inércia ao soltar, elástico na borda, mola só com inércia, tracking por tamanho, consultas `prefers-contrast` e `prefers-reduced-transparency`, rótulos pelo conteúdo. Os trechos da WWDC 2018 batem com o que conheço da palestra, mas não abri o vídeo; os "oito princípios da WWDC 2026" não foram verificados. | média (gesto); baixa (princípios de 2026) |

# Origem das ideias
- Seção 13 de `regras-de-ui.md`: ideias reescritas da skill `apple-design` (texto de terceiro, sem licença conhecida; nada copiado ao pé da letra).
- Acabamento e aparelho fraco: ideias reescritas das skills `make-interfaces-feel-better` e `motion-foundations` do ECC (MIT, © 2026 Affaan Mustafa; texto da licença em `licencas/MIT-ecc.txt`). A primeira é de origem comunitária. Os estados da tela vêm de `frontend-design-direction` (origem citada lá: UIZZE).
