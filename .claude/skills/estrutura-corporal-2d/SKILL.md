---
name: estrutura-corporal-2d
description: Regras de estrutura corporal dos personagens 2D (lousas e palco do kit/lousa) - proporção fixa, limite das articulações, tronco de pé, pé de apoio cravado, centro de massa na base, quadril alto em movimento, chão embaixo e nada sobre o rosto - e como o build barra quem viola. Use antes de animar, ajustar ou revisar personagem 2D.
---

# Estrutura corporal 2D

Vale para o animador, o finalizador-animacao e quem revisa lousa com personagem. O elenco de `kit/lousa/visual/` é de pessoas. Lições já dadas: `melhorias/animador.md` (valem sobre esta skill se discordarem). Motivo e limite de cada regra: `referencias/limites.md`.

## Regras

1. **Proporção fixa.** Nada estica nem encolhe. Crescer de propósito (metáfora) só com exceção marcada.
2. **Articulações no limite.** Sem hiperextensão de cotovelo ou joelho; joelho dobra até 150°, cotovelo até 160°, punho 90°, pescoço 45°. De perfil, braço e perna usam `frente(dir, a)`; o espelho da vista de frente (`lado(L)`) no perfil vira hiperextensão.
3. **Tronco de pé.** Até 45° parado e 25° andando ou correndo. Deitado ou de cabeça para baixo só com exceção marcada (queda, sentar no chão).
4. **Pé de apoio cravado.** O pé no chão não desliza; os dois pés só saem do chão no salto (`pulo`); a perna sempre alcança o pé. Mudar de lugar pulando: só no voo (`pular(..., {ate})`).
5. **Centro de massa na base.** Parado com os dois pés no chão, o CM fica sobre os pés.
6. **Quadril alto em movimento.** Andando ou correndo, quadril a 80% da perna ou mais. Passada larga demais derruba o quadril e o corpo parece cair ou engatinhar.
7. **Sem giro solto.** A pessoa anda de perfil, nunca de frente, de costas ou de ré.
8. **Chão, bordas e rosto.** Quem está em pé pisa num piso desenhado e visível (o piso do kit, ou degrau e plataforma marcados com `data-piso`). Parado, ninguém encosta na borda da tela nem na de uma caixa (`data-caixa`): 12 px de folga. Nenhum objeto (adesivo, placa, mão do marcador, lupa, o que o personagem segura ou lança) cobre mais de 1/4 de um rosto.

## Como o build barra

Com palco, `kit/lousa/build.mjs` abre a página com `?conferir=1` e roda `conferirVistas`, `conferirCorpo` (todo rig, quadro a quadro) e `conferirRostos` (a cada 0,2 s). Qualquer achado vira erro com cena, tempo e regra:

```
CORPO p6p · cena 6 · 110.30 s · articulacao: cotovelo E em hiperextensão (-16°, giro 0.67)
ROSTO cena 5 · 84.20–86.00 s · rosto: p4regra cobre o rosto de p4a
CENA cena 3 · 66.00–67.60 s · piso: pé E de p3n sem piso desenhado embaixo
CENA cena 9 · 171.60–187.80 s · borda: p9t1 encostado na borda da caixa p9fr1 (personagem x 970–1147, topo 611; caixa x 984–1824, topo 300)
```

O build só passa com "conferência da estrutura corporal: 0 achados". `--sem-conferir` é só para rascunho; nunca para entrega. Limites em `LIMITES` (`kit/lousa/visual/animacoes.mjs`); mudar limite pede fonte.

## Exceção marcada

Movimento que quebra uma regra de propósito leva exceção com motivo, no palco:

```js
V.excecao(R, t0, t1, ["escala", "desliza"], "cresce de categoria (metáfora)");
```

Regras: `escala`, `articulacao`, `deitado`, `tronco`, `alcance`, `afunda`, `desliza`, `piso`, `voo`, `equilibrio`, `quadril` ou `"tudo"`. Sem motivo, o build para.

## Consertos que mais aparecem

| Achado | Causa comum | Conserto |
|---|---|---|
| hiperextensão de cotovelo | gesto de frente aplicado de perfil; follow-through passando do alvo; virar com o braço de repouso | gesto com ramo de perfil (`perfil(R, t)` e `frente`); cotovelo que estica não passa do alvo; `locomover` espelha a dobra ao virar |
| pé desliza | chave de x durante o apoio; andar crescendo; duas caminhadas sobrepostas | `pular(..., {ate})`; crescer parado e depois andar; a próxima caminhada começa no fim da anterior (`andar` devolve o fim) |
| gesto em cima de caminhada | gesto de mão começando antes do fim do `andar` | `Math.max(t, fimDoAndar)` |
| quadril baixo correndo | passada longa | passada de corrida 0,6 × perna, cadência 0,26 s |
| objeto sobre o rosto | trajetória saindo quase vertical do quadril ou passando na altura da cabeça de outro; objeto preso no ponto da mão errada | o objeto chega às mãos (`pontoMao`) e segue a mão depois; vem de frente, abaixo das cabeças; o gesto anterior termina antes do lançamento |
| mão do marcador sobre rosto | traço desenhado por cima das pessoas | traço sem mão (`strokeDashoffset`); a mão só escreve no quadro |
| pé sem piso | piso só numa parte do palco; personagem fora dela (caixa lateral, entrada pela borda) | `piso(x, largura)` sob todo o caminho; degrau ou plataforma com `data-piso` |
| encostado na borda | personagem parado colado na moldura ou na tela; braço aberto passa da caixa | afaste até a folga de 12 px; a caixa pode crescer; entre de fora da tela já andando |
| objeto voador sobre texto | arco mais alto passa por chip ou rótulo | meça a distância do objeto ao texto também na descida (medido: folga de 135 deixou 40 px ou mais); chip fora do arco; veja o voo a 5 a 10 qps |
| placa solta | placa posta pela mão em movimento | o personagem para e só depois ergue; a placa acima das cabeças |

Antes de entregar, além do build limpo, veja os trechos com contato e entrada a 5 a 10 qps: o checador mede pose e caixa, não o gosto.
