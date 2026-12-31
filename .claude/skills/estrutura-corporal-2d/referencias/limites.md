# Motivo e limite de cada regra da estrutura corporal 2D

Os valores são os de `LIMITES` em `kit/lousa/visual/animacoes.mjs`.

| Regra 2D | Por quê | Como é medida | Limite (`LIMITES`) |
|---|---|---|---|
| 1 Proporção fixa | o esqueleto não muda de tamanho | `escala` constante quadro a quadro | `escala` |
| 2 Joelho | 150° cobre agachar e sentar, que o 2D usa | joelho do rig por IK (`corpoEm`) | `joelho: 150` |
| 2 Cotovelo, ombro, punho, pescoço | anatomia: a articulação trava na extensão | de perfil, flexão = `-dir × cotovelo`; folga de 15° porque o repouso aprovado do braço de trás desenha −9° | `cotovelo: 160`, `hiperCotovelo: 15`, `ombro: 190`, `punho: 90`, `pescoco: 45` |
| 3 Tronco | parado cabe uma base baixa; na corrida a inclinação é pequena | parado até 45°; andando ou correndo até 25° (a corrida trava o tronco em 20°) | `troncoParado: 45`, `troncoAndando: 25` |
| 3 Deitado | corpo sempre de pé sobre o chão | ângulo pescoço-quadril acima de 60° da vertical, ou pescoço abaixo do quadril | `deitado: 60` |
| 4 Pé cravado | pé de apoio não desliza; o calcanhar sobe antes de o pé sair | até 1,5 px por quadro na escala 1 (mais 0,3 px de arredondamento) | `deslize: 1.5` |
| 4 Um pé no chão | só o salto tira os dois pés do chão | dois pés no ar por mais de 0,2 s sem `pulo` | `voo: 0.2` |
| 4 Perna alcança | o pé nunca flutua fora do alcance da perna | `falta` do IK (`corpoEm`) | `falta: 2` |
| 5 Centro de massa | o peso fica sobre a base | parado com os dois pés no chão: CM (quadril mais 30% da altura na direção do tronco) entre os pés, com margem | `cmMargem: 0.12` |
| 6 Quadril alto em movimento | joelho de apoio pouco dobrado ao andar | quadril a 80% da perna ou mais andando ou correndo (cerca de joelho de apoio até 70°) | `quadrilAndando: 0.8` |
| 7 Sem giro solto | sem vista clara não se sabe para onde a pessoa vai | `conferirVistas`: a pessoa anda de perfil, nunca de frente, de costas ou de ré | nenhum número |
| 8 Nada sobre o rosto | o rosto é o que o espectador olha | caixa do objeto cobrindo mais de 25% da caixa do rosto (cabeça encolhida 18%), rosto dentro da tela | 25% |
| 8 Chão | corpo de pé tem chão | piso desenhado embaixo de quem está em pé; `R.piso = [x0, x1]` liga a conferência dos pés no piso | `piso` |
| 8 Piso desenhado e bordas | personagem sobre o vazio ou colado na caixa foi reprovado | pé de apoio sobre rect com a cor do piso ou `data-piso`; parado 0,6 s ou mais a 12 px ou mais da borda da tela e de `data-caixa` | `BORDA_FOLGA: 12`, `BORDA_TEMPO: 0.6` |

Não automatizado no 2D, confira a olho: olho fechado no máximo 10 quadros; vista de costas acima de 100° é erro.
