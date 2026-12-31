# Regras de UI: números, tokens e receitas

Parte da skill `movimento-e-orientacao`. A origem e a certeza de cada número estão em `fontes.md`. Onde está escrito "proposta", o número é escolha da casa feita a partir das fontes, não regra de uma fonte. Cor, fonte e raio da marca vêm da ficha e do `DESIGN.md` do projeto; os tokens abaixo são o padrão quando o projeto não define outro.

## 1. Tokens prontos

```css
:root {
  /* Espaço: escala de 4 */
  --esp-1: 4px;  --esp-2: 8px;  --esp-3: 12px; --esp-4: 16px;
  --esp-5: 24px; --esp-6: 32px; --esp-7: 48px; --esp-8: 64px;

  /* Raio (proposta; a marca pode trocar os valores, não a lógica) */
  --raio-pp: 4px; --raio-p: 8px; --raio-m: 12px; --raio-g: 16px; --raio-gg: 24px;
  --raio-total: 9999px;

  /* Borda e foco */
  --borda: 1px;
  --cor-borda: rgb(0 0 0 / 0.1);        /* separador e contorno de cartão */
  --foco-largura: 2px;
  --foco-afastamento: 2px;

  /* Tempo */
  --dur-toque: 120ms;    /* apertar, alternar, cor do hover */
  --dur-menu: 180ms;     /* tooltip, menu, popover, lista suspensa */
  --dur-painel: 240ms;   /* modal, painel lateral, cartão que expande, acordeão */
  --dur-tela: 280ms;     /* troca de tela com elemento compartilhado */
  --dur-cascata: 60ms;   /* passo entre itens de um grupo */
  --fator-saida: 0.7;    /* sair = 70% do tempo de entrar */

  /* Curvas */
  --ease-entra: cubic-bezier(0.05, 0.7, 0.1, 1);      /* desacelera: entrar E sair (lição de uso) */
  --ease-mover: cubic-bezier(0.645, 0.045, 0.355, 1); /* ease-in-out: algo que muda de lugar na tela */
  --ease-estado: cubic-bezier(0.2, 0, 0, 1);          /* mudança de estado no lugar (cor, fundo, ícone) */
  /* linear só para progresso e giro de carregamento */
}

@media (prefers-color-scheme: dark) {
  :root { --cor-borda: rgb(255 255 255 / 0.1); }
}
```

Se o projeto usa tema por atributo (`data-theme`), repita o bloco escuro também nesse seletor.

Uso: `transition: transform var(--dur-painel) var(--ease-entra);` e, na saída, `calc(var(--dur-painel) * var(--fator-saida))`.

## 2. Espaçamento e agrupamento

- Escala de 4: 4, 8, 12, 16, 24, 32, 48, 64. Passos vizinhos diferem o bastante para o olho notar; não use 20 ao lado de 24.
- Proximidade: espaço entre grupos maior que espaço dentro do grupo, no mínimo o dobro (medido e aprovado: 32 px entre blocos, 12 px dentro). Espaço resolve agrupamento antes de borda ou caixa.
- Título fica mais perto do que ele titula do que do bloco de cima.
- Texto corrido: 45 a 75 caracteres por linha (`max-width: 65ch`), entrelinha 1.5 a 1.6.

Padding por densidade (proposta, sobre a escala de 4):

| Densidade | Onde | Controle (alt. × padding horizontal) | Padding de cartão | Entre itens | Entre grupos |
|---|---|---|---|---|---|
| Compacta | tabela, painel de administração, só com mouse | 32 px × 12 px | 12 px | 8 px | 24 px |
| Padrão | sistema, formulário | 40 px × 16 px | 16 px | 12 px | 32 px |
| Confortável | site público, celular | 48 px × 24 px | 24 px | 16 px | 48 px |

- Densidade compacta nunca no celular: o alvo de toque manda (seção 5).
- Botão em pílula (`--raio-total`): padding horizontal de pelo menos metade da altura, para o texto não entrar na curva.
- Conteúdo primeiro: cabeçalho de vista em uma linha só, até 56 px (título pequeno, ações e o botão do painel); a explicação vai num "?" e indicadores e legendas viram uma faixa fina de uma linha ou vão para o painel.
- Filtros e opções moram num painel lateral recolhível à direita (empurra o conteúdo na tela larga, gaveta de baixo no celular), com botão sempre à vista e a contagem de filtros ligados; o menu da esquerda recolhe para só ícones.
- A página não rola para a vista ser entendida: cada vista cabe em 100dvh e só rola por dentro (colunas, listas, Gantt, pilhas de cartões, mestre-detalhe), com cabeçalho grudado onde houver rolagem; teste: conteúdo começa acima de 96 px e `scrollHeight` igual à altura da janela em 1440×900 e 375×812.

## 3. Raio: a conta dos cantos aninhados

Reel "nested corners" (visto e ouvido). Cada canto arredondado é parte de um círculo; os cantos de dentro e de fora devem ter o mesmo centro.

1. Concêntrico: `raio interno = raio externo − borda − padding`. Ex.: cartão 12, padding 4 → botão 8. Com borda de 1 px: 12 − 1 − 4 = 7. A borda conta, porque o raio externo começa na borda de fora.
2. Piso: nunca abaixo da metade do raio externo (cartão 12 → mínimo 6). Abaixo disso os dois cantos deixam de parecer um par.
3. Padding largo: o elemento de dentro volta ao próprio raio. No gráfico do reel, o piso de 6 vale até a distância entre as bordas de uns 15 px (lido no gráfico, aproximado: 1,25 × o raio externo), sobe em linha e chega ao raio próprio quando a distância é o dobro do raio externo (24 px para cartão de 12).

```css
.cartao  { --r: var(--raio-m); --pad: var(--esp-1); border: var(--borda) solid var(--cor-borda);
           border-radius: var(--r); padding: var(--pad); }
/* passos 1 e 2; com padding de 2×R ou mais, use o raio próprio do componente */
.cartao > .botao { border-radius: max(calc(var(--r) / 2), calc(var(--r) - var(--borda) - var(--pad))); }
```

Vale também para arte em camadas: imagem dentro de moldura arredondada, selo dentro de cartão.

## 4. Bordas, sombra e foco

- **Ordem para separar** (reel `designmotionhq`): 1º espaço (§2, proximidade: o olho agrupa o que está perto); se não bastar, 2º mudança de fundo (token de superfície um degrau acima; no escuro, o item abaixo "Modo escuro"); só então 3º linha. Pergunte "espaço ou fundo já resolve?" antes de pôr borda. O bloco do painel com raio e borda de 1 px continua valendo; a ordem vale para o que há dentro dele e entre blocos.
- Linha de separador e contorno de cartão (o que sobra depois da ordem): 1 px com alfa (`--cor-borda`, 0.08 a 0.12), que se mistura a qualquer fundo. Cor sólida cinza fica suja sobre fundo colorido.
- **Um divisor por nível.** Linha entre itens, nunca depois do último: borda do cartão mais linha sob o último item desenha a borda de baixo duas vezes.
- **Divisor de lista recuado.** Quando o item começa com ícone ou avatar, a linha começa no texto, não no ícone; os ícones ficam numa coluna só e a lista se lê como um bloco.
- **Borda forte só para estado.** Contorno de acento ou mais grosso (2 px ou mais) aparece em foco, seleção e erro, nunca em repouso; assim ele significa algo. Detalhes em "Selecionado" (§6) e em "Foco", abaixo.
- Borda de campo de formulário é a exceção de repouso: sem borda o campo parece texto. Precisa de contraste de 3:1 com o fundo (WCAG 1.4.11). Confira com medidor; alfa baixo não passa.
- Modo escuro: profundidade por superfície mais clara, não por sombra.
- Foco: `outline: var(--foco-largura) solid <cor da marca com 3:1>; outline-offset: var(--foco-afastamento);` só em `:focus-visible`. Nunca `outline: none` sem substituto.

## 5. Alvos de toque

- 48 × 48 px no celular (padrão da casa; gravidade por faixa em `regras-numericas-e-passadas.md` §2). O mínimo legal do WCAG 2.2 AA (2.5.8) é 24 × 24 px, mas não é a nossa régua.
- 8 px entre alvos vizinhos.
- Ícone pequeno ganha área com `::before` invisível em volta, sem crescer o desenho.

## 6. Estados

| Estado | Regra |
|---|---|
| Hover | Só em `@media (hover: hover) and (pointer: fine)`; mude cor ou fundo em `--dur-toque`; mova um filho, não o elemento do hover. |
| Foco | Seção 4. Sempre visível no teclado. |
| Ativo (apertado) | `transform: scale(0.97)` em `--dur-toque`. |
| Selecionado | Duas pistas: marca (check) e borda mais grossa (o reel usa 3 px), não só cor. `aria-checked` ou `aria-selected`. |
| Desabilitado | Diz por quê, perto do botão, ligado por `aria-describedby`. |
| Carregando | Menos de 1 s: nada. 1 a 10 s: esqueleto (página) ou spinner (um bloco). Mais de 10 s: barra de progresso com estimativa. Espaço reservado, `aria-busy="true"`. |
| Vazio | Diz o que fazer a seguir, com atalho ("Nada para 'x'. Tente uma busca mais curta" + links). |
| Erro | Junto do campo, diz como corrigir ("Digite um e-mail válido, como nome@exemplo.com"), ligado por `aria-describedby`. |

Esqueleto: estático por padrão, no formato do conteúdo que vem (nunca só cabeçalho e rodapé). Pulso só dentro de `prefers-reduced-motion: no-preference`.

## 7. Movimento: quanto tempo e que curva

| Tipo | Token | Curva | Exemplos |
|---|---|---|---|
| Retorno de toque | `--dur-toque` 120 ms | `--ease-estado` | botão apertado, alternador, check |
| Pequeno que surge | `--dur-menu` 180 ms | `--ease-entra` | tooltip, menu, popover, toast |
| Painel | `--dur-painel` 240 ms | `--ease-entra` | modal, gaveta, cartão que expande, acordeão |
| Troca de tela | `--dur-tela` 280 ms | `--ease-mover` | lista para detalhe, aba para aba |
| Sair | 70% do de entrar | `--ease-entra` | fechar menu: ~125 ms; fechar painel: ~170 ms |

- Limite: interface abaixo de 300 ms. Acima disso, só percurso longo em tela grande, até 400 ms, com motivo escrito.
- Sem animação: ação de teclado repetida, hover de coisa usada o dia todo, rolagem de lista.
- Entrada parte de `scale(0.95)` com `opacity: 0`, nunca de `scale(0)`.
- Cascata: passo de `--dur-cascata` (50 a 70 ms), no máximo 6 itens escalonados; o resto entra junto.
- No máximo 1 ou 2 coisas em movimento chamando atenção por tela.
- Esmaecimento não para no meio: ou some (opacidade 0) ou fica (acima de 0.2).

## 8. Orientação: onde estou e para onde fui

1. **Abrir a partir da origem.** Todo elemento que surge sabe de onde veio: menu e popover com `transform-origin` no lado do botão; modal e detalhe crescem do retângulo do que foi tocado (receitas A e B).
2. **Voltar ao mesmo lugar.** Ao fechar ou voltar: o elemento encolhe para o retângulo de origem, a rolagem volta ao pixel em que estava e o foco volta ao gatilho (receita C). Proposta: o cartão de onde se saiu ganha um realce que esmaece em uns 600 ms, para o olho achar o ponto.
3. **Direção coerente.** Avançar na hierarquia: a tela nova entra pela direita (ou sobe, em folha de baixo); voltar: o inverso. Abas irmãs: deslize para o lado da aba escolhida. Destinos sem relação de lugar: esmaecimento, sem deslize. A mesma regra em todas as telas.
4. **Indicador ativo.** Item atual do menu com duas pistas (cor e peso, barra ou fundo) e `aria-current="page"`. Em abas, uma barra única que desliza até a aba escolhida (receita D).
5. **Trilha.** A partir do segundo nível, trilha (breadcrumb) com links para cada nível acima. Título da página igual ao texto do link que levou a ela.
6. **Etapas.** Fluxo de várias etapas mostra "Passo 2 de 3" e a barra (`<progress value="2" max="3">`). O botão principal fica no mesmo lugar em todas as etapas (`position: sticky; bottom: 16px`).
7. **Revelação progressiva.** Mostre o essencial; detalhes abrem no lugar (acordeão, receita F), não em outra tela.
8. **Mapa.** Página longa (manual, relatório): sumário fixo ao lado que marca a seção visível. Opcional; use quando a página passa de umas 4 telas de rolagem.

## 9. Redução de movimento e desempenho

- Escreva o movimento dentro de `@media (prefers-reduced-motion: no-preference)` ou anule-o em `reduce`. Com redução: deslize, escala e paralaxe somem; fica esmaecimento de até 150 ms ou troca direta. Estado final idêntico.
- Em JS: `const semMovimento = () => matchMedia('(prefers-reduced-motion: reduce)').matches;`.
- Anime só `transform` e `opacity` (e `filter: blur` de poucos px na troca de ícone). Nada de `width`, `height`, `top`, `left`, `margin`, `padding`.
- `will-change: transform` só no elemento que treme, e tire depois; nunca em lista inteira.
- Interrompível: prefira `transition` (que inverte no meio) a `@keyframes` em abrir e fechar. Não dependa do fim da animação para pôr o estado certo. Nunca bloqueie clique durante a animação.
- FLIP: leia todas as medidas antes de escrever qualquer estilo (evita recálculo em cascata).

## 10. Receitas

### A. Popover e menu que nascem do botão

```css
[popover].menu {
  transform-origin: top left;           /* lado do botão; Radix: var(--radix-popover-content-transform-origin) */
  transition: opacity var(--dur-menu) var(--ease-entra),
              transform var(--dur-menu) var(--ease-entra),
              overlay var(--dur-menu) allow-discrete,
              display var(--dur-menu) allow-discrete;
}
[popover].menu:not(:popover-open) { opacity: 0; transform: scale(0.95); }
@starting-style { [popover].menu:popover-open { opacity: 0; transform: scale(0.95); } }
@media (prefers-reduced-motion: reduce) { [popover].menu { transform: none !important; } }
```

O mesmo vale para `<dialog>` trocando `:popover-open` por `[open]`. `dialog.showModal()` já põe o foco dentro e, ao fechar, os navegadores devolvem o foco ao gatilho (Safari teve falha nisso; teste). Defina `closedby="any"` quando clicar fora deve fechar.

### B. Cartão que vira detalhe e volta (View Transitions, com reserva)

```js
function comTransicao(atualizar, direcao) {
  if (!document.startViewTransition || semMovimento()) { atualizar(); return null; }
  document.documentElement.dataset.direcao = direcao;          // 'avancar' ou 'voltar'
  const t = document.startViewTransition(atualizar);
  t.finished.finally(() => delete document.documentElement.dataset.direcao);
  return t;
}

function abrirDetalhe(cartao) {
  salvarLugar();                                               // receita C
  cartao.style.viewTransitionName = 'item-aberto';             // nome só no cartão clicado
  comTransicao(() => {
    cartao.style.viewTransitionName = '';
    mostrarDetalhe(cartao.dataset.id);                         // a capa do detalhe tem view-transition-name: item-aberto
  }, 'avancar');
}

function voltarParaLista(id) {
  let cartao;
  const t = comTransicao(() => {
    mostrarLista();
    restaurarLugar();                                          // rola ANTES da foto final: o cartão volta ao mesmo pixel
    cartao = document.querySelector(`[data-id="${id}"]`);
    cartao.style.viewTransitionName = 'item-aberto';
  }, 'voltar');
  t?.finished.finally(() => { if (cartao) cartao.style.viewTransitionName = ''; });
}
```

```css
::view-transition-group(*) { animation-duration: var(--dur-tela); animation-timing-function: var(--ease-mover); }
:root[data-direcao="avancar"]::view-transition-old(root) { animation: var(--dur-tela) var(--ease-entra) both vt-sai-esq; }
:root[data-direcao="avancar"]::view-transition-new(root) { animation: var(--dur-tela) var(--ease-entra) both vt-entra-dir; }
:root[data-direcao="voltar"]::view-transition-old(root)  { animation: var(--dur-tela) var(--ease-entra) both vt-sai-dir; }
:root[data-direcao="voltar"]::view-transition-new(root)  { animation: var(--dur-tela) var(--ease-entra) both vt-entra-esq; }
@keyframes vt-entra-dir { from { transform: translateX(32px);  opacity: 0; } }
@keyframes vt-entra-esq { from { transform: translateX(-32px); opacity: 0; } }
@keyframes vt-sai-esq   { to   { transform: translateX(-32px); opacity: 0; } }
@keyframes vt-sai-dir   { to   { transform: translateX(32px);  opacity: 0; } }
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none !important; }
}
```

- Cada `view-transition-name` precisa ser único na tela; dois iguais cancelam a transição.
- A direção usa atributo no `<html>` em vez de "types" porque o Firefox 144 ainda não tem types.
- React: a atualização tem de terminar dentro do callback (`flushSync`) ou use a skill `react-view-transitions`.
- Site de várias páginas (sem SPA): `@view-transition { navigation: auto; }` nas duas páginas e o mesmo nome único (ex.: `view-transition-name: item-123`) no cartão e na capa. O navegador já cuida da rolagem ao voltar.

Reserva com FLIP (navegador sem View Transitions, ou painel por cima da lista):

```js
let gatilho = null;
const medidaDe = (a, b) => `translate(${a.left - b.left}px, ${a.top - b.top}px) scale(${a.width / b.width}, ${a.height / b.height})`;

function abrirDoCartao(cartao, painel) {               // painel com transform-origin: top left
  gatilho = cartao;
  const de = cartao.getBoundingClientRect();           // First
  painel.hidden = false;
  const para = painel.getBoundingClientRect();         // Last
  if (semMovimento()) return;
  painel.animate([{ transform: medidaDe(de, para), opacity: 0.4 }, { transform: 'none', opacity: 1 }],
                 { duration: 240, easing: 'cubic-bezier(0.05, 0.7, 0.1, 1)' });   // Invert + Play
}

async function fecharParaOCartao(painel) {
  const de = painel.getBoundingClientRect();
  const para = gatilho.getBoundingClientRect();        // mede de novo: o cartão pode ter mudado de lugar
  if (!semMovimento()) {
    await painel.animate([{ transform: 'none', opacity: 1 }, { transform: medidaDe(para, de), opacity: 0.4 }],
                         { duration: 170, easing: 'cubic-bezier(0.05, 0.7, 0.1, 1)' }).finished.catch(() => {});
  }
  painel.hidden = true;
  gatilho.focus({ preventScroll: true });
}
```

Escala deforma texto: anime a caixa (fundo) e faça o conteúdo aparecer por opacidade a partir de uns 60% do tempo.

### C. Rolagem e foco voltam ao ponto exato

SPA (uma página que troca de tela):

```js
function salvarLugar() {
  history.replaceState({ ...history.state, rolagem: scrollY, foco: document.activeElement?.id || null }, '');
}
function restaurarLugar() {
  const s = history.state || {};
  scrollTo(0, s.rolagem ?? 0);
  if (s.foco) document.getElementById(s.foco)?.focus({ preventScroll: true });
}
```

- Cada cartão clicável tem `id` estável. Se o framework já restaura a rolagem (React Router `<ScrollRestoration />`, Next.js), use o dele e só acrescente o foco.
- `history.scrollRestoration = 'manual'` só quando o próprio código cuida da rolagem.
- Várias páginas: o navegador restaura sozinho. Se falhar (conteúdo que chega tarde), primeiro reserve a altura; se ainda falhar, o atalho do reel, com chave por página:

```js
addEventListener('pagehide', () => sessionStorage.setItem('y:' + location.pathname, scrollY));
addEventListener('pageshow', () => scrollTo(0, +sessionStorage.getItem('y:' + location.pathname) || 0));
```

### D. Indicador ativo que desliza

```html
<nav class="abas"> <a href="/a" aria-current="page">Início</a> <a href="/b">Produtos</a> <span class="abas__marca" aria-hidden="true"></span> </nav>
```

```css
.abas { position: relative; display: flex; gap: var(--esp-2); }
.abas__marca { position: absolute; left: 0; bottom: 0; height: 2px; width: 100px; background: currentColor;
               transform-origin: left; transition: transform var(--dur-menu) var(--ease-mover); }
@media (prefers-reduced-motion: reduce) { .abas__marca { transition: none; } }
```

```js
function moverMarca(nav) {
  const ativo = nav.querySelector('[aria-current="page"], [aria-selected="true"]');
  if (!ativo) return;
  nav.querySelector('.abas__marca').style.transform =
    `translateX(${ativo.offsetLeft}px) scaleX(${ativo.offsetWidth / 100})`;
}
// chame ao carregar, ao trocar de aba e no resize
```

### E. Selo de notificação (reel "perfect badge", visto e ouvido)

Regras do reel: (1) limite de 99+: a forma não cresce sem fim; (2) preso ao canto do ícone: o ícone nunca anda quando o número muda de 1 para 3 dígitos, o selo cresce para dentro (para a esquerda); (3) contagem e status são objetos diferentes: vermelho = agir agora (número), verde = online (ponto sem número); (4) ponto diz "mudou", número diz "quanto": nunca os dois na mesma linha; (5) some no instante em que a pessoa abre a tela; selo que fica treina a ignorar todos; (6) o número sobe contando, nunca pisca em 0 antes do novo valor (lê-se como erro); (7) selo só no que pede decisão: selo em tudo tira o sentido da cor.

```css
.icone { position: relative; }
/* âncora fixa em px na direita: o selo cresce para a esquerda e o ícone não anda (% no translate faria o selo andar) */
.selo { position: absolute; top: -6px; right: -6px;  /* proposta de tamanho */
        min-width: 18px; height: 18px; padding: 0 5px; border-radius: var(--raio-total);
        font: 600 11px/18px system-ui; font-variant-numeric: tabular-nums; text-align: center; }
```

```js
const textoDoSelo = (n) => (n > 99 ? '99+' : String(n));
```

Acessibilidade: o botão diz o total por extenso (`aria-label="Notificações, 12 não lidas"`); atualização com uma frase em `role="status"`, nunca só o número. Animação: um "pulo" de `scale(1.15)` em `--dur-menu` só quando o número sobe.

### F. Acordeão (exceção à regra do transform)

```css
.secao__corpo { display: grid; grid-template-rows: 0fr; transition: grid-template-rows var(--dur-painel) var(--ease-mover); }
.secao[data-aberta] .secao__corpo { grid-template-rows: 1fr; }
.secao__corpo > div { overflow: hidden; }
@media (prefers-reduced-motion: reduce) { .secao__corpo { transition: none; } }
```

Anima layout: use só em bloco pequeno. Bloco grande abre sem animação de altura (só esmaecimento do conteúdo).

### G. Cascata

```css
@media (prefers-reduced-motion: no-preference) {
  .lista > * { animation: entra var(--dur-painel) var(--ease-entra) both;
               animation-delay: calc(min(var(--i, 0), 6) * var(--dur-cascata)); }
}
@keyframes entra { from { opacity: 0; transform: translateY(8px) scale(0.98); } }
```

Cada item recebe `style="--i: 0"`, `1`, `2`... O sétimo em diante entra junto com o sexto.

### H. Linha que passa pelos ícones (trilha, linha do tempo, conector)
Erro recorrente (numa trilha de etapas): cada item desenhava o próprio pedaço de linha com `viewBox` 0..100 e `preserveAspectRatio="none"`, dobrando em 50% da altura; com cartões de alturas diferentes a dobra caía fora dos nós.
- Um SVG só, absoluto sobre a caixa da lista (`position: relative`), fora do `<ol>`/`<ul>` (lista só tem `<li>`), com `aria-hidden="true"`.
- Segmentos de centro de nó a centro de nó, medidos: some `offsetLeft`/`offsetTop` subindo pelos `offsetParent` até a caixa, mais `offsetWidth/2` e `offsetHeight/2`. Use `offset*`, não `getBoundingClientRect`, quando há animação de entrada com `transform` (ela mediria o meio da animação).
- Meça de novo com `ResizeObserver` na caixa e quando os itens mudarem. Nó escondido (sem `offsetParent`, como na letra ampliada) = não desenhe a linha.
- Vale igual para seta que aponta um alvo, selo preso ao canto e ícone dentro de círculo: a posição vem do elemento acompanhado (âncora, `place-items: center`, medida), nunca de `top: 37%` acertado num só tamanho.
- Conferência: para cada nó, distância entre o centro do nó e o segmento < 1 px, medida por JavaScript em 375, 768 e 1440 px, com textos de alturas diferentes e com letra ampliada.

## 11. Nomes de animação para pedir à IA

Reel "Animation Patterns Overview" (só imagem; sem fala nem números). Use o nome exato no pedido.

| Nome | O que é | Na interface |
|---|---|---|
| Gooey | formas que derretem uma na outra | botão que se divide em opções; raro, decorativo |
| Slide in | entra por uma borda | gaveta, toast, tela nova (seção 8, direção) |
| Spring pop | passa um pouco do tamanho e assenta | confirmação, curtir, selo que sobe |
| Stagger | um depois do outro | lista e grade que chegam (receita G) |
| Shared element | o cartão se transforma no detalhe | lista para detalhe e volta (receita B) |
| Ripple | onda a partir do toque | retorno de toque em botão |
| Path draw | o traço se desenha | gráfico de linha, check de sucesso, ícone |
| Marquee | faixa que corre de lado sem parar | logos de parceiros; precisa de pausa e para em redução de movimento |
| Tilt | inclina em direção ao cursor | cartão de destaque, só com mouse |

Outros nomes úteis (das fontes da web): FLIP (técnica da receita B), container transform (cartão que vira tela, nome do Material), shared axis (troca com deslize num eixo, avançar e voltar), fade through (some e surge, destinos sem relação), crossfade (troca no mesmo lugar).

## 12. As 10 dicas de formulário e fluxo (reel "10 design tips", visto e ouvido)

1. Botão principal sempre no mesmo lugar: a mão decora a posição. `.cta { position: sticky; bottom: 16px; width: 100%; }`.
2. Rótulo acima do campo, nunca só placeholder (some ao digitar). `<label for="email">`.
3. Erro explica a correção: "Digite um e-mail válido, como nome@exemplo.com" vence "Entrada inválida".
4. Voltar preserva a rolagem (receita C).
5. Progresso em fluxo de etapas: "Passo 2 de 3" + `<progress>`; reduz a ansiedade e o abandono.
6. Selecionado óbvio: check + borda, não só cor.
7. Ação destrutiva separada: Excluir longe de Salvar (`justify-content: space-between`), como texto vermelho sem fundo.
8. Vazio ensina o próximo passo.
9. Botão desabilitado diz por quê.
10. Linha legível: 45 a 75 caracteres, `max-width: 65ch; line-height: 1.6`.

## Acabamento (ideias do ECC make-interfaces-feel-better, adaptadas)
- Título com `text-wrap: balance`; texto curto com `pretty`; nunca em texto longo ou código.
- Nunca `transition: all`: liste as propriedades. `will-change` só em transform, opacity e filter, e só se houver tranco no 1º quadro.
- Ícone assimétrico (play, seta, estrela): ajuste óptico de 1 a 2 px, de preferência corrigindo o SVG.
- Imagem sobre fundo parecido: contorno interno de 1 px preto ou branco com alfa 10%, nunca na cor da marca.
- Troca de ícone: esmaecer com escala pequena, nunca aparecer de repente.
- Ficam os nossos números: alvo de toque de 48 px e a fórmula de raio desta skill.

## Aparelho fraco (ideia do ECC motion-foundations, adaptada)
- Com `navigator.hardwareConcurrency <= 4` ou redução de movimento ligada: só animação essencial e duração do token `instant`. A decisão fica numa função única (`deveAnimar({essencial})`) no código do site ; confira na documentação da biblioteca de animação antes de usar a configuração dela.
- Animação decorativa fora da tela não roda.

## 13. Gesto, preferências do sistema, tipografia e rótulos (HIPÓTESE)

Veio de uma skill de terceiro, `apple-design` (resumo de palestras da WWDC; autor e licença desconhecidos). Fonte primária que sustenta o gesto: "Designing Fluid Interfaces", WWDC 2018. Ideias reescritas, sem cópia. Vale só onde existir o caso (elemento arrastável, tela com texto). Uma fonte só: o revisor mede em uso real e o resultado vai para `melhorias/direcao-de-design.md`.

### Gesto (só em elemento que o dedo arrasta: folha de baixo, carrossel, painel)
- Arrasto 1:1: o elemento acompanha o ponteiro o tempo todo, a partir do ponto onde foi pego (guarde o deslocamento do clique). `pointerdown` com `setPointerCapture`; guarde as últimas posições com o tempo para ter a velocidade ao soltar.
- Retorno no `pointerdown`, não no `click`: aperto visível na hora (`:active` com escala 0,97 em `--dur-toque`). Resposta só no fim do gesto parece morta.
- Ao soltar, projete onde o gesto pararia (posição + velocidade/1000 × 0,998 / (1 − 0,998)) e escolha o ponto de parada mais perto da projeção, não do ponto de soltura. Entregue a velocidade do dedo à animação final, para não haver costura entre arrastar e animar.
- Interrupção: a nova animação parte do valor que está na tela agora (leia o `transform` vivo), nunca do alvo anterior.
- Borda: resistência crescente em vez de parada seca (elástico).
- Mola só no gesto: sem quique por padrão; um quique pequeno apenas quando o gesto trouxe inércia (soltar com impulso). Transição comum segue com `--dur-*` e o teto de 300 ms.
- Detecte toque e arrasto juntos desde o primeiro movimento (limiar de uns 10 px) e cancele o que perder.

### Preferências do sistema
- `prefers-contrast: more`: fundo sólido e borda definida. `prefers-reduced-transparency: reduce`: sem desfoque nem translucidez. O suporte varia entre navegadores: confira antes de depender. Se o produto tiver botão de contraste próprio, ele continua valendo.

### Tipografia (Padrão, até o `perfil-design.md` ou o manual da marca dizer outra coisa: Montserrat e Open Sans)
- Espaço entre letras por tamanho: apertado só em título grande (de uns 40 px para cima), perto de 0 no corpo, levemente aberto em texto pequeno. Entrelinha menor no título grande e maior no corpo.
- Espaço e tamanho em `rem` ou `em`, para o layout acompanhar a letra ampliada.

### Rótulos e revisão
- Nomeie pelo conteúdo ("Progresso"), não por guarda-chuva ("Início"). Se o controle precisa de rótulo para ser entendido, o mapeamento está fraco. Texto que só repete ou indica algo que a tela já mostra sai (reprovado: um rótulo de nível com a idade repetida embaixo).
- Grave a interação e reveja em câmera lenta ou quadro a quadro: o que não aparece na velocidade normal aparece aí.

### Diverge (nada foi trocado; vale a regra atual até o usuário arbitrar)
- "Spring pop" da §11 (passa do tamanho em confirmação e curtir): a skill e o unslop dizem que quicar sem inércia no gesto parece errado. Mantido.
- Materiais translúcidos com `backdrop-filter`, fonte do sistema como padrão e háptico não entram: marca e manual do produto mandam, e o suporte de vibração no iPhone é fraco.
