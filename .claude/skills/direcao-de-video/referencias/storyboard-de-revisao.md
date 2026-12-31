# Prévia em vídeo para aprovar (portão antes do render)

O vídeo só é renderizado depois que o usuário revisou e disse "aprovado". No lugar de uma folha com vários prints (testada: ficou pequena e cansativa de ler) ele recebe uma **prévia em vídeo**. Vale para vídeo longo e short. O portão é o storyboard (P4).

## O que o usuário recebe
1. **Prévia em vídeo, com a voz**, em partes de até 1 minuto, cortadas entre cenas, com "CENA 3 de 19" grande numa faixa embaixo. Entregue no chat, na ordem.
2. **Decisão aberta:** uma imagem grande por decisão, com a pergunta em uma frase e a recomendação. No máximo três por vez, só o que é o usuário quem decide.
3. **Um texto curto:** o que ainda falta na prévia (trilha, efeitos, movimento menos fluido) e como responder: "cena 3, o movimento está rápido"; o que não for citado está aprovado quando o usuário disser "aprovado".

**Nunca mande ao usuário** folha de contato, vários quadros numa imagem só, nome de câmera, medida ou "passou / não passou".

## Como fazer
- Rascunho em baixa resolução do HyperFrames (ou da ferramenta que montou a animação), com a voz e a faixa de cena. Uma parte por vez.
- Guarde em `provas/previa/`. É rascunho: não conta como render nem como entrega, e não gasta crédito.
- Quem produz assiste ou confere quadros da prévia antes de mandar, e diz ao usuário o que não conferiu.

## O que fica com a equipe
Folhas de quadros, loop, zona segura, antes e depois, folgas e câmeras continuam existindo para o animador e o revisor. Vão para `provas/`, já resolvidos antes de a prévia chegar ao usuário.

## Ajuste e portão
Mudança pedida volta ao animador, e o usuário recebe só o trecho que mudou, também em vídeo. Sem o "aprovado" do usuário na prévia e nas decisões abertas, o `finalizador-animacao` não renderiza. Depois: render completo uma vez, som, trilha, montagem, revisor, `pacote-hash.py liberar`.
