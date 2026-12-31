# Biblioteca

- `audio/`: sons e trilhas em CC0, prontos para usar. `bancos.json` diz quais arquivos servem para cada tipo de som (`pop`, `whoosh`, `palma`, `apito`...); o `mix.cjs` escolhe dali. Origem e licença de cada arquivo: `audio/creditos.txt`.
- `visual/estilos/`: fichas de estilo (cor, luz, movimento, quando usar). `visual/legenda-palavras/`: legenda por palavras-chave para short.

Som novo: `python ferramentas/salvar.py <arquivo> biblioteca/audio/<nome>` copia sem duplicar. Depois escreva a origem e a licença em `audio/creditos.txt` e, se for um tipo que se repete, ponha o nome em `audio/bancos.json`. Só entra som com licença que permita o uso comercial.

