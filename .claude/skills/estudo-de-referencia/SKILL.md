---
name: estudo-de-referencia
description: Estuda vídeo de referência que o usuário manda (reel, short, TikTok, YouTube ou arquivo) para aprender o conteúdo ensinado e a produção, cruza com as regras do studio e só aplica o que é novo, sem repetir nem contradizer. Use quando o usuário mandar link ou arquivo de vídeo "para estudar", "quero igual a este", "olha essa referência".
---

# Estudo de referência

O usuário manda vídeos de que gosta e o studio aprende o **conteúdo** e a **produção**, sem criar regra repetida, que se anule ou se contradiga. A conversa principal executa.

Não serve para: vídeo próprio a editar (agente `editor`) nem estudo do tema de um vídeo (skill `roteirista`, `modelo-estudo.md`).

## 1. Capturar (custo zero)
```bash
ferramentas/.venv/Scripts/python.exe ferramentas/estudar-video.py <link> [<link> ...] --tema <assunto>
```
(No macOS e no Linux: `ferramentas/.venv/bin/python`.) Baixa com `yt-dlp`, transcreve com `faster-whisper` (idioma detectado), tira quadros e monta a folha, em `referencias/estudos/<data>-<tema>/midia/<id>/`. Link já visto aparece como "JÁ ESTUDADO" com a ficha: abra a ficha em vez de refazer. `--indice` lista o que já foi estudado.
- Se o download falhar (o Instagram costuma pedir login), diga ao usuário e ofereça: ele mandar o arquivo, gravar a tela, ou `--cookies-navegador` (usa o login do navegador: só com o sim dele).
- Medidas do short, sem gastar token: `ferramentas/medir-short.py <video.mp4>` (ritmo, rosto, primeiro quadro, buracos de som e emenda) e `ferramentas/medir-short-camera.py` (câmera, cortes, volume). Trilha: `medir-trilha.py`. Voz: `medir-voz.py`.
- Triagem do texto: `ferramentas/triar-referencia.py referencias/estudos/<pasta>/midia/<id>` lista termos e números ditos e mostra quais o studio já tem.
- Só para estudo: o vídeo de outra pessoa não é republicado nem reaproveitado; entra a ideia, com a fonte. "Quero igual" vira a mesma técnica com desenho, texto, som e marca próprios.

## 2. Estudar
Leia `transcricao.txt`, `captura.json` (autor, data, legenda) e `folha-quadros.jpg`; amplie quadros-chave. Escreva a ficha `estudo.md` na pasta do estudo, em três blocos:
- **A. Conteúdo ensinado:** cada afirmação com o valor dito e o nível: **EVIDÊNCIA** (estudo publicado), **PADRÃO** (norma ou documentação oficial, com versão) ou **OFÍCIO** (só o autor afirma). Afirmação factual que pode virar regra é conferida em fonte primária antes; sem conferir, fica como OFÍCIO e é dita assim. Erro factual do vídeo vai para a ficha, nunca para a regra.
- **B. Produção:** gancho (o que se vê e ouve nos 2 primeiros segundos), estrutura, ritmo (duração média do plano, novidade a cada quantos segundos), enquadramento e câmera, texto e legenda (tamanho, posição, quantas palavras), cor e luz, som (voz, trilha, efeitos), técnica de edição e animação, fecho ou loop. Só o que foi visto, ouvido ou medido; o que não deu para ver, dito.
- **C. Cruzamento com o studio** (seção 3).

Lote de 5 links ou mais: agrupe por tema, uma ficha por grupo e uma única rodada de integração. Feche o lote com **o que se repete** entre as referências (é o gosto do usuário) e **o que varia** (é escolha do vídeo).

## 3. Cruzar: o portão contra regra repetida ou em choque
1. Para cada afirmação, ache o **dono do assunto** em `referencias/donos-dos-assuntos.md` e leia a seção dele; busque também em `.claude/skills/` pelo termo e pelo número.
2. Classifique, uma linha por afirmação:
   - **JÁ EXISTE:** não escreva regra. No máximo uma linha de fonte no arquivo dono.
   - **NOVA:** entra só no arquivo dono, ao lado das vizinhas, no mesmo formato. Outras páginas apenas apontam.
   - **GOSTO:** não é regra de ofício, é preferência deste usuário: vai para `perfil-edicao.md` ou `perfil-design.md`, como HIPÓTESE, até ele confirmar.
   - **DIVERGE** (mesmo assunto, valor, ordem ou condição diferente): **não troca nada.** A ficha traz as duas versões e a razão; o valor atual vale até o usuário decidir ou um teste medir. Lição do usuário (`melhorias/<agente>.md`) vence sempre.
   - **NÃO SE APLICA:** formato, nicho ou marca diferente. Diga o motivo.
   - **SEM DONO:** proponha um dono (um só arquivo) e acrescente a linha no mapa.
3. Nada entra por volume nem por moda. Uma fonte só = **HIPÓTESE** com data; **REGRA** exige norma, fonte primária, decisão do usuário ou dois usos aprovados. Escopo certo: regra de formato de vídeo, de marca e de gosto não se misturam.
4. **Entra um, sai um:** ao incluir, veja o que ficou redundante e proponha tirar.

## 4. Aplicar
- **Sem perguntar:** NOVA simples, sem choque, e GOSTO como HIPÓTESE.
- **Pergunte antes:** DIVERGE; remover ou reescrever regra existente; criar agente ou skill; mexer em lição do usuário; qualquer regra com efeito em marca, menor ou dado pessoal.
- Feito o trabalho: `estudar-video.py --ficha <id> <caminho>` liga o vídeo à ficha. Relate em poucas linhas: o que entrou (e onde), o que não entrou (e por quê), o que espera decisão.

## 5. Fechar o ciclo das hipóteses
HIPÓTESE usada em trabalho real (o revisor mede ou o usuário aprova) tem o resultado anotado em `melhorias/<agente>.md` e vira REGRA ou é descartada. Hipótese com mais de 30 dias sem uso é levada ao usuário para decidir. Ao fim de cada lote, atualize `donos-dos-assuntos.md` se surgiu assunto novo.
