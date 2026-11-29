#!/usr/bin/env python3
"""Baixa uma foto livre para docs/media/ e imprime a entrada de `media.photos`.

Duas fontes, as que o curso usa:
  python3 tools/foto.py met 254872 vinho-anfora
      — The Met, só objetos com domínio público (CC0);
  python3 tools/foto.py commons "Colosseo 2020.jpg" coliseu
      — Wikimedia Commons, só licenças CC0, CC BY e CC BY-SA, com o autor.

  python3 tools/foto.py met-busca "donkey" [grego]
      — lista candidatos do Met (domínio público, com foto); `grego` limita ao departamento de
        arte grega e romana. Não baixa nada;
  python3 tools/foto.py met-folha "donkey" "wine jar" ...
      — monta uma folha de contato (scratchpad/folha.png) com os 8 primeiros candidatos de cada
        busca, numerados, para escolher a imagem de cada palavra de uma vez.

A imagem é reduzida a 960 px de largura (JPEG). A saída é o JSON da entrada; `alt` e
`expl` ficam vazios de propósito, para o `validate.py` reprovar até alguém escrever o que
a foto mostra e por que ela está ali. O crédito já vem preenchido.

Wikimedia limita pedidos seguidos (HTTP 429): se acontecer, espere alguns minutos.
"""
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "media"
UA = {"User-Agent": "DailyLanguageLearning/1.0 (estudo pessoal)"}
LICENCAS = ("CC0", "CC BY", "CC BY-SA", "Public domain", "PD")


def get(url: str, bruto: bool = False, tentativas: int = 4):
    for i in range(tentativas):
        try:
            dado = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
            return dado if bruto else json.loads(dado)
        except Exception as e:                       # 429 e quedas de rede: espera e repete
            print(f"  nova tentativa ({str(e)[:50]})", file=sys.stderr)
            time.sleep(15 * (i + 1))
    raise SystemExit("não consegui baixar: " + url)


def salvar(dado: bytes, chave: str) -> str:
    OUT.mkdir(parents=True, exist_ok=True)
    destino = OUT / f"{chave}.jpg"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "-", "-vf", "scale='min(960,iw)':-2",
                    "-q:v", "4", str(destino)], input=dado, check=True)
    return destino.name


def met(oid: str, chave: str) -> dict:
    o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}")
    if not o.get("isPublicDomain"):
        raise SystemExit("objeto sem domínio público: não entra")
    url = o.get("primaryImage") or o.get("primaryImageSmall")
    arq = salvar(get(url, bruto=True), chave)
    return {"file": arq, "alt": "", "expl": "",
            "cred": f"{o['title']}, {o['objectDate']}. The Metropolitan Museum of Art, domínio público.",
            "page": o["objectURL"]}


def commons(titulo: str, chave: str) -> dict:
    nome = "File:" + titulo.removeprefix("File:")
    q = ("https://en.wikipedia.org/w/api.php?action=query&format=json&prop=imageinfo"
         "&iiprop=extmetadata|url&iiurlwidth=960&titles=" + urllib.parse.quote(nome))
    pag = next(iter(get(q)["query"]["pages"].values()))
    ii = pag["imageinfo"][0]
    m = ii["extmetadata"]
    lic = m["LicenseShortName"]["value"]
    if not any(lic.startswith(l) for l in LICENCAS):
        raise SystemExit(f"licença {lic!r} não é aceita")
    autor = re.sub(r"<[^>]+>", "", m["Artist"]["value"]).strip()
    url = ii["thumburl"].split("?")[0].replace("thumb.wikimedia.org", "upload.wikimedia.org")
    arq = salvar(get(url, bruto=True), chave)
    return {"file": arq, "alt": "", "expl": "", "cred": f"Foto: {autor}, {lic}, via Wikimedia Commons.",
            "page": "https://commons.wikimedia.org/wiki/" + nome.replace(" ", "_")}


def met_busca(termos: str, grego: bool = False, n: int = 8):
    """Candidatos do Met (API v1.1): [(id, título, data, departamento, url_miniatura)]."""
    q = urllib.parse.quote(termos)
    dep = "&departmentId=13" if grego else ""
    r = get(f"https://collectionapi.metmuseum.org/public/collection/v1.1/search?q={q}"
            f"&hasImages=true&isPublicDomain=true{dep}&limit={n}&offset=0")
    out = []
    for oid in (r.get("objectIDs") or [])[:n]:
        try:
            o = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{oid}", tentativas=1)
        except SystemExit:                      # objeto retirado do acervo (404): pula
            continue
        out.append((oid, o.get("title", ""), o.get("objectDate", ""), o.get("department", ""),
                    o.get("primaryImageSmall") or o.get("primaryImage")))
    return out


def met_folha(buscas: list, destino: pathlib.Path):
    """Uma linha por busca, até 8 miniaturas numeradas; imprime os ids de cada coluna."""
    from PIL import Image, ImageDraw
    L, A = 150, 150
    folha = Image.new("RGB", (L * 8, (A + 14) * len(buscas)), "white")
    d = ImageDraw.Draw(folha)
    for li, b in enumerate(buscas):
        grego = b.startswith("grego:")
        termos = b.removeprefix("grego:")
        cands = met_busca(termos, grego)
        print(f"[{li}] {b}")
        for ci, (oid, tit, dt_, dep, url) in enumerate(cands):
            print(f"   {ci}: {oid} | {tit[:60]} | {dt_} | {dep}")
            if not url:
                continue
            im = Image.open(__import__("io").BytesIO(get(url, bruto=True))).convert("RGB")
            im.thumbnail((L, A))
            folha.paste(im, (ci * L, li * (A + 14) + 14))
            d.text((ci * L + 3, li * (A + 14) + 1), f"{li}.{ci}", fill="black")
    folha.save(destino)
    print("folha:", destino)


def main() -> int:
    if len(sys.argv) >= 3 and sys.argv[1] == "met-busca":
        for c in met_busca(sys.argv[2], len(sys.argv) > 3 and sys.argv[3] == "grego"):
            print(" | ".join(str(x) for x in c[:4]))
        return 0
    if len(sys.argv) >= 3 and sys.argv[1] == "met-folha":
        met_folha(sys.argv[2:], pathlib.Path(__import__("os").environ.get("FOLHA", "folha.png")))
        return 0
    if len(sys.argv) != 4 or sys.argv[1] not in ("met", "commons"):
        print(__doc__)
        return 2
    _, fonte, ref, chave = sys.argv
    r = met(ref, chave) if fonte == "met" else commons(ref, chave)
    print(json.dumps({chave: r}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
