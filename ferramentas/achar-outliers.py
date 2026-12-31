"""Acha os shorts que estouraram além do tamanho do canal (passo 1 de formatos-redes/referencias/short-viral.md).

  ferramentas/.venv/Scripts/python.exe ferramentas/achar-outliers.py <canal> [<canal> ...] [--top 10] [--max 60]
  <canal> = @nome ou URL do canal. Só lê a página pública de shorts (yt-dlp, sem chave e sem login).

Para cada short: views, views ÷ inscritos e views ÷ mediana do próprio canal. O que interessa é o vídeo muito acima
dos dois (no exemplo do guia: 3,6 mi de views num canal de 232 mil = 15×). É ele que diz o formato que o público quer.
Use para estudar a ESTRUTURA (gancho, escalada, final). Nunca baixe nem copie o vídeo de outro canal.
"""
import argparse
import statistics
import sys

import yt_dlp


def shorts_do_canal(canal: str, maximo: int) -> tuple[str, int | None, list[dict]]:
    url = canal if canal.startswith("http") else f"https://www.youtube.com/{canal.lstrip('/')}"
    url = url.rstrip("/") + "/shorts"
    opts = {"extract_flat": True, "playlistend": maximo, "quiet": True, "no_warnings": True}
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=False)
    nome = info.get("channel") or info.get("uploader") or canal
    itens = [e for e in info.get("entries") or [] if e.get("view_count")]
    return nome, info.get("channel_follower_count"), itens


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("canais", nargs="+")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--max", type=int, default=60, help="quantos shorts recentes ler por canal")
    a = ap.parse_args()
    linhas = []
    for canal in a.canais:
        try:
            nome, inscritos, itens = shorts_do_canal(canal, a.max)
        except yt_dlp.utils.DownloadError as e:
            print(f"pulei {canal}: {e}", file=sys.stderr)
            continue
        if not itens:
            print(f"pulei {canal}: nenhum short com views", file=sys.stderr)
            continue
        mediana = statistics.median(e["view_count"] for e in itens)
        for e in itens:
            v = e["view_count"]
            linhas.append((v / mediana, v / inscritos if inscritos else None, v, nome, e.get("title", ""),
                           e.get("url") or f"https://www.youtube.com/shorts/{e['id']}"))
    linhas.sort(key=lambda x: x[0], reverse=True)
    print(f"{'×mediana':>9} {'×inscr.':>8} {'views':>11}  canal | título | link")
    for xm, xi, v, nome, titulo, link in linhas[: a.top]:
        print(f"{xm:9.1f} {('%.1f' % xi) if xi else '-':>8} {v:>11,}  {nome} | {titulo[:70]} | {link}")


if __name__ == "__main__":
    main()
