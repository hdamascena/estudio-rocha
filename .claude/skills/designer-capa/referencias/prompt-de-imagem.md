# Prompt de imagem gerada por IA (capa, post, fundo)

Use só quando a peça pedir imagem que o kit e as fotos da marca não dão (fundo, cenário, objeto). Gerar custa: entregue o prompt e o orçamento ao usuário antes, e confira no serviço escolhido os modelos atuais.

## Regras antes do prompt
- Nada de rosto ou corpo de criança ou adolescente real, nem foto de pessoa real alterada por IA sem autorização. Imagem de menor só a real, com autorização em `marcas/<marca>/autorizacoes.md` (skill `imagem-de-menores`).
- Pessoa gerada não pode parecer pessoa real da marca nem vestir o uniforme dela como se fosse foto real.
- Cores, logo e texto entram depois, no `capa.html`; não peça texto nem logo dentro da imagem gerada (sai errado).

## Como montar
Prompt em inglês, nesta ordem, separado por vírgulas:
`<cena: quem/o quê, ação, lugar>, shot on a <câmera>, using a <lente> at <focal>mm (<perspectiva>), aperture <f>, <profundidade>, <luz>, <clima>, natural color science, high dynamic range`

Câmera (dá a "textura" da imagem):
| Escolha | Em inglês |
|---|---|
| digital de cinema, limpo | full-frame digital cinema camera |
| digital 8K, muito detalhe | modular 8K digital cinema camera |
| Super 35 de estúdio | Super 35 studio digital camera |
| filme 16 mm, grão e nostalgia | classic 16mm film camera |
| filme 70 mm, épico | grand format 70mm film camera |

Lente:
| Efeito | Em inglês |
|---|---|
| nítida, moderna | premium modern prime lens / ultra-sharp clinical prime lens |
| quente, cinema | warm-toned cinema prime lens |
| antiga, anos 70 | 1970s cinema prime lens / vintage prime lens |
| anamórfica (faixas de luz, tela larga) | classic anamorphic lens |
| fundo desfocado em redemoinho | swirl bokeh portrait lens |
| brilho suave nas luzes | halation diffusion filter |
| miniatura / foco inclinado | creative tilt lens effect |
| detalhe de perto (objeto, textura, mãos) | extreme macro lens |

Distância focal:
| mm | Perspectiva | Uso |
|---|---|---|
| 8 | ultra-wide perspective | ambiente inteiro, salão |
| 14 | wide-angle perspective | cenário com pessoas |
| 24 | wide-angle dynamic perspective | ação perto, energia |
| 35 | natural cinematic perspective | cena como o olho vê |
| 50 | standard portrait perspective | meio corpo |
| 85 | classic portrait perspective | retrato, fundo some |

Abertura:
| f | Em inglês | Quando |
|---|---|---|
| f/1.4 | shallow depth of field, creamy bokeh | destacar um objeto, fundo some |
| f/4 | balanced depth of field | objeto e lugar legíveis |
| f/11 | deep focus clarity, sharp foreground to background | tudo nítido |

Luz: `cinematic lighting`, `golden hour`, `dramatic studio lighting`, `soft diffused light`, `volumetric rays` (raios de luz no ambiente).
Clima: `epic and dramatic`, `warm and cozy`, `serene and peaceful`, `moody atmosphere`.

## Exemplo
Fundo para capa de um vídeo de receita, sem pessoas:
`empty kitchen counter at dawn, fresh bread on a wooden board, shot on a full-frame digital cinema camera, using a warm-toned cinema prime lens at 35mm (natural cinematic perspective), aperture f/4, balanced depth of field, volumetric rays through a window, warm and cozy, natural color science, high dynamic range`
Deixe espaço livre onde o título vai entrar (`negative space on the left third`).

Origem: vocabulário do estúdio "cinema" do Open-Higgsfield-AI (`src/lib/promptUtils.js`), traduzido e adaptado.
