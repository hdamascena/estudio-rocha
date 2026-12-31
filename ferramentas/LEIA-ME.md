# Ferramentas

Programas locais do studio. Rode sempre da raiz, com o Python desta pasta: `ferramentas/.venv/Scripts/python.exe` (macOS e Linux: `ferramentas/.venv/bin/python`); abaixo, `PY`. Quem monta esse Python é `python instalar.py`. No Windows, ponha `PYTHONUTF8=1` antes do comando se aparecer erro de acento. O cabeçalho de cada arquivo tem o uso completo. Nenhuma gasta dinheiro, salvo onde está dito.

## Do roteiro ao vídeo
| Comando | Para quê |
|---|---|
| `PY ferramentas/salvar.py novo projetos/<nome>` | cria a pasta do vídeo; `fechar` leva o aprovado ao kit; `entregar` monta `entrega/` |
| `PY ferramentas/checar-roteiro.py projetos/<nome>/trabalho` | confere o roteiro antes da voz: fonte, duração, frase longa, número, caracteres |
| `PY ferramentas/narracao.py <midia/narracao.json>` | narração, legenda e tempo de cada palavra. Voz em `voz-padrao.json`: edge-tts é grátis e usa a internet; ElevenLabs gasta crédito |
| `PY ferramentas/tema.py [marca]` | mostra as cores e converte as fontes da marca para a legenda dos shorts |
| `bash ferramentas/checar-video.sh <video> <saida> [--legenda <srt>] [--parado 2] [tempos]` | confere volume, pico, quadros e fala do vídeo pronto |
| `motion/` | plano de movimento, cortes, som por evento e revisão: `motion/README.md` |
| `pecas3d/` | peça 3D simples por script no Blender (opcional): `pecas3d/LEIA-ME.md` |

## Vídeo gravado (`edicao/`)
`transcrever.py` (fala com tempo por palavra; na 1ª vez baixa o modelo, cerca de 3 GB), `auditar-cortes.py` (repetição e silêncio antes de cortar), `aplicar-cortes.py` (corta com tela e câmera em sincronia), `gerar_xml_srt.py` (projeto e legenda para o Premiere), `checar-parado.py` (quadro congelado), `verificar-narracao.py` (fala do vídeo contra a legenda).

## Shorts
| Comando | Para quê |
|---|---|
| `PY ferramentas/derivar-short.py <plano.json>` | short vertical a partir do vídeo principal limpo (`build.mjs --limpo`) |
| `PY ferramentas/trivia-plano.py <trivia.json>` | short de perguntas com cenas do próprio vídeo |
| `PY ferramentas/camera-suave.py checar\|render <plano.json>` | câmera contínua: `LEIA-ME-camera-suave.md` |
| `PY ferramentas/medir-short.py <video> [--ref <outro>]` | ritmo, rosto, primeiro quadro, buracos de som e emenda, lado a lado com a referência |
| `PY ferramentas/medir-short-camera.py <video>` | o mesmo, com câmera, cortes e volume |

## Referências
| Comando | Para quê |
|---|---|
| `PY ferramentas/estudar-video.py <link> --tema <assunto>` | baixa, transcreve e fotografa um vídeo para estudo (skill `estudo-de-referencia`) |
| `PY ferramentas/triar-referencia.py <pasta do vídeo>` | termos e números ditos que o studio ainda não tem |
| `PY ferramentas/achar-outliers.py @canal` | shorts que passaram muito do tamanho do canal |
| `PY ferramentas/analisar-movimento.py <video> --ini <s> --fim <s>` | mede o movimento de uma pessoa filmada, para animar igual. Opcional: veja abaixo |

## Som e trilha
`medir-voz.py`, `medir-trilha.py` e `harmonizar.py` (qual trilha combina com a voz), `preparar-trilha.py` (andamento, espaço para a fala e emenda até a duração do vídeo), `emocoes.json` (valores por emoção).
`elevenlabs_sfx.py` busca e baixa efeitos da biblioteca pública (sem crédito). `elevenlabs_conta.py` mostra o plano e as vozes. **Gastam crédito:** `narracao.py` com ElevenLabs e `gerar-trilha.py`. A chave é `ELEVENLABS_API_KEY`, no arquivo `.env` da raiz, posta por você.

## Aprovar, postar e guardar
| Comando | Para quê |
|---|---|
| `PY ferramentas/pacote-hash.py gravar\|liberar\|liberado` | prende o seu "aprovado" aos arquivos exatos; mudou um byte, precisa aprovar de novo |
| `PY ferramentas/post-plano.py` | plano de postagem por rede, com a mesma trava. Contas em `marcas/<marca>/contas.json` |
| `PY ferramentas/encerrar-projeto.py projetos/<nome> --postado <link>` | depois de postado, guarda o que vale e libera espaço (sem `--executar`, só mostra) |
| `PY ferramentas/arquivar-versoes.py` | move versões antigas para `.old/` (sem `--executar`, só mostra) |

Postar é com você, pelo app de cada rede: o studio entrega os arquivos, os textos e o horário sugerido.

## Medir movimento (opcional)
`analisar-movimento.py` precisa de `PY -m pip install mediapipe onnxruntime matplotlib` e de três modelos em `ferramentas/modelos/` (não vêm no repositório):
- `pose_landmarker_full.task`: https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/pose_landmarker_full.task
- `hand_landmarker.task`: https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/latest/hand_landmarker.task
- `rtmpose_m_halpe26.onnx`: o `end2end.onnx` de dentro de https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/rtmpose-m_simcc-body7_pt-body7-halpe26_700e-256x192-4d3e73dd_20230605.zip, renomeado

Confira com `PY ferramentas/analisar-movimento.py --autoteste`.

## Autotestes
`PY ferramentas/<arquivo> --teste` em `checar-roteiro`, `tema`, `post-plano`, `encerrar-projeto` e `triar-referencia`; `--autoteste` em `salvar`, `analisar-movimento` e nos de `edicao/`. Movimento: na pasta `ferramentas/motion`, `node test_plano.cjs` e `PY -m unittest test_som test_cortes test_revisao`.
