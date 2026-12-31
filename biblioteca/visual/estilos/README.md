# Estilos de animação: como registrar um estilo

Aqui ficam as **fichas de estilo** estudadas de referências (vídeo, ilustração, peça de outro canal) e usadas pelo `animador`. Fichas de partida: `editorial-25d`, `lousa-textura`, `cinema-hibrido` e `edit-na-batida`. Todas valem para qualquer assunto; cores, personagens e cenários vêm de `marcas/<marca>/ficha.md` e o gosto de `perfil-design.md` e `perfil-edicao.md`.

Para que serve: quando uma peça seguir o estilo, o animador compara com a **referência de origem** da ficha (se houver), não só com a última peça (cópia de cópia perde qualidade).

## Passo a passo

1. **Pasta:** `biblioteca/visual/estilos/<nome-curto>/` (minúsculas, hífen; ex.: `lousa-papel-recortado`).
2. **Origem:** tire a tira de quadros dos trechos que importam a 30 qps (não o vídeo inteiro: a IA vê cerca de 1 quadro/s e perde zoom, cor, profundidade e expressão). Guarde só imagens leves (`.webp` ou `.jpg`, até ~300 KB cada) em `<nome>/origem/`. Nada de vídeo; anote o link e o trecho (início e fim) na ficha.
3. **Ficha:** `<nome>/ficha.md` no modelo abaixo. Todo adjetivo vira número (cor em hex, espessura em px na tela de 1920, duração em quadros a 30 qps).
4. **Prova:** um quadro do estilo feito com o que o kit já tem (elenco, cenários, objetos de `kit/lousa/visual/`), salvo em `<nome>/prova.webp`. Se faltar peça, crie no kit.
5. **Aprovação:** o estilo só entra em peça depois do sim do usuário; até lá a ficha leva `Estado: em estudo`.

## Modelo da ficha (`ficha.md`)

```markdown
# Estilo: <nome>
Estado: em estudo | aprovado em <aaaa-mm-dd> · Marca: <marca>

## Referências de origem
- <link ou arquivo> · trecho <mm:ss a mm:ss> · o que se aproveita dele
- Tira: origem/<arquivo>.webp

## Técnica
2D | 2.5D | 2D sobre 3D | 3D · motor (SVG + GSAP, Three.js) · o que do kit já serve

## Paleta
| Papel | Hex | Uso |
|---|---|---|
| fundo | | |
| personagem | | |
| destaque | | |
(cores da marca vêm de marcas/<marca>/ficha.md; cor fora dela só com o sim do usuário)

## Contorno e sombra
cor do contorno (hex), espessura (px a 1920), por fora ou por dentro, sombra (quantos tons, direção), textura (grão, papel)

## Materiais
superfície de personagem, cenário e objetos (chapado, toon de N tons, pintado), brilho, rim light

## Personagens e expressões
proporção (cabeças de altura), olhos e boca, quais expressões aparecem, o que muda em relação ao elenco do kit

## Cenários
lugares, profundidade (camadas, parallax), piso e horizonte

## Câmera
planos usados (aberto, médio, fechado), altura, movimentos com nome (empurrão, travelling, punch) e curva de cada um (nome ou cubic-bezier)

## Ritmo de corte
duração média do plano (s), transições (corte seco, whoosh, máscara), onde o corte cai (fala, batida, ação)

## Movimento
timing (pose a pose, quadros por passo), exageros (squash, antecipação), animação em 1s ou 2s

## O que não copiar
marcas, textos, personagens de terceiros, pessoas reais, menores

## Prova
prova.webp: o que confere e o que ainda falta
```

## Regras

- Ficha de estilo não autoriza copiar personagem, marca ou texto de terceiros: estuda-se o jeito, não a obra.
- Imagem com pessoa real, e de menor em especial, não entra em `origem/` sem autorização em `marcas/<marca>/autorizacoes.md`; descreva em texto.
- Salve com `python ferramentas/salvar.py` (não sobrescreve; versão nova vira `-v2`).
