# Roteiro de produção · <CÓDIGO> · <título>

Status do roteiro de produção: RASCUNHO (muda para "CONFERIDO PELO REVISOR (data)" depois do parecer técnico do `revisor-video`; voz e animação só depois)
Versão: v1, <data> · Roteiro de texto aprovado: <versão e data> · Visual escolhido: <A, B ou C e nome do modelo da biblioteca>
Formato: <9:16 1080x1920, fps, duração total> · Plataformas: <Shorts, Reels, TikTok, vídeo longo>

> O `roteiro.md` diz O QUE se conta. Este arquivo diz COMO se produz, com números que o executor usa sem perguntar. Cada decisão leva o nível: **EVIDÊNCIA** (estudo publicado), **PADRÃO** (norma ou documentação oficial), **OFÍCIO** (prática de profissional), **CASA** (decisão do studio) ou **HIPÓTESE** (a medir).

## 1. Neurociência e comportamento
- Ação desejada de quem assiste (ficar até o fim, rever em loop, comentar, tentar na prática, clicar): ...
- Curva de atenção e emoção por bloco (gancho, queda provável, pico, fecho): ...
- Carga cognitiva: um foco por quadro; elementos novos por cena (no máximo ...); termo técnico explicado na 1ª vez; ... (nível)
- Atenção visual: onde o olho está no início e no fim de cada cena e o que o leva até lá (movimento, cor, rosto, olhar da ficha): ...
- Voz e texto: o que a voz diz e o que o texto da tela repete ou não (decisão sobre redundância e sobre quem assiste sem som): ...
- Acessibilidade de percepção: sinais redundantes de forma e ícone onde a cor carrega significado (vermelho e verde): ...
- Lacunas abertas e fechadas, previsão e surpresa, pausa antes da resposta: ...
- O que NÃO se afirma na fala nem na legenda (lista do estudo do tema): ...

## 2. Mapa de tempo (linha do tempo mestra)
| Tempo (início a fim) | Cena | Imagem | Voz (literal) | Som | Câmera | Luz | Texto na tela | Transição | Quem executa |
|---|---|---|---|---|---|---|---|---|---|

## 3. Câmera
Por cena: enquadramento (altura da vista ou zoom k, centro), movimento (zoom, pan, parada), curva (ease-in-out), duração, velocidade em % por segundo (zoom até 8, pan até 12% da largura), antecipação (0,2 a 0,4 s antes da palavra), paralaxe (fator do fundo), onde para para ler, e o enquadramento do primeiro e do último quadro (loop). Em cenário com profundidade, varie o ângulo por cena: câmera dentro da ação nos momentos de ação e no rosto, alta só para explicar posição e movimento no espaço. Coluna "Mostra" (HIPÓTESE): o que a câmera precisa deixar ver para ensinar o ponto da lição da cena (a prova visual do bloco A de `ficha-de-cena.md`; por exemplo, a quantidade que entra na tigela ou o botão que se aperta), com o ângulo que permite ver.
| Tempo | Enquadramento | Movimento | Curva e duração | Velocidade | Parada para ler | Mostra (ponto da lição) |
|---|---|---|---|---|---|---|

## 4. Movimento e física
- Referência de cada movimento real (fonte, fases, limites): ...
- Por cena: ação de cada personagem, pose por tempo, apoio no chão, antecipação do quadril, onde cai a sombra de contato.
- Objetos em movimento: origem, destino, altura do arco, duração, instante e ponto do contato, sombra no chão e escala com a altura; sem teleporte; mudança de direção só no contato.
- Posicionamento em cena: onde cada personagem e objeto fica em cada cena e como se ajusta ao que acontece (com atraso escalonado, sem chamar atenção): ...
  (cena sem personagem ou objeto em movimento: "não se aplica (motivo)")
- O que não pode acontecer (regra do assunto, anatomia, física): ...

## 5. Luz e cor
- Fonte de luz (direção, temperatura em K ou tom, intensidade relativa), sombras (suaves ou duras), coerência entre as camadas.
- Paleta por papel, com hex: herói, fundo, quadra, figurino, objetos, semântica (certo, errado, destaque).
- Contraste: texto sobre fundo (razão mínima 4,5:1; 3:1 para texto grande), herói mais claro e saturado que o fundo.
- Sem brilho piscando (no máximo 3 flashes por segundo); degradê do topo para o título; elementos de interface das redes fora do texto.

## 6. Áudio
- Voz: motor e modelo, velocidade, tom, entonação por cena (aberta, fechada, ênfase), pausas (ms), respiros; ponto de escuta para o usuário.
- Trilha: BPM, tom e harmonia, emoção por cena (`.claude/skills/produtor-midia/referencias/trilhas-por-emocao.md`), nível sob a voz, ducking, sem cauda na emenda do loop.
- Efeitos (tabela de cues): tempo | evento | arquivo da biblioteca | nível em dB | o que informa. Só entra som sem o qual a pessoa perde informação (`.claude/agents/sonoplasta.md`, "Densidade"): até 4 a cada 10 s; `checar-roteiro.py --producao` avisa acima disso (medido: 28 efeitos em 99 s aprovado, 340 reprovado). O nível é o pico do stem pré-master, o único ponto de referência de nível (`.claude/agents/sonoplasta.md`, "Ouvido, camadas e sala"); não misture com nível de arquivo nem de master.
- Ambiência e silêncios: onde há, quanto dura, silêncio curto de propósito.
- Mix e master: loudness integrado alvo, true peak, LRA, taxa de amostragem, voz 12 a 16 LU acima da trilha; medição com `ebur128` (`sonoplasta`).
- Emenda do loop de áudio: ponto de corte, harmonia do primeiro e do último compasso, entonação da frase de emenda.
| Tempo | Evento | Arquivo | Nível | Observação |
|---|---|---|---|---|

## 7. Texto e tipografia
Zona segura (nada importante abaixo de y 1260; interface das redes à direita), fonte, tamanho, contraste, uma mensagem por vez, palavra em que entra, saída.
| Tempo | Texto | Fonte e tamanho | Posição | Entrada e saída | Contraste |
|---|---|---|---|---|---|

## 8. Pós-processamento e exportação
- Cor: perfil (Rec.709, SDR), ajuste por cena ou nenhum; nitidez, grão, vinheta, desfoque de movimento: usar só com motivo, ou "nenhum".
- Montagem final: o que o `editor` junta (voz, trilha, efeitos, vídeo) e como confere a sincronia (voz e imagem com diferença de até 0,1 s).
- Arquivo mestre: resolução, taxa de quadros, codec, taxa de bits, espaço de cor, áudio (codec, taxa de amostragem, canais).
- Derivados por plataforma (Shorts, Reels, TikTok): margens de interface, duração, capa, texto de postagem.
- Medições de aceite: `ferramentas/medir-short.py` (loop_semelhança, zona segura), loudness, true peak, duração.

## 9. Entregas por especialista
| Quem | Entrega | Arquivo e medidas | Prazo no fluxo |
|---|---|---|---|

## 10. Testes e critérios de aceite (passa ou falha)
- [ ] Teste de 5 s: o primeiro quadro sozinho responde "do que é este vídeo?".
- [ ] Loop: `loop_semelhança` de 90 ou mais; áudio emendado no mesmo ponto do corte.
- [ ] Zona segura, contraste e legibilidade a 400 px de largura.
- [ ] Voz e imagem em sincronia (até 0,1 s); pausa com queda acima de 10 dB marcada como ponto de escuta.
- [ ] Loudness e true peak dentro do alvo medido.
- [ ] Sem flash acima de 3 por segundo; sinais de cor também por forma.
- [ ] Física e movimento conferidos contra as referências.
- [ ] Em cada cena, o ponto da lição da coluna "Mostra" está visível na imagem (revisor confere).

## 11. Riscos e decisões em aberto
...

## Histórico de versões
- v1, <data>: texto inicial.
