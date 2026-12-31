# kit/lousa/visual · biblioteca visual 2D das lousas

Tudo é código (SVG + GSAP local), sem foto e sem imagem gerada. É determinístico: cada quadro é função do tempo da timeline, e o aleatório usa `semente()`. Importe tudo de `lib-visual.mjs`. As páginas usam `<script type="module">` e precisam de servidor http (`foto.mjs` e o HyperFrames já servem a pasta).

## Arquivos

| Arquivo | O que tem |
|---|---|
| `cores.mjs` | `COR`: marca (`fundo`, `destaque`, `claro`, `destaqueClaro`), HUD (`medida`, `ok`, `err`, `movimento`, `piso`), roupa e apoio. O build troca os valores de marca pelo tema |
| `desenho.mjs` | Estilo contornado: `bloco()` (contorno por fora + sombra de 2 tons), `traco`, `dentro` (recorte), `semente` |
| `objetos.mjs` | Objetos em `OBJETOS`, centrados em 0,0 com `tam` e `id` |
| `elenco.mjs` | `personagem(cfg)`, `ELENCO`, `pessoa(semente, extra)`, `GEOM`, `EXPRESSOES` |
| `rig.mjs` | `rig(id, cfg, pose)`, `POSES`, `ligar(tl)`, `aCadaQuadro(fn)`, `pontoMao(R, L)`, `bracoIK(R, L, x, y, S, atras)`, `ik2` |
| `animacoes.mjs` | Trilha (`chave`, `gesto`, `estadoEm`), animações por nome e conferências |
| `graficos.mjs` | `barras`, `linhaDoTempo`, `trajetoria` e as funções `animarX` de cada um |
| `quadro.mjs` | Quadro branco, mão com marcador, `cicloDesenhado`, `fichaDesenhada`, `sublinhado`, `circuloDestaque`, `desenharComMao`, `colorir`, `agenda`; adesivos |
| `cenarios.mjs` | `cenarioEditorial`, `cenarioLousa`, `cenarioCinema` e `ESTILOS_TOKENS` / `estiloPalco` (`editorial`, `lousa`, `cinema`) |
| `folha.html` | Folha de conferência: elenco, figurantes, objetos e três movimentos |
| `foto.mjs` | `node foto.mjs folha.html <saida.png> [t1,t2] [1920x1080]`: foto em qualquer t |

`foto.mjs` usa o `puppeteer-core` e o Chrome que o HyperFrames/npx já baixou (ou `CHROME_PATH`). `FOTO_RAIZ=<pasta>` serve outra pasta; `FOTO_CONFERIR=1` espera a conferência e sai com erro se houver achado.

## Elenco

Pessoas desenhadas e inventadas, nunca retrato de alguém.

- `ELENCO`: `apresentadora`, `apresentador`, `especialista`, `cliente`, `colega`, `jovem`.
- `pessoa(semente, extra)`: figurante adulto com pele, cabelo, porte, roupa e óculos variados. `extra` substitui qualquer campo.
- Campos do `cfg`: `pele`, `rostoForma`, `cabelo {estilo, cor}`, `roupa {tipo, cor}` (`camiseta` é o padrão; `polo`, `camisa`, `moletom`, `casaco`, `terno`, `colete`, `jaleco`), `calca {tipo: "calca" | "short", cor}`, `acess {oculos, aparelho, apito, cracha, mochila}`, `itens {E, D}`, `escala`, `porte`, `cabecaEsc`.
- O objeto na mão só aparece com a mão fechada (`formaE`/`formaD` = `punho`).
- A cara `serio` é só para decisão formal. No erro a reação é calma (`reacaoCalma`), sem riso.

## Rig

As peças de `personagem()` têm id `<pid>-<parte>`: `corpo`, `tronco`, `peito`, `cabeca`, `rosto`, `topo`, `orelhaE/D`, `olhoE/D`, `sobE/D`, `boca-<expr>`, `sombra`; pernas `coxaE/D > joelhoE/D > peE/D`; braços `bracoE/D > ombroE/D > cotoveloE/D > maoE/D` (formas `aberta`, `punho`, `aponta`, `joinha`) e `itemE/D`. E e D são o lado do próprio personagem: de frente, o D fica à esquerda da tela.

Pernas por IK (padrão `ik: 1`): o estado diz onde estão os pés (`peEx`, `peDx`, `peEy`, `peDy`), o quadril (`qx`), o agachamento (`agacha`) e o calcanhar (`saltoE/D`). `ik: 0` ou `assento` voltam aos ângulos `coxa*`, `joelho*`, `pe*`.

Só vistas claras: FRENTE (|giro| < 0,5) para falar com a câmera; PERFIL (|giro| ≥ 0,5, o sinal é o lado) para andar; COSTAS (`costas: 1`). Não existe 3/4: a virada é o `giro` animado em 4 quadros.

Ângulos (sentido horário do SVG): braço ou perna para a frente = `-dir*θ`; tronco inclinado para a frente = `+dir*θ`; de frente, `ombroD` positivo abre o braço para a esquerda da tela e o lado E é o espelho.

Parado nunca é congelado: com `vivo: 1` o personagem troca o peso, respira e acomoda a cabeça.

## Animações (`animacoes.mjs`)

Todas seguem `nome(tl, R, t, opções)` e devolvem o instante em que terminam. O movimento vai para a trilha do personagem:

- `chave(R, t, vals, dur, curva)`: vai ao valor em `dur`, partindo do valor atual. Curvas: `mj` (mínimo solavanco, padrão), `out`, `in`, `none`.
- `gesto(R, t, dur, vals, {solto})`: o mesmo com sobreposição (quadril, pernas e tronco no quadro 0; ombro +1; cotovelo e cabeça +2; mão e olhar +3). Com `solto`, cotovelo e mão passam 8% do alvo e voltam.
- `estadoEm(R, t)`: a pose no instante t.

Lista:

- Gestos: `descansar`, `piscar`, `expressao` (o rosto muda em 0,2 s; `V.TROCA_ROSTO.dur = 0` volta à troca seca), `virar`, `acenar`, `apontar`, `bracosAbertos`, `maoLevantada`, `pensar`, `reacaoCalma`, `joinha`, `sentarLendo`.
- `andar(tl, R, t, {de, ate, fim, segura})`, `entrar` e `correr`: pés cravados por IK, cerca de 15 quadros por passo andando, braços em oposição, tronco inclinado pela aceleração. `segura: "E"/"D"` deixa um braço parado.
- `pular(tl, R, t, {altura, ate})` e `comemorar`: contramovimento de 7 quadros, voo com g real, pouso macio.
- `bolaComMao(R, L, {bolaId, giraId, solta, contato, x2, y2, obstaculo: {x, topo}, folga, raio, quiques, para})`: arremesso; a bola sai da mão, voa em parábola, quica e rola.

```js
import * as V from "./lib-visual.mjs";
svg.innerHTML = V.personagem({ ...V.ELENCO.apresentadora, id: "ana" });
const A = V.rig("ana", V.ELENCO.apresentadora, { x: 300, y: 950, escala: 1.35 });
const tl = gsap.timeline({ paused: true }); V.acenar(tl, A, 0.5); tl.set({}, {}, 3); V.ligar(tl); window.__timelines = { main: tl };
```

## Quadro branco e adesivos (`quadro.mjs`)

- `cicloDesenhado({id, cx, cy, rx, ry, etapas, centro})` e `fichaDesenhada({id, x, y, w, linhas})` devolvem `{svg, ordem, fundos}`.
- `desenharComMao(V.agenda(ordem, t0, t1), {mao})` desenha o traço e escreve o texto com a mão (`maoMarcador({id, pele})`) na ponta. Chame `agenda` depois de pôr o SVG na página.
- `colorir(tl, fundos, t)` põe a cor só no fim. `sublinhado` e `circuloDestaque` são traços na cor de medida.
- `adesivo` e `adesivoTexto` têm borda branca, sombra curta e leve giro; `animarAdesivo(tl, id, t, {sai})` faz o pop. Use **na palavra dita**, nunca antes.

## Estrutura corporal

Regras e consertos na skill `estrutura-corporal-2d` (`.claude/skills/estrutura-corporal-2d/`). Limites em `LIMITES` (`animacoes.mjs`):

| # | Regra | Limite |
|---|---|---|
| 1 | Nada estica nem encolhe | escala constante |
| 2 | Articulações sem hiperextensão | cotovelo ≤160° (hiperextensão ≤15°), ombro ≤190°, punho ≤90°, joelho ≤150°, pescoço ≤45° |
| 3 | Tronco de pé | ≤45° parado, ≤25° andando ou correndo, deitado >60° |
| 4 | Pé de apoio cravado, um pé no chão fora do salto | desliza ≤1,5 px por quadro × escala; ar ≤0,2 s; perna alcança o pé (falta ≤2 px) |
| 5 | Centro de massa sobre a base, parado | pés ± 12% da altura |
| 6 | Quadril alto em movimento | ≥80% da perna |
| 7 | Anda de perfil, nunca de ré | `conferirVistas` |
| 8 | Chão embaixo, longe das bordas, rosto livre | piso desenhado (`COR.piso` ou `data-piso`, topo a ≤14 px da sola); parado ≥0,6 s não encosta (12 px) na borda da tela ou de `data-caixa`; nada cobre >25% do rosto |

Com palco, o `build.mjs` roda `conferirVistas`, `conferirCorpo` e `conferirRostos` e para se houver achado; `--sem-conferir` é só rascunho. Exceção legítima (queda, sentar, crescer de propósito): `V.excecao(R, t0, t1, ["deitado"|"escala"|...|"tudo"], "motivo")`.

## Regras de uso

- Cores só de `COR`. Nunca `destaque` sobre fundo claro como texto: no quadro branco o texto é `fundo` e o destaque entra como fundo.
- HUD: `medida` é número em foco, verde ✓ é certo, vermelho ✗ é erro, `movimento` é trajetória e seta.
- Fontes: `Titulo` (títulos e adesivos), `Rotulo` (rótulos), `Texto` (texto corrido).
- Zona segura de 96 px; o assunto fica na faixa central quando a peça também vai para o vertical.
- Os tempos vêm de `midia/tempos.json`.

## Limites conhecidos

- Não testado: seek para trás nos gráficos que usam `onUpdate`; andar de costas.
