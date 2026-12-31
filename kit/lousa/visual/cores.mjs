// Paleta única das peças 2D (flat vector). Os valores de marca (fundo, destaque, claro, destaqueClaro, medida) são trocados pelo tema
// da marca quando o build copia a biblioteca. Não invente cor fora daqui.
// HUD (código de cores): medida = número em foco, verde ✓ = certo, vermelho ✗ = erro, movimento = trajetória e seta, piso = chão.
export const COR = {
  fundo: "#14171c", destaque: "#ff8a3d", claro: "#f0ece4", destaqueClaro: "#ffb787", branco: "#ffffff", textoSec: "#4a505c",
  // tom de roupa: um pouco mais claro que o fundo, para o terno ler sobre a lousa escura
  roupa: "#38404f", roupaSombra: "#262c37", roupaLuz: "#56607a",
  // HUD (mesmos valores do kit/lousa/lousa.css)
  medida: "#ffd400", ok: "#15a34a", okVivo: "#2ed39a", err: "#e5372b", errVivo: "#ff4d5e", movimento: "#ffb787", piso: "#D9805A",
  // apoio (uma por peça, nunca colada no destaque)
  laranja: "#ff7a1a", laranjaClaro: "#ffb27a", ouro: "#ffc629", verde: "#2ed39a", lilas: "#b49cff",
  // traço de marcador (whiteboard) e quadro branco
  tinta: "#0b1230", quadro: "#f7f9ff", sombraChao: "#000000",
};
