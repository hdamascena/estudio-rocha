# Bibliotecas de referência e método de trabalho (animação e corte)

Consulta sob demanda; não vem carregada. Ideias tiradas de um lote de vídeos de referência.

Marcação: **CONFIRMADO** é fato de ferramenta conferido na fonte. **HIPÓTESE** é prática tirada de referência, a validar com resultado (retenção, aprovação do usuário) antes de virar regra.

## 1. Bibliotecas oficiais de referência (só consulta; nada se copia nem se instala)
Use uma referência por vez, no passo 1 do caminho da peça (`oficio-animacao`, seção 3). O que se leva é a ideia de movimento, nunca a arte, a marca ou o texto de outro criador.
- **Prompt Motion**, https://promptmotion.org (CONFIRMADO): galeria de motion design feito com o Claude Opus (showreels, lançamento de produto, UI motion, explicativos, cenas 3D, jogos). Cada vídeo mostra o prompt ou a skill usada e aponta para o post original do criador. Filtros por categoria e por "Prompt" ou "Skill". Serve para ver como um movimento foi pedido e traduzir para HyperFrames + GSAP. Prompt de terceiro é ponto de partida: reescreva com a ficha da marca.
- **Eyecandy**, https://eyecannndy.com (três "n"; CONFIRMADO): "Visual Technique Library", catálogo de técnicas visuais com exemplos em vídeo, por categoria (Dolly Zoom, Match Cut, Match Motion, Parallax, Speed Ramp, Scale Shift, Masking, Morphing, Split Screen, Freeze Frame, Floating UI, Typography, Transitions, entre ~120). Serve para dar nome ao movimento no plano de planos (passo 3) e mostrar ao usuário o que se quer antes de animar. O site barra acesso automatizado sem navegador comum (respondeu 403 a um pedido simples).

## 2. Ciclo story → spec → proof → final (HIPÓTESE)
Não é etapa nova: dá nome ao caminho que já existe e proíbe pular a prova.
| Fase | No nosso caminho | Pronto quando |
|---|---|---|
| story | por cena, a ideia que o espectador precisa entender (`hyperframes/references/story.md`) | uma frase por cena |
| spec | plano de planos com números: tempos de `midia/tempos.json`, posições, curvas de `oficio-motion.md` 2b, nome do movimento (`hyperframes/references/spec.md`) | nenhum adjetivo sem número |
| proof | trecho curto: `npx hyperframes snapshot --at`, `preview`, `build.mjs` com 0 achados, `checar-parado.py` | visto em velocidade normal, sem nada que incomode à primeira vista |
| final | render completo pelo `finalizador-animacao` e `checar-video.sh` | 0 FALHA antes do revisor |
Prova que reprova volta à spec, não ao render inteiro.

## 3. Vida contínua, pivôs reais, relógio único (princípios do `rossark0/rossark-motion-skill`, MIT; só os princípios, o código é React Native/SwiftUI e não serve)
CONFIRMADO no README do repositório; o ganho no elenco 2D é HIPÓTESE.
- **Um relógio para a cena inteira:** no HyperFrames é a timeline (`V.ligar` recebe o relógio do `renderAt`). Nada de tween com relógio próprio.
- **Pivôs reais:** cada parte gira em volta da articulação dela (ombro, cotovelo, pescoço), nunca do centro do desenho. No kit isso já é o rig; peça nova segue o mesmo.
- **Vida que não para, com contexto (não é 100% tudo em movimento):** pausa dramática intencional (cena congelada antes do evento) pode ter todo mundo parado; nela ficam vivos só câmera, fundo e elementos de comunicação. Durante explicação, personagens só com "umas coisinhas" (idle leve) ou só câmera. Em toda a animação algum elemento se move, e os elementos de comunicação (título, legenda, selo) e o background (público, luz) têm microanimação suave (escala até 1,5%, brilho até 6%, sem flash), nunca estático e chato. Objeto que "espera" no ar entra de fora da cena em vez de ficar congelado, e flutua de leve. Antes: respirar, piscar, olhar em volta, trocar o peso entre falas. Personagem nunca congela (casa com o limite de 2,0 s do `checar-parado.py`). A vida não pode tirar o pé de apoio do lugar (`estrutura-corporal-2d`, regra 4).
- **Follow-through:** partes que vêm atrás (cabeça, antebraço, cabelo, objeto na mão) chegam um tempo depois.
- **Caminho suave entre poses-chave:** passar pelas poses, sem parar morto em cada uma com tween próprio; rosto não troca de expressão por corte seco.
- **Amplitude pequena e curva forte;** nem tudo ao mesmo tempo (dessincronize as partes); piscada longa o bastante para não piscar a tela; sem fresta onde duas formas se encontram.

## 4. Eye Trace (Walter Murch) nas trocas de plano (HIPÓTESE)
Eye trace é um dos critérios de corte de Walter Murch (livro "In the Blink of an Eye"). Regra prática: o ponto de interesse do plano seguinte começa onde o olho do espectador terminou no anterior.
- **Animação:** o elemento que abre a cena nova nasce perto do último foco da anterior; se precisar mudar de lado, conduza o olho com um movimento antes do corte. No vertical, o foco fica na faixa central dos dois lados do corte.
- **Corte de vídeo gravado (`editor`):** ao trocar de take, de câmera ou ir para B-roll ou tela, o assunto do plano seguinte fica perto da posição do assunto do plano que sai; mudança grande de posição pede corte no movimento.
- **Como provar:** na folha de quadros, último quadro de um plano ao lado do primeiro do seguinte; marque os dois focos.

## 5. Vídeo generativo pontual: Character Sheet + Location Sheet (HIPÓTESE)
Fora do eixo principal (o eixo é HyperFrames + Three.js + GSAP). Só para cena abstrata, personagem inventado ou produto, com o sim do usuário para qualquer crédito.
- Antes de gerar, uma folha do personagem (6 ângulos, turnaround) e uma folha do lugar; todo take parte das duas, para não mudar rosto, roupa e cenário entre planos.
- Prompt multi-shot: `[Shot 1]`, `[Shot 2]` com duração, movimento de câmera nomeado e som (`No music` quando a trilha entra depois).
- **Nunca** com foto, rosto ou nome de menor, nem de pessoa real sem autorização (`imagem-de-menores`).
