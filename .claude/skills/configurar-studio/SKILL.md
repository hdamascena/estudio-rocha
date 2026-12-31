---
name: configurar-studio
description: Entrevista de instalação do studio de vídeo. Descobre o nicho, o público, o estilo, a marca e as redes da pessoa, pede vídeos de referência, estuda cada um e grava tudo nos arquivos que as outras skills leem. Use na primeira conversa, sempre que studio.md não existir, e quando a pessoa pedir para mudar de nicho, de estilo ou de marca.
---

# Configurar o studio

No fim desta conversa o studio sabe para quem e sobre o que faz vídeo, tem as referências da pessoa estudadas e a marca dela no kit, e um vídeo curto de teste está pronto. Nada aqui é publicado nem gasta dinheiro.

## Como conduzir
- **Uma pergunta por vez**, curta, com 2 a 4 opções e a sua sugestão primeiro. A pessoa pode responder com as palavras dela. Use a ferramenta de perguntas do app, se houver.
- Pule o que ela já respondeu. "Não sei" vale: sugira um ponto de partida, marque "(a confirmar)" e siga.
- Fale em linguagem comum. Quem responde pode nunca ter editado um vídeo.
- **Grave a cada bloco** (não no fim): se a conversa cair, a próxima continua de onde parou. Enquanto a entrevista não termina, a primeira linha de `studio.md` é `situação: em configuração (falta: <blocos>)`.
- Nunca peça senha, chave nem dado de cartão. Chave de serviço pago a própria pessoa põe no `.env`.
- Refazer só uma parte (trocar de estilo, marca nova): rode só o bloco correspondente e preserve o resto.

## 0. Conferir a máquina
Rode `python instalar.py --conferir`. Se faltar algo, explique para que serve em uma frase, e instale só com o sim da pessoa. Pode seguir a entrevista enquanto isso.

## 1. O assunto
1. Sobre o que são os vídeos? (nicho, com as palavras dela)
2. Quem você quer que assista, e o que essa pessoa já sabe do assunto?
3. O que o vídeo precisa conseguir? (ensinar, vender, ganhar inscritos, divulgar um projeto, entreter)
4. O que você nunca quer dizer ou mostrar?
5. Quem confere se o que o vídeo afirma está certo? Se o nicho mexe com saúde, dinheiro, lei, segurança ou criança, explique que afirmação sem fonte lida não entra no roteiro, e combine quais fontes valem.

## 2. O formato
1. Onde vai postar? (YouTube, Shorts, Reels, TikTok, curso, site)
2. Vídeo gravado, animado ou os dois? Aparece alguém? Aparece criança ou adolescente? (se sim, leia `imagem-de-menores` e explique a regra)
3. Que tamanho e com que frequência? Sugira começar pequeno: um formato só, um vídeo por vez.
4. Quem narra? Ofereça ouvir a voz grátis (edge-tts, em `ferramentas/voz-padrao.json`); as opções são ela mesma gravar, a voz grátis, ou ElevenLabs (paga, opcional; voz clonada só a própria ou com autorização por escrito do dono).
5. Usa programa de edição? (Premiere, DaVinci, CapCut ou nenhum)
6. Pode gastar com ferramenta? O padrão é zero.

## 3. As referências (o bloco mais importante)
Peça **de 3 a 6 links** de vídeos de que ela gosta, e para cada um: "o que te pegou neste?" (assunto, ritmo, visual, voz, humor). Peça também **um exemplo do que ela não quer**. Vale vídeo de outro nicho: o que interessa é o jeito. Sem referência à mão, ajude a achar: `ferramentas/achar-outliers.py @canal` lista os shorts de um canal que mais passaram do tamanho dele.

Siga a skill `estudo-de-referencia` com todos os links num lote só. Depois mostre, em até 8 linhas:
- **o que se repete** nas referências (ritmo do corte, tipo de gancho, legenda, câmera, cor, som), com os números medidos;
- **o que o studio já faz assim** e **o que muda** por causa delas;
- uma pergunta: "é isto que você quer nos seus vídeos?"

A resposta vira linha em `perfil-edicao.md` e `perfil-design.md`: o que ela confirmou entra como REGRA com data; o que você só observou, como HIPÓTESE. Referência é estudo de técnica: o vídeo dos outros não é copiado nem republicado.

## 4. A marca
1. Nome da marca ou do canal, e a frase que explica o que ela faz.
2. Tem logo, cores e fontes? Peça os arquivos ou o site. Se não tem, proponha **duas direções** de cor e letra que combinem com as referências, mostre as duas numa imagem (passo abaixo) e deixe escolher.
3. Copie `marcas/_modelo/` para `marcas/<marca>/` (nome curto, sem acento nem espaço) e preencha:
   - `tema.json`: `nome`, `sub`, `site`, `logo` (PNG com fundo transparente; SVG funciona na lousa, mas não no short derivado), `cores` e `fontes` (woff2, só com licença que permita o uso). O que não souber, apague do arquivo: o build usa o do modelo;
   - `ficha.md`, `DESIGN.md` e `contas.json` (perfis em que se posta; `"manual"` = ela posta à mão).
4. Veja antes de mostrar: numa pasta de projeto, `node shot.mjs --marca=<marca>` da capa e um quadro da lousa. O build avisa se algum par de cores não dá leitura; ajuste o tom, não o aviso.

## 5. Gravar
`studio.md`, na raiz (as linhas `marca:` e `termos:` são lidas pelas ferramentas; mantenha o formato):
```markdown
# Studio

marca: <pasta em marcas/>
termos: <palavras do nicho, nomes próprios e marcas que a transcrição costuma errar, separados por vírgula>

## Nicho e público
## Objetivo
## Formatos e redes
## Voz
## Fontes e quem confere
## Nunca
## Programas e orçamento
## Referências estudadas
```
Uma a três linhas por seção, com as palavras da pessoa. Em `ferramentas/voz-padrao.json`, troque a voz escolhida. Em `ferramentas/checar-roteiro.py` nada muda: é a régua.

Adapte o que o nicho pede: `melhorias/roteirista.md` recebe uma linha com o vocabulário e o tom do nicho, e `.claude/skills/direcao-de-design/referencias/sentimento-por-contexto.md` as linhas do que o público deve sentir. Personagem, cenário ou objeto que o kit não tem é feito quando um vídeo pedir, não agora.

## 6. Vídeo de teste
Proponha um tema simples do nicho, de 20 a 30 segundos, sem afirmação que dependa de pesquisa, e siga `coordenacao-video` no caminho curto: roteiro aprovado, voz grátis, lousa com a marca nova, som, capa e revisão. Mostre o vídeo e pergunte o que mudaria. Cada resposta vira linha no perfil ou em `melhorias/`: é assim que o studio aprende.

## 7. Fechar
Tire a linha `situação:` de `studio.md`. Diga, em poucas linhas, o que ficou gravado, o que ficou "(a confirmar)" e o próximo passo: "me diga o tema do primeiro vídeo".
