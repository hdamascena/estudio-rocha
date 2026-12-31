---
name: direcao-de-design
description: Direção de design de peça visual ou audiovisual nova, ou revisão ampla (site, vídeo animado, foto, arte, documento) - camadas de prioridade, ordem de trabalho e nota da peça. Use quando a peça cruza meios ou quando passa no técnico mas não encanta.
---

# Direção de design

A conversa faz direto; não é agente. Esta skill organiza e aponta para o dono de cada meio; não repete regra que já tem dono (`.claude/skills/estudo-de-referencia/referencias/donos-dos-assuntos.md`). O gosto do usuário vive em `perfil-design.md`.

## 1. Prioridade das camadas (quando duas discordam, a de cima vale)
0. **Inegociáveis:** acessibilidade, imagem e dados de menores, verdade das informações e as regras sem exceção do `CLAUDE.md`.
1. **Pedido do usuário na conversa e as lições dele** (`melhorias/<agente>.md`).
2. **Marca:** `marcas/<marca>/ficha.md`, `DESIGN.md` e o design system, se houver. Marcas diferentes não se misturam; as tipografias de marca ficam como estão.
3. **Gosto confirmado:** `perfil-design.md` e `perfil-edicao.md`.
4. **Sentimento do contexto:** o que a pessoa deve sentir e fazer naquela tela ou peça, para o público de `studio.md`. Modelo de matriz em `referencias/sentimento-por-contexto.md`; contexto fora dela entra no brief do passo 1.
5. **Piso técnico e ofício do meio:** `movimento-e-orientacao` (inclui `sinais-de-slop.md`), regras do meio na tabela da seção 5.

## 2. Ordem de trabalho
1. **Brief de sentimento** (seção 3). Redesenho grande: mostre ao usuário antes de desenhar.
2. Leia só as camadas que a peça pede, na ordem acima.
3. Produza pelo dono do meio (seção 5).
4. **Teste do template:** troque o nome da marca; se a peça ainda serve, é genérica. Passe a lista de `sinais-de-slop.md`.
5. O revisor mede e preenche a nota (seção 4).
6. O que o usuário corrigir ou aprovar volta para `melhorias/<agente>.md` e para uma linha de `perfil-design.md` (seção 6).

## 3. Brief de sentimento (cinco linhas; adaptado do unslop, HIPÓTESE)
- **Sentir e fazer:** o que a pessoa deve sentir e o que deve fazer.
- **Produto e público:** o que é e para quem, em uma frase.
- **Caráter:** duas ou três palavras concretas ("acolhedor, exato, vibrante"). Proibido: limpo, moderno, elegante, minimalista, premium, que descrevem qualquer template.
- **Mundo:** o lugar ou material a que a marca pertence (a cozinha, a oficina, a planilha).
- **Momento e assinatura:** um ponto onde a peça tem cor e detalhe ricos, e um detalhe só da marca usado sempre igual (por exemplo, uma trilha tracejada).

## 4. Nota da peça (HIPÓTESE; pesos e limites a calibrar com os primeiros usos)
O revisor do meio (`revisor-video` no vídeo; a conversa principal, com `parecer-de-revisao`, no resto) dá de 1 a 5 em cada parte, com a evidência:
- **Técnica:** o que se mede (contraste, alinhamento, loudness, sincronia, continuidade).
- **Gosto:** bate com `perfil-design.md` e com o que o usuário já aprovou?
- **Marca:** reconhece-se a marca sem o logo? A regra da marca foi cumprida?
- **Sentimento:** faz sentir o que o brief pediu? Cada texto ganha o lugar que ocupa?
A nota aponta onde melhorar; não carimba. Na revisão de uma página já no ar, conte as ressalvas abertas (as aceitas só existem depois da correção), e ponha à parte, uma vez, o que vale para todas as páginas (peça comum), sem puxar a técnica de cada uma. O parecer conta as ressalvas aceitas: mais de duas volta à coordenação antes de ir ao usuário (HIPÓTESE, vinda de uma entrega que foi com várias ressalvas aceitas e não saiu boa). Destino de cada ressalva: skill `coordenacao-video`.

## 5. Quem faz cada meio
| Meio | Dono | Régua |
|---|---|---|
| Site, portal, painel | conversa principal | `movimento-e-orientacao`, `marcas/<marca>/DESIGN.md` |
| Arte de post, story, cartaz | conversa principal | `formatos-redes`, ficha da marca |
| Capa de vídeo | skill `designer-capa` | `youtube-thumbnail`, ficha da marca |
| Vídeo animado | `coordenacao-video`, `animador`, `finalizador-animacao`; `revisor-video` | `oficio-animacao`, `biblioteca/visual/estilos/`, `movimento-e-orientacao/referencias/video-curto-guia-o-olho.md` |
| Vídeo gravado e som | `editor`, `colorista`, `sonoplasta` | `perfil-edicao.md` |
| Foto | conversa principal | ficha da marca, `perfil-design.md` |
| Slides e documento | conversa principal | ficha da marca, design system institucional se houver |
| Texto de tela | skill `redator` | ficha da marca (tom) |

## 6. Como aprender
- Correção ou aprovação do usuário: a lição completa vai para `melhorias/<agente>.md` (dono único); `perfil-design.md` recebe uma frase com data e fonte.
- **REGRA** exige resultado validado: o usuário disse, um revisor mediu ou dois usos foram aprovados. O resto entra como **HIPÓTESE** com data e vale até o resultado dizer o contrário.
- Entra um, sai um: ao incluir, veja o que ficou repetido e proponha tirar.
- HIPÓTESE com mais de 30 dias sem uso entra na lista de decisão do usuário.

## 7. O que esta skill não autoriza
Criar agente ou skill, instalar, commit, push, publicar, gastar crédito e mexer em manual de marca ou em design system publicado seguem pedindo o sim do usuário. Peça já postada não se refaz por regra nova ("o que passou passou").
