#!/usr/bin/env python3
"""Gera docs/index.html a partir de state/week.json e page/template.html.

A página é derivada. Nunca se edita docs/index.html à mão: edita-se o JSON e
roda-se este script. Ver PAGE_TEMPLATE.md.

Uso:  python3 build.py
      python3 build.py --arquivar   guarda a história da semana em state/historias.md
                                    (o planejador roda antes de compor a semana seguinte)
"""
import collections
import json
import pathlib
import re
import sys

import viz

ROOT = pathlib.Path(__file__).resolve().parent
WEEK = ROOT / "state" / "week.json"
TEMPLATE = ROOT / "page" / "template.html"
OUT = ROOT / "docs" / "index.html"
LUGARES = ROOT / "page" / "lugares.json"
LEXICO = ROOT / "state" / "lexicon.md"
HISTORIAS = ROOT / "state" / "historias.md"
CHECKINS = ROOT / "state" / "checkin_log.md"
MARKER = "__WEEK_JSON__"


def lugar(week: dict):
    """Junta o lugar pedido pela semana (`greek.place`) à base desenhada por tools/relevo.py."""
    pl = (week.get("greek") or {}).get("place")
    if not pl:
        return None
    b = json.loads(LUGARES.read_text(encoding="utf-8"))[pl["base"]]
    so = lambda d, *ks: {k: d[k] for k in ks if k in d}
    return {"img": b["img"], "antes": b["antes"], "hoje": b["hoje"], "fotos": pl.get("photos", []),
            "pontos": [so(q, "g", "t", "c", "xy") for q in b["pontos"]],
            "tracos": [so(q, "tipo", "xy") for q in b["tracos"]]}


def palavras() -> list:
    """O que a página mostra do léxico: [termo, glosa, caixa, vezes que não veio].

    Só entram itens já testados. A contagem sai das linhas de state/checkin_log.md, com a
    grafia do léxico; o que não estiver lá com a mesma grafia não conta.
    """
    so = lambda x: re.sub(r"\s*\(.*", "", x).strip()          # sem "(+ac)" nem "(marcada no card)"
    falhas = collections.Counter()
    for l in CHECKINS.read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in l.split(" | ")]
        if re.match(r"\d{4}-\d\d-\d\d", l) and len(c) >= 5:
            falhas.update({so(x) for x in re.split(r"[;,]\s*(?!-)", c[4])})
    out, secao = [], ""
    for l in LEXICO.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\[([A-Z-]+)\]", l)
        c = [x.strip() for x in l.split(" | ")]
        if m:
            secao = m.group(1)
        elif secao in ("GR", "GR-BLOCO") and len(c) == 7 and c[3] in ("recalled", "missed"):
            out.append([c[0], re.split(r" [—(]", c[1])[0], int(c[4]), falhas[so(c[0])]])
    return out


def arquivar(week: dict) -> None:
    """Acrescenta as frases da semana ao arquivo de histórias, uma vez só."""
    from validate import moldes
    txt, g = HISTORIAS.read_text(encoding="utf-8").rstrip("\n"), week["greek"]
    if f"## Semana {week['week']} " in txt:
        print("a semana já está em state/historias.md")
        return
    eb = week.get("header", {}).get("eyebrow", "").split("·")[-1].strip()
    linhas = [f"{' '.join(w[1] for w in fr)} | {pt} | {m}"
              for fr, pt, m in zip(g["sentences"], g["pt"], moldes(g))]
    HISTORIAS.write_text(f"{txt}\n\n## Semana {week['week']} · {eb}\n\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    print(f"semana {week['week']} guardada em state/historias.md")


def main() -> int:
    if not WEEK.exists():
        print(f"erro: {WEEK} não existe", file=sys.stderr)
        return 1
    if not TEMPLATE.exists():
        print(f"erro: {TEMPLATE} não existe", file=sys.stderr)
        return 1

    raw = WEEK.read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"erro: state/week.json não é JSON válido — {e}", file=sys.stderr)
        return 1

    if "--arquivar" in sys.argv:
        arquivar(data)
        return 0

    template = TEMPLATE.read_text(encoding="utf-8")
    if MARKER not in template:
        print(f"erro: {TEMPLATE} não contém {MARKER}", file=sys.stderr)
        return 1

    # json.dumps normaliza o bloco e garante que o que vai para a página é
    # exatamente o que o validador aprovou. A página ganha três coisas a mais, todas
    # derivadas: o SVG dos mapas (viz.py), o lugar da história e a lista de palavras.
    pagina = viz.expandir(data)
    pagina["lugar"], pagina["lexico"] = lugar(data), palavras()
    payload = json.dumps(pagina, ensure_ascii=False, indent=2)
    html = template.replace(MARKER, payload)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    previous = OUT.read_text(encoding="utf-8") if OUT.exists() else None
    if previous == html:
        print("docs/index.html já está atualizado — nada a fazer")
        return 0

    OUT.write_text(html, encoding="utf-8")
    print(f"docs/index.html gerado · semana {data.get('week')} · "
          f"{len(data.get('days', []))} dias · {len(html)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
