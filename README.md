# Estúdio Rocha

Um estúdio de vídeo que roda no Claude Code. Você diz o assunto; ele pesquisa, escreve, narra, anima ou edita, mixa, faz a capa, revisa e entrega o pacote para postar. Serve para qualquer nicho: na instalação ele faz perguntas, estuda os vídeos de que você gosta e se ajusta ao seu estilo.

## Instalar
1. Tenha o [Claude Code](https://claude.com/claude-code) com uma conta que o inclua, [Python](https://www.python.org/downloads/) 3.10 ou mais novo, [Node.js](https://nodejs.org) e [FFmpeg](https://ffmpeg.org/download.html). O instalador diz o que falta e como instalar.
2. [Baixe o Estúdio](https://github.com/hdamascena/estudio-rocha/zipball/main) e extraia onde os seus vídeos vão morar. Quem usa Git: `git clone https://github.com/hdamascena/estudio-rocha`.
3. No Windows, abra `INSTALAR.bat`. No macOS e no Linux, `python3 instalar.py`.
4. Leia e aceite a licença, e responda à entrevista. Tenha à mão **de 3 a 6 links de vídeos que você gostaria de ter feito** e, se já existir, o logo e as cores da sua marca.

No fim você assiste a um vídeo curto de teste com a sua marca e diz o que mudaria.

## Usar
Abra o Claude Code nesta pasta e peça, por exemplo:
- "faz um vídeo de 3 minutos sobre como escolher um violão"
- "edita esta gravação e me dá o projeto do Premiere"
- "tira cinco cortes desta entrevista"
- "estuda este reel: `<link>`"
- "muda o meu estilo, agora quero algo mais sóbrio"

Ele para e espera o seu sim no roteiro, antes de gastar com qualquer serviço pago e antes de liberar o vídeo. Postar é com você.

## O que vem dentro
| | |
|---|---|
| `.claude/skills/` | o método: coordenação, direção, roteiro, animação, som, capa, formatos, estudo de referência e a entrevista |
| `.claude/agents/` | animador, finalizador, editor, sonoplasta, colorista e revisor |
| `kit/` | lousas animadas, personagens 2D, mixagem e capa, com as cores da sua marca |
| `biblioteca/` | 84 sons e 3 trilhas de uso livre, e fichas de estilo |
| `ferramentas/` | narração, checagens, medidas, cortes e shorts |
| `melhorias/` | lições de vídeos reais; cresce com as suas |

## Custo
O caminho padrão usa só o Claude Code e programas gratuitos: voz da Microsoft (edge-tts, pela internet), transcrição e render no seu computador. ElevenLabs, Premiere e outros são opcionais.

## Licença
**Grátis para usar, proibido vender.** Os vídeos que você fizer são seus, inclusive para ganhar dinheiro. O Estúdio em si não pode ser vendido, nem distribuído fora daqui: para indicar, mande o link deste repositório. Texto que vale: [LICENCA.md](LICENCA.md). O que é de terceiros segue a licença de cada autor: [LICENCAS-DE-TERCEIROS.md](LICENCAS-DE-TERCEIROS.md).

## O que saber antes
- Testado no Windows 11. No macOS e no Linux os comandos existem, mas ainda não foram testados.
- `.gitignore` deixa fora do repositório os seus vídeos, as referências baixadas, as chaves e as autorizações de imagem.
