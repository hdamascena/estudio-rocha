---
name: direcao-de-video
description: Direção de vídeo, do conceito ao corte final - intenção e emoção de cada cena, storytelling (arco, lacunas de curiosidade, pico e fecho), ritmo e montagem, câmera, atuação, som e texto, com nota de direção por cena e checklist de direção para quem produz e para quem revisa. Use antes de escrever o roteiro, ao montar o storyboard, ao passar a ordem a animador, finalizador, editor ou sonoplasta, e ao revisar qualquer vídeo, longo ou short.
---

# Direção de vídeo

A direção é um método que a conversa principal aplica e que cada agente de vídeo lê; não é um agente. Motivo (guia da Anthropic: comece pela solução mais simples e só some complexidade quando precisar; skill carrega o procedimento que qualquer agente aplica, subagente serve a trabalho pesado, isolado ou em paralelo, e sistema com vários agentes gasta cerca de 15 vezes mais tokens que um chat): a direção atravessa roteiro, animação, som e revisão com o mesmo contexto, e um agente à parte só somaria entrega de contexto e custo. O olhar independente já existe no `revisor-video`, que confere a direção pelo checklist abaixo. O estilo e a identidade vêm de `perfil-edicao.md`, `perfil-design.md` e `marcas/<marca>/ficha.md`; o nicho e o público, de `studio.md`.

Esta skill manda no QUE cada cena quer causar e COMO o vídeo conduz quem assiste; as skills irmãs mandam na execução: `roteirista` (texto e estudo), `coordenacao-video` (quem faz o quê), `oficio-animacao`, `movimento-e-orientacao` (câmera e olho), `produtor-midia` e `sonoplasta` (som). Em choque entre regras, vale a ordem de `roteirista/referencias/short-que-ensina.md` (conhecimento verdadeiro, depois a história, depois forma e custo).

## Os nove pontos de direção (cada cena responde a todos; o detalhe técnico de cada um vai ao roteiro de produção)
1. **Intenção.** Uma frase: o que o espectador deve entender, sentir ou fazer ao fim da cena. Cena sem intenção é cortada.
2. **Ponto de vista e personagem.** Quem conta, quem quer o quê, o que atrapalha. Personagem com nome e desejo; nada de "o usuário" genérico.
3. **Storytelling.** Arco com início, meio e fim; uma lacuna de curiosidade aberta cedo (nos 3 primeiros segundos no short) e fechada só no momento de maior valor; o pico no meio ou perto do fim e um fecho que fecha o gancho (`roteirista/referencias/storytelling-neurociencia.md`, com o nível de evidência de cada padrão).
4. **Ritmo e montagem.** Uma informação nova a cada 2 s no short; no longo, picos com respiros. Corte só em troca de cena, casado pela emoção, pela história e pela linha do olhar (regra dos seis de Murch como orientação de ofício, não ciência).
5. **Câmera e enquadramento.** Câmera contínua com ease-in-out, antecipando a palavra, parada na leitura; herói grande no primeiro quadro (`.claude/skills/movimento-e-orientacao/referencias/video-curto-guia-o-olho.md`).
6. **Atuação e física.** Pose, peso, olhar e reação do personagem coerentes com a intenção; o movimento real vem da referência reunida e conferida, e os objetos obedecem à física. Padrão, até o `perfil-edicao.md` dizer outra coisa: erro sem riso.
7. **Som.** Voz natural sem desacelerar, trilha que sustenta a emoção sem competir, efeitos com intenção, silêncio como pausa dramática curta e nunca buraco de som; emenda do loop.
8. **Texto e gráfico.** Uma mensagem por vez, hierarquia clara, palavra-chave em destaque, dentro da zona segura; o texto confirma o que a imagem mostra.
9. **Fecho e loop.** Regra de bolso repetida, pergunta que convida a tentar ou a comentar, último quadro igual ao primeiro, marca em faixa pequena (sem tela de fim).

## Roteiro de produção
Depois do roteiro de texto aprovado e antes da voz e da animação, a direção escreve `roteiro-de-producao.md` na pasta do trabalho, pelo modelo `referencias/modelo-roteiro-de-producao.md`, com o detalhe necessário para uma produção e um pós-processamento de alto nível. Ele traduz a história em ordens técnicas com número, para o executor não perguntar nem inventar:
1. **Neurociência e comportamento:** ação desejada, curva de atenção e emoção, carga cognitiva (um foco por quadro), onde o olho está em cada cena, voz e texto sem redundância desnecessária, sinais de forma onde a cor carrega sentido (daltonismo), lacunas e o que não se afirma; cada decisão com nível (EVIDÊNCIA, PADRÃO, OFÍCIO, CASA ou HIPÓTESE).
2. **Mapa de tempo** mestre (imagem, voz, som, câmera, luz, texto e responsável por cena), **câmera**, **movimento e física** (referências, objetos, contato), **luz e cor** (fonte, paleta em hex, contraste), **áudio** (voz, trilha, cue sheet de efeitos, mix e master em LUFS e dBTP, emenda do loop), **texto e tipografia**, **pós-processamento e exportação** (cor, arquivo mestre, derivados por rede, medições de aceite), **entregas por especialista**, **testes de aceite** e **riscos**.
3. Legenda de short: `referencias/legenda-de-short.md`; enquadramento, vida, congelamento e loop: `.claude/skills/oficio-animacao/referencias/enquadramento-vida-e-loop.md`; revisão por imagens antes do render: `referencias/storyboard-de-revisao.md`.
4. O áudio parte da especificação do `sonoplasta`; câmera e loop seguem `.claude/skills/movimento-e-orientacao/referencias/video-curto-guia-o-olho.md`.
5. Portão: `python ferramentas/checar-roteiro.py projetos/<ep>/trabalho --tipo short --producao` (falha se faltar seção, número ou o nível das decisões) e o parecer técnico do `revisor-video`; só então `--conferido`, a voz e a animação.

## O que a direção produz
- **Direção geral** (uma página no `roteiro.md`, seção "Direção"): promessa, emoção-alvo, curva de atenção (onde está o pico e onde estão os respiros), lacunas de curiosidade abertas e fechadas, tom e referência de estilo.
- **Nota de direção por cena** (no storyboard, modelo em `referencias/nota-de-direcao.md`): intenção, o que o espectador pensa e sente, lacuna que abre ou fecha, câmera e enquadramento, ritmo e corte, atuação, som, texto e transição.
- **Briefing de direção ao executor** (animador, finalizador, editor, sonoplasta): a intenção da cena em uma frase, o que NÃO pode mudar, os números prontos e a nota da cena; nunca uma instrução solta. Mudança que mexe na intenção volta ao roteiro (regra da `coordenacao-video`).

- **Ficha de cena (espaço, câmera no espaço, corpo, técnica e aceite):** `referencias/ficha-de-cena.md`, para toda cena em que um corpo se move ou a relação espacial é a lição; ela exige layout e blocking aprovados pelo usuário antes da animação completa.

## Checklist de direção (conferido por quem produz e por quem revisa)
- [ ] Toda cena tem intenção e ela aparece na tela e na voz.
- [ ] Há uma lacuna aberta nos 3 primeiros segundos (short) ou no primeiro minuto (vídeo longo) e ela é fechada no fecho; o espectador nunca fica sem uma pergunta aberta no meio.
- [ ] Início, meio e fim; contexto dito antes do problema; causa antes da dica; demonstração com antes e depois.
- [ ] O pico está onde a nota diz e o fecho fecha o gancho.
- [ ] Câmera, ritmo e corte seguem as notas (sem corte no mesmo plano; em fala gravada vale `.claude/agents/editor.md`; sem movimento brusco, novidade a cada 2 s no short).
- [ ] A atuação do personagem bate com a intenção e com a referência de movimento.
- [ ] Som sem buraco, voz natural, trilha sob a voz, loop emendado.
- [ ] Texto: uma mensagem por vez, na zona segura, sem repetir a fala.
- [ ] Nenhuma afirmação além do que o estudo sustenta.
Falha em item de roteiro, intenção ou storytelling é BLOQUEANTE e volta ao roteirista; falha de execução (câmera, texto, som) vai ao executor, com a nota da cena.

## Quando criar um agente de direção
Só se, medido, a revisão pelos agentes atuais não bastar (por exemplo, o mesmo defeito de direção voltar em 3 vídeos seguidos) ou se um trabalho de direção virar longo e isolado o bastante para justificar o custo de um agente (leitura de muitos vídeos de referência em paralelo, por exemplo). Nesse caso, um agente só de leitura que revisa roteiro e nota de direção, usando esta skill, e o usuário decide.

## Fontes e certeza
Guia da Anthropic sobre agentes, skills e subagentes (REGRA de arquitetura, lida em 2026-12-08, ver `referencias/nota-de-direcao.md`); neurociência e storytelling em `roteirista/referencias/storytelling-neurociencia.md`; montagem em Walter Murch, "In the Blink of an Eye" (prática de ofício); câmera e leitura em `movimento-e-orientacao`. Os padrões de roteiro valem como HIPÓTESE de ofício até os números de retenção do próprio canal dizerem o contrário.
