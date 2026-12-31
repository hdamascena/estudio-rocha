"""Sons do plano. Não altera as deixas originais. Unidades em segundos e dB."""
import argparse
import json
import math
from pathlib import Path
import subprocess
from collections import defaultdict

RECIPE = {"hit": "toque", "land": "passo", "net": "pano",
          "zoom": "whoosh", "pop": "pop leve", "click": "bip contagem"}


def number(n, label, low=0, high=1):
    if type(n) not in (int, float) or not math.isfinite(n) or not low <= n <= high:
        raise ValueError(f"{label}: valor inválido {n}")
    return n


def expected(plan):
    duration = number(plan["duration"], "duration", .001, 86400)
    seen = set()
    for e in plan["events"]:
        key = e["id"]
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError(f"id vazio ou repetido: {key}")
        seen.add(key)
        if e.get("sound") is False:
            continue
        recipe = RECIPE[e["type"]]
        if isinstance(e.get("sound"), str):
            recipe = RECIPE.get(e["sound"], e["sound"])
            if not recipe.startswith(("toque", "passo", "pano", "whoosh", "pop leve", "bip", "ping", "ding", "palma", "quique")):
                raise ValueError(f"Receita sem suporte: {recipe}")
        t = number(e["t"], "t", 0, duration)
        if t >= duration:
            raise ValueError("Evento após o último quadro")
        x, size, speed = (number(e.get(k, .5), k) for k in ("x", "size", "speed"))
        yield {"som": recipe, "t": t, "motion": {"version": 1, "id": key,
               "pan": round((x-.5)*1.6, 4), "pitch": round(1.1-size*.2, 4),
               "gainDb": round(speed*5-4, 2)}}


def tolerance(plan):
    return 1 / number(plan.get("fps", 30), "fps", 1, 240)


def group(items, field):
    by = defaultdict(list)
    for item in items:
        by[item[field].split()[0]].append(item)
    return by


def generate(plan, base):
    if not base.get("voz"):
        raise ValueError("Use a base sfx-cues.json do build com voz")
    cues = [c for c in base["cues"] if c.get("motion", {}).get("version") != 1]
    duration = number(plan["duration"], "duration", .001, 86400)
    if "total" in base and abs(number(base["total"], "total", 0, 86400)-duration) > tolerance(plan):
        raise ValueError("Duração do plano e do arquivo de som divergem em mais de um quadro")
    for c in cues:
        if number(c["t"], "t da deixa", 0, duration) >= duration:
            raise ValueError("Deixa manual fora da duração")
    by = group(cues, "som")
    dt = tolerance(plan)
    for c in expected(plan):
        name = c["som"].split()[0]
        if any(abs(m["t"]-c["t"]) <= dt for m in by[name]):
            continue
        by[name].append(c)
        cues.append(c)
    return {**base, "cues": sorted(cues, key=lambda c: c["t"])}


def audit(plan, base, report=None):
    dt = tolerance(plan)
    field = "som" if report is None else "de"
    items = base["cues"] if report is None else report["eventosDetalhe"]
    by = group(items, field)
    indexed = {m["motion"]["id"]: m for m in items if m.get("motion")}
    issues = []
    for c in expected(plan):
        key = c["motion"]["id"]
        m = indexed.get(key)
        if not m:
            m = next((a for a in by[c["som"].split()[0]]
                      if not a.get("motion") and abs(a["t"]-c["t"]) <= dt), None)
        if not m or abs(m["t"]-c["t"]) > dt:
            issues.append(f"{key}: ausente ou fora de sincronia em {c['t']}s")
        elif report is not None and m["g"] > -10:
            issues.append(f"{key}: ganho da receita acima de -10 dB")
    return issues


def loudness(path):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-i", str(path), "-vn",
           "-af", "loudnorm=I=-16:TP=-2:LRA=20:print_format=json", "-f", "null", "-"]
    log = subprocess.run(cmd, capture_output=True, check=True).stderr.decode(errors="replace")
    stats = json.loads(log[log.rindex("{"):log.rindex("}")+1])
    i, tp = float(stats["input_i"]), float(stats["input_tp"])
    print(f"{i} LUFS, {tp} dBTP")
    return [] if abs(i+16) <= 1 and tp <= -2 else ["Conferir master: alvo -16 ±1 LUFS e TP <= -2 dBTP"]


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("plano", type=Path)
    p.add_argument("base", type=Path)
    p.add_argument("saida", type=Path, nargs="?")
    p.add_argument("--relatorio", type=Path)
    p.add_argument("--master", type=Path)
    p.add_argument("--deixas3d", type=Path, help="Conferir contatos gerados pelo kit sem substituir a mixagem manual")
    args = p.parse_args()
    try:
        plan, base = read(args.plano), read(args.base)
        if args.deixas3d:
            contacts = read(args.deixas3d)
            if not isinstance(contacts, list):
                raise ValueError("Esperava a lista de deixas 3D")
            for cue in contacts:
                if not 0 <= number(cue["t"], "tempo 3D", 0, 86400) < plan["duration"]:
                    raise ValueError(f"Deixa 3D em {cue['t']} s fora da duração. Regenere a coreografia.")
            # A conferência não promove deixas de episódios antigos a efeitos aprovados.
        if args.saida:
            base = generate(plan, base)
            content = json.dumps(base, ensure_ascii=False, indent=1, allow_nan=False)
            with args.saida.open("x", encoding="utf8") as out:
                out.write(content)
        problems = audit(plan, base, read(args.relatorio) if args.relatorio else None)
        if args.deixas3d:
            existing = group(base["cues"], "som")
            for cue in contacts:
                if not any(abs(m["t"]-cue["t"]) <= tolerance(plan)
                           for m in existing[cue["som"].split()[0]]):
                    problems.append(f"Contato 3D sem som correspondente em {cue['t']} s")
        if args.master:
            problems += loudness(args.master)
        print(json.dumps({"cues": len(base["cues"]), "avisos": problems}, ensure_ascii=False))
        return int(bool(problems))
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
