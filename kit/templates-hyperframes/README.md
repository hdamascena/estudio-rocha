# Templates HyperFrames locais (16:9 e 9:16)

Moldes determinísticos com GSAP local (`assets/lib/gsap.min.js`, sem CDN).

- `youtube-16x9/`: aula ou vídeo gravado com tela + câmera separada opcional (`screenZoom` com clamp anti-borda, `camToBubble` aberto com cabeça e ombros, `camToReading`, `camToFullscreen` e `animateChapter`).
- `shorts-9x16/`: vertical 1080x1920 com zona segura e modo tela dividida opcional (`class="split"` em `#root`).

## Fluxo padrão
1. Copie o molde para `projetos/<nome>/trabalho/hf-16x9/` (ou `hf-9x16/`).
2. Troque as variáveis `--marca-*` pelos tokens de `marcas/<marca>/ficha.md`.
3. Coloque o corte (`corte_base.mp4` e opcionalmente `corte_cam.mp4`) em `assets/` e ajuste `data-duration`.
4. Valide antes de renderizar: `npx hyperframes check <pasta>` e `npx hyperframes snapshot <pasta> --at <tempos> -o <saida>`.
5. Abra a prévia interativa para revisão em lote: `npx hyperframes preview <pasta>`.
6. Só depois da aprovação, renderize o MP4 final (`npx hyperframes render`) e rode `bash ferramentas/checar-video.sh <mp4> <revisao> --parado 2.0`.
