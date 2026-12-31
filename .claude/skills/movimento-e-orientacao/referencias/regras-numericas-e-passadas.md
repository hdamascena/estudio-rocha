# Regras numéricas e passadas de tela

Completa `regras-de-ui.md` sem repetir: lá ficam tokens, raio, bordas, estados e receitas. Lições do usuário (`melhorias/direcao-de-design.md`) e o `DESIGN.md` da marca valem sobre isto. **REGRA** tem fundamento reconhecido; **HIPÓTESE** veio de referência em vídeo e vale até a prática dizer o contrário (registre o resultado em `melhorias/direcao-de-design.md`).

## 1. Espaço 8/16/24 (REGRA)
- Núcleo da escala de 4 (`regras-de-ui.md` §2): 8 dentro do grupo, 16 de respiro (padding padrão de cartão e controle), 24 entre grupos. 4 e 12 só em ajuste fino de componente (ícone e texto, chip); 32 a 64 entre seções. Página de documento usa 32 entre blocos e 12 dentro.
- Uma margem só por coluna: tudo começa na mesma linha vertical. Cartão com padding igual nos 4 lados (HIPÓTESE, `Dgig3Y7J2PI`).

## 2. Alvo de toque 48 px (REGRA)
- 48 × 48 px no celular (Material Design) e 8 px entre alvos. A área pode crescer com padding ou `::before` sem crescer o desenho.
- Gravidade na revisão: abaixo de 24 px sem folga, BLOQUEANTE (WCAG 2.2 AA, 2.5.8); de 24 a 43, ALTO; de 44 a 47, MÉDIO. No desktop, só com mouse, o piso é 24.

## 3. Peso visual de Arnheim (HIPÓTESE, `DgfL8uCK_BK`)
- Peso = tamanho + escuridão + saturação + distância do centro. Equilibre peso, não número de elementos: um acento pequeno e vivo segura uma massa grande do outro lado (alavanca).
- Nenhuma metade da tela (esquerda/direita, cima/baixo) com mais de ~60% da massa escura; mais peso embaixo do que em cima (base ancorada).
- Medir: captura em cinza, escuridão média de cada metade. Achado no máximo MÉDIO. Junto do 60-30-10 do agente; nunca passa por cima de contraste nem de regra da marca.

## 4. Tabela responsiva (HIPÓTESE, `DgX9B82udcj`)
- Junte o que se lê junto: nome e e-mail numa coluna, com iniciais no lugar de foto (foto de menor só com autorização).
- Coluna que repete o mesmo valor em toda linha sai; mostre só a exceção ou o alerta.
- Status parado vira rótulo de ação (o texto é da skill `redator`). Ação rara vai para menu `...` com nome acessível.
- Linhas só horizontais, com a `--cor-borda` de `regras-de-ui.md` §4 (um divisor por nível); sem linha vertical entre colunas, porque colunas alinhadas já se separam sozinhas (reel `designmotionhq`).
- Busca ou filtro de pendências acima da tabela.
- Abaixo de 768 px cada linha vira cartão com rótulo em cada valor. Tabela de comparar números pode rolar dentro do próprio contêiner, com a 1ª coluna fixa (exceção de reflow do WCAG 1.4.10); a página nunca rola para o lado.

## 5. As 9 passadas, nesta ordem (HIPÓTESE, Unslop, `DgpYSw2CIRp`; ordem conferida no repositório do autor; auditoria de sinais, modos e direção em `sinais-de-slop.md`)
Para tela pronta que parece genérica ou revisão ampla. Uma passada por vez, captura antes e depois.
1. Espaço: §1 e §2.
2. Cor: tokens por função, 60-30-10, contraste.
3. Ícones: uma família, um tamanho e um traço; botão só de ícone com nome.
4. Texto: só apontar duplicado ou longo; quem reescreve é a skill `redator`.
5. Tipo: escala da marca, até 2 famílias, 45 a 75 caracteres por linha.
6. Layout: grade, alinhamento, §3 e §4.
7. Detalhes: raio concêntrico, borda (ordem espaço, fundo, linha; um divisor por nível, `regras-de-ui.md` §4), foco, estados.
8. Visuais: imagem e ilustração; direção editorial só como no §6.
9. Movimento: regras 1 a 7 do `SKILL.md`.

O revisor mede nas fases dele; a ordem serve a quem corrige.

## 6. Direção editorial (HIPÓTESE, `DdYaD4-xsQh`): só landing page e campanha
- Recorte ampliado do sujeito sobrepondo a manchete; fundo como cena inteira com o conteúdo em camadas; recortes ondulados, com tipografia e botões no mesmo estilo.
- Nunca em painel, dashboard, formulário ou tela de uso diário.
- É redesenho: amostra aprovada pelo usuário antes do código. Texto sobre a cena com 4,5:1; a sobreposição não cobre texto nem controle (`elementFromPoint`); pessoa recortada segue a regra de imagem de menores.

## 7. Carregando (tempos: REGRA 12 do `SKILL.md`; escolha do loader: HIPÓTESE, `Df89deNqJAU`)
| Situação | Loader |
|---|---|
| Menos de 1 s | nada |
| Página ou lista, 1 a 10 s | Skeleton Shimmer no formato do conteúdo; brilho só com `prefers-reduced-motion: no-preference`, estático com `reduce` |
| Texto sendo gerado ou atualizado | Text Shimmer no próprio rótulo, com `aria-busy` e aviso em `aria-live` ao terminar |
| Mais de 10 s, percentual real | Percent Bar com `role="progressbar"` e `aria-valuenow`; sem percentual real, barra indeterminada com mensagem, nunca número inventado |
| Um bloco ou botão | Spinner Arc pequeno, reservando o espaço |

Os outros 15 do catálogo (Bouncing Ball, Orbit, Liquid Fill e afins) não entram em carregamento de dados; só em peça de campanha ou vídeo.
