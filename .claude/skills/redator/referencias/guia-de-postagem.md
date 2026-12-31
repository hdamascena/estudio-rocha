# Guia de postagem (vai junto de todo vídeo final)

**Todo vídeo final sai com um arquivo `.md` de guia de postagem, um bloco por rede, de acordo com o tipo do vídeo**, para o usuário subir o vídeo, abrir o arquivo e colar os campos.

## Onde fica
- Vídeo principal: `trabalho/publicacao.md` (a `salvar.py entregar` copia para `entrega/publicacao.md`).
- Short, reels ou corte vertical: `trabalho/cortes/<nome-do-corte>.md`, com o mesmo nome do `.mp4` (a `salvar.py entregar` copia o `.mp4`, o `.md` e o `.srt` para `entrega/cortes/`).
- Escreve a conversa, pela skill `redator`, antes da revisão. Nada é publicado sem o sim do usuário.

## Formato
1. **Cabeçalho:** arquivo, duração e formato, tipo do vídeo, o que não entra em cada lugar, ordem sugerida das redes, o que o usuário confere antes de subir, quadro sugerido para capa.
2. **Um bloco por rede**, na ordem de uso, cada um com:
   - passo a passo curto do envio na própria rede;
   - cada campo de texto (título, descrição, legenda, hashtags) **dentro de um bloco de código**, para copiar com um clique, sem aspas nem rótulo dentro;
   - tabela "Campos" com o que marcar (público, playlist, vídeo relacionado, legenda `.srt`, visibilidade, local, marcar pessoas).
3. **O que não está confirmado:** o que depende do usuário ou de conferência na própria rede.
4. Só fatos do roteiro e da ficha. Menores: nada que localize criança. Nenhum link de página que não esteja no ar.

## O que cada tipo de vídeo leva
| Tipo | Redes e campos |
|---|---|
| Vídeo longo (16:9) | YouTube: dois títulos (lançamento e busca), descrição com 2 primeiras linhas fortes, capítulos, 3 hashtags, tags, playlist, capa, legenda `.srt`, público ("para crianças" ou não); Instagram feed ou Reels com corte, se houver. |
| Short ou corte vertical (9:16) | YouTube Shorts (título, descrição, 3 hashtags, "vídeo relacionado" apontando para o longo, se houver), Instagram Reels (legenda, até 5 hashtags, capa), TikTok se houver conta. |
| Vídeo gravado com pessoas (evento, bastidor, entrevista) | YouTube (título, descrição, capítulos), Instagram Reels e feed (legenda, autorizações de imagem conferidas em `marcas/<marca>/autorizacoes.md`). |

Regras por rede e áreas seguras: `.claude/skills/formatos-redes/referencias/formatos.md`. Título e descrição do YouTube: `youtube.md`; campos do Studio por tipo de vídeo: `youtube-configuracoes.md`.

## Checklist antes de entregar o guia
- [ ] Conta certa em cada rede: o @ de uma rede não aparece na legenda de outra.
- [ ] Título de lançamento diferente do gancho que já está escrito na tela; pergunta no título do short.
- [ ] Crédito de licença: trilha com a origem real (banco e autor), efeitos com a licença (CC0, CC-BY, biblioteca do gerador), nada de "feito por nós" para material de terceiros; "CC0" só para o que é CC0.
- [ ] Short e corte só sobem depois que o vídeo longo estiver no ar (o "vídeo relacionado" precisa existir); a ordem sugerida diz isso.
- [ ] Campo Público ("para crianças" ou não) igual ao do vídeo de origem.
- [ ] Nenhum link, data ou página que ainda não está no ar.
