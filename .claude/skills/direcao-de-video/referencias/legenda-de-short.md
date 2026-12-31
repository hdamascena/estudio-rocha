# Legenda de short (estilo de partida)

Padrão, até o `perfil-edicao.md` ou o `perfil-design.md` dizer outra coisa: legenda queimada, curta e sem caixa de frase inteira, por palavras-chave (3 a 6 palavras por tela no máximo; frase inteira é arriscada; muita gente assiste sem som e a legenda automática do app não segue o desenho do vídeo). Já foi testado: legenda em caixa escura com a frase inteira atrapalhou e foi reprovada. Sem legenda de jeito nenhum só se o usuário pedir ou o vídeo for só de música.

## Estilo
- Fonte condensada pesada (ponto de partida: Barlow Condensed 800), caixa alta, 100 a 110 px, texto claro com contorno escuro de 8 px por trás e sombra leve. Sem caixa escura atrás do bloco. Cores da marca.
- Até 3 palavras cheias por tela, numa linha só; palavra de ligação (e, o, a, um, de, no, na, pro, pra, me, é) vai com a seguinte sem contar; sem palavra órfã.
- A palavra falada agora fica numa caixa na cor de destaque da marca, com texto em contraste e cantos de 10 px; o destaque troca no início exato de cada palavra (entrada de 0,08 s, escala de 0,92 a 1,0). O grupo some com fade de 0,2 s.
- Posição: centro em y 1170 (entre 1090 e 1250, nunca abaixo de 1260) e deslocada à esquerda (x 480 no lugar de 540) porque abaixo de y 840 a coluna dos botões das redes ocupa a direita a partir de x 900. Nada importante sob o texto.
- Tempo: grupo com 0,45 s ou mais; nunca atravessa corte de plano (termina 0,02 s antes); quebra no ponto final e, na vírgula, só se o pedaço tiver mais de uma palavra.

## Onde NÃO há legenda
Enquanto o gancho, um título grande ou o cartão da regra estão na tela (repetiria). A legenda reaparece depois. Exceção: a frase de emenda do loop (por exemplo "AGORA ME DIZ:") aparece escrita e some com fade de 0,12 s antes do último quadro.

## Implementação
Módulo reutilizável em `biblioteca/visual/legenda-palavras/` (grupos a partir de `midia/tempos.json`, campo `palavras`). Confira na checagem do projeto: y de 1090 a 1250, grupos de 0,45 s ou mais, sem cruzar corte, nada de ação sob o texto, primeiro e último quadro sem legenda.
