# Estilo: Edit na batida
Estado: aprovado num uso (HIPÓTESE até dois) · Marca: a do projeto

Para quê: chamada de evento, abertura de temporada, divulgação de série ou produto. 6 a 20 s, 9:16, em laço. Não é para vídeo de ensino. A receita curta está em `.claude/skills/fluxo-de-edicao/guias/receitas-animacao.md`, seção 9; os números ficam aqui.

## Técnica
2.5D: elenco e objetos de `kit/lousa/visual/` em cenário 3D. Peças típicas: palavra em 3D, quadro de impacto, poça, luz.

## Onde costuma falhar (medido numa amostra reprovada contra a referência)

| Medida | Referência | Amostra reprovada |
|---|---|---|
| Batidas com arranque de movimento | 16 de 30 | 2 de 15 |
| Movimento no começo da batida, contra a média do vídeo | 1,73 vez | 0,98 vez |
| Maior tempo sem pico forte | 2,1 s | da batida 4 (1,9 s) até o fim |

Leitura: as viradas caíam na batida, mas entre elas a câmera andava em velocidade constante. A batida toca e nada responde.

## Ritmo (HIPÓTESE; um uso aprovado)
1. **Mapa antes de animar:** uma linha por batida com o que acontece na ação, o que a câmera faz e a força (forte, média, respiro). Pelo menos metade das batidas com arranque; nunca mais de 2 s sem um forte, fora do voo.
2. **O impacto cai na batida; o gesto começa antes.** O movimento parte antes para o toque chegar no tempo. O pico do movimento fica no primeiro oitavo da batida.
3. **Câmera em pulsos:** acelera na batida e freia até a próxima, nunca em velocidade constante. Curvas em `oficio-motion.md`.
4. **Perspectiva muda em batida forte** e por um motivo da ação: a câmera segue o objeto, passa por baixo de um obstáculo ou entra no ponto de vista de quem recebe.
5. **Objeto tem causa:** ele sai de um contato, o cenário reage ao impacto, a poça abre onde ele bateu. Nada se mexe só para enfeitar.
6. **Contraste:** depois de um forte, um respiro. Só um momento é o maior do vídeo.
7. **A ação acelera e desacelera com a música:** corpos e objetos mudam de velocidade juntos, com câmera lenta que se sente e explosão na batida. Pulso só de câmera não basta: medido, ação entre 0,58 e 0,74 da velocidade real em 9 batidas seguidas foi lida como "tudo na mesma aceleração". Na referência, o personagem flutua por 1,2 a 1,5 s antes do golpe.
8. **O acabamento faz parte do estilo:** transição que nasce da cena (poça, objeto que toma a tela), mundo em outra luz, palavra com reflexo, impacto com volta em cor. Ao melhorar a ação, não perca isso.
9. **Partícula mostra o tempo** (HIPÓTESE): risco na velocidade alta, gota ou brilho parado na câmera lenta. Uma cor por mundo e piso espelhado em todos.

## Cena
Comece da cena mais forte, não do gesto comum: algo em jogo, um esforço no limite e um desfecho em até 3 ações. O rosto aparece ao menos uma vez.

## Música
Escolhida antes da cena. Percussão clara, preparação de 1 a 2 s para o voo, queda marcada para o golpe. Licença registrada em `biblioteca/audio/creditos.txt`. Padrão, até o `perfil-edicao.md` dizer outra coisa: só o drop, sem voz, num trecho contínuo em laço perfeito, sem esvaziar no meio.

## Paleta, contorno, materiais e personagens
Os da ficha da marca e do elenco do kit. Um segundo cenário usa o mesmo lugar em outra luz.

## Cuidados
- Clarões: no máximo três por segundo (WCAG 2.3.1). Meça com ferramenta antes de publicar, com o laço emendado: a conta da norma e as contas mais duras podem divergir, e um giro depois do golpe já estourou o limite.
- No quadro de impacto, objeto, mão e cabeça separados na silhueta. Palavra inteira na tela.

## O que não copiar
Personagens, desenho, letra e música de referências.

## Caminho que funcionou
Cena em quadros parados, música, prévia pequena, um render cheio. Levar todos os requisitos da ficha já na primeira prévia.
