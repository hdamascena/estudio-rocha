# pecas3d: uma linha descreve a peça, o Blender constrói

Para quem precisa de uma peça 3D simples em cena: escreve-se um script curto, o Blender 4.5 roda **sem interface**, constrói a peça, exporta **GLB** (Y para cima, metros) e faz uma **prévia PNG** (Eevee, ~1 s). A resposta já traz medidas e se a malha é fechada (estanque), para conferir sem abrir imagem.

Inspirada no Forma/Sculta (uma linha descreve a forma), depois de estudar como ele funciona por leitura (engenharia reversa: docs e código públicos, nada executado). Linguagem e código são próprios; nenhum trecho de código dele foi copiado (é GPL), só ideias de projeto.

```powershell
python ferramentas/pecas3d/pecas3d.py ferramentas/pecas3d/exemplos/copo.peca
python ferramentas/pecas3d/pecas3d.py --expr "caixa(4,2,0.4) | corta(cilindro(0.5,1))" --nome flange
python ferramentas/pecas3d/pecas3d.py --avaliar            # 23 tarefas com resultado verificável + teste de determinismo
```
Saída em `ferramentas/pecas3d/saida/` (ignorada pelo git). Códigos de saída: 0 ok · 1 erro no script · 2 uso errado da linha de comando · 3 peça inválida (malha aberta; nada é exportado). Cada chamada fica em `saida/diario.jsonl`. Opções: `--saida`, `--sem-previa`, `--formato detalhado` (JSON completo), `--aberta-ok` (exporta superfícies abertas), `--blender CAMINHO` (ou variável `BLENDER_EXE`; sem isso procura o Blender mais novo em `Program Files`).

## Linguagem (medidas em metros; Z para cima; tudo centrado na origem)
Linhas `nome = expressão`; `unidades("mm")` sozinha numa linha faz o script valer em mm ou cm (o GLB sai em metros); a **última** linha é a saída (uma peça, ou `cena(a, b, ...)` para vários objetos separados). `|` passa a peça da esquerda como 1º argumento da operação da direita.

| Criar | |
|---|---|
| `caixa(x, y, z)` | tamanho em cada eixo |
| `cilindro(raio, altura, seg=32)` · `cone(raio_base, raio_topo, altura, seg=32)` | eixo Z; `raio_topo=0` dá ponta |
| `esfera(raio, seg=24)` | |
| `revolucao([(raio, z), ...], seg=32)` | gira o contorno em volta do eixo Z; raio 0 toca o eixo (copo, taça, peão) |
| `extruda([(x, y), ...], altura)` | contorno plano sem furos, esticado em Z |
| `plano(x, y)` | superfície aberta (piso); só sai com `--aberta-ok` |

| Operar (use com `|` ou `corta(a, b)`) | |
|---|---|
| `move(x,y,z)` · `gira(x,y,z)` (graus) · `escala(x,y,z)` | `escala(2)` é uniforme |
| `apoia()` | base toca o chão (z=0) |
| `corta(q)` · `une(q)` | booleana exata; cada parte **mantém a própria cor** |
| `bisel(raio, seg=2, onde="todas")` | arredonda só quinas vivas (>30°); `onde`: todas, topo, base, verticais |
| `casca(espessura, aberta_topo=False)` | oca a peça para dentro; `aberta_topo=True` tira a tampa (copo, caixa). Faça o bisel antes |
| `espelha("x")` · `repete(n, dx, dy, dz)` · `radial(n)` | junta cópias (sem unir; as cópias não devem se sobrepor). `radial` gira em volta do eixo Z; afaste a peça do centro antes |
| `cor("#rrggbb" ou nome, metal=0, rugosidade=0.6)` · `nome("texto")` | nomes: vermelho, laranja, amarelo, verde, azul, branco, preto, cinza, madeira, metal |

Segurança: o script **não** é executado como Python. É lido e só aceita números, textos, nomes definidos, as chamadas acima, `+ - * /` entre números e `|`. `import`, atributos e funções fora da lista são recusados. Limites: 2000 nós, `seg` até 128, `repete` até 200.

## Erros (feitos para o agente corrigir sozinho)
Dizem a linha, o que está errado, o uso certo e, quando o nome é quase certo, "Você quis dizer 'caixa'?": `ERRO (linha 1): argumentos inválidos. Uso: caixa(x, y, z)`. Corte que deixa a peça vazia avisa em vez de exportar nada. Peça com malha aberta é **recusada** (código 3): mal feita não vira GLB. Boas práticas: corte que atravessa a peça (cortador mais alto que ela); partes que se encostam devem ter uma sobreposição pequena; bisel antes de casca; use `cena(...)` em vez de `une` quando as partes não precisam ser um sólido.

## Limites conhecidos
Sem curvas livres, texto 3D, toro nem UV. Cada chamada abre o Blender (~2,5 s). Peça com `repete` sobreposto fica não estanque. Para personagem e peça orgânica, modele no Blender. Prévia usa luz fixa: serve para conferir forma e cor, não para arte final.
