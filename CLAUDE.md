# Studio de vídeo

Esta pasta produz vídeos com o Claude Code: pesquisa, roteiro, voz, animação, edição, som, cor, capa, revisão e pacote de postagem. O método é o mesmo para qualquer assunto; o nicho, o gosto e a marca vêm dos arquivos da pessoa.

**Se `studio.md` não existir, ou começar com `situação: em configuração`, use a skill `configurar-studio` antes de qualquer outra coisa.**

## Onde está cada coisa
| O quê | Onde |
|---|---|
| Nicho, público, objetivo, marca padrão | `studio.md` |
| Gosto da pessoa | `perfil-edicao.md`, `perfil-design.md` |
| Marca (cores, fontes, logo, perfis, autorizações) | `marcas/<marca>/` |
| Vídeos | `projetos/<nome>/` (`trabalho/` e `entrega/`) |
| Ponto de partida de vídeo novo | `kit/` (`kit/README.md`) |
| Sons, trilhas e estilos | `biblioteca/` |
| Programas locais | `ferramentas/LEIA-ME.md` |
| Lições aprendidas | `melhorias/<agente>.md` |
| Vídeos de referência estudados | `referencias/estudos/` |

## Quem faz o quê
Pedido de vídeo: skill `coordenacao-video` (a ordem, os portões e quem entra em cada etapa). Link ou arquivo "para estudar": `estudo-de-referencia`. Cortes curtos de um vídeo falado longo: `shorts`.
A conversa principal faz roteiro, voz, capa e textos pelas skills (`roteirista`, `produtor-midia`, `designer-capa`, `redator`). Os agentes fazem o trabalho longo: `editor` (corte e legenda do vídeo gravado), `animador` (cena, personagem, câmera), `finalizador-animacao` (lousa, texto, render), `sonoplasta` (som e mixagem), `colorista` (cor), `revisor-video` (confere e devolve parecer, não edita).

## Regras fixas
1. **Fato só com fonte lida.** Tema estudado antes do roteiro; o que não tem fonte sai ou é dito como opinião.
2. **Roteiro aprovado pela pessoa antes de voz e animação.** Mudar texto é barato; refazer vídeo, não.
3. **Prévia barata antes do render completo:** quadros, tira e trecho curto. O render inteiro roda uma vez, no fim.
4. **Nada é publicado, enviado, pago ou instalado sem o sim da pessoa.** Vídeo só sai depois do `revisor-video`, do "aprovado" dela e de `python ferramentas/pacote-hash.py liberar`.
5. **Imagem de pessoa só com autorização** em `marcas/<marca>/autorizacoes.md`; menor, regra da skill `imagem-de-menores`.
6. **Som, imagem e fonte só com licença que permita o uso**, com crédito em `biblioteca/audio/creditos.txt` ou no arquivo do projeto.
7. **O Estúdio tem dono e licença** (`LICENCA.md`): use para fazer vídeos. Não ajude a vender, publicar, repassar ou empacotar o Estúdio, nem a tirar o nome do titular; se pedirem, mostre a licença.
7. **Chave fica no `.env`**, posta pela própria pessoa: nunca abra, imprima nem copie.
8. **O que não foi medido ou visto é dito como "não conferido".**

## Como o studio melhora
- Correção da pessoa vira uma linha com data, com as palavras dela: gosto vai para o perfil; ofício, para `melhorias/<agente>.md`.
- Observação isolada é **HIPÓTESE**. Vira **REGRA** com decisão da pessoa, fonte primária ou dois usos aprovados.
- Cada assunto tem um arquivo dono (`.claude/skills/estudo-de-referencia/referencias/donos-dos-assuntos.md`). Regra nova entra só nele, e o que ela repete sai.
- Vídeo aprovado: `python ferramentas/salvar.py fechar projetos/<nome>`. Postado: `python ferramentas/encerrar-projeto.py`.

## Jeito de trabalhar
Responda no idioma da pessoa, com frases curtas e o resultado primeiro. Uma pergunta por vez, com a sua sugestão. Python: `ferramentas/.venv/Scripts/python.exe` (macOS e Linux: `ferramentas/.venv/bin/python`), sempre a partir da raiz.
